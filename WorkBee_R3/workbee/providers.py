import json
import os
import urllib.request
import urllib.error

PROVIDERS = {
    "chatgpt": ("https://api.openai.com/v1/chat/completions", "OPENAI_API_KEY", "max_completion_tokens"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai/chat/completions", "GEMINI_API_KEY", "max_tokens"),
    "grok": ("https://api.x.ai/v1/chat/completions", "XAI_API_KEY", "max_tokens"),
}


class ProviderError(RuntimeError):
    pass


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


class API:
    def __init__(self, name, config, timeout, opener=None):
        self.name = name
        self.config = config
        self.timeout = timeout
        self.opener = opener or urllib.request.build_opener(NoRedirect(), urllib.request.ProxyHandler({}))

    def ask(self, system, prompt):
        url, env, token_field = PROVIDERS[self.name]
        key = os.environ.get(env)
        if not key or not self.config["model"]:
            raise ProviderError(f"{self.name}: API-avain tai mallinimi puuttuu")
        payload = {"model": self.config["model"], token_field: self.config["max_tokens"],
                   "messages": [{"role": "system", "content": system},
                                {"role": "user", "content": prompt}]}
        req = urllib.request.Request(url, json.dumps(payload).encode(),
                                    {"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            with self.opener.open(req, timeout=self.timeout) as response:
                raw = response.read(2*1024*1024+1)
            if len(raw) > 2*1024*1024:
                raise ProviderError("API-vastaus liian suuri")
            data = json.loads(raw)
            choice = data["choices"][0]
            text = choice["message"]["content"]
            if choice.get("finish_reason") not in ("stop", None) or not isinstance(text, str) or not text.strip():
                raise ProviderError("API-vastaus kesken tai tyhjä")
            return text, data.get("usage", {})
        except urllib.error.HTTPError as e:
            # Never include headers, request or server error body in logs.
            raise ProviderError(f"{self.name}: HTTP {e.code}; työ tauotettu, ei automaattista uusintaa") from None
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            raise ProviderError(f"{self.name}: {type(e).__name__}; yhteys/vastaus epäonnistui") from None


class Mock:
    def __init__(self, name):
        self.name = name

    def ask(self, system, prompt):
        if system.startswith("PLAN"):
            return json.dumps({"summary": "Simuloitu koe", "actions": [
                {"op":"WRITE", "path":"demo.py", "content":"assert sum([2, 3]) == 5\nprint('WORKBEE_OK')\n"},
                {"op":"COPY", "src":"demo.py", "dest":"copy.py"},
                {"op":"READ", "path":"copy.py"},
                {"op":"EXEC", "argv":["python3","demo.py"]}]}), {}
        if system.startswith("REVIEW"):
            return "Simuloitu tarkastus: testitulos vastaanotettu.", {}
        return f"{self.name}: Ehdotan yksinkertaista, mitattavaa koetta.", {}
