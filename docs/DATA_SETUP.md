# Data setup

The repository intentionally excludes source and derived company records. Obtain the authorized capstone dataset privately. Do not substitute arbitrary records and expect the fixed regression counts to pass.

Place the six SAP exports under `data/raw/exports`: SAP_EXPORT_BOM.csv, SAP_EXPORT_COSTED_BOM.csv, SAP_EXPORT_PRICE_CONDITIONS.csv, SE16_LFA1.txt, SE16_MARA.txt, SE16_TCURR.txt. Place 12 historical BOM workbooks under `data/raw/company_files/Old Product Bom` and 49 supplier workbooks under `data/raw/company_files/price_lists`.

Create `data/processed` and `outputs` if absent. From the project root run the following in order (Windows CMD):
```cmd
python src\ingest.py
python src\clean.py
python src\clean_excel.py
python src\clean_suppliers.py
python src\validate.py
python src\calculate.py
python src\match_evidence.py
python src\extract_historical_suppliers.py
python src\verify_historical.py
python src\verify_average.py
python src\verify_precision.py
python src\match_historical_current.py
python src\decompose_cost.py
python src\match_supplier_reasons.py
python src\inspect_evidence_units.py
python src\finalize_evidence.py
python src\build_ai_context.py
```
The preliminary `reconcile.py` single-supplier approach is superseded by the full supplier decomposition. Review validation outputs before continuing. Expected final context: 12 numeric product JSON files (200001–200012) and index.json. For the desktop app only, an authorized precomputed context directory is sufficient; full regression tests also require processed CSVs and derived evidence. Baseline 2025-12-31; current costing 2026-12-01. This sequence is documented from the implementation and prior runs, not rerun from raw data in this documentation review.
