"""Public Domain & IP Recon using free Google DoH and ip-api.com."""

import ipaddress
import re
import httpx

DOMAIN_RE = re.compile(r"^(?:[a-zA-Z0-9-]{1,63}\.)+[a-zA-Z]{2,63}$")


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
