
from fastapi import (
    APIRouter,
    HTTPException
)

from app.schemas.validation import (
    AnswerValidationRequest,
    ValidatedRAGRequest
)

from app.services.validation_service import (
    validate_citations,
    validate_answer
)

from app.services.validated_rag_service import (
    generate_validated_rag_answer
)

from app.routers.context import handle_error


router = APIRouter()


@router.post("/citations")
def validate_citations_api(
    request: AnswerValidationRequest
):

    sources = [
        source.model_dump()
        for source in request.sources
    ]

    return validate_citations(
        answer=request.answer,
        sources=sources
    )


@router.post("/check")
def validate_answer_api(
    request: AnswerValidationRequest
):

    sources = [
        source.model_dump()
        for source in request.sources
    ]

    try:

        return validate_answer(
            question=request.question,
            answer=request.answer,
            sources=sources
        )

    except Exception as error:

        handle_error(error)


@router.post("/ask")
def validated_rag_api(
    request: ValidatedRAGRequest
):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_validated_rag_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
