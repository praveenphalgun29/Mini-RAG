sessions = {}

def create_session(session_id: str, chunks: list, index, embeddings: list):
    sessions[session_id] = {
        "chunks": chunks,        # Raw text chunks from the PDF
        "index": index,          # FAISS index built from embeddings
        "embeddings": embeddings, # The actual embedding vectors
        "chat_history": []       
    }

def get_session(session_id: str):
    return sessions.get(session_id, None)

def delete_session(session_id: str):
    if session_id in sessions:
        del sessions[session_id]

def add_to_history(session_id: str, role: str, content: str):
    sessions[session_id]["chat_history"].append({
        "role": role,
        "content": content
    })
