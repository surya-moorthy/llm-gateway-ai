import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, status, HTTPException

from llm_gateway_py.gateway.chat import ChatRequest, ChatResponse
from llm_gateway_py.gateway.client import LLMClient

# @asynccontextmanager
# async def lifespan(app : FastAPI):
#     yield
#     await retry.close()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)

app = FastAPI()

llmclient = LLMClient()

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    start = time.time()
    response = await llmclient.call_llm_with_fallback(req.message)
    
    if response is None:
        raise HTTPException(500, "LLM provider returned no response")

    content = response["choices"][0]["message"]["content"]

    latency = time.time() - start
    return ChatResponse(
        model_used=response["model"],
        latency=latency,
        content=content
    )

@app.post("/health", status_code=status.HTTP_200_OK)
def health_check():
    return {"message" : "ok"}