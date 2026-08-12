import httpx
import time

import requests
from basic_ai_api_call.gateway.chat import ChatResponse
from basic_ai_api_call.gateway.config import settings
import random

from basic_ai_api_call.gateway.logger import log_request

RETRYABLE_CODES = {429 , 500, 502, 503, 504}
RETRYABLE_EXCEPTIONS = {
    requests.exceptions.Timeout,
    requests.exceptions.ConnectTimeout
}

class LLMClient:
    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30, http2=True)
        self.base_url : str = "https://openrouter.ai/api/v1/chat/completions"

    def get_random_wait_time(attempt : int, base_delay : float, max_delay : float):
        exponential = min(base_delay * (2 ** attempt), max_delay)
        return random.uniform(0, exponential)

    async def chat(self, messages : list, model : str) -> ChatResponse:
        # handling chat asynchronously 
        model = model or settings.MODEL
        retries = 0
        start = time.time()

        for attempt in range(settings.MAX_RETRIES + 1):
            try:
                response = await self.client.post(
                    self.base_url,
                    json= {
                        "messages" : messages,
                        "model" : model,
                        "max_tokens" : settings.MAX_TOKENS,
                        "temperature" : settings.TEMPERATURE
                    },
                    headers={
                        "Content-type" : "application/json",
                        "Authorization": f"Bearer {settings.LLM_API_KEY}"
                    },
                    timeout=(10,30)
                )
    
                # Non - retryable issues.
                if response.status_code in {400, 401, 403, 404, 422}:
                    error_data = response.json().get("error", {})
                    raise ValueError(
                        f"Non-Retryable issue {response.status_code}"
                        f"{error_data.get('message', 'Unknown error')}"
                    )
    
                # Retryable issues. which are server side issues mostly or rate limit.
                if response.status_code in RETRYABLE_CODES:
                    retry_after = response.headers.get("Retry-After")
                    if retry_after:
                        wait = float(retry_after)
                    else:
                        wait = self.get_random_wait_time(attempt, settings.BASE_DELAY, settings.MAX_DELAYS)
                        print(f"Attempt {attempt + 1} Status {response.status_code}"
                                f"- retrying in {wait:.2f}s...")
                        await time.sleep(wait)
                        last_exception = requests.exceptions.HTTPError(response=response)
                        continue

                response.raise_for_status()

                latency = time.time() - start

                log_request(model_used=model, latency=latency, retries=attempt, response=response.json(), error=None, prompt=messages)

                content = response.json()["choices"][0]["message"]["content"]

                return ChatResponse(
                    model_used=model,
                    latency=latency,
                    retries=retries,
                    content=content
                )
            
            except RETRYABLE_EXCEPTIONS as e:
                if attempt == settings.MAX_DELAYS:
                    raise
    
                wait = self.get_random_wait_time(attempt,settings.BASE_DELAY,settings.MAX_DELAYS)
                print(f"[Attempt {attempt + 1}] {type(e).__name__}"
                        f"-retrying in {wait:.2f}s....")
                await time.sleep(wait)

                log_request(model_used=model, latency=latency, retries=attempt, response=None, error=str(e), prompt=messages)
                last_exception = e 
    
            raise RuntimeError(
                f"API Call failed after {settings.MAX_RETRIES + 1 } attempts."
                f"last error : {last_exception}"
            )
    async def close(self):
        await self.client.aclose()

    