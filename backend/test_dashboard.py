"""Test dashboard API endpoints."""
import sys
sys.path.insert(0, '.')

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_dashboard_summary():
    """Test GET /api/dashboard/summary"""
    r = client.get('/api/dashboard/summary')
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.json()}"
    data = r.json()
    print(f"PASS: /api/dashboard/summary -> {r.status_code}, data={data}")
    return data


def test_dashboard_timeseries():
    """Test GET /api/dashboard/timeseries"""
    r = client.get('/api/dashboard/timeseries?days=7')
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.json()}"
    data = r.json()
    print(f"PASS: /api/dashboard/timeseries -> {r.status_code}, data keys={list(data.keys())}")
    return data


def test_dashboard_checks():
    """Test GET /api/dashboard/checks"""
    r = client.get('/api/dashboard/checks?page=1&limit=10')
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.json()}"
    data = r.json()
    print(f"PASS: /api/dashboard/checks -> {r.status_code}, total={data.get('total')}, items={len(data.get('items', []))}")
    return data


def test_dashboard_checks_export():
    """Test GET /api/dashboard/checks/export.csv"""
    r = client.get('/api/dashboard/checks/export.csv')
    assert r.status_code == 200, f"Expected 200, got {r.status_code}: {r.text}"
    assert 'text/csv' in r.headers.get('content-type', ''), f"Expected CSV content-type, got {r.headers.get('content-type')}"
    print(f"PASS: /api/dashboard/checks/export.csv -> {r.status_code}, CSV length={len(r.text)}")
    return r


def test_existing_routes_not_broken():
    """Ensure existing routes still work"""
    # Health
    r = client.get('/api/health')
    assert r.status_code == 200, f"Health broken: {r.status_code}"
    print("PASS: /api/health still works")

    # Auth routes still work
    r = client.post('/api/auth/otp/request', json={"phone": "+919876543210"})
    assert r.status_code == 200, f"Auth broken: {r.status_code}"
    print("PASS: /api/auth/otp/request still works")

    # Sandbox routes still work
    r = client.get('/api/sandbox/balance?upi_id=asha@payproof-demo')
    assert r.status_code == 200, f"Sandbox broken: {r.status_code}"
    print("PASS: /api/sandbox/balance still works")


if __name__ == '__main__':
    print("=" * 60)
    print("Running dashboard endpoint tests")
    print("=" * 60)

    test_existing_routes_not_broken()
    print()

    summary = test_dashboard_summary()
    print()

    timeseries = test_dashboard_timeseries()
    print()

    checks = test_dashboard_checks()
    print()

    export = test_dashboard_checks_export()
    print()

    print("=" * 60)
    print("ALL TESTS PASSED")
    print("=" * 60)