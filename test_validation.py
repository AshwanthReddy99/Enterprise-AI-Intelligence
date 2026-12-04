
from app.services.validation_service import (
    validate_citations
)


sources = [
    {
        "source_number": 1,
        "title": "HR Policy",
        "department": "HR",
        "content": (
            "Employees are eligible for "
            "24 paid leaves per year."
        )
    },
    {
        "source_number": 2,
        "title": "IT Policy",
        "department": "IT",
        "content": (
            "Employees must change passwords "
            "every 90 days."
        )
    }
]


print("=" * 50)
print("CITATION VALIDATION TESTS")
print("=" * 50)


result = validate_citations(
    "Employees receive 24 paid leaves. [1]",
    sources
)

assert result[
    "citation_validation_passed"
] is True

print("Test 1: Valid citation - PASSED")


result = validate_citations(
    "Employees receive 24 paid leaves. [99]",
    sources
)

assert result[
    "citation_validation_passed"
] is False

assert result["invalid_citations"] == [99]

print("Test 2: Invalid citation - PASSED")


result = validate_citations(
    "Employees receive 24 paid leaves.",
    sources
)

assert result[
    "citation_validation_passed"
] is False

print("Test 3: Missing citation - PASSED")


result = validate_citations(
    "Company HR and IT policies. [1, 2]",
    sources
)

assert result["valid_citations"] == [1, 2]

assert result[
    "citation_validation_passed"
] is True

print("Test 4: Multiple citations - PASSED")


result = validate_citations(
    "Company policies. [1] [99]",
    sources
)

assert result[
    "citation_validation_passed"
] is False

print("Test 5: Mixed citations - PASSED")


print("=" * 50)
print("ALL CITATION TESTS PASSED")
print("=" * 50)
