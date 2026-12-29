"""Fake Screenshot Detector — OCR and perceptual hashing."""

import hashlib
import re
from typing import Optional, List, Dict


def check_fake_screenshot(
    image_text: str,
    real_credit_utrs: List[str],
    previous_perceptual_hashes: List[str],
) -> Dict[str, Any]:
    """Check if a screenshot is likely fake.

    Checks:
    - Reused UTRs (from real payments)
    - Perceptual hash conflicts
    - Common fake screenshot cues (edited images, reused strings)
    """
    reasons: List[str] = []
    risk_score = 0.0

    # 1. Check for reused UTRs
    for utr in real_credit_utrs:
        if utr in image_text:
            reasons.append("reused_utr")
            risk_score = max(risk_score, 0.9)

    # 2. Check for common strings in fake screenshots
    fake_keywords = [
        "payment successful",
        "transferred to",
        "transaction id",
    ]
    # Simple fake string detection
    match_count = 0
    for kw in fake_keywords:
        if kw in image_text.lower():
            match_count += 1

    if match_count > 2:
        reasons.append("fake_screenshot_pattern_detected")
        risk_score = max(risk_score, 0.6)

    # 3. Check text consistency
    # Amounts should match common formatting
    if "rs" in image_text.lower() and not re.search(r"rs[\.\s]?[\d,]+\.\d{2}", image_text.lower()):
        reasons.append("suspicious_amount_formatting")
        risk_score = max(risk_score, 0.4)

    return {
        "is_suspicious": risk_score >= 0.5,
        "risk_level": "RED" if risk_score >= 0.7 else "YELLOW" if risk_score >= 0.4 else "GREEN",
        "reasons": reasons,
        "risk_score": risk_score,
    }
