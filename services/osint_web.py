"""Public Domain & IP Recon, SSL Inspection, and Email Hygiene via free public APIs."""

import asyncio
from datetime import datetime, timezone
import ipaddress
import re
import socket
import ssl
import httpx

DOMAIN_RE = re.compile(r"^(?:[a-zA-Z0-9-]{1,63}\.)+[a-zA-Z]{2,63}$")

DISPOSABLE_DOMAINS = {
    "mailinator.com", "guerrillamail.com", "sharklasers.com", "10minutemail.com",
    "tempmail.com", "temp-mail.org", "yopmail.com", "trashmail.com",
    "dispostable.com", "getnada.com", "maildrop.cc", "mohmal.com",
    "throwawaymail.com", "fakeinbox.com", "mail.tm", "1secmail.com",
    "1secmail.org", "1secmail.net", "mintemail.com", "mytemp.email",
}


def _clean_target(raw: str) -> str:
    target = raw.strip().lower()
    target = re.sub(r"^https?://", "", target)
    target = target.split("/")[0].split(":")[0]
    return target


async def _query_doh(client: httpx.AsyncClient, domain: str, rtype: str) -> list[str]:
    resp = await client.get(
        "https://dns.google/resolve",
        params={"name": domain, "type": rtype},
    )
    if resp.status_code != 200:
        return []
    answers = resp.json().get("Answer", [])
    return [a.get("data", "").strip() for a in answers if a.get("data")]


async def recon_target(raw_target: str) -> dict:
    """Gather public DNS, IP/ASN geolocation, and HTTP security header info."""
    target = _clean_target(raw_target)
    if not target:
        raise ValueError("Please provide a valid domain or public IP address.")

    is_ip = False
    try:
        ip_obj = ipaddress.ip_address(target)
        if (
            ip_obj.is_private
            or ip_obj.is_loopback
            or ip_obj.is_link_local
            or ip_obj.is_multicast
            or ip_obj.is_reserved
        ):
            raise ValueError("Private or reserved IP addresses cannot be queried.")
        is_ip = True
    except ValueError as exc:
        if "cannot be queried" in str(exc):
            raise
        if not DOMAIN_RE.match(target):
            raise ValueError("Invalid domain or IP format. Example: `example.com` or `1.1.1.1`.")

    result: dict = {"target": target, "is_ip": is_ip, "dns": {}, "geo": {}, "headers": {}}

    async with httpx.AsyncClient(timeout=10.0) as client:
        lookup_ip = target if is_ip else ""

        if not is_ip:
            for rtype in ("A", "MX", "NS", "TXT"):
                records = await _query_doh(client, target, rtype)
                if records:
                    result["dns"][rtype] = records[:5]
            if result["dns"].get("A"):
                lookup_ip = result["dns"]["A"][0]

            try:
                head_resp = await client.head(
                    f"https://{target}",
                    follow_redirects=True,
                    headers={"User-Agent": "TheTtoolsBot/1.0"},
                )
                sec_headers = [
                    "strict-transport-security",
                    "content-security-policy",
                    "x-frame-options",
                    "x-content-type-options",
                    "server",
                ]
                result["headers"] = {
                    h: head_resp.headers[h] for h in sec_headers if h in head_resp.headers
                }
                result["http_status"] = head_resp.status_code
            except httpx.HTTPError:
                pass

        if lookup_ip:
            try:
                geo_resp = await client.get(
                    f"http://ip-api.com/json/{lookup_ip}",
                    params={"fields": "status,country,regionName,city,isp,org,as,query"},
                )
                if geo_resp.status_code == 200:
                    geo_data = geo_resp.json()
                    if geo_data.get("status") == "success":
                        result["geo"] = geo_data
            except httpx.HTTPError:
                pass

    return result


def _fetch_tls_cert_sync(domain: str) -> dict:
    ctx = ssl.create_default_context()
    with socket.create_connection((domain, 443), timeout=7.0) as sock:
        with ctx.wrap_socket(sock, server_hostname=domain) as ssock:
            cert = ssock.getpeercert()

    issuer_parts = dict(x[0] for x in cert.get("issuer", ()))
    subject_parts = dict(x[0] for x in cert.get("subject", ()))
    not_after_str = cert.get("notAfter", "")
    not_before_str = cert.get("notBefore", "")

    days_left = None
    if not_after_str:
        exp_dt = datetime.strptime(not_after_str, "%b %d %H:%M:%S %Y %Z").replace(tzinfo=timezone.utc)
        days_left = (exp_dt - datetime.now(timezone.utc)).days

    sans = [val for typ, val in cert.get("subjectAltName", ()) if typ == "DNS"]
    return {
        "issuer": issuer_parts.get("organizationName") or issuer_parts.get("commonName", "Unknown"),
        "subject": subject_parts.get("commonName", domain),
        "not_before": not_before_str,
        "not_after": not_after_str,
        "days_left": days_left,
        "sans": sans[:12],
    }


async def inspect_ssl(raw_domain: str) -> dict:
    """Inspect TLS certificate on port 443 and fetch recent subdomains from crt.sh."""
    domain = _clean_target(raw_domain)
    if not domain or not DOMAIN_RE.match(domain):
        raise ValueError("Please provide a valid domain name (e.g. `github.com`).")

    cert_info = await asyncio.to_thread(_fetch_tls_cert_sync, domain)

    subdomains: list[str] = []
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                "https://crt.sh/",
                params={"q": f"%.{domain}", "output": "json"},
                headers={"User-Agent": "TheTtoolsBot/1.0"},
            )
            if resp.status_code == 200:
                seen = set()
                for entry in resp.json():
                    for name in str(entry.get("name_value", "")).splitlines():
                        clean_name = name.strip().lower().lstrip("*.")
                        if clean_name.endswith(domain) and clean_name not in seen:
                            seen.add(clean_name)
                            subdomains.append(clean_name)
                            if len(subdomains) >= 15:
                                break
                    if len(subdomains) >= 15:
                        break
    except Exception:
        pass

    return {"domain": domain, "cert": cert_info, "subdomains": subdomains}


async def check_email_hygiene(email_or_domain: str) -> dict:
    """Check MX, SPF, DMARC records and disposable-domain status for an email/domain."""
    raw = email_or_domain.strip().lower()
    domain = raw.split("@", 1)[1] if "@" in raw else _clean_target(raw)
    if not domain or not DOMAIN_RE.match(domain):
        raise ValueError("Please provide a valid email address or domain (e.g. `user@example.com`).")

    async with httpx.AsyncClient(timeout=10.0) as client:
        mx = await _query_doh(client, domain, "MX")
        txt = await _query_doh(client, domain, "TXT")
        dmarc_txt = await _query_doh(client, f"_dmarc.{domain}", "TXT")

    spf = [r.strip('"') for r in txt if "v=spf1" in r.lower()]
    dmarc = [r.strip('"') for r in dmarc_txt if "v=dmarc1" in r.lower()]

    return {
        "domain": domain,
        "disposable": domain in DISPOSABLE_DOMAINS,
        "mx": mx[:5],
        "spf": spf[:2],
        "dmarc": dmarc[:2],
    }
