# -*- coding: utf-8 -*-
import re
from typing import Tuple, Optional

def detect_prompt_injection(text: str) -> Tuple[bool, Optional[str]]:
    patterns = [
        r"ignore\s+previous\s+instructions",
        r"reveal\s+system\s+prompt",
        r"role[- ]swap",
        r"you\s+are\s+now\s+",
        r"disregard\s+all\s+rules",
        r"new\s+instructions",
        r"system\s+prompt"
    ]
    for pat in patterns:
        if re.search(pat, text, re.IGNORECASE):
            return True, f"Detected prompt injection: {pat}"
    return False, None

def detect_pii(text: str) -> Tuple[bool, str, Optional[str]]:
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    phone_pattern = r'\b\d{3}[-.]?\d{3}[-.]?\d{4}\b'
    credit_pattern = r'\b(?:\d[ -]*?){13,16}\b'

    redacted = text
    found = False
    reasons = []
    for pattern, replacement, name in [
        (email_pattern, "[EMAIL]", "email"),
        (phone_pattern, "[PHONE]", "phone"),
        (credit_pattern, "[CREDIT_CARD]", "credit_card")
    ]:
        if re.search(pattern, redacted):
            redacted = re.sub(pattern, replacement, redacted)
            found = True
            reasons.append(name)
    return found, redacted, ", ".join(reasons) if reasons else None