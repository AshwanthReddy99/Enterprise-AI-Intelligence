
from uuid import uuid5, NAMESPACE_URL

from qdrant_client.models import (
    PointStruct,
    Filter,
    FieldCondition,
    MatchValue,
    FilterSelector
)

from app.database.vector_connection import (
    client,
    COLLECTION_NAME
)

from app.services.embedding_service import (
    get_embedding_model,
    generate_embedding
)

from app.services.chunking_service import (
    create_chunks,
    DEFAULT_CHUNK_SIZE,
    DEFAULT_CHUNK_OVERLAP,
    DEFAULT_SIMILARITY_THRESHOLD
)


def delete_document_vectors(document_id):

    client.delete(
        collection_name=COLLECTION_NAME,
        points_selector=FilterSelector(
            filter=Filter(
                must=[
                    FieldCondition(
                        key="document_id",
                        match=MatchValue(
                            value=document_id
                        )
                    )
                ]
            )
        ),
        wait=True
    )


def index_document(
    document,
    strategy="recursive",
    chunk_size=DEFAULT_CHUNK_SIZE,
    overlap=DEFAULT_CHUNK_OVERLAP,
    similarity_threshold=DEFAULT_SIMILARITY_THRESHOLD
):

    chunks = create_chunks(
        text=document["content"],
        strategy=strategy,
        chunk_size=chunk_size,
        overlap=overlap,
        similarity_threshold=similarity_threshold
    )

    if not chunks:

        delete_document_vectors(
            document["id"]
        )

        return 0

    model = get_embedding_model()

    embeddings = model.encode(
        [
            chunk["content"]
            for chunk in chunks
        ],
        normalize_embeddings=True
    )

    points = []

    for chunk, embedding in zip(
        chunks,
        embeddings
    ):

        point_id = str(
            uuid5(
                NAMESPACE_URL,
                f'{document["id"]}:{chunk["chunk_number"]}'
            )
        )

        point = PointStruct(
            id=point_id,
            vector=embedding.tolist(),
            payload={
                "document_id": document["id"],
                "title": document["title"],
                "department": document["department"],
                "chunk_number": chunk["chunk_number"],
                "content": chunk["content"],
                "character_count": chunk["character_count"],
                "chunking_strategy": chunk["chunking_strategy"],
                "chunk_size": chunk["chunk_size"],
                "chunk_overlap": chunk["chunk_overlap"],
                "similarity_threshold": chunk["similarity_threshold"]
            }
        )

        points.append(point)

    delete_document_vectors(
        document["id"]
    )

    client.upsert(
        collection_name=COLLECTION_NAME,
        points=points,
        wait=True
    )

    return len(points)


def search_vectors(
    question,
    top_k=3,
    department=None
):

    question_embedding = generate_embedding(
        question
    )

    query_filter = None

    if department:

        query_filter = Filter(
            must=[
                FieldCondition(
                    key="department",
                    match=MatchValue(
                        value=department
                    )
                )
            ]
        )

    response = client.query_points(
        collection_name=COLLECTION_NAME,
        query=question_embedding,
        query_filter=query_filter,
        limit=top_k,
        with_payload=True
    )

    results = []

    for point in response.points:

        results.append({
            "point_id": str(point.id),
            "similarity_score": round(
                float(point.score),
                4
            ),
            **(point.payload or {})
        })

    return results


def get_vector_count():

    result = client.count(
        collection_name=COLLECTION_NAME,
        exact=True
    )

    return result.count
