# Testing and evaluation

## Recorded results

| Check | Result | Basis |
|---|---|---|
| AI reliability regression | 98 passed, 1.46 s | recorded pytest log |
| Final regression | 98 passed, 2.30 s | recorded pytest log and XML |
| Dependency audit | No known vulnerabilities found | recorded audit text |
| User acceptance | 15/15 | developer-reported checklist |
| Portable executable | 9/9 | developer-reported checklist |
| Installer lifecycle | 12/12 | developer-reported checklist |

With **authorized analytical datasets** in place, run:

```cmd
python -m pytest tests -q
python -m pip check
```

Install `pip-audit` separately to repeat the known-vulnerability audit with `python -m pip_audit`.

## Source-only CI

GitHub Actions runs `tests/test_public_smoke.py` on Windows with no financial JSON, SAP exports or API credentials. These four basic smoke checks verify source layout, fake-provider behavior and mocked provider responses/error handling. They do **not** replace the original 98 financial/data regression checks. See [CI](CI.md).

## Financial and AI validation (prior recorded runs)

214/214 component averages compatible with precision tolerance (139 strict, 75 rounding-compatible); 557 historical supplier conversions matched. 424 of 525 changed supplier records have usable reasons (205 high, 219 medium). These dataset-specific results were not independently rerun in GitHub CI. Four earlier live reports passed 72 automated screening checks, not proof of factual correctness. No automatic factual rejection gate is implemented.

## Outstanding release checks

Clean Windows PC deployment, packaged Live AI, data distribution permission, reproducible packaging build and comprehensive secret scanning. Manual checklists are self-reported, not independent certification. Sanitized logs exclude local user paths and hostnames.
