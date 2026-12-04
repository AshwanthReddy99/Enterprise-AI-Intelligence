
from fastapi import APIRouter, HTTPException, status
from app.schemas.document import DocumentCreate, DocumentResponse

from app.services.document_service import (
    create_document,
    get_all_documents,
    get_document_by_id,
    update_document,
    delete_document
)

router = APIRouter()


@router.post(
    "",
    response_model=DocumentResponse,
    status_code=status.HTTP_201_CREATED
)
def add_document(document: DocumentCreate):
    return create_document(document)


@router.get("", response_model=list[DocumentResponse])
def get_documents():
    return get_all_documents()


@router.get("/{document_id}", response_model=DocumentResponse)
def get_single_document(document_id: str):

    document = get_document_by_id(document_id)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return document


@router.put("/{document_id}", response_model=DocumentResponse)
def edit_document(document_id: str, document: DocumentCreate):

    updated_document = update_document(document_id, document)

    if updated_document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return updated_document


@router.delete("/{document_id}")
def remove_document(document_id: str):

    deleted = delete_document(document_id)

    if not deleted:
        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    return {"message": "Document deleted successfully"}
