import hashlib
import hmac
import secrets
from datetime import datetime, timedelta, timezone

import jwt

from app.config import settings


_PASSWORD_HASH_ALGORITHM = "pbkdf2_sha256"
_PASSWORD_HASH_ITERATIONS = 600_000
_PASSWORD_SALT_BYTES = 16
_MAX_PASSWORD_HASH_ITERATIONS = 2_000_000


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Проверяет пароль по сохранённому PBKDF2-хешу."""
    try:
        algorithm, iterations_text, salt_hex, expected_hash = hashed_password.split("$")
        iterations = int(iterations_text)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(expected_hash)
    except (AttributeError, TypeError, ValueError):
        return False

    if (
        algorithm != _PASSWORD_HASH_ALGORITHM
        or not 1 <= iterations <= _MAX_PASSWORD_HASH_ITERATIONS
        or not salt
        or not expected
    ):
        return False

    actual = hashlib.pbkdf2_hmac(
        "sha256", plain_password.encode("utf-8"), salt, iterations
    )
    return hmac.compare_digest(actual, expected)


def get_password_hash(password: str) -> str:
    """Создаёт соль и PBKDF2-хеш пароля в самодостаточном формате."""
    salt = secrets.token_bytes(_PASSWORD_SALT_BYTES)
    password_hash = hashlib.pbkdf2_hmac(
        "sha256", password.encode("utf-8"), salt, _PASSWORD_HASH_ITERATIONS
    )
    return (
        f"{_PASSWORD_HASH_ALGORITHM}${_PASSWORD_HASH_ITERATIONS}$"
        f"{salt.hex()}${password_hash.hex()}"
    )


def create_access_token(data: dict, expires_delta: timedelta | None = None) -> str:
    """Создаёт подписанный access-токен с указанным сроком действия."""
    now = datetime.now(timezone.utc)
    expires_at = now + (
        expires_delta
        if expires_delta is not None
        else timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    )
    payload = data.copy()
    payload.update({"iat": now, "exp": expires_at, "type": "access"})
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def create_refresh_token(data: dict) -> str:
    """Создаёт подписанный refresh-токен со сроком из настроек."""
    now = datetime.now(timezone.utc)
    expires_at = now + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS)
    payload = data.copy()
    payload.update({"iat": now, "exp": expires_at, "type": "refresh"})
    return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)


def decode_token(token: str) -> dict:
    """Проверяет подпись и срок действия JWT и возвращает его claims.

    PyJWT поднимает ``jwt.InvalidTokenError`` (включая ошибки подписи и срока),
    если токен недействителен.
    """
    return jwt.decode(
        token,
        settings.SECRET_KEY,
        algorithms=[settings.ALGORITHM],
    )
