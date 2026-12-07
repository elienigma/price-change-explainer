# Reproducible Windows build

Use Python 3.12, the pinned requirements and Inno Setup (observed versions PyInstaller 6.22.3 and Inno Setup 7.1.1). Run from project root. The revised configuration uses project-relative paths instead of developer-specific drive paths.

```cmd
python -m PyInstaller --noconfirm --clean --distpath dist --workpath build packaging\RandicorPriceExplainer.spec
mkdir dist\RandicorPriceExplainer\outputs\ai_context
xcopy outputs\ai_context\*.json dist\RandicorPriceExplainer\outputs\ai_context\ /Y
copy .env.example dist\RandicorPriceExplainer\.env.example
```
Open `packaging/RandicorPriceExplainer.iss` in Inno Setup and select Build > Compile. Output: `installer_output/RandicorPriceExplainer_Setup.exe`. Do not copy `.env`. Only use authorized contexts. Keep the full onedir package together. For low system disk space, build on a separate drive or redirect TEMP/TMP and PyInstaller cache; the installer script expects the distribution under the project root unless its paths are adjusted.

The original build and installer passed local testing. The revised relative-path configurations have not been compiled on Windows yet. Rebuild and retest before publishing. Inno Setup licensing must cover intended use.
