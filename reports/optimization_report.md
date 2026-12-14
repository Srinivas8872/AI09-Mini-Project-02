# AI09 Mini-Project 2 - Optimization Report

## 1. Latency Optimization: MCP Read-Only Result Cache

Implemented a 10-second in-memory cache for identical `search_tickets` and
`get_ticket` requests in the AI09 MCP bridge.

### Benchmark Results

| Metric | Result |
|---|---:|
| Uncached request | 2438.42 ms |
| Cached request | 0.07 ms |
| Observed latency reduction | 100.00% (rounded) |

The cached request reused the previous read-only result and avoided starting
a new MCP server process.

### Trade-off

Cached ticket information may be up to 10 seconds old. Only read-only tools
are cached. Write operations are not cached.

## 2. Cost Optimization: Measurement Status

The current implementation does not capture model token usage or actual
API cost per task. Therefore, a verified monetary cost reduction cannot
yet be reported.

The current MCP result cache reduces repeated backend work, but it does not
by itself prove a reduction in LLM API cost.

## 3. Functional and Security Evidence

- Functional evaluations: 2/2 passed.
- Cross-user access test: passed.
- Employee 11 was denied access to ticket 1, owned by employee 2.
- Dashboard generated successfully.

## 4. Conclusion

The read-only MCP cache demonstrated a substantial reduction in repeated
tool-call latency. Authorization remained enforced after the optimization.
Actual model cost measurement remains a follow-up improvement.
