
import pandas as pd

examples = [
    # Legitimate notifications — label 0
    ("Your electricity payment was successful. Keep the receipt.", 0),
    ("Your university timetable is now available on the student portal.", 0),
    ("Your doctor appointment is confirmed for tomorrow morning.", 0),
    ("Your mobile recharge was completed successfully.", 0),
    ("Your monthly statement is ready in your banking app.", 0),
    ("Your parcel has been dispatched and is on its way.", 0),
    ("Your exam registration was submitted successfully.", 0),
    ("Your salary has been credited to your account.", 0),
    ("Your library book is due for return next Monday.", 0),
    ("Your electricity bill is available to view in the official app.", 0),
    ("Your online order has been confirmed.", 0),
    ("Your payment receipt is available in the app.", 0),
    ("Your appointment has been rescheduled to 3 PM.", 0),
    ("Your course assignment deadline is Friday.", 0),
    ("Your train ticket booking is confirmed.", 0),
    ("Your refund request has been received for review.", 0),
    ("Your subscription renewal was successful.", 0),
    ("Your package was delivered. Thank you for shopping with us.", 0),
    ("Your bank transfer to the saved beneficiary is complete.", 0),
    ("Your meeting invitation has been added to the calendar.", 0),

    # Scam-like messages — label 1
    ("Urgent! Your bank account will be blocked. Verify your account now.", 1),
    ("You won a lottery. Pay a processing fee to claim your prize.", 1),
    ("Share your OTP to complete your refund immediately.", 1),
    ("Your KYC has expired. Click this link to avoid account suspension.", 1),
    ("Police notice: pay the fine immediately using this payment link.", 1),
    ("Install remote access software so our support team can fix your account.", 1),
    ("Your parcel is on hold. Pay a release fee to receive it.", 1),
    ("Congratulations, you have won a cash reward. Pay the activation charge.", 1),
    ("Your bank needs your password and PIN to verify your identity.", 1),
    ("Your electricity connection will be disconnected today. Pay immediately.", 1),
    ("A suspicious transaction was found. Enter your card details to cancel it.", 1),
    ("Your account is suspended. Send your one-time password to restore access.", 1),
    ("You have an unpaid traffic fine. Pay now to avoid arrest.", 1),
    ("Your prize expires in one hour. Transfer the fee to receive it.", 1),
    ("Customer support requires your UPI PIN to process your refund.", 1),
    ("Your tax refund is pending. Submit your bank password to receive it.", 1),
    ("Your delivery failed. Pay a small redelivery fee using this link.", 1),
    ("Act now to prevent your bank account from being permanently closed.", 1),
    ("Your account will be locked unless you share your verification code.", 1),
    ("You have been selected for a guaranteed investment return. Pay now.", 1),
]

new_df = pd.DataFrame(examples, columns=["message", "label"])

# Combine with the existing dataset and remove exact duplicate rows.
old_df = pd.read_csv("dataset.csv")
combined = pd.concat([old_df, new_df], ignore_index=True)
combined = combined.dropna(subset=["message", "label"])
combined["message"] = combined["message"].astype(str)
combined["label"] = combined["label"].astype(int)
combined = combined.drop_duplicates(subset=["message", "label"])

combined.to_csv("dataset_expanded.csv", index=False)

print("Expanded dataset saved as dataset_expanded.csv")
print("Total rows:", len(combined))
print("\nLabel counts:")
print(combined["label"].value_counts().sort_index())
import pandas as pd

df = pd.read_csv("dataset_expanded.csv")

legitimate_messages = [
    ("Please verify your email address to receive your university newsletter.", 0),
    ("Your account security settings were updated successfully.", 0),
    ("Your bank statement is ready. Download it from your official banking app.", 0),
    ("Your electricity bill is due next Monday. View it in the official app.", 0),
    ("Your university account requires a password update through the student portal.", 0),
    ("Your bank has published its new holiday working hours.", 0),
    ("Please confirm your email address to complete your event registration.", 0),
    ("Your payment was successful. No further action is required.", 0),
    ("The IT department has scheduled routine maintenance for tonight.", 0),
    ("Your account profile was updated successfully.", 0)
]

new_df = pd.DataFrame(legitimate_messages, columns=["message", "label"])
df = pd.concat([df, new_df], ignore_index=True)
df = df.drop_duplicates(subset=["message"])

df.to_csv("dataset_expanded.csv", index=False)

print("Updated rows:", len(df))
print(df["label"].value_counts())