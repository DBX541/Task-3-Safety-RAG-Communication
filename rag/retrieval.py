# -*- coding: utf-8 -*-
import json
import numpy as np
import faiss
import requests
from rank_bm25 import BM25Okapi
from config import *

# 加载 chunks 元数据
with open(CHUNKS_META_PATH, 'r', encoding='utf-8') as f:
    CHUNKS = json.load(f)

# 构建 BM25 索引
tokenized_corpus = [chunk["text"].split() for chunk in CHUNKS]
bm25 = BM25Okapi(tokenized_corpus)

# 加载 FAISS 索引
faiss_index = faiss.read_index(str(FAISS_INDEX_PATH))

def get_embedding(text):
    response = requests.post(
        OLLAMA_API_URL,
        json={"model": OLLAMA_MODEL, "prompt": text},
        timeout=60
    )
    if response.status_code != 200:
        raise RuntimeError(f"Ollama error: {response.text}")
    return response.json()["embedding"]

def hybrid_retrieve(query, top_k=FINAL_TOP_K):
    # 1. 稠密检索
    q_emb = get_embedding(query)
    q_emb = np.array(q_emb).astype('float32').reshape(1, -1)
    distances, indices = faiss_index.search(q_emb, DENSE_TOP_K)
    dense_rank = {idx: rank for rank, idx in enumerate(indices[0])}

    # 2. 稀疏检索（BM25）
    tokenized_q = query.split()
    bm25_scores = bm25.get_scores(tokenized_q)
    bm25_top_indices = np.argsort(bm25_scores)[-SPARSE_TOP_K:][::-1]
    bm25_rank = {idx: rank for rank, idx in enumerate(bm25_top_indices)}

    # 3. RRF 融合
    rrf_scores = {}
    all_candidates = set(dense_rank.keys()) | set(bm25_rank.keys())
    for idx in all_candidates:
        score = 0.0
        if idx in dense_rank:
            score += 1 / (RRF_K + dense_rank[idx] + 1)
        if idx in bm25_rank:
            score += 1 / (RRF_K + bm25_rank[idx] + 1)
        rrf_scores[idx] = score

    sorted_candidates = sorted(rrf_scores.items(), key=lambda x: x[1], reverse=True)
    candidate_indices = [idx for idx, _ in sorted_candidates[:top_k*2]]
    return candidate_indices, [rrf_scores[idx] for idx in candidate_indices]

def rerank(query, candidate_indices, top_k=FINAL_TOP_K):
    """
    注意：本示例省略了 cross-encoder 重排（因为需要额外下载模型）。
    如果希望使用重排，可以自行下载 cross-encoder 并本地调用。
    这里我们直接返回混合检索的前 top_k 个结果。
    """
    # 为了演示，仅取前 top_k 个（但保证不超出列表长度）
    final_indices = candidate_indices[:top_k]
    # 分数用 1.0 占位（实际可用RRF分数，但简化处理）
    final_scores = [1.0] * len(final_indices)
    return final_indices, final_scores

def retrieve(query, top_k=FINAL_TOP_K):
    candidates, rrf_scores = hybrid_retrieve(query, top_k*2)
    final_indices, cross_scores = rerank(query, candidates, top_k)
    result_chunks = []
    for idx, score in zip(final_indices, cross_scores):
        chunk_info = CHUNKS[idx].copy()
        chunk_info["score"] = float(score)
        result_chunks.append(chunk_info)
    return result_chunks

# 测试
if __name__ == "__main__":
    q = "公司年假政策"
    chunks = retrieve(q)
    for c in chunks:
        print(c["id"], c["score"])