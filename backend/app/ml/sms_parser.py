"""SMS/Notification Parser — Regex template library for Indian banks & UPI apps."""

import re
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from datetime import datetime
import json

# Template patterns for Indian bank SMS/UPI app notifications
# Format: {amount}, {payer}, {UTR}, {time}, {last_4_digits}, {source}

@dataclass
class ParsedCredit:
    """Parsed credit notification from bank SMS."""
    amount: Optional[float] = None
    payer: Optional[str] = None
    utr: Optional[str] = None
    time: Optional[datetime] = None
    last_4: Optional[str] = None
    source: Optional[str] = None
    confidence: float = 0.0
    raw_text: str = ""
    parsed_successfully: bool = False


@dataclass
class TemplateMatch:
    """Match result against a template."""
    template_name: str
    captured_groups: Dict[str, Any]
    confidence: float
    matched_at: datetime


# === Bank SMS Templates ===

# SBI: "SBI: Rs 500.00 credited to a/c XXXX5678 from xyz@paytm. Ref UT123456789. Bal Rs 10000.00. 02-DEC-26 14:32"
SBI_CREDIT_TEMPLATE = re.compile(
    r"SBI:\s*Rs\s*([\d,.]+)\s*credited\s*to\s*a/c\s*XXXX([\d]{4})\s*from\s*(\S+)\.\s*"
    r"Ref\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)\.\s*"
    r"(\d{2}-[A-Z]{3}-\d{2})\s+(\d{2}:\d{2})"
)

# HDFC: "HDFC Bank: Rs 1,000.00 debited/credited to a/c XXXX1234. Ref: UTI1234567. Avl Bal: Rs 50000.00"
HDFC_CREDIT_TEMPLATE = re.compile(
    r"HDFC Bank:\s*Rs\s*([\d,.]+)\s*(debited|credited)\s*to\s*a/c\s*XXXX([\d]{4})\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Avl Bal:\s*Rs\s*([\d,.]+)"
)

# ICICI: "ICICI Bank: Rs 2,000.00 credited to account XXXX1234. Ref: IIT12345678. Avl Bal: Rs 8000.00"
ICICI_CREDIT_TEMPLATE = re.compile(
    r"ICICI Bank:\s*Rs\s*([\d,.]+)\s*credited\s*to\s*account\s*XXXX([\d]{4})\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Avl Bal:\s*Rs\s*([\d,.]+)"
)

