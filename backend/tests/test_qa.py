from unittest.mock import patch
from types import SimpleNamespace
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock

from app.core.database import get_db
from app.main import app
from app.repositories.document_repository import DocumentRepository


client = TestClient(app)


@pytest.fixture(autouse=True)
def override_database_and_document_queries(monkeypatch):
    def override_get_db():
        yield MagicMock()

    app.dependency_overrides[get_db] = override_get_db
    monkeypatch.setattr(DocumentRepository, "get_all_documents", lambda self, user_id: [])
    monkeypatch.setattr(DocumentRepository, "get_document_by_id", lambda self, document_id, user_id: None)
    yield
    app.dependency_overrides.pop(get_db, None)


@patch("app.api.v1.qa.RAGService")
def test_ask_question_success(mock_rag_service, monkeypatch):
    document_id = uuid4()
    document = SimpleNamespace(id=document_id)
    monkeypatch.setattr(DocumentRepository, "get_all_documents", lambda self, user_id: [document])
    monkeypatch.setattr(DocumentRepository, "get_document_by_id", lambda self, requested_id, user_id: document if requested_id == document_id else None)

    mock_rag_service.return_value.answer_question.return_value = {
        "answer": "Hill Climbing is a greedy local search algorithm.",
        "sources": [
            {
                "document_id": "doc1",
                "chunk_id": "doc1_chunk_1",
                "page_numbers": [8, 9]
            }
        ]
    }

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is Hill Climbing?",
            "document_id": str(document_id),
            "n_results": 5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "Hill Climbing" in data["answer"]
    assert len(data["sources"]) == 1
    assert data["sources"][0]["page_numbers"] == [8, 9]
    mock_rag_service.return_value.answer_question.assert_called_once_with(
        question="What is Hill Climbing?",
        document_id=str(document_id),
        n_results=5,
        allowed_document_ids=[str(document_id)],
    )


@patch("app.api.v1.qa.RAGService")
def test_ask_question_without_document_id(mock_rag_service):

    mock_rag_service.return_value.answer_question.return_value = {
        "answer": "Hill Climbing is a local search algorithm.",
        "sources": []
    }

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is Hill Climbing?"
        }
    )

    assert response.status_code == 200

    mock_rag_service.return_value.answer_question.assert_called_once_with(
        question="What is Hill Climbing?",
        document_id=None,
        n_results=5,
        allowed_document_ids=[],
    )


@patch("app.api.v1.qa.RAGService")
def test_ask_question_rejects_document_not_owned_by_user(mock_rag_service):
    response = client.post(
        "/api/v1/qa/ask",
        json={"question": "What is in that lecture?", "document_id": str(uuid4())},
    )

    assert response.status_code == 404
    mock_rag_service.assert_not_called()


def test_ask_question_empty_question():

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": ""
        }
    )

    assert response.status_code == 422


def test_ask_question_invalid_n_results():

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is Hill Climbing?",
            "n_results": 0
        }
    )

    assert response.status_code == 422


@patch("app.api.v1.qa.RAGService")
def test_ask_question_value_error(mock_rag_service):

    mock_rag_service.return_value.answer_question.side_effect = ValueError(
        "Question cannot be empty."
    )

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is Hill Climbing?"
        }
    )

    assert response.status_code == 400


@patch("app.api.v1.qa.RAGService")
def test_ask_question_ai_service_error(mock_rag_service):

    mock_rag_service.return_value.answer_question.side_effect = RuntimeError(
        "Gemini API error"
    )

    response = client.post(
        "/api/v1/qa/ask",
        json={
            "question": "What is Hill Climbing?"
        }
    )

    assert response.status_code == 502
