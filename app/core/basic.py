from langchain_core.messages import HumanMessage

from app.core.config import settings
from websockets import ClientConnection
from fastapi import FastAPI
from app.infra.database import db_pool
from datetime import datetime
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
        data = response.json()
        expires_in = data["expires_in"]
        self.app.state.access_token_time = int(expires_in)
        return data["access_token"]

    async def replace_accession_token(self):
        while True:
            try:
                self.app.state.access_token = await self.get_session_token()
                print("✅ access_token更新成功")
            except Exception as e:
                print(f"❌ access_token更新失败: {e}")
                await asyncio.sleep(10)
                continue
            time = self.app.state.access_token_time - 50
            await asyncio.sleep(time)


    async def heartbeat_loop(
            self,
            ws: ClientConnection,
            interval_ms: int
    ):
        while True:
            if self.app.state.heart_send - self.app.state.heart_rec <= 2:
                await asyncio.sleep(interval_ms/1000)  # 等这么久
                try:
                    s = self.app.state.heartbeat_s
                    # 发送 OpCode 1 心跳包
                    await ws.send(json.dumps({"op": 1, "d": s}))
                    print(f"💓 发送心跳成功 , s: {s}")
                    self.app.state.heart_send += 1
                except Exception as e:
                    print(f"❌ 心跳发送失败: {e}")
                    break
            else:
                await ws.close()
                print("websocket检测到连接假死，尝试重连")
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

    async def reconnect(self, ws: ClientConnection):
        access_token = self.app.state.access_token
        session_id = self.app.state.session_id
        seq = self.app.state.heartbeat_s
        payload = {
            "op": 6,
            "d": {
                "token": f"QQBot {access_token}",
                "session_id": session_id,
                "seq": seq
            }
        }
        try:
            await ws.send(json.dumps(payload))
            print("✅ websocket重连成功")

        except Exception as e:
            print(f"❌ websocket重连失败: {e}")


    async def backgroud_polling(self):
        while True:
            try:
                async with db_pool.connection() as conn:
                    async with conn.cursor() as cur:
                        await cur.execute(
                            "SELECT * FROM timed_tasks WHERE if_carry = TRUE",
                        ),
                        tasks = await cur.fetchall()
                        if tasks is not None:
                            for task in tasks:
                                id = task.get("id")
                                try:
                                    if datetime.now() < task.get("next_at_time"):
                                        continue
                                    open_id = task.get("open_id")
                                    content = task.get("task_content")
                                    if_circulate = task.get("if_circulate")
                                    text = """
                                    声明：这是用户设置的定时任务，内容如下，请按照要求响应用户：
                                    """
                                    agent = self.app.state.agent
                                    http_x = self.app.state.client
                                    response = await agent.ainvoke(
                                        {"messages": [HumanMessage(text + content)]},
                                        config={"configurable": {"thread_id": open_id}}
                                    )

                                    reply_text = response["messages"][-1].content

                                    res = await http_x.post(
                                        url=f"https://api.sgroup.qq.com/v2/users/{open_id}/messages",
                                        json={
                                            "msg_type": 2,
                                            "markdown": {"content": reply_text},
                                        },
                                        headers={
                                            "Authorization": f"QQBot {self.app.state.access_token}",  # 注意 QQBot 后面有个空格
                                            "Content-Type": "application/json"
                                        },
                                    )

                                    print(f"定时任务 HTTP状态码:{res.status_code}")
                                    print(f"返回内容:{res.json()}")
                                    if if_circulate:
                                        await cur.execute(
                                            "UPDATE timed_tasks SET next_at_time = next_at_time + interval '1 day' WHERE id = %s",
                                            (id,)
                                        )
                                    else:
                                        await cur.execute(
                                            "UPDATE timed_tasks SET if_carry = FALSE WHERE id = %s",
                                            (id,)
                                        )
                                except Exception as e:
                                    print(f"❌ 定时任务出错,任务ID: {id}, 错误信息: {e}")

            except Exception as e:
                print(f"❌ 轮询出错: {e}")

            await asyncio.sleep(20)

