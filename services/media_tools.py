"""Media utilities: Telegram 512x512 sticker preparation and image conversion/compression."""

from io import BytesIO
from PIL import Image


def prepare_sticker_png(image_bytes: bytes) -> bytes:
    """Resize an image to fit Telegram static sticker rules (longest side == 512px, PNG RGBA)."""
    with Image.open(BytesIO(image_bytes)) as img:
        rgba = img.convert("RGBA")
        w, h = rgba.size
        if w >= h:
            new_w = 512
            new_h = max(1, round(h * (512 / w)))
        else:
            new_h = 512
            new_w = max(1, round(w * (512 / h)))
        resized = rgba.resize((new_w, new_h), Image.Resampling.LANCZOS)
        out = BytesIO()
        resized.save(out, format="PNG", optimize=True)
        return out.getvalue()


def convert_and_compress_image(
    image_bytes: bytes,
    target_fmt: str = "JPEG",
    quality: int = 75,
    max_dim: int = 1920,
) -> tuple[bytes, int, int, str]:
    """Convert and compress an image to JPEG, PNG, or WEBP."""
    fmt = target_fmt.upper()
    if fmt == "JPG":
        fmt = "JPEG"
    if fmt not in {"JPEG", "PNG", "WEBP"}:
        fmt = "JPEG"

    orig_size = len(image_bytes)
    with Image.open(BytesIO(image_bytes)) as img:
        w, h = img.size
        if max(w, h) > max_dim:
            scale = max_dim / max(w, h)
            img = img.resize((max(1, round(w * scale)), max(1, round(h * scale))), Image.Resampling.LANCZOS)

        if fmt == "JPEG" and img.mode in {"RGBA", "P", "LA"}:
            bg = Image.new("RGB", img.size, (255, 255, 255))
            rgba = img.convert("RGBA")
            bg.paste(rgba, mask=rgba.split()[3])
            img = bg
        elif fmt == "JPEG" and img.mode != "RGB":
            img = img.convert("RGB")

        out = BytesIO()
        if fmt == "JPEG":
            img.save(out, format="JPEG", quality=quality, optimize=True)
            ext = "jpg"
        elif fmt == "WEBP":
            img.save(out, format="WEBP", quality=quality, method=4)
            ext = "webp"
        else:
            img.save(out, format="PNG", optimize=True)
            ext = "png"

    out_bytes = out.getvalue()
    return out_bytes, orig_size, len(out_bytes), ext
