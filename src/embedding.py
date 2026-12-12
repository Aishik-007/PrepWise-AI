from sentence_transformers import SentenceTransformer

def load_embedding_model():
    model = SentenceTransformer("all-MiniLM-L6-v2")
    return model

def generate_embeddings(texts,model):
    embeddings=model.encode(texts,convert_to_numpy=True)
    return embeddings
