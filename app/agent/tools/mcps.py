from langchain_mcp_adapters.client import MultiServerMCPClient
from app.core.config import settings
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
              "TAVILY_API_KEY": settings.tools.tavily_api_key
            }
          },
        "mcp-email-server": {
            "transport": "stdio",
            "command": "uvx",
            "args": ["mcp-email-server@latest", "stdio"]
            }
    }
)

async def load_mcp_tools():
    return await client.get_tools()