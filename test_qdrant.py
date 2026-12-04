
from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance,
    VectorParams,
    PointStruct
)

client = QdrantClient(":memory:")

client.create_collection(
    collection_name="test_collection",
    vectors_config=VectorParams(
        size=3,
        distance=Distance.COSINE
    )
)

client.upsert(
    collection_name="test_collection",
    points=[
        PointStruct(
            id=1,
            vector=[0.9, 0.1, 0.2],
            payload={"topic": "HR Policy"}
        ),
        PointStruct(
            id=2,
            vector=[0.1, 0.9, 0.2],
            payload={"topic": "IT Policy"}
        ),
        PointStruct(
            id=3,
            vector=[0.2, 0.1, 0.9],
            payload={"topic": "Finance Policy"}
        )
    ]
)

results = client.query_points(
    collection_name="test_collection",
    query=[0.8, 0.1, 0.2],
    limit=2
).points

for result in results:

    print("ID:", result.id)
    print("Score:", result.score)
    print("Payload:", result.payload)
    print("--------------------")

client.close()
