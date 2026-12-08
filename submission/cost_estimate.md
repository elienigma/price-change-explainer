# AI cost estimate — Scenario 1

**Evidence status: incomplete.** The project reports previous live trials, but this public repository has no sanitized per-call token, latency or cost log from which a defensible published cost per question can be computed. The development model setting and tariff must be checked against the actual provider pricing page **on the measurement date**. No numeric estimate is represented as measured here.

## Per-question method

`input_cost_USD = (input_tokens / 1,000,000) × published_input_rate_per_million_USD`

`output_cost_USD = (output_tokens / 1,000,000) × published_output_rate_per_million_USD`

`total_cost_USD = input_cost_USD + output_cost_USD`

If the provider distinguishes cached input and regular input, account for both separately. For the monthly scenario:

`monthly_cost = average_total_cost_per_question × measured_or_justified_questions_per_month`

**Needed recorded evidence before filling the following values:**

| Metric | Observed value |
|---|---|
| Exact provider and model ID | Not documented in a scrubbed published log |
| Provider pricing URL and accessed date | Pending |
| Number of actual API calls sampled | Pending |
| Median / mean input tokens | Pending |
| Median / mean output tokens | Pending |
| Median / mean elapsed seconds | Pending |
| Cost per question (USD) | Pending |
| Justified questions/month | Pending |
| Estimated monthly spend (USD) | Pending |
| Comparison to total values in `logs/` | Pending |

## Failure and limits

Practice Mode is offline and uses no billable model tokens. Live AI requires explicit consent and may cost money. The provider module handles missing credentials and common timeouts/authentication/connection errors; a failed live call does not alter the precomputed price calculations. Performance/load capacity of concurrent users has **not** been measured. Do not infer provider speed or charges from automated fake-provider tests.

## How to complete

1. Choose one production-accessible model and run authorized representative questions; record request IDs only if non-sensitive, prompt version, input/output tokens, elapsed seconds and response status.
2. Run the same benchmark against a second allowed model for evaluation.
3. Record the **official pricing page URL, publication/consultation date and exact model name**.
4. Calculate mean, median, p95 and observed charge; reconcile estimated totals against the real logs, explaining any gap above about 20%.
5. Publish only redacted costs/metrics, **not** original supplier content, API keys or full prompts containing private data.
