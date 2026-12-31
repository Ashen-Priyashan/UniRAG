# UniRAG

**An AI-Powered University Study Assistant Using Retrieval-Augmented Generation (RAG)**

UniRAG is an AI-powered study assistant designed to help university students understand and revise their academic materials.

Students can upload lecture PDFs, ask questions based on their study materials, and receive AI-generated answers supported by relevant source references.

The system uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded lecture documents before generating answers using a Large Language Model (LLM).

UniRAG also supports persistent document management and conversation history using Supabase PostgreSQL.

---

## Features

### Document Processing and Management

- Upload university lecture materials in PDF format.
- Validate uploaded PDF files, including file type, size, and content.
- Extract text and metadata using PyMuPDF.
- Clean and preprocess extracted text.
- Split lecture content into smaller chunks.
- Preserve page numbers and document metadata.
- Generate vector embeddings using Sentence Transformers.
- Store document chunks and embeddings in ChromaDB.
- Persist document information and ownership in Supabase PostgreSQL.
- Store original PDFs in a private Supabase Storage bucket using resumable TUS uploads.
- Provide short-lived, owner-checked PDF download links.
- Track document ingestion status.
- Retrieve all uploaded documents.
- Retrieve individual documents using their IDs.
- Delete documents and their associated vector embeddings.

### AI-Powered Question Answering

- Ask questions about uploaded lecture materials.
- Retrieve relevant lecture passages using semantic search.
- Generate contextual answers using Google Gemini.
- Search across all indexed documents.
- Restrict retrieval to a specific document.
- Return source references containing document IDs, chunk IDs, and page numbers.
- Provide answers grounded in retrieved lecture content.

### Conversation and Message Persistence

- Create new conversations.
- Associate conversations with specific lecture documents.
- Create general conversations without a specific document.
- Retrieve previous conversations.
- Retrieve individual conversation details.
- Save user questions in PostgreSQL.
- Save AI-generated answers in PostgreSQL.
- Retrieve conversation message history.
- Continue previous conversations.
- Automatically generate conversation titles from the first question.
- Delete conversations and their associated messages.
- Preserve conversation history across application restarts.

---

## System Architecture

UniRAG follows a modular architecture that separates document processing, vector retrieval, AI response generation, and persistent application data.

```text
                     UniRAG Frontend
                   React + TypeScript
                           |
                           |
                     FastAPI Backend
                           |
          ┌────────────────┼────────────────┐
          |                |                |
          v                v                v
    Document APIs    Conversation APIs   QA APIs
          |                |                |
          v                v                v
    Document Service  Conversation       RAG Service
          |            Repository            |
          v                |                 |
     PyMuPDF               v                 v
          |          Message Repository  Retrieval Service
          v                |                 |
      Text Chunking        |                 v
          |                |              ChromaDB
          v                |                 |
   Embedding Service       |            Relevant Chunks
          |                |                 |
          v                |                 v
       ChromaDB            |              Gemini API
          |                |                 |
          └────────────────┼─────────────────┘
                           |
                           v
                   Supabase PostgreSQL
```

### Storage Responsibilities

| Technology | Responsibility |
|---|---|
| Supabase PostgreSQL | Stores document metadata, conversations, and messages. |
| ChromaDB | Stores document chunks and vector embeddings for semantic retrieval. |
| Local filesystem | Stores the persistent ChromaDB data directory. |
| Supabase Storage | Stores original PDFs in a private `lecture-documents` bucket. |

---

## Technology Stack

### Backend

| Technology | Purpose |
|---|---|
| Python 3.13 | Backend programming language |
| FastAPI | REST API development |
| Uvicorn | ASGI application server |
| SQLAlchemy | Database ORM |
| Psycopg 3 | PostgreSQL database driver |
| Alembic | Database migrations |
| Pydantic | Data validation and serialization |
| Pydantic Settings | Application configuration |
| PyMuPDF | PDF text and metadata extraction |
| Sentence Transformers | Text embedding generation |
| ChromaDB | Vector database |
| Google Gemini API | AI response generation |
| Pytest | Backend testing |
| HTTPX | API requests, Supabase Auth verification, and testing |

