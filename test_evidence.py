"""Run after generating out/plan.json. Independent checks against daily.csv."""
import csv, json, unittest
from pathlib import Path
from key.assistant import answer

@unittest.skipUnless(Path("out/plan.json").exists(),"Build the plan first")
class Evidence(unittest.TestCase):
    def test_waste(self):
        plan=json.loads(Path('out/plan.json').read_text())
        with open("data/daily.csv") as f:
            rows=list(csv.DictReader(f))
        sums={k:sum(int(r["waste"]) for r in rows if r["store"]=="A" and r["sku"]==k and "2026-11-16"<=r["day"]<="2026-11-22") for k in ("CRO","MUF","RYE")}
        self.assertEqual(sums,{"CRO":44,"MUF":26,"RYE":18})
        self.assertEqual(plan["last7_waste"],sums)
        self.assertIn("CRO (44)",answer("Highest waste last week")["answer"])
    def test_bake(self):
        import math
        p=json.loads(Path("out/plan.json").read_text())
        self.assertEqual(p["bake"],6*math.ceil(max(0,p["forecast"]-p["carry"])/6))
        self.assertIsNone(answer("Why did sales decline on Tuesday?")["source"])
