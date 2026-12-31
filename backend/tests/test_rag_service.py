import pytest
from unittest.mock import Mock

from app.services.rag_service import RAGService


@pytest.fixture
def mock_services():

    retrieval_service = Mock()
    llm_service = Mock()

    return retrieval_service, llm_service


@pytest.fixture
def rag_service(mock_services):

    return RAGService(
        retrieval_service=mock_services[0],
        llm_service=mock_services[1]
    )


@pytest.fixture
def sample_chunks():

    return [
        {
            "chunk_id": "doc1_chunk_1",
            "text": "Hill climbing is a greedy local search algorithm.",
            "metadata": {
                "document_id": "doc1",
                "page_numbers": [8, 9]
            },
            "distance": 0.15
        },
        {
            "chunk_id": "doc1_chunk_2",
            "text": "Hill climbing can get stuck in local maxima and plateaus.",
            "metadata": {
                "document_id": "doc1",
                "page_numbers": [10]
            },
            "distance": 0.25
        }
    ]


def test_answer_question_success(
    rag_service,
    mock_services,
    sample_chunks
):

    retrieval, llm = mock_services

    retrieval.retrieve.return_value = sample_chunks

    llm.generate_response.return_value = (
        "Hill climbing is a greedy local search algorithm "
        "that can get stuck in local maxima and plateaus."
    )

    result = rag_service.answer_question(
        question="What are the weaknesses of Hill Climbing?"
    )

    assert "Hill climbing" in result["answer"]
    assert len(result["sources"]) == 2

    retrieval.retrieve.assert_called_once()

    llm.generate_response.assert_called_once()


def test_answer_question_empty_question(rag_service):

    with pytest.raises(ValueError):

        rag_service.answer_question(
            question=""
        )


def test_answer_question_no_relevant_chunks(
    rag_service,
    mock_services
):

    retrieval, llm = mock_services

    retrieval.retrieve.return_value = []

    result = rag_service.answer_question(
        question="Explain quantum computing."
    )

    assert result["sources"] == []

    assert "couldn't find relevant information" in result["answer"]

    llm.generate_response.assert_not_called()


def test_answer_question_passes_context_to_llm(
    rag_service,
    mock_services,
    sample_chunks
):

    retrieval, llm = mock_services

    retrieval.retrieve.return_value = sample_chunks

    llm.generate_response.return_value = "Hill climbing is a greedy algorithm."

    rag_service.answer_question(
        question="Explain Hill Climbing."
    )

    prompt = llm.generate_response.call_args[0][0]

    assert "Hill climbing is a greedy local search algorithm." in prompt
    assert "Explain Hill Climbing." in prompt
    assert "Lecture Context:" in prompt


def test_answer_question_returns_source_references(
    rag_service,
    mock_services,
    sample_chunks
):

    retrieval, llm = mock_services

    retrieval.retrieve.return_value = sample_chunks

    llm.generate_response.return_value = "Hill climbing is a greedy algorithm."

    result = rag_service.answer_question(
        question="Explain Hill Climbing."
    )

    assert result["sources"][0] == {
        "document_id": "doc1",
        "chunk_id": "doc1_chunk_1",
        "page_numbers": [8, 9]
    }


def test_answer_question_with_specific_document(
    rag_service,
    mock_services,
    sample_chunks
):

    retrieval, llm = mock_services

    retrieval.retrieve.return_value = sample_chunks

    llm.generate_response.return_value = "Answer."

    rag_service.answer_question(
        question="Explain Hill Climbing.",
        document_id="doc1",
        n_results=3
    )

    retrieval.retrieve.assert_called_once_with(
        query="Explain Hill Climbing.",
        n_results=3,
        document_id="doc1",
        allowed_document_ids=None,
    )
