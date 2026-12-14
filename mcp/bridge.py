import json
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from config import MCP_SERVER_DIR, MCP_SERVER_FILE, MCP_SERVER_PYTHON

_CACHE = {}
CACHE_TTL_SECONDS = 10


async def call_mcp_tool(tool_name: str, arguments: dict) -> str:
    cache_key = (tool_name, json.dumps(arguments, sort_keys=True))

    # Cache only read-only tool results.
    if tool_name in {"search_tickets", "get_ticket"}:
        cached = _CACHE.get(cache_key)
        if cached and time.monotonic() - cached["time"] < CACHE_TTL_SECONDS:
            return cached["result"]

    params = StdioServerParameters(
        command=str(MCP_SERVER_PYTHON),
        args=[str(MCP_SERVER_FILE)],
        cwd=str(MCP_SERVER_DIR),
        env=None,
    )

    async with stdio_client(params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            result = await session.call_tool(tool_name, arguments)

            if result.is_error:
                output = f"Tool error: {result.content}"
            else:
                output = "\n".join(
                    item.text for item in result.content
                    if hasattr(item, "text")
                )

    if tool_name in {"search_tickets", "get_ticket"} and "error" not in output.lower():
        _CACHE[cache_key] = {
            "time": time.monotonic(),
            "result": output,
        }

    return output
