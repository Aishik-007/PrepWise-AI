import re

def generate_answer(query, retrieved_chunks, client):
    context_text = []

    for chunk in retrieved_chunks:
        source = chunk["metadata"]["source"]
        page = chunk["metadata"]["page"]
        text = chunk["text"]

        context_text.append(
            f"[Source: {source}, Page: {page}]\n{text}"
        )

    context = "\n\n".join(context_text)

    prompt = f"""You are a helpful technical interview assistant and study helper.

            Instructions:
            1. Answer the question using only the provided context.
            2. Do not use outside knowledge.
            3. If the context does not contain the answer, clearly say: "I couldn't find this information in the provided documents."
            4. Keep the answer clear and technically accurate.
            5. Do not generate a Sources section. The application handles sources separately.
            Context: {context}. Question: {query}
            Answer:"""

    response = client.models.generate_content(model="gemini-3.5-flash-lite",contents=prompt)

    answer = response.text or ""

    valid_sources = get_valid_sources(retrieved_chunks)

    if "I couldn't find this information in the provided documents." in answer:
        sources = {
            "valid_citations": [],
            "invalid_citations": []
        }
    else:
        citations = extract_citations(answer)

        validation = validate_citations(
            citations,
            valid_sources
        )
        
        formatted_sources = []

        for source_info in valid_sources:
            source = source_info["source"]
            page = source_info["page"]

            if page is None:
                citation_text = f"{source}, Page: None"
            else:
                citation_text = f"{source}, Page: {page}"

            if citation_text not in formatted_sources:
                formatted_sources.append(citation_text)

        sources = {
            "valid_citations": formatted_sources,
            "invalid_citations": validation["invalid_citations"]
        }

    return {
        "answer": answer,
        "sources": sources
    }


def get_valid_sources(retrieved_chunks):
    valid_sources = []

    for chunk in retrieved_chunks:
        source = chunk["metadata"]["source"]
        page = chunk["metadata"]["page"]

        source_info = {
            "source": source,
            "page": page
        }

        if source_info not in valid_sources:
            valid_sources.append(source_info)

    return valid_sources


def extract_citations(answer):
    citations_dict = []

    bracket_citations = re.findall(
        r"\[Source:\s*(.*?),\s*Page:\s*(\d+|None)\]",
        answer
    )

    bullet_citations = re.findall(
        r"(?m)^\s*[-*]\s*(.*?),\s*Page\s*:?\s*(\d+|None)\s*$",
        answer
    )

    for source, page in bracket_citations + bullet_citations:
        citation = {
            "source": source.strip(),
            "page": int(page) if page.isdigit() else None
        }

        if citation not in citations_dict:
            citations_dict.append(citation)

    return citations_dict


def validate_citations(citations, valid_sources):
    valid_citations = []
    invalid_citations = []

    for citation in citations:
        if citation in valid_sources:
            page = citation["page"]

            if page is None:
                citation_text = f"{citation['source']}, Page: None"
            else:
                citation_text = (
                    f"{citation['source']}, Page: {page}"
                )

            valid_citations.append(citation_text)

        else:
            invalid_citations.append(citation)

    return {
        "valid_citations": valid_citations,
        "invalid_citations": invalid_citations
    }

