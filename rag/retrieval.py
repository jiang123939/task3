# -*- coding: utf-8 -*-
import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
from rank_bm25 import BM25Okapi
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import torch
import os

INDEX_PATH = "faiss_index.bin"
META_PATH = "chunk_metadata.pkl"

index = faiss.read_index(INDEX_PATH)
with open(META_PATH, 'rb') as f:
    chunk_metadata = pickle.load(f)

corpus_chunks = [meta["text"] for meta in chunk_metadata]
embed_model = SentenceTransformer("all-MiniLM-L6-v2")

tokenized_corpus = [chunk.split() for chunk in corpus_chunks]
bm25 = BM25Okapi(tokenized_corpus)

reranker_name = "cross-encoder/ms-marco-MiniLM-L-6-v2"
rerank_tokenizer = AutoTokenizer.from_pretrained(reranker_name)
rerank_model = AutoModelForSequenceClassification.from_pretrained(reranker_name)

def dense_search(query, top_k=50):
    q_emb = embed_model.encode([query])
    faiss.normalize_L2(q_emb)
    scores, indices = index.search(q_emb.astype(np.float32), top_k)
    results = [(idx, float(score)) for idx, score in zip(indices[0], scores[0]) if idx != -1]
    return results

def sparse_search(query, top_k=50):
    tokenized_query = query.split()
    scores = bm25.get_scores(tokenized_query)
    top_indices = np.argsort(scores)[-top_k:][::-1]
    results = [(idx, float(scores[idx])) for idx in top_indices if scores[idx] > 0]
    return results

def reciprocal_rank_fusion(dense_results, sparse_results, k=60):
    fusion_scores = {}
    for rank, (idx, _) in enumerate(dense_results):
        fusion_scores[idx] = fusion_scores.get(idx, 0) + 1.0 / (rank + k)
    for rank, (idx, _) in enumerate(sparse_results):
        fusion_scores[idx] = fusion_scores.get(idx, 0) + 1.0 / (rank + k)
    sorted_items = sorted(fusion_scores.items(), key=lambda x: x[1], reverse=True)
    return [idx for idx, _ in sorted_items]

def rerank(query, candidate_indices, top_k=5):
    candidate_texts = [chunk_metadata[idx]["text"] for idx in candidate_indices]
    pairs = [(query, text) for text in candidate_texts]
    inputs = rerank_tokenizer(pairs, padding=True, truncation=True, return_tensors='pt', max_length=512)
    with torch.no_grad():
        logits = rerank_model(**inputs).logits.squeeze()
    scores = logits.tolist() if isinstance(logits, torch.Tensor) else logits
    if not isinstance(scores, list):
        scores = [scores]
    sorted_pairs = sorted(zip(candidate_indices, scores), key=lambda x: x[1], reverse=True)
    return [idx for idx, _ in sorted_pairs[:top_k]]

def hybrid_retrieve(query, top_k=5):
    dense = dense_search(query, top_k=50)
    sparse = sparse_search(query, top_k=50)
    fused = reciprocal_rank_fusion(dense, sparse)
    reranked = rerank(query, fused, top_k=top_k)
    results = []
    for idx in reranked:
        results.append(chunk_metadata[idx])
    return results

if __name__ == "__main__":
    test_queries = [
        "What is artificial intelligence?",
        "How does machine learning work?",
        "Explain quantum computing"
    ]
    for q in test_queries:
        print(f"\nQuery: {q}")
        hits = hybrid_retrieve(q, top_k=3)
        for i, meta in enumerate(hits, 1):
            print(f"Result {i}: doc {meta['doc_id']}, chunk {meta['chunk_index']}")
            print(meta['text'][:150] + "...")