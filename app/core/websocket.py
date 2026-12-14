import asyncio
from langchain.messages import HumanMessage
import websockets
from app.core.config import settings
from fastapi import FastAPI
from app.core.basic import Basic
from app.handle_message.handler import handle
import json



async def run_ws(app: FastAPI):
    async with websockets.connect(settings.qq.wss) as ws:
        await Basic(app).login(ws)

        while True:
            try:
                response = await ws.recv()
                data = json.loads(response)
                agent = app.state.agent
                http_x = app.state.client

                asyncio.create_task(Basic(app).replace_accession_token())

                if data.get("op") == 10:
                    asyncio.create_task(Basic(app).heartbeat_loop(ws, data["d"]["heartbeat_interval"]))
                elif data.get("op") == 0:
                    t = data.get("t")
                    if t == "READY":
                        app.state.session_id = data["d"]["session_id"]
                    else:
                        await handle(app=app, event_type=data.get("t"), data=data.get("d"))
            except websockets.exceptions.ConnectionClosedError:
                print("连接已关闭")
                break


