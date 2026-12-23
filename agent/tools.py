from sqlalchemy import text


def system_status():
    from database import engine
    with engine.connect() as conn:
        row = conn.execute(text("""
            SELECT sampled_at, TIMESTAMPDIFF(SECOND,sampled_at,UTC_TIMESTAMP(6)) age_s,
                   cpu_pct, ram_total_mib, ram_available_mib, gpu_pct,
                   vram_used_mib, vram_total_mib, gpu_temp_c, gpu_power_w, gpu_error
            FROM system_metrics ORDER BY sampled_at DESC LIMIT 1
        """)).mappings().first()
        count, size = conn.execute(text("""
            SELECT (SELECT COUNT(*) FROM system_metrics), SUM(data_length+index_length)
            FROM information_schema.tables
            WHERE table_schema=DATABASE() AND table_type='BASE TABLE'
        """)).one()
    data = dict(records=count, visible_tables_est_kib=None if size is None else int(size)/1024)
    if not row:
        return dict(data, status="no_samples")
    age = row["age_s"]
    data.update(row)
    data["sampled_at"] = row["sampled_at"].isoformat() + "Z"
    data["status"] = "recent" if 0 <= age <= 90 else "stale_or_clock_error"
    return data


# Each entry pairs a public schema with a private executor.
REGISTRY = {
    "get_system_status": (
        {"description": "查询本机最近一次采样的CPU、内存、GPU、显存、温度和功耗，以及LocalOps记录数、可见表估计空间和写入时间。无参数。",
         "parameters": {"type": "object", "properties": {}, "required": [], "additionalProperties": False}},
        system_status)
}
