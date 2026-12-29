"""Sandbox payment service — double-entry ledger, idempotency, demo messages."""

import hashlib
import json
import uuid
from decimal import Decimal
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.orm import Session

from app.db.models import (
    SandboxAccount,
    SandboxTransaction,
    LedgerEntry,
    Event,
    User,
)
from app.config import settings


def generate_reference() -> str:
    """Generate SBX-prefixed sandbox reference."""
    return f"SBX{uuid.uuid4().hex[:10].upper()}"


def get_or_create_sandbox_account(
    db: Session,
    user_id: int,
    upi_id: str,
    masked_account: str,
) -> SandboxAccount:
    account = (
        db.query(SandboxAccount)
        .filter(SandboxAccount.user_id == user_id)
        .first()
    )
    if not account:
        account = SandboxAccount(
            user_id=user_id,
            upi_id=upi_id,
            masked_account=masked_account,
            balance=settings.sandbox_initial_balance,
        )
        db.add(account)
        db.flush()
    return account


def process_sandbox_payment(
    db: Session,
    sender_account: SandboxAccount,
    receiver_account: SandboxAccount,
    amount: Decimal,
    note: Optional[str],
    idempotency_key: Optional[str],
    verdict: str = "GREEN",
    risk_score: Optional[float] = None,
) -> SandboxTransaction:
    """Process a sandbox payment in ONE ACID transaction with double-entry ledger."""
    # Idempotency check
    if idempotency_key:
        existing = (
            db.query(SandboxTransaction)
            .filter(SandboxTransaction.idempotency_key == idempotency_key)
            .first()
        )
        if existing:
            return existing

    # Limits
    if amount > Decimal(str(settings.sandbox_per_txn_limit)):
        raise ValueError("Amount exceeds per-transaction limit")

    # Balance check
    if sender_account.balance < float(amount):
        raise ValueError("Insufficient balance")

    reference = generate_reference()
    txn = SandboxTransaction(
        sender_id=sender_account.id,
        receiver_id=receiver_account.id,
        reference=reference,
        amount=float(amount),
        status="pending",
        idempotency_key=idempotency_key,
        note=note,
        verdict=verdict,
        risk_score=risk_score,
    )
    db.add(txn)
    db.flush()

    # Double-entry ledger: sender debit, receiver credit, sum = 0
    debit = LedgerEntry(
        transaction_id=txn.id,
        account_id=sender_account.id,
        amount=-float(amount),
        entry_type="debit",
    )
    credit = LedgerEntry(
        transaction_id=txn.id,
        account_id=receiver_account.id,
        amount=float(amount),
        entry_type="credit",
    )
    db.add(debit)
    db.add(credit)

    # Update balances
    sender_account.balance -= float(amount)
    receiver_account.balance += float(amount)

    txn.status = "success"
    db.flush()
    return txn


def format_inr(amount: float) -> str:
    """Format amount in Indian rupee grouping: 12,34,567.00."""
    s = f"{amount:,.2f}"
    return s
