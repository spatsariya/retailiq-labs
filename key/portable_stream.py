"""Portable micro-batch simulation. Run twice to observe checkpoint recovery."""
from pathlib import Path
import sqlite3, json
from key.replay import setup,apply
events=[[("t1","CRO",3),("t2","CRO",2)],[("t1","CRO",3),("t3","CRO",1)]]
def run(base):
    base.mkdir(parents=True,exist_ok=True)
    pointer=base/"next.txt"
    start=int(pointer.read_text()) if pointer.exists() else 0
    db=sqlite3.connect(base/"ledger.db")
    try:
        setup(db)
        for i in range(start,len(events)):
            print("batch",i,"remaining",apply(db,events[i]))
            if i==0:
                print("simulate lost checkpoint: retry",apply(db,events[i]))
            tmp=base/"new.txt"
            tmp.write_text(str(i+1))
            tmp.replace(pointer)
        metrics=dict(db.execute("SELECT sku,sum(units) FROM ledger GROUP BY sku"))
        result={"stock":apply(db,[]),"sold":metrics["CRO"],"checkpoint":int(pointer.read_text())}
        (base/"metrics.json").write_text(json.dumps(result,indent=2))
        return result
    finally:
        db.close()
if __name__=="__main__":
    r=run(Path("out/portable"))
    print(r)
    assert r=={"stock":14,"sold":6,"checkpoint":2}
