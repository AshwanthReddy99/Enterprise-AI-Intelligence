
from functools import lru_cache
import numpy as np

from sentence_transformers import CrossEncoder

from app.services.hybrid_service import (
    hybrid_search
)


RERANKER_MODEL_NAME = (
    "cross-encoder/ms-marco-MiniLM-L-6-v2"
)


@lru_cache(maxsize=1)
def get_reranker_model():

    model = CrossEncoder(
        RERANKER_MODEL_NAME,
        max_length=512,
        device="cpu"
    )

    return model


def rerank_chunks(
    question,
    chunks,
    top_k=5
):

    if top_k <= 0:

        raise ValueError(
            "top_k must be positive"
        )

    if not chunks:

        return []

    model = get_reranker_model()

    sentence_pairs = [
        (
            question,
            chunk["content"]
        )
        for chunk in chunks
    ]

    scores = model.predict(
        sentence_pairs,
        batch_size=8,
        show_progress_bar=False
    )

    scores = np.asarray(
        scores
    ).reshape(-1)

    if len(scores) != len(chunks):

        raise ValueError(
            "Unexpected reranker output"
        )

    if not np.all(np.isfinite(scores)):

        raise ValueError(
            "Invalid reranking scores"
        )

    reranked_results = []

    for index, chunk in enumerate(
        chunks
    ):

        reranked_results.append({
            **chunk,
            "original_rank": index + 1,
            "rerank_score": float(
                scores[index]
            )
        })

    reranked_results.sort(
        key=lambda item: (
            -item["rerank_score"],
            item["original_rank"]
        )
    )

    final_results = reranked_results[:top_k]

    for rank, chunk in enumerate(
        final_results,
        start=1
    ):

        chunk["rerank_rank"] = rank

        chunk["rank_change"] = (
            chunk["original_rank"] - rank
        )

    return final_results


def search_with_reranking(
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

    if not 1 <= top_k <= retrieval_k <= candidate_k:

        raise ValueError(
            "Required: top_k <= retrieval_k <= candidate_k"
        )

    retrieval = hybrid_search(
        question=question,
        top_k=retrieval_k,
        candidate_k=candidate_k,
        department=department,
        rrf_k=rrf_k,
        keyword_weight=keyword_weight,
        vector_weight=vector_weight,
        vector_min_score=vector_min_score
    )

    retrieved_chunks = retrieval["results"]

    reranked_results = rerank_chunks(
        question=question,
        chunks=retrieved_chunks,
        top_k=top_k
    )

    return {
        "question": question,
        "search_type": "hybrid_reranked",
        "reranker_model": RERANKER_MODEL_NAME,
        "keyword_candidates": retrieval[
            "keyword_candidates"
        ],
        "vector_candidates": retrieval[
            "vector_candidates"
        ],
        "total_candidates": len(
            retrieved_chunks
        ),
        "total_results": len(
            reranked_results
        ),
        "before_reranking": retrieved_chunks,
        "results": reranked_results
    }
