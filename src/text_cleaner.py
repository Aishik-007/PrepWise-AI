import re

def clean_text(text):
    changed_text=re.sub(r'\n{3,}','\n\n',text)

    paragraphs=changed_text.split("\n\n")
    cleaned_paragraphs=[]

    for paragraph in paragraphs:
        cleaned_paragraphs.append(" ".join(paragraph.split()))

    cleaned="\n\n".join(cleaned_paragraphs)
    return cleaned.strip()
