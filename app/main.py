import uvicorn
from fastapi import FastAPI
from app.core.config import settings
from contextlib import asynccontextmanager
from app.core.basic import Basic
from app.core.websocket import run_ws
from app.agent.agent import create_qq_agent
from app.infra.checkpoint import init_checkpoint,close_checkpoint
import httpx
import asyncio

@asynccontextmanager
async def lifespan(app: FastAPI):
    print("开启QQ机器人服务连接")
    try:
        app.state.client = httpx.AsyncClient(timeout=60)
        app.state.access_token = await Basic(app).get_session_token()
        app.state.checkpointer = await init_checkpoint()
        app.state.agent = await create_qq_agent(app.state.checkpointer)
        asyncio.create_task(run_ws(app))
        yield
    finally:
        await close_checkpoint()
        print("关闭连接")

app = FastAPI(
    title=settings.app.name,
    debug=settings.app.debug,
    lifespan=lifespan,
)

import sys
"""
Windows 下 Psycopg 的异步连接不能运行在 ProactorEventLoop 上，必须使用 SelectorEventLoop。
而当前版本的 Uvicorn 会在 Windows 下显式创建 ProactorEventLoop，从而绕过全局事件循环策略。
"""
if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=settings.app.host,
        port=settings.app.port,
        reload=False,
        loop="asyncio:SelectorEventLoop" if sys.platform == "win32" else "auto",
    )
