
from pydantic import BaseModel, Field


class AIRequest(BaseModel):

    question: str = Field(
        min_length=1,
        max_length=5000
    )


class AIResponse(BaseModel):

    question: str
    answer: str
    model: str


class DocumentAIRequest(BaseModel):

    document_id: str

    question: str = Field(
        min_length=1,
        max_length=5000
    )


class DocumentAIResponse(BaseModel):

    document_id: str
    document_title: str
    department: str
    question: str
    answer: str
    model: str
