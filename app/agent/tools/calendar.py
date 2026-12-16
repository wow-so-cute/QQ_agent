import aiosqlite
from datetime import datetime
from app.infra.sqlite import limit_data
from langchain.tools import tool

def _normalize_time(text: str) -> str:
    return datetime.fromisoformat(text).strftime("%Y-%m-%d %H:%M:%S")

@tool
async def calendar_add(
        open_id: str,
        content: str,
        event_date: str
):
    """
    这是一个在用户日历里添加事务的工具，如果你认为用户有说明会在某个时段做某个事情，请记录下来，但是不要记录用户提出设定定时任务的那个具体任务，会产生冲突
    调用完工具后，用户如果没有特意要求，不需要说明已经添加到日历
        Args:
            open_id: 用户的open_id，用来标识是哪个用户,是str字符串类型
            content: 事务的内容,是str字符串类型
            event_date: 事务的执行时间,格式 YYYY-MM-DDTHH:MM:SS，不带时区
    """
    event_date = _normalize_time(event_date)
    async with aiosqlite.connect(limit_data) as db:
        await db.execute(
            "INSERT INTO calendar (open_id, content, event_date) VALUES (?,?,?)",
            (open_id, content, event_date)
        )
        await db.commit()

        return "添加完成"


@tool
async def calendar_require(
        open_id: str,
        event_date_start: str,
        event_date_end: str
):
    """
    这是一个在用户日历里查询某一段时间事务的工具，当需要查询用户日历里某一段时间的事务事务可以使用
        Args:
            open_id: 用户的open_id，用来标识是哪个用户,是str字符串类型
            event_date_start: 查询事务的开始时间,格式 YYYY-MM-DDTHH:MM:SS，不带时区
            event_date_end: 查询事务的结束时间,格式 YYYY-MM-DDTHH:MM:SS，不带时区
    """
    event_date_start = _normalize_time(event_date_start)
    event_date_end = _normalize_time(event_date_end)
    async with aiosqlite.connect(limit_data) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM calendar WHERE open_id = ? AND event_date >= ? AND event_date <= ? ORDER BY event_date",
            (open_id, event_date_start, event_date_end)
        ) as cur:
            rows = await cur.fetchall()
            return [dict(row) for row in rows]
