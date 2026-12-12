import numpy as np
from src.vector_store import create_index, add_embeddings, search_index
embeddings = np.array([
    [1, 0, 0],
    [0, 1, 0],
    [0, 0, 1]
], dtype="float32")
index=create_index(embeddings.shape[1])
index=add_embeddings(index, embeddings)
print("Total vectors stored:", index.ntotal)
print("Vector dimensions:", index.d)
query_embedding = np.array([[0, 1, 0]], dtype="float32")

distances, indices = search_index(index, query_embedding, top_k=2)

print("Similarity scores:", distances)
print("Retrieved indices:", indices)
