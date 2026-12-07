## What's new

### Version 1.2 - fixes after testing (5-7 December 2026)
- Accounts with only 1-2 earlier payments now described as having "little history" instead of "regularly active" (18 alerts)
- "What's new" page link fixed

### Version 1.1 - custom web app (5 December 2026)
- Rebuilt as a static web app (HTML and JavaScript) instead of Gradio: no server, data stays in the analyst's browser, free hosting
- Overview page comparing the model with the rule system
- Interactive SHAP chart and money-trail map
- Sortable, filterable alert queue with review status; previous/next navigation
- Editable, copyable, downloadable draft note; audit log exportable as CSV
- Ground truth hidden by default

### Version 1.0 - live app (December 2026)
- Hosted as a stand-alone web app that loads pre-computed results in seconds
- **Investigation pack v2**, based on UK guidance (FCA Financial Crime Guide, NCA SAR guidance, JMLSG):
  - each payment compared with the sender's own usual payments (expected activity)
  - FCA red flag check: money paid out shortly after a similar amount came in
  - rule checks shown alongside the model (hybrid view), so very large payments are not missed
  - money trail extended to a second hop (where the money went next)
  - draft note structured as the NCA asks: who, what, where, when, why and how, destination of funds, next steps
  - suspicious transactions listed in a structured table
- **Cases**: alerts that share an account are grouped together
- **Analyst decisions and audit log**: decision, rationale, analyst, time and model version recorded
- Model card and this page added

### Version 0.3 - investigation pack (4 December 2026)
Added after review by an AML practitioner, who found the first explanations too generic:
- account history: new, dormant then active, or regularly active
- amount compared with other payments in the same currency
- money trail tables, network picture and a draft escalation note
- wording fixes ("only 1 payment that hour"; "mule-like" only above 70% pass-through)

### Version 0.2 - explanations and review app (4 December 2026)
- Reasons say whether a value is unusually high or low
- Payment method, currency and time shown as context, not as reasons
- Main behaviour label for each alert; detection measured for each laundering scheme
- Excel alert file and a first interactive review app

### Version 0.1 - research prototype (1 December 2026)
- IBM AML HI-Small dataset (5,078,345 transactions), time-based split
- 31 features in four layers: transaction, account behaviour, velocity, network
- Rule baseline (corrected), Logistic Regression, Random Forest, XGBoost; SMOTE compared with class weighting
- SHAP explanations
