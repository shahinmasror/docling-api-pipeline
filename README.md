# 🚀 Ultimate Docling + Playwright Anti-Bot API Pipeline

A production-ready, high-performance FastAPI backend designed to extract structured Markdown from almost anything—PDFs, Word Documents, Excel Sheets, Images (OCR), Raw Strings, ZIP archives, and even **JavaScript-heavy, dynamic websites protected by anti-bot walls (like Cloudflare)**.

Powered by **IBM's Docling** for high-fidelity document parsing and **Playwright Stealth** for human-like web scraping.

---

## ✨ Features

- **🌐 Dynamic Web Scraping (Anti-Bot Bypass):** Uses Playwright's new headless mechanism (`--headless=new`) combined with `playwright-stealth` to mimic human behavior (random scrolling, delayed actions) and bypass modern bot detection.
- **📄 Advanced Document Parsing:** Deep extraction of text, tables, and layouts from PDF, DOCX, DOC, XLSX, XLS, CSV, and TXT using IBM's Docling.
- **🖼️ Built-in OCR:** Extract clean Markdown directly from images (PNG, JPG, JPEG).
- **📦 Bulk ZIP Extraction:** Upload a ZIP archive, and the pipeline automatically extracts and parses all supported documents inside it.
- **⚡ Async Gateway:** Built with FastAPI, leveraging Python's `async/await` for fast, non-blocking asynchronous operations.

---

## 🛠️ Tech Stack

- **Backend Framework:** FastAPI / Uvicorn
- **Parsing Engine:** Docling (IBM)
- **Automation & Scraping:** Playwright + Playwright Stealth
- **Data & Environment:** NumPy (1.x stable stack), Pandas, Pydantic v2

---

## 🚀 Getting Started

Follow these steps to set up and run the project locally on your machine.

### 1. Clone the Project
```bash
git clone [https://github.com/YOUR_GITHUB_USERNAME/docling-api-pipeline.git](https://github.com/YOUR_GITHUB_USERNAME/docling-api-pipeline.git)
cd docling-api-pipeline