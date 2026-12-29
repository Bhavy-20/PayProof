"""Dashboard API routes — summary, timeseries, checks, export."""

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc

from app.db.session import SessionLocal
from app.db.models import User, SandboxAccount, SandboxTransaction, Event


router = APIRouter(tags=["dashboard"])


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    """Dashboard summary statistics from real database data."""
    # Total users
    total_users = db.query(User).count()

    # Verified users (is_verified = True)
    verified_users = db.query(User).filter(User.is_verified == True).count()

    # Sandbox accounts
    total_accounts = db.query(SandboxAccount).count()

    # Total transactions
    total_transactions = db.query(SandboxTransaction).count()

    # Count by verdict
    green_count = db.query(SandboxTransaction).filter(SandboxTransaction.verdict == "GREEN").count()
    yellow_count = db.query(SandboxTransaction).filter(SandboxTransaction.verdict == "YELLOW").count()
    red_count = db.query(SandboxTransaction).filter(SandboxTransaction.verdict == "RED").count()

    # Total events
    total_events = db.query(Event).count()

    # Recent events (last 5)
    recent_events = db.query(Event).order_by(desc(Event.created_at)).limit(5).all()

    return {
        "total_checks": total_transactions,
        "green_count": green_count,
        "yellow_count": yellow_count,
        "red_count": red_count,
        "recent_checks": [],  # will be populated from checks endpoint
        "balance": 0,  # placeholder - real balance from sandbox accounts
        "upi_id": "",    # placeholder
    }


@router.get("/timeseries")
def dashboard_timeseries(days: int = 30, db: Session = Depends(get_db)):
    """Risk trends over the last N days."""
    # We'll compute transaction volume by day from sandbox_transactions
    # Since created_at is stored, we group by date
    from datetime import datetime, timedelta

    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)

    # Get daily transaction counts
    # func.date() returns a string like "2024-01-15" for SQLite
    results = (
        db.query(
            func.date(SandboxTransaction.created_at).label("date"),
            func.count(SandboxTransaction.id).label("count"),
        )
        .filter(SandboxTransaction.created_at >= start_date)
        .filter(SandboxTransaction.created_at <= end_date)
        .group_by(func.date(SandboxTransaction.created_at))
        .order_by(func.date(SandboxTransaction.created_at))
        .all()
    )

    # Build a dict with all days filled in
    data = {}
    current = start_date
    while current <= end_date:
        date_str = current.strftime("%Y-%m-%d")
        data[date_str] = 0  # default to 0
        current += timedelta(days=1)

    # Fill in actual data
    for row in results:
        date_str = row.date  # this is already a string from func.date()
        if date_str in data:
            data[date_str] = row.count

    # Convert to the format the frontend expects
    timeseries = [
        {"date": k, "count": v} for k, v in sorted(data.items())
    ]

    return {"module_breakdown": {}, "flagged_over_time": timeseries, "risk_distribution": []}


@router.get("/checks")
def dashboard_checks(
    page: int = 1,
    limit: int = 20,
    level: str | None = Query(default=None, regex="^(GREEN|YELLOW|RED)?$"),
    module: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Filtered check listings from sandbox transaction data."""
    query = db.query(SandboxTransaction)

    # Filter by verdict level
    if level:
        query = query.filter(SandboxTransaction.verdict == level)

    # Pagination
    offset = (page - 1) * limit
    query = query.offset(offset).limit(limit)

    # Get total count before pagination
    total = query.count() if hasattr(query, 'count') else 0

    # Execute query
    checks = query.all()

    # Build result items
    items = []
    for c in checks:
        items.append({
            "reference": c.reference,
            "amount": c.amount,
            "status": c.status,
            "verdict": c.verdict,
            "created_at": c.created_at.isoformat() if c.created_at else "",
            "direction": "debit" if c.sender_id else "credit",
            "sender_upi": "",  # would need join with SandboxAccount
            "receiver_upi": "",  # would need join with SandboxAccount
        })

    return {
        "total": total,
        "page": page,
        "limit": limit,
        "items": items,
    }


@router.get("/checks/export.csv")
def dashboard_checks_export(
    level: str | None = Query(default=None, regex="^(GREEN|YELLOW|RED)?$"),
    module: str | None = Query(default=None),
    search: str | None = Query(default=None),
    db: Session = Depends(get_db),
):
    """Export dashboard checks as CSV."""
    import csv
    import io
    from fastapi.responses import StreamingResponse

    query = db.query(SandboxTransaction)

    if level:
        query = query.filter(SandboxTransaction.verdict == level)

    checks = query.all()

    # Build CSV in memory
    output = io.StringIO()
    writer = csv.writer(output)

    # Header row
    writer.writerow(["reference", "amount", "status", "verdict", "created_at"])

    # Data rows
    for c in checks:
        writer.writerow([
            c.reference,
            c.amount,
            c.status,
            c.verdict,
            c.created_at.isoformat() if c.created_at else "",
        ])

    output.seek(0)

    def iter_csv():
        yield output.getvalue().encode("utf-8")
        output.close()

    return StreamingResponse(
        iter_csv(),
        media_type="text/csv",
        headers={
            "Content-Disposition": 'attachment; filename="dashboard_checks.csv"',
        },
    )