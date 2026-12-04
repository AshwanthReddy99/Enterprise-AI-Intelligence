
from app.services.optimized_rag_service import (
    generate_optimized_rag_answer
)

from app.services.validation_service import (
    validate_answer
)

from app.services.rag_service import NO_ANSWER


UNVERIFIED_ANSWER = (
    "Unable to provide a verified answer "
    "using the available company documents."
)


def generate_validated_rag_answer(
    question,
    include_original_answer=False,
    **parameters
):

    result = generate_optimized_rag_answer(
        question=question,
        **parameters
    )

    original_answer = result["answer"]

    sources = result.get("sources", [])

    validation = validate_answer(
        question=question,
        answer=original_answer,
        sources=sources
    )

    if validation["is_valid"]:

        final_answer = original_answer

        answer_status = "verified"

    elif validation[
        "validation_status"
    ] == "abstained":

        final_answer = NO_ANSWER

        answer_status = "information_unavailable"

    else:

        final_answer = UNVERIFIED_ANSWER

        answer_status = "verification_failed"

    response = {
        **result,
        "search_type": "validated_rag",
        "answer": final_answer,
        "answer_status": answer_status,
        "validation": validation
    }

    if include_original_answer:

        response["original_answer"] = (
            original_answer
        )

    return response
