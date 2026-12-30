import glob
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.metrics import classification_report, confusion_matrix
import joblib
files = sorted(glob.glob("data/*.csv"))
df = pd.concat([pd.read_csv(f) for f in files]).dropna().drop_duplicates()
print("Rows:", len(df), "from", files)
X_train, X_test, y_train, y_test = train_test_split(
df["message"], df["category"], test_size=0.25, random_state=42, stratify=df["category"])
model = make_pipeline(
TfidfVectorizer(lowercase=True, ngram_range=(1, 2), sublinear_tf=True),
LogisticRegression(C=10, max_iter=1000, class_weight="balanced"))
model.fit(X_train, y_train)
pred = model.predict(X_test)
print(classification_report(y_test, pred, zero_division=0))
print(confusion_matrix(y_test, pred, labels=model.classes_))
print("classes:", list(model.classes_))
joblib.dump(model, "model.joblib")
