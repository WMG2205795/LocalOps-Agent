"""
这个部分负责将collector采集的数据写入数据库中
"""

from datetime import datetime, timezone

from sqlalchemy import text

from database import engine

#先编写INSERT语句

INSERT_METRICS = text("""
    INSERT INTO system_metrics (
        sampled_at,
        cpu_pct,
        ram_total_mib,
        ram_available_mib,
        gpu_pct,
        gpu_temp_c,
        gpu_power_w,
        vram_total_mib,
        vram_used_mib,
        gpu_error
    )
    VALUES (
        :sampled_at,
        :cpu_pct,
        :ram_total_mib,
        :ram_available_mib,
        :gpu_pct,
        :gpu_temp_c,
        :gpu_power_w,
        :vram_total_mib,
        :vram_used_mib,
        :gpu_error
    )
""")

#将采集数据变成数据库格式

def parse_metrics(data: dict) -> dict:

    memory = data["memory"]
    gpus = data["gpus"]

    sampled_at = datetime.fromisoformat(
        data["timestamp"]
    ).astimezone(timezone.utc).replace(tzinfo=None)

    if isinstance(gpus, list) and gpus:

        gpu = gpus[0]

        gpu_pct = gpu["utilization_pct"]
        vram_total = gpu["total_mib"]
        vram_used = gpu["used_mib"]

        gpu_temp = gpu.get("temperature_c")
        gpu_power = gpu.get("power_w")

        gpu_error = None

    else:

        gpu_pct = None
        vram_total = None
        vram_used = None

        gpu_temp = None
        gpu_power = None

        gpu_error = (
            gpus.get("error", "UnknownError")
            if isinstance(gpus, dict)
            else "NoGPU"
        )

    return {
        "sampled_at": sampled_at,
        "cpu_pct": data["cpu_pct"],
        "ram_total_mib": memory["total_mib"],
        "ram_available_mib": memory["available_mib"],
        "gpu_pct": gpu_pct,
        "gpu_temp_c": gpu_temp,
        "gpu_power_w": gpu_power,
        "vram_total_mib": vram_total,
        "vram_used_mib": vram_used,
        "gpu_error": gpu_error
    }
# 执行数据库的写入
def save_system_metrics(data: dict) -> None:

    params = parse_metrics(data)

    with engine.begin() as conn:

        conn.execute(
            INSERT_METRICS,
            params
        )

if __name__ == "__main__":

    from collector import snapshot

    data = snapshot()

    save_system_metrics(data)

    print("System metrics saved successfully.")