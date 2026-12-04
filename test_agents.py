
import json

from unittest.mock import patch

from app.services.agent_tools import (
    get_available_tools,
    execute_tool
)

from app.services.agent_service import (
    create_agent_tools,
    run_enterprise_agent
)

from app.services.decision_service import (
    parse_decision_response,
    prepare_decision_sources
)

from app.services.multi_agent_service import (
    run_multi_agent_workflow
)


print("=" * 55)
print("AI AGENTS AND DECISION INTELLIGENCE TESTS")
print("=" * 55)


tools = get_available_tools()

assert len(tools) == 4

print("Test 1: Tool registration - PASSED")


declarations = create_agent_tools()

assert len(declarations) == 1

assert len(
    declarations[0].function_declarations
) == 4

print("Test 2: Function declarations - PASSED")


try:

    execute_tool(
        tool_name="delete_database"
    )

except ValueError:

    print("Test 3: Unknown tool blocked - PASSED")

else:

    raise AssertionError(
        "Unknown tool was not blocked"
    )


nodes = [
    {
        "document_id": "doc-1",
        "title": "HR Policy",
        "department": "HR",
        "content": (
            "Employees receive 24 paid "
            "leaves per year."
        )
    }
]

sources = prepare_decision_sources(nodes)

assert len(sources) == 1

assert sources[0]["source_number"] == 1

print("Test 4: Source preparation - PASSED")


sample_report = {
    "executive_summary": (
        "Employees receive 24 paid leaves. [1]"
    ),
    "key_findings": [
        "Annual paid leave entitlement is 24 days. [1]"
    ],
    "recommendations": [
        {
            "action": "Track employee leave balances",
            "reason": (
                "Employees receive 24 paid leaves. [1]"
            ),
            "priority": "medium"
        }
    ],
    "risks": [
        "Potential leave scheduling conflicts"
    ],
    "missing_information": [
        "Current employee leave balances"
    ]
}

report = parse_decision_response(
    json.dumps(sample_report)
)

assert len(report["recommendations"]) == 1

print("Test 5: Decision report parsing - PASSED")


with patch(
    "app.services.agent_service.execute_tool",
    return_value={"total_documents": 3}
):

    result = run_enterprise_agent(
        question="How many documents exist?",
        tool_name="get_knowledge_statistics"
    )

    assert result["status"] == "completed"

    assert result["result"]["total_documents"] == 3

print("Test 6: Agent execution - PASSED")


with patch(
    "app.services.multi_agent_service.research_agent",
    return_value={"sources": []}
):

    result = run_multi_agent_workflow(
        question="Unknown company information"
    )

    assert result["status"] == (
        "insufficient_evidence"
    )

    assert result["report"] is None

print("Test 7: Empty evidence handling - PASSED")


with patch(
    "app.services.multi_agent_service.research_agent",
    return_value={"sources": sources}
), patch(
    "app.services.multi_agent_service.analyst_agent",
    return_value={
        "status": "generated",
        "report": sample_report
    }
), patch(
    "app.services.multi_agent_service.reviewer_agent",
    return_value={"review_status": "failed"}
):

    result = run_multi_agent_workflow(
        question="Analyze employee leave policy"
    )

    assert result["status"] == (
        "verification_failed"
    )

    assert result["report"] is None

print("Test 8: Failed report withheld - PASSED")


print("=" * 55)
print("ALL AGENT TESTS PASSED")
print("=" * 55)
