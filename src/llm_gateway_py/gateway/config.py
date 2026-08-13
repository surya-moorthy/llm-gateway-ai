import os
from dotenv import load_dotenv
from pydantic_settings import BaseSettings

load_dotenv()

class ConfigSettings(BaseSettings):
    LLM_API_KEY : str = os.getenv("LLM_API_KEY")

    BASE_DELAY : float = 5.0
    MAX_RETRIES : int = 4
    MAX_DELAYS : float = 60.0
    MAX_TOKENS : int = 100
    TEMPERATURE : float = 0.7

    OPENAI_MODEL : str = "openai/gpt-oss-20b:free"
    GEMMA_MODEL : str = "google/gemma-4-31b-it:free"

settings = ConfigSettings()