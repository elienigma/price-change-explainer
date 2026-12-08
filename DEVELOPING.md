# Developer setup — Scenario 1

This document describes the **implemented** desktop Python source and known gaps. This is a developer guide, not a promise that the publicly available repository ships private data, a working first-run popup or a release installer.

## Prerequisites

- Windows 10 or 11 (64-bit), Python 3.12; Git for cloning.
- For a standalone Windows installer build: PyInstaller 6.22.3 and the locally used Inno Setup 7.1.1. The Inno Setup licensing terms and final clean-PC build must be checked independently.
- No Node.js or Docker is required for this Scenario 1 Python GUI. No SAP database connection is made.

## Clone and install from PowerShell

```powershell
git clone https://github.com/elienigma/price-change-explainer.git
Set-Location price-change-explainer
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m pip check
python -m pytest tests/test_public_smoke.py -q
```

If PowerShell blocks venv activation, use a Windows Command Prompt and `.venv\Scripts\activate.bat`. The original development environment used Conda `capstone1`, Python 3.12; it is not required.

## Configuration and authorized data

For offline **Practice Mode**, there is no need to call the AI API. For **Live AI Mode**, copy the template and privately supply your credential:

```powershell
Copy-Item .env.example .env
```

Only enter a credential if you are authorized to transmit the selected product/supplier context. Keep `.env` untracked. The shipped source currently loads `.env` from the project root. It does **not** implement the requested first-run setup wizard, masked key testing, user data directory or folder pickers.

See [docs/DATA_SETUP.md](docs/DATA_SETUP.md) for the six export filenames, two Excel input folders and the full sequence of Python cleaning, matching, decomposition and context-generation scripts. The repository does **not** contain the original course-case workbook dataset.

The desktop application reads numeric `outputs/ai_context/<product_id>.json` files. A fresh clone without such data will not show the original dashboard. Do not place sensitive or unapproved context JSON into Git or a public installer.

## Synthetic GUI sample without confidential data

From the repository root after installing the dependencies:

```powershell
python sample_data/make_sample.py --install
python src/app.py
```

This adds a fictional product **900001** to `outputs/ai_context/`, with three components and four suppliers. It deliberately includes a missing reason. Source references in this example point to generated synthetic CSVs. **This is not a full source-compatible SAP/Excel sample** and does not replace the real preprocessing validation; see [sample_data/README.md](sample_data/README.md).

## Start the interface

```powershell
python src/app.py
```

The app is a **CustomTkinter desktop window**, not a localhost web server. Use the left navigation: Cost Dashboard, Component Analysis, Supplier Evidence and AI Explanation. Practice Mode is deterministic, not an external LLM call.

## Run tests

```powershell
python -m pytest tests/test_public_smoke.py -q
```

With the full authorized raw and processed dataset in its expected paths:

```powershell
python -m pytest tests -q
```

The full tests were recorded as passing in the development environment; the GitHub Actions smoke workflow checks only the source-level tests without secrets or business data.

## Build portable Windows executable and installer

Follow [docs/BUILD.md](docs/BUILD.md). At a high level:

```powershell
python -m PyInstaller --noconfirm --clean --distpath dist --workpath build packaging\RandicorPriceExplainer.spec
```

The packaged executable needs authorized precomputed product JSON at `dist/RandicorPriceExplainer/outputs/ai_context/`. Review every included file and package **no real API key, full company data, raw SAP exports or passwords**. The current Inno Setup script in `packaging/RandicorPriceExplainer.iss` expects those JSONs; **do not publish its output until the source-safe sample-data/first-run user experience is completed and verified**. The source repository currently has no real sample contexts.

Build on Windows, compile the `.iss` using Inno Setup, install on a Windows PC with no Python/Node/Docker, check uninstall/reinstall and no leaked secrets. Upload a verified installer **to the GitHub Release**, not to the Git history. The automated `release.yml` publisher is **not yet implemented**.

## Where to change code

| Change | Main location |
|---|---|
| SAP export/Excel cleaning | `src/clean.py`, `src/clean_excel.py`, `src/clean_suppliers.py` |
| Historical supplier matching and decomposition | `src/extract_historical_suppliers.py`, `src/decompose_cost.py` |
| Supplier reason evidence/confidence | `src/match_supplier_reasons.py`, `src/finalize_evidence.py` |
| Product JSON contexts | `src/build_ai_context.py` |
| Dashboard and charts | `src/app.py`, `src/charts.py` |
| Component/supplier table | `src/analysis_tables.py` |
| Prompt and Practice Mode | `src/explain.py` |
| Provider and errors | `src/ai_provider.py` |
| Report and export | `src/report_renderer.py`, `src/report_export.py` |
| Windows packaging | `packaging/*.spec`, `packaging/*.iss` |

Use a working branch and PR, run tests, check for accidental credentials and private data, and keep separate Scenario 2 code in its [own repository](https://github.com/elienigma/price-change-explainer-extended).

## Project scope and outstanding items

See [docs/SUBMISSION_CHECKLIST.md](docs/SUBMISSION_CHECKLIST.md). In particular the first-run popup, source-compatible fictional sample data, public installer asset, evidence-backed token cost estimates, measured time savings, two-model held-out evaluation and embedded live video are not yet complete.
