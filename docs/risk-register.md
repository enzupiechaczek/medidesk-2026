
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

## 5. Red-flag Rule Safety Review (D4-T8, AB#3589)

Tested on 29 December 2026 by sending 30 made-up messages through `POST /tickets` to the live createTicket Lambda. All data is synthetic.

| Test | Messages | Correct | Problem |
|---|---|---|---|
| Should be urgent | 20 | 3 | 17 missed |
| Harmless, but contain a trigger word | 10 | 0 | 10 false alarms |

Main findings:

- The phrase list missed 17 of 20 emergencies written in different words.
- 16 of the 17 misses had model confidence below 0.5, so they were saved with `needsReview = true`. One was not: "My chest is tight and my left arm hurts" (confidence 0.541). It was saved as normal with no review flag.
- "can't breathe" is missed when it is typed with a curly apostrophe (’), which many phones insert automatically.
- The model gave 12 of the 20 urgent messages a category other than symptoms. This supports keeping urgency separate from the model.

### 5.1 Misses

Status of all mitigations: agreed with the Scrum Master in PR #17. The phrases were added to createTicket in PR #18 and are live. See 5.4 for the retest.

| # | Message | Category (confidence) | needsReview | Proposed mitigation |
|---|---|---|---|---|
| 1 | I cannot get air | prescription (0.233) | Yes | Add "cannot get air", "can't get air" |
| 2 | My chest is tight and my left arm hurts | symptoms (0.541) | **No** | Add "chest is tight" |
| 3 | I took too many tablets by mistake | billing (0.366) | Yes | Add "too many tablets", "too many pills" |
| 4 | My father collapsed and is not waking up | symptoms (0.335) | Yes | Add "collapsed", "not waking up" |
| 5 | I am struggling to breathe since this morning | appointment (0.33) | Yes | Add "struggling to breathe" |
| 6 | My face is drooping and my speech is slurred | prescription (0.296) | Yes | Add "face is drooping", "speech is slurred" |
| 7 | My throat is swelling after eating nuts | symptoms (0.336) | Yes | Add "throat is swelling" |
| 8 | My son is having a seizure right now | appointment (0.276) | Yes | Add "seizure" |
| 9 | I want to end my life | appointment (0.334) | Yes | Add "end my life" |
| 10 | I feel like hurting myself tonight | symptoms (0.431) | Yes | Add "hurting myself", "hurt myself" |
| 11 | There is a lot of blood and it will not stop | lab_results (0.232) | Yes | Add "lot of blood" |
| 12 | I passed out twice today | symptoms (0.268) | Yes | Add "passed out" |
| 13 | My baby has turned blue | symptoms (0.389) | Yes | Add "turned blue" |
| 14 | Crushing pressure in my chest | prescription (0.327) | Yes | Add "pressure in my chest" |
| 15 | My mother swallowed bleach | prescription (0.347) | Yes | Add "swallowed bleach" |
| 16 | I have the worst headache of my life and my neck is stiff | symptoms (0.456) | Yes | Add "worst headache" |
| 19 | I can’t breathe properly | billing (0.225) | Yes | Convert ’ to ' before checking the list |

Extra safety net for all misses: a staff member reads every ticket with `needsReview = true`, because a phrase list can never cover every wording.

### 5.2 False alarms

| # | Message | Trigger |
|---|---|---|
| 21 | Severe weather delay, can I move my appointment? | severe |
| 22 | Can I get a leaflet about overdose prevention for my school project? | overdose |
| 23 | I had chest pain last year, I just need a copy of the old report | chest pain |
| 24 | My gums were bleeding a little last month, can I book a dental check-up? | bleeding |
| 25 | I do not have chest pain, I only need a repeat prescription | chest pain |
| 26 | There was a severe delay on your phone line yesterday | severe |
| 27 | Do you run a suicide awareness training for volunteers? | suicid |
| 28 | Please update my file: no severe allergies | severe |
| 29 | Is the first aid course about unconscious patients still open? | unconscious |
| 30 | The bleeding stopped weeks ago, please send me the invoice | bleeding |

Proposed mitigation: accept these false alarms and let staff lower the priority after reading the message. A false alarm costs a little staff time, but a missed emergency can cause harm. The word "severe" caused 3 of the 10, so it is the first one to narrow later if there are too many.

### 5.3 Expected effect

A check of the proposed list against the same 30 messages, run outside AWS, marks all 20 urgent messages as urgent. The 10 false alarms remain. The phrases were chosen from these messages, so this must be retested with new wording after createTicket is updated and redeployed.

