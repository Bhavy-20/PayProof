"""PayProof FastAPI backend entry point."""

from fastapi import FastAPI

from app.routers.auth import router as auth_router
from app.routers.sandbox import router as sandbox_router
from app.routers.events import router as events_router
from app.routers.dashboard import router as dashboard_router
from app.db.session import engine, Base

# Create tables eagerly for testing and dev startup
Base.metadata.create_all(bind=engine)

app = FastAPI(title="PayProof", version="0.1.0")


@app.get("/api/health")
async def health():
    return {"status": "ok", "service": "payproof", "version": "0.1.0"}


app.include_router(auth_router, prefix="/api/auth")
app.include_router(sandbox_router, prefix="/api/sandbox")
app.include_router(events_router, prefix="/api/events")
app.include_router(dashboard_router, prefix="/api/dashboard")