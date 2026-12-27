## D3-T3: QA Test Set Evaluation

| Model | Dataset | Accuracy | Notes |
| --- | --- | --- | --- |
| Baseline (TF-IDF + LogisticRegression) | `data_test/qa_test.csv` (18 samples) | 0.944 | Most confused categories: **prescription** vs **general** (1 error) |

### Error Analysis
| Row | Message | True Category | Predicted | Reason |
| --- | --- | --- | --- | --- |
| 14 | Is there a generic alternative for this inhaler? | prescription | general | word never seen (terms like "generic", "alternative", and "inhaler" are likely rare/absent in training data) |

> Note: Evaluation was run on a temporary 18-sample test set (`data_test/qa_test.csv`) matching the 6 categories while awaiting the final QA handover.

## D3-T3: Independent Test Set Evaluation (data_test/qa_test.csv)

- Dataset: 36 balanced samples (6 per class, 0 missing, 0 duplicates)
- Accuracy: 0.6667 (24/36), Macro F1: 0.64
- Key error: lab_results recall 0.17 (mostly leaking into other intents)
