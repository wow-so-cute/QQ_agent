import asyncio
from langchain.messages import HumanMessage
import websockets
from app.core.config import settings
from fastapi import FastAPI
from app.core.basic import Basic
from app.handle_message.handler import handle
import json



async def run_ws(app: FastAPI):
    while True:
        try:
            async with websockets.connect(settings.qq.wss) as ws:
                if app.state.websocket_new:
                    await Basic(app).login(ws)
                    app.state.websocket_new = False
                else:
                    await Basic(app).reconnect(ws)
                while True:
                    response = await ws.recv()
                    data = json.loads(response)
                    agent = app.state.agent
                    http_x = app.state.client

                    if data.get("s") is not None:
                        app.state.heartbeat_s = data.get("s")

                    if data.get("op") == 11:
                        app.state.heart_rec += 1
                    if data.get("op") == 9:
                        print("session失效，重连后重新以身份登录")
                        app.state.websocket_new = True
                        break

                    if data.get("op") == 10:
                        asyncio.create_task(Basic(app).heartbeat_loop(ws, data["d"]["heartbeat_interval"]))
                    elif data.get("op") == 0:
                        t = data.get("t")
                        if t == "READY":
                            app.state.session_id = data["d"]["session_id"]
                        elif t == "RESUMED":
                            print("事件补发完成")
                        else:
                            await handle(app=app, event_type=data.get("t"), data=data.get("d"))

        except websockets.exceptions.ConnectionClosed as e:
            print(f"websocket连接已关闭: {e}")
        except Exception as e:
            print(f"websocket发生错误: {e}")

        app.state.heart_send = 0
        app.state.heart_rec = 0
        await asyncio.sleep(3)


