from uuid import UUID, uuid4
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.document import Document


TEST_USER_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")
OTHER_USER_ID = UUID("bbbbbbbb-bbbb-4bbb-8bbb-bbbbbbbbbbbb")


@pytest.fixture
def client_and_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    sessions = sessionmaker(bind=engine, expire_on_commit=False)

    def override_get_db():
        with sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, sessions
    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(engine)
    engine.dispose()


def add_document(session_factory, user_id: UUID | None, filename: str) -> Document:
    document = Document(
        id=uuid4(),
        user_id=user_id,
        filename=filename,
        title=filename.removesuffix(".pdf"),
        total_pages=2,
        total_chunks=1,
        ingestion_status="completed",
    )
    with session_factory() as session:
        session.add(document)
        session.commit()
    return document


def test_document_list_and_detail_only_return_owned_documents(client_and_session):
    client, sessions = client_and_session
    own_document = add_document(sessions, TEST_USER_ID, "mine.pdf")
    other_document = add_document(sessions, OTHER_USER_ID, "other.pdf")
    legacy_document = add_document(sessions, None, "legacy.pdf")

    listing = client.get("/api/v1/documents")
    own_detail = client.get(f"/api/v1/documents/{own_document.id}")
    other_detail = client.get(f"/api/v1/documents/{other_document.id}")

    assert listing.status_code == 200
    assert [item["filename"] for item in listing.json()] == ["mine.pdf"]
    assert own_detail.status_code == 200
    assert own_detail.json()["document_id"] == str(own_document.id)
    assert other_detail.status_code == 404
    assert client.get(f"/api/v1/documents/{legacy_document.id}").status_code == 404


def test_user_cannot_delete_another_users_document(client_and_session):
    client, sessions = client_and_session
    other_document = add_document(sessions, OTHER_USER_ID, "other.pdf")

    response = client.delete(f"/api/v1/documents/{other_document.id}")

    assert response.status_code == 404
    with sessions() as session:
        assert session.get(Document, other_document.id) is not None


def test_user_can_delete_own_document(client_and_session):
    client, sessions = client_and_session
    own_document = add_document(sessions, TEST_USER_ID, "mine.pdf")

    with patch("app.api.v1.documents.VectorStoreService") as vector_store:
        response = client.delete(f"/api/v1/documents/{own_document.id}")

    assert response.status_code == 200
    vector_store.return_value.delete_document.assert_called_once_with(document_id=str(own_document.id))
    with sessions() as session:
        assert session.get(Document, own_document.id) is None



def test_document_download_url_requires_ownership_and_returns_short_lived_url(client_and_session):
    client, sessions = client_and_session
    own_document = add_document(sessions, TEST_USER_ID, "mine.pdf")
    with sessions() as session:
        stored = session.get(Document, own_document.id)
        stored.file_path = f"{TEST_USER_ID}/{own_document.id}.pdf"
        session.commit()

    with patch("app.api.v1.documents.StorageService.create_signed_url", return_value="https://storage.example/signed") as create_url:
        response = client.get(f"/api/v1/documents/{own_document.id}/download-url")

    assert response.status_code == 200
    assert response.json()["url"] == "https://storage.example/signed"
    assert create_url.call_args.args[0] == f"{TEST_USER_ID}/{own_document.id}.pdf"
    assert create_url.call_args.kwargs["expires_in"] == 300


def test_document_download_url_hides_other_users_documents(client_and_session):
    client, sessions = client_and_session
    other_document = add_document(sessions, OTHER_USER_ID, "other.pdf")

    with patch("app.api.v1.documents.StorageService.create_signed_url") as create_url:
        response = client.get(f"/api/v1/documents/{other_document.id}/download-url")

    assert response.status_code == 404
    create_url.assert_not_called()
