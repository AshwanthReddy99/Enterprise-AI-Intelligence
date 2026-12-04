
import re

from rank_bm25 import BM25Okapi

from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue
)

from app.database.vector_connection import (
    client,
    COLLECTION_NAME
)


MAX_CORPUS_SIZE = 10000


def tokenize(text):

    return re.findall(
        r"\b[\w]+(?:[-_][\w]+)*\b",
        text.lower()
    )


def get_indexed_chunks(department=None):

    chunks = []

    offset = None

    query_filter = None

    if department:

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="department",
                    match=MatchValue(
                        value=department
                    )
                )
            ]
        )

    while True:

        points, next_offset = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=query_filter,
            limit=100,
            offset=offset,
            with_payload=True,
            with_vectors=False
        )

        for point in points:

            payload = point.payload or {}

            if not payload.get("content"):
                continue

            chunks.append({
                "point_id": str(point.id),
                **payload
            })

            if len(chunks) > MAX_CORPUS_SIZE:

                raise ValueError(
                    "Keyword search corpus limit exceeded"
                )

        if next_offset is None:
            break

        offset = next_offset

    return chunks


def search_keywords(
    question,
    top_k=5,
    department=None
):

    query_tokens = tokenize(question)

    if not query_tokens:
        return []

    chunks = get_indexed_chunks(
        department=department
    )

    if not chunks:
        return []

    valid_chunks = []

    tokenized_corpus = []

    for chunk in chunks:

        tokens = tokenize(
            chunk["content"]
        )

        if tokens:

            valid_chunks.append(chunk)

            tokenized_corpus.append(tokens)

    if not tokenized_corpus:
        return []

    bm25 = BM25Okapi(
        tokenized_corpus
    )

    scores = bm25.get_scores(
        query_tokens
    )

    query_terms = set(query_tokens)

    results = []

    for index, chunk in enumerate(
        valid_chunks
    ):

        matching_terms = query_terms.intersection(
            tokenized_corpus[index]
        )

        if not matching_terms:
            continue

        results.append({
            **chunk,
            "keyword_score": float(
                scores[index]
            ),
            "matched_keywords": sorted(
                matching_terms
            )
        })

    results.sort(
        key=lambda item: (
            -item["keyword_score"],
            -len(item["matched_keywords"]),
            item["point_id"]
        )
    )

    return results[:top_k]
