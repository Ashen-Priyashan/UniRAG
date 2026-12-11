# UniRAG 

**An AI-Powered University Learning Assistant using Retrieval-Augmented Generation (RAG).**

UniRAG is an AI-powered study assistant designed to help university students understand lecture materials, generate study resources, and prepare for examinations.

By combining document retrieval with Large Language Models (LLMs), UniRAG allows students to interact with their academic materials and receive context-aware answers based on their uploaded documents.

##  Project Objectives

- Build an intelligent assistant that understands university lecture materials.
- Implement a Retrieval-Augmented Generation (RAG) architecture.
- Enable semantic search across academic documents.
- Generate context-aware answers with source references.
- Provide AI-powered learning and examination preparation tools.

##  Planned Features

- **Document Management:** Upload and organize university lecture materials.
- **AI Question Answering:** Ask questions about uploaded documents.
- **Semantic Search:** Retrieve relevant information based on meaning.
- **Lecture Summarization:** Generate summaries from academic materials.
- **MCQ Generation:** Automatically generate multiple-choice questions.
- **Flashcards:** Create revision flashcards.
- **Quiz Generation:** Generate topic-based quizzes.
- **Source References:** Identify the lecture materials and pages supporting generated answers.
- **Exam Preparation:** Generate examination-style questions and revision resources.

##  Technology Stack

| Technology | Purpose |
|---|---|
| Python | Main programming language |
| FastAPI | Backend development |
| React | Frontend development |
| TypeScript | Frontend programming |
| Google Gemini API | LLM integration |
| Sentence Transformers | Embedding generation |
| ChromaDB | Vector database |
| PostgreSQL | Relational database |
| PyMuPDF | PDF processing |
| Pytest | Automated testing |
| Git & GitHub | Version control |

##  Core Architecture

UniRAG follows a Retrieval-Augmented Generation architecture.

The expected workflow:

1. Upload academic documents.
2. Extract text from documents.
3. Split text into smaller chunks.
4. Generate embeddings.
5. Store embeddings in a vector database.
6. Retrieve relevant information based on user queries.
7. Pass retrieved context to an LLM.
8. Generate answers grounded in the uploaded materials.

##  Project Structure

```text
UniRAG/
├── backend/
├── frontend/
├── data/
│   ├── documents/
│   └── processed/
├── notebooks/
├── docs/
├── .github/
│   └── workflows/
├── .gitignore
├── LICENSE
└── README.md
```

##  Project Status

Currently in the initial development and configuration stage.

The project will be developed incrementally, starting with the core RAG pipeline before expanding into advanced AI-powered learning features.

##  Future Improvements

- Hybrid Search and Reranking.
- Multimodal RAG.
- OCR for scanned documents.
- Personalized learning recommendations.
- AI-powered examination evaluation.

##  License

This project is licensed under the MIT License.