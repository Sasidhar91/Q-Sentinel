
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
)

# Load expanded dataset
df = pd.read_csv("dataset_expanded.csv")
df = df.dropna(subset=["message", "label"])
df["message"] = df["message"].astype(str)
df["label"] = df["label"].astype(int)

X = df["message"]
y = df["label"]

# Keep a stratified test split
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

model = Pipeline([
    ("tfidf", TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        strip_accents="unicode",
    )),
    
    ("classifier", LogisticRegression(
        C=0.5,
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    )),

])

model.fit(X_train, y_train)
predictions = model.predict(X_test)

print("\n=== Q-SENTINEL EXPANDED ML BASELINE ===")
print("Total examples:", len(df))
print("Training examples:", len(X_train))
print("Test examples:", len(X_test))
print("Accuracy:", round(accuracy_score(y_test, predictions), 3))

print("\nClassification report:")
print(classification_report(
    y_test,
    predictions,
    labels=[0, 1],
    target_names=["Legitimate", "Scam-like"],
    zero_division=0,
))

print("Confusion matrix [rows=actual, columns=predicted]:")
print(confusion_matrix(y_test, predictions, labels=[0, 1]))

joblib.dump(model, "q_sentinel_expanded_ml.joblib")
print("\nModel saved as q_sentinel_expanded_ml.joblib")

# Analyze which words influence the model

vectorizer = model.named_steps["tfidf"]
classifier = model.named_steps["classifier"]

feature_names = vectorizer.get_feature_names_out()
weights = classifier.coef_[0]

top_legitimate_indices = weights.argsort()[:15]
top_scam_indices = weights.argsort()[-15:][::-1]

print("\n=== TOP LEGITIMATE-ASSOCIATED WORDS ===")
for index in top_legitimate_indices:
    print(f"{feature_names[index]}: {weights[index]:.4f}")

print("\n=== TOP SCAM-ASSOCIATED WORDS ===")
for index in top_scam_indices:
    print(f"{feature_names[index]}: {weights[index]:.4f}")
