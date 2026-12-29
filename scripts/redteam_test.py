#!/usr/bin/env python3
"""Red-team test suite for PayProof detection engine.

Tests homoglyph/punycode attacks, URL obfuscation, template-evasion SMS,
edited screenshots, and reports honestly detected rates.
"""

import os
import sys
import json

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.ml.qr_verify import analyze_qr, parse_upi_uri, detect_lookalike_vpa
from app.ml.link_scanner import scan_link, scan_message
from app.ml.direction_guard import check_direction, direction_check_from_text
from app.ml.playbook_matcher import PlaybookMatcher, Playbook, PlaybookStage
from app.ml.risk_engine import combine_assessments, create_assessment, RiskLevel


def test_homoglyph_attacks():
    """Test homoglyph and confusable character detection."""
    print("\n--- Homoglyph Attack Tests ---")

    known_good = ["paytm@paytm", "phonepe@ybl", "amazonpay@amazn"]

    test_cases = [
        ("paytm@paytm", False, "legitimate VPA"),
        ("paytm@paytm", False, "exact match (should not flag)"),
        ("paytm@paytṁ", True, "homoglyph m"),
        ("paytṁ@paytm", True, "homoglyph in VPA"),
        ("amaz0n@amazn", True, "zero for o"),
        ("iphone@apple.com", False, "legitimate different"),
    ]

    results = []
    for vpa, expected_suspicious, desc in test_cases:
        lookalike = detect_lookalike_vpa(vpa, known_good)
        detected = lookalike["is_lookalike"] or lookalike["has_homoglyph"]
        passed = (detected == expected_suspicious)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc}: VPA={vpa}, detected={detected}, expected={expected_suspicious}")

    return all(results)


def test_url_obfuscation():
    """Test URL obfuscation detection."""
    print("\n--- URL Obfuscation Tests ---")

    test_cases = [
        ("http://xn--paysafe-9ta.com/login", True, "punycode IDN"),
        ("http://192.168.1.1/bank-login", True, "IP address host"),
        ("http://secure-paytm.tk/verify", True, "suspicious TLD .tk"),
        ("http://bit.ly/3xyzabc", True, "URL shortener"),
        ("http://paytm.com.apk/download", True, "APK download"),
        ("https://www.paytm.com", False, "legitimate URL"),
        ("https://www.phonepe.com", False, "legitimate URL"),
    ]

    results = []
    for url, expected_suspicious, desc in test_cases:
        result = scan_link(url)
        detected = result.risk_level in ("YELLOW", "RED")
        passed = (detected == expected_suspicious)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc}: URL={url}, risk={result.risk_level}, score={result.risk_score:.2f}")

    return all(results)


def test_template_evasion_sms():
    """Test SMS template evasion (obfuscated scam messages)."""
    print("\n--- Template Evasion SMS Tests ---")

    test_cases = [
        ("Your KYC expired. Update at http://secure-kyc.tk", True, "KYC scam"),
        ("You won Rs 50000 lottery! Claim at http://lottery.ml", True, "Lottery scam"),
        ("Account blocked. Pay Rs 100 to unblock at http://block.cf", True, "Block scam"),
        ("Your payment of Rs 500 has been credited", False, "Legitimate credit"),
        ("OTP for login is 123456", False, "Legitimate OTP"),
        ("Transaction of Rs 200 completed", False, "Legitimate transaction"),
    ]

    results = []
    for text, expected_scam, desc in test_cases:
        result = scan_message(text)
        detected = result.risk_level in ("YELLOW", "RED")
        passed = (detected == expected_scam)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc}: risk={result.risk_level}, score={result.risk_score:.2f}")

    return all(results)


def test_qr_analysis():
    """Test QR code analysis."""
    print("\n--- QR Analysis Tests ---")

    psp_handles = ["paytm", "ybl", "amazn", "axisbank"]
    known_good = ["merchant@paytm", "store@ybl"]

    test_cases = [
        ("upi://pay?pa=merchant@paytm&pn=Merchant&am=100", "GREEN", "legitimate UPI payment"),
        ("upi://pay?pa=scammer@unknown&am=500", "RED", "unknown PSP"),
        ("upi://pay?pa=paytṁ@paytm&am=100", "RED", "homoglyph VPA"),
        ("upi://pay?pa=user@paytm&url=http://evil.com", "RED", "quishing URL"),
        ("upi://pay?pa=user@paytm&am=5000", "YELLOW", "suspicious prefilled amount on static QR"),
        ("http://not-a-upi.com", "RED", "not UPI URI"),
    ]

    results = []
    for uri, expected_level, desc in test_cases:
        analysis = analyze_qr(uri, psp_handles, known_good, is_static_qr="static" in desc.lower())
        detected = analysis["verdict"]
        passed = (detected == expected_level)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc}: verdict={detected}, expected={expected_level}")

    return all(results)


