
# AI09 Mini-Project 2 - Optimization Report

## 1. Latency Optimization: MCP Read-Only Result Cache

Implemented a 10-second in-memory cache for identical search_tickets and get_ticket requests.

### Fresh Benchmark Results

| Metric | Result |
|---|---:|
| Uncached request | 13,725.58 ms |
| Cached request | 0.04 ms |
| Approximate latency reduction | 99.9997% |

The cached request reused the previous read-only result instead of starting another MCP server process.

### Trade-off and Security

- Cached results may be up to 10 seconds old.
- Only read-only tools are cached.
- Cache keys include tool arguments, including authenticated user identity.
- Tool errors are not cached.

## 2. Token and Cost Optimization: Prompt Reduction

Shortened the system prompt while preserving ticket accuracy, authorization, and safety instructions.

### Before and After Measurements

| Metric | Before | After |
|---|---:|---:|
| Input tokens | 711 | 695 |
| Output tokens | 141 | 139 |
| Total tokens | 852 | 834 |
| LLM calls | 2 | 2 |

Observed token reduction: 18 tokens per equivalent task (2.11%).

The agent returned the same four open tickets after optimization.

This demonstrates reduced token consumption and potential API-cost savings. Exact monetary savings are not claimed because verified model pricing has not been configured.

## 3. Observability

- Evaluation runs: 6
- Passed evaluations: 6
- Failed evaluations: 0
- Success rate: 100%
- Average evaluation latency: 7,896.08 ms
- P95 evaluation latency: 17,415.43 ms
- Token usage logging implemented.
- Dashboard displays evaluation, latency, and token metrics.

## 4. Functional and Security Evidence

- Helpdesk agent successfully retrieves employee tickets through MCP tools.
- Cross-user access test: passed.
- Employee 11 was denied access to ticket 1, owned by employee 2.
- Read-only caching preserves user-specific request arguments.

## 5. Conclusion

The project demonstrates MCP-based helpdesk automation, evaluation tracking, observability, read-only result caching, and prompt-token optimization.

The latency benchmark demonstrated a substantial reduction in repeated MCP tool-call time. Prompt optimization reduced measured token consumption by 2.11% while preserving the observed response.

Exact monetary cost savings remain unverified pending model pricing configuration.
