from .timed_tasks import insert_timed_task
from .mcps import load_mcp_tools
from .calendar import calendar_add, calendar_require

async def get_tools() -> list:
    mcp_tools = await load_mcp_tools()
    return [insert_timed_task, *mcp_tools, calendar_add, calendar_require]
