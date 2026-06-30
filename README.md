# EduRAG — Intelligent Course Q&A & Quiz Assistant

<div align="center">

**A Retrieval-Augmented Generation (RAG) system for personalized learning and knowledge management**

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![LangChain](https://img.shields.io/badge/LangChain-0.3-orange.svg)](https://www.langchain.com/)
[![ChromaDB](https://img.shields.io/badge/ChromaDB-0.5-purple.svg)](https://www.trychroma.com/)
[![BGE](https://img.shields.io/badge/Embedding-BGE--zh-red.svg)](https://huggingface.co/BAAI/bge-small-zh-v1.5)
[![License](https://img.shields.io/badge/License-MIT-lightgrey.svg)](LICENSE)

</div>

---

## Overview

EduRAG is an end-to-end **RAG (Retrieval-Augmented Generation)** application that transforms static course materials into an interactive, queryable knowledge base. Built as part of the *AI Application Project Training* course at Hefei University of Technology, it demonstrates the complete pipeline from document ingestion to intelligent response generation.

### Core Capabilities

- 📚 **Multi-Course Knowledge Base** — Auto-discovers courses from the file system; one collection per course in ChromaDB ensures strict knowledge isolation
- 🔍 **Semantic Retrieval Pipeline** — Dense vector search (BGE Chinese-optimized embeddings) + metadata filtering + keyword re-ranking
- 💬 **Context-Grounded Q&A** — LLM responses are strictly grounded in retrieved document chunks with inline source citations
- 📝 **Automated Quiz Generation** — Generates multiple-choice, true/false, and short-answer questions with configurable difficulty
- 🌐 **Full-Stack Web Application** — FastAPI RESTful backend + vanilla HTML/CSS/JS frontend
- 📂 **Multi-Format Document Support** — PDF, PPTX, DOCX, TXT, Markdown

---

## Architecture

```
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│   Document   │────▶│    Text      │────▶│  Embedding   │
│   Loader     │     │   Splitter   │     │  (BGE-zh)    │
│ PDF/PPTX/DOCX│     │ Chinese-aware│     │   512 dim    │
└──────────────┘     └──────────────┘     └──────┬───────┘
                                                  │
                                                  ▼
┌──────────────┐     ┌──────────────┐     ┌──────────────┐
│  LLM (GLM-4) │◀────│   Retriever  │◀────│   ChromaDB   │
│  Answer Gen  │     │ Filter+Rerank│     │  Vector DB   │
└──────┬───────┘     └──────────────┘     └──────────────┘
       │
       ▼
┌──────────────┐
│  FastAPI      │
│  REST API     │
└──────┬───────┘
       │
       ▼
┌──────────────┐
│  Web Frontend │
│ HTML/CSS/JS   │
└──────────────┘
```

### Retrieval Pipeline (4-Stage)

| Stage | Description |
|-------|-------------|
| **Broad Retrieval** | Cosine similarity search in ChromaDB, fetching top-15 candidates |
| **Metadata Filtering** | Regex-extracted chapter numbers + topic keywords for precise scoping |
| **Re-ranking** | Composite scoring: vector similarity + keyword bonus + chapter matching |
| **Context Assembly** | Top-5 chunks formatted with source annotations fed to LLM |

---

## Tech Stack

| Layer | Technology | Rationale |
|-------|-----------|-----------|
| **Embedding Model** | `BAAI/bge-small-zh-v1.5` (512-dim) | Top-performing Chinese embedding model on C-MTEB benchmark |
| **Vector Database** | ChromaDB (cosine similarity) | Lightweight, persistent, zero-configuration |
| **LLM** | Zhipu AI GLM-4-Flash | OpenAI-compatible API, free tier available |
| **Backend Framework** | FastAPI + Uvicorn | Async support, auto-generated OpenAPI docs |
| **Frontend** | Vanilla HTML/CSS/JavaScript | Zero build step, responsive design |
| **Document Parsing** | PyPDFium2, python-pptx, Unstructured | Multi-format support with metadata extraction |
| **Chinese NLP** | jieba (word segmentation) | Tokenization for keyword extraction |

---

## Project Structure

```
EduRAG/
├── src/
│   ├── config.py              # Auto-discover courses, global settings
│   ├── document_loader.py     # Multi-format loader (PDF/PPTX/DOCX/TXT/MD)
│   ├── text_splitter.py       # Chinese semantic chunking
│   ├── embedding.py           # BGE model wrapper (asymmetric query/doc encoding)
│   ├── vector_store.py        # ChromaDB CRUD + multi-collection management
│   ├── retriever.py           # 4-stage retrieval with chapter filtering
│   ├── generator.py           # LLM answer generation with source grounding
│   ├── quiz_generator.py      # Auto quiz generation (MCQ/TF/SAQ)
│   ├── server.py              # FastAPI REST API endpoints
│   └── models.py              # Pydantic request/response schemas
├── static/                    # Frontend (SPA, no build step)
│   ├── index.html
│   ├── style.css
│   └── app.js
├── data/                      # Course materials (auto-discovered)
├── run.py                     # Entry point (one-click launch)
├── download_models.py         # Model download script (mirror fallback)
└── requirements.txt
```

---

## Quick Start

```bash
# 1. Setup environment
python -m venv venv
venv\Scripts\activate          # Windows
pip install -r requirements.txt

# 2. Download Chinese embedding model
python download_models.py

# 3. Add course materials
#    Create a folder under data/ (e.g., data/my_course/)
#    Place your PDF/PPTX files inside — auto-detected as a new course!

# 4. Launch
python run.py                  # Opens browser at http://127.0.0.1:8000
```

---

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| `GET` | `/api/courses` | List all courses with knowledge base status |
| `POST` | `/api/chat` | Submit a query, receive AI answer with source citations |
| `POST` | `/api/quiz` | Generate quiz (configurable: type, count, difficulty) |
| `POST` | `/api/upload/{course}` | Upload a document to a specific course |
| `POST` | `/api/build/{course}` | Rebuild knowledge base for a course |
| `GET` | `/docs` | Interactive Swagger API documentation |

---

## Key Technical Highlights

- **Asymmetric Embedding**: Queries are encoded with BGE instruction prefix, documents are encoded plain — a proven strategy for improving retrieval relevance
- **Chinese-Aware Chunking**: Separator priority — paragraph → newline → `。` → `！` → `？` → `；` → `，` — ensures semantic completeness of each chunk
- **Course Isolation**: Each course gets its own ChromaDB collection, preventing cross-contamination in multi-course deployments
- **Metadata-Enriched Retrieval**: Chapter numbers extracted from filenames and topic keywords from queries enable precise filtering before the LLM call
- **Graceful Degradation**: Falls back to English embedding model if Chinese model is unavailable; ModelScope mirror for model downloads where HuggingFace is inaccessible
