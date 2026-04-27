# 📄 Arabic Document Intelligence Pipeline

[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)](https://python.org)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.38+-FF4B4B?logo=streamlit&logoColor=white)](https://streamlit.io)
[![OpenAI](https://img.shields.io/badge/OpenAI-GPT--4o--mini-412991?logo=openai&logoColor=white)](https://platform.openai.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

An end-to-end document intelligence system for Arabic documents. Upload scanned images → OCR extracts text → LLM parses structured fields → stored in SQLite → searchable with natural language.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 📷 **Arabic OCR** | EasyOCR with Arabic + English support |
| 🧠 **Smart Extraction** | LLM extracts names, dates, amounts, addresses |
| 💾 **Auto Storage** | SQLite database for all processed documents |
| 🔍 **AI Search** | Ask questions about your documents in Arabic or English |
| 📊 **Dashboard** | Stats and overview of all processed documents |
| 📱 **RTL Support** | Proper right-to-left rendering for Arabic |

---

## 🏗️ Architecture

```
Scanned Document → EasyOCR (Arabic+English)
                       ↓
                  Raw Text
                       ↓
              GPT-4o-mini Field Extraction
                       ↓
          Structured Fields (names, dates, amounts...)
                       ↓
                  SQLite Storage
                       ↓
            Natural Language Search
```

---

## 🚀 Quick Start

### 1. Clone the repo

```bash
git clone https://github.com/misuwafy/arabic-doc-intelligence.git
cd arabic-doc-intelligence
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Configure API key

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key
```

### 4. Run the app

```bash
streamlit run app/main.py
```

Open http://localhost:8501 and upload a document!

---

## 📁 Project Structure

```
arabic-doc-intelligence/
├── app/
│   ├── main.py              # Streamlit UI (3 pages)
│   ├── ocr_engine.py        # Arabic OCR with EasyOCR
│   ├── field_parser.py      # LLM-based field extraction
│   ├── db.py                # SQLite storage layer
│   └── search.py            # AI-powered document search
├── .streamlit/config.toml   # Theme configuration
├── .env.example
├── requirements.txt
└── README.md
```

---

## 🛠️ Tech Stack

- **[EasyOCR](https://github.com/JaidedAI/EasyOCR)** — Arabic + English OCR
- **[OpenAI GPT-4o-mini](https://platform.openai.com)** — Structured field extraction & search
- **[Streamlit](https://streamlit.io)** — Interactive UI with 3 pages
- **[SQLite](https://sqlite.org)** — Lightweight document storage

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

⭐ **If you found this useful, give it a star!**
