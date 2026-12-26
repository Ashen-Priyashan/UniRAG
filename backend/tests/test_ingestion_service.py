import pytest
from unittest.mock import Mock

from app.services.ingestion_service import IngestionService


@pytest.fixture
def mock_services():

    chunking_service = Mock()
    embedding_service = Mock()
    vector_store_service = Mock()

    return (
        chunking_service,
        embedding_service,
        vector_store_service
    )


@pytest.fixture
def ingestion_service(mock_services):

    return IngestionService(
        chunking_service=mock_services[0],
        embedding_service=mock_services[1],
        vector_store_service=mock_services[2]
    )


@pytest.fixture
def sample_pages():

    return [
        {
            "page_number": 1,
            "text": "Introduction to machine learning."
        },
        {
            "page_number": 2,
            "text": "Neural networks are used in deep learning."
        }
    ]


@pytest.fixture
def sample_chunks():

    return [
        {
            "chunk_id": "doc1_chunk_1",
            "document_id": "doc1",
            "chunk_index": 0,
            "text": "Introduction to machine learning.",
            "word_count": 5,
            "page_numbers": [1],
            "start_page": 1,
            "end_page": 1,
            "document_metadata": {}
        }
    ]


def test_ingest_document_success(
    ingestion_service,
    mock_services,
    sample_pages,
    sample_chunks
):

    chunking, embedding, vector_store = mock_services

    chunking.create_chunks.return_value = sample_chunks

    embedding.generate_embeddings.return_value = [
        [0.1, 0.2, 0.3]
    ]

    result = ingestion_service.ingest_document(
        pages=sample_pages,
        document_id="doc1"
    )

    assert result["status"] == "completed"
    assert result["total_chunks"] == 1
    assert result["total_embeddings"] == 1

    chunking.create_chunks.assert_called_once()
    embedding.generate_embeddings.assert_called_once()
    vector_store.add_documents.assert_called_once()


def test_ingest_document_without_pages(
    ingestion_service
):

    with pytest.raises(ValueError):

        ingestion_service.ingest_document(
            pages=[],
            document_id="doc1"
        )


def test_ingest_document_without_chunks(
    ingestion_service,
    mock_services,
    sample_pages
):

    mock_services[0].create_chunks.return_value = []

    with pytest.raises(ValueError):

        ingestion_service.ingest_document(
            pages=sample_pages,
            document_id="doc1"
        )


def test_ingest_document_passes_correct_text_to_embedding(
    ingestion_service,
    mock_services,
    sample_pages,
    sample_chunks
):

    chunking, embedding, vector_store = mock_services

    chunking.create_chunks.return_value = sample_chunks

    embedding.generate_embeddings.return_value = [
        [0.1, 0.2, 0.3]
    ]

    ingestion_service.ingest_document(
        pages=sample_pages,
        document_id="doc1"
    )

    embedding.generate_embeddings.assert_called_once_with(
        ["Introduction to machine learning."]
    )


def test_ingest_document_stores_generated_embeddings(
    ingestion_service,
    mock_services,
    sample_pages,
    sample_chunks
):

    chunking, embedding, vector_store = mock_services

    embeddings = [[0.1, 0.2, 0.3]]

    chunking.create_chunks.return_value = sample_chunks
    embedding.generate_embeddings.return_value = embeddings

    ingestion_service.ingest_document(
        pages=sample_pages,
        document_id="doc1"
    )

    vector_store.add_documents.assert_called_once_with(
        chunks=sample_chunks,
        embeddings=embeddings
    )