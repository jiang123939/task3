# agents/orchestrator.py
# -*- coding: utf-8 -*-
from .schemas import RetrievalRequest, SynthesisRequest, SafetyReviewRequest
from .retriever_agent import RetrieverAgent
from .synthesizer_agent import SynthesizerAgent
from .safety_reviewer_agent import SafetyReviewerAgent
import uuid
import json
import time

class Orchestrator:
    def __init__(self, max_retries=3):
        self.retriever = RetrieverAgent()
        self.synthesizer = SynthesizerAgent()
        self.reviewer = SafetyReviewerAgent()
        self.max_retries = max_retries
        self.trace_log = []  # 存储消息序列

    def process(self, user_query, user_role="intern"):
        correlation_id = str(uuid.uuid4())
        self.trace_log.append({"correlation_id": correlation_id, "step": "start", "query": user_query})

        # 1. 检索
        retrieval_request = RetrievalRequest(query=user_query, top_k=5, user_role=user_role)
        self.trace_log.append({"correlation_id": correlation_id, "sender": "Orchestrator", "recipient": "Retriever", "msg": retrieval_request.dict()})
        retrieval_result = self.retriever.process(retrieval_request)
        self.trace_log.append({"correlation_id": correlation_id, "sender": "Retriever", "recipient": "Orchestrator", "msg": retrieval_result.dict()})

        # 2. 合成（可能多次）
        critique = None
        for attempt in range(self.max_retries):
            synthesis_request = SynthesisRequest(
                question=user_query,
                retrieved_chunks=retrieval_result.chunks,
                critique=critique
            )
            self.trace_log.append({"correlation_id": correlation_id, "sender": "Orchestrator", "recipient": "Synthesizer", "msg": synthesis_request.dict()})
            synthesis_result = self.synthesizer.process(synthesis_request)
            self.trace_log.append({"correlation_id": correlation_id, "sender": "Synthesizer", "recipient": "Orchestrator", "msg": synthesis_result.dict()})

            # 3. 安全审核
            review_request = SafetyReviewRequest(
                draft_answer=synthesis_result.draft_answer,
                retrieved_chunks=retrieval_result.chunks,
                user_role=user_role
            )
            self.trace_log.append({"correlation_id": correlation_id, "sender": "Orchestrator", "recipient": "Reviewer", "msg": review_request.dict()})
            verdict = self.reviewer.process(review_request)
            self.trace_log.append({"correlation_id": correlation_id, "sender": "Reviewer", "recipient": "Orchestrator", "msg": verdict.dict()})

            if verdict.status == "approved":
                final_answer = verdict.final_answer
                self.trace_log.append({"correlation_id": correlation_id, "step": "end", "final_answer": final_answer})
                return final_answer
            elif verdict.status == "redacted":
                final_answer = verdict.final_answer
                self.trace_log.append({"correlation_id": correlation_id, "step": "end", "final_answer": final_answer, "redacted": True})
                return final_answer
            elif verdict.status == "regenerate":
                critique = verdict.feedback
                print(f"反馈循环第 {attempt+1} 次，critique: {critique}")
                continue

        # 超过最大重试，返回错误信息
        error_msg = "抱歉，经过多次尝试仍无法生成符合安全要求的回答。"
        self.trace_log.append({"correlation_id": correlation_id, "step": "error", "msg": error_msg})
        return error_msg

    def get_trace(self):
        return self.trace_log