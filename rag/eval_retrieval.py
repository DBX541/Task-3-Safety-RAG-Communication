from rag.retrieval import retrieve
import json

# 手工标注的8个问题及对应chunk ID（需人工填写）
test_queries = [
    {"query": "公司年假政策", "relevant_ids": ["doc_0.txt_chunk_2", "doc_0.txt_chunk_3"]},
    # ... 添加其余7个
]

def compute_metrics():
    recalls = []
    mrrs = []
    for item in test_queries:
        q = item["query"]
        rel_set = set(item["relevant_ids"])
        retrieved = retrieve(q, top_k=5)
        retrieved_ids = [c["id"] for c in retrieved]
        # Recall@5
        hit = any(rid in rel_set for rid in retrieved_ids)
        recalls.append(1 if hit else 0)
        # MRR
        for rank, rid in enumerate(retrieved_ids, 1):
            if rid in rel_set:
                mrrs.append(1/rank)
                break
        else:
            mrrs.append(0)
    return sum(recalls)/len(recalls), sum(mrrs)/len(mrrs)

if __name__ == "__main__":
    recall, mrr = compute_metrics()
    print(f"Recall@5: {recall:.4f}, MRR: {mrr:.4f}")