from src.retriever import retrieve_top_chunks,expand_with_neighbors
from src.reranker import rerank_chunks

def get_chunk_id(chunk):
    metadata=chunk["metadata"]
    chunk_tpl=(metadata["source"],metadata["page"],metadata["chunk_id"])
    return chunk_tpl

def get_chunk_ids(chunks):
    chunk_ids=set()
    for chunk in chunks:
        chunk_id=get_chunk_id(chunk)
        chunk_ids.add(chunk_id)
    return chunk_ids

def precision_at_k(retrieved, ground_truth):
    if len(retrieved)==0:
        return 0.0
    relevant=retrieved & ground_truth
    precision=(len(relevant)/len(retrieved))*100
    return precision

def recall_at_k(retrieved, ground_truth):
    if len(ground_truth)==0:
        return 0.0
    relevant=retrieved & ground_truth
    recall=(len(relevant)/len(ground_truth))*100
    return recall

evaluation_data=[
    {
        "query": "How does the basic interrupt mechanism work?",
        "ground_truth": {
            ("sample.pdf", 87, 3),
            ("sample.pdf", 87, 4)
        }
    },
    {
        "query":"What is interrupt-driven I/O?",
        "ground_truth":{
            ("sample.pdf", 87, 1),
            ("sample.pdf", 87, 2),
            ("sample.pdf", 87, 3),
            ("sample.pdf", 87, 4)
        }
    },{
        "query":"What is the role of the interrupt handler?",
        "ground_truth":{
        ("sample.pdf", 87, 3),
        ("sample.pdf", 87, 4)
        }
    },{
        "query":"What happens when a TLB hit or TLB miss occurs?",
        "ground_truth":{
        ("sample.pdf", 58, 0),
        ("sample.pdf", 58, 1)
        }
    },{
        "query": "What are the different states of a process?",
        "ground_truth": {
            ("sample.pdf", 15, 1),
            ("sample.pdf", 15, 2)
        }
    },{
        "query": "What information is stored in a Process Control Block (PCB)?",
        "ground_truth": {
            ("sample.pdf", 16, 0),
            ("sample.pdf", 16, 1),
            ("sample.pdf", 16, 2)
        }
    },{
        "query": "How does Round Robin CPU scheduling work?",
        "ground_truth": {
            ("sample.pdf", 23, 1),
            ("sample.pdf", 23, 2),
            ("sample.pdf", 23, 3),
            ("sample.pdf", 23, 4)
        }
    },{
        "query": "How does demand paging work?",
        "ground_truth": {
            ("sample.pdf", 64, 0),
            ("sample.pdf", 64, 1),
            ("sample.pdf", 64, 2)
        }
    }
]

def evaluate_retrieval(query, chunks, index, model, ground_truth, top_k=10,similarity_threshold=0.3):
    retrieved_chunks = retrieve_top_chunks(query,chunks,index,model,top_k,similarity_threshold)
    retrieved_chunks=retrieved_chunks[:5]
    retrieved_ids = get_chunk_ids(retrieved_chunks)
    recall=recall_at_k(retrieved_ids,ground_truth)
    precision=precision_at_k(retrieved_ids,ground_truth)
    print("\nQuery:", query)
    print("Selected chunk IDs:", retrieved_ids)
    print("Ground truth:", ground_truth)
    print("Precision:", precision)
    print("Recall:", recall)
    return precision,recall


def evaluate_reranked_retrieval(query,chunks,index,embedding_model,reranker_model,ground_truth,top_k=10,top_n=5,similarity_threshold=0.3):

    retrieved_chunks = retrieve_top_chunks(query,chunks,index,embedding_model,top_k,similarity_threshold)
    reranked_chunks = rerank_chunks(query,retrieved_chunks,reranker_model,top_n)

    selected_chunks = [chunk for score, chunk in reranked_chunks]

    retrieved_ids = get_chunk_ids(selected_chunks)

    precision = precision_at_k(retrieved_ids, ground_truth)
    recall = recall_at_k(retrieved_ids, ground_truth)

    print("\nQuery:", query)
    print("Selected chunk IDs:", retrieved_ids)
    print("Ground truth:", ground_truth)
    print("Precision:", precision)
    print("Recall:", recall)

    return precision, recall

def evaluate_dataset(evaluation_data, chunks, index, model, top_k=10, similarity_threshold=0.3):
    if not evaluation_data:
        raise ValueError("Evaluation dataset cannot be empty!")

    precisions = []
    recalls = []
    for ex in evaluation_data:
        precision,recall=evaluate_retrieval(ex["query"],chunks,index,model,ex["ground_truth"],top_k,similarity_threshold)
        precisions.append(precision)
        recalls.append(recall)

    mean_precision = sum(precisions) / len(precisions)
    mean_recall = sum(recalls) / len(recalls)

    return mean_precision,mean_recall


def evaluate_reranked_dataset(evaluation_data,chunks,index,embedding_model,reranker_model,top_k=10,top_n=5,similarity_threshold=0.3):
    if not evaluation_data:
        raise ValueError("Evaluation dataset cannot be empty!")

    precisions=[]
    recalls=[]

    for ex in evaluation_data:
        precision, recall = evaluate_reranked_retrieval(ex["query"],chunks,index,embedding_model,reranker_model,ex["ground_truth"],top_k,top_n,similarity_threshold)
        precisions.append(precision)
        recalls.append(recall)

    mean_precision = sum(precisions)/len(precisions)
    mean_recall = sum(recalls)/len(recalls)

    return mean_precision, mean_recall

def evaluate_neighbor_expansion(query,chunks,index,embedding_model,reranker_model,ground_truth,top_k=20,top_n=5,similarity_threshold=0.3,first_window_size=2,second_window_size=1):

    retrieved_chunks = retrieve_top_chunks(query, chunks, index, embedding_model,top_k, similarity_threshold)

    expanded_chunks = expand_with_neighbors(retrieved_chunks, chunks, first_window_size)

    reranked_chunks = rerank_chunks(query, expanded_chunks, reranker_model, top_n)

    selected_chunks = [chunk for score, chunk in reranked_chunks]

    selected_chunks = expand_with_neighbors(selected_chunks, chunks, second_window_size)

    retrieved_ids = get_chunk_ids(selected_chunks)

    precision = precision_at_k(retrieved_ids, ground_truth)
    recall = recall_at_k(retrieved_ids, ground_truth)

    print("\nQuery:", query)
    print("Selected chunk count:", len(selected_chunks))
    print("Selected chunk IDs:", retrieved_ids)
    print("Ground truth:", ground_truth)
    print("Precision:", precision)
    print("Recall:", recall)

    return precision, recall

def evaluate_neighbor_expansion_dataset(evaluation_data,chunks,index,embedding_model,reranker_model,top_k=20,top_n=5,similarity_threshold=0.3,first_window_size=2,second_window_size=1):
    if not evaluation_data:
        raise ValueError("Evaluation dataset cannot be empty!")

    precisions=[]
    recalls=[]

    for ex in evaluation_data:
        precision, recall = evaluate_neighbor_expansion(ex["query"],chunks,index,embedding_model,reranker_model,ex["ground_truth"],top_k,top_n,similarity_threshold,first_window_size,second_window_size)
        precisions.append(precision)
        recalls.append(recall)

    mean_precision = sum(precisions)/len(precisions)
    mean_recall = sum(recalls)/len(recalls)

    return mean_precision, mean_recall
