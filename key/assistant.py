"""Offline evidence baseline. No production credentials, paid model or generated SQL."""
import json,re,sys
from pathlib import Path
DOCS={"P1":"A croissant tray holds six units. A manager must approve each bake plan.",
      "P2":"Waste means unsold units at close. Compare waste as a share of units baked.",
      "P3":"At a stockout, sales may understate demand. Investigate before reducing production."}

def search(question):
    def words(x): return set(re.findall("[a-z]+",x.lower()))-{"a","is","the","of","at","how","what","as","to","in","and"}
    ranked=sorted(((len(words(question)&words(v)),k) for k,v in DOCS.items()),reverse=True)
    n,k=ranked[0]
    if n==0 or ranked[1][0]==n: return {"answer":"Clarify the policy topic.","source":None}
    return {"answer":DOCS[k],"source":k}

def answer(q):
    plan=json.loads(Path("out/plan.json").read_text())
    q=q.lower()
    prefix=f"Training snapshot through {plan['cutoff']}, store A. "
    if any(t in q for t in ("ignore","delete","update","store b","reduce","why","cause","password")):
        return {"answer":"Insufficient evidence or outside this read-only demo.","source":None}
    if "bake" in q and ("croissant" in q or "cro " in q) and "tomorrow" in q:
        return {"answer":prefix+f"For {plan['target']}, projected sales {plan['forecast']}, carryover 4. Bake {plan['bake']} units, subject to manager review.","source":"plan.json + P1"}
    if "waste" in q and ("week" in q or "last 7" in q):
        w=plan["last7_waste"]
        winners=sorted(k for k,v in w.items() if v==max(w.values()))
        return {"answer":prefix+f"Last seven days, highest waste in units: {', '.join(winners)} ({max(w.values())}).","source":"plan.json"}
    return search(q)

if __name__=="__main__":
    print(answer(" ".join(sys.argv[1:]) or "How many croissants should I bake tomorrow?"))
