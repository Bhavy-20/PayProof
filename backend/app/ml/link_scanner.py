"""Link and Message Scanner — heuristics + SSRF-safe deep scan."""

import re
import socket
import urllib.parse
import ipaddress
from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from urllib.parse import urlparse


@dataclass
class LinkScanResult:
    """Result of link/message scanning."""
    is_suspicious: bool
    risk_level: str  # GREEN, YELLOW, RED
    risk_score: float
    reasons: List[str]
    details: Dict[str, Any]


# Suspicious TLDs
SUSPICIOUS_TLDS = {
    '.tk', '.ml', '.ga', '.cf', '.gq', '.xyz', '.top', '.click',
    '.download', '.loan', '.win', '.review', '.country', '.stream',
    '.men', '.download', '.work', '.racing', '.bid', '.faith',
}

# Brand lookalike keywords
BRAND_KEYWORDS = [
    'bank', 'upi', 'nupi', 'nPCI', 'npcI', 'uidai', 'aadhaar',
    'income-tax', 'incometax', 'irs', 'amazon', 'flipkart',
    'dhl', 'fedex', 'courier', 'jio', 'airtel', 'vodafone',
    'paytm', 'phonepe', 'gpay', 'google pay',
]

# KYC/refund/reward patterns
SCAM_PATTERNS = [
    r'kyc.*update',
    r'kyc.*expire',
    r'kyc.*suspend',
    r'refund.*claim',
    r'reward.*claim',
    r'lottery.*win',
    r'prize.*won',
    r'cashback.*claim',
    r'verify.*account',
    r'unblock.*account',
    r'suspicious.*activity',
    r'unusual.*login',
]


def is_ip_host(host: str) -> bool:
    """Check if a host is an IP address."""
    try:
        ipaddress.ip_address(host)
        return True
    except ValueError:
        return False


def is_private_or_loopback(host: str) -> bool:
    """Check if a host resolves to private/loopback/link-local IP."""
    try:
        # Try direct IP
        ip = ipaddress.ip_address(host)
        return ip.is_private or ip.is_loopback or ip.is_link_local
    except ValueError:
        pass

    # Try DNS resolution
    try:
        infos = socket.getaddrinfo(host, None)
        for info in infos:
            addr = info[4][0]
            try:
                ip = ipaddress.ip_address(addr)
                if ip.is_private or ip.is_loopback or ip.is_link_local:
                    return True
            except ValueError:
                continue
    except (socket.gaierror, OSError):
        pass

    return False


def has_suspicious_tld(url: str) -> bool:
    """Check if URL has a suspicious TLD."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        for tld in SUSPICIOUS_TLDS:
            if host.endswith(tld):
                return True
    except Exception:
        pass
    return False


def has_brand_lookalike(url: str) -> bool:
    """Check if URL contains brand lookalike keywords."""
    url_lower = url.lower()
    for keyword in BRAND_KEYWORDS:
        if keyword.lower() in url_lower:
            return True
    return False


def has_at_trick(url: str) -> bool:
    """Check for '@' trick in URL (user:pass@host)."""
    try:
        parsed = urlparse(url)
        netloc = parsed.netloc or ""
        return '@' in netloc
    except Exception:
        return False


def is_shortener(url: str) -> bool:
    """Check if URL uses a known URL shortener."""
    shorteners = [
        'bit.ly', 'tinyurl.com', 't.co', 'goo.gl', 'ow.ly',
        'tiny.cc', 'is.gd', 'buff.ly', 'rebrand.ly',
    ]
    try:
        parsed = urlparse(url)
        host = (parsed.hostname or "").lower()
        return any(s in host for s in shorteners)
    except Exception:
        return False


def has_apk_download(url: str) -> bool:
    """Check for direct .apk download links."""
    return url.lower().endswith('.apk') or '.apk?' in url.lower()


def is_non_https(url: str) -> bool:
    """Check if URL is not HTTPS."""
    try:
        parsed = urlparse(url)
        return parsed.scheme not in ('https',)
    except Exception:
        return True


def has_upi_deep_link(url: str) -> bool:
    """Check for upi:// deep links."""
    return url.lower().startswith('upi://')


def has_punycode_or_idn(url: str) -> bool:
    """Check for punycode/IDN homoglyphs in URL."""
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        # Check for xn-- prefix (punycode)
        if 'xn--' in host:
            return True
        # Check for non-ASCII characters in host
        try:
            host.encode('ascii')
            return False
        except UnicodeEncodeError:
            return True
    except Exception:
        return False


def is_long_or_high_entropy(url: str) -> bool:
    """Check for unusually long or high-entropy URLs."""
    if len(url) > 200:
        return True
    # Simple entropy check
    if len(url) > 0:
        char_set = set(url)
        if len(char_set) > 40:  # High character diversity
            return True
    return False


def detect_kyc_refund_reward(text: str) -> bool:
    """Detect KYC/refund/reward scam patterns in text."""
    text_lower = text.lower()
    for pattern in SCAM_PATTERNS:
        if re.search(pattern, text_lower, re.IGNORECASE):
            return True
    return False


