
import re
import numpy as np

from app.services.embedding_service import (
    get_embedding_model
)

from app.services.text_service import (
    clean_text
)

from app.services.advanced_chunking_service import (
    recursive_chunk_text
)


def split_into_sentences(text):

    sentences = re.split(
        r"(?<=[.!?])\s+|\n+",
        text
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def calculate_sentence_similarities(sentences):

    if len(sentences) < 2:
        return []

    model = get_embedding_model()

    embeddings = model.encode(
        sentences,
        normalize_embeddings=True
    )

    similarities = []

    for index in range(len(embeddings) - 1):

        score = np.dot(
            embeddings[index],
            embeddings[index + 1]
        )

        similarities.append(
            float(np.clip(score, -1, 1))
        )

    return similarities


def semantic_chunk_text(
    text,
    similarity_threshold=0.35,
    max_chunk_size=500
):

    if not -1 <= similarity_threshold <= 1:
        raise ValueError(
            "Similarity threshold must be between -1 and 1"
        )

    if max_chunk_size <= 0:
        raise ValueError(
            "Maximum chunk size must be positive"
        )

    cleaned_text = clean_text(text)

    if not cleaned_text:
        return []

    sentences = split_into_sentences(
        cleaned_text
    )

    similarities = calculate_sentence_similarities(
        sentences
    )

    groups = []

    current_group = [sentences[0]]

    for index in range(1, len(sentences)):

        sentence = sentences[index]

        similarity = similarities[index - 1]

        proposed_chunk = " ".join(
            current_group + [sentence]
        )

        if (
            similarity < similarity_threshold
            or len(proposed_chunk) > max_chunk_size
        ):

            groups.append(
                " ".join(current_group)
            )

            current_group = [sentence]

        else:

            current_group.append(sentence)

    if current_group:

        groups.append(
            " ".join(current_group)
        )

    final_chunks = []

    for group in groups:

        if len(group) > max_chunk_size:

            smaller_chunks = recursive_chunk_text(
                group,
                chunk_size=max_chunk_size,
                overlap=0
            )

            final_chunks.extend([
                chunk["content"]
                for chunk in smaller_chunks
            ])

        else:

            final_chunks.append(group)

    return [
        {
            "chunk_number": index,
            "content": chunk,
            "character_count": len(chunk),
            "chunking_strategy": "semantic_v1"
        }
        for index, chunk in enumerate(
            final_chunks,
            start=1
        )
    ]
