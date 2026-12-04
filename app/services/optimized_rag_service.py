
from app.services.multi_query_service import (
    multi_query_search
)

from app.services.context_service import (
    optimize_context,
    create_prompt_sources
)

from app.services.llm_service import (
    generate_ai_response
)

from app.services.rag_service import (
    build_rag_prompt,
    RAG_SYSTEM_PROMPT,
    NO_ANSWER
)


def retrieve_optimized_context(
    question,
    total_token_budget=8192,
    reserved_output_tokens=1024,
    min_sentence_score=0.30,
    max_sentences=3,
    neighbor_window=1,
    enable_compression=True,
    use_exact_count=False,
    **retrieval_parameters
):

    retrieval = multi_query_search(
        question=question,
        **retrieval_parameters
    )

    optimization = optimize_context(
        question=question,
        chunks=retrieval["results"],
        total_token_budget=total_token_budget,
        reserved_output_tokens=reserved_output_tokens,
        min_sentence_score=min_sentence_score,
        max_sentences=max_sentences,
        neighbor_window=neighbor_window,
        enable_compression=enable_compression,
        use_exact_count=use_exact_count
    )

    return {
        "question": question,
        "search_type": "optimized_multi_query",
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
        "reranking_enabled": retrieval[
            "reranking_enabled"
        ],
        "reranker_model": retrieval[
            "reranker_model"
        ],
        "optimization": optimization
    }


def generate_optimized_rag_answer(
    question,
    **parameters
):

    retrieval = retrieve_optimized_context(
        question=question,
        **parameters
    )

    optimization = retrieval[
        "optimization"
    ]

    sources = optimization["sources"]

    metadata = {
        **retrieval,
        "search_type": "context_optimized_rag"
    }

    if not sources:

        return {
            **metadata,
            "answer": NO_ANSWER,
            "model": None,
            "total_sources": 0,
            "usage": None,
            "sources": [],
            "context_status": (
                "no_context_selected"
            )
        }

    prompt_sources = create_prompt_sources(
        sources
    )

    prompt = build_rag_prompt(
        question,
        prompt_sources
    )

    result = generate_ai_response(
        prompt,
        system_instruction=RAG_SYSTEM_PROMPT,
        max_output_tokens=optimization[
            "reserved_output_tokens"
        ]
    )

    usage = result.get("usage")

    reported_budget_exceeded = None

    if usage is not None:

        actual_total = usage.get(
            "total_tokens"
        )

        if actual_total is not None:

            reported_budget_exceeded = (
                actual_total
                > optimization["total_token_budget"]
            )

    return {
        **metadata,
        "answer": result["answer"],
        "model": result["model"],
        "total_sources": len(sources),
        "usage": usage,
        "reported_budget_exceeded": (
            reported_budget_exceeded
        ),
        "sources": sources,
        "context_status": "context_selected"
    }
