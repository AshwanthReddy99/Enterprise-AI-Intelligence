
from app.services.multi_query_service import (
    multi_query_search
)

from app.services.llm_service import (
    generate_ai_response
)

from app.services.rag_service import (
    build_rag_prompt,
    RAG_SYSTEM_PROMPT,
    NO_ANSWER
)


def generate_multi_query_rag_answer(
    question,
    **parameters
):

    retrieval = multi_query_search(
        question=question,
        **parameters
    )

    chunks = retrieval["results"]

    metadata = {
        "question": question,
        "search_type": "multi_query_rag",
        "query_transformation": retrieval[
            "query_transformation"
        ],
        "total_queries": retrieval[
            "total_queries"
        ],
        "total_retrieved_chunks": retrieval[
            "total_retrieved_chunks"
        ],
        "total_unique_chunks": retrieval[
            "total_unique_chunks"
        ],
        "total_fused_candidates": retrieval[
            "total_fused_candidates"
        ],
        "reranking_enabled": retrieval[
            "reranking_enabled"
        ],
        "reranker_model": retrieval[
            "reranker_model"
        ]
    }

    if not chunks:

        return {
            **metadata,
            "answer": NO_ANSWER,
            "model": None,
            "total_sources": 0,
            "sources": []
        }

    sources = []

    for number, chunk in enumerate(
        chunks,
        start=1
    ):

        sources.append({
            "source_number": number,
            "point_id": chunk["point_id"],
            "document_id": chunk["document_id"],
            "title": chunk["title"],
            "department": chunk["department"],
            "chunk_number": chunk["chunk_number"],
            "content": chunk["content"],
            "chunking_strategy": chunk.get(
                "chunking_strategy"
            ),
            "multi_query_score": chunk[
                "multi_query_score"
            ],
            "query_match_count": chunk[
                "query_match_count"
            ],
            "matched_queries": chunk[
                "matched_queries"
            ],
            "query_rankings": chunk[
                "query_rankings"
            ],
            "rerank_score": chunk.get(
                "rerank_score"
            ),
            "rerank_rank": chunk.get(
                "rerank_rank"
            ),
            "original_rank": chunk.get(
                "original_rank"
            )
        })

    prompt_sources = [
        {
            "source_number": source[
                "source_number"
            ],
            "title": source["title"],
            "department": source["department"],
            "content": source["content"]
        }
        for source in sources
    ]

    prompt = build_rag_prompt(
        question,
        prompt_sources
    )

    result = generate_ai_response(
        prompt,
        system_instruction=RAG_SYSTEM_PROMPT
    )

    return {
        **metadata,
        "answer": result["answer"],
        "model": result["model"],
        "total_sources": len(sources),
        "sources": sources
    }
