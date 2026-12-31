# UniRAG

**An AI-powered university study assistant using Retrieval-Augmented Generation (RAG).**

UniRAG helps students study from lecture materials. Students can upload PDFs, ask questions about indexed material, and receive AI-generated answers with source document IDs and page references. Conversations and messages are stored in PostgreSQL.

## Current Features

- Upload and validate PDF lecture materials.
- Extract PDF text with PyMuPDF.
- Split extracted text into chunks, generate embeddings, and store them in ChromaDB.
- Store document metadata in PostgreSQL.
- Ask questions using the existing RAG pipeline and Google Gemini.
- Restrict a question to a selected document or search across indexed documents.
- Display returned source document IDs and page numbers.
- Create, list, resume, and delete conversations.
- Persist user and assistant messages in PostgreSQL.
- Keep the user message if RAG fails; do not save a fabricated assistant response.
- Use Alembic to manage PostgreSQL schema migrations.

## Architecture

UniRAG uses separate stores for structured records and vector search:

- **Supabase PostgreSQL** stores document metadata, conversations, and messages.
- **ChromaDB** stores document chunks and embeddings for retrieval.
- **Supabase Storage** is not currently used for original PDF files.

The question-answering flow is:

1. The backend retrieves relevant chunks from ChromaDB.
2. The existing RAG service builds a prompt from the retrieved material.
3. Google Gemini generates an answer.
4. The backend returns the answer and source references.
5. For conversation messages, the user question and successful assistant response are persisted in PostgreSQL.

## Technology Stack

### Backend

- Python 3.13
- FastAPI
- SQLAlchemy
- Psycopg 3
- Alembic
- Pydantic Settings
- Google Gemini API
- Sentence Transformers
- ChromaDB
- PyMuPDF
- Pytest and HTTPX

### Frontend

- React 19
- TypeScript
- Vite
- Tailwind CSS 4
- Axios
- React Router DOM
- Lucide React

## Project Structure

```text
UniRAG/
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   ├── ai.py
│   │   │   ├── conversations.py
│   │   │   ├── documents.py
│   │   │   └── qa.py
│   │   ├── core/
│   │   │   ├── config.py
│   │   │   └── database.py
│   │   ├── models/
│   │   │   ├── conversation.py
│   │   │   ├── document.py
│   │   │   └── message.py
│   │   ├── repositories/
│   │   │   ├── conversation_repository.py
│   │   │   ├── document_repository.py
│   │   │   └── message_repository.py
│   │   └── services/
│   │       ├── chunking_service.py
│   │       ├── document_service.py
│   │       ├── embedding_service.py
│   │       ├── ingestion_service.py
│   │       ├── llm_service.py
│   │       ├── rag_service.py
│   │       ├── retrieval_service.py
│   │       └── vector_store_service.py
│   ├── alembic/
│   │   └── versions/
│   ├── alembic.ini
│   ├── requirements.txt
│   └── tests/
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── context/
│   │   ├── pages/
│   │   ├── services/
│   │   └── types/
│   ├── .env.example
│   └── package.json
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
└── README.md