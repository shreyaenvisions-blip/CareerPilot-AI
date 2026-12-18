"""MCP adapter connection example for the local FastMCP stdio server."""
import sys
from langchain_mcp_adapters.client import MultiServerMCPClient

def build_mcp_client():
    return MultiServerMCPClient({
        "careerpilot-local": {
            "transport": "stdio",
            "command": sys.executable,
            "args": ["-m", "src.agent.mcp_server"],
        }
    })

async def load_mcp_tools():
    """Connect to FastMCP over stdio and return LangChain-compatible tools."""
    client = build_mcp_client()
    return await client.get_tools()
