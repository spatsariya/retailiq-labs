"""Local full rebuild. The output directory belongs to this demo only."""
import csv
import json
from collections import Counter
from pathlib import Path
from key.sales import clean

def build():
    import pyarrow as pa
    import pyarrow.parquet as pq
    out = Path("out")
    out.mkdir(exist_ok=True)
    audit = Counter()
    with open("data/sales.csv", newline="") as f:
        sales = list(clean(csv.DictReader(f),audit))
    totals = Counter()
    for s in sales:
        totals[(s.day.isoformat(),s.store,s.sku)] += s.units
    with open("data/daily.csv", newline="") as f:
        records = list(csv.DictReader(f))
    checked = []
    for row in records:
        key = tuple(row[c] for c in ("day","store","sku"))
        r = {k:v if k in ("day","store","sku") else int(v) for k,v in row.items()}
        if totals.pop(key, None) != r["sold"] or r["baked"] != r["sold"] + r["waste"] or r["waste"]<0:
            raise ValueError(f"failed reconciliation {key}")
        checked.append(r)
    if totals or len(checked)!=672 or audit != Counter(valid=1344):
        raise ValueError(f"unexpected input coverage {audit}")
    table = pa.Table.from_pylist(checked)
    pq.write_table(table, out/"gold.tmp")
    if pq.read_table(out/"gold.tmp").num_rows != len(checked):
        raise ValueError("write check failed")
    (out/"gold.tmp").replace(out/"gold.parquet")
    summary = dict(audit,rows=len(checked),units=sum(r["sold"] for r in checked),cents=sum(s.units*s.cents for s in sales))
    (out/"audit.json").write_text(json.dumps(summary,indent=2))
    return summary
if __name__ == "__main__":
    print(build())
