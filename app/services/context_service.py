
import re

import numpy as np

from app.services.embedding_service import (
    get_embedding_model
)

from app.services.token_service import (
    count_tokens,
    calculate_input_budget
)

from app.services.rag_service import (
    build_rag_prompt,
    RAG_SYSTEM_PROMPT
)


def normalize_content(text):

    return re.sub(
        r"\s+",
        " ",
        text
    ).strip().casefold()


def remove_duplicate_chunks(chunks):

    unique_chunks = []

    seen = set()

    for chunk in chunks:

        content = chunk["content"]

        key = normalize_content(content)

        if not key or key in seen:
            continue

        seen.add(key)

        unique_chunks.append(chunk)

    return unique_chunks


def split_sentences(text):

    sentences = re.split(
        r"(?<=[.!?])\s+|\n\s*\n",
        text.strip()
    )

    return [
        sentence.strip()
        for sentence in sentences
        if sentence.strip()
    ]


def compress_chunk(
    question,
    chunk,
    min_sentence_score=0.30,
    max_sentences=3,
    neighbor_window=1
):

    original_content = chunk["content"]

    sentences = split_sentences(
        original_content
    )

    if not sentences:

        return None

    model = get_embedding_model()

    embeddings = model.encode(
        [question, *sentences],
        normalize_embeddings=True
    )

    question_embedding = embeddings[0]

    sentence_embeddings = embeddings[1:]

    scores = np.dot(
        sentence_embeddings,
        question_embedding
    )

    ranked_indices = sorted(
        range(len(sentences)),
        key=lambda index: float(scores[index]),
        reverse=True
    )

    relevant_indices = [
        index
        for index in ranked_indices
        if scores[index] >= min_sentence_score
    ][:max_sentences]

    fallback_used = False

    if not relevant_indices:

        fallback_used = True

        selected_indices = list(
            range(len(sentences))
        )

        compressed_content = original_content

    else:

        selected = set()

        for index in relevant_indices:

            start = max(
                0,
                index - neighbor_window
            )

            end = min(
                len(sentences),
                index + neighbor_window + 1
            )

            selected.update(
                range(start, end)
            )

        selected_indices = sorted(selected)

        compressed_content = "\n".join(
            sentences[index]
            for index in selected_indices
        )

    return {
        **chunk,
        "original_content": original_content,
        "content": compressed_content,
        "original_characters": len(
            original_content
        ),
        "compressed_characters": len(
            compressed_content
        ),
        "selected_sentence_indices": selected_indices,
        "compression_fallback": fallback_used,
        "sentence_scores": [
            {
                "sentence_index": index,
                "sentence": sentence,
                "similarity_score": round(
                    float(
                        np.clip(
                            scores[index],
                            -1,
                            1
                        )
                    ),
                    4
                )
            }
            for index, sentence in enumerate(
                sentences
            )
        ]
    }


def create_prompt_sources(chunks):

    return [
        {
            "source_number": number,
            "title": chunk["title"],
            "department": chunk["department"],
            "content": chunk["content"]
        }
        for number, chunk in enumerate(
            chunks,
            start=1
        )
    ]


def build_complete_prompt(
    question,
    chunks
):

    prompt_sources = create_prompt_sources(
        chunks
    )

    prompt = build_rag_prompt(
        question,
        prompt_sources
    )

    return (
        RAG_SYSTEM_PROMPT
        + "\n"
        + prompt
    )


