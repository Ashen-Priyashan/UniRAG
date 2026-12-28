from unittest.mock import patch

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


@patch("app.api.v1.qa.RAGService")
def test_ask_question_success(mock_rag_service):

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
            "document_id": "doc1",
            "n_results": 5
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert "Hill Climbing" in data["answer"]
    assert len(data["sources"]) == 1
    assert data["sources"][0]["page_numbers"] == [8, 9]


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
        n_results=5
    )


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