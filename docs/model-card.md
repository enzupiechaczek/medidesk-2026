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

## limitations
- Small synthetic dataset (a few hundred messages), so it does not reflect how real patients write.
- Some messages get the wrong category (see performance), and the QA set is only 36 messages.
- English only. Other languages have not been tested.
- Urgency comes from a keyword list, not the model. An emergency described in other words is missed: in the D4-T8 retest (new messages, deliberately mixed) 10 of 20 urgent messages were marked normal.
- It cannot understand context or negation. "I do not have chest pain" is marked urgent, and so are other harmless messages that contain a listed phrase.

## risks and mitigations
These are the high-impact risks from `docs/risk-register.md`.

| Risk | What we did | What remains |
|---|---|---|
| An urgent phrase is missed | Added phrases after the D4-T8 review and handled curly apostrophes. Urgency detection is separate from the model. | A list cannot cover every wording. |
| A dangerous message contains no listed phrase | Flag low-confidence and `symptoms` tickets for human review. All 10 misses in the retest are flagged. | Not guaranteed: a missed emergency that is confidently put in another category gets no flag. |
| A symptom message is classified as another category | Measured accuracy on a separate QA set. Urgency does not depend on the category. | Some messages are still misclassified. |
| Real patient data is entered by mistake | The project uses synthetic data only and the web page says so. Accidental exposure must be reported immediately. | The system does not detect or block real data. |
| Ticket data is exposed through the public website bucket | Tickets are stored in DynamoDB, and the website bucket is meant for static files only. | The API itself has no sign-in (see privacy). |

## human oversight
- Tickets are flagged **NEEDS HUMAN REVIEW** when model confidence is below 0.5, the category is `symptoms` or the priority is urgent, and a person must read them.
- A person must read all urgent tickets.
- A normal, unflagged ticket can still be wrong or urgent, so staff must not treat "normal" as safe to ignore.

## privacy
- Synthetic data only.
- Real health information is special personal information under POPIA and would need consent, security controls and a legal review before use.
- The API has no sign-in: anyone who has its address can read and change tickets. This must be fixed before any real use.

MediDesk is a training tool and must not be used for real patient care.
