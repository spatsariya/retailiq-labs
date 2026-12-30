import csv
from collections import Counter
from dataclasses import dataclass
from datetime import date
from pathlib import Path

def amount(row):
    return int(row["units"]) * int(row["cents"])

def total(rows):
    return sum(amount(r) for r in rows)

@dataclass(frozen=True)
class Sale:
    event_id: str
    day: date
    store: str
    sku: str
    units: int
    cents: int

def parse(r):
    s = Sale(r["event_id"],date.fromisoformat(r["day"]),r["store"],r["sku"],int(r["units"]),int(r["cents"]))
    if not s.event_id or s.store not in ("A","B") or s.sku not in ("CRO","MUF","RYE") or min(s.units,s.cents)<=0:
        raise ValueError("invalid sale")
    return s

def clean(rows, audit):
    seen = {}
    for row in rows:
        try:
            s = parse(row)
        except (ValueError, KeyError, TypeError):
            audit["invalid"] += 1
            continue
        if s.event_id in seen:
            if s != seen[s.event_id]:
                raise ValueError(f"conflicting event {s.event_id}")
            audit["repeat"] += 1
            continue
        seen[s.event_id] = s
        audit["valid"] += 1
        yield s

def report(path):
    audit, sums = Counter(), Counter()
    with Path(path).open(newline="",encoding="utf-8") as f:
        for s in clean(csv.DictReader(f),audit):
            sums[s.sku] += s.units*s.cents
    return dict(audit), dict(sums), sorted(k for k,v in sums.items() if v < 500)

if __name__ == "__main__":
    import sys
    print(report(sys.argv[1] if len(sys.argv)>1 else "data/first_shift.csv"))