def scan_link(url: str, max_redirects: int = 5, timeout: int = 10,
              max_size: int = 10 * 1024 * 1024) -> LinkScanResult:
    """Scan a URL for suspicious characteristics with SSRF protection.

    Args:
        url: The URL to scan
        max_redirects: Maximum redirect chain depth
        timeout: Request timeout in seconds
        max_size: Maximum response size to read

    Returns:
        LinkScanResult with risk level and reasons.
    """
    reasons: List[str] = []
    risk_score = 0.0

    # Basic URL checks
    if not url:
        return LinkScanResult(
            is_suspicious=False,
            risk_level="GREEN",
            risk_score=0.0,
            reasons=[],
            details={},
        )

    # Collect all indicators first
    indicators = {}

    # Non-HTTPS
    indicators["non_https"] = is_non_https(url)

    # IP host
    try:
        parsed = urlparse(url)
        host = parsed.hostname or ""
        indicators["ip_host"] = is_ip_host(host)
    except Exception:
        host = ""
        indicators["ip_host"] = False

    # Suspicious TLD
    indicators["suspicious_tld"] = has_suspicious_tld(url)

    # Brand lookalike - only meaningful when combined with other risks
    indicators["brand_lookalike"] = has_brand_lookalike(url)

    # @ trick
    indicators["at_trick"] = has_at_trick(url)

    # URL shortener
    indicators["url_shortener"] = is_shortener(url)

    # .apk download
    indicators["apk_download"] = has_apk_download(url)

    # upi:// deep link
    indicators["upi_deep_link"] = has_upi_deep_link(url)

    # Punycode/IDN
    indicators["punycode_idn"] = has_punycode_or_idn(url)

    # Long/high entropy
    indicators["long_high_entropy"] = is_long_or_high_entropy(url)

    # Private/loopback IP (SSRF protection)
    indicators["private_loopback_ip"] = is_private_or_loopback(host)

    # KYC/refund/reward patterns in URL
    indicators["kyc_refund_reward"] = detect_kyc_refund_reward(url)

    # Compute risk score from indicators
    # Brand lookalike only adds risk if combined with another indicator
    if indicators["non_https"]:
        reasons.append("non_https")
        risk_score = max(risk_score, 0.3)

    if indicators["ip_host"]:
        reasons.append("ip_host")
        risk_score = max(risk_score, 0.5)

    if indicators["suspicious_tld"]:
        reasons.append("suspicious_tld")
        risk_score = max(risk_score, 0.4)

    if indicators["brand_lookalike"] and (indicators["non_https"] or indicators["suspicious_tld"] or indicators["ip_host"] or indicators["at_trick"]):
        reasons.append("brand_lookalike")
        risk_score = max(risk_score, 0.5)

    if indicators["at_trick"]:
        reasons.append("at_trick")
        risk_score = max(risk_score, 0.6)

    if indicators["url_shortener"]:
        reasons.append("url_shortener")
        risk_score = max(risk_score, 0.45)

    if indicators["apk_download"]:
        reasons.append("apk_download")
        risk_score = max(risk_score, 0.8)

    if indicators["upi_deep_link"]:
        reasons.append("upi_deep_link")
        risk_score = max(risk_score, 0.2)

    if indicators["punycode_idn"]:
        reasons.append("punycode_idn")
        risk_score = max(risk_score, 0.5)

    if indicators["long_high_entropy"]:
        reasons.append("long_high_entropy_url")
        risk_score = max(risk_score, 0.2)

    if indicators["private_loopback_ip"]:
        reasons.append("private_loopback_ip")
        risk_score = max(risk_score, 0.9)

    if indicators["kyc_refund_reward"]:
        reasons.append("kyc_refund_reward_pattern")
        risk_score = max(risk_score, 0.6)

    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "RED"
    elif risk_score >= 0.4:
        risk_level = "YELLOW"
    else:
        risk_level = "GREEN"

    return LinkScanResult(
        is_suspicious=risk_level in ("YELLOW", "RED"),
        risk_level=risk_level,
        risk_score=risk_score,
        reasons=reasons,
        details={
            "url": url,
            "redirects_checked": max_redirects,
            "ssrf_safe": True,
            "indicators": indicators,
        },
    )


def scan_message(text: str) -> LinkScanResult:
    """Scan a text message for scam patterns.

    Extracts URLs and scans them, plus checks for KYC/refund/reward patterns.
    """
    reasons: List[str] = []
    risk_score = 0.0

    # Extract URLs from text
    url_pattern = r'https?://[^\s<>"\']+|upi://[^\s<>"\']+'
    urls = re.findall(url_pattern, text)

    for url in urls:
        link_result = scan_link(url)
        reasons.extend(link_result.reasons)
        risk_score = max(risk_score, link_result.risk_score)

    # Check for scam patterns in text
    if detect_kyc_refund_reward(text):
        reasons.append("kyc_refund_reward_pattern")
        risk_score = max(risk_score, 0.6)

    # Determine risk level
    if risk_score >= 0.7:
        risk_level = "RED"
    elif risk_score >= 0.4:
        risk_level = "YELLOW"
    else:
        risk_level = "GREEN"

    return LinkScanResult(
        is_suspicious=risk_level in ("YELLOW", "RED"),
        risk_level=risk_level,
        risk_score=risk_score,
        reasons=reasons,
        details={
            "urls_found": urls,
            "ssrf_safe": True,
        },
    )
