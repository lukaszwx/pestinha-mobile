"""Teste de integração do adaptador com o núcleo Python real (sem Qt)."""
import os,sys,tempfile,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent.parent))
with tempfile.TemporaryDirectory() as tmp:
    os.environ["PESTINHA_MEMORY"]=tmp
    import adapter
    state=json.loads(adapter.tick(json.dumps({"action":"caress","channels":{"CARESS":1},"pressed":False})))
    assert state["neurons"]>0 and state["mood"]=="contente",state
    assert "tom" in state and "protesto" in state
    state=json.loads(adapter.tick(json.dumps({"action":"corner","channels":{}})))
    assert state["preso"]
    state=json.loads(adapter.tick(json.dumps({"action":"release","channels":{}})))
    assert not state["preso"]
    snapshot=adapter.save()
    adapter.restore(snapshot)
    assert "brain" in json.loads(snapshot)
    print("Integração neural: OK")
