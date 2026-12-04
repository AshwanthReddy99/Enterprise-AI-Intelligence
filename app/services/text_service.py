
import re


def clean_text(text):

    text = text.replace("\r\n", "\n")

    text = text.replace("\r", "\n")

    text = text.replace("\x00", "")

    text = re.sub(r"[ \t]+", " ", text)

    text = re.sub(r"\n{3,}", "\n\n", text)

    text = text.strip()

    return text


def chunk_text(text, chunk_size=500, overlap=100):

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk overlap")

    chunks = []

    start = 0

    chunk_number = 1

    while start < len(text):

        end = min(start + chunk_size, len(text))

        chunk = text[start:end]

        chunks.append({
            "chunk_number": chunk_number,
            "content": chunk,
            "character_count": len(chunk),
            "start_index": start,
            "end_index": end
        })

        if end == len(text):
            break

        start = end - overlap

        chunk_number += 1

    return chunks
