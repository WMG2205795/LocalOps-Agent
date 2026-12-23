import argparse
import json
from pathlib import Path
from datetime import datetime, timezone
from .runtime import run
from .history import registry_for
from .client import OPTIONS

MODELS = ["qwen2.5:1.5b", "qwen2.5:7b"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?")
    parser.add_argument("--model", default=MODELS[0])
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--log", action="store_true", help="Save full local traces including user input")
    parser.add_argument("--mode", choices=["fine","param"], default="fine")
    args = parser.parse_args()
    while True:
        query = args.query or input("LocalOps > ").strip()
        if query in ("/exit", "/quit"):
            break
        if not query:
            continue
        for model in MODELS if args.compare else [args.model]:
            trace = run(query, model, registry=registry_for(args.mode))
            trace["mode"] = args.mode
            trace.update(options=OPTIONS, utc=datetime.now(timezone.utc).isoformat())
            print(model, trace["status"], trace.get("tool",""), trace.get("error",""))
            if "evidence" in trace:
                print("SQL", trace["evidence"])
            else:
                print("未执行 SQL，以下内容未经设备数据核验")
            print(trace.get("answer",""))
            print("tokens (in,out)", [(s["input_tokens"],s["output_tokens"]) for s in trace["steps"]])
            if args.log:
                Path("logs").mkdir(exist_ok=True)
                with open("logs/agent.log","a",encoding="utf-8") as f:
                    print(json.dumps(trace,ensure_ascii=False),file=f)
        if args.query is not None:
            break


if __name__ == "__main__":
    main()

