
from app.services.query_service import (
    transform_query,
    normalize_query
)

from app.services.hybrid_service import (
    hybrid_search
)

from app.services.reranking_service import (
    rerank_chunks,
    RERANKER_MODEL_NAME
)


def fuse_query_results(
    query_results,
    top_k=20,
    rrf_k=60
):

    if rrf_k <= 0:

        raise ValueError(
            "RRF constant must be positive"
        )

    combined = {}

    for query_result in query_results:

        query = query_result["query"]

        results = query_result["results"]

        seen = set()

        for rank, chunk in enumerate(
            results,
            start=1
        ):

            point_id = chunk["point_id"]

            if point_id in seen:
                continue

            seen.add(point_id)

            if point_id not in combined:

                combined[point_id] = {
                    **chunk,
                    "multi_query_score": 0.0,
                    "matched_queries": [],
                    "query_rankings": []
                }

            entry = combined[point_id]

            entry["multi_query_score"] += (
                1 / (rrf_k + rank)
            )

            entry["matched_queries"].append(
                query
            )

            entry["query_rankings"].append({
                "query": query,
                "rank": rank,
                "rrf_score": chunk.get(
                    "rrf_score"
                ),
                "keyword_score": chunk.get(
                    "keyword_score"
                ),
                "similarity_score": chunk.get(
                    "similarity_score"
                )
            })

    results = list(combined.values())

    for chunk in results:

        chunk["query_match_count"] = len(
            chunk["matched_queries"]
        )

    results.sort(
        key=lambda item: (
            -item["multi_query_score"],
            item["point_id"]
        )
    )

    return results[:top_k]


def multi_query_search(
    question,
    top_k=5,
    max_queries=4,
    per_query_k=10,
    candidate_k=20,
    rerank_k=20,
    department=None,
    rrf_k=60,
    keyword_weight=1.0,
    vector_weight=1.0,
    vector_min_score=0.3,
    enable_reranking=True,
    enable_transformation=True
):

    question = normalize_query(question)

    if not question:

        raise ValueError(
            "Question cannot be empty"
        )

    if not 1 <= top_k <= rerank_k:

        raise ValueError(
            "rerank_k must be at least top_k"
        )

    if candidate_k < per_query_k:

        raise ValueError(
            "candidate_k must be at least per_query_k"
        )

    if enable_transformation:

        transformation = transform_query(
            question=question,
            max_queries=max_queries
        )

    else:

        transformation = {
            "original_query": question,
            "rewritten_query": question,
            "expanded_query": question,
            "alternative_queries": [],
            "search_queries": [question],
            "total_queries": 1,
            "model": None,
            "fallback_used": False
        }

    queries = transformation[
        "search_queries"
    ]

    query_results = []

    for query in queries:

        retrieval = hybrid_search(
            question=query,
            top_k=per_query_k,
            candidate_k=candidate_k,
            department=department,
            rrf_k=rrf_k,
            keyword_weight=keyword_weight,
            vector_weight=vector_weight,
            vector_min_score=vector_min_score
        )

        query_results.append({
            "query": query,
            "keyword_candidates": retrieval[
                "keyword_candidates"
            ],
            "vector_candidates": retrieval[
                "vector_candidates"
            ],
            "total_results": len(
                retrieval["results"]
            ),
            "results": retrieval["results"]
        })

    unique_point_ids = {
        chunk["point_id"]
        for result in query_results
        for chunk in result["results"]
    }

    fused_results = fuse_query_results(
        query_results=query_results,
        top_k=rerank_k,
        rrf_k=rrf_k
    )

    if enable_reranking:

        final_results = rerank_chunks(
            question=question,
            chunks=fused_results,
            top_k=top_k
        )

    else:

        final_results = fused_results[:top_k]

    return {
        "question": question,
        "search_type": "multi_query_hybrid",
        "query_transformation": transformation,
        "total_queries": len(queries),
        "total_retrieved_chunks": sum(
            result["total_results"]
            for result in query_results
        ),
        "total_unique_chunks": len(
            unique_point_ids
        ),
        "total_fused_candidates": len(
            fused_results
        ),
        "reranking_enabled": enable_reranking,
        "reranker_model": (
            RERANKER_MODEL_NAME
            if enable_reranking
            else None
        ),
        "query_results": query_results,
        "before_reranking": fused_results,
        "total_results": len(final_results),
        "results": final_results
    }
