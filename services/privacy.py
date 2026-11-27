"""Privacy utilities: link cleaner/unshortener, EXIF scrubber, and password generator."""

from io import BytesIO
import ipaddress
import secrets
import socket
import string
from urllib.parse import parse_qsl, urlencode, urljoin, urlparse, urlunparse
import httpx
from PIL import ExifTags, Image

TRACKING_PARAMS = {
    "fbclid",
    "gclid",
    "dclid",
    "gbraid",
    "wbraid",
    "mc_cid",
    "mc_eid",
    "igshid",
    "si",
    "s",
    "t",
    "ref",
    "ref_src",
    "ref_url",
    "spm",
    "yclid",
    "_hsenc",
    "_hsmi",
    "mkt_tok",
    "vero_id",
    "wickedid",
    "oly_anon_id",
    "oly_enc_id",
    "share_id",
}

PASSPHRASE_WORDS = [
    "amber", "anchor", "apple", "arctic", "arrow", "atlas", "autumn", "badge",
    "bamboo", "beacon", "binary", "bison", "blaze", "breeze", "bridge", "bronze",
    "cactus", "canyon", "carbon", "castle", "cedar", "cipher", "citadel", "cloud",
    "cobalt", "comet", "compass", "copper", "coral", "cosmos", "crater", "crimson",
    "crystal", "cypress", "dagger", "delta", "desert", "diamond", "dolphin", "dragon",
    "echo", "eclipse", "emerald", "ember", "enigma", "falcon", "feather", "flint",
    "forest", "forge", "fossil", "frost", "galaxy", "garnet", "glacier", "granite",
    "harbor", "harvest", "horizon", "hunter", "indigo", "island", "ivory", "jasper",
    "jungle", "kestrel", "knight", "lantern", "laser", "laurel", "legend", "lotus",
    "lunar", "magnet", "maple", "marble", "matrix", "meadow", "meteor", "mirage",
    "monarch", "nebula", "nectar", "nickel", "nomad", "oasis", "obsidian", "octane",
    "omega", "onyx", "oracle", "orbit", "orchid", "osprey", "oxygen", "panther",
    "paradox", "pebble", "pelican", "phantom", "phoenix", "pixel", "planet", "plasma",
    "prism", "pulsar", "python", "quantum", "quartz", "quiver", "radar", "ranger",
    "raven", "reactor", "redwood", "ripple", "rocket", "ruby", "saffron", "sapphire",
    "saturn", "scarlet", "sculpt", "shadow", "shield", "signal", "silver", "siren",
    "solar", "sonic", "spark", "spectra", "sphinx", "spiral", "spruce", "stellar",
    "storm", "summit", "sunset", "symbol", "tango", "tempest", "terra", "thunder",
    "tiger", "timber", "titan", "topaz", "torch", "torrent", "tracer", "trident",
    "tundra", "tunnel", "turbine", "vector", "velvet", "vertex", "vortex", "voyager",
    "walnut", "warden", "whisper", "willow", "winter", "wizard", "zenith", "zephyr",
]


def is_safe_public_url(url: str) -> bool:
    """Validate that URL is http/https and resolves only to public IP addresses."""
    parsed = urlparse(url)
    if parsed.scheme not in {"http", "https"} or not parsed.hostname:
        return False

    hostname = parsed.hostname.lower()
    if hostname in {"localhost", "localhost.localdomain"} or hostname.endswith(".local"):
        return False

    try:
        infos = socket.getaddrinfo(hostname, None)
    except socket.gaierror:
        return False

    for info in infos:
        ip_str = info[4][0]
        try:
            ip = ipaddress.ip_address(ip_str)
        except ValueError:
            return False
        if (
            ip.is_private
            or ip.is_loopback
            or ip.is_link_local
            or ip.is_multicast
            or ip.is_reserved
            or ip.is_unspecified
        ):
            return False
    return True


def strip_tracking_params(url: str) -> tuple[str, list[str]]:
    """Remove known tracking query parameters from a URL."""
    parsed = urlparse(url)
    kept = []
    removed = []
    for k, v in parse_qsl(parsed.query, keep_blank_values=True):
        kl = k.lower()
        if kl.startswith("utm_") or kl in TRACKING_PARAMS:
            removed.append(k)
        else:
            kept.append((k, v))

    clean_query = urlencode(kept, doseq=True)
    cleaned = urlunparse(
        (parsed.scheme, parsed.netloc, parsed.path, parsed.params, clean_query, parsed.fragment)
    )
    return cleaned, removed


async def clean_url(url: str, expand_redirects: bool = True) -> dict:
    """Safely expand redirects (with SSRF checks) and strip tracking parameters."""
    current = url.strip()
    if not current.startswith(("http://", "https://")):
        current = f"https://{current}"

    if not is_safe_public_url(current):
        raise ValueError("URL is invalid or points to a non-public address.")

    hops = [current]
    if expand_redirects:
        async with httpx.AsyncClient(timeout=8.0, follow_redirects=False) as client:
            for _ in range(5):
                try:
                    resp = await client.head(
                        current,
                        headers={"User-Agent": "Mozilla/5.0 (compatible; TheTtoolsBot/1.0)"},
                    )
                except httpx.HTTPError:
                    break
                if resp.status_code in {301, 302, 303, 307, 308} and "location" in resp.headers:
                    next_url = urljoin(current, resp.headers["location"])
                    if not is_safe_public_url(next_url):
                        break
                    current = next_url
                    hops.append(current)
                else:
                    break

    cleaned, removed = strip_tracking_params(current)
    return {
        "original": url,
        "expanded": current,
        "cleaned": cleaned,
        "removed_params": removed,
        "hops": len(hops) - 1,
    }


def strip_exif_from_bytes(image_bytes: bytes) -> tuple[bytes, list[str], str]:
    """Strip EXIF and auxiliary metadata from an image by rebuilding pixel data."""
    with Image.open(BytesIO(image_bytes)) as img:
        found_tags: list[str] = []
        exif = img.getexif()
        if exif:
            for tag_id, value in exif.items():
                tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))
                found_tags.append(str(tag_name))

        for key in img.info:
            if key not in {"icc_profile"} and key not in found_tags:
                found_tags.append(str(key))

        fmt = (img.format or "PNG").upper()
        if fmt not in {"JPEG", "PNG", "WEBP"}:
            fmt = "PNG"

        clean_img = Image.new(img.mode, img.size)
        clean_img.putdata(list(img.getdata()))
        if fmt == "JPEG" and clean_img.mode in {"RGBA", "P", "LA"}:
            clean_img = clean_img.convert("RGB")

        out = BytesIO()
        save_kwargs = {"quality": 95} if fmt == "JPEG" else {}
        clean_img.save(out, format=fmt, **save_kwargs)
        ext = "jpg" if fmt == "JPEG" else fmt.lower()
        return out.getvalue(), found_tags[:20], ext


def generate_password(length: int = 16) -> str:
    length = max(8, min(length, 64))
    upper = string.ascii_uppercase
    lower = string.ascii_lowercase
    digits = string.digits
    symbols = "!@#$%^&*()-_=+[]{}"
    all_chars = upper + lower + digits + symbols

    chars = [
        secrets.choice(upper),
        secrets.choice(lower),
        secrets.choice(digits),
        secrets.choice(symbols),
    ] + [secrets.choice(all_chars) for _ in range(length - 4)]

    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)


def generate_passphrase(word_count: int = 4) -> str:
    word_count = max(3, min(word_count, 8))
    return "-".join(secrets.choice(PASSPHRASE_WORDS) for _ in range(word_count))
