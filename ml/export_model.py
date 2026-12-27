import json
from importlib import import_module

try:
    joblib = import_module("joblib")
except ModuleNotFoundError:
    raise SystemExit("Missing dependency 'joblib'. Install it with: pip install joblib")

model = joblib.load("model.joblib")
tfidf = model.named_steps["tfidfvectorizer"]
clf = model.named_steps["logisticregression"]

data = {
    "classes": [str(c) for c in clf.classes_],
    "vocab": {term: int(i) for term, i in tfidf.vocabulary_.items()},
    "idf": [round(float(x), 6) for x in tfidf.idf_],
    "coef": [[round(float(w), 6) for w in row] for row in clf.coef_],
    "intercept": [round(float(b), 6) for b in clf.intercept_],
}

with open("model.json", "w") as f:
    json.dump(data, f)

print("Exported", len(data["vocab"]), "terms,", len(data["classes"]), "classes")