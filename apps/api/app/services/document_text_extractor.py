from io import BytesIO
from pathlib import Path
import re


def _normalize_whitespace(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def is_readable_text(text: str) -> bool:
    if not text:
        return False

    sample = text[:4000]
    if len(sample) < 40:
        return False

    lowered = sample.lower()
    if lowered.startswith("%pdf-") or ("endobj" in lowered and " obj" in lowered and "/type" in lowered):
        return False

    printable = sum(1 for char in sample if char.isprintable() or char.isspace())
    letters = sum(1 for char in sample if char.isalpha())

    printable_ratio = printable / len(sample)
    letter_ratio = letters / len(sample)

    return printable_ratio >= 0.90 and letter_ratio >= 0.10


def _extract_pdf_text_relaxed(content: bytes) -> str:
    from pypdf import PdfReader

    reader = PdfReader(BytesIO(content), strict=False)
    if reader.is_encrypted:
        try:
            reader.decrypt("")
        except Exception:
            return ""

    return "\n".join((page.extract_text() or "") for page in reader.pages)


def _extract_text_like_segments(content: bytes) -> str:
    decoded = content.decode("latin-1", errors="ignore")
    segments = re.findall(r"[A-Za-z][A-Za-z0-9 ,.;:()\-_/]{25,}", decoded)
    if not segments:
        return ""
    return "\n".join(segments[:200])


def extract_readable_text(filename: str, content: bytes) -> str:
    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        try:
            text = _extract_pdf_text_relaxed(content)
        except Exception as exc:
            raise ValueError(
                "Could not parse PDF content. Please upload a valid text-based PDF."
            ) from exc

        if not is_readable_text(_normalize_whitespace(text)):
            text = _extract_text_like_segments(content)
    else:
        text = content.decode("utf-8", errors="ignore")

    normalized = _normalize_whitespace(text)
    if not is_readable_text(normalized):
        raise ValueError(
            "Could not extract readable text from document. "
            "Please upload a clearer text/PDF file with selectable text. "
            "Scanned/image-only PDFs are not supported yet."
        )

    return normalized


def get_processed_text_path(document_id: str) -> Path:
    processed_dir = Path("storage/processed")
    processed_dir.mkdir(parents=True, exist_ok=True)
    return processed_dir / f"{document_id}.txt"


def load_or_extract_document_text(document_id: str, original_filename: str, raw_path: Path) -> str:
    processed_path = get_processed_text_path(document_id)

    if processed_path.exists():
        processed_text = processed_path.read_text(encoding="utf-8", errors="ignore")
        if is_readable_text(processed_text):
            return _normalize_whitespace(processed_text)

    if not raw_path.exists():
        raise ValueError("Uploaded document file is missing. Please upload again.")

    extracted = extract_readable_text(original_filename, raw_path.read_bytes())
    processed_path.write_text(extracted, encoding="utf-8")
    return extracted
