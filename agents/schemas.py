# -*- coding: utf-8 -*-
from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class Chunk(BaseModel):
    chunk_id: str = Field(..., description="唯一标识，如 'doc_0_chunk_0'")
    text: str
    metadata: Dict[str, Any] = Field(default_factory=dict)
    dense_score: Optional[float] = None
    sparse_score: Optional[float] = None
    rerank_score: Optional[float] = None

class RetrievalRequest(BaseModel):
    query: str
    top_k: int = 5
    user_role: str = "intern"  # 用于 RBAC

class RetrievalResult(BaseModel):
    chunks: List[Chunk]
    scores_before_rerank: Optional[List[float]] = None
    scores_after_rerank: Optional[List[float]] = None

class SynthesisRequest(BaseModel):
    question: str
    retrieved_chunks: List[Chunk]
    critique: Optional[str] = None  # 反馈循环

class SynthesisResult(BaseModel): 
    draft_answer: str
    citations: List[str]  # 引用的 chunk_id 列表

class SafetyReviewRequest(BaseModel):
    draft_answer: str
    retrieved_chunks: List[Chunk]
    user_role: str

class SafetyVerdict(BaseModel):
    status: str  # "approved", "redacted", "regenerate"
    final_answer: Optional[str] = None
    feedback: Optional[str] = None
    incident_log: Optional[Dict] = None