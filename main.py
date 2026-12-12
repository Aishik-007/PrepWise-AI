from src.pipeline import initialize_prep,ask_question
from src.document_loader import path_error

document_paths=input("Enter document paths separated by commas: ").split(",")
document_paths=[path.strip() for path in document_paths if path.strip()]
try:
    pipeline=initialize_prep(document_paths)
except (path_error, ValueError) as e:
    print(f"Could not load document: {e}")
    exit()

while True:
    query=input("\nAsk Prepwise-AI (Enter 'exit' to quit): ").strip()
    if query.lower()=="exit":
        print("Thank you for using Prepwise-AI")
        break

    if not query:
        print("Please enter a question")
        continue

    result=ask_question(query,pipeline)

    print("\nPrepwise-AI Answer:")
    print(result["answer"])
