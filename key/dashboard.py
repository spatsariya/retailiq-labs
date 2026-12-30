"""Local-only read model. Run after key.pipeline and key.model."""
from pathlib import Path
from fastapi import FastAPI,HTTPException
import json
from key.assistant import answer
app=FastAPI()
@app.get("/brief")
def brief():
    try:
        plan=json.loads(Path("out/plan.json").read_text())
        audit=json.loads(Path("out/audit.json").read_text())
    except (OSError,ValueError) as exc:
        raise HTTPException(503,"Snapshot unavailable") from exc
    return {"plan":plan,"audit":audit,"explanation":answer("How many croissants should I bake tomorrow?")}
