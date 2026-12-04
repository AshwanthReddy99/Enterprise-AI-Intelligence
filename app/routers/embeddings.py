
from fastapi import APIRouter, HTTPException

from app.schemas.embedding import (
    EmbeddingRequest,
    SimilarityRequest,
    SemanticSearchRequest
)

from app.services.embedding_service import (
    MODEL_NAME,
    generate_embedding,
    calculate_similarity,
    search_relevant_chunks
)

from app.services.document_service import (
    get_document_by_id
)

from app.services.text_service import (
    clean_text,
    chunk_text
)


router = APIRouter()


@router.post("/generate")
def create_embedding(request: EmbeddingRequest):

    text = request.text.strip()

    if not text:
        raise HTTPException(
            status_code=400,
            detail="Text cannot be empty"
        )

    embedding = generate_embedding(text)

    return {
        "text": text,
        "model": MODEL_NAME,
        "dimensions": len(embedding),
        "embedding": embedding
    }


@router.post("/similarity")
def compare_text(request: SimilarityRequest):

    text1 = request.text1.strip()
    text2 = request.text2.strip()

    if not text1 or not text2:
        raise HTTPException(
            status_code=400,
            detail="Texts cannot be empty"
        )

    score = calculate_similarity(text1, text2)

    return {
        "text1": text1,
        "text2": text2,
        "similarity_score": round(score, 4)
    }


@router.post("/search")
def semantic_search(request: SemanticSearchRequest):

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

    cleaned_text = clean_text(
        document["content"]
    )

    if not cleaned_text:
        raise HTTPException(
            status_code=400,
            detail="Document contains no readable text"
        )

    if len(cleaned_text) > 30000:
        raise HTTPException(
            status_code=400,
            detail="Document is too large for direct search"
        )

    chunks = chunk_text(
        cleaned_text,
        chunk_size=200,
        overlap=50
    )

    results = search_relevant_chunks(
        question,
        chunks,
        request.top_k
    )

    return {
        "document_id": document["id"],
        "document_title": document["title"],
        "question": question,
        "total_chunks": len(chunks),
        "results": results
    }
