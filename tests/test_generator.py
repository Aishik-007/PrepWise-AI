from src.generator import extract_citations, validate_citations

def test_extract_citations():
    answer = """
    Interrupt handling [Source: sample.pdf, Page: 87].
    Interrupt vector [Source: sample.pdf, Page: 11].
    """
    citations = extract_citations(answer)
    assert citations == [
        {"source": "sample.pdf", "page": 87},
        {"source": "sample.pdf", "page": 11}
    ]

def test_valid_citations():
    citations=[
        {"source": "sample.pdf", "page": 87}
    ]

    valid_sources = [
        {"source": "sample.pdf", "page": 87},
        {"source": "sample.pdf", "page": 11}
    ]

    result = validate_citations(citations, valid_sources)

    assert result["valid_citations"] == ["sample.pdf, Page: 87"]
    assert result["invalid_citations"] == []

def test_invalid_citations():
    citations = [
        {"source": "sample.pdf", "page": 999}
    ]
    valid_sources = [
        {"source": "sample.pdf", "page": 87}
    ]
    result = validate_citations(citations, valid_sources)
    assert result["valid_citations"] == []
    assert result["invalid_citations"] == citations
