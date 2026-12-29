"""QR Verify module — upi:// parsing, PSP validation, homoglyph detection."""

import re
import urllib.parse
from dataclasses import dataclass
from typing import Optional, List


@dataclass
class UPIParseResult:
    """Result of parsing a UPI QR/URI."""
    raw: str
    is_upi: bool
    pa: Optional[str] = None  # payee VPA
    pn: Optional[str] = None  # payee name
    am: Optional[str] = None  # amount
    cu: Optional[str] = None  # currency
    tn: Optional[str] = None  # transaction note
    tr: Optional[str] = None  # transaction reference
    mc: Optional[str] = None  # merchant code
    mode: Optional[str] = None  # mode
    orgid: Optional[str] = None
    url: Optional[str] = None
    sign: Optional[str] = None
    error: Optional[str] = None


def parse_upi_uri(raw: str) -> UPIParseResult:
    """Parse a UPI URI (upi://pay or upi://pn) into components.

    Handles malformed, URL-encoded variants, and non-UPI QR payloads.
    """
    result = UPIParseResult(raw=raw, is_upi=False)

    if not raw:
        result.error = "empty payload"
        return result

    # Normalize: trim whitespace
    raw = raw.strip()

    # Check for UPI scheme
    if not raw.lower().startswith("upi://"):
        result.error = "not a UPI URI"
        return result

    result.is_upi = True

    # Extract the part after upi://
    uri_part = raw[6:]

    # Split path and query
    if "?" in uri_part:
        path_part, query_part = uri_part.split("?", 1)
    else:
        path_part = uri_part
        query_part = ""

    # Parse query parameters
    params = {}
    if query_part:
        for param in query_part.split("&"):
            if "=" in param:
                key, val = param.split("=", 1)
                params[urllib.parse.unquote(key)] = urllib.parse.unquote(val)

    result.pa = params.get("pa")
    result.pn = params.get("pn")
    result.am = params.get("am")
    result.cu = params.get("cu", "INR")
    result.tn = params.get("tn")
    result.tr = params.get("tr")
    result.mc = params.get("mc")
    result.mode = params.get("mode")
    result.orgid = params.get("orgid")
    result.url = params.get("url")
    result.sign = params.get("sign")

    # Detect quishing: a QR containing a URL goes to Link Scanner
    if result.url:
        result.error = "quishing_detected"

    return result


def is_valid_upi_handle(vpa: str) -> bool:
    """Check if a VPA looks like a valid UPI handle (name@psp)."""
    if not vpa or "@" not in vpa:
        return False
    parts = vpa.split("@")
    if len(parts) != 2:
        return False
    name, psp = parts
    if not name or not psp:
        return False
    # PSP handle should be alphanumeric
    if not re.match(r'^[a-zA-Z0-9]+$', psp):
        return False
    return True


