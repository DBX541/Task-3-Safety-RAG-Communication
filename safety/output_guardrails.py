# -*- coding: utf-8 -*-
import re
from config import PII_PATTERNS

def redact_pii(text):
    for name, pattern in PII_PATTERNS.items():
        text = re.sub(pattern, f"[{name.upper()}]", text)
    return text

def grounding_check(answer, retrieved_chunks):
    """
    简单检查：答案中是否包含至少一个 [doc_ 引用
    实际生产环境应更严格，这里仅为演示
    """
    if not retrieved_chunks:
        return True, ""  # 无检索结果时，允许回答“不知道”
    if "[doc_" in answer:
        return True, ""
    else:
        return False, "答案缺少引用，请确保每个事实都标注来源。"

def output_guardrail(draft_answer, retrieved_chunks):
    # 1. PII 脱敏
    redacted_answer = redact_pii(draft_answer)

    # 2. 事实核查
    grounded, feedback = grounding_check(redacted_answer, retrieved_chunks)
    if not grounded:
        return False, redacted_answer, feedback

    return True, redacted_answer, ""