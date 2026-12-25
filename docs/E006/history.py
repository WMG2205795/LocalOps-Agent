from functools import partial
from .tools import REGISTRY, _tool

METRICS = {"cpu": ("cpu_pct", "CPU占用率"), "gpu": ("gpu_pct", "GPU利用率"),
           "ram": ("100*(1-ram_available_mib/ram_total_mib)", "系统内存使用率")}
OPS = {"max": "最高值", "avg": "平均值"}
WINDOWS = {"all": "全部历史", "1h": "过去一小时"}


def statistics(metric, aggregation, window):
    from database import engine
    from sqlalchemy import text
    expr = METRICS[metric][0]
    op = {"max":"MAX", "avg":"AVG"}[aggregation]
    condition = {"all":"", "1h":" AND sampled_at >= UTC_TIMESTAMP(6) - INTERVAL 1 HOUR"}[window]
    with engine.connect() as conn:
        value, samples = conn.execute(text(f"""
            SELECT {op}({expr}), COUNT({expr}) FROM system_metrics
            WHERE sampled_at < UTC_TIMESTAMP(6) {condition}
        """)).one()
    return dict(metric=metric, aggregation=aggregation, window=window, samples=samples,
                value_pct=None if value is None else round(float(value), 2))


FINE = {}
for metric, (_, label) in METRICS.items():
    for op, stat in OPS.items():
        for window, span in WINDOWS.items():
            name = f"get_{metric}_{op}_{window}"
            FINE[name] = _tool(span + label + stat, partial(statistics, metric, op, window))

FIELDS = {"metric": METRICS, "aggregation": OPS, "window": WINDOWS}
PARAM = {"get_metric_statistics": ({
    "description": "查询CPU占用率、GPU利用率或系统内存使用率的历史统计。max最高值，avg平均值，all全部历史，1h过去一小时。",
    "parameters": {"type":"object", "properties":{
        key: {"type":"string","enum":list(values)} for key,values in FIELDS.items()
    }, "required":list(FIELDS), "additionalProperties":False}}, statistics)}


def registry_for(mode):
    return {**REGISTRY, **{"fine":FINE, "param":PARAM}[mode]}


def valid(schema, args):
    props = schema.get("parameters", {}).get("properties", {})
    return isinstance(args, dict) and args.keys() == props.keys() and all(
        isinstance(value, str) and value in props[key]["enum"] for key,value in args.items())
