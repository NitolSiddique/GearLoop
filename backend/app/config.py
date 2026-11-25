"""Application settings, read from environment variables (see .env.example).

Secrets are required: the app refuses to start without them, so a missing
variable on Vercel is noticed immediately instead of silently using a weak default.
"""
import os

from dotenv import load_dotenv

load_dotenv()


def _required(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


def _bool(name: str, default: bool) -> bool:
    return os.getenv(name, str(default)).strip().lower() in {"1", "true", "yes"}


class Settings:
    def __init__(self) -> None:
        self.jwt_secret_key = _required("JWT_SECRET_KEY")
        self.password_pepper = _required("PASSWORD_PEPPER")
        if len(self.jwt_secret_key) < 32:
            raise RuntimeError("JWT_SECRET_KEY must be at least 32 characters")

        self.access_token_expire_minutes = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "15"))
        if not 1 <= self.access_token_expire_minutes <= 15:
            raise RuntimeError("ACCESS_TOKEN_EXPIRE_MINUTES must be between 1 and 15")
        self.refresh_token_expire_days = int(os.getenv("REFRESH_TOKEN_EXPIRE_DAYS", "7"))
        self.refresh_grace_seconds = 10

        self.frontend_origin = os.getenv("FRONTEND_ORIGIN", "http://localhost:5173")
        self.cookie_secure = _bool("COOKIE_SECURE", True)

        self.max_rental_days = int(os.getenv("MAX_RENTAL_DAYS", "14"))
        self.late_fee_per_day = float(os.getenv("LATE_FEE_PER_DAY", "5"))
        self.shop_timezone = os.getenv("SHOP_TIMEZONE", "Asia/Dhaka")


settings = Settings()
