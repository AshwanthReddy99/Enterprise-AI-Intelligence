
from copy import deepcopy

from app.services.decision_service import (
    validate_report_citations
)


sources = [
    {
        "source_number": 1,
        "document_id": "test-document",
        "title": "Sales_Report.txt",
        "department": "Business",
        "content": (
            "Mumbai revenue is INR 8,00,000."
        )
    }
]


report = {
    "executive_summary": (
        "Mumbai revenue is INR 8,00,000. [1]"
    ),
    "key_findings": [
        "Mumbai generated INR 8,00,000. [1]"
    ],
    "recommendations": [],
    "risks": [],
    "missing_information": []
}


# Test 1: Valid citations

result = validate_report_citations(
    report,
    sources
)

assert result["is_valid"] is True

print("PASS: Valid citations")


# Test 2: Invalid source number

invalid_report = deepcopy(report)

invalid_report["key_findings"] = [
    "Mumbai generated INR 8,00,000. [99]"
]

result = validate_report_citations(
    invalid_report,
    sources
)

assert result["is_valid"] is False

print("PASS: Invalid citations rejected")


# Test 3: Missing citation

missing_report = deepcopy(report)

missing_report["key_findings"] = [
    "Mumbai generated INR 8,00,000."
]

result = validate_report_citations(
    missing_report,
    sources
)

assert result["is_valid"] is False

print("PASS: Missing citations rejected")


print("\nALL DECISION CITATION TESTS PASSED")
