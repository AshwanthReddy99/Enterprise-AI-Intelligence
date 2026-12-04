
from pydantic import BaseModel, Field


class RAGRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    top_k: int = Field(
        default=3,
        ge=1,
        le=10
    )

    department: str | None = None

    min_score: float = Field(
        default=0.30,
        ge=0,
        le=1
    )


class RAGSource(BaseModel):

    source_number: int
    document_id: str
    title: str
    department: str
    chunk_number: int
    content: str
    similarity_score: float


class RAGResponse(BaseModel):

    question: str
    answer: str
    model: str | None
    total_sources: int
    sources: list[RAGSource]
