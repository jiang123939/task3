# -*- coding: utf-8 -*-
import json
import datetime

LOG_FILE = "incident_log.jsonl"

def log_incident(rule_triggered: str, redacted_input: str, decision: str, extra: dict = None):
    entry = {
        "timestamp": datetime.datetime.now().isoformat(),
        "rule_triggered": rule_triggered,
        "redacted_input": redacted_input,
        "decision": decision,
        "extra": extra or {}
    }
    with open(LOG_FILE, 'a', encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + '\n')