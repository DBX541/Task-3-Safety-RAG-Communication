from agents.orchestrator import Orchestrator
from agents.retriever_agent import RetrieverAgent
from agents.synthesizer_agent import SynthesizerAgent
from agents.reviewer_agent import ReviewerAgent
import json

def main():
    # 初始化智能体
    retriever = RetrieverAgent()
    synthesizer = SynthesizerAgent()
    reviewer = ReviewerAgent()
    orchestrator = Orchestrator(retriever, synthesizer, reviewer)

    # 测试用例：正常查询
    user_question = "我今年有几天年假？"
    print("User:", user_question)
    answer = orchestrator.process(user_question)
    print("Assistant:", answer)

    # 打印消息追踪（最后一条）
    print("\n--- Trace Log ---")
    for entry in orchestrator.trace_log:
        print(json.dumps(entry, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()