"""PayProof configuration — reads environment variables directly."""

import os
from typing import List


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


def _env_bool(name: str, default: bool = False) -> bool:
    return os.environ.get(name, str(default)).lower() in ("1", "true", "yes", "on")


def _env_int(name: str, default: int) -> int:
    try:
        return int(os.environ.get(name, str(default)))
    except (TypeError, ValueError):
        return default


def _env_float(name: str, default: float) -> float:
    try:
        return float(os.environ.get(name, str(default)))
    except (TypeError, ValueError):
        return default


class Settings:
    app_env: str = _env("APP_ENV", "development")
    app_name: str = _env("APP_NAME", "PayProof")
    app_version: str = _env("APP_VERSION", "0.1.0")
    secret_key: str = _env("SECRET_KEY", "dev-secret-change-in-production")
    debug: bool = _env_bool("DEBUG", True)

    database_url: str = _env("DATABASE_URL", "sqlite:///./payproof.db")

    jwt_secret: str = _env("JWT_SECRET", "dev-jwt-secret-change-in-production")
    jwt_access_token_expire_minutes: int = _env_int("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", 15)
    jwt_refresh_token_expire_days: int = _env_int("JWT_REFRESH_TOKEN_EXPIRE_DAYS", 7)
    pepper: str = _env("PEPPER", "dev-pepper-change-in-production")
    bcrypt_rounds: int = _env_int("BCRYPT_ROUNDS", 12)
    argon2_time_cost: int = _env_int("ARGON2_TIME_COST", 3)
    argon2_memory_cost: int = _env_int("ARGON2_MEMORY_COST", 65536)
    argon2_parallelism: int = _env_int("ARGON2_PARALLELISM", 4)

    turnstile_site_key: str = _env("TURNSTILE_SITE_KEY", "1x0000000000000000000000000000000AA")
    turnstile_secret_key: str = _env("TURNSTILE_SECRET_KEY", "1x0000000000000000000000000000000AA")

    play_integrity_enabled: bool = _env_bool("PLAY_INTEGRITY_ENABLED", False)
    play_integrity_api_key: str = _env("PLAY_INTEGRITY_API_KEY", "dummy")
    play_integrity_endpoint: str = _env(
        "PLAY_INTEGRITY_ENDPOINT", "https://playintegrity.googleapis.com/v1/"
    )

    fcm_enabled: bool = _env_bool("FCM_ENABLED", False)
    fcm_project_id: str = _env("FCM_PROJECT_ID", "dummy")
    fcm_service_account_path: str = _env("FCM_SERVICE_ACCOUNT_PATH", "")

    sandbox_enabled: bool = _env_bool("SANDBOX_ENABLED", True)
    sandbox_initial_balance: float = _env_float("SANDBOX_INITIAL_BALANCE", 10000.00)
    sandbox_daily_limit: float = _env_float("SANDBOX_DAILY_LIMIT", 50000.00)
    sandbox_per_txn_limit: float = _env_float("SANDBOX_PER_TXN_LIMIT", 25000.00)

    cors_origins: str = _env("CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173")
    rate_limit_default: str = _env("RATE_LIMIT_DEFAULT", "100/minute")
    rate_limit_auth: str = _env("RATE_LIMIT_AUTH", "5/minute")
    rate_limit_otp: str = _env("RATE_LIMIT_OTP", "3/minute")

    ws_heartbeat_interval: int = _env_int("WS_HEARTBEAT_INTERVAL", 30)
    ws_heartbeat_timeout: int = _env_int("WS_HEARTBEAT_TIMEOUT", 60)

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


settings = Settings()
