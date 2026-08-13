
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, status

from llm_gateway_py.gateway.chat import ChatRequest, ChatResponse
from llm_gateway_py.gateway.client import LLMClient

# @asynccontextmanager
# async def lifespan(app : FastAPI):
#     yield
#     await retry.close()

app = FastAPI()

llmclient = LLMClient()

@app.post("/chat", response_model=ChatResponse)
async def chat(req: ChatRequest):
    start = time.time()
    response = await llmclient.call_llm_with_fallback(req.message)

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