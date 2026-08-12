
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI

from basic_ai_api_call.gateway.chat import ChatRequest, ChatResponse
from basic_ai_api_call.gateway.client import LLMClient

@asynccontextmanager
async def lifespan(app : FastAPI):
    yield
    await llmclient.close()

app = FastAPI(lifespan=lifespan)

llmclient = LLMClient()

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    start = time.time()
    result = await llmclient.chat(req.message,req.model)

    return result