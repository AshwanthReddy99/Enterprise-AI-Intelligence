
from functools import lru_cache

import numpy as np
from sentence_transformers import SentenceTransformer


MODEL_NAME = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def get_embedding_model():

    return SentenceTransformer(MODEL_NAME)


def generate_embedding(text):

    model = get_embedding_model()

    embedding = model.encode(
        text,
        normalize_embeddings=True
    )

    return embedding.tolist()


def calculate_similarity(text1, text2):

    model = get_embedding_model()

    embeddings = model.encode(
        [text1, text2],
        normalize_embeddings=True
    )

    score = np.dot(
        embeddings[0],
        embeddings[1]
    )

    return float(np.clip(score, -1, 1))


def search_relevant_chunks(
    question,
    chunks,
    top_k=3
):

    if not chunks:
        return []

    model = get_embedding_model()

    question_embedding = model.encode(
        question,
        normalize_embeddings=True
    )

    chunk_texts = [
        chunk["content"]
        for chunk in chunks
    ]

    chunk_embeddings = model.encode(
        chunk_texts,
        normalize_embeddings=True
    )

    scores = np.dot(
        chunk_embeddings,
        question_embedding
    )

    results = []

    for index, chunk in enumerate(chunks):

        results.append({
            "chunk_number": chunk["chunk_number"],
            "content": chunk["content"],
            "similarity_score": round(
                float(np.clip(scores[index], -1, 1)),
                4
            )
        })

    results.sort(
        key=lambda item: item["similarity_score"],
        reverse=True
    )

    return results[:top_k]
