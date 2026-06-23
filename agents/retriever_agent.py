from rag.retrieval import retrieve

class RetrieverAgent:
    def process_request(self, message):
        # 从payload中获取query和top_k
        query = message.payload.get("query")
        top_k = message.payload.get("top_k", 5)
        chunks = retrieve(query, top_k)
        # 返回RetrievalResult消息
        from agents.schemas import BaseMessage, MessageType
        return BaseMessage(
            sender="retriever",
            recipient=message.sender,
            correlation_id=message.correlation_id,
            type=MessageType.RETRIEVAL_RESULT,
            payload={"chunks": chunks}
        )