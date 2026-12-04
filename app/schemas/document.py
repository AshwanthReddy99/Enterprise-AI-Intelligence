
from pydantic import BaseModel


# Schema for creating a document
class DocumentCreate(BaseModel):
    title: str
    department: str
    content: str


# Schema for returning document information
class DocumentResponse(BaseModel):
    id: str
    title: str
    department: str
    content: str
