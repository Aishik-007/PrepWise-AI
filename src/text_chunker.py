class error(Exception):
    pass


def chunk_text(text,chunk_size=100,overlap=20):
    if chunk_size<=0:
        raise error("Invalid Chunk Size!")

    if overlap<0 or overlap>=chunk_size:
        raise error("Invalid Overlap Size!")

    else:
        documents=[]
        word=text.split()
        start=0
        while start<len(word):
            selected_words=word[start:start+chunk_size]
            start+=chunk_size-overlap
            documents.append(" ".join(selected_words))
        return documents

def chunk_documents(documents,chunk_size=100,overlap=20):
    chunk_list=[]

    for document in documents:
        text=document["text"]
        chunked_document=chunk_text(text,chunk_size,overlap)

        for i,chunk in enumerate(chunked_document):
            metadata = document["metadata"].copy()
            metadata["chunk_id"] = i
            chunk_list.append({"text":chunk,"metadata":metadata})

    return chunk_list
