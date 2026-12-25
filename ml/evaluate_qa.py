import joblib
import pandas as pd
from sklearn.metrics import classification_report, accuracy_score, confusion_matrix

model = joblib.load("model.joblib")
test = pd.read_csv("data_test/qa_test.csv").dropna()
pred = model.predict(test["message"])

print("Accuracy on QA test set:", round(accuracy_score(test["category"], pred), 3))
print(classification_report(test["category"], pred, zero_division=0))

print("\nConfusion Matrix:")
print("Labels:", list(model.classes_))
print(confusion_matrix(test["category"], pred, labels=model.classes_))

test["predicted"] = pred
print("\nWrong predictions:")
print(test[test["category"] != test["predicted"]].to_string())
