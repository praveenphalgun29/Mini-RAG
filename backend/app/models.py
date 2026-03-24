from pydantic import BaseModel
from typing import Optional

# Response after uploading a PDF
class UploadResponse(BaseModel):
    session_id: str
    message: str
    total_chunks: int      

# Request body for chat
class ChatRequest(BaseModel):
    session_id: str
    question: str

# Response for chat
class ChatResponse(BaseModel):
    answer: str
    session_id: str
