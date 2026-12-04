
from pydantic import (
    BaseModel,
    Field,
    model_validator
)

from app.schemas.query import (
    MultiQuerySearchRequest
)


class TokenCountRequest(BaseModel):

    text: str = Field(
        min_length=1,
        max_length=30000
    )

    use_exact_count: bool = False


class ContextOptimizationRequest(
    MultiQuerySearchRequest
):

    total_token_budget: int = Field(
        default=8192,
        ge=2048,
        le=32768
    )

    reserved_output_tokens: int = Field(
        default=1024,
        ge=256,
        le=4096
    )

    min_sentence_score: float = Field(
        default=0.30,
        ge=0,
        le=1
    )

    max_sentences: int = Field(
        default=3,
        ge=1,
        le=20
    )

    neighbor_window: int = Field(
        default=1,
        ge=0,
        le=3
    )

    enable_compression: bool = True

    use_exact_count: bool = False

    @model_validator(mode="after")
    def validate_token_budget(self):

        if (
            self.total_token_budget
            - self.reserved_output_tokens
            - 128
        ) <= 0:

            raise ValueError(
                "Insufficient input token budget"
            )

        return self
