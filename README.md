# Credit Score Improvement Prediction and Loan Decision Support System
## Integrated AI/ML application

The root Dockerfile builds the signed-in React workspace, Node authentication gateway and Python FastAPI inference service. See [RELEASE.md](RELEASE.md) for the build, architecture and verification steps. The six prediction routes use the Python service in the integrated Docker image. Firebase handles authentication and private record storage.

Run `npm ci`, `npm run typecheck` and `npm run build` to build the web assets. Generated bundles and standalone HTML are created locally. Research reports are retained as documentation used by the app.

**Trained model file:** [`models/models.json`](models/models.json) contains the fitted trees for the six model variants, each with an original and a tuned version. The [Python model module](models/credit_model.py) loads this JSON for FastAPI and command line predictions. To regenerate it and the local `.joblib` training checkpoints, follow the [reproduction guide](research/README.md).

## Project structure

| Folder | Contents |
|---|---|
| [`backend/`](backend/) | Node.js gateway for Firebase-authenticated requests |
| [`frontend/`](frontend/) | React workspace and the connected and offline web app source |
| [`studio/`](studio/) | FastAPI inference service and local research interface |
| [`configs/`](configs/) | Sample Firebase web configuration |
| [`data/raw/`](data/raw/) | Dataset download instructions and input paths |
| [`notebooks/`](notebooks/) | Exploratory analysis of prepared datasets |
| [`models/`](models/) | Exported Histogram Gradient Boosting models and Python evaluator |
| [`src/`](src/) and [`research/`](research/) | Data preparation, experiments, training and local prediction commands |
| [`metrics/`](metrics/) and [`results/`](results/) | Aggregate holdout export script and machine-readable results |
| [`plots/`](plots/) | Credit category confusion matrix generated from the holdout results |
| [`predictions/`](predictions/) | Reproducible outputs for fictional profiles |
| [`reports/`](reports/) and [`tests/`](tests/) | Research reports and automated application checks |

The React workspace starts from [`frontend/shell.tsx`](frontend/shell.tsx). The root `server.js` launches the gateway, and `npm run build` bundles both web app modes.

## Model studio and Python research pipeline

This branch adds a local React and TypeScript research interface backed by FastAPI. The original Node and Firebase application below remains available. The studio consumes the same exported trees. Use fictional examples only. It operates separately from user accounts and does not access Firestore.

### Run the studio

From the repository root with Python 3.12 and Node 24, in a fresh virtual environment, run

    python -m pip install -r studio/requirements.txt
    (cd studio/web && npm ci --ignore-scripts && npm run build)
    python -m uvicorn studio.api:app --host 127.0.0.1 --port 8000

