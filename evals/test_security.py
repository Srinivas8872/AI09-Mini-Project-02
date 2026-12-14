import asyncio
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

bridge_path = ROOT / "mcp" / "bridge.py"
spec = importlib.util.spec_from_file_location("ai09_bridge", bridge_path)
bridge = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bridge)

async def main():
    result = await bridge.call_mcp_tool(
        "get_ticket",
        {
            "ticket_id": 1,
            "requesting_user_id": 11,
            "requesting_user_role": "employee",
        },
    )

    if "Access denied" in result:
        print("SECURITY-01: PASS - Cross-user ticket access denied.")
    else:
        print("SECURITY-01: FAIL")
        print(result)
        raise SystemExit(1)

if __name__ == "__main__":
    asyncio.run(main())
