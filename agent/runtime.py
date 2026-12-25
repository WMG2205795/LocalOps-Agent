import json
from time import perf_counter
from .client import chat
from .tools import REGISTRY
from .history import valid

PROMPT = """你是 LocalOps。查询本机当前负载或数据库采集情况时必须调用合适的工具一次，不得编造。常识直接回答。支持全部历史、近24小时或近一小时的CPU、GPU、内存使用率及显卡温度最高值、最低值和均值。历史统计说明样本数，不支持的时间范围不调用。
根据工具结果用中文简答，只回答所问字段。最新快照说明采样距今秒数。非 recent 时不能推断当前状态。null 表示未知。"""


def run(query, model, invoke=chat, registry=REGISTRY):
    tools = [{"type":"function", "function":dict(name=k, **v[0])} for k,v in registry.items()]
    messages = [{"role":"system","content":PROMPT},{"role":"user","content":query}]
    trace = dict(model=model, query=query, steps=[], status="error")

    def ask(schemas):
        start = perf_counter()
        response = invoke(model, messages, schemas)
        msg = response["message"]
        trace["steps"].append(dict(message=msg, elapsed_ms=round((perf_counter()-start)*1000),
            input_tokens=response.get("prompt_eval_count"), output_tokens=response.get("eval_count"),
            done_reason=response.get("done_reason")))
        return msg

    try:
        first = ask(tools)
        calls = first.get("tool_calls") or []
        if not calls:
            content = first.get("content") or ""
            try:
                proposed = json.loads(content)
            except ValueError:
                proposed = None
            if isinstance(proposed, dict) and "name" in proposed:
                return dict(trace, status="text_call", proposed=proposed,
                            answer="模型仅输出文本 JSON，未产生原生工具请求。")
            return dict(trace, status="no_call", answer=content)
        if not isinstance(calls,list) or len(calls)!=1:
            return dict(trace, status="rejected")
        fn = calls[0]["function"]
        name = fn.get("name")
        if name not in registry or not valid(registry[name][0], fn.get("arguments")):
            return dict(trace, status="rejected")
        trace["tool"] = name
        result = registry[name][1](**fn["arguments"])
        evidence = json.dumps(result, ensure_ascii=False, default=str)
        trace["evidence"] = json.loads(evidence)
        messages.extend([first, {"role":"tool","tool_name":name,"content":evidence}])
        final = ask(None)
        if final.get("tool_calls") or not final.get("content"):
            return dict(trace, status="invalid_final")
        return dict(trace, status="executed", answer=final["content"])
    except Exception as exc:
        # Never expose database connection strings or request bodies in logs.
        return dict(trace, error=type(exc).__name__)



