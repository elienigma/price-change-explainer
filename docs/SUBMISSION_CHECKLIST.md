# Scenario 1 submission readiness (source-grounded)

This checklist follows the original course's `SUBMISSION.md` and `GRADING_CRITERIA_STUDENT.md`. **Installed / written documentation is not proof of working behavior.** All pending items below must be checked rather than assumed.

## Verified repository items

- [x] Public GitHub repository and non-empty README.
- [x] Source code and source-only CI workflow present.
- [x] MIT licence file added.
- [x] `DEVELOPING.md` and root `ARCHITECTURE.md` added; architecture SVG included (course guide requests PNG; PNG conversion still pending).
- [x] `submission/cost_estimate.md`, `submission/evaluation.md`, `prompts/README.md`, `logs/README.md` added, **but** the evidence sections still need real measured values and two-model evaluation.
- [x] Explicit link to Scenario 2 repository.
- [x] Windows installer build files in `packaging/`.

## Submission-critical work remaining

- [ ] Embed a **real 1–3 minute screen-recorded demo** as a GitHub attachment playable inline in README; include cleaning, a working UI answer, source tracing and a hard case.
- [x] A **fictional UI-only** `sample_data/make_sample.py` generator exists and creates a runnable product context plus simplified evidence CSVs; it is not real SAP/Excel input.
- [ ] Prepare a **source-compatible** fictional raw SAP CSV/TXT + Excel sample (maximum 3 products), accepted by the real preprocessing scripts and first-run setup; keep evaluation holdouts outside it.
- [ ] Implement **first-run popup** with key validation, legacy export and Excel folder selection, sample-mode button and safe settings in the user's data directory. **Current GUI does not offer this.**
- [ ] Build a **company-data-free, key-free** installer; test independently on a clean Windows 10/11 computer without Python, Node or Docker.
- [ ] Attach verified `.exe` installer **to v1.0.0 or a newer GitHub Release** (current v1.0.0 has zero assets) and add a user-facing download link.
- [ ] Add/verify the recommended `.github/workflows/release.yml` Windows build/publish workflow once the safe user installer is implemented; current CI tests source only.
- [ ] Measure manual vs prototype task times and calculate percentage saved with assumptions.
- [ ] Capture scrubbed provider run logs including input/output tokens, wall-clock time, prompt version, cost calculation and pricing source/date.
- [ ] Evaluate **at least five questions** including missing/vague and multi-supplier cases, use held-out products and **compare two model configurations** with hallucination/error counts.
- [ ] Add secure spreadsheet file validation limits and negative cases; improve failure behavior, prompt injection adversarial tests and independently checked AI outputs.
- [ ] Convert architecture diagram to course-requested `docs/architecture.png`, or confirm SVG is accepted.
- [ ] After both public repositories are complete, hand in a **separate** `name_capstone1.txt` with the user's own full name and both URLs; do not publish private identity data here without permission.

## Safety constraints

Never commit company data or `.env`, API keys, private screenshots, personally identifying data, generated proprietary JSON, installer bundles with original data or the legacy Docker/SAP image. Automated smoke CI passing does **not** certify the installer, pricing model or live LLM.

See [DEVELOPING.md](../DEVELOPING.md), [Demo guide](DEMO_VIDEO_GUIDE.md), [Cost](../submission/cost_estimate.md), [Evaluation](../submission/evaluation.md) and [Tests](TESTING.md).
