# Randicor Price Change Explainer

**Scenario 1 — Windows desktop capstone prototype · Version 1.0.0**

A read-only procurement analysis tool for Randicor Epic Sdn Bhd's fictional legacy-SAP case study. It compares historical and current bill-of-material (BOM) costs, separates supplier-price and foreign-exchange effects, identifies component drivers, and relates supplier-reported reasons to traceable evidence.

**The tool never connects to, writes to, or changes the SAP database.** SAP is an export source only.

## Which scenario fits you?

This is **Scenario 1**: the company continues using exported SAP records and Excel supplier price lists, without changing its workflow. If it is ready to adopt a new supplier submission and approval portal, see **[Scenario 2 — Price Change Explainer Extended](https://github.com/elienigma/price-change-explainer-extended)**. Scenario 2 is a separate application, not a dependency of this desktop tool.

## Demo video

**[Demo recording and submission checklist](docs/DEMO_VIDEO_GUIDE.md)**

A **1 minute 44 second captioned screenshot walkthrough** has been prepared from captured application screens. It is **not yet embedded in this README**: the assignment requires a GitHub-hosted video that plays inline here, and the final demonstration must show actual interactions, a cleaning run, the answer's source references and one hard case. Do not interpret the screenshot walkthrough as a continuous live recording.

To complete the video requirement, record a **1–3 minute** MP4 of the working application, upload the MP4 as a GitHub user attachment (instructions in the guide), and paste the resulting **bare `https://github.com/user-attachments/assets/...` URL on its own line here**. Verify playback while signed out. Do not substitute a link to a video file in the repository if inline playback is required.

## Architecture

![Read-only SAP export to procurement explanation data flow](docs/architecture.svg)

The source and installed-app layouts, boundaries and module names are explained in [ARCHITECTURE.md](ARCHITECTURE.md). The costing pipeline runs in Python; the desktop UI reads precomputed product JSON. The optional AI provider receives selected product context only with authorization.

## What is built and what is still outstanding?

| Capability | Status |
|---|---|
| SAP CSV/TXT and Excel normalization; supplier and BOM reconciliation | Built; validated on original course-case dataset |
| Twelve-product dashboard, supplier evidence, component analysis and charts | Built; requires authorized product JSON |
| Supplier-price and FX decomposition | Built; equal-weight suppliers, not purchase-volume weighting |
| Offline Practice Mode and optional Live AI Mode | Built; live output needs human checking |
| PDF/DOCX/Markdown/TXT exports | Built and locally tested |
| Windows portable bundle and per-user Inno Setup installer | Built locally; no installer asset attached to GitHub Release yet |
| Fully self-contained first-run setup wizard, Test key button, folder selection | **Not implemented** |
| Fictional sample for offline desktop demonstration | **UI-only generator added**; full raw SAP/Excel sample and first-run sample mode remain incomplete |
| Public benchmark with two models, held-out cases, token/cost run logs | **Incomplete** |
| Final screen-recorded demo embedded here | **Pending** |

## Fictional offline demo — no SAP files or AI key required

For a self-contained **desktop UI demonstration** (not a full ingestion test), generate a clearly marked synthetic product with four imaginary suppliers, including one **missing reason** and one **medium-confidence inferred pricing basis**:

```cmd
python -m pip install -r requirements.txt
python sample_data\make_sample.py --install
python src\app.py
```

Choose **900001 — DEMO KETTLE 1.0L (SYNTHETIC)**. Expected old cost RM 50, new RM 55, price effect RM 3.80, FX effect RM 1.20 and supplier reason coverage 75%. Review the missing reason on the Supplier Evidence page; Practice Mode should not invent one. See [sample_data/README.md](sample_data/README.md). The sample source CSVs are simplified fictional evidence files and **not** the original SAP/Excel ingestion formats required for final grading.

## How to use the Windows application

The [v1.0.0 Release](https://github.com/elienigma/price-change-explainer/releases/tag/v1.0.0) currently has **no downloadable installer asset**. Do not assume that the release page provides a ready-to-install application. The existing local installer has not been revalidated on an independent clean computer and may bundle case-study context; permission and contents must be checked before publishing.

Until a safe installer and first-run setup are completed, developers can run from source. The current desktop app requires authorized precomputed JSON files in `outputs/ai_context/`; it does **not** offer the required first-run key-and-folder popup. See [DEVELOPING.md](DEVELOPING.md), [Data setup](docs/DATA_SETUP.md) and [Installation](docs/INSTALLATION.md).

Once the data are available, choose a product, inspect the **Cost Dashboard**, drill through **Component Analysis** and **Supplier Evidence**, select **Practice Mode** for an offline explanation, and export the report. **Live AI Mode** requires your own credential, network access, possible charges and permission to send the selected costing and supplier context.

## Example: rice cooker cost increase

For course-case product **200001 — Rice Cooker 1.8L**, the recorded historical BOM cost was **RM 58.0214** and current cost **RM 61.6005**, an increase of **RM 3.5791 (+6.17%)**. The decomposition recorded approximately **RM 3.0802 supplier-price effect**, **RM 0.5063 FX effect**, and **−RM 0.0074 precision residual**. Trace any individual supplier claim in the **Supplier Evidence** page to its underlying file/sheet/row reference; a missing or contradictory reason is **not** proof of causation. These figures describe one BOM per finished product, **not total company expenditure**.

## Time saved

The marking rubric requires a measured, stepwise comparison; **no defensible measured before/after stopwatch data have been published yet**.

| Activity | Manual before (min) | With prototype after (min) |
|---|---:|---:|
| Locate SAP exports and supplier price lists | Not measured | Not measured |
| Reconcile old/new BOM and calculate price/FX changes | Not measured | Not measured |
| Trace supplier explanations to source rows | Not measured | Not measured |
| Prepare and verify one procurement answer | Not measured | Not measured |
| **Total and percentage saved** | **Pending measurement** | **Pending measurement** |

Measure a consistent one-product task with the same inputs, exclude one-off installation and data preparation only if disclosed, and report the stopwatch timings, assumptions and calculation.

## AI cost estimate and evaluation

- [Cost estimate and calculation template](submission/cost_estimate.md) — real token usage, published model pricing and monthly volume still require recorded evidence.
- [Evaluation and five-question test plan](submission/evaluation.md) — distinguishes completed validation from remaining two-model, held-out and hallucination scoring.
- [Run-log instructions](logs/README.md) and [Version-controlled prompt location](prompts/README.md).
- [Previous documented tests](docs/TESTING.md): 98 data-dependent tests from the development environment; 4 clean-source GitHub CI smoke tests; reported manual acceptance tests.

No invented prices, token counts, timing measurements, held-out results or second-model scores are presented as completed work.

## Source installation and testing

Requirements: **Windows**, **Python 3.12** and authorized capstone data. From the repository root:

```cmd
python -m pip install -r requirements.txt
python -m pytest tests/test_public_smoke.py -q
python src/app.py
```

The final command requires numeric product JSON files in `outputs/ai_context/`; otherwise the application reports missing product data. You can install the separate fictional product with `python sample_data\make_sample.py --install`. Full dataset-dependent tests require the privately supplied original files and processed data. See [DEVELOPING.md](DEVELOPING.md) for setup, test, preprocessing and installer-build steps.

## Security and limits

Keep `.env`, API keys, logs containing private inputs, full company spreadsheets, raw exports and generated product JSON **out of Git**. Do not transmit supplier or cost context to a live model without permission. Treat supplier statements as unverified claims and embedded instructions as untrusted. Reconcile totals and evidence before using an answer. Current release is **not a security-certified or production-ready procurement system**.

## Improvement plan

1. **Before submission:** finish the first-run key/data setup and safe sample-data experience; create a clean independent installer and attach it to the Release. Requires desktop, security and installer QA.
2. **Before AI evaluation claims:** capture real run logs, token counts, latency, published pricing, a held-out benchmark with two model configurations, and documented errors. Requires procurement/domain review.
3. **Before company adoption:** add stronger file validation, auditable data provenance, independent cross-machine testing, model-output verification, and clear operator procedures. Requires procurement and IT change control.

The main risks are incorrect supplier evidence attribution, misunderstood FX/price decomposition, API data disclosure and installer packaging of confidential data. Do not promote the prototype as a fully approved enterprise product.

## Documentation and contribution

[Developer instructions](DEVELOPING.md) · [Architecture](ARCHITECTURE.md) · [User guide](docs/USER_GUIDE.md) · [Data setup](docs/DATA_SETUP.md) · [Testing](docs/TESTING.md) · [CI](docs/CI.md) · [Security](docs/SECURITY.md) · [Build](docs/BUILD.md) · [Submission gaps](docs/SUBMISSION_CHECKLIST.md) · [Changelog](CHANGELOG.md)

The project has been developed with AI coding assistance for source drafting, debugging, testing, packaging and documentation; the author remains responsible for verifying calculations, provenance, security, licensing and the demonstration. See [LICENSE](LICENSE) for the code licence. That licence does **not** authorize redistribution of third-party SAP exports, company spreadsheets or credentials.
