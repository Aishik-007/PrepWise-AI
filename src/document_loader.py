from pathlib import Path
from pypdf import PdfReader
from src.text_cleaner import clean_text

class path_error(Exception):
    pass

def load_document(file_path):
    path=Path(file_path)
    if not path.is_file():
        raise path_error("Invalid File Path!")
    documents=[]
    if path.suffix.lower()=='.pdf':
        reader=PdfReader(path)
        for i,page in enumerate(reader.pages):
            text=page.extract_text()
            if not text or not text.strip():
                continue
            text=clean_text(text)
            documents.append({"text": text, "metadata": {"source": path.name,"page": i+1}})

    elif path.suffix.lower()=='.txt':
        with open(path,"r",encoding="utf-8") as file:
            text = file.read()
        if(text.strip()):
            text=clean_text(text)
            documents.append({"text":text,"metadata": {"source":path.name,"page":None}})

    else:
        raise ValueError("Unsupported file type!")

    return documents
