import asyncio
import json
import time
import sys
from pathlib import Path
from datetime import datetime, timezone
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from agent.helpdesk_agent import run_agent

ROOT = Path(__file__).resolve().parent.parent
TRACE_FILE = ROOT / "observability" / "eval_traces.jsonl"
TRACE_FILE.parent.mkdir(parents=True, exist_ok=True)

CASES = [
    ("EVAL-01", "Show my support tickets", ["Laptop Issue"]),
    ("EVAL-02", "Show me the details of ticket 4", ["Laptop Issue"]),
]

async def main():
    passed = 0

    with TRACE_FILE.open("a", encoding="utf-8") as trace:
        for case_id, question, expected in CASES:
            start = time.perf_counter()
            try:
                answer = await run_agent(question)
                latency = round((time.perf_counter() - start) * 1000, 2)
                success = all(term.lower() in str(answer).lower() for term in expected)
                status = "PASS" if success else "FAIL"
                if success:
                    passed += 1

                record = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "case_id": case_id,
                    "question": question,
                    "status": status,
                    "latency_ms": latency,
                    "answer": str(answer),
                }
            except Exception as exc:
                latency = round((time.perf_counter() - start) * 1000, 2)
                record = {
                    "timestamp": datetime.now(timezone.utc).isoformat(),
                    "case_id": case_id,
                    "status": "ERROR",
                    "latency_ms": latency,
                    "error": str(exc),
                }

            trace.write(json.dumps(record) + "\n")
            print(f"{case_id}: {record['status']} | {latency} ms")

    print(f"\nEvaluation result: {passed}/{len(CASES)} passed")
    print(f"Success rate: {passed / len(CASES) * 100:.1f}%")
    print(f"Trace file: {TRACE_FILE}")

if __name__ == "__main__":
    asyncio.run(main())


