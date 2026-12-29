"""Buddy Guard — Trusted contact pairing and alerts for high-risk transactions."""

import hashlib
import secrets
import uuid
from dataclasses import dataclass, field
from typing import Optional, Dict, Any
from datetime import datetime, timezone


@dataclass
class BuddyPair:
    """A pairing between two users for Buddy Guard."""
    id: str
    user_id: str
    buddy_user_id: str
    pairing_code: str
    active: bool = True
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "user_id": self.user_id,
            "buddy_user_id": self.buddy_user_id,
            "pairing_code": self.pairing_code,
            "active": self.active,
            "created_at": self.created_at,
        }


@dataclass
class BuddyAlert:
    """An alert sent to a buddy about a risky transaction."""
    id: str
    buddy_pair_id: str
    alert_type: str  # 'red_check', 'amount_limit', 'scam_detected'
    transaction_reference: str
    amount: float
    masked_summary: str  # Masked details for privacy
    risk_level: str  # GREEN, YELLOW, RED
    status: str  # 'pending', 'approved', 'rejected', 'expired'
    buddy_reply: Optional[str] = None  # 'Looks fine' or 'Stop, don\'t pay'
    created_at: str = field(default_factory=lambda: datetime.now(timezone.utc).isoformat())
    replied_at: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return {
            "id": self.id,
            "buddy_pair_id": self.buddy_pair_id,
            "alert_type": self.alert_type,
            "transaction_reference": self.transaction_reference,
            "amount": self.amount,
            "masked_summary": self.masked_summary,
            "risk_level": self.risk_level,
            "status": self.status,
            "buddy_reply": self.buddy_reply,
            "created_at": self.created_at,
            "replied_at": self.replied_at,
        }


class BuddyGuardManager:
    """Manages buddy pairing and alerts."""

    def __init__(self):
        self.pairs: Dict[str, BuddyPair] = {}
        self.alerts: Dict[str, BuddyAlert] = {}
        self.pairing_codes: Dict[str, str] = {}  # code -> pair_id

    def create_pairing_code(self, user_id: str) -> str:
        """Create a pairing code for a user."""
        code = f"BP{secrets.token_hex(4).upper()}"
        self.pairing_codes[code] = user_id
        return code

    def pair_buddy(self, user_id: str, buddy_user_id: str, pairing_code: str) -> BuddyPair:
        """Pair two users as buddies using a pairing code."""
        # Validate pairing code belongs to the buddy
        if pairing_code not in self.pairing_codes:
            raise ValueError("Invalid pairing code")

        if self.pairing_codes[pairing_code] != buddy_user_id:
            raise ValueError("Pairing code doesn't belong to specified buddy")

        pair_id = f"pair_{uuid.uuid4().hex[:12]}"
        pair = BuddyPair(
            id=pair_id,
            user_id=user_id,
            buddy_user_id=buddy_user_id,
            pairing_code=pairing_code,
        )
        self.pairs[pair_id] = pair

        # Create reverse pairing too
        reverse_pair_id = f"pair_{uuid.uuid4().hex[:12]}"
        reverse_pair = BuddyPair(
            id=reverse_pair_id,
            user_id=buddy_user_id,
            buddy_user_id=user_id,
            pairing_code=pairing_code,
        )
        self.pairs[reverse_pair_id] = reverse_pair

        return pair

    def get_pairs_for_user(self, user_id: str) -> list[BuddyPair]:
        """Get all active buddy pairs for a user."""
        return [p for p in self.pairs.values() if p.user_id == user_id and p.active]

    def unpair(self, user_id: str, buddy_user_id: str) -> bool:
        """Remove a buddy pairing."""
        for pair in self.pairs.values():
            if pair.user_id == user_id and pair.buddy_user_id == buddy_user_id:
                pair.active = False
            if pair.user_id == buddy_user_id and pair.buddy_user_id == user_id:
                pair.active = False
        return True

    def create_alert(
        self,
        buddy_pair_id: str,
        alert_type: str,
        transaction_reference: str,
        amount: float,
        masked_summary: str,
        risk_level: str,
    ) -> BuddyAlert:
        """Create a buddy alert."""
        alert_id = f"alert_{uuid.uuid4().hex[:12]}"
        alert = BuddyAlert(
            id=alert_id,
            buddy_pair_id=buddy_pair_id,
            alert_type=alert_type,
            transaction_reference=transaction_reference,
            amount=amount,
            masked_summary=masked_summary,
            risk_level=risk_level,
            status="pending",
        )
        self.alerts[alert_id] = alert
        return alert

    def get_pending_alerts_for_buddy(self, buddy_user_id: str) -> list[BuddyAlert]:
        """Get pending alerts for a buddy to respond to."""
        pairs = self.get_pairs_for_user(buddy_user_id)
        pair_ids = {p.id for p in pairs}
        return [a for a in self.alerts.values()
                if a.buddy_pair_id in pair_ids and a.status == "pending"]

    def respond_to_alert(
        self,
        alert_id: str,
        buddy_user_id: str,
        reply: str,  # 'Looks fine' or 'Stop, don\'t pay'
    ) -> BuddyAlert:
        """Allow a buddy to respond to an alert."""
        alert = self.alerts.get(alert_id)
        if not alert:
            raise ValueError("Alert not found")

        # Verify buddy is authorized
        pair = next((p for p in self.pairs.values()
                     if p.id == alert.buddy_pair_id and p.buddy_user_id == buddy_user_id), None)
        if not pair:
            raise ValueError("Not authorized to respond to this alert")

        if alert.status != "pending":
            raise ValueError("Alert already responded to")

        if reply not in ("Looks fine", "Stop, don't pay"):
            raise ValueError("Invalid reply")

        alert.status = "approved" if reply == "Looks fine" else "rejected"
        alert.buddy_reply = reply
        alert.replied_at = datetime.now(timezone.utc).isoformat()

        return alert

    def should_trigger_alert(
        self,
        amount: float,
        risk_level: str,
        user_daily_limit: float,
        user_red_threshold_amount: float,
    ) -> Optional[str]:
        """Determine if a buddy alert should be triggered.

        Returns alert_type or None.
        """
        if risk_level == "RED":
            return "red_check"
        if amount > user_red_threshold_amount:
            return "amount_limit"
        if amount > user_daily_limit * 0.8:
            return "amount_limit"
        return None


# Global instance
buddy_guard = BuddyGuardManager()
