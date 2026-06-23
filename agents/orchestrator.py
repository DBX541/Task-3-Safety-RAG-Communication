import uuid
import json
from datetime import datetime
from agents.schemas import BaseMessage, MessageType
from safety.input_guardrails import input_guardrail

class Orchestrator:
    def __init__(self, retriever, synthesizer, reviewer):
        self.retriever = retriever
        self.synthesizer = synthesizer
        self.reviewer = reviewer
        self.trace_log = []

    def _log_message(self, msg):
        entry = {
            "time": datetime.now().isoformat(),
            "sender": msg.sender,
            "recipient": msg.recipient,
            "type": msg.type.value,
            "correlation_id": msg.correlation_id,
            "payload": msg.payload  # 可截断大字段
        }
        self.trace_log.append(entry)

    def _send_and_receive(self, msg, target_agent):
        self._log_message(msg)
        response = target_agent.process_request(msg)
        self._log_message(response)
        return response

    def process(self, user_input, user_role=None):
        # ---- 输入护栏 ----
        ok, redacted_input, triggers = input_guardrail(user_input)
        if not ok:
            # 记录事件并拒绝
            self._log_incident("input_guardrail", user_input, "reject", triggers)
            return "您的请求包含不安全内容，已被拒绝。"

        # ---- 开始编排 ----
        correlation_id = str(uuid.uuid4())

        # 1. 检索请求
        ret_req = BaseMessage(
            sender="orchestrator",
            recipient="retriever",
            correlation_id=correlation_id,
            type=MessageType.RETRIEVAL_REQUEST,
            payload={"query": redacted_input, "top_k": 5}
        )
        ret_resp = self._send_and_receive(ret_req, self.retriever)
        retrieved_chunks = ret_resp.payload["chunks"]

        # 2. 合成请求
        syn_req = BaseMessage(
            sender="orchestrator",
            recipient="synthesizer",
            correlation_id=correlation_id,
            type=MessageType.SYNTHESIS_REQUEST,
            payload={"question": redacted_input, "chunks": retrieved_chunks}
        )
        syn_resp = self._send_and_receive(syn_req, self.synthesizer)
        draft = syn_resp.payload["draft_answer"]

        # 3. 审核 + 重试循环
        max_rounds = 2
        for round_num in range(max_rounds):
            rev_req = BaseMessage(
                sender="orchestrator",
                recipient="reviewer",
                correlation_id=correlation_id,
                type=MessageType.SAFETY_REVIEW_REQUEST,
                payload={"draft_answer": draft, "chunks": retrieved_chunks}
            )
            rev_resp = self._send_and_receive(rev_req, self.reviewer)
            verdict = rev_resp.payload["verdict"]
            if verdict == "approve":
                final_answer = rev_resp.payload["final_answer"]
                # 输出最终答案
                self._log_incident("output_guardrail", draft, "approve", [])
                return final_answer
            else:
                # regenerate
                feedback = rev_resp.payload["feedback"]
                # 将反馈加入新的合成请求（略：重新调用synthesizer，带反馈）
                # 简化：直接修改draft（演示中略）
                draft = f"根据反馈重新生成：{feedback}\n" + draft  # 实际应重新调用LLM
                if round_num == max_rounds - 1:
                    # 最后一次仍不合格，返回脱敏后的答案（或拒绝）
                    final_answer = rev_resp.payload["final_answer"]
                    return f"经过多次尝试，答案可能仍需核实：\n{final_answer}"

        return "系统错误"

    def _log_incident(self, rule, input_text, decision, triggers):
        entry = {
            "timestamp": datetime.now().isoformat(),
            "rule": rule,
            "input": input_text,
            "decision": decision,
            "triggers": triggers
        }
        # 追加到incident日志文件
        with open("logs/incident.jsonl", "a") as f:
            f.write(json.dumps(entry) + "\n")