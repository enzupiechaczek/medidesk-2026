import json, math, os, re

_TOKEN = re.compile(r"(?u)\b\w\w+\b")

with open(os.path.join(os.path.dirname(__file__), "model.json")) as f:
    M = json.load(f)


def _features(text):
    tokens = _TOKEN.findall(text.lower())
    terms = tokens + [" ".join(p) for p in zip(tokens, tokens[1:])]
    counts = {}
    for t in terms:
        i = M["vocab"].get(t)
        if i is not None:
            counts[i] = counts.get(i, 0) + 1
    vec = {i: (1 + math.log(c)) * M["idf"][i] for i, c in counts.items()}
    norm = math.sqrt(sum(v * v for v in vec.values())) or 1.0
    return {i: v / norm for i, v in vec.items()}


def predict(text):
    x = _features(text)
    scores = [b + sum(M["coef"][k][i] * v for i, v in x.items())
              for k, b in enumerate(M["intercept"])]
    top = max(scores)
    exps = [math.exp(s - top) for s in scores]
    total = sum(exps)
    probs = [e / total for e in exps]
    k = max(range(len(probs)), key=probs.__getitem__)
    return M["classes"][k], probs[k]