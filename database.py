"""
这个模块作用于链接数据库以及我们的python设备读取代码 以便于我们将读取到的数据自动化的写入SQL中
"""

import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL


load_dotenv()


database_url = URL.create(
    drivername="mysql+pymysql",
    username=os.environ["DB_USER"],
    password=os.environ["DB_PASSWORD"],
    host=os.environ["DB_HOST"],
    port=int(os.environ["DB_PORT"]),
    database=os.environ["DB_NAME"],
    query={"charset": "utf8mb4"}
)


engine = create_engine(
    database_url,
    pool_pre_ping=True,
    pool_recycle=1800,
    pool_size=3,
    max_overflow=2,
    echo=False
)


if __name__ == "__main__":

    with engine.connect() as conn:

        result = conn.execute(
            text("SELECT VERSION(), DATABASE()")
        )

        print(result.fetchone())