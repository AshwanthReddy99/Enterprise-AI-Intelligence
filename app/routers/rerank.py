
import logging

from fastapi import (
    APIRouter,
    HTTPException
)

from google.genai import errors

from app.schemas.rerank import (
    RerankSearchRequest,
    RerankRAGRequest
)

from app.services.reranking_service import (
    search_with_reranking
)

from app.services.reranked_rag_service import (
    generate_reranked_rag_answer
)


router = APIRouter()

logger = logging.getLogger(__name__)


def validate_question(question):

    question = question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    return question


def handle_error(error):

    if isinstance(error, errors.APIError):

        if error.code == 429:

            raise HTTPException(
                status_code=429,
                detail="Gemini API quota exceeded"
            )

        if error.code == 503:

            raise HTTPException(
                status_code=503,
                detail="Gemini is temporarily unavailable"
            )

        raise HTTPException(
            status_code=502,
            detail="Gemini API request failed"
        )

    if (
        isinstance(error, ValueError)
        and str(error) ==
        "Keyword search corpus limit exceeded"
    ):

        raise HTTPException(
            status_code=503,
            detail="Keyword search corpus limit exceeded"
        )

    logger.exception(
        "Reranking request failed"
    )

    raise HTTPException(
        status_code=500,
        detail="Unable to process reranking request"
    )


@router.post("/search")
def reranked_search_api(
    request: RerankSearchRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return search_with_reranking(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/ask")
def reranked_rag_api(
    request: RerankRAGRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_reranked_rag_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
