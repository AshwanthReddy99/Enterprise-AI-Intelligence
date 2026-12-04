
from app.services.document_service import (
    get_all_documents
)

from app.services.framework_rag_service import (
    generate_combined_answer
)

from app.services.llamaindex_service import (
    retrieve_llamaindex_nodes
)

from app.services.vector_service import (
    get_vector_count
)


def search_company_knowledge(
    question,
    department=None
):

    result = retrieve_llamaindex_nodes(
        question=question,
        department=department,
        top_k=5,
        enable_transformation=False,
        enable_reranking=True
    )

    return {
        "total_nodes": result["total_nodes"],
        "nodes": [
            {
                "document_id": node["document_id"],
                "title": node["title"],
                "department": node["department"],
                "content": node["content"],
                "score": node["score"]
            }
            for node in result["nodes"]
        ]
    }


def answer_company_question(
    question,
    department=None
):

    result = generate_combined_answer(
        question=question,
        department=department,
        top_k=5,
        enable_transformation=False,
        enable_reranking=True,
        enable_compression=True,
        total_token_budget=8192,
        reserved_output_tokens=1024
    )

    return {
        "answer": result["answer"],
        "answer_status": result["answer_status"],
        "sources": result["sources"],
        "validation": result["validation"]
    }


def list_company_documents(
    department=None
):

    documents = get_all_documents()

    if department:

        documents = [
            document
            for document in documents
            if document.get("department") == department
        ]

    return {
        "total_documents": len(documents),
        "documents": [
            {
                "id": document["id"],
                "title": document["title"],
                "department": document["department"]
            }
            for document in documents[:100]
        ]
    }


def get_knowledge_statistics(
    department=None
):

    documents = list_company_documents(
        department=department
    )

    return {
        "total_documents": documents[
            "total_documents"
        ],
        "department_filter": department,
        "global_indexed_chunks": get_vector_count()
    }


TOOL_REGISTRY = {
    "search_company_knowledge": {
        "description": (
            "Search company documents and retrieve evidence."
        ),
        "function": search_company_knowledge
    },
    "answer_company_question": {
        "description": (
            "Answer a company question using validated RAG."
        ),
        "function": answer_company_question
    },
    "list_company_documents": {
        "description": (
            "List company document titles and departments."
        ),
        "function": list_company_documents
    },
    "get_knowledge_statistics": {
        "description": (
            "Count company documents and global indexed chunks."
        ),
        "function": get_knowledge_statistics
    }
}


def get_available_tools():

    return [
        {
            "name": name,
            "description": tool["description"]
        }
        for name, tool in TOOL_REGISTRY.items()
    ]


def execute_tool(
    tool_name,
    question="",
    department=None
):

    if tool_name not in TOOL_REGISTRY:

        raise ValueError(
            "Tool is not allowed"
        )

    function = TOOL_REGISTRY[
        tool_name
    ]["function"]

    if tool_name in {
        "search_company_knowledge",
        "answer_company_question"
    }:

        if not question.strip():

            raise ValueError(
                "Question is required"
            )

        return function(
            question=question,
            department=department
        )

    return function(
        department=department
    )
