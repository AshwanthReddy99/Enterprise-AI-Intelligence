
from sentence_transformers import SentenceTransformer
import numpy as np

model = SentenceTransformer("all-MiniLM-L6-v2")

sentences = [
    "Employees receive 24 paid leaves per year.",
    "How much vacation time do employees get?",
    "Python is a programming language."
]

embeddings = model.encode(
    sentences,
    normalize_embeddings=True
)

similarity_1 = np.dot(
    embeddings[0],
    embeddings[1]
)

similarity_2 = np.dot(
    embeddings[0],
    embeddings[2]
)

print("Leave policy vs Vacation question:")
print(float(similarity_1))

print("\nLeave policy vs Python:")
print(float(similarity_2))
