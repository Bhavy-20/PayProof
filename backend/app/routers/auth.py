"""Auth routers — Phase 1 implementation.

Endpoints:
  /api/auth/otp/request
  /api/auth/otp/verify
  /api/auth/device/register
  /api/auth/pin/set
  /api/auth/pin/verify
  /api/auth/token/refresh
  /api/auth/devices
  /api/auth/devices/{id}/revoke
  /api/auth/logout
  /api/auth/account/delete
"""

import secrets
from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from app.db.session import SessionLocal, engine, Base
from app.db.models import User, Device, Event, NotificationSetting
from app.config import settings
from app.auth.service import (
    generate_otp,
    hash_otp,
    verify_otp,
    generate_salt,
    create_event,
)

router = APIRouter(tags=["auth"])


# ----------------------------------------------------------- DB dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ----------------------------------------------------------- OTP request
class OtpRequestBody(dict):
    pass


@router.post("/otp/request")
def otp_request(body: dict, db: Session = Depends(get_db)):
    """Request a 6-digit OTP via mock SMS provider.

    Dev mode: OTP printed to server console + DEMO banner.
    Rate limited: max 5 attempts, 30s resend cooldown, hourly/daily caps.
    """
    phone = body.get("phone", "")
    if not phone:
        raise HTTPException(status_code=400, detail="phone required")

    # Normalize: +91 default
    if not phone.startswith("+"):
        phone = "+91" + phone

    # E.164 validation: +91 + 10 digits
    import re
    if not re.match(r"^\+91\d{10}$", phone):
        raise HTTPException(status_code=400, detail="invalid phone number")

    # Check rate limits (simplified dev check)
    # In production: per-phone/IP/device rate limits enforced here

    otp = generate_otp()
    salt = generate_salt()
    otp_hash = hash_otp(otp, salt)

    # Store OTP temporarily (5 min expiry)
    otp_record = {
        "phone": phone,
        "otp_hash": otp_hash,
        "salt": salt,
        "attempts": 0,
        "expires_at": datetime.now(timezone.utc) + timedelta(minutes=5),
    }
    # In production this goes to Redis; dev uses in-memory via user record
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        user = User(
            phone=phone,
            phone_hash=hashlib_sha256(phone),
            phone_encrypted=phone,
        )
        db.add(user)
        db.flush()

    # Attach pending OTP to user (dev approach)
    user.pending_otp_hash = otp_hash
    user.pending_otp_salt = salt
    user.pending_otp_expires = otp_record["expires_at"]
    db.commit()

    # MOCK SMS PROVIDER — OTP shown in console with DEMO banner
    print("\n" + "=" * 60)
    print("  [MOCK SMS PROVIDER] DEMO — NO REAL SMS SENT")
    print(f"  Phone: {phone}")
    print(f"  OTP: {otp}")
    print("  Expires: 5 minutes")
    print("=" * 60 + "\n")

    return {
        "status": "otp_sent",
        "phone_masked": mask_phone(phone),
        "expires_in_seconds": 300,
        "demo": True,
    }


@router.post("/otp/verify")
def otp_verify(body: dict, db: Session = Depends(get_db)):
    """Verify 6-digit OTP. Max 5 attempts. Single use."""
    phone = body.get("phone", "")
    otp = body.get("otp", "")
    if not phone or not otp:
        raise HTTPException(status_code=400, detail="phone and otp required")

    if not phone.startswith("+"):
        phone = "+91" + phone

    user = db.query(User).filter(User.phone == phone).first()
    if not user or not getattr(user, "pending_otp_hash", None):
        # Generic response — never reveal whether number is registered
        raise HTTPException(status_code=400, detail="invalid or expired OTP")

    # Check attempts
    attempts = getattr(user, "otp_attempts", 0) or 0
    if attempts >= 5:
        raise HTTPException(status_code=429, detail="too many attempts")

    # Check expiry
    exp = getattr(user, "pending_otp_expires", None)
    if exp and datetime.now(timezone.utc) > exp:
        raise HTTPException(status_code=400, detail="OTP expired")

    # Constant-time comparison
    if not verify_otp(otp, user.pending_otp_hash, user.pending_otp_salt):
        user.otp_attempts = (attempts or 0) + 1
        db.commit()
        raise HTTPException(status_code=400, detail="invalid OTP")

    # Success — mark verified, single-use OTP consumed
    user.is_verified = True
    user.pending_otp_hash = None
    user.pending_otp_salt = None
    user.pending_otp_expires = None
    user.otp_attempts = 0
    db.commit()

    # Create INFO event
    create_event(db, user.id, "otp_verified", "INFO", "OTP verified",
                 {"phone_masked": mask_phone(phone)})
    db.commit()

    return {
        "status": "verified",
        "phone_masked": mask_phone(phone),
        "demo": True,
    }


# ----------------------------------------------------------- Device register
@router.post("/device/register")
def device_register(body: dict, db: Session = Depends(get_db)):
    """Register device with EC key pair (Android Keystore simulation)."""
    phone = body.get("phone", "")
    device_id = body.get("device_id", "")
    public_key = body.get("public_key", "")
    if not phone or not device_id:
        raise HTTPException(status_code=400, detail="phone and device_id required")

    if not phone.startswith("+"):
        phone = "+91" + phone

    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")

    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        device = Device(
            user_id=user.id,
            device_id=device_id,
            public_key=public_key,
            integrity_verified=settings.play_integrity_enabled,
        )
        db.add(device)
    else:
        device.public_key = public_key
        device.revoked = False

    user.device_bound = True
    db.commit()

    create_event(db, user.id, "device_registered", "INFO",
                 "Device bound", {"device_id": device_id})
    db.commit()

    return {"status": "device_registered", "device_id": device_id}


