from documind.parser import extract_fields


def test_extract_invoice_fields():
    text = """
    TAX INVOICE
    Invoice No: INV-2025-001
    Invoice Date: 21/12/2025
    Due Date: 20/01/2026
    Email: accounts@example.com
    Currency: AED
    Grand Total: AED 1,250.00
    VAT Amount: AED 62.50
    """
    result = extract_fields(text)
    assert result["invoice_number"] == "INV-2025-001"
    assert result["invoice_date"] == "21/12/2025"
    assert result["due_date"] == "20/01/2026"
    assert result["email"] == "accounts@example.com"
    assert result["total_amount"] == "AED 1250.00"
    assert result["vat_amount"] == "AED 62.50"


def test_empty_text_returns_empty_fields():
    result = extract_fields("")
    assert all(value is None for value in result.values())
