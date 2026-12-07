# User guide

1. Launch the application and choose a product in the sidebar.
2. Dashboard: inspect historical/current cost, change, price and FX effects and top component drivers.
3. Component Analysis: review component rows; double-click a component to open its supplier evidence.
4. Supplier Evidence: filter by component, select a supplier and inspect price, FX, confidence, reason and source references.
5. AI Explanation: choose Practice Mode for deterministic output or Live AI Mode for an external model. Confirm data-sharing and potential charges only if authorized.
6. Generate a report, review all six sections and compare figures against the dashboard. Unsupported evidence is not a verified cause.
7. Export as PDF, DOCX, Markdown or TXT to a writable location. Switching products clears the previous report; navigating pages retains the current report.

## Troubleshooting
Missing products: supply numeric product JSON files under `outputs/ai_context` beside the executable or project root. Live failure: check network, key, model access and quota; retry or use Practice Mode. Export failure: choose a writable path and close any open destination document. Never paste credentials into support logs.
