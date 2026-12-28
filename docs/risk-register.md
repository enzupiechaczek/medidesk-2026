
# MediDesk - Risk Register v1

## 1. Purpose

This document identifies potential risks in MediDesk and describes how the team can reduce them.

## 2. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|---|---|---|---|
| The model classifies a symptom message as general. | Medium | High | Review misclassified messages, improve the training data and test the model using labelled synthetic messages. |
| An urgent phrase is missed. | Medium | High | Test all agreed red-flag phrases, use case-insensitive matching and keep urgency detection separate from the model. |
| Real patient data is entered by mistake. | Medium | High | Use synthetic data only, display a clear warning and report accidental exposure immediately. |
| Sensitive data could be exposed if mistakenly stored in the public website S3 bucket. | Medium | High | Keep the public website bucket limited to static website files only. Store ticket data in DynamoDB and never in S3. Enable S3 Block Public Access on all other buckets containing sensitive data. |
| The API fails to create or retrieve a ticket. | Medium | Medium | Test API endpoints using Postman, validate responses and monitor CloudWatch logs. |
| Invalid or empty input causes an application error. | Medium | Medium | Validate user input and return appropriate error messages and HTTP status codes. |
| A dangerous message contains no agreed red-flag phrase. | Medium | High | Report gaps in the phrase list to the project lead and follow the team's escalation process. |

## 3. Risk Rating

Likelihood:

- Low: Unlikely to occur.
- Medium: May occur.
- High: Likely to occur.

Impact:

- Low: Minor effect on the application.
- Medium: Affects application functionality.
- High: May affect safety, privacy or critical functionality.

## 4. Risk Review

The QA and Governance team should review this register during testing and before release.

New risks should be added when identified. Existing risk ratings and mitigation measures should be updated based on test results.

The initial ratings are estimates and will be reviewed as testing progresses.
