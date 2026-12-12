from src.document_loader import load_document
from src.text_chunker import chunk_documents
from src.embedding import load_embedding_model, generate_embeddings
from src.retriever import (build_retriever,retrieve_top_chunks,expand_with_neighbors)
from src.reranker import load_reranker, rerank_chunks
from src.generator import generate_answer
from dotenv import load_dotenv
from google import genai
import os

def initialize_prep(document_paths,api_key=None):
    if not document_paths:
        raise ValueError("Please provide at least one document")
    document_paths=list(dict.fromkeys(document_paths))
    documents=[]
    for document_path in document_paths:
        loaded_documents=load_document(document_path)
        documents.extend(loaded_documents)
    if not documents:
        raise ValueError("No readable text found in the uploaded documents!")

    chunks=chunk_documents(documents,chunk_size=100,overlap=20)

    model=load_embedding_model()
    texts=[chunk["text"] for chunk in chunks]
    embeddings=generate_embeddings(texts, model)
    index=build_retriever(embeddings)

    reranker=load_reranker()

    load_dotenv()
    api_key=api_key or os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")
    client=genai.Client(api_key=api_key)

    pipeline={"chunks":chunks,"model": model,"index": index,"reranker":reranker,"client":client}

    return pipeline


def ask_question(query,pipeline):
    chunks=pipeline["chunks"]
    model=pipeline["model"]
    index=pipeline["index"]
    reranker=pipeline["reranker"]
    client=pipeline["client"]

    retrieved_chunks = retrieve_top_chunks(query,chunks,index,model,top_k=20,similarity_threshold=0.3)

    if not retrieved_chunks:
        return{
            "answer": "Sorry, I couldn't find relevant information in your document.",
            "sources": {
                "valid_citations": [],
                "invalid_citations": []
            }
        }

    expanded_chunks=expand_with_neighbors(retrieved_chunks,chunks,2)
    reranked_chunks=rerank_chunks(query,expanded_chunks,reranker,top_n=5)
    selected_chunks=[chunk for score, chunk in reranked_chunks]
    selected_chunks=expand_with_neighbors(selected_chunks,chunks,1)
    result = generate_answer(query,selected_chunks,client)

    return result
