"""QR Code generation (standard & Wi-Fi) and scanning via OpenCV."""

from io import BytesIO
import cv2
import numpy as np
import qrcode


def generate_qr_png(
    data: str,
    fill_color: str = "#0F172A",
    back_color: str = "#FFFFFF",
) -> bytes:
    """Render a crisp PNG QR code from any string payload."""
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=3,
    )
    qr.add_data(data)
    qr.make(fit=True)
    img = qr.make_image(fill_color=fill_color, back_color=back_color).convert("RGB")
    buf = BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _escape_wifi_field(value: str) -> str:
    return (
        value.replace("\\", "\\\\")
        .replace(";", "\\;")
        .replace(",", "\\,")
        .replace(":", "\\:")
    )


def build_wifi_payload(ssid: str, password: str = "", auth: str = "WPA") -> str:
    """Build a standard WIFI: QR payload."""
    auth_upper = auth.upper()
    if auth_upper not in {"WPA", "WEP", "NOPASS"}:
        auth_upper = "WPA"
    if not password:
        auth_upper = "nopass"
    elif auth_upper == "NOPASS":
        auth_upper = "nopass"

    esc_ssid = _escape_wifi_field(ssid)
    esc_pass = _escape_wifi_field(password)
    return f"WIFI:T:{auth_upper};S:{esc_ssid};P:{esc_pass};;"


def decode_qr_from_bytes(image_bytes: bytes) -> list[str]:
    """Decode one or more QR codes from raw image bytes."""
    arr = np.frombuffer(image_bytes, dtype=np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        return []

    detector = cv2.QRCodeDetector()
    results: list[str] = []

    try:
        ok, decoded_info, _, _ = detector.detectAndDecodeMulti(img)
        if ok and decoded_info:
            results = [item for item in decoded_info if item]
    except Exception:
        results = []

    if not results:
        data, _, _ = detector.detectAndDecode(img)
        if data:
            results = [data]

    return results
