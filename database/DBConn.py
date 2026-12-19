"""
使用with pool.connection() as conn, conn.cursor() as cur:来获取游标
"""

import atexit
import os

from psycopg_pool import ConnectionPool

database = os.getenv("DATABASE_URL")

pool = ConnectionPool(
    conninfo=database,
    min_size=int(os.getenv("CONNPOOLMINSIZE", 2)),
    max_size=int(os.getenv("CONNPOOLMAXSIZE", 10)),
)
atexit.register(pool.close)
