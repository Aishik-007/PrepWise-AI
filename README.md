# PrepWise AI

**An AI-powered, document-based learning and interview preparation assistant built using Retrieval-Augmented Generation (RAG).**

PrepWise AI is an intelligent document-based question-answering application that allows users to interact with their study materials and retrieve contextual answers using natural language.

Instead of relying entirely on an LLM's general knowledge, PrepWise AI retrieves relevant information from user-provided documents, expands the retrieved context, reranks it based on relevance, and generates answers using Google's Gemini API.

The application features an interactive Streamlit interface, multi-document support, conversational question answering, and source references that help users trace generated answers back to their original documents.

The project was implemented from scratch without relying on high-level RAG frameworks such as LangChain, with the goal of understanding the individual components and underlying architecture of a RAG system.

---

## Live Demo

Try PrepWise AI here:

**[Launch PrepWise AI](https://prepwise-ai-4a7ilrecakpfbwmfnm8m29.streamlit.app/)**


## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [Application Interface](#application-interface)
- [How PrepWise AI Works](#how-prepwise-ai-works)
- [System Architecture](#system-architecture)
- [Technology Stack](#technology-stack)
- [Why No LangChain?](#why-no-langchain)
- [Project Structure](#project-structure)
- [Installation and Setup](#installation-and-setup)
- [Environment Configuration](#environment-configuration)
- [Running the Application](#running-the-application)
- [Retrieval and Answer Evaluation](#retrieval-and-answer-evaluation)
- [Automated Testing](#automated-testing)
- [Current Limitations](#current-limitations)
- [Future Improvements](#future-improvements)
- [Learning Outcomes](#learning-outcomes)
- [Project Philosophy](#project-philosophy)

---

## Overview

PrepWise AI is designed to make learning and document-based information retrieval more interactive and accessible.

Users can upload PDF and TXT documents and ask questions about their contents through a conversational interface.

PrepWise AI processes the uploaded documents, converts their text into numerical embeddings, and stores those embeddings in a FAISS vector index.

When a user asks a question, the system:

1. Converts the question into an embedding.
2. Retrieves semantically relevant document chunks.
3. Expands the retrieved chunks using neighboring context.
4. Uses a CrossEncoder model to rerank the retrieved content.
5. Expands the selected chunks again to preserve contextual information.
6. Sends the selected context to Google's Gemini API.
7. Generates an answer grounded in the provided documents.
8. Extracts and validates source references.

The application provides both a Streamlit-based graphical interface and a command-line interface.

---

## Key Features

### 1. Multi-Document Support

- Supports PDF and TXT documents.
- Allows multiple documents to be loaded into one knowledge base.
- Preserves document names and page metadata.
- Handles empty documents and files without readable text.
- Allows users to initialize their knowledge base using uploaded documents.

### 2. Text Preprocessing

- Extracts text from PDF documents using PyPDF.
- Reads TXT files using Python file handling.
- Cleans unnecessary whitespace and excessive line breaks.
- Preserves paragraph separation for better text processing.

### 3. Intelligent Text Chunking

- Splits documents into smaller text chunks.
- Supports configurable chunk sizes and overlap.
- Preserves source metadata and chunk identifiers.
- Uses overlapping chunks to reduce information loss at chunk boundaries.

### 4. Semantic Embeddings

Uses the Sentence Transformers model:

`all-MiniLM-L6-v2`

- Converts document chunks into dense vector representations.
- Converts user queries into embeddings.
- Enables semantic rather than purely keyword-based retrieval.
- Generates 384-dimensional embeddings.

### 5. FAISS Vector Search

Uses FAISS with `IndexFlatIP`.

- Stores document embeddings in a vector index.
- Normalizes document and query embeddings.
- Uses inner product similarity on normalized vectors to perform cosine-similarity search.
- Retrieves the most relevant document chunks.

### 6. Context Expansion

PrepWise AI uses neighboring chunks to preserve information that may be missing from individually retrieved chunks.

It performs context expansion at two stages:

- **First expansion:** Includes neighboring chunks around initially retrieved results.
- **Second expansion:** Adds nearby chunks around the final reranked results.

### 7. CrossEncoder Reranking

Uses:

`cross-encoder/ms-marco-MiniLM-L-6-v2`

- Evaluates the relevance of query-document chunk pairs.
- Reranks initially retrieved content.
- Selects the most relevant chunks for answer generation.

### 8. LLM-Based Answer Generation

Uses Google's Gemini API.

- Generates answers using the retrieved document context.
- Instructs the model not to rely on outside knowledge.
- Provides a fallback response when the required information is unavailable.
- Includes document and page references in the generated response.

### 9. Citation Extraction and Validation

PrepWise AI includes a citation-processing module that:

- Extracts source-page references from generated answers.
- Identifies references that correspond to retrieved source metadata.
- Separates valid and invalid source references.
- Displays valid references in the Streamlit interface.

Citation validation checks whether a cited source exists in the retrieved context. It does not independently prove that the cited passage semantically supports every generated claim.

### 10. Interactive Streamlit Interface

The application provides a user-friendly interface with:

- PDF and TXT document upload.
- Knowledge-base initialization.
- Document selection and readiness status.
- Conversational question-answering interface.
- Chat history during the active session.
- Clear Chat functionality.
- Source references displayed separately from generated answers.
- Feedback and error messages for common document-processing issues.

### 11. Retrieval and Answer Evaluation

The project includes evaluation modules for:

- Precision@K.
- Recall@K.
- Retrieval performance before and after reranking.
- Context expansion performance.
- Manual answer evaluation using correctness, relevance, and faithfulness criteria.

---

## Application Interface

PrepWise AI provides a Streamlit-based interface for interacting with uploaded study materials.

The interface is organized into two main areas:

**Document Sidebar**
- Upload multiple PDF and TXT documents.
- Initialize the knowledge base.
- View selected documents.
- Check knowledge-base readiness.
- Clear the conversation.

**Study Workspace**
- Ask questions about uploaded documents.
- View generated answers.
- Access source references.
- Continue the conversation using chat history.

The application also provides a command-line interface for testing and interacting with the underlying RAG pipeline.

---

## How PrepWise AI Works

### Step 1: Document Loading

Users provide one or more PDF or TXT documents.

PrepWise AI extracts their text and stores metadata such as:

- Source filename.
- Page number.
- Document chunk identifier.

### Step 2: Text Cleaning

Extracted text is cleaned to remove excessive whitespace and unnecessary line breaks.

This produces more consistent text for chunking.

### Step 3: Text Chunking

Documents are divided into smaller chunks.

Current default configuration:

| Parameter | Value |
|---|---:|
| Chunk size | 100 words |
| Chunk overlap | 20 words |

Each chunk retains its original document metadata.

### Step 4: Embedding Generation

The Sentence Transformer model converts each chunk into a 384-dimensional embedding.

These embeddings represent the semantic meaning of the text.

### Step 5: Vector Indexing

FAISS stores the generated embeddings using an `IndexFlatIP` index.

Both document and query embeddings are normalized, allowing inner product similarity to represent cosine similarity.

### Step 6: Initial Retrieval

When a user submits a question:

- The question is embedded.
- FAISS searches for the nearest document vectors.
- Up to 20 chunks are initially retrieved.
- A similarity threshold of 0.3 is applied.

### Step 7: First Context Expansion

The system expands the retrieved chunks by including neighboring chunks within a window of two chunks.

This helps recover relevant surrounding information.

### Step 8: Reranking

The CrossEncoder evaluates the query and expanded chunk pairs.

The top five chunks are selected based on their reranking scores.

### Step 9: Second Context Expansion

The selected chunks are expanded again using a neighboring window of one chunk.

This helps retain surrounding context before answer generation.

### Step 10: Answer Generation

The final context is passed to Gemini along with the user's question.

Gemini generates a contextual answer using the supplied documents.

### Step 11: Citation Processing

PrepWise AI extracts and validates source references from the generated answer and returns the answer along with citation-validation information.

---

## System Architecture

### Document Processing Pipeline

```text
              USER DOCUMENTS
                PDF / TXT
                    |
                    v
              DOCUMENT LOADER
                    |
                    v
               TEXT CLEANER
                    |
                    v
               TEXT CHUNKER
                 (100 / 20)
                    |
                    v
           EMBEDDING GENERATION
             all-MiniLM-L6-v2
                    |
                    v
                FAISS INDEX
                 IndexFlatIP
```

### Question-Answering Pipeline

```text
               USER QUESTION
                    |
                    v
              QUERY EMBEDDING
                    |
                    v
              INITIAL RETRIEVAL
                  Top 20
                    |
                    v
           FIRST CONTEXT EXPANSION
                 Window 2
                    |
                    v
              CROSSENCODER
                RERANKING
                    |
                    v
               TOP 5 CHUNKS
                    |
                    v
          SECOND CONTEXT EXPANSION
                 Window 1
                    |
                    v
                GEMINI API
                    |
                    v
             ANSWER GENERATION
                    |
                    v
            CITATION EXTRACTION
               AND VALIDATION
                    |
                    v
                FINAL ANSWER
```

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Interactive web interface |
| PyPDF | PDF text extraction |
| Sentence Transformers | Embedding generation and reranking |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS CPU | Vector similarity search |
| CrossEncoder | Semantic reranking |
| Google Gemini API | Contextual answer generation |
| python-dotenv | Environment variable management |
| NumPy | Numerical operations |
| Pytest | Automated testing |

---

## Why No LangChain?

PrepWise AI was intentionally implemented without LangChain.

The goal was to understand how individual RAG components work internally, including:

- Document processing.
- Chunking.
- Embedding generation.
- Vector indexing.
- Similarity search.
- Context expansion.
- Reranking.
- LLM-based generation.
- Citation processing.

This provides greater control over the pipeline and makes the underlying implementation easier to understand.

---

## Project Structure

```text
Prepwise-AI/
│
├── data/
│   ├── empty.txt
│   ├── notes.txt
│   └── sample.pdf
│
├── src/
│   ├── __init__.py
│   ├── document_loader.py
│   ├── text_cleaner.py
│   ├── text_chunker.py
│   ├── embedding.py
│   ├── vector_store.py
│   ├── retriever.py
│   ├── reranker.py
│   ├── generator.py
│   ├── pipeline.py
│   ├── retrieval_evaluation.py
│   └── answer_evaluation.py
│
├── tests/
│   ├── test_generator.py
│   └── test_faiss.py
│
├── app.py
├── main.py
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

### Module Responsibilities

| Module | Responsibility |
|---|---|
| `document_loader.py` | Loads PDF and TXT documents |
| `text_cleaner.py` | Cleans extracted text |
| `text_chunker.py` | Splits documents into overlapping chunks |
| `embedding.py` | Loads the embedding model and generates embeddings |
| `vector_store.py` | Creates, populates, and searches the FAISS index |
| `retriever.py` | Retrieves relevant chunks and performs context expansion |
| `reranker.py` | Loads the CrossEncoder and reranks retrieved chunks |
| `generator.py` | Generates answers and processes citations |
| `pipeline.py` | Initializes and executes the complete RAG pipeline |
| `retrieval_evaluation.py` | Evaluates retrieval performance |
| `answer_evaluation.py` | Evaluates generated answers |
| `app.py` | Implements the Streamlit web application |
| `main.py` | Provides the command-line interface |

---

## Installation and Setup

### Prerequisites

- Python 3.9 or later.
- Git.
- A Google Gemini API key.
- Internet connection for downloading models and accessing Gemini.

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Prepwise-AI
```

### 2. Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate it on macOS/Linux:

```bash
source .venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Create a `.env` file in the project root using the provided example:

```bash
cp .env.example .env
```

Open `.env` and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your actual `.env` file or expose your API key publicly.

---

## Environment Configuration

The project uses the following environment variable:

| Variable | Description |
|---|---|
| `GEMINI_API_KEY` | API key used to authenticate with Google's Gemini API |

The actual `.env` file should remain private and excluded from Git.

An `.env.example` file is included in the repository with placeholder values.

---

## Running the Application

PrepWise AI supports two ways of interacting with the RAG pipeline.

### 1. Run the Streamlit Web Application

Start the application from the project root:

```bash
streamlit run app.py
```

Streamlit will start a local server. Open the URL displayed in your terminal, usually:

```text
http://localhost:8501
```

**Using the application:**

1. Upload one or more PDF or TXT documents from the sidebar.
2. Click the Initialize Knowledge Base button.
3. Wait for the documents and models to initialize.
4. Ask questions in the chat interface.
5. View the generated answers and their source references.
6. Use Clear Chat to reset the conversation without reinitializing the knowledge base.

### 2. Run the Command-Line Application

Start the CLI:

```bash
python main.py
```

The command-line application asks for document paths.

Example:

```text
Enter document paths separated by commas:
data/sample.pdf,data/notes.txt
```

After initialization, PrepWise AI accepts questions continuously.

Example:

```text
Ask PrepWise AI (Enter 'exit' to quit): What is Object-Oriented Programming?

PrepWise AI Answer:

Object-Oriented Programming is a programming paradigm
that organizes data and behaviour into objects...

Sources:
- notes.txt, Page: None
```

To close the application:

```text
exit
```

---

## Retrieval and Answer Evaluation

PrepWise AI includes separate evaluation modules for retrieval and generated answers.

### 1. Retrieval Evaluation

Retrieval performance is evaluated using manually prepared questions and relevant chunk annotations.

The evaluation includes:

- Precision@K.
- Recall@K.
- Baseline retrieval.
- Retrieval after reranking.
- Context expansion experiments.

The evaluation dataset currently contains eight manually annotated questions.

Observed results from the development experiments:

| Configuration | Precision | Recall |
|---|---:|---:|
| Initial retrieval | 26.60% | 89.58% |
| Retrieval + reranking | 41.25% | 79.17% |
| Neighbor expansion, window 1, top 5 | Same as baseline | Same as baseline |
| Neighbor expansion, window 1, top 7 | 21.03% | 92.71% |
| Neighbor expansion, window 2, top 5 | 24.40% | 100% |

These are experimental results from the current manually annotated dataset, not results from a standardized benchmark.

The final configuration was selected as a practical balance between retrieving relevant information and preserving context.

### 2. Answer Evaluation

Generated answers were manually evaluated using three criteria:

| Metric | Description |
|---|---|
| Correctness | Whether the answer is factually correct according to the provided material |
| Relevance | Whether the answer addresses the user's question |
| Faithfulness | Whether the answer is grounded in the retrieved context |

Each criterion receives a score from 0 to 2.

Current manual evaluation:

| Metric | Maximum Score |
|---|---:|
| Correctness | 16 |
| Relevance | 16 |
| Faithfulness | 16 |
| **Total** | **48** |

Observed result:

**46 / 48 = 95.83%**

This is a manually assigned evaluation score across eight questions, not an automated accuracy measurement or a guarantee of general performance.

---

## Automated Testing

The project includes automated tests for important components of the RAG pipeline.

Run the test suite:

```bash
python -m pytest -v
```

The project also contains a standalone FAISS test script:

```bash
python tests/test_faiss.py
```

---

## Current Limitations

- The FAISS index is maintained in memory and is not persistently stored between application sessions.
- Embedding and reranking models require initial downloads and computational resources.
- Answer quality depends on document quality, retrieval relevance, and LLM generation.
- Citation validation checks source-page membership but does not establish semantic entailment.
- Evaluation datasets are relatively small and manually annotated.
- PDF extraction quality depends on the document's structure; scanned PDFs may require OCR support.
- The application requires internet access for Gemini API requests and initial model downloads.
- Chat history and the initialized knowledge base are session-based rather than permanently stored.

---

## Future Improvements

Potential improvements include:

- Persistent vector storage.
- OCR support for scanned PDFs.
- More robust answer faithfulness evaluation.
- Larger and more diverse retrieval evaluation datasets.
- Improved document management and removal.
- Enhanced conversation management.
- Better retrieval strategies and experimentation with embedding models.
- Improved deployment efficiency and model resource management.

---

## Learning Outcomes

Building PrepWise AI provided practical experience with:

- Retrieval-Augmented Generation architecture.
- Semantic search and dense embeddings.
- Vector databases and FAISS.
- Cosine similarity and vector normalization.
- Chunking strategies and context preservation.
- CrossEncoder-based reranking.
- LLM integration using the Gemini API.
- Prompt engineering and grounded generation.
- Source extraction and citation validation.
- Retrieval and answer evaluation.
- Python modular programming and project organization.
- Streamlit application development.
- Testing and debugging a multi-component AI application.

---

## Project Philosophy

PrepWise AI is built with the goal of understanding AI systems from the ground up.

Rather than treating RAG as a black box, the project focuses on implementing and understanding each stage of the pipeline independently.

The aim is to create a practical, reliable, and extensible learning and interview preparation assistant while developing a deeper understanding of modern AI application development.

---

**PrepWise AI**

*Your documents. Your questions. Your preparation.*