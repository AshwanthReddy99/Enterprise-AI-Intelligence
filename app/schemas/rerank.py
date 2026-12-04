
from pydantic import (
    BaseModel,
    Field,
    model_validator
)


class RerankSearchRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    top_k: int = Field(
        default=5,
        ge=1,
        le=10
    )

    retrieval_k: int = Field(
        default=20,
        ge=1,
        le=30
    )

    candidate_k: int = Field(
        default=30,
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

        if self.retrieval_k < self.top_k:

            raise ValueError(
                "retrieval_k must be at least top_k"
            )

        if self.candidate_k < self.retrieval_k:

            raise ValueError(
                "candidate_k must be at least retrieval_k"
            )

        if (
            self.keyword_weight == 0
            and self.vector_weight == 0
        ):

            raise ValueError(
                "At least one retrieval weight "
                "must be positive"
            )

        return self


class RerankRAGRequest(
    RerankSearchRequest
):

    pass