def optimize_context(
    question,
    chunks,
    total_token_budget=8192,
    reserved_output_tokens=1024,
    min_sentence_score=0.30,
    max_sentences=3,
    neighbor_window=1,
    enable_compression=True,
    use_exact_count=False
):

    input_budget = calculate_input_budget(
        total_budget=total_token_budget,
        reserved_output_tokens=reserved_output_tokens
    )

    original_characters = sum(
        len(chunk["content"])
        for chunk in chunks
    )

    original_prompt_count = count_tokens(
        build_complete_prompt(
            question,
            chunks
        )
    )

    unique_chunks = remove_duplicate_chunks(
        chunks
    )

    processed_chunks = []

    for chunk in unique_chunks:

        if enable_compression:

            processed = compress_chunk(
                question=question,
                chunk=chunk,
                min_sentence_score=min_sentence_score,
                max_sentences=max_sentences,
                neighbor_window=neighbor_window
            )

            if processed is not None:

                processed_chunks.append(
                    processed
                )

        else:

            processed_chunks.append({
                **chunk,
                "original_content": chunk["content"],
                "original_characters": len(
                    chunk["content"]
                ),
                "compressed_characters": len(
                    chunk["content"]
                ),
                "compression_fallback": False
            })

    processed_chunks = remove_duplicate_chunks(
        processed_chunks
    )

    selected_chunks = []

    budget_skipped_chunks = 0

    base_count = count_tokens(
        build_complete_prompt(
            question,
            []
        )
    )

    if base_count["tokens"] > input_budget:

        raise ValueError(
            "Token budget is too small for the base prompt"
        )

    for chunk in processed_chunks:

        trial_chunks = [
            *selected_chunks,
            chunk
        ]

        trial_prompt = build_complete_prompt(
            question,
            trial_chunks
        )

        trial_count = count_tokens(
            trial_prompt
        )

        if trial_count["tokens"] <= input_budget:

            selected_chunks.append(chunk)

        else:

            budget_skipped_chunks += 1

    final_count = count_tokens(
        build_complete_prompt(
            question,
            selected_chunks
        ),
        use_exact_count=use_exact_count
    )

    while (
        selected_chunks
        and final_count["tokens"] > input_budget
    ):

        selected_chunks.pop()

        budget_skipped_chunks += 1

        final_count = count_tokens(
            build_complete_prompt(
                question,
                selected_chunks
            ),
            use_exact_count=use_exact_count
        )

    if final_count["tokens"] > input_budget:

        raise ValueError(
            "Final prompt exceeds the token budget"
        )

    final_characters = sum(
        len(chunk["content"])
        for chunk in selected_chunks
    )

    final_estimated_tokens = count_tokens(
        build_complete_prompt(
            question,
            selected_chunks
        )
    )["tokens"]

    original_estimated_tokens = (
        original_prompt_count["tokens"]
    )

    estimated_token_reduction = 0.0

    if original_estimated_tokens > 0:

        estimated_token_reduction = round(
            (
                1
                - final_estimated_tokens
                / original_estimated_tokens
            ) * 100,
            2
        )

    character_reduction = 0.0

    if original_characters > 0:

        character_reduction = round(
            (
                1
                - final_characters
                / original_characters
            ) * 100,
            2
        )

    sources = []

    for number, chunk in enumerate(
        selected_chunks,
        start=1
    ):

        sources.append({
            **chunk,
            "source_number": number
        })

    return {
        "original_chunks": len(chunks),
        "unique_chunks": len(unique_chunks),
        "duplicate_chunks_removed": (
            len(chunks) - len(unique_chunks)
        ),
        "processed_chunks": len(processed_chunks),
        "selected_chunks": len(selected_chunks),
        "budget_skipped_chunks": budget_skipped_chunks,
        "original_characters": original_characters,
        "final_characters": final_characters,
        "character_reduction_percent": character_reduction,
        "original_estimated_prompt_tokens": (
            original_estimated_tokens
        ),
        "final_estimated_prompt_tokens": (
            final_estimated_tokens
        ),
        "estimated_token_reduction_percent": (
            estimated_token_reduction
        ),
        "final_prompt_token_count": final_count,
        "total_token_budget": total_token_budget,
        "reserved_output_tokens": reserved_output_tokens,
        "input_token_budget": input_budget,
        "remaining_input_budget": (
            input_budget - final_count["tokens"]
        ),
        "compression_enabled": enable_compression,
        "sources": sources
    }
