# Reproducible Windows build

Use Python 3.12, the pinned requirements and Inno Setup (development versions: PyInstaller 6.22.3 and Inno Setup 7.1.1).

Run the following from the **repository root** in Windows Command Prompt:

```cmd
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --clean --distpath dist --workpath build packaging\RandicorPriceExplainer.spec
mkdir dist\RandicorPriceExplainer\outputs\ai_context
xcopy outputs\ai_context\*.json dist\RandicorPriceExplainer\outputs\ai_context\ /Y
copy .env.example dist\RandicorPriceExplainer\.env.example
```

The PyInstaller spec is stored under `packaging/`. PyInstaller sets `SPECPATH` to the **directory containing the spec**, so `Path(SPECPATH).resolve().parent` points to the repository root. Do not change it to `parent.parent`.

Only include **authorized** context JSON files. Do not package the real `.env`, API keys, raw exports, processed financial tables or supplier workbooks.

Confirm that the `dist\RandicorPriceExplainer\` directory contains the executable, `_internal`, `.env.example` and authorized product JSON records.

## Inno Setup installer

Open `packaging/RandicorPriceExplainer.iss` in Inno Setup and select **Build > Compile**. Its source paths are relative to `packaging/`; the installer output is `installer_output/RandicorPriceExplainer_Setup.exe`. Keep the onedir output together.

The original build and installer passed local acceptance testing. **The revised relative-path build and installer configurations have not yet been compiled and acceptance-tested from a fresh clone.** Test on a clean Windows PC before wider distribution. The installer is unsigned. Ensure that your Inno Setup license covers the intended use.

## CI limitation

The GitHub Actions workflow runs four **dataset-free smoke tests**, not the full 98-test dataset-dependent regression suite. See [CI](CI.md) and [Testing](TESTING.md). No company data or API key is included in CI.
