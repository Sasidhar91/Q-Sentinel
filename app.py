import numpy as np
from qiskit_machine_learning.kernels import FidelityQuantumKernel
import json
from flask import Flask, render_template, request, jsonify
import joblib
from pathlib import Path

from detector import analyze_message, mutate_message

app = Flask(__name__)

MODEL_PATH = Path(__file__).resolve().parent / "q_sentinel_expanded_ml.joblib"
ml_model = joblib.load(MODEL_PATH)

QUANTUM_MODEL_PATH = (
    Path(__file__).resolve().parent
    / "q_sentinel_quantum_bundle.joblib"
)

quantum_bundle = (
    joblib.load(QUANTUM_MODEL_PATH)
    if QUANTUM_MODEL_PATH.exists()
    else None
)


def predict_with_quantum(message):
    if quantum_bundle is None:
        raise RuntimeError("Quantum model bundle is not available.")

    vectorizer = quantum_bundle["vectorizer"]
    svd = quantum_bundle["svd"]
    scaler = quantum_bundle["scaler"]
    quantum_svm = quantum_bundle["quantum_svm"]
    quantum_train = quantum_bundle["quantum_train"]
    feature_map = quantum_bundle["feature_map"]

    # Transform the new message using the fitted classical preprocessing
    tfidf = vectorizer.transform([message])
    reduced = svd.transform(tfidf)
    quantum_input = scaler.transform(reduced)

    # Calculate quantum-kernel similarities against training examples
    kernel = FidelityQuantumKernel(feature_map=feature_map)
    test_kernel = kernel.evaluate(
        x_vec=quantum_input,
        y_vec=quantum_train,
    )

    prediction = int(quantum_svm.predict(test_kernel)[0])

    return {
        "prediction": "Scam-like" if prediction == 1 else "Legitimate",
        "label": prediction,
        "experimental": True,
        "note": (
            "Experimental quantum-model prediction. "
            "Not a guarantee of message safety."
        ),
    }



def analyze_with_ml(message):
    # Keep the original rule-based analysis
    rule_result = analyze_message(message)

    # Run the classical ML model
    prediction = int(ml_model.predict([message])[0])

    probabilities = ml_model.predict_proba([message])[0]
    classes = list(ml_model.classes_)
    scam_index = classes.index(1)
    ml_score = round(float(probabilities[scam_index]) * 100, 1)

    rule_result["ml_prediction"] = (
        "Scam-like" if prediction == 1 else "Legitimate"
    )
    rule_result["ml_score"] = ml_score
    rule_result["ml_note"] = (
        "Experimental model score, not a calibrated probability. "
        "The model was trained on a very small illustrative dataset."
    )

    return rule_result


@app.route("/", methods=["GET", "POST"])
def index():
    result = None
    message = ""

    if request.method == "POST":
        message = request.form.get("message", "").strip()
        if message:
            result = analyze_with_ml(message)

    return render_template(
        "index.html",
        result=result,
        message=message
    )


@app.post("/api/analyze")
def api_analyze():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "error": "Please provide a message to analyze."
        }), 400

    return jsonify(analyze_with_ml(message))


@app.post("/api/mutate")
def api_mutate():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "error": "Please provide a message to rewrite."
        }), 400

    return jsonify({
        "original": analyze_with_ml(message),
        "variants": [
            {
                "text": variant,
                "analysis": analyze_with_ml(variant)
            }
            for variant in mutate_message(message)
        ]
    })


@app.get("/api/qml-results")
def qml_results():
    results_path = Path(__file__).resolve().parent / "qml_results.json"

    if not results_path.exists():
        return jsonify({
            "error": "QML results are not available yet. Run quantum_experiment.py first."
        }), 404

    try:
        with results_path.open("r", encoding="utf-8") as file:
            results = json.load(file)
        return jsonify(results)
    except (json.JSONDecodeError, OSError):
        return jsonify({
            "error": "Could not read QML results."
        }), 500



@app.post("/api/quantum-analyze")
def api_quantum_analyze():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()

    if not message:
        return jsonify({
            "error": "Please provide a message to analyze."
        }), 400

    try:
        result = predict_with_quantum(message)
        return jsonify(result)
    except Exception as exc:
        app.logger.exception("Quantum prediction failed")
        return jsonify({
            "error": "Quantum prediction failed. Check the Flask terminal."
        }), 500




if __name__ == "__main__":
    app.run(debug=True)
