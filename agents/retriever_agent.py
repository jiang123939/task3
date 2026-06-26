# -*- coding: utf-8 -*-
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .schemas import RetrievalRequest, RetrievalResult, Chunk
from rag.retrieval import hybrid_retrieve

class RetrieverAgent:
    def process(self, request: RetrievalRequest) -> RetrievalResult:
        meta_list = hybrid_retrieve(request.query, top_k=request.top_k)
        chunks = []
        for meta in meta_list:
            chunk = Chunk(
                chunk_id=f"{meta['doc_id']}_{meta['chunk_index']}",
                text=meta['text'],
                metadata={"doc_id": meta['doc_id'], "title": meta['title']}
            )
            chunks.append(chunk)
        return RetrievalResult(chunks=chunks)