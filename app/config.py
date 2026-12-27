from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    gemini_api_key: str = ""
    groq_api_key: str = ""
    qdrant_url: str = ""
    qdrant_api_key: str = ""
    supadata_api_key: str = ""
    transcript_source: str = "local"  # "local" or "supadata"
    gemini_model: str = "gemini-3.5-flash-lite"
    groq_model: str = "openai/gpt-oss-20b"
    embed_model: str = "gemini-embedding-2"
    rerank_model: str = "ms-marco-TinyBERT-L-2-v2"
    allowed_origin: str = "http://localhost:5173"
    max_playlist_videos: int = 10
    max_video_seconds: int = 7200
    daily_questions: int = 20
    daily_questions_total: int = 300  # all visitors together, to protect the free quota
    daily_new_videos: int = 20  # each new video costs a transcript credit
    trusted_proxies: int = 0  # proxies in front of the server that add to X-Forwarded-For
    overview_passages: int = 12  # how much of a lecture a "what is this about" question reads


settings = Settings()
