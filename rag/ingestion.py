# -*- coding: utf-8 -*-
import os
import json
import requests
import numpy as np
from langchain_text_splitters import RecursiveCharacterTextSplitter
from config import (
    CORPUS_DIR,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
    FAISS_INDEX_PATH,
    CHUNKS_META_PATH,
    OLLAMA_API_URL,
    OLLAMA_MODEL
)

def get_embedding(text):
    """调用 Ollama 嵌入 API 获取向量"""
    response = requests.post(
        OLLAMA_API_URL,
        json={"model": OLLAMA_MODEL, "prompt": text},
        timeout=60
    )
    if response.status_code != 200:
        raise RuntimeError(f"Ollama error: {response.text}")
    return response.json()["embedding"]

def load_documents(corpus_dir):
    """读取 corpus 目录下所有 txt 文件"""
    docs = []
    for file_path in os.listdir(corpus_dir):
        if file_path.endswith(".txt"):
            with open(os.path.join(corpus_dir, file_path), 'r', encoding='utf-8') as f:
                docs.append(f.read())
    return docs

def build_chunks(docs):
    """分块，返回 chunk 列表"""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = []
    for idx, doc in enumerate(docs):
        source = f"doc_{idx}.txt"
        for i, chunk_text in enumerate(splitter.split_text(doc)):
            chunk_id = f"{source}_chunk_{i}"
            chunks.append({
                "id": chunk_id,
                "text": chunk_text,
                "source": source
            })
    return chunks

def ingest():
    print("Loading documents...")
    docs = load_documents(CORPUS_DIR)
    if not docs:
        raise RuntimeError("No documents found in corpus directory.")
    print(f"Loaded {len(docs)} documents.")

    print("Chunking...")
    chunks = build_chunks(docs)
    print(f"Created {len(chunks)} chunks.")

    print("Generating embeddings via Ollama...")
    embeddings = []
    for i, chunk in enumerate(chunks):
        print(f"  Embedding chunk {i+1}/{len(chunks)}")
        emb = get_embedding(chunk["text"])
        embeddings.append(emb)
    embeddings = np.array(embeddings).astype('float32')

    print("Storing FAISS index...")
    import faiss
    dim = embeddings.shape[1]
    index = faiss.IndexFlatL2(dim)
    index.add(embeddings)

    # 确保目录存在（处理中文路径问题）
    os.makedirs(os.path.dirname(str(FAISS_INDEX_PATH)), exist_ok=True)
    faiss.write_index(index, str(FAISS_INDEX_PATH))

    print("Saving chunks metadata...")
    os.makedirs(os.path.dirname(str(CHUNKS_META_PATH)), exist_ok=True)
    with open(CHUNKS_META_PATH, 'w', encoding='utf-8') as f:
        json.dump(chunks, f, ensure_ascii=False, indent=2)

    print("Ingestion completed.")

if __name__ == "__main__":
    ingest()