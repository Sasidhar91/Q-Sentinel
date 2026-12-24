import joblib
import time
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import MinMaxScaler
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

from qiskit.circuit.library import zz_feature_map
from qiskit_machine_learning.kernels import FidelityQuantumKernel



# 1. Load the existing dataset
df = pd.read_csv("dataset_expanded.csv")
df.columns = df.columns.str.strip()
df = df.dropna(subset=["message", "label"]).copy()
df["message"] = df["message"].astype(str)
df["label"] = df["label"].astype(int)

# Select a balanced sample for the first QML experiment
sample_size = min(80, len(df))
per_class = sample_size // 2

df = (
    df.groupby("label", group_keys=False)
      .sample(frac=1, random_state=42)
      .groupby("label", group_keys=False)
      .head(per_class)
      .reset_index(drop=True)
)

# Prepare features and labels
X = df["message"]
y = df["label"]

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.25,
    random_state=42,
    stratify=y,
)

print("Dataset columns:", df.columns.tolist())
print("Class counts:")
print(y.value_counts())
print("Training examples:", len(X_train))
print("Test examples:", len(X_test))


# 2. Classical baseline
classical_model = make_pipeline(
    TfidfVectorizer(
        lowercase=True,
        ngram_range=(1, 2),
        strip_accents="unicode",
    ),
    LogisticRegression(
        max_iter=1000,
        class_weight="balanced",
        random_state=42,
    ),
)

start = time.perf_counter()
classical_model.fit(X_train, y_train)
classical_predictions = classical_model.predict(X_test)
classical_time = time.perf_counter() - start


# 3. Convert text into four numerical features
vectorizer = TfidfVectorizer(
    lowercase=True,
    ngram_range=(1, 2),
    max_features=100,
    strip_accents="unicode",
)

X_train_tfidf = vectorizer.fit_transform(X_train)
X_test_tfidf = vectorizer.transform(X_test)

svd = TruncatedSVD(n_components=4, random_state=42)
X_train_reduced = svd.fit_transform(X_train_tfidf)
X_test_reduced = svd.transform(X_test_tfidf)

# Quantum feature-map inputs are scaled to [0, pi].
scaler = MinMaxScaler(
    feature_range=(0, np.pi),
    clip=True,
)

X_train_quantum = scaler.fit_transform(X_train_reduced)
X_test_quantum = scaler.transform(X_test_reduced)


# 4. Quantum kernel and SVM
feature_map = zz_feature_map(
    feature_dimension=4,
    reps=1,
    entanglement="linear",
)

quantum_kernel = FidelityQuantumKernel(
    feature_map=feature_map,
)

start = time.perf_counter()

# Compute similarity between training samples
K_train = quantum_kernel.evaluate(
    x_vec=X_train_quantum
)

# Compare each test sample with each training sample
K_test = quantum_kernel.evaluate(
    x_vec=X_test_quantum,
    y_vec=X_train_quantum,
)

quantum_svm = SVC(
    kernel="precomputed",
    class_weight="balanced",
)

quantum_svm.fit(K_train, y_train)
quantum_predictions = quantum_svm.predict(K_test)

# Save the quantum model and its preprocessing components
quantum_bundle = {
    "vectorizer": vectorizer,
    "svd": svd,
    "scaler": scaler,
    "feature_map": feature_map,
    "quantum_svm": quantum_svm,
    "quantum_train": X_train_quantum,
    "classes": list(quantum_svm.classes_),
}

joblib.dump(
    quantum_bundle,
    "q_sentinel_quantum_bundle.joblib"
)

print("Saved live quantum model bundle.")


quantum_time = time.perf_counter() - start


# 5. Compare both approaches

def report(name, y_true, predictions, elapsed):
    print(f"\n=== {name} ===")
    print(f"Accuracy:  {accuracy_score(y_true, predictions):.3f}")

    precision = precision_score(
        y_true, predictions, pos_label=1, zero_division=0
    )
    recall = recall_score(
        y_true, predictions, pos_label=1, zero_division=0
    )
    f1 = f1_score(
        y_true, predictions, pos_label=1, zero_division=0
    )

    print(f"Precision: {precision:.3f}")
    print(f"Recall:    {recall:.3f}")
    print(f"F1-score:  {f1:.3f}")
    print(f"Elapsed time: {elapsed:.2f} seconds")



print("\n=== Q-SENTINEL: CLASSICAL VS QUANTUM ===")
report(
    "Classical Logistic Regression",
    y_test,
    classical_predictions,
    classical_time,
)
report(
    "Quantum Kernel SVM",
    y_test,
    quantum_predictions,
    quantum_time,
)

print("\nQuantum experiment completed.")
