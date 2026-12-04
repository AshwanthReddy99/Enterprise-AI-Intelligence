
from fastapi import APIRouter, HTTPException
from google.genai import errors

from app.schemas.ai import (
    AIRequest,
    AIResponse,
    DocumentAIRequest,
    DocumentAIResponse
)

from app.services.llm_service import generate_ai_response

from app.services.document_service import (
    get_document_by_id
)

from app.services.prompt_service import (
    build_document_prompt,
    ENTERPRISE_SYSTEM_PROMPT
)

router = APIRouter()


def handle_ai_error(error):

    if isinstance(error, errors.APIError):

        if error.code == 429:
            raise HTTPException(
                status_code=429,
                detail="AI API quota or rate limit exceeded"
            )

        if error.code == 503:
            raise HTTPException(
                status_code=503,
                detail="Gemini is temporarily unavailable"
            )

        raise HTTPException(
            status_code=502,
            detail=f"Gemini API request failed: {error.code}"
        )

    raise HTTPException(
        status_code=500,
        detail="Unable to generate AI response"
    )


@router.post("/ask", response_model=AIResponse)
def ask_ai(request: AIRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    try:

        result = generate_ai_response(question)

        return {
            "question": question,
            "answer": result["answer"],
            "model": result["model"]
        }

    except Exception as error:
        handle_ai_error(error)


@router.post(
    "/ask-document",
    response_model=DocumentAIResponse
)
def ask_document(request: DocumentAIRequest):

    question = request.question.strip()

    if not question:
        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    document = get_document_by_id(
        request.document_id
    )

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if len(document["content"]) > 30000:
        raise HTTPException(
            status_code=400,
            detail="Document is too large for direct AI processing"
        )

    prompt = build_document_prompt(
        question,
        document
    )

    try:

        result = generate_ai_response(
            prompt,
            system_instruction=ENTERPRISE_SYSTEM_PROMPT
        )

        return {
            "document_id": document["id"],
            "document_title": document["title"],
            "department": document["department"],
            "question": question,
            "answer": result["answer"],
            "model": result["model"]
        }

    except Exception as error:
        handle_ai_error(error)
