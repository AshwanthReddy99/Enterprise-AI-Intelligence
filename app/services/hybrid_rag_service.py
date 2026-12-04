
from app.services.hybrid_service import (
    hybrid_search
)

from app.services.llm_service import (
    generate_ai_response
)

from app.services.rag_service import (
    build_rag_prompt,
    RAG_SYSTEM_PROMPT,
    NO_ANSWER
)


def generate_hybrid_rag_answer(
    question,
    top_k=5,
    candidate_k=10,
    department=None,
    rrf_k=60,
    keyword_weight=1.0,
    vector_weight=1.0,
    vector_min_score=0.3
):

    retrieval = hybrid_search(
        question=question,
        top_k=top_k,
        candidate_k=candidate_k,
        department=department,
        rrf_k=rrf_k,
        keyword_weight=keyword_weight,
        vector_weight=vector_weight,
        vector_min_score=vector_min_score
    )

    retrieved_chunks = retrieval["results"]

    if not retrieved_chunks:

        return {
            "question": question,
            "answer": NO_ANSWER,
            "model": None,
            "search_type": "hybrid",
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
            "document_id": chunk["document_id"],
            "title": chunk["title"],
            "department": chunk["department"],
            "chunk_number": chunk["chunk_number"],
            "content": chunk["content"],
            "chunking_strategy": chunk.get(
                "chunking_strategy"
            ),
            "rrf_score": chunk["rrf_score"],
            "keyword_score": chunk.get(
                "keyword_score"
            ),
            "similarity_score": chunk.get(
                "similarity_score"
            ),
            "keyword_rank": chunk.get(
                "keyword_rank"
            ),
            "vector_rank": chunk.get(
                "vector_rank"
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
        "question": question,
        "answer": result["answer"],
        "model": result["model"],
        "search_type": "hybrid",
        "keyword_candidates": retrieval[
            "keyword_candidates"
        ],
        "vector_candidates": retrieval[
            "vector_candidates"
        ],
        "total_sources": len(sources),
        "sources": sources
    }
