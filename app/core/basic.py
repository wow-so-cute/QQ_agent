from app.core.config import settings
from websockets import ClientConnection
from fastapi import FastAPI
import asyncio
import json


class Basic:
    def __init__(self, app:FastAPI):
        self.access_token_url = settings.qq.access_token_url
        self.appid = settings.qq.appid
        self.client_secret = settings.qq.clientsecret
        self.app = app

    async def get_session_token(self) -> str:
        res = {
            "appId": self.appid,
            "clientSecret": self.client_secret
        }
        http_x = self.app.state.client
        response = await http_x.post(
            url=self.access_token_url,
            json=res
        )
        return response.json()["access_token"]

    async def replace_accession_token(self):
        while True:
            await asyncio.sleep(6000)
            try:
                self.app.state.access_token = await self.get_session_token()
                print("✅ access_token更新成功")
            except Exception as e:
                print(f"❌ access_token更新失败: {e}")


    async def heartbeat_loop(
            self,
            ws: ClientConnection,
            interval_ms: int
    ):
        while True:
            await asyncio.sleep(interval_ms/1000)  # 等这么久
            try:
                # 发送 OpCode 1 心跳包
                await ws.send(json.dumps({"op": 1, "d": None}))
                print("💓 发送心跳成功")
            except Exception as e:
                print(f"❌ 心跳发送失败: {e}")
                break

    async def login(
            self,
            ws: ClientConnection,
    ):
        access_token = self.app.state.access_token
        payload = {
            "op": 2,
            "d": {
                "token": f"QQBot {access_token}",
                "intents": 1 << 25,
                "shard": [0, 1],
                "properties": {
                    "$os": "linux",
                    "$browser": "my_library",
                    "$device": "my_library"
                }
            }
        }
        try:
            await ws.send(json.dumps(payload))
            print("✅ 登录鉴权成功")
        except Exception as e:
            print(f"❌ 登录鉴权失败: {e}")
