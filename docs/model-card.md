## intended use
MediDesk is a staff and internal-operator triage assistant that sorts and triages incoming patient messages to support clinic workflows. It predicts one of six categories, and a fixed rule sets the urgent priority. It is strictly for staff/internal operators and is not for diagnosis or real patient care. Outputs may be inaccurate or incomplete and require human review before acting.
## training data
- Synthetic dataset containing 393 rows after removing duplicates (239 original rows, 15 extra `lab_results` rows from D3-T4 and 139 varied rows added for AB#3612).
- Covers 6 categories (`appointment`, `billing`, `general`, `lab_results`, `prescription`, `symptoms`).
- Follows the D2-T7 labelling guide (`docs/labelling-guide.md`).

## performance
- Evaluated on the independent 36-row balanced QA test set (`data_test/qa_test.csv`, D3-T3 / PR #9).
- Accuracy: **0.833** (30/36), Macro F1: **0.83**. The previous model scored 0.667 (24/36).
- Weakest category: `prescription` (recall 0.67). Strongest: `symptoms` (recall 1.00). All others: recall 0.83.
- Limitation: the QA messages and their error analysis were already known when the new training rows were written. No QA message was copied, but the score may be optimistic. Confirm it with a new, unseen QA set.
- Every `symptoms` ticket and every `urgent` ticket is sent to human review, whatever the model confidence.
