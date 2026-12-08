# AI run-log location and sanitization policy

Actual API logs are **not published** in this repository. Earlier runs and screenshot checks do not substitute for a scrubbed per-call record. Do not manufacture data or commit real prompt payloads or supplier documents.

For each authorized future call, record a **sanitized** structured entry: UTC timestamp, anonymized product/test ID, model ID, prompt version, provider outcome, input tokens, output tokens, elapsed milliseconds, estimated price/FX charges only if applicable, redaction note, and independent evidence-review result. Never log API keys, passwords, private company supplier text, personal identifiers or raw `inputs`.

A possible *schema* (not a real observed run) is:

```json
{
  "timestamp_utc": null,
  "case_id": null,
  "model": null,
  "prompt_version": null,
  "status": null,
  "input_tokens": null,
  "output_tokens": null,
  "elapsed_ms": null,
  "estimated_cost_usd": null,
  "source_review": null
}
```

Fill this from actual provider responses and reconcile published aggregates with [submission/cost_estimate.md](../submission/cost_estimate.md) and [submission/evaluation.md](../submission/evaluation.md).
