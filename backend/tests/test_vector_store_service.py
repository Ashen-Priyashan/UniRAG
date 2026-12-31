import pytest

from app.services.vector_store_service import VectorStoreService


@pytest.fixture
def vector_store(tmp_path):

    return VectorStoreService(
        persist_directory=tmp_path / "test_chroma_db"
    )


@pytest.fixture
def sample_chunks():

    return [
        {
            "chunk_id": "doc1_chunk_1",
            "document_id": "doc1",
            "chunk_index": 0,
            "text": "Machine learning is a branch of artificial intelligence.",
            "word_count": 9,
            "page_numbers": [1],
            "start_page": 1,
            "end_page": 1,
            "document_metadata": {
                "title": "Machine Learning",
                "author": "John"
            }
        },
        {
            "chunk_id": "doc1_chunk_2",
            "document_id": "doc1",
            "chunk_index": 1,
            "text": "Neural networks are used in deep learning.",
            "word_count": 8,
            "page_numbers": [2],
            "start_page": 2,
            "end_page": 2,
            "document_metadata": {
                "title": "Machine Learning",
                "author": "John"
            }
        }
    ]


@pytest.fixture
def sample_embeddings():

    return [
        [0.1, 0.2, 0.3],
        [0.4, 0.5, 0.6]
    ]


def test_add_documents(
    vector_store,
    sample_chunks,
    sample_embeddings
):

    vector_store.add_documents(
        sample_chunks,
        sample_embeddings
    )

    assert vector_store.collection.count() == 2


def test_search_documents(
    vector_store,
    sample_chunks,
    sample_embeddings
):

    vector_store.add_documents(
        sample_chunks,
        sample_embeddings
    )

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=2
    )

    assert len(results) == 2
    assert results[0]["chunk_id"] == "doc1_chunk_1"


def test_search_documents_restricts_to_allowed_document_ids(
    vector_store,
    sample_chunks,
    sample_embeddings,
):
    vector_store.add_documents(sample_chunks, sample_embeddings)

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=5,
        allowed_document_ids=["doc1"],
    )
    empty_results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3],
        n_results=5,
        allowed_document_ids=[],
    )

    assert len(results) == 2
    assert all(item["metadata"]["document_id"] == "doc1" for item in results)
    assert empty_results == []


def test_get_document(
    vector_store,
    sample_chunks,
    sample_embeddings
):

    vector_store.add_documents(
        sample_chunks,
        sample_embeddings
    )

    results = vector_store.get_document("doc1")

    assert len(results) == 2
    assert results[0]["metadata"]["chunk_index"] == 0
    assert results[1]["metadata"]["chunk_index"] == 1


def test_delete_document(
    vector_store,
    sample_chunks,
    sample_embeddings
):

    vector_store.add_documents(
        sample_chunks,
        sample_embeddings
    )

    vector_store.delete_document("doc1")

    assert vector_store.collection.count() == 0


def test_add_documents_with_mismatched_embeddings(
    vector_store,
    sample_chunks
):

    with pytest.raises(ValueError):

        vector_store.add_documents(
            sample_chunks,
            [[0.1, 0.2, 0.3]]
        )


def test_search_empty_collection(vector_store):

    results = vector_store.search(
        query_embedding=[0.1, 0.2, 0.3]
    )

    assert results == []
