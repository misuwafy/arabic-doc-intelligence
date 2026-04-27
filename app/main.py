"""Streamlit UI for Arabic Document Intelligence Pipeline."""

import os
import sys
import json

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from PIL import Image
from dotenv import load_dotenv

from app.ocr_engine import ArabicOCR
from app.field_parser import FieldParser
from app.db import init_db, save_document, get_all_documents, search_documents, get_document_count
from app.search import DocumentSearch

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

init_db()

st.set_page_config(
    page_title="Arabic Doc Intelligence",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- Custom CSS ---
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap');
html, body, [class*="css"] { font-family: 'Inter', sans-serif; }
#MainMenu {visibility: hidden;}
footer {visibility: hidden;}
header {visibility: hidden;}

.rtl-text { direction: rtl; text-align: right; font-size: 1.05em; line-height: 1.8; }

.stat-card {
    background: linear-gradient(135deg, #1a1d29 0%, #252836 100%);
    border-radius: 12px; padding: 20px; text-align: center;
    border: 1px solid rgba(108, 99, 255, 0.15);
}
.stat-card h3 { color: #6C63FF; font-size: 2em; margin: 0; }
.stat-card p { color: #888; font-size: 0.85em; margin: 4px 0 0 0; }

.field-card {
    background: linear-gradient(135deg, #1a1d29 0%, #252836 100%);
    border-radius: 10px; padding: 14px 18px; margin: 6px 0;
    border-left: 4px solid #6C63FF;
}
.field-label { color: #6C63FF; font-weight: 600; font-size: 0.85em; }
.field-value { color: #E0E0E0; font-size: 0.95em; margin-top: 4px; }

.doc-card {
    background: linear-gradient(135deg, #1a1d29 0%, #252836 100%);
    border-radius: 12px; padding: 18px; margin: 8px 0;
    border: 1px solid rgba(108, 99, 255, 0.1);
    transition: transform 0.2s ease;
}
.doc-card:hover { transform: translateY(-2px); }

.pipeline-step {
    background: rgba(108, 99, 255, 0.08);
    border: 1px solid rgba(108, 99, 255, 0.2);
    border-radius: 20px; padding: 8px 16px;
    display: inline-block; margin: 4px; font-size: 0.82em; color: #B8B4FF;
}
</style>
""", unsafe_allow_html=True)

# --- Sidebar ---
with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 20px 0 10px 0;">
        <h1 style="font-size:1.5em; margin:0;
        background: linear-gradient(135deg, #6C63FF, #48CFCB);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;">
        📄 Arabic Doc Intelligence</h1>
        <p style="color:#888; font-size:0.8em; margin-top:4px;">
        OCR → Extract → Store → Search</p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    page = st.radio("Navigate", ["📤 Upload & Process", "📊 Dashboard", "🔍 Search"],
                    label_visibility="collapsed")

    st.markdown("---")
    st.markdown("**Pipeline Steps:**")
    st.markdown("""
    <span class="pipeline-step">1️⃣ OCR</span>
    <span class="pipeline-step">2️⃣ Parse</span>
    <span class="pipeline-step">3️⃣ Store</span>
    <span class="pipeline-step">4️⃣ Search</span>
    """, unsafe_allow_html=True)

    st.markdown("---")
    doc_count = get_document_count()
    st.metric("Documents Processed", doc_count)
    st.caption("Built with EasyOCR + OpenAI + SQLite")

# --- Initialize OCR (cached) ---
@st.cache_resource
def load_ocr():
    return ArabicOCR()

# ===================== UPLOAD & PROCESS PAGE =====================
if page == "📤 Upload & Process":
    st.markdown("## 📤 Upload Arabic Document")
    st.markdown("Upload a scanned document image — the pipeline will OCR it, extract structured fields, and store everything.")

    uploaded = st.file_uploader(
        "Choose an image", type=["png", "jpg", "jpeg", "tiff", "bmp"],
        help="Upload a scanned Arabic document"
    )

    if uploaded:
        image = Image.open(uploaded)

        col1, col2 = st.columns([1, 1])

        with col1:
            st.markdown("### 🖼️ Uploaded Document")
            st.image(image, use_container_width=True)

        with col2:
            st.markdown("### ⚙️ Processing Pipeline")

            # Step 1: OCR
            with st.spinner("1️⃣ Running Arabic OCR..."):
                ocr = load_ocr()
                ocr_result = ocr.extract_text(image)

            st.success(f"✅ OCR Complete — {len(ocr_result['lines'])} lines, "
                       f"{ocr_result['confidence']:.0%} confidence")

            with st.expander("📝 Raw OCR Text", expanded=False):
                st.markdown(f'<div class="rtl-text">{ocr_result["raw_text"]}</div>',
                            unsafe_allow_html=True)

            # Step 2: Field Extraction
            api_key = os.getenv("OPENAI_API_KEY", "")
            if api_key and ocr_result["raw_text"].strip():
                with st.spinner("2️⃣ Extracting structured fields..."):
                    parser = FieldParser(api_key)
                    fields = parser.parse(ocr_result["raw_text"])

                if "error" not in fields:
                    st.success("✅ Fields Extracted")

                    # Step 3: Save to DB
                    doc_id = save_document(
                        uploaded.name,
                        ocr_result["raw_text"],
                        ocr_result["confidence"],
                        fields,
                    )
                    st.success(f"✅ Saved to database (ID: {doc_id})")
                else:
                    st.error(f"Field extraction error: {fields['error']}")
                    fields = {}
            elif not api_key:
                st.warning("⚠️ Set OPENAI_API_KEY in .env for field extraction")
                fields = {}
            else:
                st.info("No text detected in the image.")
                fields = {}

        # Display extracted fields
        if fields and "error" not in fields:
            st.markdown("---")
            st.markdown("## 📋 Extracted Fields")

            fcol1, fcol2, fcol3 = st.columns(3)

            with fcol1:
                st.markdown(f"""<div class="field-card">
                    <div class="field-label">📄 Document Type</div>
                    <div class="field-value">{fields.get('document_type', 'N/A')}
                    ({fields.get('document_type_ar', '')})</div>
                </div>""", unsafe_allow_html=True)

                if fields.get("names"):
                    st.markdown(f"""<div class="field-card">
                        <div class="field-label">👤 Names</div>
                        <div class="field-value rtl-text">{'<br>'.join(fields['names'])}</div>
                    </div>""", unsafe_allow_html=True)

            with fcol2:
                if fields.get("dates"):
                    st.markdown(f"""<div class="field-card">
                        <div class="field-label">📅 Dates</div>
                        <div class="field-value">{'<br>'.join(fields['dates'])}</div>
                    </div>""", unsafe_allow_html=True)

                if fields.get("amounts"):
                    st.markdown(f"""<div class="field-card">
                        <div class="field-label">💰 Amounts</div>
                        <div class="field-value">{'<br>'.join(fields['amounts'])}</div>
                    </div>""", unsafe_allow_html=True)

            with fcol3:
                if fields.get("addresses"):
                    st.markdown(f"""<div class="field-card">
                        <div class="field-label">📍 Addresses</div>
                        <div class="field-value rtl-text">{'<br>'.join(fields['addresses'])}</div>
                    </div>""", unsafe_allow_html=True)

                if fields.get("phone_numbers"):
                    st.markdown(f"""<div class="field-card">
                        <div class="field-label">📞 Phone Numbers</div>
                        <div class="field-value">{'<br>'.join(fields['phone_numbers'])}</div>
                    </div>""", unsafe_allow_html=True)

            # Summaries
            st.markdown("### 📝 Summaries")
            scol1, scol2 = st.columns(2)
            with scol1:
                st.markdown(f"""<div class="field-card">
                    <div class="field-label">🇸🇦 Arabic Summary</div>
                    <div class="field-value rtl-text">{fields.get('summary_ar', 'N/A')}</div>
                </div>""", unsafe_allow_html=True)
            with scol2:
                st.markdown(f"""<div class="field-card">
                    <div class="field-label">🇬🇧 English Summary</div>
                    <div class="field-value">{fields.get('summary_en', 'N/A')}</div>
                </div>""", unsafe_allow_html=True)

# ===================== DASHBOARD PAGE =====================
elif page == "📊 Dashboard":
    st.markdown("## 📊 Document Dashboard")

    docs = get_all_documents()

    if not docs:
        st.info("No documents processed yet. Go to Upload & Process to get started!")
    else:
        # Stats row
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""<div class="stat-card">
                <h3>{len(docs)}</h3><p>Total Documents</p>
            </div>""", unsafe_allow_html=True)
        with col2:
            avg_conf = sum(d["ocr_confidence"] or 0 for d in docs) / len(docs)
            st.markdown(f"""<div class="stat-card">
                <h3>{avg_conf:.0%}</h3><p>Avg OCR Confidence</p>
            </div>""", unsafe_allow_html=True)
        with col3:
            types = set(d["document_type"] for d in docs if d["document_type"])
            st.markdown(f"""<div class="stat-card">
                <h3>{len(types)}</h3><p>Document Types</p>
            </div>""", unsafe_allow_html=True)
        with col4:
            total_names = sum(
                len(json.loads(d["names"])) for d in docs if d["names"]
            )
            st.markdown(f"""<div class="stat-card">
                <h3>{total_names}</h3><p>Names Extracted</p>
            </div>""", unsafe_allow_html=True)

        st.markdown("---")

        # Document list
        for doc in docs:
            fields = json.loads(doc["all_fields"]) if doc["all_fields"] else {}
            st.markdown(f"""<div class="doc-card">
                <strong>📄 {doc['filename']}</strong>
                <span style="color:#888; float:right; font-size:0.8em;">{doc['created_at']}</span><br>
                <span style="color:#6C63FF;">{doc['document_type'] or 'Unknown'}</span>
                &nbsp;|&nbsp; OCR: {(doc['ocr_confidence'] or 0):.0%}<br>
                <span style="color:#999; font-size:0.85em;">
                {doc['summary_en'] or doc['raw_text'][:100] + '...'}
                </span>
            </div>""", unsafe_allow_html=True)

            with st.expander(f"Details: {doc['filename']}", expanded=False):
                st.json(fields)

# ===================== SEARCH PAGE =====================
elif page == "🔍 Search":
    st.markdown("## 🔍 Search Documents")
    st.markdown("Ask questions about your processed documents in Arabic or English.")

    query = st.text_input("🔎 Ask a question...",
                          placeholder="e.g., ما هي الفواتير التي تحتوي على مبالغ؟")

    if query:
        api_key = os.getenv("OPENAI_API_KEY", "")
        if not api_key:
            st.error("⚠️ Set OPENAI_API_KEY in .env for search")
        else:
            # Quick text search
            text_results = search_documents(query)
            if text_results:
                st.markdown(f"**Found {len(text_results)} matching document(s)**")

            # AI-powered search
            with st.spinner("🤔 Searching with AI..."):
                searcher = DocumentSearch(api_key)
                answer = searcher.query(query)

            if any("\u0600" <= c <= "\u06FF" for c in answer):
                st.markdown(f'<div class="rtl-text">{answer}</div>',
                            unsafe_allow_html=True)
            else:
                st.markdown(answer)

            if text_results:
                st.markdown("---")
                st.markdown("### 📄 Matching Documents")
                for doc in text_results:
                    st.markdown(f"""<div class="doc-card">
                        <strong>📄 {doc['filename']}</strong>
                        <span style="color:#6C63FF;"> — {doc['document_type'] or 'Unknown'}</span><br>
                        <span style="color:#999; font-size:0.85em;">
                        {doc['summary_en'] or doc['raw_text'][:150] + '...'}
                        </span>
                    </div>""", unsafe_allow_html=True)
