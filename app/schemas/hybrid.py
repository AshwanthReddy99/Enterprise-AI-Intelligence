
from pydantic import (
    BaseModel,
    Field,
    model_validator
)


class KeywordSearchRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=20
    )

    department: str | None = None


class HybridSearchRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )

    candidate_k: int = Field(
        default=10,
        ge=1,
        le=50
    )

    department: str | None = None

    rrf_k: int = Field(
        default=60,
        ge=1,
        le=1000
    )

    keyword_weight: float = Field(
        default=1.0,
        ge=0,
        le=5
    )

    vector_weight: float = Field(
        default=1.0,
        ge=0,
        le=5
    )

    vector_min_score: float = Field(
        default=0.3,
        ge=0,
        le=1
    )

    @model_validator(mode="after")
    def validate_parameters(self):

        if self.candidate_k < self.top_k:

            raise ValueError(
                "candidate_k must be at least top_k"
            )

        if (
            self.keyword_weight == 0
            and self.vector_weight == 0
        ):

            raise ValueError(
                "At least one weight must be positive"
            )

        return self


class HybridRAGRequest(
    HybridSearchRequest
):

    pass