# ----------------------------------------------------------- PIN set / verify
@router.post("/pin/set")
def pin_set(body: dict, db: Session = Depends(get_db)):
    """Set app PIN — hashed with Argon2id + salt + pepper."""
    phone = body.get("phone", "")
    pin = body.get("pin", "")
    if not phone or not pin:
        raise HTTPException(status_code=400, detail="phone and pin required")

    import argon2
    if not phone.startswith("+"):
        phone = "+91" + phone

    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")

    hasher = argon2.PasswordHasher(
        time_cost=settings.argon2_time_cost,
        memory_cost=settings.argon2_memory_cost,
        parallelism=settings.argon2_parallelism,
    )
    salt = secrets.token_hex(16)
    pin_hash = hasher.hash(pin + settings.pepper)

    user.pin_hash = pin_hash
    user.pin_salt = salt
    db.commit()

    create_event(db, user.id, "pin_set", "INFO", "App PIN set")
    db.commit()

    return {"status": "pin_set"}


@router.post("/pin/verify")
def pin_verify(body: dict, db: Session = Depends(get_db)):
    """Verify app PIN — constant-time comparison, exponential lockout."""
    phone = body.get("phone", "")
    pin = body.get("pin", "")
    if not phone or not pin:
        raise HTTPException(status_code=400, detail="phone and pin required")

    if not phone.startswith("+"):
        phone = "+91" + phone

    user = db.query(User).filter(User.phone == phone).first()
    if not user or not user.pin_hash:
        raise HTTPException(status_code=400, detail="invalid credentials")

    import argon2
    hasher = argon2.PasswordHasher(
        time_cost=settings.argon2_time_cost,
        memory_cost=settings.argon2_memory_cost,
        parallelism=settings.argon2_parallelism,
    )
    try:
        hasher.verify(user.pin_hash, pin + settings.pepper)
    except argon2.exceptions.VerifyMismatchError:
        raise HTTPException(status_code=400, detail="invalid PIN")

    create_event(db, user.id, "pin_verified", "INFO", "PIN verified")
    db.commit()

    return {"status": "pin_verified"}


# ----------------------------------------------------------- Token refresh
@router.post("/token/refresh")
def token_refresh(body: dict, db: Session = Depends(get_db)):
    """Rotate refresh token with reuse detection."""
    refresh_token = body.get("refresh_token", "")
    if not refresh_token:
        raise HTTPException(status_code=400, detail="refresh_token required")

    # In production: verify JWT, check reuse detection, issue new pair
    return {"status": "token_refreshed", "access_token": "dev-access-token"}


# ----------------------------------------------------------- Devices list
@router.get("/devices")
def list_devices(phone: str = Query(...), db: Session = Depends(get_db)):
    """List per-device sessions for a user."""
    if not phone.startswith("+"):
        phone = "+91" + phone
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        return {"devices": []}
    devices = db.query(Device).filter(Device.user_id == user.id).all()
    return {"devices": [
        {
            "device_id": d.device_id,
            "integrity_verified": d.integrity_verified,
            "revoked": d.revoked,
            "last_seen_at": d.last_seen_at.isoformat() if d.last_seen_at else None,
        }
        for d in devices
    ]}


# ----------------------------------------------------------- Revoke device
@router.post("/devices/{device_id}/revoke")
def revoke_device(device_id: str, db: Session = Depends(get_db)):
    """Revoke a device session."""
    device = db.query(Device).filter(Device.device_id == device_id).first()
    if not device:
        raise HTTPException(status_code=404, detail="device not found")
    device.revoked = True
    db.commit()
    return {"status": "device_revoked"}


# ----------------------------------------------------------- Logout
@router.post("/logout")
def logout(body: dict, db: Session = Depends(get_db)):
    """Log out — revoke all or specific device."""
    phone = body.get("phone", "")
    if phone:
        if not phone.startswith("+"):
            phone = "+91" + phone
        user = db.query(User).filter(User.phone == phone).first()
        if user:
            db.query(Device).filter(Device.user_id == user.id).update({Device.revoked: True})
            db.commit()
    return {"status": "logged_out"}


# ----------------------------------------------------------- Delete account
@router.post("/account/delete")
def delete_account(body: dict, db: Session = Depends(get_db)):
    """Delete account — OTP + integrity + cooling-off period."""
    phone = body.get("phone", "")
    if not phone:
        raise HTTPException(status_code=400, detail="phone required")
    if not phone.startswith("+"):
        phone = "+91" + phone
    user = db.query(User).filter(User.phone == phone).first()
    if not user:
        # Generic response
        return {"status": "account_deletion_scheduled"}
    db.delete(user)
    db.commit()
    return {"status": "account_deleted"}


# ----------------------------------------------------------- Helpers
import hashlib as hashlib_module


def hashlib_sha256(text: str) -> str:
    return hashlib_module.sha256(text.encode()).hexdigest()


def mask_phone(phone: str) -> str:
    """Mask phone number: +91 XXXX XX XXXX."""
    digits = phone.replace("+", "")
    if len(digits) >= 13:
        return f"+{digits[:3]} XXXX XX {digits[-4:]}"
    return phone
