"""
这个部分负责直接读取设备的相关数据
"""
import json

from datetime import datetime, timezone

import pynvml
import psutil


def gpu_snapshot():

    initialized = False

    try:
        # 初始化 NVML
        pynvml.nvmlInit()
        initialized = True

        # 获取 GPU 数量
        device_count = pynvml.nvmlDeviceGetCount()

        gpu_list = []

        for i in range(device_count):

            # 获取 GPU 设备句柄
            handle = pynvml.nvmlDeviceGetHandleByIndex(i)

            # 获取 GPU 名称
            name = pynvml.nvmlDeviceGetName(handle)

            # 获取显存信息
            memory = pynvml.nvmlDeviceGetMemoryInfo(handle)

            # 获取 GPU 利用率
            utilization = pynvml.nvmlDeviceGetUtilizationRates(
                handle
            )

            # 获取 GPU 温度
            try:
                temperature = pynvml.nvmlDeviceGetTemperature(
                    handle,
                    pynvml.NVML_TEMPERATURE_GPU
                )
            except pynvml.NVMLError:
                temperature = None

            # 获取 GPU 功耗
            try:
                power = pynvml.nvmlDeviceGetPowerUsage(
                    handle
                ) / 1000
            except pynvml.NVMLError:
                power = None

            gpu_data = {
                "name": name,
                "total_mib": memory.total // 1024**2,
                "used_mib": memory.used // 1024**2,
                "utilization_pct": utilization.gpu,
                "temperature_c": temperature,
                "power_w": power
            }

            gpu_list.append(gpu_data)

        return gpu_list

    except pynvml.NVMLError as exc:

        return {
            "error": type(exc).__name__
        }

    finally:

        if initialized:
            pynvml.nvmlShutdown()


def snapshot():
    cpu = psutil.cpu_percent(interval=1)
    mem = psutil.virtual_memory()
    return {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "cpu_pct": cpu,
        "memory": {"total_mib": mem.total // 2**20, "available_mib": mem.available // 2**20},
        "gpus": gpu_snapshot(),
    }


if __name__ == "__main__":
    print(json.dumps(snapshot(), indent=2))
