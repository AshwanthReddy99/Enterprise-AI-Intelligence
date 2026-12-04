
from pydantic import BaseModel, Field


class VectorSearchRequest(BaseModel):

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
