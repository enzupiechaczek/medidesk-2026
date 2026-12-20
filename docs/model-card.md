## 1. Intended use and users
- **Users:** Staff and internal operators.
- **Intended use:** MediDesk sorts and triages incoming messages for staff workflows.
- **Out of scope / Disclaimer:** MediDesk sorts messages for staff. It does not diagnose and must not be used for real patient care.
## 2. Data, training, and evaluation
- **Data sources:** Refer to `data/` in the repository; exact provenance, licensing, and preprocessing steps are pending teammate confirmation (`[TBD]`).
- **Training and model details:** Base architecture, hyperparameters, and training run details are pending teammate confirmation (`[TBD]`).
- **Evaluation:** Check `ml/` for evaluation scripts; quantitative metrics and subgroup results are pending teammate confirmation (`[TBD]`).

## 3. Limitations, risks, and ethical considerations
- **Non-clinical scope:** MediDesk is strictly for staff and internal operators; do not use it for diagnosis, triage, or real patient care.
- **Errors and hallucinations:** Outputs may be inaccurate or incomplete and require human review before acting.
- **Privacy and security:** Do not enter real patient identifiers (PHI/PII), credentials, or unapproved external data.
- **Bias and fairness:** Equity across cohorts and phrasing variations has not yet been audited (`[TBD]`).
