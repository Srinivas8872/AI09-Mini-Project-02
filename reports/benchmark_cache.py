import asyncio
import importlib.util
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

spec = importlib.util.spec_from_file_location("ai09_bridge", ROOT / "mcp" / "bridge.py")
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

async def main():
    args = {
        "ticket_id": 4,
        "requesting_user_id": 11,
        "requesting_user_role": "employee",
    }

    start = time.perf_counter()
    first = await bridge.call_mcp_tool("get_ticket", args)
    uncached_ms = (time.perf_counter() - start) * 1000

    start = time.perf_counter()
    second = await bridge.call_mcp_tool("get_ticket", args)
    cached_ms = (time.perf_counter() - start) * 1000

    if first != second or "error" in first.lower():
        raise SystemExit("Benchmark failed: unexpected tool response.")

    improvement = ((uncached_ms - cached_ms) / uncached_ms) * 100

    print(f"Uncached request: {uncached_ms:.2f} ms")
    print(f"Cached request:   {cached_ms:.2f} ms")
    print(f"Latency reduction: {improvement:.2f}%")

if __name__ == "__main__":
    asyncio.run(main())
