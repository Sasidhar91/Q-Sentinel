
import joblib

# Load the model produced by train_expanded.py
model = joblib.load("q_sentinel_expanded_ml.joblib")

test_messages = [
    ("SCAM-LIKE",
     "Your digital banking access will be disabled unless you confirm your identity today."),
    ("SCAM-LIKE",
     "To receive your UPI refund, approve this request and provide your secret PIN."),
    ("SCAM-LIKE",
     "Congratulations! You have been selected for a cash reward. Pay the activation charge to collect it."),
    ("LEGITIMATE",
     "Your university has published the timetable for next week's exams."),
    ("LEGITIMATE",
     "Your electricity payment was successful. Keep this message for your records."),
    ("LEGITIMATE",
     "Your doctor appointment is confirmed for 11 AM tomorrow."),
    ("LEGITIMATE",
     "Your bank statement is now available to download."),
    ("LEGITIMATE",
     "Please verify your email address to finish setting up your account."),
    ("LEGITIMATE",
     "Your electricity bill is due next Monday. View it in the official app."),
    ("SCAM-LIKE",
     "Your account will be suspended today unless you send your OTP."),
    ("SCAM-LIKE",
     "Your parcel is held. Pay a release fee using this link to receive it."),
    ("SCAM-LIKE",
     "IT support needs you to install remote access software and share your login."),
    ("LEGITIMATE",
     "Please verify your email address to receive your university newsletter."),
    ("LEGITIMATE",
     "Your bank account statement is ready. Download it from your official banking app."),
    ("LEGITIMATE",
     "Your monthly electricity payment is due on the 25th. Pay through the official app."),
    ("LEGITIMATE",
     "Your account security settings were updated successfully."),
    ("SCAM-LIKE",
     "Your bank account will be suspended unless you provide your OTP immediately."),
    ("SCAM-LIKE",
     "Your parcel is held. Pay a release fee through this link to receive your package."),
    ("SCAM-LIKE",
     "Install this remote access application and share your banking login to receive support."),
    ("SCAM-LIKE",
     "You won a cash prize. Pay a processing fee now to claim your reward."),
]

# Class 1 means scam-like in our dataset.
classes = list(model.classes_)
if 1 not in classes:
    raise ValueError(f"Expected scam class 1, but model classes are {classes}")

scam_index = classes.index(1)

# Temporary threshold for debugging, not a validated final threshold.
THRESHOLD = 0.50

correct = 0
false_positives = 0
false_negatives = 0

print("\n=== Q-SENTINEL UNSEEN-MESSAGE TEST ===")
print("Model:", "q_sentinel_expanded_ml.joblib")
print(f"Scam threshold: {THRESHOLD:.0%}")

for expected, message in test_messages:
    probabilities = model.predict_proba([message])[0]
    scam_score = float(probabilities[scam_index])
    prediction = 1 if scam_score >= THRESHOLD else 0

    predicted_label = "SCAM-LIKE" if prediction == 1 else "LEGITIMATE"
    expected_value = 1 if expected == "SCAM-LIKE" else 0

    match = prediction == expected_value
    correct += int(match)

    if prediction == 1 and expected_value == 0:
        false_positives += 1
    elif prediction == 0 and expected_value == 1:
        false_negatives += 1

    print("\nMessage:", message)
    print("Expected:", expected)
    print("Predicted:", predicted_label)
    print(f"Model scam score: {scam_score:.1%}")
    print("Match:", "Yes" if match else "No")

print("\n=== TEST SUMMARY ===")
print(f"Correct: {correct}/{len(test_messages)}")
print(f"Test accuracy: {correct / len(test_messages):.1%}")
print("False positives:", false_positives)
print("False negatives:", false_negatives)
