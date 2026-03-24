from dotenv import load_dotenv
import fitz  
import os
import fitz
import numpy as np
from sentence_transformers import SentenceTransformer
import faiss

load_dotenv()

# PDF TEXT EXTRACTION 

def extract_text_from_pdf(file_bytes: bytes) -> str:
    """
    Opens PDF from raw bytes and extracts all text
    page by page, joining them with newlines.
    """
    doc = fitz.open(stream=file_bytes, filetype="pdf")
    full_text = ""
    for page in doc:
        full_text += page.get_text() + "\n"
    doc.close()
    return full_text.strip()


# TEXT CHUNKING 

def chunk_text(text: str, chunk_size: int = 500, overlap: int = 50) -> list:
    """
    Sentence-aware chunking
    
    """
    import re

    # Split on sentence endings
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    sentences = [s.strip() for s in sentences if s.strip()]

    chunks = []
    current_chunk = ""

    for sentence in sentences:
        if len(current_chunk) + len(sentence) > chunk_size and current_chunk:
            chunks.append(current_chunk.strip())
            overlap_text = current_chunk[-overlap:] if len(current_chunk) > overlap else current_chunk
            current_chunk = overlap_text + " " + sentence
        else:
            current_chunk += " " + sentence

    if current_chunk.strip():
        chunks.append(current_chunk.strip())

    return chunks


# EMBEDDING MODEL 

embedding_model = SentenceTransformer("all-MiniLM-L6-v2")


# GENERATE EMBEDDINGS 

def generate_embeddings(chunks: list) -> np.ndarray:
    """
    Converts list of text chunks into a 2D numpy array of embeddings.
    
    """
    embeddings = embedding_model.encode(chunks, show_progress_bar=False)
    return np.array(embeddings).astype("float32")


# BUILD FAISS INDEX 

def build_faiss_index(embeddings: np.ndarray) -> faiss.IndexFlatL2:
    """
    Creates a FAISS index and adds all chunk embeddings into it.

    """
    dimension = embeddings.shape[1]  # 384
    index = faiss.IndexFlatL2(dimension)
    index.add(embeddings)            # Add all chunk vectors into the index
    return index


# SEARCH FAISS INDEX 

def search_faiss(index: faiss.IndexFlatL2, query: str, chunks: list, k: int = 4) -> list:
    """
    Embeds the user's question and finds the top-k most similar chunks.
    
    """
    query_embedding = embedding_model.encode([query])
    query_vector = np.array(query_embedding).astype("float32")

    # distances = how far each result is (lower = more similar)
    # indices = positions of top-k chunks in our chunks list
    distances, indices = index.search(query_vector, k)

    # Retrieve actual text for each index found
    results = [chunks[i] for i in indices[0] if i < len(chunks)]
    return results

# GROQ SETUP 

from groq import Groq

groq_client = Groq(api_key=os.getenv("GROQ_API_KEY"))

# PROMPT BUILDER 

def build_prompt(context_chunks: list, chat_history: list, question: str) -> str:
    context = ""
    for i, chunk in enumerate(context_chunks):
        context += f"[Chunk {i+1}]: {chunk}\n\n"

    history_text = ""
    if chat_history:
        for msg in chat_history[-10:]:
            role = "User" if msg["role"] == "user" else "Assistant"
            history_text += f"{role}: {msg['content']}\n"

    prompt = f"""You are a helpful assistant that answers questions strictly based on the provided document context.
If the answer is not found in the context, respond with: "I couldn't find that information in the document."
Do NOT use any outside knowledge. Only use what is in the context below.

--- DOCUMENT CONTEXT ---
{context}
--- END OF CONTEXT ---

--- PREVIOUS CONVERSATION ---
{history_text}
--- END OF CONVERSATION ---

User's Question: {question}

Answer:"""
    return prompt


# GROQ ANSWER GENERATOR 

def generate_answer(context_chunks: list, chat_history: list, question: str) -> str:
    """
    Builds a grounded prompt and sends it to Groq's Llama 3.3 70B model.
    Uses OpenAI-compatible chat completions format.
    """
    prompt = build_prompt(context_chunks, chat_history, question)

    response = groq_client.chat.completions.create(
        model="llama-3.3-70b-versatile",   
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.2,   
        max_tokens=1024
    )
    return response.choices[0].message.content.strip()
