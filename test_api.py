from fastapi.testclient import TestClient
from key import api

def test_api(monkeypatch):
    monkeypatch.setenv("WRITER","w")
    monkeypatch.setenv("READER","r")
    monkeypatch.setattr(api,"cache",None)
    monkeypatch.setattr(api,"stock",{"CRO":20})
    monkeypatch.setattr(api,"seen",{})
    client=TestClient(api.app)
    path="/stock/CRO"
    assert client.get(path).status_code==401
    def post(n,key="w",event="e1"):
        return client.post(path+"/reserve",headers={"X-Key":key},json={"event_id":event,"units":n})
    assert post(3,"r").status_code==403
    assert post(0).status_code==422
    assert post(3).json()==post(3).json()=={"sku":"CRO","qty":17}
    assert post(4).status_code==409
    assert post(99,event="e2").status_code==409
    assert client.get(path,headers={"X-Key":"r"}).json()["qty"]==17
