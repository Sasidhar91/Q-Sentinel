
"""Explainable rule-based detector for Q-Sentinel.

Transparent heuristics for an experimental scam-investigation MVP.
This is not a guarantee of fraud detection. Never open submitted URLs automatically.
"""

import re
from urllib.parse import urlparse

PATTERNS = [
    (
        "Urgency or threat",
        r"\b(urgent|immediately|within 24 hours|account will be blocked|suspended|final warning|act now|expires today)\b",
        18,
    ),
    (
        "Credential or OTP request",
        r"\b(otp|one[- ]time password|password|pin|cvv|login details|verify your account|share your credentials)\b",
        28,
    ),
    (
        "Payment pressure",
        r"\b(pay now|transfer money|upi collect|send money|refund fee|processing fee|claim your prize|payment pending)\b",
        22,
    ),
    (
        "Impersonation language",
        r"\b(bank|income tax|courier|police|government|customer support|official department)\b",
        10,
    ),
    (
        "Prize or too-good-to-be-true offer",
        r"\b(you have won|winner|free gift|cashback|lottery|reward points)\b",
        15,
    ),
    (
        "Remote-access request",
        r"\b(install anydesk|install teamviewer|screen sharing|remote access)\b",
        25,
    ),
]

SHORTENERS = {
    "bit.ly", "tinyurl.com", "t.co", "is.gd", "cutt.ly", "rb.gy"
}


def extract_urls(text):
    """Extract URLs from text without visiting them."""
    found = re.findall(
        r"""(?i)\b(?:https?://|www\.)[^\s<>"']+""",
        text,
    )
    return [url.rstrip(".,!?)']") for url in found]


def url_findings(url):
    """Return URL warning labels, weights, and explanatory evidence."""
    findings = []

    normalized = (
        url if url.lower().startswith(("http://", "https://"))
        else "http://" + url
    )

    try:
        parsed = urlparse(normalized)
        host = (parsed.hostname or "").lower()

        if not host:
            return findings

        if parsed.scheme.lower() == "http":
            findings.append((
                "URL uses HTTP rather than HTTPS",
                10,
                f"Link uses HTTP: {url}",
            ))

        if host in SHORTENERS:
            findings.append((
                "URL uses a link-shortening service",
                12,
                f"Shortened-link domain: {host}",
            ))

        if re.fullmatch(r"\d{1,3}(?:\.\d{1,3}){3}", host):
            findings.append((
                "URL uses an IP address instead of a domain name",
                18,
                f"IP-address host: {host}",
            ))

        if host.startswith("xn--") or ".xn--" in host:
            findings.append((
                "URL contains an internationalized/punycode domain",
                12,
                f"Punycode domain: {host}",
            ))

        if len(host) > 35:
            findings.append((
                "Unusually long domain name",
                8,
                f"Domain has {len(host)} characters: {host}",
            ))

        if "@" in parsed.netloc:
            findings.append((
                "URL contains an @ symbol in its authority section",
                15,
                f"URL authority contains @: {parsed.netloc}",
            ))

    except (ValueError, TypeError):
        pass

    return findings


def analyze_message(message):
    """Analyze message text and return a UI-compatible result."""
    if not message or not message.strip():
        return {
            "risk_score": 0,
            "risk_level": "Unknown",
            "signals": [],
            "urls": [],
            "summary": "Enter a message to begin analysis.",
            "recommendations": [
                "Do not share passwords, PINs, or OTPs with anyone."
            ],
            "disclaimer": (
                "Prototype decision support only. A low score does not "
                "guarantee safety; a high score is not proof of fraud."
            ),
        }

    signals = []
    score = 0

    # Find the actual matched phrases for each configured rule.
    for label, pattern, weight in PATTERNS:
        matches = list(re.finditer(pattern, message, re.IGNORECASE))

        if matches:
            phrases = []
            seen = set()

            for match in matches:
                phrase = match.group(0)
                key = phrase.casefold()

                if key not in seen:
                    phrases.append(phrase)
                    seen.add(key)

            evidence = "Matched phrase(s): " + ", ".join(phrases)

            signals.append({
                "label": label,
                "evidence": evidence,
                "matched_phrases": phrases,
                "weight": weight,
            })
            score += weight

    # Inspect URL characteristics without making network requests.
    urls = extract_urls(message)

    for url in urls:
        for label, weight, evidence in url_findings(url):
            signals.append({
                "label": label,
                "evidence": evidence,
                "matched_phrases": [],
                "weight": weight,
            })
            score += weight

    score = min(score, 100)

    if score >= 55:
        level = "High"
    elif score >= 25:
        level = "Medium"
    else:
        level = "Low"

    if not signals:
        summary = (
            "No configured warning patterns were found. "
            "This does not prove the message is safe."
        )
    else:
        summary = (
            f"Found {len(signals)} warning signal(s). "
            "The score reflects configured rules, not a calibrated "
            "probability of fraud."
        )

    recommendations = [
        "Do not share OTPs, passwords, UPI PINs, or CVV details.",
        "Verify requests using the organisation's official app or "
        "a phone number you find independently.",
    ]

    if urls:
        recommendations.append(
            "Do not open the submitted link from this message; "
            "inspect it only through trusted security tools."
        )

    if level == "High":
        recommendations.insert(
            0,
            "Pause before acting and independently verify the request.",
        )

    return {
        "risk_score": score,
        "risk_level": level,
        "signals": signals,
        "urls": urls,
        "summary": summary,
        "recommendations": recommendations,
        "disclaimer": (
            "Prototype decision support only. A low score does not "
            "guarantee safety; a high score is not proof of fraud."
        ),
    }


def mutate_message(message):
    """Create simple wording variations for robustness exploration."""
    variants = []

    replacements = [
        (r"\burgent\b", "important"),
        (r"\bimmediately\b", "as soon as possible"),
        (r"\bverify your account\b", "confirm your account"),
        (r"\bblocked\b", "temporarily unavailable"),
        (r"\bOTP\b", "one-time code"),
    ]

    variant = message

    for pattern, replacement in replacements:
        changed = re.sub(
            pattern, replacement, variant, flags=re.IGNORECASE
        )

        if changed != variant:
            variant = changed
            variants.append(variant)

    if not variants:
        variants.append(
            message + " Please review this request carefully."
        )

    return variants[:5]
