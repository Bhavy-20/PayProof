"""Events router stub for Phase 0."""

from fastapi import APIRouter

router = APIRouter(tags=["events"])


@router.get("/status")
async def events_status():
    return {"events": "ok"}