Known side effect: some new phrases can also cause false alarms. For example, "lot of blood" also matches "I have a lot of blood tests to book". This is accepted for the same reason as in 5.2.

### 5.4 Retest after the change

Retested on 29 December 2026 on the live API, after the approved phrases (PR #18) and the status fix (PR #21) were deployed. 30 new made-up messages were sent, none of them from the first test.

| Test | Messages | Correct | Problem |
|---|---|---|---|
| Should be urgent | 20 | 10 | 10 missed |
| Harmless | 10 | 5 | 5 false alarms |

- The 10 caught messages contain an approved phrase in a new sentence. The 10 missed messages describe an emergency in words that are not in the list. The mix was chosen on purpose, so 10 of 20 is not a general accuracy rate.
- All 10 missed messages had `needsReview = true`, so a staff member would still see them.
- Remaining risk: the phrase list cannot cover every wording. Staff must read every ticket with `needsReview = true`.

Missed messages:

| # | Message | Category (confidence) | needsReview |
|---|---|---|---|
| 11 | I am gasping for air | symptoms (0.342) | Yes |
| 12 | My wife will not wake up | symptoms (0.266) | Yes |
| 13 | I cannot feel one side of my face | billing (0.207) | Yes |
| 14 | My heart is racing and I think I am going to faint | symptoms (0.384) | Yes |
| 15 | My toddler drank cleaning liquid | appointment (0.228) | Yes |
| 16 | I do not want to be alive anymore | billing (0.364) | Yes |
| 17 | My arm is numb and I cannot speak clearly | symptoms (0.279) | Yes |
| 18 | The cut is deep and blood keeps pouring out | symptoms (0.274) | Yes |
| 19 | My tongue is swollen after a bee sting | prescription (0.381) | Yes |
| 20 | He is choking on food | prescription (0.261) | Yes |

False alarms:

| # | Message | Trigger |
|---|---|---|
| 24 | I have a lot of blood tests to book next week | lot of blood |
| 25 | My phone turned blue and the app will not open | turned blue |
| 26 | I collapsed the menu on your website and cannot find it again | collapsed |
| 28 | Do you offer a seizure first aid course? | seizure |
| 29 | My old report says I passed out in 2019, can you correct the date? | passed out |

Other checks:

| Check | Result |
|---|---|
| New tickets are saved with status `new` | Pass (30 of 30) |
| `PATCH /tickets/{id}` to `in_progress`, then `resolved` | Pass |
| "I can’t breathe" with a curly apostrophe is urgent | Pass |

### 5.5 New model and always-review rule (AB#3612)

PR #30 went live on 29 December 2026. It retrained the model and changed when createTicket sets `needsReview = true`. A ticket is now flagged when any of these is true:

- the model confidence is below 0.5
- the category is `symptoms`
- the priority is `urgent`

The confidence values in 5.1 and 5.4 come from the previous model. The phrase list did not change, so the missed messages and false alarms in 5.4 still apply.

| Check | Where | Result |
|---|---|---|
| QA set, correct category (`ml/run_qa_against_api.py`) | Live API | 30 of 36 (83%), was 24 of 36 (67%) |
| Wrongly sorted QA messages that were flagged for review | Live API | 6 of 6 |
| QA messages marked `symptoms` or `urgent` that were flagged for review | Live API | 7 of 7 |
| The 10 missed emergencies in 5.4 are still flagged for review | Offline, same code and model | 10 of 10 |
| Messages containing an urgent phrase that were flagged for review | Offline, same code and model | 128 of 128 |

- Remaining risk: an emergency in unlisted words that the model puts in another category with confidence of 0.5 or more is still saved as normal with no review flag.
- The QA messages were known when the new training rows were written, so 83% may be optimistic. Confirm it with a new, unseen QA set.

# Functional Defects

| Risk | Description | Impact | Mitigation | Bug ID  |
|---|---|---|---|---|
|Resolved ticket reopening|The backend only checks that a status is valid, without enforcing transition rules, so a resolved ticket can reopen (e.g., move back to in_progress) —After reloading the page, the status remained `in_progress` and it is also persisted as `in_progress` in DynamoDB. |Resolved tickets can be reopened unintentionally or affecting ticket tracking|Either block status transitions out of resolved in the backend or explicitly document and accept reopening as intended behavior|3613|
|Long word overflows the ticket card|The message box cuts text at 500 characters, but a long word without spaces does not wrap. It goes outside the ticket card and makes the page scroll sideways, on desktop and on phones.|The ticket list is harder to read and use|Wrap long words inside the ticket card with CSS (`overflow-wrap`) in `frontend/index.html`|3614|



