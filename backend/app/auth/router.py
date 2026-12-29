"""Auth routers — Phase 0 stubs."""

from fastapi import APIRouter

router = APIRouter(prefix="/auth", tags=["auth"])

# TODO replaced by real endpoints in Phase 1:
# /otp/request, /otp/verify, /device/register, /pin/set, /pin/verify,
# /token/refresh, /devices, /devices/{id}/revoke, /logout, /account/delete
