from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    env: str = "dev"
    log_level: str = "INFO"

    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "grokocr"
    postgres_user: str = "grokocr"
    postgres_password: str = "grokocr"

    redis_url: str = "redis://redis:6379/0"

    qdrant_url: str = "http://qdrant:6333"
    qdrant_collection: str = "enterprise_docs"

    object_store_driver: str = "local"
    object_store_base_path: str = "/data/object-store"

    jwt_issuer: str = "grokocr"
    jwt_audience: str = "grokocr-users"
    jwt_private_key_pem: str = ""
    jwt_public_key_pem: str = ""
    jwt_ttl_seconds: int = 3600

    grok_api_key: str = ""
    grok_base_url: str = "https://api.x.ai/v1"
    grok_model: str = "grok-2"
    grok_timeout_seconds: int = 60
    grok_max_retries: int = 3

    qwen_vllm_base_url: str = "http://mm-vllm:8000"
    qwen_vllm_model: str = "qwen3-vl"

    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"

    whisper_model: str = "large-v3"


settings = Settings()

