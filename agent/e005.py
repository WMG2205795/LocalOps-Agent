import json
from pathlib import Path
from .client import chat
from .runtime import PROMPT
from .history import registry_for, valid


def score(msg, reg, mode, target):
    calls = msg.get("tool_calls") or []
    if not calls:
        if "name" in (msg.get("content") or ""):
            return "text_call"
        return "missing" if target else "ok"
    if len(calls) != 1:
        return "multiple"
    fn = calls[0]["function"]
    name, args = fn.get("name"), fn.get("arguments")
    if name not in reg or not valid(reg[name][0],args):
        return "invalid"
    if not target:
        return "unneeded"
    expected = "get_" + "_".join(target) if mode == "fine" else "get_metric_statistics"
    if name != expected:
        return "wrong_tool"
    if mode == "param" and [args[k] for k in ("metric","aggregation","window")] != target:
        return "wrong_args"
    return "ok"


def main():
    cases = [json.loads(line) for line in Path("docs/e005.jsonl").read_text(encoding="utf-8-sig").splitlines()]
    with open("docs/e005-results.jsonl","w",encoding="utf8") as out:
        for model in ["qwen2.5:1.5b","qwen2.5:7b"]:
            for mode in ["fine","param"]:
                reg = registry_for(mode)
                tools = [dict(type="function",function=dict(name=k,**v[0])) for k,v in reg.items()]
                for case in cases:
                    messages = [dict(role="system",content=PROMPT),dict(role="user",content=case["query"])]
                    r = chat(model,messages,tools)
                    msg = r["message"]
                    verdict = score(msg,reg,mode,case["target"])
                    row = dict(**case,model=model,mode=mode,verdict=verdict,message=msg,
                               tokens_in=r.get("prompt_eval_count"),tokens_out=r.get("eval_count"))
                    print(json.dumps(row,ensure_ascii=False),file=out,flush=True)


if __name__ == "__main__":
    main()
