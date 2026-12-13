import pytest
from unittest.mock import MagicMock, patch

from app.services.llm_service import LLMService


@patch("app.services.llm_service.genai.Client")
@patch("app.services.llm_service.settings")
def test_generate_response_success(mock_settings, mock_client):

    mock_settings.GEMINI_API_KEY = "test-api-key"

    mock_response = MagicMock()
    mock_response.text = "RAG stands for Retrieval-Augmented Generation."

    mock_client.return_value.models.generate_content.return_value = mock_response

    llm = LLMService()

    response = llm.generate_response("Explain RAG")

    assert response == "RAG stands for Retrieval-Augmented Generation."


def test_generate_response_empty_prompt():

    llm = LLMService.__new__(LLMService)

    with pytest.raises(ValueError, match="Prompt cannot be empty"):
        llm.generate_response("   ")