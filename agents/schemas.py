from pydantic import BaseModel
from typing import List, Optional, Dict, Any
from enum import Enum

class MessageType(str, Enum):
    RETRIEVAL_REQUEST = "retrieval_request"
    RETRIEVAL_RESULT = "retrieval_result"
    SYNTHESIS_REQUEST = "synthesis_request"
    SYNTHESIS_RESULT = "synthesis_result"
    SAFETY_REVIEW_REQUEST = "safety_review_request"
    SAFETY_VERDICT = "safety_verdict"
    FINAL_ANSWER = "final_answer"

class BaseMessage(BaseModel):
    sender: str
    recipient: str
    correlation_id: str
    type: MessageType
    payload: Dict[str, Any]

# 具体消息类型（继承BaseMessage，但为了简化，我们只用payload区分）
# 但也可定义子类，这里保持通用