"""Unified Risk Engine — combines all detection modules into one verdict."""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from enum import Enum


class RiskLevel(Enum):
    GREEN = "GREEN"
    YELLOW = "YELLOW"
    RED = "RED"


@dataclass
class RiskAssessment:
    """Unified risk assessment result."""
    module: str
    risk_score: float
    level: RiskLevel
    reasons: List[str]
    evidence: Dict[str, Any]
    recommended_action: str
    model_version: str
    timestamp: str


@dataclass
class UnifiedVerdict:
    """Final unified verdict combining all assessments."""
    overall_level: RiskLevel
    overall_score: float
    assessments: List[RiskAssessment]
    campaign_id: Optional[str]
    campaign_timeline: List[Dict[str, Any]]
    recommended_action: str
    bilingual_reasons: Dict[str, List[str]]  # English + Hindi


def score_to_level(score: float) -> RiskLevel:
    """Convert a risk score (0-1) to a risk level."""
    if score >= 0.7:
        return RiskLevel.RED
    elif score >= 0.4:
        return RiskLevel.YELLOW
    return RiskLevel.GREEN


def combine_assessments(
    assessments: List[RiskAssessment],
    model_version: str = "1.0.0",
    campaign_linking: bool = True,
) -> UnifiedVerdict:
    """Combine multiple risk assessments into one unified verdict.

    Takes the maximum risk score across all assessments.
    Implements campaign linking: dangerous events within a time window
    create ONE campaign alert with a timeline.
    """
    if not assessments:
        return UnifiedVerdict(
            overall_level=RiskLevel.GREEN,
            overall_score=0.0,
            assessments=[],
            campaign_id=None,
            campaign_timeline=[],
            recommended_action="No risk detected",
            bilingual_reasons={
                "en": ["No risks detected"],
                "hi": ["कोई जोखिम नहीं पहचाना गया"],
            },
        )

    # Overall score = max of all assessments
    max_score = max(a.risk_score for a in assessments)
    overall_level = score_to_level(max_score)

    # Collect all reasons
    all_reasons_en: List[str] = []
    all_reasons_hi: List[str] = []

    hindi_reason_map = {
        "not_a_upi_uri": "यह UPI URI नहीं है",
        "quishing_url_detected": "क्यूशिंग URL का पता चला",
        "unknown_psp_handle": "अज्ञात PSP हैंडल",
        "invalid_upi_handle": "अमान्य UPI हैंडल",
        "lookalike_vpa": "दिखावटी VPA",
        "suspicious_prefilled_amount": "संदिग्ध पहले से भरी गई राशि",
        "scan_to_receive_pattern": "स्कैन-टू-रिसीव पैटर्न",
        "no_trust_sticker": "विश्वास स्टीकर नहीं",
        "pay_to_receive_pattern": "भुगतान पाने के लिए भुगतान का पैटर्न",
        "scam_indicator": "घोटाले का संकेतक",
        "pin_or_otp_request": "पिन या ओटीपी का अनुरोध",
        "private_loopback_ip": "निजी या लूपबैक IP",
        "brand_lookalike": "ब्रांड दिखावटी",
        "apk_download": "एपीके डाउनलोड",
        "punycode_idn": "प्यूनिकोड/आईडीएन",
        "kyc_refund_reward_pattern": "केवाईसी/रिफंड/इनाम पैटर्न",
    }

    for a in assessments:
        for r in a.reasons:
            all_reasons_en.append(f"[{a.module}] {r}")
            all_reasons_hi.append(hindi_reason_map.get(r, r))

    # Build recommended action
    if overall_level == RiskLevel.RED:
        action = "Do not proceed — high risk detected"
    elif overall_level == RiskLevel.YELLOW:
        action = "Proceed with caution — verify before paying"
    else:
        action = "Safe to proceed"

    # Campaign linking (simplified)
    campaign_id = None
    campaign_timeline = []
    if campaign_linking and overall_level in (RiskLevel.YELLOW, RiskLevel.RED):
        campaign_id = f"campaign_{max_score:.2f}"
        campaign_timeline = [
            {
                "module": a.module,
                "level": a.level.value,
                "score": a.risk_score,
                "timestamp": a.timestamp,
            }
            for a in assessments
        ]

    return UnifiedVerdict(
        overall_level=overall_level,
        overall_score=max_score,
        assessments=assessments,
        campaign_id=campaign_id,
        campaign_timeline=campaign_timeline,
        recommended_action=action,
        bilingual_reasons={
            "en": all_reasons_en if all_reasons_en else ["No risks detected"],
            "hi": all_reasons_hi if all_reasons_hi else ["कोई जोखिम नहीं पहचाना गया"],
        },
    )


def create_assessment(
    module: str,
    risk_score: float,
    reasons: List[str],
    evidence: Optional[Dict[str, Any]] = None,
    timestamp: Optional[str] = None,
) -> RiskAssessment:
    """Create a RiskAssessment with standardized fields."""
    from datetime import datetime, timezone

    if timestamp is None:
        timestamp = datetime.now(timezone.utc).isoformat()

    level = score_to_level(risk_score)

    if risk_score >= 0.7:
        action = "Do not proceed"
    elif risk_score >= 0.4:
        action = "Verify before proceeding"
    else:
        action = "Safe"

    return RiskAssessment(
        module=module,
        risk_score=risk_score,
        level=level,
        reasons=reasons,
        evidence=evidence or {},
        recommended_action=action,
        model_version="1.0.0",
        timestamp=timestamp,
    )
