"""Client for explicitly configured loopback inference servers, no cloud keys."""
import json
import urllib.request
import urllib.error
from .providers import NoRedirect

class LocalModel:
    def __init__(self, port, model, timeout=90, max_tokens=4096, opener=None):
        if type(port) is not int or not 1<=port<=65535:
            raise ValueError("Paikallinen mallipalvelimen portti virheellinen")
        if not isinstance(model,str) or not model.strip() or len(model)>200 or any(ord(c)<32 for c in model):
            raise ValueError("Paikallisen mallin nimi puuttuu")
        if model.lower().endswith(":cloud") or model.lower().endswith("-cloud"):
            raise ValueError("Pilvimallit eivät kuulu paikalliseen tilaan")
        self.url=f"http://127.0.0.1:{port}/v1/chat/completions"
        self.model=model;self.timeout=timeout;self.max_tokens=max_tokens
        self.opener=opener or urllib.request.build_opener(NoRedirect(),urllib.request.ProxyHandler({}))

    def ask(self,prompt,phase):
        payload={"model":self.model,"messages":[{"role":"user","content":prompt}],
                 "max_tokens":self.max_tokens,"stream":False}
        req=urllib.request.Request(self.url,json.dumps(payload).encode(),
                                    {"Content-Type":"application/json"})
        try:
            with self.opener.open(req,timeout=self.timeout) as r:
                raw=r.read(2*1024*1024+1)
            if len(raw)>2*1024*1024:raise ValueError("Vastaus liian suuri")
            data=json.loads(raw);choice=data["choices"][0];answer=choice["message"]["content"]
            if choice.get("finish_reason") not in ("stop",None) or not isinstance(answer,str) or not answer.strip():
                raise ValueError("Vajaa tai tyhjä vastaus")
            return answer
        except urllib.error.HTTPError as e:
            raise RuntimeError(f"Paikallinen mallipalvelin: HTTP {e.code}") from None
        except (OSError,ValueError,TypeError,KeyError,IndexError) as e:
            raise RuntimeError(f"Paikallinen mallipalvelin: {type(e).__name__}; tarkista malli, portti ja vastaus") from None
