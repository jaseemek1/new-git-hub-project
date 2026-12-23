from __future__ import annotations

import io
import json
from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from documind.extractors import extract_document
from documind.parser import extract_fields

st.set_page_config(
    page_title="DocuMind — Document Intelligence",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');
:root { --ink:#172033; --muted:#748097; --line:#e8edf4; --brand:#6258e8; --soft:#f5f6ff; }
html, body, [class*="css"] { font-family:'DM Sans',sans-serif; }
.stApp { background:linear-gradient(180deg,#f8f9ff 0%,#ffffff 340px); color:var(--ink); }
.block-container { padding-top:1.8rem; max-width:1450px; }
h1,h2,h3 { font-family:'Manrope',sans-serif; letter-spacing:-.035em; color:var(--ink); }
.hero { padding:28px 32px; border:1px solid #e7e9fb; border-radius:24px;
        background:radial-gradient(circle at 90% 15%,#e7e4ff 0,transparent 30%),linear-gradient(120deg,#fff,#f7f6ff);
        margin-bottom:22px; }
.eyebrow { color:#6258e8; font-weight:700; font-size:.76rem; letter-spacing:.12em; text-transform:uppercase; }
.hero h1 { font-size:2.5rem; margin:.35rem 0 .4rem; }
.hero p { color:#68738a; font-size:1.02rem; margin:0; max-width:720px; }
.metric { background:#fff; border:1px solid var(--line); border-radius:17px; padding:17px 18px; }
.metric-label { color:#7b8497; font-size:.8rem; font-weight:600; }
.metric-value { font-family:'Manrope'; font-size:1.7rem; font-weight:800; margin-top:3px; }
.panel { background:white; border:1px solid var(--line); border-radius:18px; padding:20px; }
.small-muted { color:#7b8497; font-size:.86rem; }
div[data-testid="stFileUploader"] { background:white; border:1px dashed #c9c9ee; border-radius:16px; padding:12px; }
.stButton>button, .stDownloadButton>button { border-radius:11px; font-weight:700; min-height:2.7rem; }
.stButton>button[kind="primary"] { background:#6258e8; border-color:#6258e8; }
section[data-testid="stSidebar"] { background:#fbfbff; border-right:1px solid #eceef5; }
section[data-testid="stSidebar"] .block-container { padding-top:2rem; }
div[data-testid="stExpander"] { border:1px solid var(--line); border-radius:12px; }
[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:12px; overflow:hidden; }
</style>
""", unsafe_allow_html=True)

if "documents" not in st.session_state:
    st.session_state.documents = []

with st.sidebar:
    st.markdown("## 🧠 DocuMind")
    st.caption("Document intelligence, kept simple.")
    st.divider()
    st.markdown("**WORKSPACE**")
    st.markdown("📄  Document library")
    st.markdown("🔎  Field extraction")
    st.markdown("📤  Export center")
    st.divider()
    st.markdown("**Privacy first**")
    st.caption("Files are processed in this running app session. This starter version does not upload documents to a third-party AI service.")
    st.caption("For scanned PDFs/images, install Tesseract OCR on your computer.")
    st.divider()
    if st.button("Clear workspace", use_container_width=True):
        st.session_state.documents = []
        st.rerun()

st.markdown("""
<div class="hero">
  <div class="eyebrow">DOCUMENT INTELLIGENCE WORKSPACE</div>
  <h1>Turn documents into <span style="color:#6258e8">useful data.</span></h1>
  <p>Extract text, identify common business fields, review results and export structured data — all from one clean workspace.</p>
</div>
""", unsafe_allow_html=True)

left, right = st.columns([1.25, .75], gap="large")
with left:
    st.markdown("### Add documents")
    st.markdown('<p class="small-muted">Upload PDF, DOCX, TXT, PNG or JPG files. You can process multiple files together.</p>', unsafe_allow_html=True)
    uploads = st.file_uploader(
        "Choose files",
        type=["pdf", "docx", "txt", "png", "jpg", "jpeg"],
        accept_multiple_files=True,
        label_visibility="collapsed",
    )
    process = st.button("✨  Process documents", type="primary", disabled=not uploads, use_container_width=True)
with right:
    st.markdown("### What DocuMind extracts")
    st.markdown("""
    <div class="panel">
      <p>📌 <b>Document metadata</b><br><span class="small-muted">File name, type and page count</span></p>
      <p>🧾 <b>Business fields</b><br><span class="small-muted">Invoice number, dates, currency, totals, email and phone</span></p>
      <p>🔤 <b>Full text</b><br><span class="small-muted">Searchable text from supported documents</span></p>
      <p style="margin-bottom:0">📊 <b>Exports</b><br><span class="small-muted">Excel, CSV and JSON</span></p>
    </div>
    """, unsafe_allow_html=True)

if process and uploads:
    progress = st.progress(0, text="Preparing documents…")
    new_docs = []
    for i, upload in enumerate(uploads):
        try:
            content = upload.getvalue()
            extracted = extract_document(upload.name, content)
            fields = extract_fields(extracted["text"])
            new_docs.append({
                "name": upload.name,
                "type": Path(upload.name).suffix.lower().lstrip(".").upper(),
                "pages": extracted["pages"],
                "text": extracted["text"],
                "fields": fields,
                "processed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "warning": extracted.get("warning", ""),
            })
        except Exception as exc:
            new_docs.append({
                "name": upload.name, "type": Path(upload.name).suffix.lower().lstrip(".").upper(),
                "pages": 0, "text": "", "fields": {}, "processed_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "warning": f"Could not process this file: {exc}",
            })
        progress.progress((i + 1) / len(uploads), text=f"Processed {i + 1} of {len(uploads)}")
    existing_names = {d["name"] for d in st.session_state.documents}
    st.session_state.documents.extend(d for d in new_docs if d["name"] not in existing_names)
    progress.empty()
    st.success(f"Finished processing {len(new_docs)} file(s). Review the extracted results below.")

docs = st.session_state.documents
if docs:
    total_pages = sum(d["pages"] for d in docs)
    with_text = sum(bool(d["text"].strip()) for d in docs)
    a, b, c, dcol = st.columns(4)
    for col, label, value in [
        (a, "Documents processed", len(docs)),
        (b, "Pages detected", total_pages),
        (c, "Documents with text", with_text),
        (dcol, "Fields detected", sum(sum(v not in (None, "") for v in x["fields"].values()) for x in docs)),
    ]:
        with col:
            st.markdown(f'<div class="metric"><div class="metric-label">{label}</div><div class="metric-value">{value}</div></div>', unsafe_allow_html=True)

    st.markdown("### Document library")
    overview = pd.DataFrame([{
        "File": x["name"], "Type": x["type"], "Pages": x["pages"],
        "Fields found": sum(v not in (None, "") for v in x["fields"].values()),
        "Status": "Review" if x["text"].strip() else "No text found",
    } for x in docs])
    st.dataframe(overview, use_container_width=True, hide_index=True)

    st.markdown("### Review extracted information")
    selected = st.selectbox("Select a document", range(len(docs)), format_func=lambda i: docs[i]["name"])
    item = docs[selected]
    tab1, tab2, tab3 = st.tabs(["Extracted fields", "Full text", "Processing details"])
    with tab1:
        fields_df = pd.DataFrame([{"Field": k.replace("_", " ").title(), "Extracted value": v or "—"} for k, v in item["fields"].items()])
        st.dataframe(fields_df, use_container_width=True, hide_index=True)
        st.caption("Field extraction uses transparent patterns and heuristics. Always verify values against the original document.")
    with tab2:
        query = st.text_input("Search within extracted text", placeholder="Enter a word or phrase…")
        body = item["text"]
        if query:
            lines = [line for line in body.splitlines() if query.lower() in line.lower()]
            st.text_area("Matching lines", "\n".join(lines) if lines else "No matching lines.", height=240)
        else:
            st.text_area("Document text", body or "No text was extracted.", height=320)
        st.download_button("Download text file", body.encode("utf-8"), file_name=f"{Path(item['name']).stem}.txt", mime="text/plain")
    with tab3:
        st.write({"File": item["name"], "Type": item["type"], "Pages": item["pages"], "Processed at": item["processed_at"]})
        if item["warning"]:
            st.warning(item["warning"])
        else:
            st.info("Processing completed. Check extracted fields and text before relying on the results.")

    st.markdown("### Export results")
    rows = []
    for x in docs:
        row = {"file_name": x["name"], "file_type": x["type"], "pages": x["pages"]}
        row.update(x["fields"])
        rows.append(row)
    export_df = pd.DataFrame(rows)
    e1, e2, e3 = st.columns(3)
    with e1:
        st.download_button("⬇ Excel workbook", data=_excel_bytes(export_df), file_name="documind_results.xlsx",
                           mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet", use_container_width=True)
    with e2:
        st.download_button("⬇ CSV file", data=export_df.to_csv(index=False).encode("utf-8-sig"),
                           file_name="documind_results.csv", mime="text/csv", use_container_width=True)
    with e3:
        payload = json.dumps([{"file_name": x["name"], "fields": x["fields"], "text": x["text"]} for x in docs], indent=2, ensure_ascii=False)
        st.download_button("⬇ JSON file", data=payload.encode("utf-8"), file_name="documind_results.json",
                           mime="application/json", use_container_width=True)
else:
    st.markdown("""
    <div class="panel" style="text-align:center;padding:42px 20px;margin-top:20px">
      <div style="font-size:2.4rem">📂</div>
      <h3>Your document workspace is empty</h3>
      <p class="small-muted">Upload a few documents above and click <b>Process documents</b> to see extracted data here.</p>
    </div>
    """, unsafe_allow_html=True)

st.markdown("<div style='text-align:center;color:#9aa2b2;font-size:.78rem;padding:30px 0 8px'>DocuMind · Open source document intelligence · MIT License</div>", unsafe_allow_html=True)


def _excel_bytes(frame: pd.DataFrame) -> bytes:
    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        frame.to_excel(writer, index=False, sheet_name="Extracted Data")
        ws = writer.sheets["Extracted Data"]
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions
        for column_cells in ws.columns:
            max_len = max(len(str(cell.value or "")) for cell in column_cells)
            ws.column_dimensions[column_cells[0].column_letter].width = min(max(max_len + 2, 14), 42)
    return buffer.getvalue()
