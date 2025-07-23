import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # 既存の設定...

    # OpenAI設定を追加
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = "gpt-3.5-turbo"
    OPENAI_MAX_TOKENS: int = 200
    OPENAI_TEMPERATURE: float = 0.8

settings = Settings()