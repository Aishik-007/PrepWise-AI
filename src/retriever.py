from src.vector_store import create_index, add_embeddings, search_index

def build_retriever(embeddings):
    index=create_index(embeddings.shape[1])
    index=add_embeddings(index,embeddings)
    return index

def retrieve_top_chunks(query,chunks,index,model,top_k=5,similarity_threshold=0.5):
    if top_k<=0:
        raise ValueError("Invalid Top Chunks Value!")

    if len(chunks)!=index.ntotal:
        raise ValueError("Number of Chunks and Indexed Vectors are not Equal!")

    query_embedding=model.encode([query])
    distances,indices=search_index(index,query_embedding,top_k)
    results=[]

    for i in range(indices.shape[1]):
        chunk_index=indices[0][i]
        if chunk_index==-1:
            continue

        score=distances[0][i]

        if score<similarity_threshold:
            continue

        results.append({"text":chunks[chunk_index]["text"],"metadata":chunks[chunk_index]["metadata"],"similarity":float(score)})

    return results

def expand_with_neighbors(retrieved_chunks,all_chunks,window_size=2):
    if window_size<0:
        raise ValueError("Window size cannot be negative")
    expanded_chunks=[]
    for chunk in retrieved_chunks:
        metadata=chunk["metadata"]
        source=metadata["source"]
        page=metadata["page"]
        chunk_id=metadata["chunk_id"]

        for candidate in all_chunks:
            candidate_metadata=candidate["metadata"]
            if (candidate_metadata["source"]==source and candidate_metadata["page"]==page and abs(candidate_metadata["chunk_id"]-chunk_id)<=window_size):
                expanded_chunks.append(candidate)

    unique_chunks={}

    for chunk in expanded_chunks:
        unique_id=(chunk["metadata"]["source"],chunk["metadata"]["page"],chunk["metadata"]["chunk_id"])
        unique_chunks[unique_id]=chunk

    return list(unique_chunks.values())
