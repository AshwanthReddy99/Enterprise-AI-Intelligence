
from typing import Literal

from pydantic import (
    BaseModel,
    Field,
    field_validator
)


ToolName = Literal[
    "search_company_knowledge",
    "answer_company_question",
    "list_company_documents",
    "get_knowledge_statistics"
]


class AgentRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    department: str | None = Field(
        default=None,
        max_length=100
    )

    tool_name: ToolName | None = None

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:

            raise ValueError(
                "Question cannot be empty"
            )

        return value


class DecisionRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=1000
    )

    department: str | None = Field(
        default=None,
        max_length=100
    )

    @field_validator("question")
    @classmethod
    def validate_question(cls, value):

        value = value.strip()

        if not value:

            raise ValueError(
                "Question cannot be empty"
            )

        return value
