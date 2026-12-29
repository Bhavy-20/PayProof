"""Receipt of Truth — Ed25519 signed receipts for verified credits."""

import base64
import hashlib
import json
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime, timezone

try:
    from cryptography.hazmat.primitives.asymmetric.ed25519 import (
        Ed25519PrivateKey,
        Ed25519PublicKey,
    )
    from cryptography.hazmat.primitives.serialization import (
        Encoding, PublicFormat, PrivateFormat, NoEncryption,
    )
    CRYPTO_AVAILABLE = True
except ImportError:
    CRYPTO_AVAILABLE = False


@dataclass
class ReceiptOfTruth:
    """Signed receipt proving a credit was received.

    Fields:
        amount: Payment amount in INR
        time: ISO timestamp of credit
        masked_utr: Masked UTR (last 4 digits visible)
        receiver_upi: Receiver's UPI ID
        sender_upi: Sender's UPI ID
        reference: Transaction reference (SBX-prefixed for sandbox)
        signature: Ed25519 signature (base64)
        key_id: ID of signing key used
        verified: Whether signature has been verified
    """
    amount: float
    time: str
    masked_utr: str
    receiver_upi: str
    sender_upi: str
    reference: str
    signature: str
    key_id: str
    verified: bool = False


class ReceiptSigner:
    """Creates and verifies Ed25519 signed Receipts of Truth."""

    def __init__(self, private_key: Optional[bytes] = None, key_id: str = "receipt-v1"):
        self.key_id = key_id
        if CRYPTO_AVAILABLE:
            if private_key:
                self.private_key = Ed25519PrivateKey.from_private_bytes(private_key)
            else:
                self.private_key = Ed25519PrivateKey.generate()
            self.public_key = self.private_key.public_key()
        else:
            self.private_key = None
            self.public_key = None

    def sign(self, receipt_data: Dict[str, Any]) -> ReceiptOfTruth:
        """Sign receipt data and return ReceiptOfTruth.

        The signature covers: amount + time + masked_utr + receiver + sender + reference
        """
        # Build canonical message for signing
        canonical = (
            f"{receipt_data['amount']}|{receipt_data['time']}|"
            f"{receipt_data['masked_utr']}|{receipt_data['receiver_upi']}|"
            f"{receipt_data['sender_upi']}|{receipt_data['reference']}"
        )

        signature = b""
        if CRYPTO_AVAILABLE and self.private_key:
            sig = self.private_key.sign(canonical.encode("utf-8"))
            signature = base64.b64encode(sig).decode("utf-8")

        masked_utr = receipt_data.get("masked_utr", "")
        if len(masked_utr) > 4:
            masked_utr = "****" + masked_utr[-4:]

        return ReceiptOfTruth(
            amount=receipt_data["amount"],
            time=receipt_data["time"],
            masked_utr=masked_utr,
            receiver_upi=receipt_data["receiver_upi"],
            sender_upi=receipt_data["sender_upi"],
            reference=receipt_data["reference"],
            signature=signature,
            key_id=self.key_id,
            verified=False,
        )

    def verify(self, receipt: ReceiptOfTruth) -> bool:
        """Verify a ReceiptOfTruth signature.

        Returns True if signature is valid.
        """
        if not CRYPTO_AVAILABLE or not self.public_key:
            return False

        canonical = (
            f"{receipt.amount}|{receipt.time}|"
            f"{receipt.masked_utr}|{receipt.receiver_upi}|"
            f"{receipt.sender_upi}|{receipt.reference}"
        )

        try:
            sig = base64.b64decode(receipt.signature)
            self.public_key.verify(sig, canonical.encode("utf-8"))
            receipt.verified = True
            return True
        except Exception:
            receipt.verified = False
            return False

    def get_public_key_bytes(self) -> bytes:
        """Get the public key as bytes for distribution."""
        if CRYPTO_AVAILABLE and self.public_key:
            return self.public_key.public_bytes(
                encoding=Encoding.Raw,
                format=PublicFormat.Raw,
            )
        return b""

    def to_dict(self, receipt: ReceiptOfTruth) -> Dict[str, Any]:
        """Serialize receipt to dict for storage/transmission."""
        return {
            "amount": receipt.amount,
            "time": receipt.time,
            "masked_utr": receipt.masked_utr,
            "receiver_upi": receipt.receiver_upi,
            "sender_upi": receipt.sender_upi,
            "reference": receipt.reference,
            "signature": receipt.signature,
            "key_id": receipt.key_id,
            "verified": receipt.verified,
        }

    def from_dict(self, data: Dict[str, Any]) -> ReceiptOfTruth:
        """Deserialize receipt from dict."""
        return ReceiptOfTruth(
            amount=data["amount"],
            time=data["time"],
            masked_utr=data["masked_utr"],
            receiver_upi=data["receiver_upi"],
            sender_upi=data["sender_upi"],
            reference=data["reference"],
            signature=data["signature"],
            key_id=data["key_id"],
            verified=data.get("verified", False),
        )


def create_receipt_from_sandbox(
    signer: ReceiptSigner,
    amount: float,
    receiver_upi: str,
    sender_upi: str,
    reference: str,
    utr: str,
    time: Optional[str] = None,
) -> ReceiptOfTruth:
    """Create a Receipt of Truth from a sandbox payment.

    Args:
        signer: The receipt signer (receiver's key)
        amount: Payment amount
        receiver_upi: Receiver's virtual UPI ID
        sender_upi: Sender's virtual UPI ID
        reference: Transaction reference (SBX-prefixed)
        utr: Full UTR string
        time: ISO timestamp (defaults to now)
    """
    if time is None:
        time = datetime.now(timezone.utc).isoformat()

    masked_utr = utr[-4:] if len(utr) >= 4 else utr

    receipt_data = {
        "amount": amount,
        "time": time,
        "masked_utr": masked_utr,
        "receiver_upi": receiver_upi,
        "sender_upi": sender_upi,
        "reference": reference,
    }

    return signer.sign(receipt_data)
