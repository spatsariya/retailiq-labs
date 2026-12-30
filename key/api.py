"""Single-process, loopback teaching API. Stock resets on restart."""
import logging, os
from threading import Lock
from secrets import compare_digest
from fastapi import FastAPI, HTTPException, Header, BackgroundTasks
from pydantic import BaseModel, Field
import redis
app=FastAPI()
stock={"CRO":20,"MUF":12}
seen={}
lock=Lock()
cache=redis.Redis.from_url(os.environ["REDIS_URL"],socket_timeout=0.25,socket_connect_timeout=0.25) if os.getenv("REDIS_URL") else None

def role(key):
    for name in ("WRITER","READER"):
        secret=os.getenv(name)
        if secret and compare_digest(secret.encode(), (key or "").encode()):
            return name
    raise HTTPException(401,"Unknown key")

def cached(op,*args):
    try:
        if cache is not None:
            return getattr(cache,op)(*args)
    except redis.RedisError:
        logging.warning("Cache unavailable")
    return None

@app.get("/stock/{sku}")
def get_stock(sku: str,x_key: str=Header("")):
    role(x_key)
    with lock:
        if sku not in stock: raise HTTPException(404,"Unknown product")
        key="demo:stock:"+sku
        hit=cached("get",key)
        if hit is None:
            cached("setex",key,5,stock[sku])
        return {"sku":sku,"qty":stock[sku] if hit is None else int(hit)}

class Change(BaseModel):
    units: int=Field(gt=0,strict=True)
    event_id: str=Field(min_length=1,max_length=64)

@app.post("/stock/{sku}/reserve")
def reserve(sku: str,change: Change,jobs: BackgroundTasks,x_key: str=Header("")):
    if role(x_key)!="WRITER": raise HTTPException(403,"Read only")
    with lock:
        if sku not in stock: raise HTTPException(404,"Unknown product")
        if change.event_id in seen:
            old=seen[change.event_id]
            if old[:2]!=(sku,change.units): raise HTTPException(409,"Event ID conflict")
            return old[2]
        if stock[sku]<change.units: raise HTTPException(409,"Insufficient stock")
        stock[sku]-=change.units
        result={"sku":sku,"qty":stock[sku]}
        seen[change.event_id]=(sku,change.units,result)
        cached("delete","demo:stock:"+sku)
        jobs.add_task(logging.info,"Reserved sku=%s units=%d",sku,change.units)
        return result
