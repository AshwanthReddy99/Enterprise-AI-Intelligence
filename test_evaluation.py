
from app.services.evaluation_service import (
    calculate_retrieval_metrics,
    evaluate_answer_correctness,
    average_metric
)

from app.services.evaluation_dataset import (
    get_evaluation_dataset
)


print("=" * 50)
print("RAG EVALUATION TESTS")
print("=" * 50)


dataset = get_evaluation_dataset()

assert len(dataset) == 12

print("Test 1: Evaluation dataset - PASSED")


sources = [
    {
        "content": (
            "Employees receive 24 paid "
            "leaves per year."
        )
    },
    {
        "content": (
            "Employees must change passwords "
            "every 90 days."
        )
    }
]


metrics = calculate_retrieval_metrics(
    sources=sources,
    expected_evidence=[
        "24 paid leaves per year"
    ]
)

assert metrics["evidence_recall"] == 1.0

assert metrics["chunk_precision"] == 0.5

assert metrics["reciprocal_rank"] == 1.0

print("Test 2: Retrieval metrics - PASSED")


metrics = calculate_retrieval_metrics(
    sources=[],
    expected_evidence=["24 paid leaves"]
)

assert metrics["evidence_recall"] == 0.0

assert metrics["chunk_precision"] == 0.0

assert metrics["reciprocal_rank"] == 0.0

print("Test 3: Empty retrieval - PASSED")


correctness = evaluate_answer_correctness(
    question="How many paid leaves?",
    expected_answer="24 paid leaves",
    generated_answer=(
        "Employees receive 24 paid leaves "
        "per year. [1]"
    )
)

assert correctness["correct"] is True

print("Test 4: Correct answer - PASSED")


correctness = evaluate_answer_correctness(
    question="How many paid leaves?",
    expected_answer="24 paid leaves",
    generated_answer="Employees receive 30 paid leaves."
)

assert correctness["correct"] is False

print("Test 5: Incorrect answer - PASSED")


assert average_metric(
    [1.0, 0.5, None]
) == 0.75

assert average_metric(
    [None, None]
) is None

print("Test 6: Aggregate metrics - PASSED")


print("=" * 50)
print("ALL RAG EVALUATION TESTS PASSED")
print("=" * 50)
