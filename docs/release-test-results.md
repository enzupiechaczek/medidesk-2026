# MediDesk - Release Test Results

**Task:** D6-T1 (AB#3603), final release tests  
**Tested by:** Abdulsalam Alhashmi  
**Team:** QA and Governance  
**Dates:** 29-30 December 2026  
**Deployed version:** `main`, commit `52d1d6a` (PR #33). `main` is now at `922ec3b` (PR #37). That change is docs only, so the tested code is the same.  
**Live API:** `https://7r0rx0yn39.execute-api.us-east-1.amazonaws.com/FistStage`  
**Website:** `http://medibesk-bucket.s3-website-us-east-1.amazonaws.com` (`medibesk-bucket` is the real bucket name)  
**Data:** synthetic messages only

[release-report.md](release-report.md) is the release sign-off. This file is a second, separate test run that supports it. It adds the Postman run and a new browser test run.

## 1. Summary

| Test group | Result | Pass/Fail |
|------------|--------|-----------|
| QA accuracy on the live API | 30/36 = 83% (pass mark 80%) | ✅ PASS |
| Postman collection | 4 of 4 requests returned the expected code | ✅ PASS |
| Browser test cases | 8 of 10 passed, 2 known bugs still open | ❌ 2 FAIL |

## 2. QA accuracy

Command, from the repo root:

```
python ml/run_qa_against_api.py https://7r0rx0yn39.execute-api.us-east-1.amazonaws.com/FistStage
```

| Test | Expected | Actual | Pass/Fail |
|------|----------|--------|-----------|
| QA set, 36 messages | At least 80% correct category | 30/36 = 83% | ✅ PASS |

The 6 messages with a wrong category:

| Message (first words) | Expected | Actual | Confidence | Bug |
|-----------------------|----------|--------|------------|-----|
| The tablets have run out; can the clinic authorise | prescription | general | 0.434 | AB#3615 |
| Nothing has appeared in the portal since my sample | lab_results | symptoms | 0.291 | AB#3616 |
| The pharmacy needs a fresh electronic order from | prescription | billing | 0.351 | AB#3617 |
| Can a family member come into the waiting area | general | appointment | 0.364 | AB#3618 |
| Is there a cancellation list for earlier visits? | appointment | general | 0.401 | AB#3619 |
| Why does my balance still show unpaid after I paid | billing | lab_results | 0.358 | AB#3620 |

All 6 have a confidence below 0.5, so they go to human review. A ticket is always flagged when the
category is `symptoms`, the priority is `urgent`, or the confidence is below 0.5. See
[section 5.5 of the risk register](risk-register.md#55-new-model-and-always-review-rule-ab3612).

The 83% may be optimistic, because the QA messages were known when the new training rows were
written.

## 3. Postman collection

Collection `MediDesk`, environment `MediDesk Dev`. The collection has no automatic
tests, so I compared the status codes by hand.

| Test | Expected | Actual | Pass/Fail |
|------|----------|--------|-----------|
| Create Urgent Ticket (POST) | 201 | 201 | ✅ PASS |
| Get All Tickets (GET) | 200 | 200 | ✅ PASS |
| Resolve Ticket (PATCH) | 200 | 200 | ✅ PASS |
| Reject Empty Message (POST) | 400 | 400 | ✅ PASS |

## 4. Browser test cases

I ran the 10 test cases from the first version of PR #35 (commit `0f2d22a`) on the live website
(Safari on Mac, and an iPhone for TC-08).

TC-10 is different from the current PR #35. In the first version, TC-10 was "Error handling on
invalid input" (special characters or spaces only). It was later changed to "End-to-end flow check".
My TC-06 and TC-07 cover that flow with one ticket: it was submitted, shown in the list, changed to
in progress and resolved, and was still resolved after a page refresh.

| Test | Expected | Actual | Pass/Fail |
|------|----------|--------|-----------|
| TC-01 Empty message | Blocked with a message | "Please type a message." shown, no ticket created | ✅ PASS |
| TC-02 More than 500 characters | Rejected or handled safely | Text is cut at 500 characters, but a long word without spaces goes outside the ticket card | ❌ FAIL (AB#3614) |
| TC-03 Urgent message | URGENT priority | URGENT, symptoms, 70% sure, first in the list | ✅ PASS |
| TC-04 Normal appointment | NORMAL priority | NORMAL, appointment, 85% sure | ✅ PASS |
| TC-05 Low confidence message | NEEDS HUMAN REVIEW is shown | 27% sure, NEEDS HUMAN REVIEW shown | ✅ PASS |
| TC-06 Status buttons | Status changes to in progress, then resolved | Status changed both times and was saved in the backend | ✅ PASS |
| TC-07 Page refresh | Ticket and status stay the same | Ticket still there, status still resolved | ✅ PASS |
| TC-08 Phone screen | Nothing overlaps or is cut off | Text wraps and buttons are fully visible on an iPhone | ✅ PASS |
| TC-09 Reopen a resolved ticket | Change is blocked | Resolved ticket changed back to in_progress | ❌ FAIL (AB#3613) |
| TC-10 Special characters and spaces only | Handled safely, no empty ticket saved | Spaces only was blocked, special characters shown as plain text | ✅ PASS |

## 5. Open bugs from the browser tests

| Bug | Test | Description |
|-----|------|-------------|
| AB#3614 | TC-02 | A long word without spaces goes outside the ticket card |
| AB#3613 | TC-09 | A resolved ticket can be changed back to in progress |

Both were already logged, so I did not create new bugs.