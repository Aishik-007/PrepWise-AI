import faiss

def create_index(embedding_dimension):
    index=faiss.IndexFlatIP(embedding_dimension)
    return index

def add_embeddings(index,embeddings):
    embeddings=embeddings.astype("float32")
    faiss.normalize_L2(embeddings)
    index.add(embeddings)
    return index
def search_index(index,query_embedding,top_k=5):
    if top_k<=0:
        raise ValueError("Relevant Informations must be Positive!")
    query_embedding=query_embedding.astype("float32")
    faiss.normalize_L2(query_embedding)
    distances,indices=index.search(query_embedding,top_k)
    return distances,indices
