import pytest
from unittest.mock import Mock

from app.services.retrieval_service import RetrievalService


@pytest.fixture
def mock_services():

    embedding_service = Mock()
    vector_store_service = Mock()

    return embedding_service, vector_store_service


@pytest.fixture
def retrieval_service(mock_services):

    return RetrievalService(
        embedding_service=mock_services[0],
        vector_store_service=mock_services[1]
    )


@pytest.fixture
def sample_results():

    return [
        {
            "chunk_id": "doc1_chunk_1",
            "text": "Hill climbing is a greedy local search algorithm.",
            "metadata": {
                "document_id": "doc1",
                "page_numbers": [8]
            },
            "distance": 0.15
        },
        {
            "chunk_id": "doc1_chunk_2",
            "text": "Simulated annealing accepts worse moves.",
            "metadata": {
                "document_id": "doc1",
                "page_numbers": [12]
            },
            "distance": 0.25
        }
    ]


def test_retrieve_success(
    retrieval_service,
    mock_services,
    sample_results
):

    embedding, vector_store = mock_services

    embedding.generate_query_embedding.return_value = [
        0.1, 0.2, 0.3
    ]

    vector_store.search.return_value = sample_results

    results = retrieval_service.retrieve(
        query="Explain hill climbing."
    )

    assert len(results) == 2
    assert results[0]["chunk_id"] == "doc1_chunk_1"

    embedding.generate_query_embedding.assert_called_once_with(
        "Explain hill climbing."
    )

    vector_store.search.assert_called_once_with(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=5,
        document_id=None,
        allowed_document_ids=None,
    )


def test_retrieve_empty_query(retrieval_service):

    with pytest.raises(ValueError):

        retrieval_service.retrieve(query="")


def test_retrieve_custom_result_count(
    retrieval_service,
    mock_services,
    sample_results
):

    embedding, vector_store = mock_services

    embedding.generate_query_embedding.return_value = [
        0.1, 0.2, 0.3
    ]

    vector_store.search.return_value = sample_results

    retrieval_service.retrieve(
        query="Explain simulated annealing.",
        n_results=3
    )

    assert vector_store.search.call_args.kwargs["n_results"] == 3


def test_retrieve_specific_document(
    retrieval_service,
    mock_services,
    sample_results
):

    embedding, vector_store = mock_services

    embedding.generate_query_embedding.return_value = [
        0.1, 0.2, 0.3
    ]

    vector_store.search.return_value = sample_results

    retrieval_service.retrieve(
        query="Explain local search.",
        document_id="doc1"
    )

    assert vector_store.search.call_args.kwargs["document_id"] == "doc1"


def test_retrieve_no_results(
    retrieval_service,
    mock_services
):

    embedding, vector_store = mock_services

    embedding.generate_query_embedding.return_value = [
        0.1, 0.2, 0.3
    ]

    vector_store.search.return_value = []

    results = retrieval_service.retrieve(
        query="Explain something."
    )

    assert results == []
