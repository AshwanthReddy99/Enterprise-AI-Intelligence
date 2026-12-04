
from fastapi import (
    APIRouter,
    HTTPException
)

from app.schemas.framework import (
    LlamaIndexSearchRequest,
    FrameworkRAGRequest
)

from app.services.langchain_service import (
    generate_langchain_answer
)

from app.services.llamaindex_service import (
    retrieve_llamaindex_nodes
)

from app.services.framework_rag_service import (
    generate_combined_answer
)

from app.routers.context import handle_error


router = APIRouter()


def validate_question(question):

    question = question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    return question


@router.get("/status")
def framework_status():

    from importlib.metadata import version

    return {
        "langchain_core": version(
            "langchain-core"
        ),
        "llama_index_core": version(
            "llama-index-core"
        ),
        "integration": "available",
        "llm_provider": "Gemini",
        "vector_database": "Qdrant"
    }


@router.post("/langchain/ask")
def langchain_ask_api(
    request: FrameworkRAGRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_langchain_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/llamaindex/search")
def llamaindex_search_api(
    request: LlamaIndexSearchRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return retrieve_llamaindex_nodes(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)


@router.post("/combined/ask")
def combined_ask_api(
    request: FrameworkRAGRequest
):

    question = validate_question(
        request.question
    )

    parameters = request.model_dump(
        exclude={"question"}
    )

    try:

        return generate_combined_answer(
            question=question,
            **parameters
        )

    except Exception as error:

        handle_error(error)
