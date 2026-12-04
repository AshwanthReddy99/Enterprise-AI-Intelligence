
import logging

from fastapi import APIRouter, HTTPException
from google.genai import errors

from app.schemas.rag import (
    RAGRequest,
    RAGResponse
)

from app.services.rag_service import (
    generate_rag_answer
)


router = APIRouter()

logger = logging.getLogger(__name__)


@router.post(
    "/ask",
    response_model=RAGResponse
)
def ask_rag(request: RAGRequest):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        result = generate_rag_answer(
            question=question,
            top_k=request.top_k,
            department=request.department,
            min_score=request.min_score
        )

        return result

    except errors.APIError as error:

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

    except Exception:

        logger.exception("RAG request failed")

        raise HTTPException(
            status_code=500,
            detail="Unable to generate RAG response"
        )
