"""Check that triage.predict gives the same answers as the scikit-learn model.

Run from the main repository folder, after ml/train.py and ml/export_model.py,
and after copying model.json into backend/createTicket/:
    python ml/parity_check.py
"""
import os
import sys

import joblib

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "backend", "createTicket"))
import triage  # noqa: E402

# Synthetic messages only. Several repeat a word on purpose: that is the only
# way to notice a wrong sublinear_tf setting.
MESSAGES = [
    "I have chest pain and chest tightness, the pain is getting worse",
    "Can I book an appointment for next Monday morning?",
    "I need a refill, my refill request from last week was not answered",
    "Why was I charged twice on my bill? The bill looks wrong",
    "My child has a high fever and is having trouble breathing",
    "Please cancel my appointment and move the appointment to Friday",
    "Are my blood test results ready?",
    "The pharmacy says my prescription has expired",
    "Does my insurance cover this visit?",
    "Hello, thank you for your help yesterday",
]


def settings_problems(model):
    """Training settings that triage.py cannot reproduce."""
    tfidf = model.named_steps["tfidfvectorizer"]
    clf = model.named_steps["logisticregression"]
    expected = {
        "sublinear_tf": True,
        "norm": "l2",
        "stop_words": None,
        "lowercase": True,
        "strip_accents": None,
        "analyzer": "word",
        "token_pattern": r"(?u)\b\w\w+\b",
        "binary": False,
        "preprocessor": None,
        "tokenizer": None,
    }
    problems = [f"{name} is {getattr(tfidf, name)!r}, triage.py needs {want!r}"
                for name, want in expected.items() if getattr(tfidf, name) != want]
    if tuple(tfidf.ngram_range) not in {(1, 1), (1, 2)}:
        problems.append(f"ngram_range is {tfidf.ngram_range}, triage.py needs (1, 2) or (1, 1)")
    if len(clf.classes_) < 3:
        problems.append("the model has only 2 classes, triage.py needs 3 or more")
    return problems


def main():
    model = joblib.load("model.joblib")

    problems = settings_problems(model)
    for p in problems:
        print("SETTING PROBLEM:", p)

    failed = 0
    for text, probs in zip(MESSAGES, model.predict_proba(MESSAGES)):
        best = probs.argmax()
        sk_cat, sk_prob = str(model.classes_[best]), float(probs[best])
        my_cat, my_prob = triage.predict(text)
        ok = sk_cat == my_cat and abs(sk_prob - my_prob) < 0.0005
        failed += not ok
        print(f"{'OK  ' if ok else 'FAIL'} sklearn={sk_cat} {sk_prob:.4f}  "
              f"triage={my_cat} {my_prob:.4f}  | {text[:45]}")

    print(f"\n{len(MESSAGES) - failed} of {len(MESSAGES)} messages match")
    return 1 if failed or problems else 0


if __name__ == "__main__":
    sys.exit(main())
