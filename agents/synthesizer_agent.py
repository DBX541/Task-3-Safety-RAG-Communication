# -*- coding: utf-8 -*-
from agents.schemas import BaseMessage, MessageType

class SynthesizerAgent:
    def process_request(self, message):
        question = message.payload["question"]
        chunks = message.payload["chunks"]

        if not chunks:
            draft = "我没有找到足够的信息来回答您的问题。"
        else:
            # 简单拼接：将 chunks 内容组合，并显式引用 ID
            context_lines = []
            for c in chunks:
                context_lines.append(f"[{c['id']}] {c['text']}")
            context = "\n".join(context_lines)
            draft = f"根据以下文档片段，我为您整理了相关信息：\n\n{context}\n\n（以上信息引用自对应的文档片段）"

        # 返回 SynthesisResult 消息
        return BaseMessage(
            sender="synthesizer",
            recipient=message.sender,
            correlation_id=message.correlation_id,
            type=MessageType.SYNTHESIS_RESULT,
            payload={"draft_answer": draft}
        )