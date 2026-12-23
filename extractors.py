from __future__ import annotations

import io
from pathlib import Path

SUPPORTED = {".pdf", ".docx", ".txt", ".png", ".jpg", ".jpeg"}


def extract_document(filename: str, content: bytes) -> dict:
    """Extract text from a supported document. OCR is attempted for image-only PDFs."""
    suffix = Path(filename).suffix.lower()
    if suffix not in SUPPORTED:
        raise ValueError(f"Unsupported file type: {suffix or 'unknown'}")

    if suffix == ".txt":
        return {"text": content.decode("utf-8", errors="replace"), "pages": 1}
    if suffix == ".docx":
        from docx import Document
        document = Document(io.BytesIO(content))
        paragraphs = [p.text for p in document.paragraphs if p.text.strip()]
        for table in document.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text.strip() for cell in row.cells))
        return {"text": "\n".join(paragraphs), "pages": 1}
    if suffix in {".png", ".jpg", ".jpeg"}:
        return {"text": _ocr_image(content), "pages": 1}
    if suffix == ".pdf":
        return _extract_pdf(content)
    raise ValueError("Unsupported file type")


def _extract_pdf(content: bytes) -> dict:
    import fitz
    doc = fitz.open(stream=content, filetype="pdf")
    page_text = [page.get_text("text") for page in doc]
    text = "\n".join(page_text).strip()
    page_count = len(doc)
    if len(text) < 30:
        try:
            from PIL import Image
            import pytesseract
            ocr_pages = []
            for page in doc:
                pix = page.get_pixmap(matrix=fitz.Matrix(2, 2), alpha=False)
                image = Image.open(io.BytesIO(pix.tobytes("png")))
                ocr_pages.append(pytesseract.image_to_string(image))
            ocr_text = "\n".join(ocr_pages).strip()
            if ocr_text:
                return {"text": ocr_text, "pages": page_count}
            return {"text": text, "pages": page_count, "warning": "No readable text found. Check OCR/Tesseract installation for scanned PDFs."}
        except Exception as exc:
            return {"text": text, "pages": page_count, "warning": f"PDF text layer was empty and OCR could not run: {exc}"}
    return {"text": text, "pages": page_count}


def _ocr_image(content: bytes) -> str:
    from PIL import Image
    import pytesseract
    image = Image.open(io.BytesIO(content))
    return pytesseract.image_to_string(image)
