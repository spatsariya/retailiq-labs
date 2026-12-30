"""Make 112 complete days, two stores and three products. No real store data."""
import csv
import random
from datetime import date, timedelta
from pathlib import Path
BASE = Path(__file__).resolve().parent / "data"
def generate():
    rng = random.Random(47)
    start = date(2026, 8, 3)
    BASE.mkdir(exist_ok=True)
    with (BASE/"sales.csv").open("w", newline="") as a, (BASE/"daily.csv").open("w", newline="") as b:
        sales, daily = csv.writer(a), csv.writer(b)
        sales.writerow("event_id day store sku units cents".split())
        daily.writerow("day store sku dow holiday temp_fc baked sold waste".split())
        for i in range(112):
            day = start + timedelta(days=i)
            dow = day.weekday()
            holiday = int(i in (21,56,91,105))
            temp = 26 - i//5 + rng.randint(-3,3) # synthetic forecast known the prior evening
            for store in ("A","B"):
                for sku,base,price in (("CRO",35,250),("RYE",18,500),("MUF",24,300)):
                    level = base + 7*(store=="B") + 13*(dow>=5) + 8*holiday + max(0,14-temp)//3
                    demand = level + rng.randint(-6,6)
                    baked = level + rng.randint(-3,8)
                    sold = min(demand, baked)
                    daily.writerow([day, store, sku, dow, holiday, temp, baked, sold, baked-sold])
                    for half,n in enumerate((sold//2, sold-sold//2)):
                        sales.writerow([f"{i}-{store}-{sku}-{half}",day,store,sku,n,price])
if __name__ == "__main__":
    generate()
    print("Wrote data/sales.csv and data/daily.csv")
