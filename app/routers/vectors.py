
import logging

from fastapi import (
    APIRouter,
    HTTPException,
    Query
)

from app.schemas.vector import (
    VectorSearchRequest
)

from app.services.document_service import (
    get_document_by_id,
    get_all_documents
)

from app.services.chunking_service import (
    ChunkingStrategy,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_SIMILARITY_THRESHOLD
)

from app.services.vector_service import (
    index_document,
    search_vectors,
    get_vector_count,
    delete_document_vectors
)


router = APIRouter()

logger = logging.getLogger(__name__)

MAX_DOCUMENT_LENGTH = 30000


def validate_chunking_parameters(
    strategy,
    chunk_size,
    overlap
):

    if (
        strategy == "recursive"
        and overlap >= chunk_size
    ):

        raise HTTPException(
            status_code=400,
            detail=(
                "Overlap must be smaller "
                "than chunk size"
            )
        )


@router.post("/index/{document_id}")
def index_company_document(
    document_id: str,

    strategy: ChunkingStrategy = Query(
        default="recursive"
    ),

    chunk_size: int = Query(
        default=DEFAULT_CHUNK_SIZE,
        ge=100,
        le=500
    ),

    overlap: int = Query(
        default=DEFAULT_CHUNK_OVERLAP,
        ge=0,
        le=200
    ),

    similarity_threshold: float = Query(
        default=DEFAULT_SIMILARITY_THRESHOLD,
        ge=-1,
        le=1
    )
):

    validate_chunking_parameters(
        strategy,
        chunk_size,
        overlap
    )

    document = get_document_by_id(
        document_id
    )

    if document is None:

        raise HTTPException(
            status_code=404,
            detail="Document not found"
        )

    if len(document["content"]) > MAX_DOCUMENT_LENGTH:

        raise HTTPException(
            status_code=400,
            detail="Document is too large for indexing"
        )

    total_vectors = index_document(
        document=document,
        strategy=strategy,
        chunk_size=chunk_size,
        overlap=overlap,
        similarity_threshold=similarity_threshold
    )

    if total_vectors == 0:

        raise HTTPException(
            status_code=400,
            detail="No readable content found"
        )

    return {
        "message": "Document indexed successfully",
        "document_id": document_id,
        "document_title": document["title"],
        "chunking_strategy": f"{strategy}_v1",
        "chunk_size": chunk_size,
        "chunk_overlap": (
            overlap
            if strategy == "recursive"
            else 0
        ),
        "similarity_threshold": (
            similarity_threshold
            if strategy == "semantic"
            else None
        ),
        "vectors_created": total_vectors
    }


@router.post("/reindex-all")
def reindex_all_documents(

    strategy: ChunkingStrategy = Query(
        default="recursive"
    ),

    chunk_size: int = Query(
        default=DEFAULT_CHUNK_SIZE,
        ge=100,
        le=500
    ),

    overlap: int = Query(
        default=DEFAULT_CHUNK_OVERLAP,
        ge=0,
        le=200
    ),

    similarity_threshold: float = Query(
        default=DEFAULT_SIMILARITY_THRESHOLD,
        ge=-1,
        le=1
    )
):

    validate_chunking_parameters(
        strategy,
        chunk_size,
        overlap
    )

    documents = get_all_documents()

    indexed_documents = []

    failed_documents = []

    total_vectors = 0

    for document in documents:

        try:

            if len(document["content"]) > MAX_DOCUMENT_LENGTH:

                failed_documents.append({
                    "document_id": document["id"],
                    "title": document["title"],
                    "reason": "Document is too large"
                })

                continue

            vectors_created = index_document(
                document=document,
                strategy=strategy,
                chunk_size=chunk_size,
                overlap=overlap,
                similarity_threshold=similarity_threshold
            )

            if vectors_created == 0:

                failed_documents.append({
                    "document_id": document["id"],
                    "title": document["title"],
                    "reason": "No readable content"
                })

                continue

            total_vectors += vectors_created

            indexed_documents.append({
                "document_id": document["id"],
                "title": document["title"],
                "chunking_strategy": f"{strategy}_v1",
                "vectors_created": vectors_created
            })

        except Exception:

            logger.exception(
                "Document indexing failed"
            )

            failed_documents.append({
                "document_id": document["id"],
                "title": document["title"],
                "reason": "Indexing failed"
            })

    return {
        "message": (
            "Reindexing completed with failures"
            if failed_documents
            else "Reindexing completed successfully"
        ),
        "chunking_strategy": f"{strategy}_v1",
        "chunk_size": chunk_size,
        "chunk_overlap": (
            overlap
            if strategy == "recursive"
            else 0
        ),
        "similarity_threshold": (
            similarity_threshold
            if strategy == "semantic"
            else None
        ),
        "total_documents": len(documents),
        "successful_documents": len(
            indexed_documents
        ),
        "failed_documents_count": len(
            failed_documents
        ),
        "total_vectors_created": total_vectors,
        "indexed_documents": indexed_documents,
        "failed_documents": failed_documents
    }


@router.post("/search")
def search_company_documents(
    request: VectorSearchRequest
):

    question = request.question.strip()

    if not question:

        raise HTTPException(
            status_code=400,
            detail="Question cannot be empty"
        )

    results = search_vectors(
        question=question,
        top_k=request.top_k,
        department=request.department
    )

    return {
        "question": question,
        "total_results": len(results),
        "results": results
    }


@router.get("/count")
def count_vectors():

    return {
        "total_vectors": get_vector_count()
    }


@router.delete("/document/{document_id}")
def remove_vectors(document_id: str):

    delete_document_vectors(document_id)

    return {
        "message": "Document vectors removed",
        "document_id": document_id
    }