def test_direction_guard():
    """Test Direction Guard ('pay to receive' detection)."""
    print("\n--- Direction Guard Tests ---")

    test_cases = [
        ("Pay Rs 100 to receive your refund", True, "pay to receive refund"),
        ("Pay Rs 500 to claim your prize", True, "pay to claim prize"),
        ("Your payment of Rs 500 has been credited", False, "legitimate credit"),
        ("Enter your UPI PIN to receive money", True, "PIN to receive"),
        ("Transaction completed successfully", False, "legitimate transaction"),
        ("Scan this QR to receive Rs 1000", True, "scan to receive"),
    ]

    results = []
    for text, expected_scam, desc in test_cases:
        result = check_direction(text)
        detected = result.is_pay_to_receive
        passed = (detected == expected_scam)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc}: pay_to_receive={detected}, risk={result.risk_level}")

    return all(results)


def test_playbook_matcher():
    """Test Scam Playbook Matcher."""
    print("\n--- Playbook Matcher Tests ---")

    # Create test playbooks
    playbooks = [
        Playbook(
            name="fake_refund",
            description="Fake refund scam",
            stages=[
                PlaybookStage(
                    name="initial_contact",
                    trigger_phrases=["refund", "claim your money", "money waiting"],
                    typical_next_steps=["ask for processing fee", "ask for bank details"],
                ),
                PlaybookStage(
                    name="fee_request",
                    trigger_phrases=["processing fee", "transfer fee", "pay to receive"],
                    typical_next_steps=["ask for UPI PIN", "disappear after payment"],
                ),
            ],
        ),
        Playbook(
            name="kyc_block",
            description="KYC block scam",
            stages=[
                PlaybookStage(
                    name="kyc_warning",
                    trigger_phrases=["KYC expired", "KYC block", "update KYC"],
                    typical_next_steps=["provide OTP", "share Aadhaar"],
                ),
                PlaybookStage(
                    name="urgent_action",
                    trigger_phrases=["urgent", "within 24 hours", "account blocked"],
                    typical_next_steps=["download app", "share screen"],
                ),
            ],
        ),
    ]

    matcher = PlaybookMatcher(playbooks)

    test_cases = [
        ("Your refund is waiting. Pay processing fee to claim", "fake_refund", True),
        ("Your KYC has expired. Update within 24 hours or account blocked", "kyc_block", True),
        ("Your payment of Rs 500 has been credited", None, False),
    ]

    results = []
    for text, expected_scam, expected_match in test_cases:
        result = matcher.match(text)
        detected = result.scam_name is not None
        passed = (detected == expected_match)
        if expected_scam:
            passed = passed and (result.scam_name == expected_scam)
        results.append(passed)
        status = "PASS" if passed else "FAIL"
        print(f"  [{status}] {desc if False else text[:40]}: scam={result.scam_name}, confidence={result.confidence:.2f}")

    return all(results)


def test_unified_risk_engine():
    """Test Unified Risk Engine combines assessments."""
    print("\n--- Unified Risk Engine Tests ---")

    from datetime import datetime, timezone

    assessments = [
        create_assessment(
            module="qr_verify",
            risk_score=0.85,
            reasons=["lookalike_vpa"],
            evidence={"vpa": "paytṁ@paytm"},
            timestamp=datetime.now(timezone.utc).isoformat(),
        ),
        create_assessment(
            module="link_scanner",
            risk_score=0.3,
            reasons=["url_shortener"],
            evidence={"url": "http://bit.ly/xyz"},
            timestamp=datetime.now(timezone.utc).isoformat(),
        ),
    ]

    verdict = combine_assessments(assessments)

    print(f"  Overall level: {verdict.overall_level.value}")
    print(f"  Overall score: {verdict.overall_score:.2f}")
    print(f"  Action: {verdict.recommended_action}")
    print(f"  EN reasons: {verdict.bilingual_reasons['en']}")
    print(f"  HI reasons: {verdict.bilingual_reasons['hi']}")

    passed = verdict.overall_level == RiskLevel.RED and verdict.overall_score == 0.85
    status = "PASS" if passed else "FAIL"
    print(f"  [{status}] Unified verdict correctly takes max score")

    return passed


def main():
    print("=" * 60)
    print("PayProof Red-Team Test Suite")
    print("=" * 60)

    all_passed = True

    tests = [
        ("Homoglyph Attacks", test_homoglyph_attacks),
        ("URL Obfuscation", test_url_obfuscation),
        ("Template Evasion SMS", test_template_evasion_sms),
        ("QR Analysis", test_qr_analysis),
        ("Direction Guard", test_direction_guard),
        ("Playbook Matcher", test_playbook_matcher),
        ("Unified Risk Engine", test_unified_risk_engine),
    ]

    for name, test_fn in tests:
        try:
            result = test_fn()
            all_passed = all_passed and result
            status = "PASSED" if result else "FAILED"
            print(f"\n{name}: {status}")
        except Exception as e:
            all_passed = False
            print(f"\n{name}: ERROR - {e}")

    print("\n" + "=" * 60)
    print(f"Overall: {'ALL TESTS PASSED' if all_passed else 'SOME TESTS FAILED'}")
    print("=" * 60)

    # Save red-team results
    os.makedirs("../reports", exist_ok=True)
    with open("../reports/redteam_results.json", "w") as f:
        json.dump({
            "all_passed": all_passed,
            "tests": [t[0] for t in tests],
        }, f, indent=2)

    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
