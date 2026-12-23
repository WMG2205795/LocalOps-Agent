"""LocalOps read-only tool demo. Run from the project directory."""
import argparse
import json
from urllib.request import Request, urlopen

from sqlalchemy import text
from database import engine


def get_database_status():
    with engine.connect() as conn:
        row = conn.execute(text("""
            SELECT COUNT(*) AS records, MAX(sampled_at) AS latest_utc,
                   TIMESTAMPDIFF(SECOND, MAX(sampled_at), UTC_TIMESTAMP(6)) AS age_seconds
            FROM system_metrics
        """)).mappings().one()
        size = conn.execute(text("""
            SELECT SUM(data_length + index_length)
            FROM information_schema.tables
            WHERE table_schema = DATABASE() AND table_type = 'BASE TABLE'
        """)).scalar_one()
    age = row["age_seconds"]
    return dict(records=row["records"], latest_utc=str(row["latest_utc"]) if age is not None else None,
                age_seconds=age, visible_tables_KiB_est=int(size)/1024 if size is not None else None,
                freshness="无记录" if age is None else "时钟异常" if age < 0 else
                          "近期有写入" if age <= 90 else "超过90秒未写入")


NAME = "get_database_status"
TOOLS = [{"type": "function", "function": {
    "name": NAME, "description": "查询LocalOps监控记录条数、最近写入时间、采集是否正常、数据库表估计占用。只读，无需参数。",
    "parameters": {"type": "object", "properties": {}, "required": []}
}}]


def chat(model, messages, tools=None):
    body = dict(model=model, messages=messages, stream=False,
                options=dict(temperature=0, num_ctx=2048, num_predict=180))
    if tools and model.endswith("1.5b"):
        body["format"] = {"type":"object","properties":{"need_database_status":{"type":"boolean"}},"required":["need_database_status"]}
        body["messages"] = [{"role":"system","content":"是否需要查询监控数据库的实时记录数、占用或写入状态？常识问题为false，查询实时数据库状态为true。"}, messages[-1]]
    elif tools:
        body["tools"] = tools
    req = Request("http://127.0.0.1:11434/api/chat", json.dumps(body).encode(),
                  {"Content-Type": "application/json"})
    with urlopen(req, timeout=120) as response:
        result = json.load(response)
    print("tokens in/out:", result.get("prompt_eval_count"), result.get("eval_count"))
    return result["message"]


def run(query, model):
    messages = [
        {"role": "system", "content": "You have access to get_database_status. For any question about LocalOps records, database size or collection freshness, always call get_database_status with {} first. For general knowledge answer directly in Chinese. Never modify data."},
        {"role": "user", "content": query}]
    answer = chat(model, messages, TOOLS)
    calls = answer.get("tool_calls") or []
    if model.endswith("1.5b"):
        action = json.loads(answer["content"])["need_database_status"]
        if type(action) is not bool:
            return "无效决策"
        if action is False:
            return chat(model, messages[1:])["content"]
        calls = [{"function":{"name":NAME,"arguments":{}}}]
        messages = [{"role":"system","content":"根据给出的查询结果简洁作答。"}, messages[-1]]
    if not calls:
        print("未调用工具，以下回答未经数据库核验")
        return answer["content"]
    fn = calls[0]["function"]
    print("模型请求", fn)
    if len(calls) != 1 or fn.get("name") != NAME or fn.get("arguments") != {}:
        return "拒绝执行未知、重复或带参数的请求。"
    data = get_database_status()
    evidence = json.dumps(data, ensure_ascii=False)
    print("MySQL", evidence)
    messages.extend([answer, {"role": "tool", "tool_name": NAME, "content": evidence},
                     {"role": "user", "content": "依据以上工具结果用中文回答原问题，时间为UTC，空间是可见表估计值。不要推断进程状态。"}])
    if model.endswith("1.5b"):
        messages = messages[:2] + [{"role":"user","content":"查询结果 "+evidence+"。中文简答，直接引用记录数、最近写入状态与估算空间KiB。"}]
    return chat(model, messages)["content"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?", default="LocalOps 现在有多少条监控记录？最近还有写入吗？数据库占用多少空间？")
    parser.add_argument("--model", default="qwen2.5:1.5b", choices=["qwen2.5:1.5b", "qwen2.5:7b"])
    args = parser.parse_args()
    print(run(args.query, args.model))




