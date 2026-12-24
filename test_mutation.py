
import joblib
from detector import analyze_message, mutate_message

model = joblib.load("q_sentinel_ml.joblib")

original = (
    "URGENT: Your bank account will be blocked. "
    "Verify your account immediately at http://example.test"
)

messages = [("Original", original)]
messages.extend(
    (f"Mutation {i}", text)
    for i, text in enumerate(mutate_message(original), start=1)
)

results = []

for name, message in messages:
    rule = analyze_message(message)
    prediction = int(model.predict([message])[0])
    probabilities = model.predict_proba([message])[0]
    scam_index = list(model.classes_).index(1)

    ml_label = "SCAM-LIKE" if prediction == 1 else "LEGITIMATE"
    ml_score = probabilities[scam_index] * 100

    results.append({
        "name": name,
        "rule_score": rule["risk_score"],
        "rule_level": rule["risk_level"],
        "ml_label": ml_label,
        "ml_score": ml_score,
    })

baseline = results[0]

print("\n=== Q-SENTINEL ROBUSTNESS SUMMARY ===")
print(f"Original rule score: {baseline['rule_score']}/100")
print(f"Original ML label: {baseline['ml_label']}")

for result in results:
    print(
        f"{result['name']}: "
        f"Rules={result['rule_score']}/100 "
        f"({result['rule_level']}), "
        f"ML={result['ml_label']} "
        f"({result['ml_score']:.1f}%)"
    )

rule_drops = [
    baseline["rule_score"] - result["rule_score"]
    for result in results[1:]
]
ml_changes = sum(
    result["ml_label"] != baseline["ml_label"]
    for result in results[1:]
)

print("\n=== SUMMARY ===")
print("Variants tested:", len(results) - 1)
print("Largest rule-score drop:", max(rule_drops, default=0))
print("ML label changes:", ml_changes)
print(
    "ML label stability:",
    f"{(1 - ml_changes / max(len(results) - 1, 1)) * 100:.1f}%"
)
print(
    "\nInterpretation: stability here only measures these specific "
    "rewrites; it does not prove real-world scam detection accuracy."
)
