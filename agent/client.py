import json
from urllib.request import Request, urlopen

OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 4096, "num_predict": 256}


def chat(model, messages, tools):
    body = dict(model=model, messages=messages, stream=False, options=OPTIONS)
    if tools:
        body["tools"] = tools
    req = Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                  {"Content-Type": "application/json"})
    with urlopen(req, timeout=120) as response:
        return json.load(response)
