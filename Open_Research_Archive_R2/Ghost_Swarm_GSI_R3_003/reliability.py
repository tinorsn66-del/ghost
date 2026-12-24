"""Experimental, offline. Only deterministic fixture signatures; no real provider credential handling."""
import hashlib,hmac,json,sqlite3,sys,uuid,os
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parent/"baseline"))
from swarm_r3 import R3
from transport import DurableTransport,Request,FixtureTransport,PROVIDERS,canon,sha
def require(condition,reason):
 if not condition: raise ValueError(reason)
class FixtureIdentity:
 """Public deterministic test-only HMAC keys. They do NOT identify real AI providers."""
 def __init__(self):self.keys={p:hashlib.sha256(("PUBLIC TEST KEY ONLY:"+p).encode()).digest() for p in PROVIDERS}
 def sign(self,request,result):
  require(result.state=="received" and request.provider==result.provider and request.request_id==result.request_id and request.conversation==result.conversation,"address/state")
  e={"schema":1,"kind":"simulation","provider":request.provider,"request_id":request.request_id,"conversation":request.conversation,"epoch":request.epoch,"response_id":result.response_id,"result_sha256":sha(result.body)}
  return {**e,"mac":hmac.new(self.keys[request.provider],canon(e).encode(),"sha256").hexdigest()}
 def verify(self,request,result,envelope):
  try:
   expect=self.sign(request,result)
   require(isinstance(envelope,dict) and set(envelope)==set(expect),"envelope")
   require(envelope["kind"]=="simulation" and isinstance(envelope["mac"],str),"fixture-only")
   mac=envelope["mac"];payload={k:v for k,v in envelope.items() if k!="mac"}
   require(payload=={k:v for k,v in expect.items() if k!="mac"},"binding")
   return hmac.compare_digest(mac,expect["mac"])
  except (ValueError,TypeError,KeyError,AttributeError,RecursionError):return False
class AuthFixtureTransport(DurableTransport):
 def verified_accept(self,r,result,envelope):
  if not FixtureIdentity().verify(r,result,envelope):return "auth_rejected"
  return super().accept(r,result)
 # Deliberately disable inherited ungated acceptance in this experimental interface.
 def accept(self,*args,**kwargs):raise PermissionError("use verified_accept for authenticated fixture")
class SafeR3(R3):
 def safe_export(self,tid):
  """Fail closed for root and all transitive ancestors, including pending re-review."""
  with self.tx():
   t=self.get(tid)
   if not t or t["state"]!="complete" or self.is_quarantined(tid) or self.blocked_dependency(tid):return None
   return {"task":tid,"kind":"simulation","outcome":json.loads(t["outcome"]),"sha256":t["outcome_hash"]}
 def startup(self,tick):
  """Exclusive startup only; recover already-quarantined dependency closure and lease expiry."""
  with self.tx():
   roots=[r[0] for r in self.db.execute("SELECT DISTINCT root FROM quarantine")]
   for root in roots:self._quarantine(root,tick,"startup quarantine closure")
   self.db.execute("INSERT OR IGNORE INTO born SELECT id,? FROM task",(tick,))
  return self.expire(tick)
