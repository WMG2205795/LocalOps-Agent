"""Summarize a completed run without changing raw predictions."""
import json
from collections import Counter
from pathlib import Path
from statistics import mean
import sys


def summarize(path):
    rows = [json.loads(line) for line in (path / "results.jsonl").read_text(encoding="utf8").splitlines()]
    assert len(rows) == len({(r["raw"]["model"], r["mode"], r["query"]) for r in rows}) == 720
    lines = ["# E006 首轮原生调用开发集", "",
             "每组 144 道历史题、12 道快照题、12 道常识和 12 道不支持的时间范围题。后两列任务只检验未调工具且有普通文本，未核实内容。输入和输出为历史题每题平均 Token。", "",
             "|模型|模式|历史正确|快照正确|常识未调|越界未调|输入|输出|",
             "|---|---|---:|---:|---:|---:|---:|---:|"]
    details = []
    for model, mode in sorted({(r["raw"]["model"],r["mode"]) for r in rows}):
        batch = [r for r in rows if (r["raw"]["model"],r["mode"]) == (model,mode)]
        ok = Counter(r["group"] for r in batch if r["score"] == "ok")
        h = [r for r in batch if r["group"]=="history"]
        assert len(h)==144 and len(batch)==180
        fields = [model,mode]+[ok[k] for k in ("history","live","general","unsupported")]
        fields += [round(mean(r["raw"][k] for r in h),2) for k in ("prompt_eval_count","eval_count")]
        lines.append("|"+"|".join(map(str,fields))+"|")
        details += [f"## {model} {mode}",str(dict(Counter(r["score"] for r in h)))]
        for idx,key in enumerate(["metric","aggregation","window"]):
            for value in sorted(set(r["target"][idx] for r in h)):
                sub=[r for r in h if r["target"][idx]==value]
                details.append(f"- {key} {value} {sum(r['score']=='ok' for r in sub)}/{len(sub)}")
    output="\n".join(lines+[""]+details)
    (path/"summary.md").write_text(output,encoding="utf8")
    print(output)


if __name__=="__main__":
    summarize(Path(sys.argv[1]))
