# Installation

## Windows installer
Obtain the authorized `RandicorPriceExplainer_Setup.exe`. Run the installer, choose a writable per-user directory (default `%LOCALAPPDATA%\Programs\RandicorPriceExplainer`), optionally select desktop shortcut and launch. The installer is unsigned; verify provenance before running. Uninstall through Windows installed apps or the generated uninstaller. Preserve any user-created reports and credentials separately before uninstalling.

## Portable build
Keep the executable, `_internal`, `.env.example` and `outputs/ai_context` together. No Python or Conda installation is required for the packaged app. Do not distribute the dataset without permission.

## Source installation (Windows CMD)
```cmd
conda create -n capstone1 python=3.12 -y
conda activate capstone1
python -m pip install -r requirements.txt
python -m pip check
python src\app.py
```
Supply the authorized data first. For live mode, copy `.env.example` to `.env`, configure your own key and an accessible model, then restart. Do not share `.env`. Practice Mode requires no key. See DATA_SETUP.md and SECURITY.md.
