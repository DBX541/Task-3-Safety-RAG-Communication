from safety.output_guardrails import output_guardrail

class ReviewerAgent:
    def process_request(self, message):
        draft = message.payload["draft_answer"]
        chunks = message.payload["chunks"]
        approved, final_answer, feedback = output_guardrail(draft, chunks)
        from agents.schemas import BaseMessage, MessageType
        return BaseMessage(
            sender="reviewer",
            recipient=message.sender,
            correlation_id=message.correlation_id,
            type=MessageType.SAFETY_VERDICT,
            payload={
                "verdict": "approve" if approved else "regenerate",
                "final_answer": final_answer,
                "feedback": feedback
            }
        )