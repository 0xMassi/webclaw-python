from __future__ import annotations

import hashlib
import hmac
import time
from urllib.parse import urlparse


def validate_base_url(base_url: str) -> str:
    cleaned = base_url.rstrip("/")
    parsed = urlparse(cleaned)
    scheme = (parsed.scheme or "").lower()
    host = (parsed.hostname or "").lower()
    if not host:
        raise ValueError(f"Invalid base_url: {base_url!r}")
    if scheme == "https":
        return cleaned
    if scheme == "http" and host in {"localhost", "127.0.0.1", "::1"}:
        return cleaned
    raise ValueError(f"base_url must use https (got {base_url!r})")


def verify_webhook_signature(
    secret: str,
    timestamp: str | int,
    signature: str,
    payload: bytes | str,
    *,
    tolerance_seconds: int | None = 300,
    now: float | None = None,
) -> bool:
    if not secret or not signature:
        return False
    try:
        ts = int(str(timestamp).strip())
    except (TypeError, ValueError):
        return False
    if tolerance_seconds is not None and tolerance_seconds > 0:
        current = time.time() if now is None else now
        if abs(current - ts) > tolerance_seconds:
            return False
    provided = signature.strip()
    if provided.startswith("sha256="):
        provided = provided[7:]
    if len(provided) != 64:
        return False
    try:
        bytes.fromhex(provided)
    except ValueError:
        return False
    raw = payload.encode("utf-8") if isinstance(payload, str) else payload
    message = f"{ts}.".encode("utf-8") + raw
    expected = hmac.new(secret.encode("utf-8"), message, hashlib.sha256).hexdigest()
    return hmac.compare_digest(provided.lower(), expected)
