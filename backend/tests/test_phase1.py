"""Phase 1 backend verification test script."""

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_phase1_flow():
    # 1. Register sender and receiver
    r1 = client.post("/api/sandbox/register", json={"display_name": "Asha", "upi_id": "asha@payproof-demo"})
    assert r1.status_code == 200
    r2 = client.post("/api/sandbox/register", json={"display_name": "Rahul", "upi_id": "rahul@payproof-demo"})
    assert r2.status_code == 200

    # 2. Check balance
    b1 = client.get("/api/sandbox/balance?upi_id=asha@payproof-demo")
    assert b1.status_code == 200
    assert "10,000.00" in b1.json()["balance"]

    # 3. Process payment
    pay = client.post("/api/sandbox/pay", json={
        "sender_upi": "asha@payproof-demo",
        "receiver_upi": "rahul@payproof-demo",
        "amount": 500.00,
        "note": "Dinner",
        "idempotency_key": "idem-test-123"
    })
    assert pay.status_code == 200
    data = pay.json()
    assert "SBX" in data["reference"]
    assert "9,500.00" in data["sender_balance"]
    assert "10,500.00" in data["receiver_balance"]
    assert "DEMO BANK" in data["sender_message"]
    assert "DEMO BANK" in data["receiver_message"]

    # 4. Check idempotency
    pay_idem = client.post("/api/sandbox/pay", json={
        "sender_upi": "asha@payproof-demo",
        "receiver_upi": "rahul@payproof-demo",
        "amount": 500.00,
        "note": "Dinner",
        "idempotency_key": "idem-test-123"
    })
    assert pay_idem.status_code == 200
    assert pay_idem.json()["reference"] == data["reference"]

    # 5. Check auth OTP flow
    otp_req = client.post("/api/auth/otp/request", json={"phone": "+919876543210"})
    assert otp_req.status_code == 200
    assert otp_req.json()["status"] == "otp_sent"

    print("Phase 1 backend verification tests passed successfully!")
