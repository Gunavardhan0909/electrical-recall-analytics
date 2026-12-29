"""Prepare separate review sheets and reconcile them after two independent readings."""

import argparse, csv, sqlite3, random, statistics
from pathlib import Path

BASE = Path(__file__).resolve().parent
WEEKS = ("2025-06-02", "2025-12-15")
COLUMNS = [
    "notice_id",
    "product",
    "heading",
    "hazard",
    "description",
    "decision",
    "evidence",
    "seconds",
]


def notices(week):
    if week not in WEEKS:
        raise ValueError("Unknown practice week")
    db = sqlite3.connect(
        (BASE.parent / "data/quality.sqlite").as_uri() + "?mode=ro", uri=True
    )
    try:
        return db.execute(
            """SELECT n.notice_id,n.product,n.heading,n.hazard,n.description
            FROM notice n JOIN weekly_order w USING(notice_id)
            WHERE w.week_start=? AND w.year=2025 ORDER BY n.notice_id""",
            (week,),
        ).fetchall()
    finally:
        db.close()


def prepare(week, root):
    root.mkdir(parents=True, exist_ok=False)
    batch = notices(week)
    for i, reviewer in enumerate(("A", "B")):
        rows = batch.copy()
        random.Random(2800 + i).shuffle(rows)
        with (root / (reviewer + ".csv")).open(
            "x", newline="", encoding="utf-8-sig"
        ) as f:
            w = csv.writer(f)
            w.writerow(COLUMNS)
            for r in rows:
                fields = [
                    "'" + v if v.lstrip().startswith(("=", "-", "+", "@")) else v
                    for v in r
                ]
                w.writerow(fields + ["", "", ""])
    return len(batch)


def read(path, expected):
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if reader.fieldnames != COLUMNS:
            raise ValueError("Expected original headers")
        for row in reader:
            key = row["notice_id"]
            if key in records or key not in expected:
                raise ValueError("Duplicate or foreign ID")
            flag = row["decision"]
            if flag not in ["in", "out"] or not row["evidence"].strip():
                raise ValueError("Record a decision and evidence")
            seconds = int(row["seconds"])
            if seconds <= 0:
                raise ValueError("Seconds must be positive")
            records[key] = (flag, seconds)
    if set(records) != expected:
        raise ValueError("Missing cases")
    return records


def score(a, b):
    if not a or a.keys() != b.keys():
        raise ValueError("Require matching batches")
    n = len(a)
    disputes = sorted(k for k in a if a[k][0] != b[k][0])
    agree = 1 - len(disputes) / n
    pa, pb = (sum(v[0] == "in" for v in d.values()) / n for d in (a, b))
    chance = pa * pb + (1 - pa) * (1 - pb)
    kappa = round((agree - chance) / (1 - chance), 4) if chance < 1 else None
    return {
        "records": n,
        "agreement": round(agree, 4),
        "kappa": kappa,
        "median_seconds_A": statistics.median(v[1] for v in a.values()),
        "median_seconds_B": statistics.median(v[1] for v in b.values()),
        "resolve_before_use": disputes,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["prepare", "score"])
    p.add_argument("week", choices=WEEKS)
    args = p.parse_args()
    root = BASE / "local" / args.week
    if args.action == "prepare":
        print(prepare(args.week, root), "cases per reviewer in", root)
    else:
        expected = {r[0] for r in notices(args.week)}
        print(score(read(root / "A.csv", expected), read(root / "B.csv", expected)))
