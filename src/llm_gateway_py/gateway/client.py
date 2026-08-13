import httpx
import logging
from llm_gateway_py.gateway.config import ConfigSettings
from llm_gateway_py.gateway.circuit_breaker import CircuitBreaker

settings = ConfigSettings()

class LLMClient:
    def __init__(self):
        self.clients = {
            "openai" : httpx.AsyncClient(
                        base_url="https://openrouter.ai/api/v1",
                        headers={"Authorization" : f"Bearer {settings.LLM_API_KEY}"},
                        timeout=6.0
                    ),
            "google" : httpx.AsyncClient(
                base_url="https://openrouter.ai/api/v1",
                headers={"Authorization" : f"Bearer {settings.LLM_API_KEY}"},
                timeout=6.0
            )
        }

        self.breakers = {
            "openai" : CircuitBreaker(),
            "google" : CircuitBreaker()
        }

        self.models = [
            {"name" : "openai/gpt-oss-20b:free", "provider" : "openai"},
            {"name" : "google/gemma-4-31b-it:free", "provider" : "google"}
        ]

    async def call_llm_with_fallback(self,message : str):
        for model_config in self.models:
            model = model_config["name"]
            provider = model_config["provider"]
            breaker = self.breakers[provider]
            client = self.clients[provider]
 
            try:
                logging.info("Trying model: %s", model)
                result = await self._try_model(model, client, breaker, provider, message)
                logging.info("Model succeeded: %s", model)
                return {**result, "model" : model, "provider" : provider}
            
            except Exception:
                logging.exception("LLM call failed for model: %s", model)
                continue

        logging.error("All LLM models failed")
        return None

    async def _try_model(self, model_name : str, client : httpx.AsyncClient, breaker : CircuitBreaker, provider : str, message : str):
        async def make_request():
           response = await client.post(
               url="/chat/completions"
               ,
               json={
                   "model" : model_name,
                   "messages" : [
                       {
                           "role" : "user",
                           "content" : message
                       }
                   ]
               },
               timeout=30
           )

           response.raise_for_status()
           return response.json()

        return await breaker.call(make_request)