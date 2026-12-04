
from app.services.keyword_service import (
    search_keywords
)

from app.services.vector_service import (
    search_vectors
)


def reciprocal_rank_fusion(
    keyword_results,
    vector_results,
    top_k=5,
    rrf_k=60,
    keyword_weight=1.0,
    vector_weight=1.0
):

    if rrf_k <= 0:

        raise ValueError(
            "RRF constant must be positive"
        )

    if keyword_weight < 0 or vector_weight < 0:

        raise ValueError(
            "Weights cannot be negative"
        )

    if keyword_weight == 0 and vector_weight == 0:

        raise ValueError(
            "At least one weight must be positive"
        )

    combined_results = {}

    rankings = [
        (
            keyword_results,
            "keyword",
            keyword_weight
        ),
        (
            vector_results,
            "vector",
            vector_weight
        )
    ]

    for results, method, weight in rankings:

        if weight == 0:
            continue

        seen = set()

        for rank, item in enumerate(
            results,
            start=1
        ):

            point_id = item["point_id"]

            if point_id in seen:
                continue

            seen.add(point_id)

            if point_id not in combined_results:

                combined_results[point_id] = {
                    **item,
                    "rrf_score": 0.0,
                    "keyword_rank": None,
                    "vector_rank": None,
                    "keyword_score": None,
                    "similarity_score": None,
                    "matched_keywords": [],
                    "retrieval_methods": []
                }

            entry = combined_results[point_id]

            entry["rrf_score"] += (
                weight / (rrf_k + rank)
            )

            entry["retrieval_methods"].append(
                method
            )

            if method == "keyword":

                entry["keyword_rank"] = rank

                entry["keyword_score"] = item.get(
                    "keyword_score"
                )

                entry["matched_keywords"] = item.get(
                    "matched_keywords",
                    []
                )

            else:

                entry["vector_rank"] = rank

                entry["similarity_score"] = item.get(
                    "similarity_score"
                )

    results = list(
        combined_results.values()
    )

    results.sort(
        key=lambda item: (
            -item["rrf_score"],
            item["point_id"]
        )
    )

    return results[:top_k]


def hybrid_search(
    question,
    top_k=5,
    candidate_k=10,
    department=None,
    rrf_k=60,
    keyword_weight=1.0,
    vector_weight=1.0,
    vector_min_score=0.3
):

    if candidate_k < top_k:

        raise ValueError(
            "candidate_k must be at least top_k"
        )

    keyword_results = []

    vector_results = []

    if keyword_weight > 0:

        keyword_results = search_keywords(
            question=question,
            top_k=candidate_k,
            department=department
        )

    if vector_weight > 0:

        vector_results = search_vectors(
            question=question,
            top_k=candidate_k,
            department=department
        )

        vector_results = [
            item
            for item in vector_results
            if item["similarity_score"] >= vector_min_score
        ]

    results = reciprocal_rank_fusion(
        keyword_results=keyword_results,
        vector_results=vector_results,
        top_k=top_k,
        rrf_k=rrf_k,
        keyword_weight=keyword_weight,
        vector_weight=vector_weight
    )

    return {
        "question": question,
        "search_type": "hybrid",
        "keyword_candidates": len(
            keyword_results
        ),
        "vector_candidates": len(
            vector_results
        ),
        "total_results": len(results),
        "results": results
    }
