
from app.services.context_service import (
    optimize_context
)


question = (
    "How many paid leaves do employees "
    "receive every year?"
)


chunks = [
    {
        "point_id": "chunk-1",
        "document_id": "doc-1",
        "title": "HR Policy",
        "department": "HR",
        "chunk_number": 1,
        "content": (
            "Employees must work eight hours daily. "
            "Employees receive 24 paid leaves per year. "
            "Manager approval is required before taking leave. "
            "Performance reviews occur every six months."
        )
    },
    {
        "point_id": "chunk-2",
        "document_id": "doc-1",
        "title": "HR Policy",
        "department": "HR",
        "chunk_number": 2,
        "content": (
            "Employees must work eight hours daily. "
            "Employees receive 24 paid leaves per year. "
            "Manager approval is required before taking leave. "
            "Performance reviews occur every six months."
        )
    },
    {
        "point_id": "chunk-3",
        "document_id": "doc-2",
        "title": "Employee Handbook",
        "department": "HR",
        "chunk_number": 1,
        "content": (
            "Employees can work remotely two days per week. "
            "Employees must serve a 60-day notice period."
        )
    }
]


result = optimize_context(
    question=question,
    chunks=chunks,
    total_token_budget=8192,
    reserved_output_tokens=1024,
    min_sentence_score=0.30,
    max_sentences=2,
    neighbor_window=1,
    enable_compression=True,
    use_exact_count=False
)


print("=" * 60)
print("CONTEXT OPTIMIZATION TEST")
print("=" * 60)

print("\nQuestion:", question)

print(
    "\nOriginal chunks:",
    result["original_chunks"]
)

print(
    "Unique chunks:",
    result["unique_chunks"]
)

print(
    "Duplicate chunks removed:",
    result["duplicate_chunks_removed"]
)

print(
    "Selected chunks:",
    result["selected_chunks"]
)

print(
    "Original estimated prompt tokens:",
    result["original_estimated_prompt_tokens"]
)

print(
    "Final estimated prompt tokens:",
    result["final_estimated_prompt_tokens"]
)

print(
    "Estimated token reduction:",
    result["estimated_token_reduction_percent"],
    "%"
)


for source in result["sources"]:

    print("\n" + "=" * 60)

    print(
        "Source:",
        source["source_number"]
    )

    print(
        "Original:",
        source["original_content"]
    )

    print(
        "Compressed:",
        source["content"]
    )


assert result["duplicate_chunks_removed"] == 1

assert result["unique_chunks"] == 2

assert (
    result["final_prompt_token_count"]["tokens"]
    <= result["input_token_budget"]
)

assert any(
    "24 paid leaves" in source["content"]
    for source in result["sources"]
)

assert [
    source["source_number"]
    for source in result["sources"]
] == list(
    range(1, len(result["sources"]) + 1)
)


print("\n" + "=" * 60)
print("Context optimization tests: PASSED")
