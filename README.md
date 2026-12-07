# Randicor Price Change Explainer

**Version 1.0.0** | Scenario 1 academic capstone | Windows desktop application

Analyzes historical and current BOM costs for the Randicor case study using exported SAP records and supplier spreadsheets. It separates supplier-price and exchange-rate effects, displays material drivers, and traces supplier-reported explanations to evidence. It does **not** write to SAP or require a live SAP connection.

## Quick start

Use the authorized Windows installer, or use Python 3.12 from the repository root:

```cmd
python -m pip install -r requirements.txt
python src/app.py
```

Supply authorized analytical data as described in [Data setup](docs/DATA_SETUP.md). A fresh clone does **not** contain the 12-product financial dataset and cannot display the original dashboard or run the entire dataset-dependent test suite until those inputs are supplied.

Practice Mode is offline; Live AI Mode requires your own API credentials, internet and authorization to transmit the relevant cost and supplier information.

## Features

- Twelve-product dashboard, dynamic charts, component and supplier evidence tables (with authorized data).
- Evidence-grounded supplier explanations with traceable sources and confidence classification.
- Supplier-price and foreign-exchange cost decomposition.
- PDF, DOCX, Markdown and TXT exports.
- Windows portable application and per-user installer.

## Documentation

[Architecture](docs/ARCHITECTURE.md) · [Installation](docs/INSTALLATION.md) · [User guide](docs/USER_GUIDE.md) · [Data setup](docs/DATA_SETUP.md) · [Testing](docs/TESTING.md) · [CI](docs/CI.md) · [Security](docs/SECURITY.md) · [Build](docs/BUILD.md) · [Changelog](CHANGELOG.md)

## Tests

With **authorized analytical data**, run the historical full suite:

```cmd
python -m pytest tests -q
```

From a clean clone without data, run **only** the source-only smoke tests:

```cmd
python -m pytest tests/test_public_smoke.py -q
```

GitHub Actions runs the data-free smoke checks on Windows; this is not a verification of financial calculations, the packaged application, or live AI.

## Validation and limitations

The development PC passed 98 automated tests. Manual user acceptance (15/15), portable executable (9/9) and installer lifecycle (12/12) checks were reported as passed. Independent clean-PC and packaged Live AI tests remain outstanding. The financial model equally weights suppliers, not actual purchased volume. Supplier claims are not independently verified, and AI reports require human review.

The repository excludes raw/processed datasets, generated context JSON and API credentials. No permission to distribute financial records or an installer containing them is implied.
