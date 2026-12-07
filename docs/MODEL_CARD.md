### Model card

**Purpose:** research prototype to show how explainable machine learning could help a compliance analyst decide
which payments to review first. Not for live use.

**Model:** XGBoost trained with SMOTE on 31 features (transaction, account behaviour, velocity, network).
Explanations from TreeSHAP.

**Data:** IBM Transactions for Anti-Money Laundering, HI-Small (Altman et al., 2023). Fully synthetic; no personal
data. Trained on days 1-6, tuned on days 7-8, tested on days 9-18.

**Intended users:** compliance analysts and MLROs, as decision support. Every escalation and SAR decision is
made by a person.

**Known limitations:**
- Synthetic data: laundering patterns were designed by the simulator, so results may not transfer to real data
- Strong reliance on payment method (all top alerts are ACH) and some reliance on hour of day
- Weak on laundering that does not follow a named scheme
- Only 18 days of history; no KYC, sanctions, PEP or country information
- Each experiment was run once with one random seed

**Before any real use:** validation on real, protected data; testing with analysts; a data protection impact
assessment; ongoing monitoring of performance and drift.
