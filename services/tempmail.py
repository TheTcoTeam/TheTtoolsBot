"""Disposable temp-mail client using the free mail.tm API."""

import html
import re
import secrets
import string
from typing import Optional
import httpx

MAIL_TM_BASE = "https://api.mail.tm"


def _random_str(length: int = 10) -> str:
    alphabet = string.ascii_lowercase + string.digits
    return "".join(secrets.choice(alphabet) for _ in range(length))


def _sanitize_prefix(prefix: str) -> str:
    cleaned = re.sub(r"[^a-z0-9._-]", "", prefix.lower().strip())
    return cleaned[:24] or f"ttools_{_random_str(6)}"


async def get_available_domain() -> str:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(f"{MAIL_TM_BASE}/domains")
        resp.raise_for_status()
        data = resp.json()
        members = data.get("hydra:member", [])
        active = [d["domain"] for d in members if d.get("isActive", True)]
        if not active:
            raise RuntimeError("No active mail.tm domains available right now.")
        return active[0]


async def create_inbox(prefix: Optional[str] = None) -> dict:
    """Create a new disposable inbox on mail.tm and return credentials + JWT token."""
    domain = await get_available_domain()
    local_part = _sanitize_prefix(prefix) if prefix else f"tt_{_random_str(8)}"
    address = f"{local_part}@{domain}"
    password = _random_str(16)

    async with httpx.AsyncClient(timeout=15.0) as client:
        create_resp = await client.post(
            f"{MAIL_TM_BASE}/accounts",
            json={"address": address, "password": password},
        )
        if create_resp.status_code == 422 and prefix:
            # Prefix already taken; append random suffix
            address = f"{local_part}_{_random_str(4)}@{domain}"
            create_resp = await client.post(
                f"{MAIL_TM_BASE}/accounts",
                json={"address": address, "password": password},
            )
        create_resp.raise_for_status()
        account = create_resp.json()

        token_resp = await client.post(
            f"{MAIL_TM_BASE}/token",
            json={"address": address, "password": password},
        )
        token_resp.raise_for_status()
        token = token_resp.json()["token"]

    return {
        "address": address,
        "password": password,
        "token": token,
        "account_id": account["id"],
    }


async def fetch_messages(token: str) -> list[dict]:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{MAIL_TM_BASE}/messages",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()
        return resp.json().get("hydra:member", [])


async def fetch_message_detail(token: str, message_id: str) -> dict:
    async with httpx.AsyncClient(timeout=15.0) as client:
        resp = await client.get(
            f"{MAIL_TM_BASE}/messages/{message_id}",
            headers={"Authorization": f"Bearer {token}"},
        )
        resp.raise_for_status()
        return resp.json()


async def delete_account(token: str, account_id: str) -> None:
    async with httpx.AsyncClient(timeout=10.0) as client:
        await client.delete(
            f"{MAIL_TM_BASE}/accounts/{account_id}",
            headers={"Authorization": f"Bearer {token}"},
        )


def strip_html(raw_html: str) -> str:
    text = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", raw_html, flags=re.S | re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</(p|div|li|tr|h[1-6])>", "\n", text, flags=re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = html.unescape(text)
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def extract_otps_and_links(text: str) -> tuple[list[str], list[str]]:
    """Extract likely OTP/verification codes and HTTPS links from email text."""
    # Prefer codes near OTP keywords first, then standalone 5-8 digit codes
    keyword_codes = re.findall(
        r"(?:code|otp|pin|verification|verify|token|passcode)[^\d\n]{0,20}(\b\d{4,8}\b)",
        text,
        flags=re.I,
    )
    standalone_codes = re.findall(r"\b(\d{5,8})\b", text)
    seen = set()
    codes = []
    for c in keyword_codes + standalone_codes:
        if c not in seen and not (1900 <= int(c) <= 2100):
            seen.add(c)
            codes.append(c)

    raw_links = re.findall(r"https?://[^\s<>\"'\)\]]+", text)
    links = []
    seen_links = set()
    for link in raw_links:
        clean_link = link.rstrip(".,;:!?")
        if clean_link not in seen_links:
            seen_links.add(clean_link)
            links.append(clean_link)

    return codes[:5], links[:5]
