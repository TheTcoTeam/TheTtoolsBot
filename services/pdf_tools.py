"""PDF metadata scrubbing and text extraction using pypdf."""

from io import BytesIO
from pypdf import PdfReader, PdfWriter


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
