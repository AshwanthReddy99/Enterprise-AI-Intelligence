
from fastapi import APIRouter, HTTPException, Query

from app.services.document_service import get_document_by_id

from app.services.text_service import clean_text, chunk_text


router = APIRouter()


@router.post("/{document_id}")
def process_document(
    document_id: str,
    chunk_size: int = Query(default=500, ge=100, le=5000),
    overlap: int = Query(default=100, ge=0)
):

    document = get_document_by_id(document_id)

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if overlap >= chunk_size:

        raise HTTPException(
            status_code=400,
            detail="Overlap must be smaller than chunk size"
        )

    original_text = document["content"]

    cleaned_text = clean_text(original_text)

    if not cleaned_text:

        raise HTTPException(
            status_code=400,
            detail="Document contains no readable text"
        )

    chunks = chunk_text(
        cleaned_text,
        chunk_size,
        overlap
    )

    return {
        "message": "Document processed successfully",
        "document_id": document_id,
        "title": document["title"],
        "department": document["department"],
        "original_characters": len(original_text),
        "cleaned_characters": len(cleaned_text),
        "chunk_size": chunk_size,
        "overlap": overlap,
        "total_chunks": len(chunks),
        "chunks": chunks
    }
