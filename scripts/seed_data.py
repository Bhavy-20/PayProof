#!/usr/bin/env python3
"""Seed demo data for PayProof sandbox."""

import os
import sys
import uuid

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.session import SessionLocal, engine, Base
from app.db.models import User, SandboxAccount, Event, NotificationSetting
from app.config import settings


def main():
    print("Seeding PayProof demo data...")

    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    # Create three demo users
    users_data = [
        {"display_name": "Asha Demo", "upi_id": "asha@payproof-demo", "balance": 10000.00},
        {"display_name": "Rahul Demo", "upi_id": "rahul@payproof-demo", "balance": 5000.00},
        {"display_name": "Merchant Store", "upi_id": "merchant@payproof-demo", "balance": 25000.00},
    ]

    for udata in users_data:
        user = User(
            phone=udata["upi_id"],
            phone_hash=f"hash_{udata['upi_id']}",
            phone_encrypted=udata["upi_id"],
            display_name=udata["display_name"],
            is_verified=True,
            device_bound=True,
        )
        db.add(user)
        db.flush()

        account = SandboxAccount(
            user_id=user.id,
            upi_id=udata["upi_id"],
            masked_account=f"XXXX{udata['upi_id'][-4:]}",
            balance=udata["balance"],
        )
        db.add(account)

        # Notification settings
        notif = NotificationSetting(
            user_id=user.id,
            credit_messages=True,
            warnings=True,
            voice=False,
        )
        db.add(notif)

        # Welcome event
        event = Event(
            user_id=user.id,
            event_id=f"evt_{uuid.uuid4().hex[:16]}",
            event_type="account_created",
            level="INFO",
            title="Account Created",
            message=f"Welcome {udata['display_name']} to PayProof sandbox",
            data='{"demo": true}',
        )
        db.add(event)

    db.commit()
    db.close()

    print("Demo data seeded successfully!")
    print("Users:")
    for udata in users_data:
        print(f"  {udata['display_name']}: {udata['upi_id']} - Rs. {udata['balance']:,.2f}")


if __name__ == "__main__":
    main()
