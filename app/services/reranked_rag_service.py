
from app.services.reranking_service import (
    search_with_reranking
)

from app.services.llm_service import (
    generate_ai_response
)

from app.services.rag_service import (
    build_rag_prompt,
    RAG_SYSTEM_PROMPT,
    NO_ANSWER
)


def generate_reranked_rag_answer(
    question,
    top_k=5,
    retrieval_k=20,
    candidate_k=30,
    department=None,
    rrf_k=60,
    keyword_weight=1.0,
    vector_weight=1.0,
    vector_min_score=0.3
):

    retrieval = search_with_reranking(
        question=question,
        top_k=top_k,
        retrieval_k=retrieval_k,
        candidate_k=candidate_k,
        department=department,
        rrf_k=rrf_k,
        keyword_weight=keyword_weight,
        vector_weight=vector_weight,
        vector_min_score=vector_min_score
    )

    retrieved_chunks = retrieval["results"]

    metadata = {
        "question": question,
        "search_type": "hybrid_reranked",
        "reranker_model": retrieval[
            "reranker_model"
        ],
        "keyword_candidates": retrieval[
            "keyword_candidates"
        ],
        "vector_candidates": retrieval[
            "vector_candidates"
        ],
        "total_candidates": retrieval[
            "total_candidates"
        ]
    }

    if not retrieved_chunks:

        return {
            **metadata,
            "answer": NO_ANSWER,
            "model": None,
            "total_sources": 0,
            "sources": []
        }

    sources = []

    for number, chunk in enumerate(
        retrieved_chunks,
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
            "rrf_score": chunk["rrf_score"],
            "rerank_score": chunk["rerank_score"],
            "original_rank": chunk["original_rank"],
            "rerank_rank": chunk["rerank_rank"],
            "rank_change": chunk["rank_change"],
            "keyword_score": chunk.get(
                "keyword_score"
            ),
            "similarity_score": chunk.get(
                "similarity_score"
            ),
            "retrieval_methods": chunk[
                "retrieval_methods"
            ]
        })

    prompt_sources = [
        {
            "source_number": source["source_number"],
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
