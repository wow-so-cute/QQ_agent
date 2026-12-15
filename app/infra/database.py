from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.core.config import settings

db_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1,
    max_size=20,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0,
        "row_factory": dict_row
    },
    open=False
)

async def init_db():
    await db_pool.open()
    await db_pool.wait()
    print("数据库连接成功")

async def close_db():
    await db_pool.close()
    print("数据库连接关闭")
