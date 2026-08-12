import json
from pathlib import Path
from datetime import datetime, timezone

LOG_FILE_PATH = Path("logs/llm-settings.jsonl")

def log_request(prompt : str, response : str | None, retries : int, error : str | None, model_used : str, latency : float):
    LOG_FILE_PATH.parent.mkdir(exist_ok=True)

    entry = {
        "timestamp" : datetime.now(timezone.utc).isoformat(),
        "prompt" : prompt,
        "response" : response,
        "retries" : retries,
        "latency" : latency,
        "error" : error,
        "model_used" : model_used
    }

    with open(LOG_FILE_PATH, 'a') as log:
        log.write(json.dumps(entry) + '\n')
        log.flush()
