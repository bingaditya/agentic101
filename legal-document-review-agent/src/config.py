import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # API Keys
    xai_api_key: str = os.getenv("XAI_API_KEY", "")

    # Paths
    data_dir: Path = Path(os.getenv("DATA_DIR", "./data/contracts"))
    chroma_db_path: Path = Path(os.getenv("CHROMA_DB_PATH", "./chroma_db"))

    # Models
    embedding_model: str = os.getenv("EMBEDDING_MODEL", "BAAI/bge-small-en-v1.5")
    rerank_model: str = os.getenv("RERANK_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")

    # Chunking
    chunk_size: int = int(os.getenv("CHUNK_SIZE", "512"))
    chunk_overlap: float = float(os.getenv("CHUNK_OVERLAP", "0.2"))

    class Config:
        env_file = ".env"
        case_sensitive = False

    def ensure_directories(self):
        self.data_dir.mkdir(parents=True, exist_ok=True)
        self.chroma_db_path.mkdir(parents=True, exist_ok=True)


settings = Settings()
settings.ensure_directories()
