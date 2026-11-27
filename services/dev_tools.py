"""Developer & cryptographic utilities: Hashing, JWT decoding, and Base64."""

import base64
from datetime import datetime, timezone
import hashlib
import json


def hash_bytes(data: bytes) -> dict[str, str | int]:
    """Compute MD5, SHA-1, SHA-256, and SHA-512 digests for raw bytes."""
    return {
        "size": len(data),
        "md5": hashlib.md5(data).hexdigest(),
        "sha1": hashlib.sha1(data).hexdigest(),
        "sha256": hashlib.sha256(data).hexdigest(),
        "sha512": hashlib.sha512(data).hexdigest(),
    }


def _b64url_decode(segment: str) -> bytes:
    padding = "=" * (-len(segment) % 4)
    return base64.urlsafe_b64decode(segment + padding)


def decode_jwt(token: str) -> dict:
    """Decode JWT header and payload without verifying signature."""
    parts = token.strip().split(".")
    if len(parts) not in {2, 3}:
        raise ValueError("Invalid JWT format (expected 3 dot-separated parts).")

    try:
        header = json.loads(_b64url_decode(parts[0]).decode("utf-8"))
        payload = json.loads(_b64url_decode(parts[1]).decode("utf-8"))
    except Exception as exc:
        raise ValueError(f"Could not decode JWT Base64/JSON: {exc}") from exc

    now = datetime.now(timezone.utc).timestamp()
    expired = None
    exp_str = ""
    if isinstance(payload, dict) and isinstance(payload.get("exp"), (int, float)):
        exp_ts = float(payload["exp"])
        expired = exp_ts < now
        exp_str = datetime.fromtimestamp(exp_ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    return {
        "header": header,
        "payload": payload,
        "expired": expired,
        "exp_str": exp_str,
    }


def b64_encode(text: str) -> str:
    return base64.b64encode(text.encode("utf-8")).decode("ascii")


def b64_decode(text: str) -> str:
    raw = base64.b64decode(text.strip().encode("ascii"), validate=True)
    return raw.decode("utf-8")
