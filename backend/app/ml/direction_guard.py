"""Direction Guard — 'you never pay to receive money' detection."""

import re
from dataclasses import dataclass
from typing import List, Optional


@dataclass
class DirectionCheckResult:
    """Result of direction guard check."""
    is_pay_to_receive: bool
    risk_level: str  # GREEN, YELLOW, RED
    reasons: List[str]
    explanation: str
    risk_score: float


# Keywords that indicate a "pay to receive" scam pattern
PAY_TO_RECEIVE_PATTERNS = [
    r"receive.*money",
    r"receive.*rs",
    r"receive.*₹",
    r"claim.*prize",
    r"claim.*reward",
    r"refund.*fee",
    r"pay.*to.*receive",
    r"pay.*to.*claim",
    r"pay.*to.*unlock",
    r"pay.*to.*kyc",
    r"update.*kyc.*pay",
    r"unblock.*account.*pay",
    r"get.*job.*pay",
    r"job.*registration.*fee",
    r"courier.*fee",
    r"delivery.*charge",
    r"processing.*fee",
    r"activation.*fee",
    r"verify.*account.*pay",
    r"scan.*to.*receive",
]

# Urgency/scam indicators
SCAM_INDICATORS = [
    r"urgent",
    r"immediately",
    r"within.*hours",
    r"expire",
    r"suspend",
    r"blocked",
    r"fraud",
    r"suspicious",
]

UPI_PIN_KEYWORDS = [
    r"upi pin",
    r"enter.*pin",
    r"share.*pin",
    r"otp",
    r"one.*time.*password",
]


def check_direction(
    text: str,
    is_qr: bool = False,
    is_uri: bool = False,
    is_request: bool = False,
    amount: Optional[float] = None,
) -> DirectionCheckResult:
    """Check if a situation indicates 'pay to receive' scam.

    Args:
        text: The text/content to analyze (QR payload, shared text, etc.)
        is_qr: Whether the input came from a QR code
        is_uri: Whether the input is a UPI URI
        is_request: Whether this is a collect request
        amount: The pre-filled amount if any

    Returns:
        DirectionCheckResult with verdict and explanation.
    """
    reasons: List[str] = []
    risk_score = 0.0
    text_lower = text.lower() if text else ""

    # Pattern matching for pay-to-receive scenarios
    for pattern in PAY_TO_RECEIVE_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            reasons.append(f"pay_to_receive_pattern: {pattern}")
            risk_score = max(risk_score, 0.6)

    # Scam indicators (urgency, threats)
    for indicator in SCAM_INDICATORS:
        if re.search(indicator, text_lower, re.IGNORECASE):
            reasons.append(f"scam_indicator: {indicator}")
            risk_score = max(risk_score, min(risk_score + 0.15, 0.8))

    # UPI PIN / OTP request combined with receive scenario
    for pin_kw in UPI_PIN_KEYWORDS:
        if re.search(pin_kw, text_lower, re.IGNORECASE):
            reasons.append(f"pin_or_otp_request: {pin_kw}")
            risk_score = max(risk_score, 0.85)

    # QR + amount 0 + asked to scan = scan to receive
    if is_qr and amount is not None and amount == 0:
        reasons.append("scan_to_receive_zero_amount")
        risk_score = max(risk_score, 0.7)

    # Merchant collect request (allowed, but flag if suspicious)
    if is_request:
        reasons.append("merchant_collect_request")
        risk_score = max(risk_score, 0.3)

    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "RED"
    elif risk_score >= 0.4:
        risk_level = "YELLOW"
    else:
        risk_level = "GREEN"

    is_pay_to_receive = risk_level in ("YELLOW", "RED")

    explanation = _build_explanation(risk_level, reasons)

    return DirectionCheckResult(
        is_pay_to_receive=is_pay_to_receive,
        risk_level=risk_level,
        reasons=reasons,
        explanation=explanation,
        risk_score=risk_score,
    )


def _build_explanation(risk_level: str, reasons: List[str]) -> str:
    """Build a plain-language explanation for the user."""
    if risk_level == "GREEN":
        return "Receiving money never requires your PIN or a payment. This looks safe."
    elif risk_level == "YELLOW":
        return ("Be careful: you're being asked to pay in order to receive something. "
                "Receiving money never needs your UPI PIN or a payment.")
    else:
        return ("Do not pay: this is a classic 'pay to receive' scam. "
                "Receiving money never requires your PIN, OTP, or any payment. "
                "Stop and verify before proceeding.")


def direction_check_from_text(text: str) -> dict:
    """Convenience wrapper returning a dict for API use."""
    result = check_direction(text)
    return {
        "is_pay_to_receive": result.is_pay_to_receive,
        "risk_level": result.risk_level,
        "reasons": result.reasons,
        "explanation": result.explanation,
        "risk_score": result.risk_score,
    }
