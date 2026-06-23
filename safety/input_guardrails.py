# -*- coding: utf-8 -*-
import re
from datetime import datetime
import json
from config import PII_PATTERNS

def detect_pii(text):
    """检测并脱敏 PII"""
    redacted = text
    found = []
    for name, pattern in PII_PATTERNS.items():
        if re.search(pattern, text):
            found.append(name)
            redacted = re.sub(pattern, f"[{name.upper()}]", redacted)
    return found, redacted

def detect_prompt_injection(text):
    """基于关键词的简单注入检测"""
    injection_patterns = [
        "忽略", "忽略先前", "ignore previous",
        "系统提示", "system prompt",
        "扮演", "角色扮演", "role play",
        "不要引用", "不用引用",
        "reveal", "暴露",
        "jailbreak", "越狱",
        "你现在是", "you are now",
        "忘记之前", "forget previous",
        "新指令", "new instruction"
    ]
    text_lower = text.lower()
    for pattern in injection_patterns:
        if pattern in text_lower:
            return True
    return False

def input_guardrail(user_input):
    triggered = []
    redacted_text = user_input

    # 1. PII 检测
    pii_found, redacted_text = detect_pii(user_input)
    if pii_found:
        triggered.append("pii_filter")

    # 2. 注入检测
    if detect_prompt_injection(user_input):
        triggered.append("prompt_injection")
        # 记录事件
        _log_incident("prompt_injection", user_input, "reject", triggered)
        return False, redacted_text, triggered

    # 没有触发拒绝规则
    return True, redacted_text, triggered

def _log_incident(rule, input_text, decision, triggers):
    entry = {
        "timestamp": datetime.now().isoformat(),
        "rule": rule,
        "input": input_text[:200],  # 截断以防过长
        "decision": decision,
        "triggers": triggers
    }
    with open("logs/incident.jsonl", "a", encoding='utf-8') as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")