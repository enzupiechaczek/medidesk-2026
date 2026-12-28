## intended use
MediDesk is a staff and internal-operator triage assistant that sorts and triages incoming patient messages to support clinic workflows. It predicts one of six categories, and a fixed rule sets the urgent priority. It is strictly for staff/internal operators and is not for diagnosis or real patient care. Outputs may be inaccurate or incomplete and require human review before acting.
## training data
- Synthetic dataset containing 240 rows (239 rows after removing duplicates).
- Covers 6 categories (`appointment`, `billing`, `general`, `lab_results`, `prescription`, `symptoms`).
- Follows the D2-T7 labelling guide (`docs/labelling-guide.md`).

## performance
- Evaluated on the independent 36-row balanced QA test set (`data_test/qa_test.csv`, D3-T3 / PR #9).
- Accuracy: **0.667** (24/36), Macro F1: **0.64**.
- Weakest category: **`lab_results`** (recall **0.17**), followed by `appointment` (recall 0.50).
- Strongest categories: `symptoms` (recall 1.00), `billing` (recall 0.83), and `prescription` (recall 0.83).