### Frontend

| Technology | Purpose |
|---|---|
| React 19 | User interface development |
| TypeScript | Type-safe frontend development |
| Vite | Frontend development and build tooling |
| Tailwind CSS 4 | UI styling |
| Axios | HTTP communication with backend |
| React Router DOM | Frontend navigation |
| Lucide React | UI icons |

### Database and Cloud Services

- Supabase Auth and Storage
- Supabase PostgreSQL
- ChromaDB
- Google Gemini API

---

## Project Structure

```text
UniRAG/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── backend/
│   │
│   ├── alembic/
│   │   └── versions/
│   │
│   ├── app/
│   │   │
│   │   ├── api/
│   │   │   └── v1/
│   │   │       ├── ai.py
│   │   │       ├── conversations.py
│   │   │       ├── documents.py
│   │   │       └── qa.py
│   │   │
│   │   ├── core/
│   │   │   ├── auth.py
│   │   │   ├── config.py
│   │   │   └── database.py
│   │   │
│   │   ├── models/
│   │   │   ├── conversation.py
│   │   │   ├── document.py
│   │   │   └── message.py
│   │   │
│   │   ├── repositories/
│   │   │   ├── conversation_repository.py
│   │   │   ├── document_repository.py
│   │   │   └── message_repository.py
│   │   │
│   │   ├── services/
│   │   │   ├── chunking_service.py
│   │   │   ├── document_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── rag_service.py
│   │   │   ├── retrieval_service.py
│   │   │   ├── storage_service.py
│   │   │   └── vector_store_service.py
│   │   │
│   │   └── main.py
│   │
│   ├── tests/
│   │
│   ├── .env.example
│   ├── alembic.ini
│   └── requirements.txt
│
├── frontend/
│   │
│   ├── public/
│   │
│   ├── src/
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   └── ui/
│   │   │
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── pages/
│   │   │   ├── Assistant.tsx
│   │   │   ├── Dashboard.tsx
│   │   │   └── Documents.tsx
│   │   │
│   │   ├── services/
│   │   ├── types/
│   │   ├── App.tsx
│   │   ├── index.css
│   │   └── main.tsx
│   │
│   ├── .env.example
│   ├── package.json
│   └── index.html
│
├── data/
│   ├── documents/
│   └── processed/
│
├── docs/
│
├── .gitignore
└── README.md
```

---

## How UniRAG Works

### 1. Document Ingestion

When a student uploads a lecture PDF:

1. FastAPI receives the uploaded PDF.
2. The backend validates the file.
3. PyMuPDF extracts text and document metadata.
4. The extracted text is cleaned and preprocessed.
5. The text is divided into smaller chunks.
6. Sentence Transformers generates embeddings for each chunk.
7. ChromaDB stores the chunks and their embeddings.
8. Supabase Storage stores the original PDF in a private user-scoped path.
9. Supabase PostgreSQL stores the document metadata, ownership, storage path, and ingestion status.

### 2. Question Answering

When a student asks a question:

1. The question is received by the FastAPI backend.
2. The embedding model generates an embedding for the question.
3. ChromaDB performs semantic similarity search.
4. Relevant lecture chunks are retrieved.
5. The RAG service builds a prompt using the retrieved context.
6. Google Gemini generates the answer.
7. The backend returns the answer and its source references.

### 3. Conversation Persistence

When a student sends a question through a conversation:

1. The backend identifies the conversation.
2. The user's question is saved in PostgreSQL.
3. The existing RAG pipeline processes the question.
4. Gemini generates an answer.
5. The assistant response is saved in PostgreSQL.
6. The conversation's activity timestamp is updated.
7. The response and source references are returned to the frontend.

Conversation messages can be retrieved later, even after restarting the application.

---

## API Documentation

The backend provides REST APIs through FastAPI.

Once the backend is running, interactive API documentation is available at:

