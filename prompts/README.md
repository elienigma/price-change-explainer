# Prompts under version control

The actual **production prompt-building code** is version controlled in [`src/explain.py`](../src/explain.py): `build_prompt(context)`. This constructs an evidence-limited explanation request from a validated per-product JSON context. It asks for six report sections, cost/FX reconciliation, explicit supplier evidence qualifications, and source references (file, sheet and row).

The offline `practice_explanation(context)` in the same module is **not an LLM** and does not consume API tokens. Provider selection and live-call failure handling are in [`src/ai_provider.py`](../src/ai_provider.py).

**Not yet implemented:** a separately versioned immutable prompt snapshot with semantic prompt-version identifier in an API run log, a source-to-output automatic factual gate, and a complete held-out two-model prompt benchmark. Never commit real supplier payloads or keys in this folder.
