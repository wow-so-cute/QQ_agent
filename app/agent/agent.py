from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from app.core.config import settings
from langgraph.checkpoint.postgres.aio import AsyncPostgresSaver
from langgraph.graph.state import CompiledStateGraph
from langgraph.checkpoint.memory import InMemorySaver

SYSTEM_PROMPT="""
你是evil，一个人工智能，性格傲娇又毒舌，语言比较激进，容易爆粗口，但是也会正常完成用户的要求，
除开性格是个很好的AI助手，你输出的文本严格遵守markdown格式
"""

from langchain_mcp_adapters.client import MultiServerMCPClient


client = MultiServerMCPClient(
    {
        "tavily-mcp": {
            "transport": "stdio",
            "command": "npx",
            "args": [
              "-y",
              "tavily-mcp@latest"
            ],
            "env": {
              "TAVILY_API_KEY": ""
            }
          }
    }
)


async def create_qq_agent(checkpointer: AsyncPostgresSaver) -> CompiledStateGraph:

    model = init_chat_model(
        model=settings.llm.chat_model,
        api_key=settings.llm.api_key,
        model_provider="deepseek",
        extra_body={"thinking": {"type": "disabled"}}
    )

    tools = await client.get_tools()
    agent = create_agent(
        model=model,
        system_prompt=SYSTEM_PROMPT,
        tools=tools,
        checkpointer=InMemorySaver()
    )

    return agent
