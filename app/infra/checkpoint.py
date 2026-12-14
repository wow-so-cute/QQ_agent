from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from psycopg.rows import dict_row
from psycopg_pool import AsyncConnectionPool

from app.core.config import settings

checkpoint_pool = AsyncConnectionPool(
    conninfo=settings.db.checkpoint_url,
    min_size=1,
    max_size=5,
    kwargs={
        "autocommit": True,
        "prepare_threshold": 0,
        "row_factory": dict_row
    },
    open=False
)

async def init_checkpoint() -> AsyncPostgresSaver:

    await checkpoint_pool.open()
    await checkpoint_pool.wait()

    checkpointer = AsyncPostgresSaver(checkpoint_pool)
    await checkpointer.setup()
    print("Checkpointer初始化成功")
    return checkpointer

async def close_checkpoint() -> None:
    await checkpoint_pool.close()
    print("Checkpointer连接池关闭")
