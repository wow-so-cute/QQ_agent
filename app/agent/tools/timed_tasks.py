from datetime import datetime

from app.infra.database import db_pool
from langchain.tools import tool


@tool
async def insert_timed_task(
        open_id: str,
        task_content: str,
        next_at_time: datetime,
        if_circulate: bool,
        if_carry: bool,
):
    """
        这是一个用来新建定时任务的工具，如果用户有需要新建一个定时任务的意图，可以使用这个工具
        Args:
            open_id: 用户的open_id，用来标识是哪个用户,是str字符串类型
            task_content: 定时任务的内容,是str字符串类型
            next_at_time: 定时任务的执行时间,格式 YYYY-MM-DDTHH:MM:SS，不带时区
            if_circulate: 定时任务是否循环执行,是bool类型，只能填True或False
            if_carry: 定时任务是否开启,是bool类型，只能填True或False
        """
    if next_at_time.tzinfo is not None:
        next_at_time = next_at_time.astimezone().replace(tzinfo=None)
    async with db_pool.connection() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                """
                INSERT INTO timed_tasks (open_id, task_content, next_at_time, if_circulate, if_carry)
                VALUES (%s, %s, %s, %s, %s)
                RETURNING *
                """,
                (open_id, task_content, next_at_time, if_circulate, if_carry)
            )
            return await cur.fetchone()

