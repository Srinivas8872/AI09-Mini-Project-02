import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from config import MCP_SERVER_DIR, MCP_SERVER_FILE, MCP_SERVER_PYTHON


async def main():
    server_params = StdioServerParameters(
        command=str(MCP_SERVER_PYTHON),
        args=[str(MCP_SERVER_FILE)],
        cwd=str(MCP_SERVER_DIR),
        env=None,
    )

    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            response = await session.list_tools()

            print("===== AI09 MCP CONNECTION =====")
            print("Connected successfully!")
            print("\nAvailable MCP tools:")

            for tool in response.tools:
                print(f"- {tool.name}: {tool.description}")

            print("\nTotal tools:", len(response.tools))


if __name__ == "__main__":
    asyncio.run(main())
