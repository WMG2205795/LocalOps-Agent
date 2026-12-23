"""Read-only queries. Column names come exclusively from the constants below."""
from decimal import Decimal
from sqlalchemy import text

CPU = ("cpu_pct",)
RAM = ("ram_total_mib", "ram_available_mib")
GPU = ("gpu_pct", "vram_used_mib", "vram_total_mib", "gpu_temp_c", "gpu_power_w", "gpu_error")


def _normalize(row):
    if not row:
        return {"status": "no_samples"}
    data = {k: float(v) if isinstance(v, Decimal) else v for k, v in row.items()}
    data["sampled_at"] = row["sampled_at"].isoformat() + "Z"
    data["status"] = "recent" if 0 <= row["age_s"] <= 90 else "stale_or_clock_error"
    if "ram_total_mib" in data:
        used = data["ram_total_mib"] - data["ram_available_mib"]
        data["ram_used_pct"] = round(100 * used / data["ram_total_mib"], 2)
    if "vram_total_mib" in data:
        total, used = data["vram_total_mib"], data["vram_used_mib"]
        data["vram_free_mib"] = None if None in (total, used) else total - used
    return data


def _latest(columns):
    from database import engine
    query = text(f"""
        SELECT sampled_at, TIMESTAMPDIFF(SECOND,sampled_at,UTC_TIMESTAMP(6)) age_s,
               {", ".join(columns)}
        FROM system_metrics ORDER BY sampled_at DESC LIMIT 1
    """)
    with engine.connect() as conn:
        return _normalize(conn.execute(query).mappings().first())


def cpu_status():
    return _latest(CPU)


def memory_status():
    return _latest(RAM)


def gpu_status():
    return _latest(GPU)


def system_status():
    return _latest(CPU + RAM + GPU)


def database_status():
    from database import engine
    with engine.connect() as conn:
        row = conn.execute(text("""
            SELECT COUNT(*) AS records, MAX(sampled_at) AS sampled_at,
                   TIMESTAMPDIFF(SECOND, MAX(sampled_at), UTC_TIMESTAMP(6)) AS age_s
            FROM system_metrics
        """)).mappings().one()
        size = conn.execute(text("""
            SELECT SUM(data_length+index_length) FROM information_schema.tables
            WHERE table_schema=DATABASE() AND table_type='BASE TABLE'
        """)).scalar_one()
    data = _normalize(row if row["records"] else None)
    data.update(records=row["records"], visible_tables_est_kib=None if size is None else int(size)/1024)
    return data


def _tool(description, executor):
    params = {"type":"object", "properties":{}, "required":[], "additionalProperties":False}
    return {"description":description, "parameters":params}, executor


REGISTRY = {
    "get_cpu_status": _tool("只查当前 CPU 处理器使用率。", cpu_status),
    "get_memory_status": _tool("只查系统内存 RAM 总量、可用量和使用率，不含显存。", memory_status),
    "get_gpu_status": _tool("查显卡 GPU 负载、显存 VRAM、温度和功耗。", gpu_status),
    "get_database_status": _tool("查 LocalOps 采集记录数、最新采样时间和可见表估计空间，不能确认进程存活。", database_status),
    "get_system_status": _tool("整机概览或同时查询多种硬件。单项请选专用工具。不含数据库统计。", system_status),
}
