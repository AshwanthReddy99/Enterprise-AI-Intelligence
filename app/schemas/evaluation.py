
from pydantic import (
    BaseModel,
    Field
)


class SingleEvaluationRequest(BaseModel):

    case_id: str = Field(
        min_length=1,
        max_length=50
    )

    use_llm_judge: bool = False

    enable_transformation: bool = False


class BatchEvaluationRequest(BaseModel):

    case_ids: list[str] | None = Field(
        default=None,
        min_length=1,
        max_length=12
    )

    limit: int = Field(
        default=3,
        ge=1,
        le=12
    )

    use_llm_judge: bool = False

    enable_transformation: bool = False
