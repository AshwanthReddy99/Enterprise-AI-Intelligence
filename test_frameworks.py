
from langchain_core.runnables import (
    RunnableLambda
)

from llama_index.core.schema import (
    TextNode,
    NodeWithScore
)

from app.services.langchain_service import (
    create_langchain_prompt,
    create_langchain_pipeline
)

from app.services.llamaindex_service import (
    convert_nodes_to_chunks
)

from app.services.framework_rag_service import (
    separate_parameters,
    create_combined_pipeline
)


print("=" * 55)
print("LANGCHAIN AND LLAMAINDEX TESTS")
print("=" * 55)


chain = (
    RunnableLambda(
        lambda value: value + 10
    )
    | RunnableLambda(
        lambda value: value * 2
    )
)

assert chain.invoke(5) == 30

print("Test 1: LangChain pipeline - PASSED")


prompt = create_langchain_prompt()

messages = prompt.format_messages(
    question="What is the leave policy?",
    context="Employees receive 24 paid leaves."
)

assert len(messages) == 2

assert "24 paid leaves" in messages[1].content

print("Test 2: LangChain prompt - PASSED")


node = TextNode(
    id_="test-node-1",
    text="Employees receive 24 paid leaves.",
    metadata={
        "department": "HR"
    }
)

scored_node = NodeWithScore(
    node=node,
    score=0.95
)

assert scored_node.node.node_id == "test-node-1"

assert scored_node.score == 0.95

print("Test 3: LlamaIndex nodes - PASSED")


nodes = [
    {
        "node_id": "test-node-1",
        "document_id": "doc-1",
        "title": "HR Policy",
        "department": "HR",
        "chunk_number": 1,
        "content": "Employees receive 24 paid leaves.",
        "retrieval_data": {
            "multi_query_score": 0.05
        }
    }
]

chunks = convert_nodes_to_chunks(nodes)

assert len(chunks) == 1

assert chunks[0]["point_id"] == "test-node-1"

assert chunks[0]["department"] == "HR"

print("Test 4: Node conversion - PASSED")


retrieval, context = separate_parameters({
    "top_k": 5,
    "department": "HR",
    "total_token_budget": 8192,
    "enable_compression": True
})

assert retrieval["top_k"] == 5

assert context["total_token_budget"] == 8192

assert "total_token_budget" not in retrieval

print("Test 5: Parameter separation - PASSED")


langchain_pipeline = create_langchain_pipeline()

combined_pipeline = create_combined_pipeline()

assert langchain_pipeline is not None

assert combined_pipeline is not None

print("Test 6: Pipeline creation - PASSED")


print("=" * 55)
print("ALL FRAMEWORK TESTS PASSED")
print("=" * 55)
