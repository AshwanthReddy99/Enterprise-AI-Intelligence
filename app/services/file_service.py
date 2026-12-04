
from io import BytesIO
from pathlib import Path
from pypdf import PdfReader
from docx import Document


def extract_pdf_text(file_content):

    reader = PdfReader(BytesIO(file_content))

    text = []

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text.append(page_text)

    return "\n".join(text)


def extract_docx_text(file_content):

    document = Document(BytesIO(file_content))

    text = []

    for paragraph in document.paragraphs:
        text.append(paragraph.text)

    return "\n".join(text)


def extract_txt_text(file_content):

    return file_content.decode("utf-8-sig")


def extract_text(filename, file_content):

    extension = Path(filename).suffix.lower()

    if extension == ".pdf":
        return extract_pdf_text(file_content)

    elif extension == ".docx":
        return extract_docx_text(file_content)

    elif extension == ".txt":
        return extract_txt_text(file_content)

    else:
        raise ValueError("Unsupported file format")
