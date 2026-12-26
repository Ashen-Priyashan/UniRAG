import numpy as np
import pytest

from unittest.mock import MagicMock, patch

from app.services.embedding_service import EmbeddingService


@patch("app.services.embedding_service.SentenceTransformer")
def test_generate_embeddings(mock_model_class):

    mock_model = MagicMock()

    mock_model.get_sentence_embedding_dimension.return_value = 384

    mock_model.encode.return_value = np.array([
        [0.1] * 384,
        [0.2] * 384
    ])

    mock_model_class.return_value = mock_model

    service = EmbeddingService()

    embeddings = service.generate_embeddings([
        "Local search algorithms",
        "Hill climbing algorithm"
    ])

    assert len(embeddings) == 2
    assert len(embeddings[0]) == 384
    assert len(embeddings[1]) == 384


@patch("app.services.embedding_service.SentenceTransformer")
def test_generate_query_embedding(mock_model_class):

    mock_model = MagicMock()

    mock_model.get_sentence_embedding_dimension.return_value = 384

    mock_model.encode.return_value = np.array([0.1] * 384)

    mock_model_class.return_value = mock_model

    service = EmbeddingService()

    embedding = service.generate_query_embedding(
        "What is hill climbing?"
    )

    assert len(embedding) == 384


@patch("app.services.embedding_service.SentenceTransformer")
def test_empty_text_list(mock_model_class):

    mock_model = MagicMock()

    mock_model.get_sentence_embedding_dimension.return_value = 384

    mock_model_class.return_value = mock_model

    service = EmbeddingService()

    embeddings = service.generate_embeddings([])

    assert embeddings == []

    mock_model.encode.assert_not_called()


@patch("app.services.embedding_service.SentenceTransformer")
def test_invalid_text(mock_model_class):

    mock_model = MagicMock()

    mock_model.get_sentence_embedding_dimension.return_value = 384

    mock_model_class.return_value = mock_model

    service = EmbeddingService()

    with pytest.raises(ValueError):
        service.generate_embeddings([
            "Valid text",
            ""
        ])


@patch("app.services.embedding_service.SentenceTransformer")
def test_empty_query(mock_model_class):

    mock_model = MagicMock()

    mock_model.get_sentence_embedding_dimension.return_value = 384

    mock_model_class.return_value = mock_model

    service = EmbeddingService()

    with pytest.raises(ValueError):
        service.generate_query_embedding("")