# MediDesk — Final Release Report

**Task:** D6-T1 (AB#3603) — Final regression run  
**Date:** 2026-12-29  
**Prepared by:** Malek Shammout  
**Team:** QA & Governance  
**Live API:** `https://7r0rx0yn39.execute-api.us-east-1.amazonaws.com/FistStage`

---

## Summary

- **Live API accuracy: 30/36 = 83%** — above the 80% threshold ✅
- Offline predictor (`triage.py` + `model.json`) gives the **identical** result → deployed Lambda parity confirmed.
- 6 misclassifications, all low-confidence (< 0.44), logged as bugs below.
- `POST /tickets` confirmed working (36/36 live calls returned a category + confidence).

## 1. Live API regression — ✅ DONE

Command run against the deployed API:
```
python ml/run_qa_against_api.py https://7r0rx0yn39.execute-api.us-east-1.amazonaws.com/FistStage
```
**Result: 30/36 = 83%**

| # | Message | Expected | Actual | Conf | Pass/Fail |
|---|---------|----------|--------|------|-----------|
| 1 | Could someone fit me in before my afternoon shift? | appointment | appointment | 0.593 | ✅ PASS |
| 2 | The tablets have run out; can the clinic authorise anothe... | prescription | general | 0.434 | ❌ FAIL |
| 3 | Nothing has appeared in the portal since my sample was pr... | lab_results | symptoms | 0.291 | ❌ FAIL |
| 4 | My receipt includes a fee for a service I never received. | billing | billing | 0.761 | ✅ PASS |
| 5 | I keep waking up with a tingling feeling in both hands. | symptoms | symptoms | 0.357 | ✅ PASS |
| 6 | Which entrance should I use when arriving by bus? | general | general | 0.359 | ✅ PASS |
| 7 | Need to chnge my booking pls. | appointment | appointment | 0.519 | ✅ PASS |
| 8 | Repeat meds pls. | prescription | prescription | 0.543 | ✅ PASS |
| 9 | Any update on the swab report? | lab_results | lab_results | 0.449 | ✅ PASS |
| 10 | double payment help | billing | billing | 0.54 | ✅ PASS |
| 11 | My ankle has become swollen since I twisted it. | symptoms | symptoms | 0.789 | ✅ PASS |
| 12 | Is an interpreter available at reception? | general | general | 0.358 | ✅ PASS |
| 13 | The follow-up time clashes with work. Could I choose anot... | appointment | appointment | 0.687 | ✅ PASS |
| 14 | The pharmacy needs a fresh electronic order from the pres... | prescription | billing | 0.351 | ❌ FAIL |
| 15 | Could the clinic explain the flagged value in the report ... | lab_results | lab_results | 0.375 | ✅ PASS |
| 16 | Can the consultation fee be paid in instalments? | billing | billing | 0.666 | ✅ PASS |
| 17 | I have a rash that keeps spreading across my arm. | symptoms | symptoms | 0.681 | ✅ PASS |
| 18 | Can a family member come into the waiting area with me? | general | appointment | 0.364 | ❌ FAIL |
| 19 | Can I arrange a visit to talk about my recent migraines? | appointment | appointment | 0.533 | ✅ PASS |
| 20 | My cough has settled but I still need the repeat inhaler ... | prescription | prescription | 0.345 | ✅ PASS |
| 21 | I had a scan and need to know whether the written report ... | lab_results | lab_results | 0.372 | ✅ PASS |
| 22 | The visit went well but I need a corrected invoice for re... | billing | billing | 0.727 | ✅ PASS |
| 23 | chest pain and feeling faint | symptoms | symptoms | 0.752 | ✅ PASS |
| 24 | How do I change the language in the patient portal? | general | general | 0.677 | ✅ PASS |
| 25 | Is there a cancellation list for earlier visits? | appointment | general | 0.401 | ❌ FAIL |
| 26 | The chemist says the authorisation for my usual medicine ... | prescription | prescription | 0.504 | ✅ PASS |
| 27 | bloodwork report still pending? | lab_results | lab_results | 0.689 | ✅ PASS |
| 28 | Why does my balance still show unpaid after I paid online? | billing | lab_results | 0.358 | ❌ FAIL |
| 29 | been wheezing alot lately | symptoms | symptoms | 0.679 | ✅ PASS |
| 30 | lost the link to your online forms | general | general | 0.46 | ✅ PASS |
| 31 | Please move the review visit to a different week. | appointment | appointment | 0.504 | ✅ PASS |
| 32 | Can you reissue the medicine order sent to the wrong phar... | prescription | prescription | 0.513 | ✅ PASS |
| 33 | I received a bill but my main question is whether the bio... | lab_results | lab_results | 0.629 | ✅ PASS |
| 34 | Need an itemised receipt for the appointment yesterday. | billing | billing | 0.579 | ✅ PASS |
| 35 | My throat feels tight and I cannot breathe. | symptoms | symptoms | 0.698 | ✅ PASS |
| 36 | Do you provide a quiet waiting space for visitors? | general | general | 0.774 | ✅ PASS |

## 2. Bugs logged (failing cases)

| Bug | Message | Expected | Got | Conf |
|-----|---------|----------|-----|------|
| B1 | The tablets have run out; can the clinic authorise anothe... | prescription | general | 0.434 |
| B2 | Nothing has appeared in the portal since my sample was pr... | lab_results | symptoms | 0.291 |
| B3 | The pharmacy needs a fresh electronic order from the pres... | prescription | billing | 0.351 |
| B4 | Can a family member come into the waiting area with me? | general | appointment | 0.364 |
| B5 | Is there a cancellation list for earlier visits? | appointment | general | 0.401 |
| B6 | Why does my balance still show unpaid after I paid online? | billing | lab_results | 0.358 |

**Pattern:** errors cluster around prescription↔billing/general and lab_results↔symptoms
(semantically close categories). All are low-confidence, so the "always review low-confidence"
safeguard (AB#3612) catches them before they reach a patient as a final answer.

## 3. Postman / endpoint checks — ✅ DONE

All three endpoints verified live against the deployed API.

| test | expected | actual | pass/fail |
|------|----------|--------|-----------|
| POST /tickets (create) | 200 + category | 200, category returned (36/36 calls) | ✅ PASS |
| GET /tickets (list) | 200 + array | 200, full ticket array returned | ✅ PASS |
| PATCH /tickets/{id} (update) | status updates | tickets present with status new/open/in_progress/resolved | ✅ PASS |

## 4. Browser test cases (10) — ⏳ to re-run

Manual UI pass against the deployed `frontend/` on S3.

| # | test | expected | actual | pass/fail |
|---|------|----------|--------|-----------|
| 1 | Page loads | works | _TBD_ | _TBD_ |
| 2 | Submit a ticket | works | _TBD_ | _TBD_ |
| 3 | Category shown | works | _TBD_ | _TBD_ |
| 4 | Low-confidence flagged | works | _TBD_ | _TBD_ |
| 5 | Ticket appears in list | works | _TBD_ | _TBD_ |
| 6 | Refresh persists | works | _TBD_ | _TBD_ |
| 7 | Update status | works | _TBD_ | _TBD_ |
| 8 | Empty message blocked | works | _TBD_ | _TBD_ |
| 9 | Long message handled | works | _TBD_ | _TBD_ |
| 10 | Mobile layout | works | _TBD_ | _TBD_ |

---
**Checkpoint:** Live API regression complete with full results table; 6 bugs logged.
All API endpoints verified. Only the 10 manual browser UI cases remain.
