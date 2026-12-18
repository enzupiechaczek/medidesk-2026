
import csv
import random

random.seed(42)

T = {
    "appointment": [
        "I would like to book an appointment for {d}",
        "Can I reschedule my appointment to {d}?",
        "Please cancel my appointment on {d}",
        "Is there a free slot with the doctor on {d}?",
        "I need to move my check-up to {d}",
        "Do you have any availability {d} for a consultation?"
    ],
    "prescription": [
        "I need a refill on my {m} prescription",
        "Can you renew my {m} please?",
        "My {m} tablets are almost finished and I need a new script",
        "Please send my {m} prescription to the pharmacy",
        "I lost my {m} script, can I get another one?",
        "Is my repeat prescription for {m} ready?"
    ],
    "lab_results": [
        "Are my {l} results ready?",
        "I did a {l} last week and have not heard back",
        "Can you send me my {l} results?",
        "What did my {l} show?",
        "I would like to discuss my {l} results with the doctor",
        "Please email my {l} report"
    ],
    "billing": [
        "I received an invoice for {a} that I do not understand",
        "My medical aid claim was rejected, can you help?",
        "Why was I charged {a} for my visit?",
        "Please send me a statement of my account",
        "I want to pay my outstanding bill of {a}",
        "Can you resubmit my claim to my medical aid?"
    ],
    "symptoms": [
        "I have had a {s} for {n} days",
        "My child has a {s} and I am worried",
        "I have been feeling a {s} since yesterday",
        "The {s} is getting worse, what should I do?",
        "I have a {s} and I also feel very tired",
        "Is a {s} normal after my medication?"
    ],
    "general": [
        "What are your opening hours?",
        "Where is the practice located?",
        "Do you have parking available?",
        "Can I update my phone number on file?",
        "Which doctors work at your practice?",
        "How do I register as a new patient?",
        "Do you offer telephone consultations?",
        "What documents must I bring to my first visit?",
        "Is the practice open on public holidays?",
        "Do you accept walk-in patients?",
        "Can I get a copy of my medical records form?",
        "Do you have a wheelchair accessible entrance?",
        "How early should I arrive for my visit?",
        "Is there a pharmacy near the practice?",
        "Which payment methods do you accept?",
        "Do you have a website where I can see the doctors?"
    ]
}

F = {
    "d": [
        "Monday", "Tuesday morning", "next week",
        "Friday at 10:00", "the 15th", "tomorrow afternoon"
    ],
    "m": [
        "blood pressure", "cholesterol", "thyroid",
        "allergy", "asthma", "contraceptive"
    ],
    "l": [
        "blood test", "cholesterol test", "x-ray",
        "urine test", "scan", "allergy test"
    ],
    "a": ["R850", "R1200", "R450", "R2300", "R95", "R1780"],
    "s": [
        "headache", "fever", "sore throat", "cough",
        "dizzy spell", "rash", "stomach ache", "back pain"
    ],
    "n": ["two", "three", "five", "seven"]
}


class D(dict):
    def __missing__(self, k):
        return "{" + k + "}"


rows = set()

for cat, temps in T.items():
    for t in temps:
        for _ in range(8):
            vals = {
                k: random.choice(v)
                for k, v in F.items()
            }

            rows.add((t.format_map(D(vals)), cat))

rows = sorted(rows)

with open("data/generated.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["message", "category"])
    w.writerows(rows)

print(len(rows), "rows written")
