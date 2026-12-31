import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch

from app.core.database import get_db
from app.main import app


@pytest.fixture(autouse=True)
def override_database_dependency():
    def override_get_db():
        yield MagicMock()

    app.dependency_overrides[get_db] = override_get_db
    yield
    app.dependency_overrides.pop(get_db, None)


client = TestClient(app)


@patch("app.api.v1.documents.StorageService.upload_document", return_value="test-user/test-document.pdf")
@patch("app.api.v1.documents.IngestionService")
@patch("app.api.v1.documents.DocumentService.extract_text_from_bytes")
def test_upload_pdf_success(mock_extract, mock_ingestion_service, mock_storage_upload):
    mock_extract.return_value = {
        "total_pages": 2,
        "pages": [
            {
                "page_number": 1,
                "text": "Introduction to Data Structures",
            },
            {
                "page_number": 2,
                "text": "Types of Data Structures",
            },
        ],
        "metadata": {
            "title": "Data Structures",
            "author": "Test Author",
            "subject": "Computer Science",
            "keywords": "DSA, Algorithms",
            "creator": "Microsoft Word",
            "producer": "PyMuPDF",
            "creation_date": None,
            "modification_date": None,
            "page_count": 2,
            "file_size_bytes": 1024,
        },
    }

    mock_ingest = mock_ingestion_service.return_value.ingest_document
    mock_ingest.return_value = {
        "document_id": "test-document-id",
        "total_chunks": 2,
        "total_embeddings": 2,
        "status": "completed",
    }

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.pdf",
                b"%PDF-1.4 sample PDF content",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200

    data = response.json()
    assert data["document_id"]
    assert data["filename"] == "sample.pdf"
    assert data["total_pages"] == 2
    assert "pages" not in data
    assert data["metadata"]["page_count"] == 2
    assert data["total_chunks"] == 2
    assert data["ingestion_status"] == "completed"

    mock_extract.assert_called_once()
    mock_ingest.assert_called_once()
    assert mock_ingest.call_args.kwargs["pages"] == mock_extract.return_value["pages"]
    mock_storage_upload.assert_called_once()
    assert mock_storage_upload.call_args.kwargs["content"] == b"%PDF-1.4 sample PDF content"


def test_upload_invalid_file_type():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "sample.txt",
                b"This is a text file",
                "text/plain",
            )
        },
    )

    assert response.status_code == 415


def test_upload_empty_file():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "empty.pdf",
                b"",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400


def test_upload_large_file():
    large_content = b"A" * (10 * 1024 * 1024 + 1)

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "large.pdf",
                large_content,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 413


def test_upload_invalid_pdf():
    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "invalid.pdf",
                b"This is not a valid PDF",
                "application/pdf",
            )
        },
    )

    assert response.status_code == 400