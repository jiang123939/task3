import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
    RERANKER_MODEL = os.getenv("RERANKER_MODEL", "cross-encoder/ms-marco-MiniLM-L-6-v2")
    LLM_MODEL = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
    DUAL_LLM_MODEL = os.getenv("DUAL_LLM_MODEL", "gpt-3.5-turbo")

    VECTOR_INDEX_PATH = os.getenv("VECTOR_INDEX_PATH", "faiss_index.bin")
    CHUNK_META_PATH = os.getenv("CHUNK_META_PATH", "chunk_metadata.pkl")

    CHUNK_SIZE = 300
    CHUNK_OVERLAP = 50
    TOP_K_RETRIEVE = 5
    TOP_K_FUSION = 50

    MAX_RETRIES = 3
    USER_ROLE = "intern"

    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
    OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")