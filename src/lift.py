"""Measure how dependent the incremental hits are on the specific weeks observed."""

import csv
import random
import sqlite3
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
B = 5000


def evaluate(db, k):
    if not 1 <= k <= 15:
        raise ValueError("Slots must be between 1 and 15")
    rows = db.execute((ROOT / "sql/lift.sql").read_text(), {"k": k}).fetchall()
    if any(r[3] != r[4] or r[6] - r[5] != r[7] - r[8] for r in rows):
        raise ValueError("Unpaired schedule")
    n = sum(r[2] for r in rows)
    if n == 0:
        raise ValueError("No comparison denominator")
    rng = random.Random(20251228)
    gains = [r[7] - r[8] for r in rows]
    sims = []
    for _ in range(B):
        sample = rng.choices(rows, k=len(rows))
        denom = sum(r[2] for r in sample)
        if denom:
            sims.append(100 * sum(r[7] - r[8] for r in sample) / denom)
    sims.sort()
    return [
        k,
        len(rows),
        n,
        sum(r[3] for r in rows),
        sum(r[5] for r in rows),
        sum(r[6] for r in rows),
        sum(r[7] for r in rows),
        sum(r[8] for r in rows),
        sum(v > 0 for v in gains),
        sum(v < 0 for v in gains),
        round(100 * sum(gains) / n, 3),
        round(sims[int(0.025 * len(sims))], 3),
        round(sims[int(0.975 * len(sims)) - 1], 3),
        sum(gains) - max(gains),
    ]


def main():
    db = sqlite3.connect((ROOT / "data/quality.sqlite").as_uri() + "?mode=ro", uri=True)
    try:
        with (ROOT / "analysis/paired_lift.csv").open("w", newline="") as f:
            w = csv.writer(f, lineterminator="\n")
            w.writerow(
                "slots weeks eligible reviews rules assisted gained lost better_weeks worse_weeks lift_pp p025_pp p975_pp net_without_best_week".split()
            )
            w.writerows(evaluate(db, k) for k in range(1, 16))
    finally:
        db.close()


if __name__ == "__main__":
    main()
