import pytest

from app.services.chunking_service import ChunkingService


def test_create_chunks_success():

    service = ChunkingService(
        chunk_size=10,
        chunk_overlap=2
    )

    pages = [
        {
            "page_number": 1,
            "text": "one two three four five six seven eight nine ten"
        },
        {
            "page_number": 2,
            "text": "eleven twelve thirteen fourteen fifteen"
        }
    ]

    chunks = service.create_chunks(
        pages=pages,
        document_id="lecture_01"
    )

    assert len(chunks) == 2

    assert chunks[0]["word_count"] == 10
    assert chunks[1]["word_count"] == 7

    assert chunks[0]["document_id"] == "lecture_01"


def test_chunk_overlap():

    service = ChunkingService(
        chunk_size=10,
        chunk_overlap=2
    )

    pages = [
        {
            "page_number": 1,
            "text": "one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen"
        }
    ]

    chunks = service.create_chunks(
        pages=pages,
        document_id="lecture_01"
    )

    first_chunk_words = chunks[0]["text"].split()
    second_chunk_words = chunks[1]["text"].split()

    assert first_chunk_words[-2:] == second_chunk_words[:2]


def test_preserve_page_numbers():

    service = ChunkingService(
        chunk_size=5,
        chunk_overlap=1
    )

    pages = [
        {
            "page_number": 1,
            "text": "one two three four five"
        },
        {
            "page_number": 2,
            "text": "six seven eight nine ten"
        }
    ]

    chunks = service.create_chunks(
        pages=pages,
        document_id="lecture_01"
    )

    assert chunks[0]["page_numbers"] == [1]
    assert chunks[1]["page_numbers"] == [1, 2]
    assert chunks[2]["page_numbers"] == [2]


def test_empty_pages():

    service = ChunkingService()

    chunks = service.create_chunks(
        pages=[],
        document_id="lecture_01"
    )

    assert chunks == []


def test_invalid_chunk_configuration():

    with pytest.raises(ValueError):
        ChunkingService(
            chunk_size=100,
            chunk_overlap=100
        )