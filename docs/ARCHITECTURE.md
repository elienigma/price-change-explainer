# System architecture

```mermaid
flowchart TD
 A[SAP CSV and TXT exports] --> C[Cleaning and normalization]
 B[Historical BOM and supplier Excel] --> C
 C --> D[Processed CSV records]
 D --> E[Cost comparison and supplier matching]
 E --> F[Price and FX decomposition]
 F --> G[Evidence matching and confidence]
 G --> H[Product JSON contexts]
 H --> I[Desktop dashboard and evidence tables]
 H --> J[Deterministic practice report]
 H --> K[Authorized OpenAI request]
 J --> L[Report rendering and export]
 K --> L
```

## Modules
`clean.py`, `clean_excel.py`, `clean_suppliers.py` normalize source records; `extract_historical_suppliers.py` preserves supplier-level historical data. `calculate.py` compares BOM costs. `match_historical_current.py` aligns suppliers; `decompose_cost.py` separates effects. `match_supplier_reasons.py`, `inspect_evidence_units.py` and `finalize_evidence.py` classify supporting evidence. `build_ai_context.py` assembles product JSON. `app.py`, `charts.py`, `analysis_tables.py`, `ai_panel.py` implement the UI; `explain.py`, `ai_provider.py`, `report_renderer.py`, `report_export.py` handle explanations and export. `runtime_paths.py` resolves source or executable-relative paths.

## Financial model
Normalize supplier price by pricing quantity. Convert to MYR using the applicable FX rate. For matched suppliers, price effect = (current normalized price − historical normalized price) × historical FX; FX effect = current normalized price × (current FX − historical FX). Weight equally across suppliers and multiply by BOM quantity. Keep precision residual separate. The case dataset has unchanged quantities and supplier sets. Do not generalize this decomposition to changed supplier mixes without extending the model.

## Deployment boundary
The desktop app reads precomputed JSON; preprocessing is a separate source-code workflow. No direct SAP database writes. Live AI sends the selected context to an external provider; Practice Mode does not.
