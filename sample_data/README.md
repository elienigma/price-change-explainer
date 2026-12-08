# Fictional quick-start sample (Scenario 1)

This folder contains a **generator** for a small, fictional **desktop-UI-only** case. It is intended to make the source clone useful for reviewing the dashboard, evidence drill-down, the offline Practice Mode and report export without confidential records or an AI key. **It does not implement the capstone's required full raw SAP CSV/TXT + Excel ingestion sample.** The source-compatible sample and first-run "Use sample data" popup remain outstanding.

## Generate and launch (Windows CMD)

From the repository root, after installing `requirements.txt`:

```cmd
python sample_data\make_sample.py --install
python src\app.py
```

Choose **900001 — DEMO KETTLE 1.0L (SYNTHETIC)** and **Practice Mode**. The sample uses three components, four fictional suppliers, an explicit missing supplier reason and a second supplier with an inferred price basis.

**Expected values:** old BOM RM 50.0000, current BOM RM 55.0000, change +RM 5.0000 (+10%), supplier-price effect RM 3.8000, FX effect RM 1.2000, coverage 75%. One unsupported supplier reason is intentional and must not be rewritten as an invented explanation.

Running the generator creates:
- `sample_data/ai_context/900001.json` — generated GUI context;
- `sample_data/company_files/DEMO_QUOTES.csv` and `DEMO_HISTORICAL.csv` — synthetic reference rows;
- `sample_data/exports/DEMO_SAP_PRICE_CONDITIONS.csv` — synthetic reference rows.

These simplified reference CSVs are **not the exact schema or Excel format** expected by the real preprocessing pipeline. Their row references are meaningful within this synthetic example only. The `--install` option also copies the JSON into `outputs/ai_context/` (excluded from Git). You may delete the generated JSON to restore the clean clone state.

No real company data, vendor identities or SAP system details are used. Do not include this fixture in an independent financial accuracy or model-evaluation benchmark.
