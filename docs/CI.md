# Continuous integration

The repository includes a **source-only** Windows smoke test under `tests/test_public_smoke.py`. The workflow `.github/workflows/source-smoke.yml` is triggered on pull requests and pushes to `main`, or manually from the Actions tab.

The workflow:
1. Checks out the repository on a GitHub-hosted Windows runner.
2. Sets up Python 3.12.
3. Installs the pinned dependencies.
4. Runs four tests that require **no private data and no API access**.

The smoke suite checks the basic source/build layout, offline practice-provider behavior, an entirely mocked successful live response, and safe handling of an entirely mocked authentication error.

The separate `tests/test_fictional_sample.py` also verifies the fictional offline GUI context generator's totals, source-row fields and missing-reason fixture. It uses no company files or API calls. This is still **not** a test of the real SAP/Excel cleaning pipeline.

This is deliberately a narrow check. It does **not** run the 98 dataset-dependent tests or verify cost decomposition, GUI rendering, PDF correctness, the PyInstaller build, Inno Setup, or live API behavior. Do not put real datasets or API credentials into GitHub Actions. A failed workflow should be investigated rather than treated as a substitute for local acceptance tests.

To run the smoke checks locally:

```cmd
python -m pytest tests/test_public_smoke.py -q
```

To run the historical 98-test suite, restore the authorized local data according to [Data setup](DATA_SETUP.md) and execute `python -m pytest tests -q`.
