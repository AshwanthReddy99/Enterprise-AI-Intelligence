
from pydantic import (
    BaseModel,
    Field,
    model_validator
)

from app.schemas.context import (
    ContextOptimizationRequest
)


class ValidationSource(BaseModel):

    source_number: int = Field(
        ge=1,
        le=100
    )

    title: str = Field(
        min_length=1,
        max_length=500
    )

    department: str = Field(
        min_length=1,
        max_length=100
    )

    content: str = Field(
        min_length=1,
        max_length=5000
    )


class AnswerValidationRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    answer: str = Field(
        min_length=1,
        max_length=10000
    )

    sources: list[ValidationSource] = Field(
        min_length=1,
        max_length=20
    )

    @model_validator(mode="after")
    def validate_source_numbers(self):

        numbers = [
            source.source_number
            for source in self.sources
        ]

        if len(numbers) != len(set(numbers)):

            raise ValueError(
                "Duplicate source numbers are not allowed"
            )

        if not self.question.strip():

            raise ValueError(
                "Question cannot be empty"
            )

        if not self.answer.strip():

            raise ValueError(
                "Answer cannot be empty"
            )

        return self


class ValidatedRAGRequest(
    ContextOptimizationRequest
):

    include_original_answer: bool = False
