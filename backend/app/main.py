from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from dotenv import load_dotenv
import uuid
from app.models import UploadResponse
from app import session_store
from app.services import (
    extract_text_from_pdf,
    chunk_text,
    generate_embeddings,
    build_faiss_index,
    search_faiss,
    generate_answer
)
from app.models import UploadResponse, ChatRequest, ChatResponse


load_dotenv()

app = FastAPI(
    title="AI Document Chat",
    description="Mini RAG system - Chat with your PDF",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def health_check():
    return {"status": "running", "message": "AI Document Chat API is live"}


@app.post("/upload", response_model=UploadResponse)
async def upload_pdf(file: UploadFile = File(...)):
    # 1. Validate file type
    if not file.filename.endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are accepted")

    # 2. Read file as bytes
    file_bytes = await file.read()

    # 3. Extract text
    text = extract_text_from_pdf(file_bytes)
    if not text.strip():
        raise HTTPException(status_code=400, detail="PDF appears to be empty or unreadable")

    # 4. Chunk the text
    chunks = chunk_text(text)
    
    summary_chunk = f"[Document Overview]: {text[:1000]}"
    chunks = [summary_chunk] + chunks

    # 5. Generate embeddings for all chunks
    embeddings = generate_embeddings(chunks)

    # 6. Build FAISS index from embeddings
    index = build_faiss_index(embeddings)

    # 7. Generate session ID and store everything
    session_id = str(uuid.uuid4())
    session_store.create_session(
        session_id=session_id,
        chunks=chunks,
        index=index,
        embeddings=embeddings
    )

    return UploadResponse(
        session_id=session_id,
        message=f"PDF '{file.filename}' processed successfully",
        total_chunks=len(chunks)
    )

@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    # 1. Validate session exists
    session = session_store.get_session(request.session_id)
    if not session:
        raise HTTPException(
            status_code=404,
            detail="Session not found. Please upload a PDF first."
        )

    # 2. Retrieve top-4 relevant chunks from FAISS
    relevant_chunks = search_faiss(
        index=session["index"],
        query=request.question,
        chunks=session["chunks"],
        k=4
    )

    # 3. Get chat history for this session
    chat_history = session["chat_history"]

    # 4. Generate answer using Gemini
    answer = generate_answer(
        context_chunks=relevant_chunks,
        chat_history=chat_history,
        question=request.question
    )

    # 5. Save both question and answer to session memory
    session_store.add_to_history(request.session_id, "user", request.question)
    session_store.add_to_history(request.session_id, "assistant", answer)

    return ChatResponse(
        answer=answer,
        session_id=request.session_id
    )


@app.delete("/reset/{session_id}")
def reset_session(session_id: str):
    session = session_store.get_session(session_id)
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    session_store.delete_session(session_id)
    return {"message": "Session cleared successfully"}
