# DocuMind — AI-Powered Document Intelligence

DocuMind is an open-source document processing workspace. Upload PDFs, Word documents, text files or images, extract their text, identify common business fields, review the results and export structured data to Excel, CSV or JSON.

> **Privacy-first starter:** document processing runs inside the app process. This version does not send uploaded files to a hosted AI provider. Field extraction uses transparent patterns and heuristics, not a generative AI model.

![DocuMind](https://img.shields.io/badge/Open%20Source-MIT-blue) ![Python](https://img.shields.io/badge/Python-3.10%2B-blue) ![Streamlit](https://img.shields.io/badge/UI-Streamlit-red)

## Features

- **Multiple formats:** PDF, DOCX, TXT, PNG, JPG and JPEG.
- **PDF text extraction:** reads embedded text from digital PDFs.
- **OCR:** Tesseract OCR for scanned PDFs and images.
- **Business field detection:** invoice number, invoice date, due date, email, phone, currency, total amount and VAT amount.
- **Review workspace:** document list, extracted field table and searchable extracted text.
- **Exports:** Excel workbook, CSV and JSON.
- **Local-first:** no external AI API key or cloud account required.

## Preview

Run the app locally to see the dashboard. The interface includes a document upload area, processing metrics, document library, field review tabs and export controls.

## Requirements

- Python 3.10 or newer
- pip
- Tesseract OCR (needed for scanned PDFs and image files)

### Install Tesseract

**Windows:** Install Tesseract OCR using the UB Mannheim Windows installer. If it is not detected automatically, add the Tesseract installation directory to your system `PATH`. Common location:

```text
C:\Program Files\Tesseract-OCR
```

**macOS:**

```bash
brew install tesseract
```

**Ubuntu / Debian:**

```bash
sudo apt update
sudo apt install tesseract-ocr
```

Digital PDFs with a selectable text layer do not require Tesseract.

## Quick start

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/documind.git
cd documind
```

### 2. Create and activate a virtual environment

**Windows PowerShell:**

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**macOS / Linux:**

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Start DocuMind

```bash
streamlit run app.py
```

Your browser should open automatically at `http://localhost:8501`.

## Supported fields

| Field | Example |
|---|---|
| Invoice number | INV-2025-001 |
| Invoice date | 21/12/2025 |
| Due date | 20/01/2026 |
| Email | accounts@example.com |
| Phone | +971 50 123 4567 |
| Currency | AED, USD, EUR, GBP, INR, SAR, QAR, OMR, KWD |
| Total amount | AED 1,250.00 |
| VAT amount | 62.50 |

Extraction is heuristic-based. Real-world invoice layouts vary, so always review the output against the original document. A blank field means the matching pattern was not found; it does not prove that the information is absent.

## Project structure

```text
documind/
├── app.py
├── documind/
│   ├── __init__.py
│   ├── extractors.py
│   └── parser.py
├── tests/
│   └── test_parser.py
├── .env.example
├── .gitignore
├── LICENSE
├── README.md
└── requirements.txt
```

## Run tests

Install the test dependency and run:

```bash
pip install pytest
pytest -q
```

## Privacy and security

- Files are processed in the running Streamlit session.
- This starter app does not intentionally persist uploaded documents to disk.
- Do not expose the app publicly without adding authentication, upload limits, malware scanning, secure session management and deployment hardening.
- If deployed to a server, documents will be processed by that server; local-first behavior only applies when you run it on your own computer.
- Review extracted information before using it for accounting, legal, compliance or other high-impact decisions.

## Limitations

- OCR accuracy depends on scan quality, language, rotation and Tesseract configuration.
- The current parser is designed as a useful starter, not a universal invoice understanding engine.
- Password-protected PDFs are not supported.
- DOCX page count is not reliably available from the document structure, so it is reported as one document unit.
- No hosted LLM is connected in this version.

## Roadmap

- [ ] Configurable OCR languages and image preprocessing
- [ ] Drag-and-drop folder ingestion
- [ ] Custom extraction templates per document type
- [ ] Confidence indicators and field-level source snippets
- [ ] Duplicate-document detection
- [ ] Optional local LLM integration
- [ ] Batch processing and background job queue
- [ ] Authentication and role-based access for team deployments

## Contributing

Issues and pull requests are welcome. For substantial changes, open an issue first to discuss the proposed approach. Please add tests for new extraction behavior and avoid committing real client documents or sensitive data.

## License

MIT. See [LICENSE](LICENSE).
