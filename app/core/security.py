from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt

from app.core.config import settings


# Signature `-> datetime` = annotation du type de retour.
def utcnow() -> datetime:
    # datetime.now(timezone.utc) retourne un datetime timezone-aware en UTC.
    return datetime.now(timezone.utc)


# `extra` est optionnel grâce à `| None = None`.
def create_validation_token(subject: str, extra: dict[str, Any] | None = None) -> str:
    # Dictionnaire des claims JWT standards.
    payload: dict[str, Any] = {
        "sub": subject,
        "iat": int(utcnow().timestamp()),
        "exp": int((utcnow() + timedelta(minutes=settings.access_token_ttl_minutes)).timestamp()),
    }
    # Si `extra` existe, on fusionne ses clés dans le payload.
    if extra:
        payload.update(extra)
    # encode(payload, secret, algorithm=...) retourne une string JWT signée.
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)
