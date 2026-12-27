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

## D3-T4 — Model experiments

Each run started from the D3-T3 baseline and changed only the setting shown.
I retrained with the original split (seed 42) and ran `ml/evaluate_qa.py`
on the same 36 QA messages. The QA dataset stayed unchanged. Only run 6 changed the training data.

| Run | Change from baseline | QA before | QA after | Correct |
| --- | --- | ---: | ---: | ---: |
| 1 | `C` from 10 to 1 | 66.67% | 63.89% | 23/36 |
| 2 | `C` from 10 to 100 | 66.67% | 66.67% | 24/36 |
| 3 | `ngram_range` from (1, 2) to (1, 1) | 66.67% | 63.89% | 23/36 |
| 4 | `ngram_range` from (1, 2) to (1, 3) | 66.67% | 66.67% | 24/36 |
| 5 | Removed `class_weight="balanced"` | 66.67% | 66.67% | 24/36 |
| 6 | Added 15 original lab_results messages | 66.67% | 66.67% | 24/36 |

Run 6 increased the dataset from 239 to 254 rows. The same split settings
assigned 12 new messages to training and 3 to validation. The split also
reshuffled existing rows. Correct lab_results predictions rose from 1/6
to 5/6, while other categories fell from 23/30 to 19/30. None of the new
messages matched existing training or QA messages after normalization.

To reproduce run 6, copy [the 15 messages](lab_results_extra.csv) into
`data/` as `lab_results_extra.csv`, run `python ml/train.py` and then
`python ml/evaluate_qa.py`. The CSV stays in `docs/` by default because
overall accuracy tied the baseline.

No change beat the baseline, so `ml/train.py` retains `C=10`,
`ngram_range=(1, 2)` and `class_weight="balanced"`. Retraining the
original model and evaluating it again confirmed 24/36 correct (66.67%).
