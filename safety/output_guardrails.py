# -*- coding: utf-8 -*-
from typing import List, Tuple
import re

def check_grounding(draft: str, chunks: List) -> Tuple[bool, str]:
    citations = re.findall(r'\[chunk_(\d+)\]', draft)
    if not citations:
        return False, "回答中没有引用任何 chunk_id，请添加引用。"
    # 简单检查：至少有一个引用
    return True, ""

def detect_pii_in_answer(text: str) -> Tuple[bool, str]:
    from .input_guardrails import detect_pii
    found, redacted, _ = detect_pii(text)
    return found, redacted