`http://127.0.0.1:8000/docs`

### General Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API availability |
| GET | `/health` | Check backend health |

### AI Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/ai/...` | AI-related functionality defined by the AI router |
| POST | `/api/v1/qa/ask` | Ask questions using the RAG pipeline |

### Document Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/documents/upload` | Upload and process a PDF |
| GET | `/api/v1/documents` | Retrieve all uploaded documents |
| GET | `/api/v1/documents/{document_id}` | Retrieve a specific document |
| GET | `/api/v1/documents/{document_id}/download-url` | Create a short-lived link for the owned original PDF |
| DELETE | `/api/v1/documents/{document_id}` | Delete a document, its stored PDF, and associated vectors |

### Conversation Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/v1/conversations` | Create a conversation |
| GET | `/api/v1/conversations` | Retrieve all conversations |
| GET | `/api/v1/conversations/{conversation_id}` | Retrieve a specific conversation |
| DELETE | `/api/v1/conversations/{conversation_id}` | Delete a conversation and its messages |
| GET | `/api/v1/conversations/{conversation_id}/messages` | Retrieve conversation message history |
| POST | `/api/v1/conversations/{conversation_id}/messages` | Send a message and receive an AI response |

---

## Getting Started

### Prerequisites

Make sure the following are installed:

- Python 3.13
- Node.js and npm
- Git
- A Supabase account and PostgreSQL project
- A Google Gemini API key

### 1. Clone the Repository

```bash
git clone <YOUR_REPOSITORY_URL>
cd UniRAG
```

### 2. Backend Setup

Navigate to the backend directory:

```bash
cd backend
```

Create a Python virtual environment:

```bash
python -m venv .venv
```

Activate it on Windows Git Bash:

```bash
source .venv/Scripts/activate
```

Install backend dependencies:

```bash
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Create a `.env` file inside the `backend` directory.

Copy the contents of `.env.example` and configure the following:

```env
APP_NAME=UniRAG
APP_VERSION=1.0.0
DEBUG=False

GEMINI_API_KEY=your_gemini_api_key

DATABASE_URL=postgresql+psycopg://postgres.PROJECT_REF:YOUR_PASSWORD@YOUR_POOLER_HOST:5432/postgres
SUPABASE_URL=https://your-project-ref.supabase.co
SUPABASE_PUBLISHABLE_KEY=your-supabase-publishable-key
SUPABASE_SECRET_KEY=your-server-only-supabase-secret-key
SUPABASE_STORAGE_URL=
```

Replace the placeholders with your actual Gemini API key, Supabase URL, publishable key, server-only secret key, and PostgreSQL connection details. Leave `SUPABASE_STORAGE_URL` blank for hosted Supabase; the backend derives its direct Storage hostname. Set it only for a custom or local Supabase endpoint.

The Alembic migration creates the private `lecture-documents` bucket with a 10 MB PDF limit and folder-based Storage policies. The backend uses the secret key only after checking the signed-in user's document ownership. Never put that secret key in the frontend environment or commit it. In Supabase Auth settings, enable email/password sign-in and add the frontend origin (for local development, `http://localhost:5173`) to the allowed redirect URLs so confirmation links can return to UniRAG.

**Important:**

- Never commit `.env` to Git.
- Never expose your API keys or database passwords.
- URL-encode special characters in database passwords when required.

### 4. Apply Database Migrations

From the backend directory, run:

```bash
alembic upgrade head
```

This applies the existing database migrations to your configured PostgreSQL database.

Check the current migration:

```bash
alembic current
```

### 5. Start the Backend

Run:

```bash
uvicorn app.main:app --reload
```

The backend will be available at:

`http://127.0.0.1:8000`

Interactive API documentation:

`http://127.0.0.1:8000/docs`

---

## Frontend Setup

Open a separate terminal and navigate to the frontend directory:

```bash
cd frontend
```

Install dependencies:

```bash
npm install
```

Create a `.env` file inside the frontend directory.

Copy the contents of `.env.example`:

