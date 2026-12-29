"""Auth service: OTP request/verify, PIN, device binding."""

import secrets
import hmac
import hashlib
from datetime import datetime, timedelta, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.db.models import User, Device, Event, NotificationSetting
from app.config import settings


def generate_otp() -> str:
    """Generate a 6-digit OTP from CSPRNG."""
    return f"{secrets.randbelow(1_000_000):06d}"


def hash_otp(otp: str, salt: str) -> str:
    """HMAC hash of OTP (never store plaintext OTP)."""
    return hmac.new(salt.encode(), otp.encode(), hashlib.sha256).hexdigest()


def verify_otp(otp: str, stored_hash: str, salt: str) -> bool:
    """Constant-time OTP verification."""
    expected = hash_otp(otp, salt)
    return hmac.compare_digest(stored_hash, expected)


def generate_salt() -> str:
    return secrets.token_hex(16)


def create_event(
    db: Session,
    user_id: int,
    event_type: str,
    level: str,
    title: Optional[str] = None,
    message: Optional[str] = None,
    data: Optional[dict] = None,
) -> Event:
    """Create a deterministic event with unique event_id (outbox pattern)."""
    import json

    deterministic_input = f"{event_type}:{user_id}:{datetime.now(timezone.utc).isoformat()}"
    event_id = hashlib.sha256(deterministic_input.encode()).hexdigest()[:32]

    event = Event(
        user_id=user_id,
        event_id=event_id,
        event_type=event_type,
        level=level,
        title=title,
        message=message,
        data=json.dumps(data) if data else None,
    )
    db.add(event)
    db.flush()
    return event
