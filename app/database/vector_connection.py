
from pathlib import Path
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams
)


BASE_DIR = Path(__file__).resolve().parents[2]

COLLECTION_NAME = "enterprise_documents"

VECTOR_SIZE = 384

client = QdrantClient(
    path=str(BASE_DIR / "qdrant_storage")
)


def initialize_vector_database():

    if not client.collection_exists(
        COLLECTION_NAME
    ):

        client.create_collection(
            collection_name=COLLECTION_NAME,
            vectors_config=VectorParams(
                size=VECTOR_SIZE,
                distance=Distance.COSINE
            )
        )

    return "Qdrant connected successfully"


def close_vector_database():

    client.close()
