"""Sandbox routers — Phase 1 implementation.

Endpoints:
  /api/sandbox/register
  /api/sandbox/pin/set
  /api/sandbox/pay
  /api/sandbox/request (merchant collect)
  /api/sandbox/balance
  /api/sandbox/transactions
  /api/sandbox/messages
  /api/sandbox/reset
  /api/sandbox/scenarios/{name}
"""

import uuid
import hashlib
from datetime import datetime, timezone, timedelta
from decimal import Decimal
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import SessionLocal
from app.db.models import (
    User, SandboxAccount, SandboxTransaction, LedgerEntry, Event,
    NotificationSetting,
)
from app.config import settings
from app.auth.service import create_event
from app.sandbox.service import (
    generate_reference, get_or_create_sandbox_account,
    process_sandbox_payment, format_inr,
)

router = APIRouter(tags=["sandbox"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def _require_sandbox_enabled():
    if not settings.sandbox_enabled:
        raise HTTPException(status_code=403, detail="sandbox disabled")


# ----------------------------------------------------------- Register demo user
@router.post("/register")
def sandbox_register(body: dict, db: Session = Depends(get_db)):
    """Register a demo sandbox user with virtual UPI ID."""
    _require_sandbox_enabled()
    display_name = body.get("display_name", "Demo User")
    upi_id = body.get("upi_id", "")

    if not upi_id:
        # Generate virtual UPI ID
        upi_id = f"user{uuid.uuid4().hex[:8]}@payproof-demo"

    if not upi_id.endswith("@payproof-demo"):
        raise HTTPException(
            status_code=400,
            detail="Only virtual UPI IDs (name@payproof-demo) allowed in sandbox",
        )

    user = db.query(User).filter(User.phone == upi_id).first()
    if not user:
        user = User(
            phone=upi_id,
            phone_hash=hashlib.sha256(upi_id.encode()).hexdigest(),
            phone_encrypted=upi_id,
            display_name=display_name,
            is_verified=True,
        )
        db.add(user)
        db.flush()

    account = get_or_create_sandbox_account(
        db, user.id, upi_id, f"XXXX{upi_id[-4:]}"
    )

    create_event(db, user.id, "sandbox_registered", "INFO",
                 "Demo user registered", data={"upi_id": upi_id})
    db.commit()

    return {
        "status": "registered",
        "upi_id": upi_id,
        "display_name": display_name,
        "balance": format_inr(account.balance),
        "demo": True,
    }


# ----------------------------------------------------------- Set PIN
@router.post("/pin/set")
def sandbox_pin_set(body: dict, db: Session = Depends(get_db)):
    """Set sandbox app PIN."""
    upi_id = body.get("upi_id", "")
    pin = body.get("pin", "")
    if not upi_id or not pin:
        raise HTTPException(status_code=400, detail="upi_id and pin required")

    user = db.query(User).filter(User.phone == upi_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="user not found")

    import argon2, secrets
    hasher = argon2.PasswordHasher(
        time_cost=settings.argon2_time_cost,
        memory_cost=settings.argon2_memory_cost,
        parallelism=settings.argon2_parallelism,
    )
    salt = secrets.token_hex(16)
    user.pin_hash = hasher.hash(pin + settings.pepper)
    user.pin_salt = salt
    db.commit()

    return {"status": "pin_set", "upi_id": upi_id}


# ----------------------------------------------------------- Pay
@router.post("/pay")
def sandbox_pay(body: dict, db: Session = Depends(get_db)):
    """Process a sandbox payment with double-entry ledger."""
    _require_sandbox_enabled()

    sender_upi = body.get("sender_upi", "")
    receiver_upi = body.get("receiver_upi", "")
    amount = body.get("amount", 0)
    note = body.get("note", "")
    idempotency_key = body.get("idempotency_key", None)
    verdict = body.get("verdict", "GREEN")
    risk_score = body.get("risk_score", None)

    if not sender_upi or not receiver_upi or not amount:
        raise HTTPException(status_code=400, detail="sender_upi, receiver_upi, amount required")

    amount_decimal = Decimal(str(amount))

    sender_account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == sender_upi)
        .first()
    )
    receiver_account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == receiver_upi)
        .first()
    )
    if not sender_account:
        raise HTTPException(status_code=404, detail="sender account not found")
    if not receiver_account:
        raise HTTPException(status_code=404, detail="receiver account not found")

    txn = process_sandbox_payment(
        db, sender_account, receiver_account, amount_decimal,
        note, idempotency_key, verdict, risk_score,
    )

    # Create events for both parties (outbox pattern)
    sender_user = db.query(User).filter(User.id == (
        db.query(SandboxAccount).filter(SandboxAccount.id == sender_account.id).first().user_id
    )).first() if sender_account else None
    receiver_user = db.query(User).filter(User.id == (
        db.query(SandboxAccount).filter(SandboxAccount.id == receiver_account.id).first().user_id
    )).first() if receiver_account else None

    if sender_user:
        create_event(db, sender_user.id, "payment_sent", "INFO",
                     "Payment sent", data={
                         "reference": txn.reference,
                         "amount": str(amount),
                         "to": receiver_upi,
                         "verdict": verdict,
                     })
    if receiver_user:
        create_event(db, receiver_user.id, "payment_received", "INFO",
                     "Payment received", data={
                         "reference": txn.reference,
                         "amount": str(amount),
                         "from": sender_upi,
                         "verdict": verdict,
                     })
    db.commit()

    # Generate demo messages for both parties
    sender_msg = (
        f"DEMO BANK: Rs {format_inr(amount)} debited from a/c {sender_account.masked_account} "
        f"on {datetime.now().strftime('%d-%b-%y %H:%M')} to {receiver_upi}. "
        f"Ref {txn.reference}. Bal Rs {format_inr(sender_account.balance)}. "
        f"[DEMO - NO REAL MONEY]"
    )
    receiver_msg = (
        f"DEMO BANK: Rs {format_inr(amount)} credited to a/c {receiver_account.masked_account} "
        f"on {datetime.now().strftime('%d-%b-%y %H:%M')} from {sender_upi}. "
        f"Ref {txn.reference}. Bal Rs {format_inr(receiver_account.balance)}. "
        f"[DEMO - NO REAL MONEY]"
    )

    return {
        "status": "success",
        "reference": txn.reference,
        "amount": format_inr(amount),
        "sender_balance": format_inr(sender_account.balance),
        "receiver_balance": format_inr(receiver_account.balance),
        "verdict": verdict,
        "sender_message": sender_msg,
        "receiver_message": receiver_msg,
        "demo": True,
    }


# ----------------------------------------------------------- Merchant collect (request)
@router.post("/request")
def sandbox_request(body: dict, db: Session = Depends(get_db)):
    """Merchant-initiated collect request (no P2P collect)."""
    _require_sandbox_enabled()
    merchant_upi = body.get("merchant_upi", "")
    customer_upi = body.get("customer_upi", "")
    amount = body.get("amount", 0)
    note = body.get("note", "")

    if not merchant_upi or not customer_upi or not amount:
        raise HTTPException(status_code=400, detail="merchant_upi, customer_upi, amount required")

    # Merchant-only collect — reject P2P collect
    merchant_account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == merchant_upi)
        .first()
    )
    if not merchant_account:
        raise HTTPException(status_code=404, detail="merchant not found")

    # Create a pending collect event
    merchant_user = db.query(User).filter(User.phone == merchant_upi).first()
    if merchant_user:
        create_event(db, merchant_user.id, "collect_requested", "INFO",
                     "Collect request sent", {
                         "to": customer_upi,
                         "amount": str(amount),
                         "note": note,
                     })
    db.commit()

    return {
        "status": "collect_sent",
        "reference": f"SBX{uuid.uuid4().hex[:10].upper()}",
        "amount": format_inr(Decimal(str(amount))),
        "from": merchant_upi,
        "to": customer_upi,
        "demo": True,
    }


# ----------------------------------------------------------- Balance
@router.get("/balance")
def sandbox_balance(upi_id: str = Query(...), db: Session = Depends(get_db)):
    """Get sandbox account balance."""
    account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == upi_id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="account not found")
    return {
        "upi_id": upi_id,
        "balance": format_inr(account.balance),
        "masked_account": account.masked_account,
        "demo": True,
    }


# ----------------------------------------------------------- Transactions
@router.get("/transactions")
def sandbox_transactions(upi_id: str = Query(...), db: Session = Depends(get_db)):
    """Get transaction history for a sandbox account."""
    account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == upi_id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="account not found")

    txns = (
        db.query(SandboxTransaction)
        .filter(
            (SandboxTransaction.sender_id == account.id) |
            (SandboxTransaction.receiver_id == account.id)
        )
        .order_by(SandboxTransaction.created_at.desc())
        .all()
    )

    return {
        "upi_id": upi_id,
        "transactions": [
            {
                "reference": t.reference,
                "amount": format_inr(t.amount),
                "status": t.status,
                "verdict": t.verdict,
                "note": t.note,
                "created_at": t.created_at.isoformat() if t.created_at else None,
                "direction": "debit" if t.sender_id == account.id else "credit",
            }
            for t in txns
        ],
        "demo": True,
    }


# ----------------------------------------------------------- Messages
@router.get("/messages")
def sandbox_messages(upi_id: str = Query(...), db: Session = Depends(get_db)):
    """Get demo messages (bank SMS style) for a sandbox user."""
    account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.upi_id == upi_id)
        .first()
    )
    if not account:
        raise HTTPException(status_code=404, detail="account not found")

    user = db.query(User).filter(User.id == account.user_id).first()
    if not user:
        return {"messages": [], "demo": True}

    events = (
        db.query(Event)
        .filter(Event.user_id == user.id)
        .order_by(Event.created_at.desc())
        .all()
    )

    return {
        "upi_id": upi_id,
        "messages": [
            {
                "event_id": e.event_id,
                "type": e.event_type,
                "title": e.title,
                "message": e.message,
                "level": e.level,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in events
        ],
        "demo": True,
    }


# ----------------------------------------------------------- Reset demo data
@router.post("/reset")
def sandbox_reset(db: Session = Depends(get_db)):
    """Reset all sandbox data (demo only)."""
    _require_sandbox_enabled()
    db.query(LedgerEntry).delete()
    db.query(SandboxTransaction).delete()
    db.query(SandboxAccount).delete()
    db.query(Event).delete()
    db.query(NotificationSetting).delete()
    db.query(User).delete()
    db.commit()
    return {"status": "demo_data_reset", "demo": True}


# ----------------------------------------------------------- Scenarios
@router.get("/scenarios/{name}")
def sandbox_scenarios(name: str, db: Session = Depends(get_db)):
    """Get predefined scam simulator scenarios."""
    scenarios = {
        "phishing_link": {
            "name": "Phishing Link",
            "description": "Fake KYC update link mimicking bank",
            "expected_verdict": "RED",
        },
        "swapped_qr": {
            "name": "Swapped Shop QR",
            "description": "Merchant QR replaced with attacker's UPI",
            "expected_verdict": "RED",
        },
        "pay_to_receive": {
            "name": "Pay to Receive Refund Scam",
            "description": "User told to pay to 'receive' a refund",
            "expected_verdict": "RED",
        },
        "fake_screenshot": {
            "name": "Fake Payment Screenshot",
            "description": "Edited screenshot claims payment received",
            "expected_verdict": "YELLOW",
        },
        "mule_burst": {
            "name": "Mule-like Burst",
            "description": "Multiple new payers sending round amounts",
            "expected_verdict": "YELLOW",
        },
        "send_it_back": {
            "name": "Send It Back Scam",
            "description": 'Wrong transfer, asks to "send it back"',
            "expected_verdict": "YELLOW",
        },
    }
    scenario = scenarios.get(name)
    if not scenario:
        raise HTTPException(status_code=404, detail="scenario not found")
    scenario["demo"] = True
    return scenario
