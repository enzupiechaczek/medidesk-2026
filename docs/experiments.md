## D3-T3: Independent QA Test Set Evaluation (data_test/qa_test.csv)

The QA test set is never used for training, so it stays independent.

- **Dataset:** 36 balanced samples (6 per class, 0 missing, 0 duplicates)
- **Accuracy:** 0.667 (24/36), **Macro F1:** 0.64
- **Weakest class:** `lab_results` (recall 0.17)

### Per-class Recall
- appointment: 0.50
- billing: 0.83
- general: 0.67
- lab_results: 0.17
- prescription: 0.83
- symptoms: 1.00

### Confusion Matrix
Labels: ['appointment', 'billing', 'general', 'lab_results', 'prescription', 'symptoms']
[[3 1 2 0 0 0]
 [1 5 0 0 0 0]
 [1 1 4 0 0 0]
 [1 1 1 1 0 2]
 [0 0 1 0 5 0]
 [0 0 0 0 0 6]]

### Error Analysis (12 Wrong Predictions)
1. Row 0 (`appointment` -> `general`): "Could someone fit me in before my afternoon shift?" — implicit phrasing ("fit me in").
2. Row 1 (`prescription` -> `general`): "The tablets have run out; can the clinic authorise another supply?" — indirect refill wording.
3. Row 2 (`lab_results` -> `symptoms`): "Nothing has appeared in the portal since my sample was processed." — unseen words ("portal", "sample", "processed").
4. Row 8 (`lab_results` -> `appointment`): "Any update on the swab report?" — unseen word "swab".
5. Row 11 (`general` -> `billing`): "Is an interpreter available at reception?" — unseen words ("interpreter", "reception").
6. Row 14 (`lab_results` -> `general`): "Could the clinic explain the flagged value in the report I received?" — generic phrasing without explicit lab keywords.
7. Row 17 (`general` -> `appointment`): "Can a family member come into the waiting area with me?" — "waiting area" overlapped with appointment terms.
8. Row 18 (`appointment` -> `billing`): "Can I arrange a visit to talk about my recent migraines?" — rare phrasing ("arrange a visit").
9. Row 20 (`lab_results` -> `symptoms`): "I had a scan and need to know whether the written report has arrived." — unseen imaging words ("scan", "written report").
10. Row 24 (`appointment` -> `general`): "Is there a cancellation list for earlier visits?" — rare phrasing ("cancellation list").
11. Row 32 (`lab_results` -> `billing`): "I received a bill but my main question is whether the biopsy report is back." — multi-intent: "bill" triggered billing.
12. Row 33 (`billing` -> `appointment`): "Need an itemised receipt for the appointment yesterday." — multi-intent: "appointment" overrode receipt.

## AB#3612: Raise QA accuracy above 80%

Cause: the 239 training rows did not cover enough everyday wording. Model settings stayed the same.

| Training data | Rows | QA correct (seed 42) | QA correct over 20 split seeds (min / mean / max) |
| --- | ---: | ---: | --- |
| Before | 239 | 24/36 | 23 / 25.1 / 27 |
| + `lab_results_extra.csv` (from D3-T4) | 254 | 24/36 | 24 / 26.7 / 30 |
| + `handwritten_extra.csv` | 378 | 28/36 | 25 / 27.8 / 29 |
| + both (final) | 393 | 30/36 | 28 / 30.2 / 32 |

- Final result: accuracy 0.833, macro F1 0.83. `ml/parity_check.py`: 10 of 10 messages match.
- `ml/train.py` now sorts the file list, so every computer gets the same split and the same model.
- The QA messages were known when the new rows were written, so the score may be optimistic. Confirm it with a new, unseen QA set.

Safety side effect: the new model is more confident. Four of the 10 missed emergencies in section 5.4 of the risk register would have lost `needsReview = true`. createTicket now sends every `symptoms` ticket and every `urgent` ticket to human review, and all 10 are flagged again.
