# Testing and evaluation

## Recorded results
| Check | Result | Basis |
|---|---|---|
| AI reliability regression | 98 passed, 1.46 s | uploaded pytest log |
| Final regression | 98 passed, 2.30 s | uploaded pytest log and XML |
| Dependency audit | No known vulnerabilities found | uploaded audit text |
| User acceptance | 15/15 | developer-reported checklist |
| Portable executable | 9/9 | developer-reported checklist |
| Installer lifecycle | 12/12 | developer-reported checklist |

Run `python -m pytest tests -q` with authorized datasets in place. Tests cover schema, invalid product IDs, mocked AI failures, data counts, financial reconciliation, deterministic explanations, export and evidence. Network connections are blocked in regression tests. Run `python -m pip check` and `python -m pip_audit` (install pip-audit separately) for dependency checks.

## Financial and AI validation (prior recorded runs)
214/214 component averages compatible with precision tolerance (139 strict, 75 rounding-compatible); 557 historical supplier conversions matched. 424 of 525 changed supplier records have usable reasons (205 high, 219 medium). These are dataset-specific results, not independently rerun here. Four earlier live reports passed 72 automated screening checks; this is not proof of factual correctness. No automatic factual rejection gate is implemented.

## Outstanding release checks
Clean Windows PC deployment, packaged Live AI, data distribution permission and comprehensive secret scanning. Manual checklists are self-reported, not independent certification. Sanitized logs retain test results while removing local account paths and hostnames.
