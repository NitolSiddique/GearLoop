"""Password hashing (argon2id + pepper), JWT access tokens, refresh-token helpers."""
import hashlib
import hmac
import secrets
from datetime import timedelta

import jwt
from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

from app.common import utcnow
from app.config import settings

ALGORITHM = "HS256"
_hasher = PasswordHasher()  # argon2id
_dummy_hash: str | None = None


# ---------- passwords ----------
def _prehash(password: str) -> str:
    """Mix in the server-side pepper (an env var, never stored in the database)."""
    return hmac.new(
        settings.password_pepper.encode(), password.encode(), hashlib.sha256
    ).hexdigest()


def hash_password(password: str) -> str:
    return _hasher.hash(_prehash(password))


def verify_password(password: str, stored_hash: str) -> bool:
    try:
        return _hasher.verify(stored_hash, _prehash(password))
    except (VerificationError, InvalidHashError):
        return False


def verify_dummy(password: str) -> None:
    """Spend the same time as a real check, so unknown emails are not detectable by timing."""
    global _dummy_hash
    if _dummy_hash is None:
        _dummy_hash = hash_password("not-a-real-password")
    verify_password(password, _dummy_hash)


# ---------- access token (JWT) ----------
def create_access_token(user_id: int, role: str, session_id: str) -> str:
    now = utcnow()
    payload = {
        "sub": str(user_id),
        "role": role,  # a UI hint only; the server authorizes with the role in the database
        "sid": session_id,
        "type": "access",
        "iat": now,
        "exp": now + timedelta(minutes=settings.access_token_expire_minutes),
    }
    return jwt.encode(payload, settings.jwt_secret_key, algorithm=ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Raises jwt.PyJWTError for a bad signature, expired, or malformed token."""
    claims = jwt.decode(
        token,
        settings.jwt_secret_key,
        algorithms=[ALGORITHM],  # never trust the algorithm named in the token
        options={"require": ["exp", "iat", "sub", "sid"]},
    )
    if claims.get("type") != "access":
        raise jwt.InvalidTokenError("wrong token type")
    return claims


# ---------- refresh token (opaque, stored hashed) ----------
def new_refresh_token() -> str:
    return secrets.token_urlsafe(48)


def hash_refresh_token(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()
