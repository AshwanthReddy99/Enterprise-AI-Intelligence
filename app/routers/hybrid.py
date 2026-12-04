
import logging

from fastapi import (
    APIRouter,
    HTTPException
)

from google.genai import errors

from app.schemas.hybrid import (
    KeywordSearchRequest,
    HybridSearchRequest,
    HybridRAGRequest
)

from app.services.keyword_service import (
    search_keywords
)

from app.services.hybrid_service import (
    hybrid_search
)

from app.services.hybrid_rag_service import (
    generate_hybrid_rag_answer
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
        "Hybrid search request failed"
    )

    raise HTTPException(
        status_code=500,
        detail="Unable to process hybrid search request"
    )


@router.post("/keyword-search")
def keyword_search_api(
    request: KeywordSearchRequest
):

    question = validate_question(
        request.question
    )

    try:

        results = search_keywords(
            question=question,
            top_k=request.top_k,
            department=request.department
        )

        return {
            "question": question,
            "search_type": "keyword",
            "total_results": len(results),
            "results": results
        }

    except Exception as error:

        handle_error(error)


@router.post("/search")
def hybrid_search_api(
    request: HybridSearchRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return hybrid_search(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/ask")
def hybrid_rag_api(
    request: HybridRAGRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_hybrid_rag_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
