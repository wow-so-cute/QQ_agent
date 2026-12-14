import asyncio
from typing import Any,Callable,Awaitable

from fastapi import FastAPI

handlers: dict[str, Callable[[Any,dict], Awaitable[None]]] = {}

def on(event_type: str):
    def register(fn):
        handlers[event_type] = fn
        return fn
    return register

async def handle(app: FastAPI, event_type: str, data: dict):
    fn = handlers.get(event_type)
    if fn is None:
        print(f"未注册事件: {event_type}")
        return

    if fn is not None:
        try:
            await fn(app, data)
        except Exception as e:
            print(f"处理事件 {event_type} 出错: {e}")