def levenshtein_distance(s1: str, s2: str) -> int:
    """Compute Levenshtein distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)

    previous_row = list(range(len(s2) + 1))
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row

    return previous_row[-1]


def homoglyph_confusable(name: str) -> bool:
    """Check if a VPA name contains common homoglyphs/lookalike characters."""
    # Common confusable mappings for visual spoofing
    confusables = {
        'a': ['а', 'а', 'α', 'а'],  # Cyrillic a, Greek alpha
        'e': ['е', 'е', 'ε'],  # Cyrillic e
        'o': ['о', 'ο', '0'],  # Cyrillic o, Greek omicron, zero
        'p': ['р', 'ρ'],  # Cyrillic p, Greek rho
        'c': ['с', 'ϲ'],  # Cyrillic c
        'x': ['х', 'χ'],  # Cyrillic x, Greek chi
        'y': ['у', 'γ'],  # Cyrillic y, Greek upsilon
        'm': ['м', 'ṁ'],  # Cyrillic m, m with dot above
        'n': ['п', 'и'],  # Cyrillic n
        'i': ['і', 'і'],  # Cyrillic i
    }

    for char in name.lower():
        for base, lookalikes in confusables.items():
            if char in lookalikes:
                return True
    return False


def detect_lookalike_vpa(vpa: str, known_good_vpas: List[str]) -> dict:
    """Detect if a VPA is a lookalike of a known-good VPA.

    Uses Levenshtein distance + homoglyph detection.
    Exact matches (distance=0) are NOT considered lookalikes.
    """
    result = {
        "is_lookalike": False,
        "closest_match": None,
        "distance": None,
        "has_homoglyph": False,
    }

    if not vpa or not known_good_vpas:
        return result

    result["has_homoglyph"] = homoglyph_confusable(vpa.split("@")[0])

    best_distance = float('inf')
    best_match = None

    for good in known_good_vpas:
        # Skip exact matches - they're not lookalikes
        if vpa == good:
            continue
        dist = levenshtein_distance(vpa, good)
        if dist < best_distance:
            best_distance = dist
            best_match = good

    if best_distance <= 3 and best_match:
        result["is_lookalike"] = True
        result["closest_match"] = best_match
        result["distance"] = best_distance

    return result


def is_suspicious_prefilled_amount(amount_str: Optional[str], is_static_qr: bool = False) -> dict:
    """Check if a pre-filled amount on a static QR is suspicious.

    Static QR codes should typically not have pre-filled amounts.
    """
    result = {
        "is_suspicious": False,
        "reason": None,
    }

    if not amount_str:
        return result

    try:
        amount = float(amount_str.replace(",", ""))
    except (ValueError, AttributeError):
        result["is_suspicious"] = True
        result["reason"] = "invalid amount format"
        return result

    if is_static_qr and amount > 0:
        result["is_suspicious"] = True
        result["reason"] = "pre-filled amount on static QR"

    return result


def analyze_qr(raw: str, psp_handles: List[str], known_good_vpas: List[str],
               is_static_qr: bool = False, trust_sticker_valid: bool = False) -> dict:
    """Full QR analysis returning a verdict dict."""
    parsed = parse_upi_uri(raw)

    analysis = {
        "raw": raw,
        "is_upi": parsed.is_upi,
        "parsed": parsed,
        "verdict": "GREEN",
        "reasons": [],
        "risk_score": 0.0,
    }

    if not parsed.is_upi:
        analysis["verdict"] = "RED"
        analysis["reasons"].append("not_a_upi_uri")
        analysis["risk_score"] = 0.9
        return analysis

    # Quishing check
    if parsed.url:
        analysis["verdict"] = "RED"
        analysis["reasons"].append("quishing_url_detected")
        analysis["risk_score"] = 0.95
        return analysis

    # PSP handle validity
    if parsed.pa and is_valid_upi_handle(parsed.pa):
        psp = parsed.pa.split("@")[1]
        if psp not in psp_handles:
            analysis["verdict"] = "RED"
            analysis["reasons"].append("unknown_psp_handle")
            analysis["risk_score"] = max(analysis["risk_score"], 0.8)
    elif parsed.pa:
        analysis["verdict"] = "RED"
        analysis["reasons"].append("invalid_upi_handle")
        analysis["risk_score"] = max(analysis["risk_score"], 0.8)

    # Lookalike VPA detection
    if parsed.pa:
        lookalike = detect_lookalike_vpa(parsed.pa, known_good_vpas)
        if lookalike["is_lookalike"] or lookalike["has_homoglyph"]:
            analysis["verdict"] = "RED"
            analysis["reasons"].append("lookalike_vpa")
            analysis["risk_score"] = max(analysis["risk_score"], 0.85)

    # Suspicious pre-filled amount
    amount_check = is_suspicious_prefilled_amount(parsed.am, is_static_qr)
    if amount_check["is_suspicious"]:
        analysis["verdict"] = "YELLOW"
        analysis["reasons"].append("suspicious_prefilled_amount")
        analysis["risk_score"] = max(analysis["risk_score"], 0.5)

    # Scan-to-receive pattern: if amount is 0 and user is asked to scan
    if parsed.am is None and not is_static_qr:
        analysis["reasons"].append("scan_to_receive_pattern")
        analysis["risk_score"] = max(analysis["risk_score"], 0.3)

    # Trust sticker check
    if not trust_sticker_valid and parsed.mc:
        analysis["reasons"].append("no_trust_sticker")
        analysis["risk_score"] = max(analysis["risk_score"], 0.2)

    return analysis
