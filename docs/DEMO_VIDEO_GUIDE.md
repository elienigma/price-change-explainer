# Recording the required Scenario 1 demo video

**Grading requirement:** a working-prototype video **up to 3 minutes** that **plays inline on GitHub's README**, showing the path from input to procurement answer and at least one difficult case. Target **1 minute 45 seconds–2 minutes** to also satisfy the user's minimum-one-minute constraint.

A **1:44 captioned screenshot walkthrough** of captured application states was prepared separately. It is **supplementary**, not a continuous live recording: do not call the real-app demo completed until the following actions are recorded on your Windows machine and the recording plays from the README.

## Recommended single-take storyboard (1:50)

| Time | What to display/do | What to say or caption |
|---|---|---|
| 0:00–0:12 | Open authorized legacy SAP export files and historical BOM/supplier price-list folders; do not reveal personal paths | "SAP exports and Excel are read only. No direct SAP database connection." |
| 0:12–0:27 | Show CMD completing one preprocessing/validation stage (pre-run full pipeline if needed), and the product JSON output filenames | "The Python pipeline normalizes SAP values, matches suppliers and reconstructs product costs." |
| 0:27–0:42 | Open app, select **200001 — Rice Cooker 1.8L**, show historical RM58.0214, current RM61.6005 and +6.17% | "The product BOM rose RM3.5791. This is one BOM, not total spending." |
| 0:42–0:57 | Scroll charts and cost decomposition | "Supplier-price and foreign-exchange effects are calculated separately; rounding residual is disclosed." |
| 0:57–1:13 | Open **Component Analysis**, double-click a changed component, view **Supplier Evidence** | "Every changed component links to supplier records and source file, sheet and row." |
| 1:13–1:27 | Show a **hard case**: evidence with `REASON_MISSING`, `INFERRED_UNIT_REASON_MISSING` or a price mismatch | "An absent or conflicting reason is flagged; the system does not invent an explanation." |
| 1:27–1:41 | Open **AI Explanation → Practice Mode → Generate AI Explanation** and display the six-section answer | "Practice Mode works offline. Live AI is optional and shares data only when authorized." |
| 1:41–1:50 | Click **Export Generated Report**, save PDF and open it | "Procurement can export an evidence-grounded report for review." |

**Important:** the recorded app may show a different hard-case product; use an actual row present in the working dataset, not a mock quote or fabricated supplier claim. Include the source-trace panel in focus. You may shorten the intro and expand the hard-case proof to stay under three minutes.

## Record and compress

1. On Windows, use **Win + Shift + R** (Snipping Tool recording) or a screen recorder, capture app window plus small relevant CMD segment.
2. Use your voice or on-screen captions. Hide any real `.env`, API key, customer information, login email, private folders and unrelated apps.
3. Export H.264 MP4, ideally 1280×720 or 1920×1080, **duration 1–3 minutes** and **under 10 MB** for the GitHub attachment path recommended by the course.
4. Review the actual footage, checking screenshots have not been staged or modified to represent unperformed actions.

## Embed inside the README — required

The assignment's recommended method is **GitHub user attachments**, rather than committing an MP4 to Git history:

1. Visit this repository's **Issues → New issue**.
2. Drag your MP4 into the **issue body editor** and wait for upload to complete.
3. Copy the resulting `https://github.com/user-attachments/assets/<id>` URL. You do **not** need to create the issue.
4. Edit `README.md`: in the **Demo video** section, replace the pending notice with that **bare video URL alone on its own line**, with blank lines before/after. Avoid Markdown brackets, direct `raw.githubusercontent.com` links and HTML video tags, which may not embed on GitHub.
5. Verify **inline playback while signed out**, duration under three minutes, and that no secrets/private data appear.

A GitHub connector that edits repository text cannot automatically upload a local MP4 to the Issues attachment editor. Thus the video is **not yet hosted and embedded** as of this commit.

## Grading-sensitive verification

- [ ] Real screen interaction and one hard case captured (not static slides only).
- [ ] Cleaning scripts/input visible, source-linked supplier reason shown.
- [ ] Video length **1–3 minutes**.
- [ ] GitHub user-attachment URL appears bare in `README.md`.
- [ ] Inline player works without signing in.
- [ ] No key, password or sensitive company data in frames.
