
from pathlib import Path

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    HTTPException,
    status
)

from app.services.file_service import extract_text
from app.services.document_service import create_document
from app.schemas.document import DocumentCreate


router = APIRouter()

MAX_FILE_SIZE = 5 * 1024 * 1024


@router.post(
    "",
    status_code=status.HTTP_201_CREATED
)
def upload_document(
    file: UploadFile = File(...),
    department: str = Form(...)
):

    filename = file.filename or ""

    extension = Path(filename).suffix.lower()

    allowed_extensions = [".pdf", ".docx", ".txt"]

    if extension not in allowed_extensions:

        raise HTTPException(
            status_code=400,
            detail="Only PDF, DOCX and TXT files are allowed"
        )

    try:

        file_content = file.file.read(MAX_FILE_SIZE + 1)

        if len(file_content) > MAX_FILE_SIZE:

            raise HTTPException(
                status_code=413,
                detail="File size must not exceed 5 MB"
            )

        extracted_text = extract_text(
            filename,
            file_content
        )

    except HTTPException:
        raise

    except Exception:

        raise HTTPException(
            status_code=422,
            detail="Unable to read the uploaded document"
        )

    finally:
        file.file.close()

    if not extracted_text.strip():

        raise HTTPException(
            status_code=400,
            detail="No readable text found in the document"
        )

    document = DocumentCreate(
        title=filename,
        department=department,
        content=extracted_text
    )

    saved_document = create_document(document)

    return {
        "message": "Document uploaded successfully",
        "document_id": saved_document["id"],
        "filename": filename,
        "department": department,
        "characters_extracted": len(extracted_text),
        "text_preview": extracted_text[:300]
    }
