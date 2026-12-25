"""Check model inputs and the arithmetic behind the Windows acceptance query."""

import json
import unittest
from pathlib import Path


class Capacity(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        data = json.loads(Path("data/bi_snapshot.json").read_text())
        cls.pilot = data["Pilot"]
        cls.plan = {row["Slots"]: row for row in data["Curve"]}
        cls.n = sum(row["Target"] for row in cls.pilot)

    def test_all_limits_from_individual_rankings(self):
        self.assertEqual(self.n, 138)
        self.assertEqual(sorted(self.plan), list(range(1, 16)))
        for k, row in self.plan.items():
            with self.subTest(slots=k):
                accepted = [r for r in self.pilot if r["AssistedPosition"] <= k]
                self.assertEqual(len(accepted), row["Reviews"])
                self.assertEqual(sum(r["Target"] for r in accepted), row["Assisted"])
                self.assertEqual(self.n - row["Assisted"], row["Overflow"])
                for field, rank in [
                    ("ByDate", "FIFOposition"),
                    ("ByRules", "RulePosition"),
                ]:
                    self.assertEqual(
                        row[field], sum(r["Target"] for r in self.pilot if r[rank] <= k)
                    )

    def test_increment_and_first_qualifying_limit(self):
        self.assertEqual(
            min(k for k, r in self.plan.items() if r["Assisted"] / self.n >= 0.95), 6
        )
        for k, extra, hits in [(6, 42, 3), (7, 37, 3)]:
            new = [r for r in self.pilot if r["AssistedPosition"] == k]
            self.assertEqual((len(new), sum(r["Target"] for r in new)), (extra, hits))
            self.assertEqual(
                self.plan[k]["Reviews"] - self.plan[k - 1]["Reviews"], extra
            )
            self.assertEqual(
                self.plan[k]["Assisted"] - self.plan[k - 1]["Assisted"], hits
            )

    def test_measure_guards_and_query_names(self):
        model = json.loads(Path("PowerBI/Recall.SemanticModel/model.bim").read_text())[
            "model"
        ]
        measures = {
            m["name"]: m["expression"] for t in model["tables"] for m in t["measures"]
        }
        for m in [
            "By date",
            "By glossary",
            "By glossary and score",
            "Deferred cases",
            "Heat deferred",
            "Review count",
        ]:
            self.assertIn("HASONEVALUE(Curve[Slots])", measures[m])
        for m in ["Total share", "Consumer share"]:
            self.assertIn("HASONEVALUE(Progress[ID])", measures[m])
        query = Path("PowerBI/Acceptance.dax").read_text()
        for m in ["Scenario coverage", "Marginal hit share", "Minimum slots at 95%"]:
            self.assertIn(m, measures)
            self.assertIn("[" + m + "]", query)
