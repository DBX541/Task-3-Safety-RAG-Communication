# -*- coding: utf-8 -*-
import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

# ---- 语料与向量库 ----
CORPUS_DIR = BASE_DIR / "corpus"
CHUNK_SIZE = 512
CHUNK_OVERLAP = 50
FAISS_INDEX_PATH = Path("D:/ml_data/vector_index.faiss")
CHUNKS_META_PATH = Path("D:/ml_data/chunks_meta.json")

# ---- 检索参数 ----
DENSE_TOP_K = 20
SPARSE_TOP_K = 20
FINAL_TOP_K = 5
RRF_K = 60

# ---- 模型（已弃用 sentence-transformers，改用 Ollama） ----
EMBEDDING_MODEL = "all-MiniLM-L6-v2"      # 不再使用，但保留以防万一
CROSS_ENCODER_MODEL = "cross-encoder/ms-marco-MiniLM-L-6-v2"

# ---- Ollama 配置 ----
OLLAMA_API_URL = "http://localhost:11434/api/embeddings"
OLLAMA_MODEL = "nomic-embed-text"

# ---- LLM 生成配置（用于后续 main.py） ----
GENERATOR_MODEL = "meta-llama/llama-3-8b-instruct:free"
REVIEWER_MODEL = "microsoft/phi-3-mini-4k-instruct:free"
LLM_API_BASE = "https://openrouter.ai/api/v1"
LLM_API_KEY = os.getenv("OPENROUTER_API_KEY", "your-key-here")

# ---- 安全 ----
MAX_RETRY_ROUNDS = 2
PII_PATTERNS = {
    "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
    "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
    "credit_card": r'\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b',
}