
import re


SEPARATORS = [
    "\n\n",
    "\n",
    ". ",
    "? ",
    "! ",
    " "
]


def split_recursively(
    text,
    chunk_size,
    separator_index=0
):

    if len(text) <= chunk_size:
        return [text]

    if separator_index >= len(SEPARATORS):

        return [
            text[i:i + chunk_size]
            for i in range(
                0,
                len(text),
                chunk_size
            )
        ]

    separator = SEPARATORS[separator_index]

    if separator not in text:

        return split_recursively(
            text,
            chunk_size,
            separator_index + 1
        )

    parts = re.split(
        f"({re.escape(separator)})",
        text
    )

    units = []

    for i in range(0, len(parts), 2):

        unit = parts[i]

        if i + 1 < len(parts):
            unit += parts[i + 1]

        if not unit:
            continue

        if len(unit) > chunk_size:

            units.extend(
                split_recursively(
                    unit,
                    chunk_size,
                    separator_index + 1
                )
            )

        else:
            units.append(unit)

    return units


def recursive_chunk_text(
    text,
    chunk_size=500,
    overlap=50
):

    if chunk_size <= 0:
        raise ValueError(
            "Chunk size must be positive"
        )

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError(
            "Invalid overlap"
        )

    text = text.strip()

    if not text:
        return []

    units = split_recursively(
        text,
        chunk_size
    )

    chunks = []
    current = ""

    for unit in units:

        if len(current) + len(unit) <= chunk_size:

            current += unit

        else:

            if current.strip():
                chunks.append(current.strip())

            available = chunk_size - len(unit)

            overlap_size = min(
                overlap,
                available,
                len(current)
            )

            previous = (
                current[-overlap_size:]
                if overlap_size > 0
                else ""
            )

            current = previous + unit

    if current.strip():
        chunks.append(current.strip())

    return [
        {
            "chunk_number": index,
            "content": chunk,
            "character_count": len(chunk)
        }
        for index, chunk in enumerate(
            chunks,
            start=1
        )
    ]
