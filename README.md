# Q-Sentinel

**Explainable scam-message investigation — starter MVP**

Q-Sentinel analyzes a pasted message, identifies configured warning signals, explains the matches, and offers a small Scam Mutation Lab to explore how wording changes affect rule-based detection.

## Current MVP
- Flask web interface
- Explainable rule-based risk scoring
- URL extraction and limited structural URL checks
- Safety recommendations
- API endpoints: `POST /api/analyze` and `POST /api/mutate`
- Mutation Lab for simple wording variations

## Important limitations
- The current detector is a **rule-based baseline**, not a trained machine-learning or quantum model.
- The risk score is a heuristic score, **not a probability**.
- It does not query threat-intelligence services or visit submitted URLs.
- A low score does not mean a message is safe.
- Only use harmless, authorized test messages.

## Run on Windows
1. Install Python 3.10 or newer.
2. Open this folder in VS Code.
3. In the terminal, create and activate a virtual environment:

   ```powershell
   py -m venv .venv
   .venv\Scripts\activate
   ```

4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   python app.py
   ```

6. Open `http://127.0.0.1:5000` in your browser.

## Project roadmap
1. **Phase 1 — Baseline:** UI, transparent rules, URL indicators, safe recommendations.
2. **Phase 2 — Evaluation:** curated benign/scam examples, labelled test split, precision/recall/F1 and false-negative analysis.
3. **Phase 3 — Classical ML:** TF-IDF + Logistic Regression baseline; compare against the rule engine.
4. **Phase 4 — Investigation report:** evidence provenance, incident timeline, evidence graph, uncertainty checks.
5. **Phase 5 — Scam Mutation Lab:** systematic rewrites and robustness comparison.
6. **Phase 6 — Optional QML experiment:** compare a small quantum-kernel model with a classical model on the same reduced features. Do not assume QML performs better.

## API examples

```powershell
curl -X POST http://127.0.0.1:5000/api/analyze `
  -H "Content-Type: application/json" `
  -d "{\"message\":\"URGENT: verify your account immediately at http://example.test\"}"
```

```powershell
curl -X POST http://127.0.0.1:5000/api/mutate `
  -H "Content-Type: application/json" `
  -d "{\"message\":\"URGENT: verify your account immediately\"}"
```

## Suggested first evaluation
Create a small, manually reviewed dataset with both legitimate and scam-like examples. Freeze the test set before tuning rules. Report confusion matrix, precision, recall, F1, false-negative rate, and latency. Clearly state dataset size and limitations.
