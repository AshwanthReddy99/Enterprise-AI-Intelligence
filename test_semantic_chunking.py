
from app.services.advanced_chunking_service import (
    recursive_chunk_text
)

from app.services.semantic_chunking_service import (
    split_into_sentences,
    calculate_sentence_similarities,
    semantic_chunk_text
)


text = """
Employees are eligible for 24 paid leaves per year.
Leave requests must be approved by the manager.
Employees can apply for annual leave through the HR portal.
Employees must change their passwords every 90 days.
Strong passwords are required to protect company accounts.
Company laptops must have antivirus software installed.
Employee salaries are paid every month.
Performance bonuses are distributed annually.
The finance department manages salary payments.
"""


print("=" * 60)
print("SENTENCE SPLITTING")
print("=" * 60)

sentences = split_into_sentences(text)

for index, sentence in enumerate(
    sentences,
    start=1
):

    print(f"S{index}: {sentence}")


print("\n" + "=" * 60)
print("SENTENCE SIMILARITY")
print("=" * 60)

similarities = calculate_sentence_similarities(
    sentences
)

for index, score in enumerate(similarities):

    print(
        f"S{index + 1} -> S{index + 2}: "
        f"{score:.4f}"
    )


print("\n" + "=" * 60)
print("RECURSIVE CHUNKING")
print("=" * 60)

recursive_chunks = recursive_chunk_text(
    text,
    chunk_size=500,
    overlap=50
)

for chunk in recursive_chunks:

    print("\nChunk:", chunk["chunk_number"])
    print("Characters:", chunk["character_count"])
    print(chunk["content"])


print("\n" + "=" * 60)
print("SEMANTIC CHUNKING")
print("=" * 60)

semantic_chunks = semantic_chunk_text(
    text,
    similarity_threshold=0.35,
    max_chunk_size=500
)

for chunk in semantic_chunks:

    print("\nChunk:", chunk["chunk_number"])
    print("Characters:", chunk["character_count"])
    print(chunk["content"])


print("\n" + "=" * 60)
print("COMPARISON")
print("=" * 60)

print("Total sentences:", len(sentences))

print(
    "Recursive chunks:",
    len(recursive_chunks)
)

print(
    "Semantic chunks:",
    len(semantic_chunks)
)


assert len(sentences) == 9

assert len(similarities) == 8

assert semantic_chunks

assert all(
    chunk["character_count"] <= 500
    for chunk in semantic_chunks
)

assert semantic_chunk_text("") == []

assert len(
    semantic_chunk_text("Employees receive paid leave.")
) == 1

print("\nAll basic validation tests: PASSED")
