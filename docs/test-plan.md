
# MediDesk - Test Plan v1

## 1. Objective

The purpose of this test plan is to verify that MediDesk works correctly and safely before release.

## 2. Scope

The following components will be tested:

- Message classification model.
- Urgency detection and red-flag rules.
- Backend API and Lambda functions.
- Ticket creation and retrieval.
- Frontend and browser functionality.
- Input validation and error handling.

Only synthetic data will be used during testing.

## 3. Test Types

| Test Type | Description | Responsible Team |
|---|---|---|
| Unit Testing | Test individual functions and input validation. | Backend and AI |
| API Testing | Verify API responses, status codes and ticket operations using Postman. | Backend and QA |
| Browser Testing | Test the user interface, form submission and error messages. | Frontend and QA |
| Model Accuracy | Compare predicted categories with the expected labels in the QA test set. | AI and QA |
| Safety Testing | Verify red-flag detection and urgent message handling. | QA and Governance |

## 4. Model Classification

The model must return exactly one of the following categories:

- appointment
- prescription
- lab_results
- billing
- symptoms
- general

The expected category must follow the team's Message Labelling Guide.

Urgency must be determined separately from the category model.

## 5. Red-Flag Testing

The following terms and phrases must trigger urgent status:

- chest pain
- cannot breathe
- can't breathe
- cant breathe
- Cannot Breathe
- CAN'T BREATHE
- cAnNoT bReAtHe
- bleeding
- unconscious
- severe
- overdose
- suicid

Matching must be case-insensitive. The original category must remain separate from the urgency flag.

## 6. Pass Criteria

| Requirement | Pass Criteria |
|---|---|
| Model accuracy | At least 80% on the QA test set |
| Unit tests | 100% of required tests pass |
| API status codes | 100% match the expected status codes |
| Red-flag detection | 100% of messages containing agreed triggers are marked urgent |
| Browser tests | 100% of required test cases pass |
| Data privacy | Zero real patient records used during testing |

 The QA test set must remain hidden from the AI team until D3-T3. The 80% model accuracy score must be measured using messages the model has never seen before. 

## 7. Test Responsibilities

- AI team: Model accuracy and classification tests.
- Backend team: Lambda functions, API responses and database operations.
- Frontend team: User interface and browser functionality.
- QA and Governance team: Test cases, safety checks, risk review and final verification.

## 8. Test Results and Bug Reporting

Each test case should include:

- Test ID.
- Test description.
- Expected result.
- Actual result.
- Pass or Fail status.
- Screenshot or other evidence when applicable.

Failed tests must be reported in Azure DevOps and assigned to the responsible team member.

## 9. Completion Criteria

Testing is complete when all required pass criteria are met, test evidence is documented and identified defects are reviewed.

This document defines the planned tests. Actual test results will be recorded during execution.

## 10. Live API QA Accuracy Results (Task 3588 - D4-T7)

- **Date:** 2026-12-29
- **API URL:** `https://7r0rx0yn39.execute-api.us-east-1.amazonaws.com/FistStage`
- **Dataset:** `data_test/qa_test.csv` (36 test cases)
- **Script:** `ml/run_qa_against_api.py`
- **Result:** `24/36` (`67%`)
- **Pass Criteria:** At least 80% on the QA test set
- - **Status:** Fail (Below 80% threshold — Bug AB#3612 raised for the AI team)


## 11. Functional Defects

- **Check:** Verify that a `resolved` ticket cannot be changed back to `in_progress`.
- **Result:** `Fail` (Unexpected behavior)
- **Notes:** A `resolved` ticket was successfully set back to `in_progress` because the backend (`updateTicket`) only validates that the status value is valid, without enforcing transition rules. After reloading the page the status remained `in_progress` and it is also persisted as `in_progress` in DynamoDB.
- **Status:** Logged as Bug `AB#3613` and added to the Risk Register.

- **Check:** Verify that long messages stay inside the ticket card.
- **Result:** `Fail` (Unexpected behavior)
- **Notes:** The message box cuts the text at 500 characters, so a longer message cannot be submitted from the page. Long text with spaces wraps correctly, but a long word without spaces goes outside the ticket card and makes the page scroll sideways. Re-checked on the live site on 30 December 2026.
- **Status:** Logged as Bug `AB#3614` and added to the Risk Register.

## User-Facing Test Cases

| ID | Test Case | Actual Result | Status | Bug ID |
|---|---|---|---|---|
| TC-01 | Empty message submission | Rejected / prevented empty ticket creation | Pass | - |
| TC-02 | Message over 500 characters | Text is cut at 500 characters, but a long word without spaces goes outside the ticket card | Fail | AB#3614 |
| TC-03 | Urgent phrase triage | Ticket created with URGENT priority | Pass | - |
| TC-04 | Normal appointment message | Ticket created with NORMAL priority | Pass | - |
| TC-05 | Ambiguous / low-confidence message (live run model: model retrained in PR 30 (merge 5ffd8de), live since release PR 33 on 29 Dec 2026) | Flagged with NEEDS HUMAN REVIEW | Pass | - |
| TC-06 | Status buttons (In progress / Resolved) | Ticket status updated as expected | Pass | - |
| TC-07 | Persistence after Refresh | Updated ticket status persisted after reload | Pass | - |
| TC-08 | Mobile viewport responsiveness | Layout usable without overlap or clipping | Pass | - |
| TC-09 | Ticket status transition (`resolved` back to `in_progress`) | Issue reproduced as tracked | Fail | AB#3613 |
| TC-10 | End-to-end flow check | Submitted ticket appears and updates properly | Pass | - |
