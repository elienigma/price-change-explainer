# Architecture and data flow — Scenario 1

![Scenario 1 architecture diagram](docs/architecture.svg)

## Read-only data flow

| Stage | Implemented module(s) | Input → output |
|---|---|---|
| 1. Export-only collection | Outside app; `src/ingest.py` inventory | SAP CSV/TXT downloads and historical Excel sheets → file inventory |
| 2. Normalization | `clean.py`, `clean_excel.py`, `clean_suppliers.py` | Raw exported files → normalized records |
| 3. Cost comparison | `calculate.py`, `extract_historical_suppliers.py`, `match_historical_current.py` | BOM rows and historical/current supplier values → matched supplier/component comparison |
| 4. Financial decomposition | `decompose_cost.py` | Matched prices, pricing quantities, FX and BOM quantities → price, FX, mix and residual |
| 5. Evidence assessment | `match_supplier_reasons.py`, `inspect_evidence_units.py`, `finalize_evidence.py` | Supplier remarks → source-matched high/medium/unsupported reason statuses |
| 6. UI-ready context | `build_ai_context.py` | Validated component/supplier calculations → one JSON per product |
| 7. Procurement interface | `app.py`, `charts.py`, `analysis_tables.py`, `ai_panel.py` | Product JSON → dashboard, chart, drill-down and report |
| 8. Explanations and exports | `explain.py`, `ai_provider.py`, `report_renderer.py`, `report_export.py` | Evidence-limited context → offline explanation or authorized API response → PDF/DOCX/MD/TXT |

## Financial and evidence assumptions

For each matched supplier price, normalize by SAP `Per` quantity before applying FX. The supplier-price component uses the historical FX rate; the exchange-rate component uses the current normalized price. Average across matched suppliers with **equal supplier weight**, multiply by BOM quantity and keep precision residual separately. These data had unchanged supplier sets and quantities, so this prototype does not claim to calculate supplier-mix effects for changed sets. This is cost for one product BOM, not expenditure weighted by historical purchase volume.

Supplier price-list explanations are **supplier-reported claims**. Records without a usable reason, with inferred price bases or with conflicting values must be qualified, not silently treated as verified causal explanations. The model should cite material ID, vendor ID, document, sheet and row where available. Calculations are performed in Python, not by the LLM. AI outputs still require human review; the code does not currently provide an automated final factual rejection gate.

## Two layouts

**Run from source:** Python 3.12 loads the project-root `.env` if a live provider is enabled, runs cleaning/evidence/context scripts over locally authorized files, then starts `python src/app.py`, which reads `outputs/ai_context/*.json`.

**Installed desktop application:** A PyInstaller `onedir` executable bundles the Python runtime and UI libraries, and Inno Setup copies the executable plus `_internal` and explicitly selected JSON contexts. `runtime_paths.py` resolves paths relative to the executable when frozen. This is **currently dependent on precomputed context JSON**: the submission-required first-run key/folder selection, protected settings location and built-in `sample_data/` mode are **not implemented**. Do not advertise the existing installer as meeting those requirements.

The SAP legacy-system database is outside both layouts. **The app reads only exported files and never connects to or updates SAP.** Live AI, if explicitly authorized, is an outbound request using an app-local credential; Practice Mode remains offline.

## Protection points

- `.env` and API credentials are excluded by `.gitignore`. The Windows installer must not contain a real `.env`, key or original company files.
- Supplier-origin remarks are untrusted. `explain.py` instructs the provider to ignore embedded commands, but this is not complete isolation.
- Source references and confidence grades accompany explanations. Reports require human factual verification.
- There is no supplier account system, web API or database privilege layer in Scenario 1; those belong to [Scenario 2](https://github.com/elienigma/price-change-explainer-extended).
- File-upload size/type hardening, a secure installed settings store and automated output verification remain open tasks.

For the source module diagram and decomposition explanation, also see [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).