# Axis: "Axis Bank: Rs 500.00 credited to your account ending XXXX1234. Ref No: AXI12345678. Bal Rs 15000.00"
AXIS_CREDIT_TEMPLATE = re.compile(
    r"Axis Bank:\s*Rs\s*([\d,.]+)\s*credited\s*to\s*your\s*account\s*ending\s*XXXX([\d]{4})\.\s*"
    r"Ref\s*No:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)

# Google Pay: "Money received via GPay: Rs 500.00 from asha@payproof-demo UTR: SBIX1234567. Bal Rs 9500.00"
GPay_CREDIT_TEMPLATE = re.compile(
    r"Money received via GPay:\s*Rs\s*([\d,.]+)\s*from\s*(\S+)\s*UTR:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)

# PhonePe: "Rs 500.00 credited to your UPI ID: asha@payproof-demo. Ref: SBIX1234567. Bal Rs 9500.00"
PhonePe_CREDIT_TEMPLATE = re.compile(
    r"Rs\s*([\d,.]+)\s*credited\s*to\s*your\s*UPI\s*ID:\s*(\S+)\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)

# Paytm: "Rs 500.00 credited to your Paytm UPI: asha@payproof-demo. Ref: SBX1234567. Bal Rs 9500.00"
Paytm_CREDIT_TEMPLATE = re.compile(
    r"Rs\s*([\d,.]+)\s*credited\s*to\s*your\s*Paytm\s*UPI:\s*(\S+)\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)

# Yes Bank: "YESBANK: Rs 1000.00 credited to a/c XXXX5678. Ref: YB123456789. Bal Rs 5000.00"
YesBank_CREDIT_TEMPLATE = re.compile(
    r"YESBANK:\s*Rs\s*([\d,.]+)\s*credited\s*to\s*a/c\s*XXXX([\d]{4})\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)

# Kotak: "Kotak Mahindra Bank: Rs 2000.00 credited to a/c XXXX1234. Ref: KOT1234567. Bal Rs 10000.00"
Kotak_CREDIT_TEMPLATE = re.compile(
    r"Kotak Mahindra Bank:\s*Rs\s*([\d,.]+)\s*credited\s*to\s*a/c\s*XXXX([\d]{4})\.\s*"
    r"Ref:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)


# === UPI App Notification Templates ===

# Generic UPI: "Rs 500.00 received via UPI from asha@payproof-demo. UTR: SBX4821937. Bal Rs 9500.00"
UPI_APP_CREDIT_TEMPLATE = re.compile(
    r"Rs\s*([\d,.]+)\s*received\s*via\s*UPI\s*from\s*(\S+)\.\s*"
    r"UTR:\s*([A-Z]{2,10}\d{3,10})\.\s*"
    r"Bal\s*Rs\s*([\d,.]+)"
)


# === Template Registry ===

TEMPLATE_REGISTRY: Dict[str, re.Pattern] = {
    "sbi": SBI_CREDIT_TEMPLATE,
    "hdfc": HDFC_CREDIT_TEMPLATE,
    "icici": ICICI_CREDIT_TEMPLATE,
    "axis": AXIS_CREDIT_TEMPLATE,
    "gpay": GPay_CREDIT_TEMPLATE,
    "phonepe": PhonePe_CREDIT_TEMPLATE,
    "paytm": Paytm_CREDIT_TEMPLATE,
    "yesbank": YesBank_CREDIT_TEMPLATE,
    "kotak": Kotak_CREDIT_TEMPLATE,
    "upi_app": UPI_APP_CREDIT_TEMPLATE,
}


def parse_sms_credit(raw_text: str) -> ParsedCredit:
    """Parse a bank/UPI SMS for credit notification.

    Attempts each template in the registry against the raw text.
    Returns the best match with confidence score.
    """
    credit = ParsedCredit(raw_text=raw_text)
    best_match: Optional[TemplateMatch] = None

    for template_name, template in TEMPLATE_REGISTRY.items():
        match = template.search(raw_text)
        if match:
            captured = match.groupdict()
            # Convert captured groups to appropriate types
            parsed = ParsedCredit(
                amount=_format_amount(captured.get("1") or captured.get("amount")),
                payer=captured.get("3") or captured.get("payer") or captured.get("from"),
                utr=captured.get("4") or captured.get("utr"),
                last_4=captured.get("2") or captured.get("last_4"),
                source=template_name,
                confidence=0.85,  # Base confidence for template match
                parsed_successfully=True,
                raw_text=raw_text,
            )

            # Set time if available
            if captured.get("5") and captured.get("6"):
                try:
                    parsed.time = datetime.strptime(
                        f"{captured['5']} {captured['6']}",
                        "%d-%b-%y %H:%M",
                    )
                except ValueError:
                    pass

            # Use best match (highest confidence or most groups filled)
            if not best_match or sum(1 for v in captured.values() if v) > sum(
                1 for v in best_match.captured_groups.values() if v
            ):
                best_match = TemplateMatch(
                    template_name=template_name,
                    captured_groups=captured,
                    confidence=0.85,
                    matched_at=datetime.now(),
                )

    if best_match:
        credit.__dict__.update(best_match.captured_groups)
        credit.confidence = best_match.confidence
        credit.parsed_successfully = True

    # Fallback: try to extract basic info via regex without template
    if not credit.parsed_successfully:
        credit = _fallback_parse(raw_text)

    return credit


def _fallback_parse(raw_text: str) -> ParsedCredit:
    """Fallback parser using simple regex patterns."""
    credit = ParsedCredit(raw_text=raw_text)

    # Try to extract amount
    amt_match = re.search(r"Rs\s*([\d,.]+)", raw_text)
    if amt_match:
        credit.amount = _format_amount(amt_match.group(1))

    # Try to extract UTR
    utr_match = re.search(r"Ref[:\s]*([A-Z]{2,10}\d{3,10})", raw_text)
    if utr_match:
        credit.utr = utr_match.group(1)

    # Try to extract payer
    payer_match = re.search(r"from\s+(\S+)", raw_text)
    if payer_match:
        credit.payer = payer_match.group(1)

    # Try to extract last 4 digits
    last4_match = re.search(r"XXXX([\d]{4})", raw_text)
    if last4_match:
        credit.last_4 = last4_match.group(1)

    # Try to extract time
    time_match = re.search(r"(\d{2}:\d{2})", raw_text)
    if time_match:
        # Just store time string, don't parse date without full context
        credit.time_placeholder = time_match.group(1)

    return credit


def _format_amount(amount_str: Optional[str]) -> Optional[float]:
    """Format amount string to float (Indian numbering: 12,34,567.00)."""
    if not amount_str:
        return None
    try:
        # Remove commas for parsing, then format
        clean = amount_str.replace(",", "")
        val = float(clean)
        # Format with Indian rupee grouping
        formatted = f"{val:,.2f}"
        return val
    except (ValueError, AttributeError):
        return None


def get_template_names() -> List[str]:
    """Return list of available template names."""
    return list(TEMPLATE_REGISTRY.keys())


def register_template(name: str, pattern: re.Pattern):
    """Register a new SMS template."""
    TEMPLATE_REGISTRY[name] = pattern


# === UPI App Message Parser ===

def parse_upi_app_message(raw_text: str) -> ParsedCredit:
    """Parse a UPI app notification message.

    Handles messages from Google Pay, PhonePe, Paytm, and generic UPI apps.
    """
    credit = parse_sms_credit(raw_text)

    # If template parsing didn't succeed well, try UPI-specific patterns
    if not credit.parsed_successfully or credit.amount is None:
        match = UPI_APP_CREDIT_TEMPLATE.search(raw_text)
        if match:
            captured = match.groupdict()
            parsed = ParsedCredit(
                amount=_format_amount(captured.get("1")),
                payer=captured.get("2"),
                utr=captured.get("3"),
                source="upi_app_fallback",
                confidence=0.7,
                parsed_successfully=True,
                raw_text=raw_text,
            )
            # Format amount properly
            if parsed.amount:
                parsed.amount = _format_amount(captured.get("1")) or parsed.amount
            credit = parsed

    return credit


# === Example Usage & Test Data ===

EXAMPLE_CREDITS: List[ParsedCredit] = [
    # SBI format
    ParsedCredit(
        amount=500.00,
        payer="xyz@paytm",
        utr="UT123456789",
        time=datetime(2026, 12, 16, 14, 32),
        last_4="5678",
        source="sbi",
        confidence=0.95,
        parsed_successfully=True,
        raw_text='SBI: Rs 500.00 credited to a/c XXXX5678 from xyz@paytm. Ref UT123456789. Bal Rs 10000.00. 02-DEC-26 14:32',
    ),
    # GPay format
    ParsedCredit(
        amount=500.00,
        payer="asha@payproof-demo",
        utr="SBX4821937",
        time=datetime(2026, 12, 16, 14, 32),
        last_4="5678",
        source="gpay",
        confidence=0.92,
        parsed_successfully=True,
        raw_text='Money received via GPay: Rs 500.00 from asha@payproof-demo UTR: SBX4821937. Bal Rs 9500.00',
    ),
    # PhonePe format
    ParsedCredit(
        amount=500.00,
        payer="asha@payproof-demo",
        utr="SBX4821937",
        time=datetime(2026, 12, 16, 14, 32),
        last_4="5678",
        source="phonepe",
        confidence=0.92,
        parsed_successfully=True,
        raw_text='Rs 500.00 credited to your UPI ID: asha@payproof-demo. Ref: SBX4821937. Bal Rs 9500.00',
    ),
]


def test_parser():
    """Test the SMS parser with example data."""
    print("Testing SMS Credit Parser...\n")
    all_pass = True

    for example in EXAMPLE_CREDITS:
        result = parse_sms_credit(example.raw_text)
        passed = (
            result.amount == example.amount
            and result.payer == example.payer
            and result.utr == example.utr
            and result.source == example.source
            and result.parsed_successfully
        )
        status = "PASS" if passed else "FAIL"
        all_pass = all_pass and passed
        print(
            f"  [{status}] {example.source}: "
            f"amount={result.amount}, payer={result.payer}, "
            f"utr={result.utr}, source={result.source}"
        )

    print(f"\n{'All tests passed!' if all_pass else 'Some tests failed'}\n")
    return all_pass


if __name__ == "__main__":
    test_parser()
