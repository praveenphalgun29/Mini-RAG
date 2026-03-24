# AI Document Chat - Mini RAG System

A full-stack web application that lets users upload a PDF and have a context-aware conversation about its contents using a RAG (Retrieval-Augmented Generation) pipeline.

---

## Architecture

```
Frontend (Next.js) → Backend (FastAPI) → RAG Pipeline
                         ↓
               PDF → Chunks → Embeddings → FAISS
                         ↓
         Question → FAISS Search → Top-4 Chunks
                         ↓
      Prompt → Groq Llama 3.3 70B → Answer
```

---

## Tech Stack

### Backend

* **FastAPI** - REST API framework
* **PyMuPDF** - PDF text extraction
* **sentence-transformers** (`all-MiniLM-L6-v2`) - Local embeddings
* **FAISS** - In-memory vector similarity search
* **Groq API** (`llama-3.3-70b-versatile`)
* **Python-dotenv** - Environment variable management

### Frontend

* **Next.js 16 (TypeScript)** - React framework
* **Plain CSS** - Styling

---

## Features

* Upload any PDF document
* Automatic text extraction, chunking, and vector indexing
* Ask questions - answers generated strictly from document content
* Chat memory maintained within session (last 10 messages)
* Sentence-aware chunking for better retrieval accuracy
* Session reset to upload a new document

---

## Project Structure

```
ai-doc-chat/
├── backend/
│   ├── app/
│   │   ├── main.py            # FastAPI routes
│   │   ├── services.py        # Core RAG logic
│   │   ├── session_store.py   # In-memory session management
│   │   └── models.py          
├── frontend/
│   ├── app/
│   │   ├── page.tsx           # Main page
│   │   ├── layout.tsx         # Root layout
│   │   └── globals.css        # Styles
│   └── components/
│       ├── UploadSection.tsx
│       └── ChatSection.tsx
└── README.md
```

---

## Setup & Run

### Backend

```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

pip install -r requirements.txt

# Create .env file with:
# GROQ_API_KEY=your_key_here

uvicorn app.main:app --reload
```

---

### Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## Access

* Frontend: http://localhost:3000
* Backend API + Swagger Docs: http://localhost:8000/docs

---

## Environment Variables

Create a `.env` file inside `/backend`:

```
GROQ_API_KEY=your_groq_api_key_here
```

Get a free Groq API key at: https://console.groq.com

