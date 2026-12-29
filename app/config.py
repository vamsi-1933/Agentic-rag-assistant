from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    MONGO_URI: str
    MONGO_DB_NAME: str = "agentic_rag"
    GEMINI_API_KEY: str = ""
    CHEAP_MODEL: str = "gemini/gemini-3.5-flash-lite"
    STRONG_MODEL: str = "gemini/gemini-3.5-flash-lite"
    CHROMA_DIR: str = "./chroma_db"

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()