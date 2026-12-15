from fastapi import FastAPI
from langchain.messages import HumanMessage
from app.handle_message.handler import on

@on("C2C_MESSAGE_CREATE")
async def handle_c2c(app: FastAPI, data: dict):
    msg_id = data.get("id")
    time = data.get("timestamp")
    user_openid = data.get("author").get("user_openid")
    user_name = data.get("author").get("username")
    attachments = data.get("attachments")
    content: str = data.get("content") or ""

    http_x = app.state.client
    agent = app.state.agent
    extra = f"""
    消息备注： 用户唯一标识user_openid: {user_openid}\n
    消息发送时间： {time}\n
    """
    response = await agent.ainvoke(
        {"messages": [HumanMessage(content+extra)]},
        config={"configurable": {"thread_id": user_openid}}
    )
    reply_text = response["messages"][-1].content

    res = await http_x.post(
        url=f"https://api.sgroup.qq.com/v2/users/{user_openid}/messages",
        json={
            "msg_type": 2,
            "msg_id": msg_id,
            "markdown": {"content": reply_text},
        },
        headers={
            "Authorization": f"QQBot {app.state.access_token}",  # 注意 QQBot 后面有个空格
            "Content-Type": "application/json"
        },
    )

    print(f"HTTP状态码:{res.status_code}")
    print(f"返回内容:{res.json()}")




