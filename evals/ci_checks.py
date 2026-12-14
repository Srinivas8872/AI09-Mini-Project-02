from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
agent = (ROOT / "agent" / "helpdesk_agent.py").read_text(encoding="utf-8")
bridge = (ROOT / "mcp" / "bridge.py").read_text(encoding="utf-8")

checks = {
    "Agent uses authenticated user identity": "CURRENT_USER.user_id" in agent,
    "Agent uses authenticated user role": "CURRENT_USER.role" in agent,
    "Agent has read-only safety instructions": "Do not perform write operations" in agent,
    "Agent records token usage": "token_usage.jsonl" in agent,
    "MCP cache is restricted to read-only tools": 'in {"search_tickets", "get_ticket"}' in bridge,
    "MCP cache includes request arguments": "json.dumps(arguments, sort_keys=True)" in bridge,
    "MCP cache has a TTL": "CACHE_TTL_SECONDS" in bridge,
    "MCP errors are not cached": '"error" not in output.lower()' in bridge,
}

passed = sum(checks.values())
total = len(checks)
rate = passed / total * 100

for name, result in checks.items():
    print(f"{'PASS' if result else 'FAIL'}: {name}")

print(f"\nCI evaluation: {passed}/{total} passed ({rate:.1f}%)")
threshold = 75
print(f"Required threshold: {threshold}%")

if rate < threshold:
    raise SystemExit(1)

print("CI evaluation PASSED.")
