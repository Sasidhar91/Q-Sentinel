
import pandas as pd
import joblib

from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_score,
    recall_score,
    f1_score,
)

# 1. Load and validate the dataset
df = pd.read_csv("dataset.csv")
df = df.dropna(subset=["message", "label"]).copy()
df["message"] = df["message"].astype(str).str.strip()
df["label"] = df["label"].astype(int)
df = df[df["message"] != ""]

if not set(df["label"].unique()).issubset({0, 1}):
    raise ValueError("Labels must be 0 (legitimate) or 1 (scam-like).")

if df["label"].nunique() != 2:
    raise ValueError("The dataset must contain both classes.")

if df["message"].duplicated().any():
    raise ValueError("Duplicate messages found. Review dataset.csv first.")

X = df["message"]
y = df["label"]

# 2. Split data before fitting the model
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

# 3. Build the classical ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        strip_accents="unicode",
    )),
    ("classifier", LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )),
])

# 4. Train on training data only
model.fit(X_train, y_train)

# 5. Evaluate on held-out data
predictions = model.predict(X_test)

cm = confusion_matrix(y_test, predictions, labels=[0, 1])
tn, fp, fn, tp = cm.ravel()

print("\n=== Q-SENTINEL CLASSICAL ML BASELINE ===")
print("Total examples:", len(df))
print("Training examples:", len(X_train))
print("Test examples:", len(X_test))
print("Accuracy:", round(accuracy_score(y_test, predictions), 3))
print("Scam precision:", round(
    precision_score(y_test, predictions, pos_label=1, zero_division=0), 3
))
print("Scam recall:", round(
    recall_score(y_test, predictions, pos_label=1, zero_division=0), 3
))
print("Scam F1-score:", round(
    f1_score(y_test, predictions, pos_label=1, zero_division=0), 3
))

print("\nClassification report:")
print(classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["Legitimate", "Scam-like"],
    zero_division=0,
))

print("Confusion matrix [rows=actual, columns=predicted]:")
print(cm)
print("\nTrue negatives:", tn)
print("False positives:", fp)
print("False negatives (missed scam-like examples):", fn)
print("True positives:", tp)

# 6. Save the trained model
joblib.dump(model, "q_sentinel_expanded_ml.joblib")
print("\nModel saved as q_sentinel_ml.joblib")
