
import logging

from fastapi import (
    APIRouter,
    HTTPException
)

from google.genai import errors

from app.schemas.context import (
    TokenCountRequest,
    ContextOptimizationRequest
)

from app.services.token_service import (
    count_tokens
)

from app.services.optimized_rag_service import (
    retrieve_optimized_context,
    generate_optimized_rag_answer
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

    if isinstance(error, ValueError):

        if str(error) in [
            "Token budget is insufficient",
            "Token budget is too small for the base prompt",
            "Final prompt exceeds the token budget"
        ]:

            raise HTTPException(
                status_code=400,
                detail=str(error)
            )

        if (
            str(error)
            == "Keyword search corpus limit exceeded"
        ):

            raise HTTPException(
                status_code=503,
                detail="Keyword search corpus limit exceeded"
            )

    logger.exception(
        "Context optimization request failed"
    )

    raise HTTPException(
        status_code=500,
        detail="Unable to process context optimization"
    )


@router.post("/tokens")
def count_text_tokens(
    request: TokenCountRequest
):

    try:

        result = count_tokens(
            text=request.text,
            use_exact_count=request.use_exact_count
        )

        return {
            "characters": len(request.text),
            **result
        }

    except Exception as error:

        handle_error(error)


@router.post("/optimize")
def optimize_context_api(
    request: ContextOptimizationRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return retrieve_optimized_context(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/ask")
def optimized_rag_api(
    request: ContextOptimizationRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_optimized_rag_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
