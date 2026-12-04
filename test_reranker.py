
from app.services.reranking_service import (
    rerank_chunks,
    RERANKER_MODEL_NAME
)


question = (
    "How do I resolve ERR-104 "
    "when my password reset link has expired?"
)


chunks = [
    {
        "point_id": "chunk-1",
        "content": (
            "Employees must change their "
            "passwords every 90 days."
        )
    },
    {
        "point_id": "chunk-2",
        "content": (
            "Employees are eligible for "
            "24 paid leaves per year."
        )
    },
    {
        "point_id": "chunk-3",
        "content": (
            "ERR-104 occurs when a password "
            "reset token expires. Request a "
            "new password reset link from "
            "the employee portal."
        )
    },
    {
        "point_id": "chunk-4",
        "content": (
            "Restart the VPN client and "
            "verify the network connection."
        )
    },
    {
        "point_id": "chunk-5",
        "content": (
            "Employees can recover their "
            "accounts through the IT helpdesk."
        )
    }
]


print("=" * 60)
print("CROSS-ENCODER RERANKING TEST")
print("=" * 60)

print("\nModel:", RERANKER_MODEL_NAME)

print("\nQuestion:", question)


print("\n" + "=" * 60)
print("BEFORE RERANKING")
print("=" * 60)

for index, chunk in enumerate(
    chunks,
    start=1
):

    print(
        f"\nRank {index}: "
        f"{chunk['content']}"
    )


results = rerank_chunks(
    question=question,
    chunks=chunks,
    top_k=3
)


print("\n" + "=" * 60)
print("AFTER RERANKING")
print("=" * 60)

for chunk in results:

    print("\nNew rank:", chunk["rerank_rank"])

    print(
        "Original rank:",
        chunk["original_rank"]
    )

    print(
        "Rerank score:",
        round(chunk["rerank_score"], 4)
    )

    print(
        "Rank change:",
        chunk["rank_change"]
    )

    print("Content:", chunk["content"])


assert len(results) == 3

assert all(
    results[i]["rerank_score"]
    >= results[i + 1]["rerank_score"]
    for i in range(len(results) - 1)
)

assert rerank_chunks(
    question,
    []
) == []


print("\n" + "=" * 60)

print("Basic validation tests: PASSED")

if results[0]["point_id"] == "chunk-3":

    print("Expected relevant chunk ranked first.")

else:

    print(
        "Expected chunk was not ranked first. "
        "Inspect model relevance."
    )
