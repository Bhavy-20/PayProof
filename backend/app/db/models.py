"""SQLAlchemy database models for PayProof."""

from sqlalchemy import (
    Column, Integer, String, Float, Boolean, DateTime, Text,
    ForeignKey, UniqueConstraint, Index
)
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func

from app.db.session import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String(20), unique=True, index=True, nullable=False)
    phone_hash = Column(String(128), unique=True, index=True, nullable=False)
    phone_encrypted = Column(Text, nullable=False)
    display_name = Column(String(100), nullable=True)
    pin_hash = Column(String(255), nullable=True)
    pin_salt = Column(String(128), nullable=True)
    biometric_enabled = Column(Boolean, default=False)
    is_verified = Column(Boolean, default=False)
    device_bound = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    sandbox_accounts = relationship("SandboxAccount", back_populates="user")
    events = relationship("Event", back_populates="user")
    notification_settings = relationship("NotificationSetting", back_populates="user", uselist=False)
    devices = relationship("Device", back_populates="user")
    buddies = relationship("BuddyPair", foreign_keys="BuddyPair.user_id", back_populates="user")


class Device(Base):
    __tablename__ = "devices"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    device_id = Column(String(128), unique=True, index=True, nullable=False)
    public_key = Column(Text, nullable=True)
    integrity_verified = Column(Boolean, default=False)
    last_seen_at = Column(DateTime(timezone=True), nullable=True)
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="devices")


class SandboxAccount(Base):
    __tablename__ = "sandbox_accounts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    upi_id = Column(String(100), unique=True, index=True, nullable=False)
    masked_account = Column(String(20), nullable=False)
    balance = Column(Float, default=0.0, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", back_populates="sandbox_accounts")
    outgoing_transactions = relationship("SandboxTransaction", foreign_keys="SandboxTransaction.sender_id", back_populates="sender")
    incoming_transactions = relationship("SandboxTransaction", foreign_keys="SandboxTransaction.receiver_id", back_populates="receiver")


class SandboxTransaction(Base):
    __tablename__ = "sandbox_transactions"

    id = Column(Integer, primary_key=True, index=True)
    sender_id = Column(Integer, ForeignKey("sandbox_accounts.id", ondelete="CASCADE"), nullable=True)
    receiver_id = Column(Integer, ForeignKey("sandbox_accounts.id", ondelete="CASCADE"), nullable=True)
    reference = Column(String(50), unique=True, index=True, nullable=False)
    amount = Column(Float, nullable=False)
    currency = Column(String(3), default="INR", nullable=False)
    status = Column(String(20), default="initiated", nullable=False)  # initiated, pending, success, failed, reversed
    idempotency_key = Column(String(128), unique=True, index=True, nullable=True)
    note = Column(Text, nullable=True)
    verdict = Column(String(20), nullable=True)  # GREEN, YELLOW, RED
    risk_score = Column(Float, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    sender = relationship("SandboxAccount", foreign_keys=[sender_id], back_populates="outgoing_transactions")
    receiver = relationship("SandboxAccount", foreign_keys=[receiver_id], back_populates="incoming_transactions")


class LedgerEntry(Base):
    __tablename__ = "ledger_entries"

    id = Column(Integer, primary_key=True, index=True)
    transaction_id = Column(Integer, ForeignKey("sandbox_transactions.id", ondelete="CASCADE"), nullable=False)
    account_id = Column(Integer, ForeignKey("sandbox_accounts.id", ondelete="CASCADE"), nullable=False)
    amount = Column(Float, nullable=False)
    entry_type = Column(String(20), nullable=False)  # debit, credit
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    event_id = Column(String(128), unique=True, index=True, nullable=False)  # deterministic, unique
    event_type = Column(String(50), nullable=False)
    level = Column(String(20), nullable=False)  # INFO, WARNING, ALERT
    title = Column(String(200), nullable=True)
    message = Column(Text, nullable=True)
    data = Column(Text, nullable=True)  # JSON string
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    read_at = Column(DateTime(timezone=True), nullable=True)

    user = relationship("User", back_populates="events")


class NotificationSetting(Base):
    __tablename__ = "notification_settings"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), unique=True, nullable=False)
    credit_messages = Column(Boolean, default=True)
    warnings = Column(Boolean, default=True)
    voice = Column(Boolean, default=True)
    quiet_hours_start = Column(String(5), nullable=True)  # HH:MM
    quiet_hours_end = Column(String(5), nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="notification_settings")


class BuddyPair(Base):
    __tablename__ = "buddy_pairs"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    buddy_user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pairing_code = Column(String(50), unique=True, index=True, nullable=False)
    active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    user = relationship("User", foreign_keys=[user_id], back_populates="buddies")


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id = Column(Integer, primary_key=True, index=True)
    action = Column(String(100), nullable=False)
    actor_user_id = Column(Integer, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    previous_hash = Column(String(128), nullable=True)
    current_hash = Column(String(128), nullable=True)
    payload = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ReputationReport(Base):
    __tablename__ = "reputation_reports"

    id = Column(Integer, primary_key=True, index=True)
    target_type = Column(String(20), nullable=False)  # vpa, domain, phone
    target_hash = Column(String(128), index=True, nullable=False)
    category = Column(String(50), nullable=False)
    reporter_hash = Column(String(128), nullable=False)
    count = Column(Integer, default=1)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    __table_args__ = (
        UniqueConstraint("target_hash", "reporter_hash", name="uq_reputation_target_reporter"),
    )
