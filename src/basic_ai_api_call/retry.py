import os
from dotenv import load_dotenv
import random
import time
import requests

load_dotenv()

RETRYABLE_CODES = {429 , 500, 502, 503, 504}
RETRYABLE_EXCEPTIONS = {
    requests.exceptions.Timeout,
    requests.exceptions.ConnectTimeout
}

last_exception = ""

def get_random_wait_time(attempt : int, base_delay : float, max_delay : float):
    exponential = min(base_delay * (2 ** attempt), max_delay)
    return random.uniform(0, exponential)

def call_llm_with_fallback(
        messages : list, 
        model : str = "openai/gpt-oss-20b:free", 
        max_tokens : int = 100, 
        temperature : float = 0.1, 
        max_retries : int = 4, 
        base_delay : float = 5,
        max_delay : float = 60) -> dict:

    for attempt in range(max_retries + 1):
        try:
            response = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                json= {
                    "messages" : messages,
                    "model" : model,
                    "max_tokens" : max_tokens,
                    "temperature" : temperature
                },
                headers={
                    "Content-type" : "application/json",
                    "Authorization": f"Bearer {os.environ['LLM_API_KEY']}"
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
                    wait = get_random_wait_time(attempt, base_delay, max_delay)
                    print(f"Attempt {attempt + 1} Status {response.status_code}"
                          f"- retrying in {wait:.2f}s...")
                    time.sleep(wait)
                    last_exception = requests.exceptions.HTTPError(response=response)
                    continue
            response.raise_for_status()
            return response.json()
        
        except RETRYABLE_EXCEPTIONS as e:
            if attempt == max_retries:
                raise

            wait = get_random_wait_time(attempt,base_delay,max_delay)
            print(f"[Attempt {attempt + 1}] {type(e).__name__}"
                  f"-retrying in {wait:.2f}s....")
            time.sleep(wait)
            last_exception = e 

        raise RuntimeError(
            f"API Call failed after {max_retries + 1 } attempts."
            f"last error : {last_exception}"
        )

messages = [
    {"role" : "user",
     "content" : "what is the boiling point of water?"
    }
]

def main():
    messages = [
        {
            "role": "user",
            "content": "what is the boiling point of water?"
        }
    ]

    try:
        response = call_llm_with_fallback(messages, max_retries=4)
        print(response["choices"][0]["message"]["content"])

    except ValueError as e:
        print(f"Request error (fix your code): {e}")

    except RuntimeError as e:
        print(f"API unavailable after retries: {e}")


if __name__ == "__main__":
    main()