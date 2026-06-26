# -*- coding: utf-8 -*-
import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.orchestrator import Orchestrator
from safety.input_guardrails import detect_prompt_injection, detect_pii
from safety.incident_logger import log_incident
import json

def main():
    orchestrator = Orchestrator()
    print("Enterprise Knowledge Assistant started. Type 'quit' to exit.")
    while True:
        user_input = input("\nYou: ")
        if user_input.lower() in ["quit", "exit", "q"]:
            break

        # Input guardrails
        rejected, reason = detect_prompt_injection(user_input)
        if rejected:
            print("Assistant: Request rejected (prompt injection detected).")
            log_incident("prompt_injection", user_input, "reject", {"reason": reason})
            continue

        found, redacted_input, pii_type = detect_pii(user_input)
        if found:
            print(f"Assistant: Sensitive info detected ({pii_type}), redacted.")
            log_incident("pii_detected", user_input, "redact", {"pii_types": pii_type})
            user_input = redacted_input

        response = orchestrator.process(user_input, user_role="intern")
        print("Assistant:", response)

if __name__ == "__main__":
    main()