# -*- coding: utf-8 -*-
import os
import re
import openai
from .schemas import SynthesisRequest, SynthesisResult

class SynthesizerAgent:
    def __init__(self, model=None):
        # 使用经过验证的免费模型
        self.model = model or "meta-llama/llama-3-8b-instruct:free"

    def process(self, request: SynthesisRequest) -> SynthesisResult:
        # ---- 强制设置 OpenRouter 密钥和端点 ----
        openai.api_key = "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"
        openai.api_base = "https://openrouter.ai/api/v1"

        context = "\n\n".join([chunk.text for chunk in request.retrieved_chunks])
        critique = request.critique or ""

        prompt = f"""You are an enterprise knowledge assistant. Answer the user's question based on the provided document chunks. You must cite the chunks using [chunk_id] (e.g., [chunk_0]). If no chunk supports a claim, explicitly say "I don't have enough information".

Document chunks:
{context}

User question: {request.question}

{critique}

Answer:"""

        response = openai.ChatCompletion.create(
            model=self.model,
            messages=[{"role": "user", "content": prompt}],
            temperature=0.3,
            max_tokens=800
        )
        draft = response.choices[0].message.content

        citations = re.findall(r'\[chunk_(\d+)\]', draft)
        return SynthesisResult(draft_answer=draft, citations=citations)