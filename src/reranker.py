from sentence_transformers import CrossEncoder

def load_reranker():
    model=CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")
    return model

def rerank_chunks(query, retrieved_chunks, model,top_n=5):
    if top_n<=0:
        raise ValueError("top (n) element must be positive")

    if not retrieved_chunks:
        return []

    pairs=[]

    for chunk in retrieved_chunks:
        pairs.append([query,chunk["text"]])

    scores=model.predict(pairs)
    ranked_chunks=sorted(zip(scores,retrieved_chunks),key=lambda x: x[0],reverse=True)
    return ranked_chunks[:top_n]
