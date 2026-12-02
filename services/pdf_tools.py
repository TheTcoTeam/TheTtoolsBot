"""PDF metadata scrubbing, text extraction, and Photo/PDF merging using pypdf + Pillow."""

from io import BytesIO
import os
from pathlib import Path
import shutil
import time
from PIL import Image
from pypdf import PdfReader, PdfWriter

MERGE_BASE = Path("/tmp/ttools_merge" if os.name != "nt" else os.path.join(os.environ.get("TEMP", "."), "ttools_merge"))


def strip_pdf_metadata(pdf_bytes: bytes) -> tuple[bytes, dict[str, str]]:
    """Remove document metadata from a PDF and return (clean_bytes, removed_metadata)."""
    reader = PdfReader(BytesIO(pdf_bytes))
    removed: dict[str, str] = {}
    if reader.metadata:
        for k, v in reader.metadata.items():
            key_str = str(k).lstrip("/")
            val_str = str(v).strip()
            if val_str:
                removed[key_str] = val_str[:80]

    writer = PdfWriter()
    for page in reader.pages:
        writer.add_page(page)
    # Clear default /Producer and any user metadata
    writer._info = None

    out = BytesIO()
    writer.write(out)
    return out.getvalue(), removed


def extract_pdf_text(pdf_bytes: bytes, max_chars: int = 3500) -> tuple[str, int]:
    """Extract readable text from a PDF and return (text, page_count)."""
    reader = PdfReader(BytesIO(pdf_bytes))
    page_count = len(reader.pages)
    chunks: list[str] = []
    total_len = 0
    for page in reader.pages:
        txt = (page.extract_text() or "").strip()
        if txt:
            chunks.append(txt)
            total_len += len(txt)
            if total_len >= max_chars:
                break
    combined = "\n\n".join(chunks).strip()
    return combined[:max_chars], page_count


def merge_items_to_pdf(items: list[tuple[str, bytes]]) -> bytes:
    """Merge a list of ('image'|'pdf', raw_bytes) items into a single PDF."""
    if not items:
        raise ValueError("No photos or PDFs in merge queue.")

    writer = PdfWriter()
    for kind, raw in items:
        if kind == "pdf":
            reader = PdfReader(BytesIO(raw))
            for page in reader.pages:
                writer.add_page(page)
        elif kind == "image":
            with Image.open(BytesIO(raw)) as img:
                rgb = img.convert("RGB")
                img_pdf_buf = BytesIO()
                rgb.save(img_pdf_buf, format="PDF", resolution=150.0)
                img_reader = PdfReader(BytesIO(img_pdf_buf.getvalue()))
                for page in img_reader.pages:
                    writer.add_page(page)

    writer._info = None
    out = BytesIO()
    writer.write(out)
    return out.getvalue()


def add_merge_item(chat_id: int, kind: str, raw: bytes) -> int:
    """Save a queued photo or PDF to disk for merging and return current count."""
    folder = MERGE_BASE / str(chat_id)
    folder.mkdir(parents=True, exist_ok=True)
    existing = sorted(folder.iterdir())
    if len(existing) >= 20:
        raise ValueError("Maximum 20 items per merged PDF.")
    ext = "pdf" if kind == "pdf" else "img"
    fname = f"{int(time.time() * 1000)}_{len(existing):02d}.{ext}"
    (folder / fname).write_bytes(raw)
    return len(existing) + 1


def pop_merge_items(chat_id: int) -> list[tuple[str, bytes]]:
    """Load and clear all queued merge items for chat_id."""
    folder = MERGE_BASE / str(chat_id)
    if not folder.exists():
        return []
    items: list[tuple[str, bytes]] = []
    for path in sorted(folder.iterdir()):
        kind = "pdf" if path.suffix == ".pdf" else "image"
        items.append((kind, path.read_bytes()))
    shutil.rmtree(folder, ignore_errors=True)
    return items


def clear_merge_items(chat_id: int) -> None:
    folder = MERGE_BASE / str(chat_id)
    if folder.exists():
        shutil.rmtree(folder, ignore_errors=True)
