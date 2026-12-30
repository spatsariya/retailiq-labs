"""One-step rolling-origin evaluation. Reads the reconciled gold output."""
from pathlib import Path
from statistics import mean
import json, sys
def fit(track=False):
    import pyarrow.parquet as pq
    from sklearn.ensemble import RandomForestRegressor
    allrows=pq.read_table("out/gold.parquet").to_pylist()
    r=sorted([s for s in allrows if s["store"]=="A" and s["sku"]=="CRO"],key=lambda s:s["day"])
    assert len(r)==112
    y=[s["sold"] for s in r]
    def features(i,d):
        return [d["dow"],d["holiday"],d["temp_fc"],y[i-7],mean(y[i-7:i])]
    # Days 0..83 train, 84..97 validate, 98..111 final test. Inputs use observations through i-1.
    def train(end):
        model=RandomForestRegressor(n_estimators=80,min_samples_leaf=2,random_state=47)
        return model.fit([features(i,r[i]) for i in range(7,end)],y[7:end])
    def score(start,end):
        model=train(start)
        preds=model.predict([features(i,r[i]) for i in range(start,end)])
        eligible={"mean":[mean(y[:start])]*(end-start),"seasonal":y[start-7:end-7],"forest":preds}
        return {k:round(mean([abs(float(a)-b) for a,b in zip(p,y[start:end])]),3) for k,p in eligible.items()}
    validation=score(84,98)
    winner=min(validation,key=validation.get)
    test=score(98,112)
    future={"dow":0,"holiday":0,"temp_fc":6}
    options={"mean":mean(y),"seasonal":y[-7],"forest":float(train(112).predict([features(112,future)])[0])}
    forecast=round(options[winner])
    # Exercise assumptions: six per tray and four usable carryover units.
    plan=max(0,forecast-4+5)//6*6
    summary=dict(store="A",sku="CRO",cutoff=r[-1]["day"],target="2026-11-23",validation=validation,test=test,
                 winner=winner,forecast=forecast,carry=4,bake=plan,excess_proxy=max(0,plan+4-forecast),
                 last7_waste={k:sum(d["waste"] for d in allrows if d["store"]=="A" and d["sku"]==k and d["day"]>=r[-7]["day"]) for k in ("CRO","MUF","RYE")})
    if track:
        import mlflow
        mlflow.set_tracking_uri("sqlite:///out/tracking.db")
        mlflow.set_experiment("retailiq")
        with mlflow.start_run():
            mlflow.log_params({"seed":47,"winner":winner,"test_start":r[98]["day"],"features":"dow,holiday,temp_fc,lag7,avg7"})
            mlflow.log_metrics({f"{split}_{k}":v for split,d in [("validation",validation),("test",test)] for k,v in d.items()})
            mlflow.log_dict(summary,"report.json")
    Path("out/plan.json").write_text(json.dumps(summary,indent=2))
    return summary
if __name__=="__main__":
    print(fit("--track" in sys.argv))
