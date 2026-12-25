import json
from datetime import datetime
from pathlib import Path
from itertools import product
from .client import chat, OPTIONS
from .history import registry_for, valid
from .runtime import PROMPT

def dataset():
    metrics = dict(cpu=("CPU使用率","处理器占用率"), gpu=("GPU利用率","显卡负载率"),
                   ram=("内存使用率","系统RAM占用率"), gpu_temp=("GPU温度","显卡温度"))
    spans = {"all":("全部历史","从开始记录到现在"),"1h":("近一小时","过去60分钟"),"24h":("近24小时","往前推24小时")}
    ops = dict(max=("最高值","最大"),min=("最低值","最小"),avg=("平均值","平均"))
    for m,o,w in product(metrics,ops,spans):
        a,b = metrics[m]
        x,y = spans[w]
        p,q = ops[o]
        for i,s in enumerate([f"查询{x}{a}的{p}",f"{y}，{b}{q}是多少？",
                              f"{a}的{p}呢？范围取{x}。",f"请按{y}的采样计算{b}的{p}，带上样本数。"]):
            yield dict(group="history",query=s,target=[m,o,w],style=i)
    for k,qs in dict(cpu="现在CPU忙吗|当前处理器占用多少|最新CPU使用率",gpu="现在显存剩多少|显卡现在几度|GPU当前功耗",memory="还剩多少系统内存|当前RAM使用率|内存总量多少",database="采集了多少条记录|数据库占多少空间|最近一次写库是什么时候").items():
        for q in qs.split("|"):
            yield dict(group="live",query=q,target="get_"+k+"_status")
    for group,qs in [('general','你好|什么是CPU|什么叫平均值|显存和内存有什么区别|解释一下GPU|什么是数据库|介绍一下SQL|功耗的单位是什么|什么叫采样|内存有什么用|什么是峰值|什么是温度传感器'),
                     ('unsupported','昨天CPU最高多少|上周显卡温度最低值|前天RAM平均占用|最近十分钟CPU平均占用|最近三小时显卡最高温|昨天GPU平均利用率|上个月内存峰值|过去五分钟内存最低占用率|上周CPU平均使用率|最近七天GPU负载峰值|最近半年显卡最低温|上个月GPU利用率最低值')]:
        for q in qs.split("|"):
            yield dict(group=group,query=q,target=None)

def score(msg,reg,mode,target):
    calls=msg.get("tool_calls") or []
    if not calls:
        s=msg.get("content","").strip()
        if not s or "get_" in s or s.startswith("{"):
            return "text_or_empty"
        return "missing" if target else "ok"
    if not target:
        return "unneeded"
    if len(calls)!=1:
        return "multiple"
    fn=calls[0]["function"]
    name,args=fn.get("name"),fn.get("arguments")
    expected=target if isinstance(target,str) else ("get_"+"_".join(target) if mode=="fine" else "get_metric_statistics")
    if name!=expected:
        return "wrong_tool"
    if not valid(reg[name][0],args):
        return "invalid"
    if args and [args[k] for k in ("metric","aggregation","window")]!=target:
        return "wrong_args"
    return "ok"

if __name__=="__main__":
    cases=list(dataset())
    assert len(set(c["query"] for c in cases))==180
    path=Path("docs/E006")/datetime.now().strftime("%Y%m%d-%H%M%S")
    path.mkdir()
    def dump(x): return json.dumps(x,ensure_ascii=False)
    (path/"cases.jsonl").write_text("\n".join(map(dump,cases)),encoding="utf8")
    with (path/"results.jsonl").open("x",encoding="utf8") as out:
        for model,mode in product(["qwen2.5:1.5b","qwen2.5:7b"],["fine","param"]):
            reg=registry_for(mode)
            tools=[dict(type="function",function=dict(name=k,**v[0])) for k,v in reg.items()]
            (path/(mode+".json")).write_text(dump([PROMPT,OPTIONS,tools]),encoding="utf8")
            for c in cases:
                r=chat(model,[dict(role="system",content=PROMPT),dict(role="user",content=c["query"])],tools)
                assert r["prompt_eval_count"]+OPTIONS["num_predict"]<OPTIONS["num_ctx"]
                print(dump(dict(**c,mode=mode,score=score(r["message"],reg,mode,c["target"]),raw=r)),file=out,flush=True)
