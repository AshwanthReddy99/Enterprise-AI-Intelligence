
from typing import Literal

from app.services.text_service import (
    clean_text
)

from app.services.advanced_chunking_service import (
    recursive_chunk_text
)

from app.services.semantic_chunking_service import (
    semantic_chunk_text
)


ChunkingStrategy = Literal[
    "recursive",
    "semantic"
]

DEFAULT_CHUNK_SIZE = 500

DEFAULT_CHUNK_OVERLAP = 50

DEFAULT_SIMILARITY_THRESHOLD = 0.35


def create_chunks(
    text,
    strategy="recursive",
    chunk_size=DEFAULT_CHUNK_SIZE,
    overlap=DEFAULT_CHUNK_OVERLAP,
    similarity_threshold=DEFAULT_SIMILARITY_THRESHOLD
):

    if strategy not in ("recursive", "semantic"):

        raise ValueError(
            "Unsupported chunking strategy"
        )

    if chunk_size <= 0:

        raise ValueError(
            "Chunk size must be positive"
        )

    if not -1 <= similarity_threshold <= 1:

        raise ValueError(
            "Invalid similarity threshold"
        )

    if strategy == "recursive":

        if overlap < 0 or overlap >= chunk_size:

            raise ValueError(
                "Invalid chunk overlap"
            )

    cleaned_text = clean_text(text)

    if not cleaned_text:

        return []

    if strategy == "recursive":

        chunks = recursive_chunk_text(
            cleaned_text,
            chunk_size=chunk_size,
            overlap=overlap
        )

    else:

        chunks = semantic_chunk_text(
            cleaned_text,
            similarity_threshold=similarity_threshold,
            max_chunk_size=chunk_size
        )

    for chunk in chunks:

        chunk["chunking_strategy"] = (
            f"{strategy}_v1"
        )

        chunk["chunk_size"] = chunk_size

        chunk["chunk_overlap"] = (
            overlap
            if strategy == "recursive"
            else 0
        )

        chunk["similarity_threshold"] = (
            similarity_threshold
            if strategy == "semantic"
            else None
        )

    return chunks
