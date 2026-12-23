from __future__ import annotations

import re
from decimal import Decimal, InvalidOperation

PATTERNS = {
    "invoice_number": [
        r"(?im)\b(?:invoice|inv)\s*(?:no\.?|number|#|:)\s*[:#-]?\s*([A-Z0-9][A-Z0-9/_-]{2,})",
        r"(?im)\b(?:tax invoice)\s*[:#-]?\s*([A-Z0-9][A-Z0-9/_-]{2,})",
    ],
    "invoice_date": [
        r"(?im)\b(?:invoice date|date of invoice|date)\s*[:#-]?\s*([0-3]?\d[/-][01]?\d[/-](?:\d{4}|\d{2})|\d{4}[/-][01]?\d[/-][0-3]?\d)",
    ],
    "due_date": [
        r"(?im)\b(?:due date|payment due)\s*[:#-]?\s*([0-3]?\d[/-][01]?\d[/-](?:\d{4}|\d{2})|\d{4}[/-][01]?\d[/-][0-3]?\d)",
    ],
    "email": [r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b"],
    "phone": [r"(?im)\b(?:phone|telephone|mobile|tel)\s*(?:no\.?|number)?\s*[:#-]?\s*(\+?[0-9][0-9 () .-]{7,}[0-9])"],
    "currency": [r"(?i)\b(AED|USD|EUR|GBP|INR|SAR|QAR|OMR|KWD)\b"],
    "total_amount": [
        r"(?im)\b(?:grand total|total due|amount due|invoice total|total amount|total)\s*[:\-]?\s*(?:([A-Z]{3})\s*)?([0-9][0-9,]*(?:\.\d{2})?)",
    ],
    "vat_amount": [
        r"(?im)\b(?:vat amount|total vat|vat)\s*[:\-]?\s*(?:([A-Z]{3})\s*)?([0-9][0-9,]*(?:\.\d{2})?)",
    ],
}


def extract_fields(text: str) -> dict:
    """Extract common business-document fields using explainable regex patterns."""
    result = {key: None for key in PATTERNS}
    if not text:
        return result
    for field, patterns in PATTERNS.items():
        for pattern in patterns:
            match = re.search(pattern, text, flags=re.IGNORECASE)
            if match:
                if field in {"total_amount", "vat_amount"}:
                    currency = match.group(1)
                    amount = match.group(2)
                    try:
                        normalized = str(Decimal(amount.replace(",", "")).quantize(Decimal("0.01")))
                    except InvalidOperation:
                        normalized = amount
                    result[field] = f"{currency + ' ' if currency else ''}{normalized}"
                else:
                    result[field] = match.group(1) if match.lastindex else match.group(0)
                break
    return result
