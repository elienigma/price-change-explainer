# Scenario 1 evaluation — observed results vs required benchmark

**Evidence status: partial.** This document distinguishes prior recorded checks from a new independent evaluation. The rubric requires **at least five known-answer questions**, cases with missing/vague reasons and multiple suppliers, **held-out data**, *two* models, counts of reasons found and hallucinations, and individual error analysis. Those complete results are **not yet available**.

## Previously recorded results

- Dataset-dependent development regression: **98 passed** in the earlier logs; current public workflow runs **four source-only smoke checks** without private data. See [docs/TESTING.md](../docs/TESTING.md).
- Historical supplier conversion: **557 of 557** matched the old workbook amounts; **214 of 214** historical average component costs matched; **214 of 214** current supplier averages were precision-compatible (139 strict matches, 75 rounding-compatible).
- Supplier reason matching: **424 of 525** changed supplier records had *usable supplier-reported explanations* (205 high confidence and 219 medium confidence). Usable does not mean the claim is independently proven.
- Previous **four live AI reports** passed **72/72** automated screening checks after a product-description alias correction; this was **not** an independent factual-review score or a held-out two-model benchmark.
- Product 200001 recorded: old RM 58.0214, current RM 61.6005, change +RM 3.5791 (+6.17%), supplier-price effect +RM 3.0802, FX effect +RM 0.5063, precision residual −RM 0.0074. Values are for one product BOM, not actual purchase spend.

## Required known-answer benchmark (five cases to execute)

| ID | Question to give the system | Expected check | Evidence status |
|---|---|---|---|
| Q1 | Why did product **200001 — Rice Cooker 1.8L** rise in BOM cost? | +RM 3.5791 (+6.17%); explain price versus FX and residual separately | Financial reference known; AI re-run pending |
| Q2 | Why did product **200003 — Electric Kettle 1.7L** change? | Old RM 47.5843, current RM 50.7320, change +RM 3.1477; do not invent causes | Financial reference known; AI re-run pending |
| Q3 | Is **200011 — Water Dispenser Hot/Cold** mainly price- or FX-driven? | FX +RM 0.354535 exceeds supplier-price +RM 0.146198; cite supplier evidence if present | Financial reference known; AI re-run pending |
| Q4 | How does the tool handle an **actual empty/vague supplier reason**? | Mark missing/unsupported, cite original row, **do not generate a causal claim** | Hard case exists in historical data; exact hold-out row and manual AI score pending |
| Q5 | How does the tool explain **one component with multiple suppliers** and a conflicting quote/SAP value? | Show suppliers separately, compare amounts, flag the conflict and source; do not conflate price-basis mismatch with genuine cause | Case category identified; exact held-out case and manual score pending |

The known-answer financial references above come from prior working-case calculations. **Q4–Q5 require a documented specific source row and an actual executed result**; a test plan is not an execution claim. To meet hold-out grading, choose disjoint products/source records not used while developing prompts and document the separation.

## Per-model result sheet — fill after running

| Question | Reference answer | Model A reasons found | Model A invented reasons | Model B reasons found | Model B invented reasons | Error explanation |
|---|---|---|---|---|---|---|
| Q1–Q5 | See above | Pending | Pending | Pending | Pending | Pending |

For each claim, score: **supported/partially supported/unsupported**, accuracy of numeric decomposition, source citation (file/sheet/row), handling of missing evidence and output latency. Report false claims explicitly. Do not count an automated formatting/keyword check as independently verified truth.

## Next evaluation steps

1. Freeze a held-out set of at least five cases and a written rubric before re-running.
2. Run two configured providers/model versions with the **same limited context**, logged prompt version and deterministic calculation inputs.
3. Compare each reason against its original supplier row; report reasons found, fabricated reasons, citation errors and missing/contradictory evidence handling.
4. Publish only sanitized summaries and timing/token counts in [logs/](../logs/); retain sensitive source data privately with permission.
