from pydantic import BaseModel
from typing import Optional

class ChatRequest(BaseModel):
    message : list
    model : Optional[str] = None

class ChatResponse(BaseModel):
    content : str
    latency : float
    retries : int
    model_used : str