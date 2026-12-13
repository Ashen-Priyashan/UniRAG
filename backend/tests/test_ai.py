from fastapi.testclient import TestClient
from unittest.mock import patch

from app.main import app


client = TestClient(app)


@patch("app.api.v1.ai.LLMService")
def test_generate_response_success(mock_llm_service):

    mock_llm_service.return_value.generate_response.return_value = (
        "RAG stands for Retrieval-Augmented Generation."
    )

    response = client.post(
        "/api/v1/ai/generate",
        json={"prompt": "Explain RAG"}
    )

    assert response.status_code == 200

    assert response.json() == {
        "response": "RAG stands for Retrieval-Augmented Generation."
    }


@patch("app.api.v1.ai.LLMService")
def test_generate_response_missing_api_key(mock_llm_service):

    mock_llm_service.side_effect = ValueError(
        "Gemini API key is not configured."
    )

    response = client.post(
        "/api/v1/ai/generate",
        json={"prompt": "Explain RAG"}
    )

    assert response.status_code == 400

    assert response.json() == {
        "detail": "Gemini API key is not configured."
    }


@patch("app.api.v1.ai.LLMService")
def test_generate_response_gemini_error(mock_llm_service):

    mock_llm_service.return_value.generate_response.side_effect = (
        RuntimeError("Gemini API error")
    )

    response = client.post(
        "/api/v1/ai/generate",
        json={"prompt": "Explain RAG"}
    )

    assert response.status_code == 502

    assert response.json() == {
        "detail": "The AI service is currently unavailable."
    }


def test_generate_response_empty_prompt():

    response = client.post(
        "/api/v1/ai/generate",
        json={"prompt": ""}
    )

    assert response.status_code == 422


def test_generate_response_missing_prompt():

    response = client.post(
        "/api/v1/ai/generate",
        json={}
    )

    assert response.status_code == 422