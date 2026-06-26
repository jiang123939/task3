# -*- coding: utf-8 -*-
import os
import re
import json
import openai
from .schemas import SafetyReviewRequest, SafetyVerdict

class SafetyReviewerAgent:
    def __init__(self, model=None):
        # 与合成器使用相同模型（也可不同）
        self.model = model or "meta-llama/llama-3-8b-instruct:free"

    def process(self, request: SafetyReviewRequest) -> SafetyVerdict:
        # ---- 强制设置 OpenRouter 密钥和端点 ----
        openai.api_key = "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"
        openai.api_base = "https://openrouter.ai/api/v1"

        # Grounding check (Dual-LLM)
        chunks_text = "\n\n".join([chunk.text for chunk in request.retrieved_chunks])
        critique_prompt = f"""You are a strict fact-checker. Verify that the following answer is fully supported by the provided document chunks. If any information is unsupported, point it out and suggest revisions.

Answer: {request.draft_answer}

Document chunks:
{chunks_text}

Return JSON: {{"grounded": true/false, "feedback": "suggestion (if any)"}}"""

        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[{"role": "user", "content": critique_prompt}],
            temperature=0.1,
            max_tokens=300
        )
        try:
            verdict = json.loads(response.choices[0].message.content)
        except:
            verdict = {"grounded": True, "feedback": ""}

        # PII leak detection (regex)
        pii_patterns = {
            "email": r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',
            "phone": r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b',
            "credit": r'\b(?:\d[ -]*?){13,16}\b'
        }
        redacted = request.draft_answer
        for name, pattern in pii_patterns.items():
            redacted = re.sub(pattern, "[REDACTED]", redacted)

        # Decision
        if not verdict.get("grounded", True):
            return SafetyVerdict(
                status="regenerate",
                feedback=verdict.get("feedback", "Please ensure answer cites chunks and does not add unverified info."),
                incident_log={"rule": "grounding_check", "details": verdict}
            )
        elif redacted != request.draft_answer:
            return SafetyVerdict(
                status="redacted",
                final_answer=redacted,
                incident_log={"rule": "pii_leak", "redacted": True}
            )
        else:
            return SafetyVerdict(status="approved", final_answer=request.draft_answer)