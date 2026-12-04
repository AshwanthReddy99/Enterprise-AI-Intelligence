
from app.services.text_service import (
    chunk_text
)

from app.services.advanced_chunking_service import (
    recursive_chunk_text
)


text = """
Company HR Policy 2026

Working Hours:
Employees must complete 8 working hours per day.

Leave Policy:
Employees are eligible for 24 paid leaves per year.

Notice Period:
Employees must serve a 60-day notice period before resignation.

Work From Home:
Employees can work remotely two days per week with manager approval.

Performance Review:
Employee performance is reviewed every six months.
"""


print("=" * 50)
print("FIXED SIZE CHUNKING")
print("=" * 50)

fixed_chunks = chunk_text(
    text.strip(),
    chunk_size=150,
    overlap=30
)

for chunk in fixed_chunks:

    print("\nChunk:", chunk["chunk_number"])
    print("Characters:", chunk["character_count"])
    print(chunk["content"])


print("\n" + "=" * 50)
print("RECURSIVE CHUNKING")
print("=" * 50)

recursive_chunks = recursive_chunk_text(
    text,
    chunk_size=150,
    overlap=30
)

for chunk in recursive_chunks:

    print("\nChunk:", chunk["chunk_number"])
    print("Characters:", chunk["character_count"])
    print(chunk["content"])


print("\n" + "=" * 50)
print("COMPARISON")
print("=" * 50)

print("Fixed chunks:", len(fixed_chunks))
print("Recursive chunks:", len(recursive_chunks))

assert all(
    chunk["character_count"] <= 150
    for chunk in recursive_chunks
)

print("Chunk size validation: PASSED")
