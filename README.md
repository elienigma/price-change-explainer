# Randicor Price Change Explainer

Version 1.0.0 | Scenario 1 academic capstone | Windows desktop application

Analyzes historical and current BOM costs for the Randicor case study using exported SAP records and supplier spreadsheets. It separates supplier-price and exchange-rate effects, displays component drivers and traces supplier-reported explanations to source records. It does not write to SAP or require a live SAP connection.

## Quick start
Use the authorized Windows installer, or create a Python 3.12 environment and install `requirements.txt`. Supply authorized analytical data as described in [Data setup](docs/DATA_SETUP.md), then run `python src/app.py`. Practice Mode is deterministic and offline; Live AI Mode requires an authorized dataset, internet and your own API credentials.

## Features
- Twelve products, dashboard, dynamic charts, component and supplier evidence tables.
- Evidence-grounded AI explanations with confidence and source references.
- PDF, DOCX, Markdown and TXT exports.
- Windows portable application and per-user installer.

## Documentation
- [Architecture](docs/ARCHITECTURE.md)
- [Installation](docs/INSTALLATION.md)
- [User guide](docs/USER_GUIDE.md)
- [Data setup](docs/DATA_SETUP.md)
- [Testing](docs/TESTING.md)
- [Security](docs/SECURITY.md)
- [Build instructions](docs/BUILD.md)
- [Changelog](CHANGELOG.md)

## Validation and limitations
98 automated tests passed on the development Windows PC; manual acceptance, portable executable and installer checks were reported as passed. Independent clean-PC and packaged Live AI tests remain outstanding. The financial model uses equal supplier weights, not actual purchase volumes. Supplier claims are not independently verified. AI reports require review. The repository excludes confidential data and credentials; a fresh clone alone cannot run the full dataset-dependent tests or dashboard. No licence to redistribute company data is implied.
