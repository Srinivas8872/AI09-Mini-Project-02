
import json
import math
from pathlib import Path
from html import escape

ROOT = Path(__file__).resolve().parent.parent
TRACE = ROOT / "observability" / "eval_traces.jsonl"
TOKEN_LOG = ROOT / "observability" / "token_usage.jsonl"
OUTPUT = ROOT / "dashboard" / "index.html"

# Evaluation metrics
records = [
    json.loads(line)
    for line in TRACE.read_text(encoding="utf-8").splitlines()
    if line.strip()
]

total = len(records)
passed = sum(r.get("status") == "PASS" for r in records)
latencies = sorted(
    r["latency_ms"] for r in records if "latency_ms" in r
)

avg = sum(latencies) / len(latencies) if latencies else 0
p95 = latencies[max(0, math.ceil(len(latencies) * .95) - 1)] if latencies else 0
success = passed / total * 100 if total else 0

# Token usage metrics
token_records = []

if TOKEN_LOG.exists():
    token_records = [
        json.loads(line)
        for line in TOKEN_LOG.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

input_tokens = sum(r.get("input_tokens", 0) for r in token_records)
output_tokens = sum(r.get("output_tokens", 0) for r in token_records)
total_tokens = sum(r.get("total_tokens", 0) for r in token_records)
llm_calls = len(token_records)

# Evaluation detail rows
rows = "".join(
    f"<tr><td>{escape(str(r.get('case_id', '')))}</td>"
    f"<td>{escape(str(r.get('status', '')))}</td>"
    f"<td>{r.get('latency_ms', 0):,.2f} ms</td></tr>"
    for r in records
)

html = f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<title>AI09 Agent Observability</title>
<style>
body{{font-family:Arial,sans-serif;background:#f3f5f9;margin:35px;color:#202938}}
h1{{color:#183b65}}
.grid{{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:15px}}
.card{{background:white;padding:22px;border-radius:12px;box-shadow:0 2px 8px #0001}}
.value{{font-size:28px;font-weight:bold;margin-top:12px}}
table{{width:100%;background:white;border-collapse:collapse;margin-top:25px}}
td,th{{padding:13px;border-bottom:1px solid #ddd;text-align:left}}
.note{{color:#596579;margin-top:20px}}
</style>
</head>
<body>
<h1>AI09 Helpdesk Agent - Observability Dashboard</h1>
<p>Metrics generated from recorded evaluation runs and LLM token logs.</p>

<div class="grid">
<div class="card">Success Rate<div class="value">{success:.1f}%</div></div>
<div class="card">Average Latency<div class="value">{avg:,.2f} ms</div></div>
<div class="card">P95 Latency<div class="value">{p95:,.2f} ms</div></div>
<div class="card">Total Tokens<div class="value">{total_tokens:,}</div></div>
<div class="card">Input Tokens<div class="value">{input_tokens:,}</div></div>
<div class="card">Output Tokens<div class="value">{output_tokens:,}</div></div>
<div class="card">LLM Calls<div class="value">{llm_calls}</div></div>
<div class="card">Cost per Task<div class="value">Not configured</div>
<small>Verified model pricing required</small></div>
</div>

<h2>Evaluation Run Details</h2>
<table>
<tr><th>Test</th><th>Result</th><th>Latency</th></tr>
{rows}
</table>

<p class="note">
Total evaluations: {total} | Passed: {passed} | Failed or other: {total-passed}
</p>
<p class="note">
Token metrics reflect recorded LLM calls. They are not evaluation-run counts.
Cost is not estimated because verified pricing has not been configured.
</p>
</body>
</html>"""

OUTPUT.write_text(html, encoding="utf-8")

print("Dashboard created:", OUTPUT)
print(f"Success rate: {success:.1f}% | Average: {avg:.2f} ms | P95: {p95:.2f} ms")
print(f"LLM calls: {llm_calls} | Input: {input_tokens} | Output: {output_tokens} | Total: {total_tokens}")
