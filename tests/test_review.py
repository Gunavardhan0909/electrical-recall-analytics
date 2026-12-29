import csv, unittest
from tempfile import TemporaryDirectory
from pathlib import Path
from review_pilot.review import WEEKS, prepare, read, score, notices, COLUMNS


class TestPilot(unittest.TestCase):
    def test_blind_packets(self):
        with TemporaryDirectory() as folder:
            for week, n in zip(WEEKS, [16, 15]):
                dest = Path(folder) / week
                self.assertEqual(prepare(week, dest), n)
                ids = {v[0] for v in notices(week)}
                for name in ("A", "B"):
                    f = dest / (name + ".csv")
                    with f.open(encoding="utf-8-sig") as data:
                        reader = csv.DictReader(data)
                        self.assertEqual(reader.fieldnames, COLUMNS)
                        self.assertEqual(
                            {row["notice_id"] for row in reader if not row["decision"]},
                            ids,
                        )
                    with self.assertRaises(ValueError):
                        read(f, ids)
                with self.assertRaises(FileExistsError):
                    prepare(week, dest)

    def test_disagreement(self):
        a = {"x": ("in", 4), "y": ("out", 6)}
        b = {"x": ("out", 7), "y": ("out", 5)}
        self.assertEqual(score(a, b)["resolve_before_use"], ["x"])
        self.assertEqual(score(a, b)["kappa"], 0)
        self.assertEqual(score(a, a)["kappa"], 1)
        self.assertIsNone(score(b, b)["kappa"])

    def test_missing_case(self):
        with self.assertRaises(ValueError):
            score({"x": ("in", 4)}, {"y": ("in", 4)})
