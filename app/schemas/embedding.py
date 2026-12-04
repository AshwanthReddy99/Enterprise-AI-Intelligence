
from pydantic import BaseModel, Field


class EmbeddingRequest(BaseModel):

    text: str = Field(
        min_length=1,
        max_length=5000
    )


class SimilarityRequest(BaseModel):

    text1: str = Field(
        min_length=1,
        max_length=5000
    )

    text2: str = Field(
        min_length=1,
        max_length=5000
    )


class SemanticSearchRequest(BaseModel):

    document_id: str

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )
