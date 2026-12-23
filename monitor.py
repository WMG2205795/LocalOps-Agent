"""
这个部分负责将collector，repository部分进行对接，持续性的将采集到的数据写入数据库中
"""

import time
import logging

from collector import snapshot
from repository import save_system_metrics


INTERVAL = 30 # 30s读取一次


from pathlib import Path
from logging.handlers import RotatingFileHandler

LOG_DIR = Path(__file__).resolve().parent / "logs"

LOG_DIR.mkdir(exist_ok=True)


# 用logging模块来记录日志，方便我们查看程序开机自动运行情况
handler = RotatingFileHandler(
    LOG_DIR / "monitor.log",
    maxBytes=5 * 1024 * 1024,
    backupCount=3,
    encoding="utf-8"
)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    handlers=[handler]
)

def run_monitor():

    logging.info("LocalOps Collector started")

    while True:

        start = time.monotonic()

        try:
            data = snapshot()

            save_system_metrics(data)

            logging.info(
                "Saved | CPU: %.2f%%",
                data["cpu_pct"]
            )

        except Exception:
            logging.exception(
                "Failed to save system metrics"
            )

        elapsed = time.monotonic() - start

        sleep_time = max(
            1,
            INTERVAL - elapsed
        )

        time.sleep(sleep_time)


if __name__ == "__main__":

    try:
        run_monitor()

    except KeyboardInterrupt:
        logging.info("Collector stopped")