```env
VITE_API_BASE_URL=http://127.0.0.1:8000/api/v1
VITE_SUPABASE_URL=https://your-project-ref.supabase.co
VITE_SUPABASE_PUBLISHABLE_KEY=your-supabase-publishable-key
```

Start the frontend development server:

```bash
npm run dev
```

The frontend will normally be available at:

`http://localhost:5173`

Make sure the backend is running before using frontend functionality.

---

## Testing

### Backend Tests

Navigate to the backend directory and activate the virtual environment.

Run the complete test suite:

```bash
python -m pytest tests/ -v
```

The backend tests cover areas including:

- AI service integration using mocks.
- PDF text extraction.
- Document metadata extraction.
- Text preprocessing.
- Text chunking.
- Embedding generation.
- Vector storage and retrieval.
- RAG functionality.
- API endpoints.
- Conversation and message persistence.

### Frontend Build

Navigate to the frontend directory:

```bash
npm run build
```

### Frontend Lint

Run:

```bash
npm run lint
```

---

## Database Design

UniRAG currently uses three main PostgreSQL tables.

### Documents

Stores information about uploaded lecture documents.

Important fields:

- `id`
- `filename`
- `title`
- `file_path`
- `total_pages`
- `total_chunks`
- `ingestion_status`
- `created_at`

### Conversations

Stores individual study conversations.

Important fields:

- `id`
- `title`
- `document_id`
- `created_at`
- `updated_at`

A conversation can optionally reference a document.

### Messages

Stores individual messages within conversations.

Important fields:

- `id`
- `conversation_id`
- `role`
- `content`
- `created_at`

Each message belongs to a conversation.

### Relationships

```text
Documents
    |
    | One-to-Many
    |
Conversations
    |
    | One-to-Many
    |
Messages
```

The database uses foreign-key relationships to maintain data integrity.

- Deleting a document sets the associated conversation's `document_id` to NULL.
- Deleting a conversation cascades deletion to its associated messages.

Alembic manages database schema changes and migrations.

---

## Current Development Status

UniRAG has progressed beyond the initial RAG implementation and now includes persistent document and conversation management.

### Implemented

- FastAPI backend foundation.
- React and TypeScript frontend.
- Gemini API integration.
- PDF text extraction and metadata processing.
- Text preprocessing and chunking.
- Sentence Transformers embedding generation.
- ChromaDB vector storage.
- Semantic similarity retrieval.
- Retrieval-Augmented Generation pipeline.
- Source references in AI responses.
- Supabase PostgreSQL integration.
- SQLAlchemy database models.
- Alembic database migrations.
- Persistent document metadata.
- Document upload, listing, retrieval, original-PDF download links, and deletion APIs.
- Private Supabase Storage for original PDFs.
- Supabase Auth sign-in and registration.
- User-owned documents and conversations with database RLS policies.
- Conversation creation and retrieval.
- Persistent user and assistant messages.
- Conversation history retrieval.
- Conversation deletion.
- Frontend integration for persistent conversations.

### Planned Improvements

- Improve recovery and observability for operations spanning PostgreSQL, Supabase Storage, and ChromaDB.
- Add hybrid retrieval and reranking.
- Add study tools such as summaries, MCQs, flashcards, and quizzes.
- Add automated frontend component tests when a small, suitable test setup is introduced.

---

## Security Considerations

- API keys and database credentials must be stored in environment variables.
- Environment files must not be committed to version control.
- Supabase Auth verifies user access tokens before protected API operations.
- Every document and conversation query is scoped to the authenticated owner in the backend.
- PostgreSQL RLS policies provide an additional database access boundary.
- Original PDFs are kept in a private Storage bucket and exposed through short-lived signed URLs after an ownership check.
- The Supabase secret key is backend-only and bypasses RLS; the API must continue checking ownership before every privileged Storage operation.
- Existing records without an owner remain inaccessible to signed-in users until an administrator assigns them.



## License

This project is licensed under the MIT License. See the `LICENSE` file for details.

---

**UniRAG – Making University Learning Smarter with AI.**