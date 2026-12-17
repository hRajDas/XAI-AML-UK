# Explainable AML Alert Review

**An Explainable AI Approach to Anti-Money Laundering Detection in UK Fintech Compliance**

BSc (Hons) Computer Science final-year project, University of West London (2026).
Author: Dhiraj Prasad Das · Supervisor: Prof. Nasser Matoorianpour

> Research prototype on fully synthetic data. It ranks and explains alerts; every escalation and SAR decision stays with a person. Not for live use.

![Investigation page](docs/web_investigate.png)

## What it does

Money-laundering detection in UK firms still relies heavily on fixed rules, which produce large numbers of false alerts. This project:

1. Builds **31 behavioural features** in four layers (transaction, account behaviour, velocity, network) from 5 million payments.
2. Compares a **rule baseline** with Logistic Regression, Random Forest and **XGBoost** (with SMOTE for class imbalance).
3. Explains every alert with **SHAP**, turned into plain-English reasons.
4. Adds an **investigation pack** based on UK guidance (FCA Financial Crime Guide, JMLSG, NCA SAR guidance): expected activity, the FCA "money in, similar money out" red flag, rule checks, a two-step money trail and a draft note in the NCA's structure.
5. Presents it all in a **web application** with an alert queue, cases, analyst decisions and an audit log.

## Key results (unseen test period, days 9-18, 863,900 payments)

| | Alerts | Real laundering among alerts |
|---|---|---|
| Rule system (7 scenarios) | 140,298 | 0.37% |
| XGBoost + SMOTE, top 0.1% | 863 | 90.2% |

- PR-AUC **0.679** (random guessing ≈ 0.002)
- The top 0.1% of payments catches **48.3%** of all laundering in the test period
- 863 alerts grouped into **289 cases**

## How the model was trained and chosen

Every choice was checked on the **validation period** (days 7-8); the test period was used once, at the end.

| Validation PR-AUC | |
|---|---|
| XGBoost, no imbalance handling | 0.574 |
| **XGBoost + SMOTE (final model)** | **0.572** |
| Random Forest (class weighting) | 0.544 |
| Random Forest + SMOTE | 0.528 |
| Logistic Regression | 0.197 |

- **Tuning:** tree depth (5, 7, 9) x learning rate (0.05, 0.1). The best setting beat the final model by 0.003, within run-to-run noise, so the final model was kept.
- **Three random seeds:** SMOTE's gain was within the noise (+0.003), but it made results ten times more stable (±0.001 vs ±0.010).
- **Over-fitting check:** PR-AUC 0.699 train, 0.572 validation, 0.678 test.
- **False alarms:** almost all were small, isolated payments from accounts returning after a quiet spell.

Full results are in `results/`.

## Repository structure

| Folder | Contents |
|---|---|
| `notebook/` | The Google Colab notebook: data preparation, features, models, SHAP, investigation packs and export |
| `web/` | The web application (static HTML and JavaScript, no server). Open `web/index.html` in a browser to run it offline |
| `prototype_gradio/` | The first review app (Gradio), kept as a prototype and backup |
| `tools/` | `make_data.py`: converts the notebook's exported files into `web/data.js` |
| `results/` | Model selection results, over-fitting check, confusion matrices and charts |
| `docs/` | Model card, version history and screenshots |

## How to run

**Web app:** download the `web` folder and double-click `index.html`. No installation and no internet needed. Decisions are stored in your browser and can be exported as CSV from the Audit log page.

**Full pipeline:** open the notebook in Google Colab and run all cells (about 45 minutes). The dataset is downloaded from Kaggle (IBM Transactions for Anti-Money Laundering, HI-Small).

## Data

IBM Transactions for Anti-Money Laundering (Altman et al., 2023), HI-Small: 5,078,345 fully synthetic transactions, no personal data. The dataset itself is not stored in this repository.

## Limitations

Synthetic data only; no KYC, sanctions, PEP or country information; 18 days of history; the model relies heavily on payment method; SHAP reasons look at one day and can call an active account "quiet". See `docs/MODEL_CARD.md`.

## Academic integrity

Generative AI (Claude, Anthropic) was used as a coding and writing assistant during this project, as declared in the project report in line with UWL policy.
