
import logging

from fastapi import (
    APIRouter,
    HTTPException
)

from google.genai import errors

from app.schemas.query import (
    QueryTransformRequest,
    MultiQuerySearchRequest,
    MultiQueryRAGRequest
)

from app.services.query_service import (
    transform_query
)

from app.services.multi_query_service import (
    multi_query_search
)

from app.services.multi_query_rag_service import (
    generate_multi_query_rag_answer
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
        "Multi-query request failed"
    )

    raise HTTPException(
        status_code=500,
        detail="Unable to process multi-query request"
    )


@router.post("/transform")
def transform_query_api(
    request: QueryTransformRequest
):

    question = validate_question(
        request.question
    )

    try:

        return transform_query(
            question=question,
            max_queries=request.max_queries
        )

    except Exception as error:

        handle_error(error)


@router.post("/search")
def multi_query_search_api(
    request: MultiQuerySearchRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return multi_query_search(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/ask")
def multi_query_rag_api(
    request: MultiQueryRAGRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_multi_query_rag_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
