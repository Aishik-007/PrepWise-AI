import re

def generate_answer(query,retrieved_chunks, client):
    context_text=[]

    for chunk in retrieved_chunks:
        source=chunk["metadata"]["source"]
        page=chunk["metadata"]["page"]
        text=chunk["text"]
        context_text.append(f"[Source: {source}, Page: {page}]\n{text}")

    context="\n\n".join(context_text)

    prompt= f"""You are a helpful technical interview assistant and study helper tool.
            Instructions:
        1. Answer the question using only the provided context.
        2. Do not use outside knowledge.
        3. If the context does not contain the answer, clearly say: "I couldn't find this information in the provided documents." and don't any source there.
        4. Keep the answer clear and technically accurate.
        5. Do not include citations after every sentence or factual statement.
        6. At the end of the answer, include a short "Sources" section listing the relevant document names and page numbers.
        7. Never invent or guess source references.

        Context:{context} Question:{query} Answer:"""

    response=client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
    )
    citations=extract_citations(response.text)
    valid_sources=get_valid_sources(retrieved_chunks)
    validation=validate_citations(citations,valid_sources)

    return {"answer":response.text,"sources":validation}

def get_valid_sources(retrieved_chunks):
    valid_source=[]

    for chunk in retrieved_chunks:
        source=chunk["metadata"]["source"]
        page=chunk["metadata"]["page"]
        source_info={"source":source,"page":page}
        if source_info not in valid_source:
            valid_source.append(source_info)

    return valid_source


def extract_citations(answer):
    citations_dict = []
    bracket_citations = re.findall(r"\[Source:\s*(.*?),\s*Page:\s*(\d+)\]",answer)

    bullet_citations = re.findall(r"(?m)^\s*[-*]\s*(.*?),\s*Page\s*:?\s*(\d+)\s*$",answer)

    for source, page in bracket_citations + bullet_citations:
        citation = {"source": source.strip(),"page": int(page)}

        if citation not in citations_dict:
            citations_dict.append(citation)

    return citations_dict


def validate_citations(citations, valid_sources):
    valid_citations=[]
    invalid_citations=[]

    for citation in citations:
        if citation in valid_sources:
            citation_text = (
                f"{citation['source']}, Page: {citation['page']}"
            )
            valid_citations.append(citation_text)
        else:
            invalid_citations.append(citation)

    return {"valid_citations":valid_citations,"invalid_citations": invalid_citations}