Open [Model studio](http://127.0.0.1:8000/) or [API documentation](http://127.0.0.1:8000/docs). Select a model and version, edit the engineered inputs if needed and run a prediction. The reference is fixed. For credit movement, the output is the estimated chance of category improvement. The other outputs estimate repayment difficulty or card default. These are educational estimates.

For a container build, run these commands from the repository root.

    docker build -f studio/Dockerfile -t credit-studio .
    docker run --rm -p 127.0.0.1:8000:8000 credit-studio

Keep this unauthenticated research service on loopback. It accepts engineered numerical vectors, with checks for feature names, missing flags and invalid numbers. It does not enforce the full application form rules. Use the account application for the original authenticated workflows.

### Evidence and limits

- [Reproduction guide](research/README.md) covers dataset provenance, cleaning, feature construction, training, cross-validation and export.
- [Holdout results](research/holdout.json) include confusion matrices, paired intervals and before/after scores. The studio shows the separate validation comparison.
- The API calculates exact grouped Shapley values by enumerating all feature-group coalitions against one fictional reference. It uses the definition directly without the shap package. Results depend on the reference and cannot establish causation.
- The monitor records request count, mean latency, mean estimated probability and maximum absolute explanation residual per model version. It stores no feature vectors. Counters reset on process restart. This cannot measure accuracy drift without subsequent outcome labels.
- To test, stop the service, install httpx==0.28.1 and playwright in the virtual environment, run python -m playwright install chromium, then sh studio/verify.sh. It checks example parity against Node, API schema rejection, all model pairs and both viewport widths.

A classroom application for comparing repayment plans, exploring credit category changes and reviewing loan risk estimates. Use fictional profiles only. The models do not issue official credit scores or lending decisions.

## Scope and claims

- The credit-improvement target is movement among dataset credit categories. It is not a numerical CIBIL score or a forecast of CIBIL points gained.
- The repayment and card-default models are separate experiments on separate public benchmark datasets. They are not a single unified borrower model and the application does not ingest live bank transactions or mobile-usage data.
- Loan-risk probabilities and study thresholds are educational estimates. They do not approve or reject applications, establish eligibility, or replace a lender's review.
- What-if views are model simulations, not causal evidence or guaranteed, personalized credit-improvement advice. Grouped Shapley explanations describe differences from a selected reference profile; they do not show what will happen if a person changes a financial behavior.
- Holdout results are retrospective because earlier baseline experiments had already examined that holdout. They are not independent external validation. Performance on Indian CIBIL applicants, subgroup fairness, and real-world outcome calibration have not been established.
- Current monitoring reports process-level request counts, latency, average estimates and explanation residuals. Its counters reset on restart and it cannot measure accuracy or drift without later outcome labels.

These limits are part of the project scope. Do not describe the prototype as a live CIBIL scoring engine, a mobile-transaction analyzer, or an automatic loan decision system.

## Linked borrower study

[Offline research script](research/linked_cohort.py) for a separate cohort with observed numerical scores and historical lender decisions. This experiment has no measured results yet. The three public benchmarks have incompatible identifiers. Never join them by row number or by matching financial amounts.

Install the research requirements and run from the repository root with three private CSV files outside the checkout.

    python research/linked_cohort.py /private/train.csv /private/validation.csv /private/future.csv

Each file needs this header and one complete application per borrower across the study.

    borrower_key,as_of,score_now,income,monthly_debt,utilisation_pct,delay_days,score_90d,approved

Use a stable pseudonymous key, YYYY-MM-DD application date and only information available before the decision. Use monthly income and obligations in a common currency, utilisation from 0 to 100 and signed days late. Supply authorised observations from the same bureau at application and 90 days later (300–900), including declined applicants. Encode the recorded lender decision as 1 for approved or 0 for declined. Include both classes in every period. Resolve missing follow-up and document selection bias before interpreting results.

The script rejects repeated borrowers and overlapping outcome windows. Validation selects between a zero-change baseline and boosted regression by mean absolute error in points. It selects classifier weights and a threshold by macro F1. The later file opens only after selection. Keep it under separate control until the pipeline is frozen. Archive the output hashes and commit ID. Once examined, retire that file from future confirmation studies. Code cannot detect prior inspection elsewhere.

Historical approval patterns may reproduce lender bias. The study issues no decisions and does not change the deployed models. Its results would apply only to the supplied cohort. The application displays the existing retrospective F1 comparison for each benchmark.

## Quick start

From the repository root with Node.js 24, run

    npm ci
    npm run build

Open the generated Module_18.html for the offline demo. Rebuild after changing the source. No Firebase setup is needed for this demo. On Windows, `run.bat` installs dependencies, builds and opens the offline demo. On macOS or Linux, use `./run.sh` and open the generated file.

## Module 18 · Integration and security testing

### How to review this build

Open Module_18_Test_Report.html to read the results. The standalone app covers the offline demonstration. To demonstrate accounts, start the local emulators and local server as described below. Run only against fictional profiles. Nothing in the test scripts requires a cloud account.

### Changes since the reviewed Module 17

- The dashboard waits for both reads to finish. If either fails, reload before editing or exporting. Account history replaces old values with a retry control if a new read fails.
- A concurrent change to a check-in stops an outdated edit or deletion. A second session trying to add the same month must reload. This uses a Firestore transaction and the timestamp of the previously loaded record.
- Retrying the same prediction from the same result screen reuses the pending record identifier if the acknowledgement is lost. A fresh calculation, page reload or another tab starts a separate save. Check history first if a result was interrupted.
- Sign-out clears the displayed records and account fields. Files already downloaded remain on disk.
- The existing Firestore rules and numeric model files are unchanged. The app requires verified accounts in connected mode. The added transaction checks are client safeguards, not changes to cloud permissions.

### Classroom demonstration

Open Module_18.html in a current browser with JavaScript enabled. The Offline demo badge identifies the standalone version. It performs the calculations locally with the saved models. No account, external code, emulator or internet connection is required. Session summaries disappear when the page is closed or refreshed. Use fictional data. The embedded research reports are read in isolated frames and do not share form state.

1. On My progress, show the fictional six-month example. Two of six payments were early or on time. Utilisation fell from 43.2% to 30.1%, a decline of 13.1 percentage points. Change the time window and switch the chart to utilisation.
2. Choose My records. Enter two fictional check-ins, leaving one month between them blank. The category line breaks at the missing month. Edit one entry and export the monthly table. A negative delay means early payment. The category order is Poor, Standard, Good. Movement counts the steps from the first to the last visible category.
3. Open Loan review, save the example, change one field and save again. Return to My progress and select the application model. Open the saved estimates to compare timestamps, export or delete. The x-axis counts saves. The two curves represent model versions. Each delta compares the oldest and latest visible estimates for one version. CSV probabilities range from zero to one and timestamps use UTC.
4. Switch to another model. Each variant has its own history. Self-reported check-ins never become model outputs or measured outcomes for saved predictions. No inputs are reconstructed from a summary.

### Earlier tools

1. Select Overview, then Compare plans. The example compares ₹5 lakh at 10% over 60 and 84 months. Compare the change in interest with the reduction in monthly payment. Switch to the prepaid schedule and export the 54 rows.
2. Select Review these EMIs. The budget check uses both amounts rounded upward to whole rupees. The one-off payment stays separate.
3. Under Loan review, compare 10.54% with 8.38%. Read both cutoffs and the explanation against the fixed reference. Change years employed to 60 to show a withheld estimate. Reset the example.
4. Select Save in this session, open Session saves and remove the summary. No server receives this offline example.
5. In Credit movement, choose Try what-if scenarios. The previous two months carry over. The starting utilisation target is five points lower, bounded by the study range. It is an editable example. Compare the four outcomes and inspect the training counts.
6. Open Research library for the eight original reports, including dataset checks, held-out results and explanations. On narrow screens use the top-left menu.

### Connected application

After the build, cloud mode requires a Firebase project with email and password authentication, Firestore and reviewed Firestore rules. Copy configs/firebase-web.example.json to web-config.json and fill in your Firebase web app settings. Keep credentials outside the repository. To use your configured project, run

    npm run cloud

Open http://127.0.0.1:3018/ on the same computer. The server is bound to loopback. The Firebase cloud badge identifies cloud mode. Use an email address you control for verification or recovery. Sign out on shared devices. The server runs locally, even when Firebase is online. No hosting or GitHub deployment is included.

To test without touching a real account, install Java 21 and run npm run emulators in one terminal. Wait for both emulators, then run npm start in another terminal at the repository root. Open the same local address. Use a fictional address ending in example.test. Verification and reset links are printed in the emulator terminal. The project demo-credit-lab is temporary. The default start command never writes to cloud Firestore.

### Data boundaries

The connected dashboard loads the latest 36 monthly records and latest 50 summaries, then applies the time filter locally. Older cloud records may reappear after deleting newer entries. Offline records expire on refresh. The example view is read-only and separate from the user's records. Exported CSVs remain on your device.

Check-ins use creditProfiles/{uid}/months/{YYYY-MM}. Each document stores the matching month, an integer category from 0 to 2, signed delay from −31 to 365 days, utilisation in tenths of a percent from 0 to 1000 and a server timestamp. The form rejects future months and duplicate additions in the loaded window. The connected client compares the prior server timestamp in a transaction before editing or deleting. Reload after a conflict. Older client versions do not perform this check. The rules verify ownership, email verification, types, ranges, key consistency and query limits. Cloud mode requires the included Firestore rules.

### Scope and limitations

The six tools use all 16 Module 12 calculation operations. Prediction and explanation requests use identical input profiles, plus an explicit reference for the comparison. The account area retains Module 13 profile editing and saving of the last 50 summaries, including removal. Only an explicit save writes a summary. 

The six model variants have original and candidate versions. Probability changes are in percentage points. These retrospective associations do not establish causation. The score target is category movement, not a numerical CIBIL score. The Home Credit and card studies use separate source conventions. Monthly rupee budget data never become a Home Credit application. No live underwriting or eligibility determination occurs.

The calculator uses fixed monthly reducing balances with no fees or taxes. Extra payments apply to Plan A after the selected EMI, up to the remaining balance. Avoid using this demonstration for real financial decisions.

### Build and checks

- Run node tests/calculations.js for missing months, year boundaries, movement, payment timing and model filters. `frontend/progress.js` implements the dashboard.
- `frontend/app.jsx` and `frontend/style.css` define the common UI. `frontend/demo.js` uses the bundled calculation library. `frontend/connected.js` uses Firebase and the authenticated API. npm run build produces both versions, including Module_18.html, index.html and client.js. Do not open index.html directly.
- lib contains the calculation engine and exported trees. reports contains the source reports. The project does not require the earlier M01–M17 folders to run.
- tests/offline.json and tests/connected.json record Chromium checks at 1366 and 390 pixels. tests/access.json records expected HTTP results. Tests use emulator identities, never live users. Real verification email delivery and authenticated writes to the cloud have not been exercised.
- Use Python 3.12 with pypdf, Playwright and Chromium for optional UI checks. Run python tests/browser.py for offline checks. Set CHROME_BIN only for a custom browser binary. From a Bash shell with the app stopped run npx --yes firebase-tools@15.40.0 emulators:exec --project demo-credit-lab --only auth,firestore "bash tests/run.sh" for the connected tests.
- Only a configuration template is included. No private service account is used. Review the existing prototype rules before broader release.

### Generate a personalised PDF

On My progress select a time window, chart metric and model. Select Create PDF report, check the counts, enter an optional alias and choose Download PDF. To reproduce the example use the fictional six-month view, Category and Category improvement with the alias Student 01. The selected model applies only to saved estimates. Check-ins are independent.

Use My records to export your session or verified account. Save a prediction or enter a monthly check-in first. Only saved values are included. A failed history request blocks personal export until a successful retry. The report name accepts up to 36 English letters, digits, spaces, dots, apostrophes, underscores, commas or hyphens. It is never written to the database. No extra account access or cloud configuration is required beyond Module 15.

PDF creation runs in the browser using bundled pdf-lib. Files are unencrypted and include the selected values. Do not enter real financial data. The UTC time shown for each save is independent of the local calendar filters. Differences use unrounded inputs. Short tables share a page. Each longer table uses up to 24 entries per page. Maximum output is six pages for 36 check-ins and 50 saved estimates. The report excludes loan form inputs, account identifiers and email addresses.

Run node tests/pdf.js for seven boundary checks. The browser tests extract actual PDF text and check page counts, labels and values on two viewport sizes in both modes. Connected tests use local emulators.

### Dashboard walkthrough

Open My progress. Select any point on a chart or use the previous and next controls to inspect a month or save. When a chart control has focus, Left and Right step through values. Home and End jump to the first and last entry. The highlighted point only changes the readout. Exports still cover every entry matching the date and model filters. The chart breaks across unreported months.

On a phone, use the top-left menu to switch tools. Escape or a tap outside closes the menu. On a keyboard, use the first Tab from the offline page to skip navigation. Switching filters preserves focus, and opening a form takes you to its first field. Wide data tables scroll inside their panels.

Run python tests/navigation.py after building for keyboard, chart and layout checks on the ten offline views. tests/navigation.json records the tested widths. The tests generate Chromium screenshots using fictional data. These browser checks do not establish accessibility certification or physical device coverage. The connected browser tests use the local demo project.

### Reproduce the checks

Use Node 24, Java 21, Python 3.12 with Playwright and pypdf, Chromium and Bash. Install dependencies using npm ci. Run python -m playwright install chromium if needed, or set CHROME_BIN for an existing Chromium executable. Stop other local emulator runs first. From this folder run bash tests/all.sh. The local test project is demo-credit-lab and uses ports 9099, 8080 and 3018. The testing command forces emulator mode. Avoid sharing the Firebase debug logs, which can contain temporary test links. Regenerating the report requires passing the tests first.

- access.js checks service responses, limits, allowed fields, account isolation and response headers. contracts.json records the comparison of example responses with the API specification. The 16 example response codes also appear in access.json.
- recovery.py creates two independent sessions for the same fictional account and a second fictional user. It interrupts selected requests locally, including dropping a successful commit acknowledgement. It stores only the names of completed checks.
- browser.py checks both account and offline workflows including CSV, PDF, draft values and the eight research reports. navigation.py exercises seven viewport sizes. No physical phone or external production service is involved.
