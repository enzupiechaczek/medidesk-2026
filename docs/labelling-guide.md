# Message Labelling Guide

## Purpose

Use this guide when assigning a category to an incoming healthcare-related message. The goal is to make AI and QA labels consistent. Read these definitions before creating or reviewing labelled data.

Assign **one primary category** to each message. Do not use urgency as a category.

## Categories

### 1. `appointment`

**Definition:** The main request is to book, change, cancel, confirm, or ask about the date or time of a clinic visit, consultation, test, or follow-up.

**Examples:**
- “Can I book a prenatal checkup for Friday?”
- “Please move my baby’s vaccination appointment to next week.”

### 2. `prescription`

**Definition:** The main request is about a prescribed medicine, including its instructions, dosage, refill, availability, or a prescription renewal. Use this category when the message is primarily asking about medication rather than reporting a symptom.

**Examples:**
- “How many times a day should I take the medicine written on my prescription?”
- “Can the clinic renew my prescription for iron tablets?”

### 3. `lab_results`

**Definition:** The main request is about laboratory or diagnostic test results, including whether results are ready, what a reported value means, or how to obtain a copy.

**Examples:**
- “Are my blood test results available already?”
- “My hemoglobin result is 10.5. Can someone explain what it means?”

### 4. `billing`

**Definition:** The main request is about charges, fees, payments, receipts, refunds, or billing records.

**Examples:**
- “How much is the consultation fee?”
- “I paid yesterday, but I still need an official receipt.”

### 5. `symptoms`

**Definition:** The main request is to report or ask about a physical or mental health symptom, discomfort, injury, or change in condition. This label does not determine urgency.

**Examples:**
- “I have had a headache since yesterday. What should I do?”
- “My baby has a fever and has been coughing.”

### 6. `general`

**Definition:** Use when the message does not fit the five categories above. This includes general clinic information, service availability, operating hours, directions, and non-specific questions.

**Examples:**
- “What time does the health center open?”
- “What services are available for new mothers?”

## Ambiguous or multi-topic messages

1. Identify what the sender is mainly asking the clinic to do or answer. Assign the category that matches that **main request**.
2. If a message mentions more than one topic, do not assign multiple categories when the dataset expects one label. Record the secondary topic in a separate notes field (for example, `secondary_concern`) if the dataset provides one.
3. If the message mentions a symptom but the main request is clearly about a prescription (for example, asking whether a prescribed medicine can cause a symptom), label it `prescription` and note `symptoms` as the secondary concern.
4. If the message reports a symptom and asks what to do about it, label it `symptoms`, even if it also mentions a medicine.
5. If two requests are equally prominent and no main request can be identified, label it `general` and explain the ambiguity in the notes. Do not guess.

## Urgency and red-flag handling

**Urgency is NOT predicted by the category model.** The model assigns only one of the six categories above. Urgency must be set separately by a deterministic red-flag phrase check.

Flag a message as urgent when it contains any of these red-flag terms or phrases (case-insensitive matching):

- `chest pain`
- `cannot breathe`
- `bleeding`
- `unconscious`
- `severe`
- `overdose`
- `suicid` (match this stem so it catches terms such as “suicide” and “suicidal”)

Keep the original category label even when a red flag is present. For example, “I have chest pain” is category `symptoms` and is separately flagged urgent. A message can therefore have both a category and an urgency flag.

This phrase list is the agreed trigger list for this labelling task. Do not infer urgency from the category, model confidence, or a labeler's personal judgement. If a message appears dangerous but none of the listed phrases is present, follow the team's separate escalation process and raise the phrase-list gap with the project lead; do not silently change the model label.

## Labelling checklist

Before submitting a label, confirm:

- [ ] I selected exactly one of the six category values.
- [ ] The selected category matches the sender's main request.
- [ ] I recorded any secondary concern in notes, if that field is available.
- [ ] I did not use the category model to decide urgency.
- [ ] I applied the red-flag phrase list separately and consistently.
