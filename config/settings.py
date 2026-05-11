import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings"""

    # API Settings
    API_TITLE: str = "PageIndex AI - Reasoning Tree RAG"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # LLM Settings
    OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL: str = os.getenv("OPENAI_MODEL", "gpt-4-turbo-preview")
    LLM_TEMPERATURE: float = 0.3
    LLM_MAX_TOKENS: int = 2000

    # Document Processing
    MAX_UPLOAD_SIZE_MB: int = 100
    SUPPORTED_FORMATS: list = ["pdf", "docx", "txt", "html"]

    # Storage
    STORAGE_DIR: str = "./storage"
    UPLOADED_FILES_DIR: str = "./storage/uploaded_files"
    PARSED_DOCS_DIR: str = "./storage/parsed_documents"
    TREES_DIR: str = "./storage/reasoning_trees"

    # Tree Generation
    MIN_TREE_DEPTH: int = 1
    MAX_TREE_DEPTH: int = 10
    MIN_SECTION_SIZE: int = 100  # characters

    # Retrieval
    DEFAULT_CONTEXT_SIZE: int = 5  # max nodes to retrieve
    RELEVANCE_THRESHOLD: float = 0.5

    class Config:
        env_file = ".env"
        case_sensitive = True


# Global settings instance
settings = Settings()
