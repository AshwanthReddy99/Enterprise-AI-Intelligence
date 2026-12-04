
import logging

from time import perf_counter, sleep
from google.genai import errors

from app.services.agent_tools import (
    search_company_knowledge
)

from app.services.decision_service import (
    prepare_decision_sources,
    generate_decision_report,
    review_decision_report
)


logger = logging.getLogger(__name__)

MAX_ATTEMPTS = 3

RETRYABLE_STATUS_CODES = {
    500,
    502,
    503,
    504
}


def execute_with_retry(function, **kwargs):

    for attempt in range(1, MAX_ATTEMPTS + 1):

        try:

            return function(**kwargs)

        except errors.APIError as error:

            status_code = getattr(
                error,
                "code",
                None
            )

            if (
                status_code not in RETRYABLE_STATUS_CODES
                or attempt == MAX_ATTEMPTS
            ):

                raise

            delay = 2 ** attempt

            logger.warning(
                "%s failed with status %s. "
                "Retrying in %s seconds.",
                function.__name__,
                status_code,
                delay
            )

            sleep(delay)


def research_agent(
    question,
    department=None
):

    result = search_company_knowledge(
        question=question,
        department=department
    )

    sources = prepare_decision_sources(
        result["nodes"]
    )

    return {
        "agent": "research_agent",
        "status": "completed",
        "total_sources": len(sources),
        "sources": sources
    }


def analyst_agent(
    question,
    sources
):

    result = execute_with_retry(
        generate_decision_report,
        question=question,
        sources=sources
    )

    return {
        "agent": "analyst_agent",
        **result
    }


def reviewer_agent(
    question,
    report,
    sources
):

    result = execute_with_retry(
        review_decision_report,
        question=question,
        report=report,
        sources=sources
    )

    return {
        "agent": "reviewer_agent",
        **result
    }


def run_multi_agent_workflow(
    question,
    department=None
):

    start_time = perf_counter()

    execution_trace = []

    sources = []

    current_agent = "research_agent"

    def build_response(
        status,
        report=None,
        **extra
    ):

        return {
            "workflow": "enterprise_decision_workflow",
            "question": question,
            "department": department,
            "status": status,
            "report": report,
            "sources": sources,
            "total_sources": len(sources),
            "execution_trace": execution_trace,
            "requires_human_review": True,
            "latency_seconds": round(
                perf_counter() - start_time,
                3
            ),
            **extra
        }

    try:

        research = research_agent(
            question=question,
            department=department
        )

        sources = research["sources"]

        execution_trace.append({
            "agent": "research_agent",
            "status": "completed",
            "sources_found": len(sources)
        })

        if not sources:

            return build_response(
                status="insufficient_evidence"
            )

        current_agent = "analyst_agent"

        analysis = analyst_agent(
            question=question,
            sources=sources
        )

        execution_trace.append({
            "agent": "analyst_agent",
            "status": analysis["status"]
        })

        report = analysis["report"]

        if report is None:

            return build_response(
                status="insufficient_evidence"
            )

        current_agent = "reviewer_agent"

        review = reviewer_agent(
            question=question,
            report=report,
            sources=sources
        )

        validation = review.get(
            "validation",
            {}
        )

        execution_trace.append({
            "agent": "reviewer_agent",
            "status": review["review_status"],
            "explanation": validation.get(
                "explanation"
            ),
            "issues": validation.get(
                "issues",
                []
            )
        })

        review_passed = (
            review["review_status"] == "passed"
            and validation.get("is_valid") is True
        )

        if review_passed:

            return build_response(
                status="ready_for_human_review",
                report=report,
                review=review
            )

        logger.warning(
            "Decision report verification failed."
        )

        return build_response(
            status="verification_failed",
            review=review
        )

    except Exception as error:

        error_type = type(error).__name__

        error_code = getattr(
            error,
            "code",
            None
        )

        logger.warning(
            "Decision workflow failed in %s: %s, code=%s",
            current_agent,
            error_type,
            error_code
        )

        execution_trace.append({
            "agent": current_agent,
            "status": "failed",
            "error_type": error_type,
            "error_code": error_code
        })

        return build_response(
            status="workflow_failed",
            error_type=error_type,
            error_code=error_code,
            failed_agent=current_agent
        )
