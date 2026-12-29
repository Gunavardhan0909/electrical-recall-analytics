import csv, sqlite3, unittest
from pathlib import Path
from src.lift import evaluate


class Lift(unittest.TestCase):
    def setUp(self):
        self.db = sqlite3.connect("file:data/quality.sqlite?mode=ro", uri=True)
        self.addCleanup(self.db.close)

    def test_baseline(self):
        self.assertEqual(evaluate(self.db, 6)[:6], [6, 51, 138, 285, 128, 133])
        self.assertRaises(ValueError, evaluate, self.db, 0)

    def test_saturation(self):
        self.assertEqual(evaluate(self.db, 15)[10:13], [0.0, 0.0, 0.0])

    def test_independent_counts(self):
        with Path("analysis/paired_lift.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len(rows), 15)
        for r in rows:
            k = int(r["slots"])
            self.assertEqual(
                (int(r["rules"]), int(r["assisted"])),
                self.db.execute(
                    "SELECT rules_hits,assisted_hits FROM capacity_curve WHERE year=2025 and k=?",
                    (k,),
                ).fetchone(),
            )
            self.assertEqual(
                int(r["assisted"]) - int(r["rules"]), int(r["gained"]) - int(r["lost"])
            )
