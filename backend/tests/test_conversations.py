from datetime import datetime, timezone
from uuid import UUID, uuid4
from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.core.database import Base, get_db
from app.main import app
from app.models.conversation import Conversation
from app.models.document import Document
from app.models.message import Message

TEST_USER_ID = UUID("aaaaaaaa-aaaa-4aaa-8aaa-aaaaaaaaaaaa")


@pytest.fixture
def client_and_session():
    engine = create_engine(
        "sqlite+pysqlite:///:memory:",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    testing_sessions = sessionmaker(bind=engine, expire_on_commit=False)

    def override_get_db():
        with testing_sessions() as session:
            yield session

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as client:
        yield client, testing_sessions
    app.dependency_overrides.pop(get_db, None)
    Base.metadata.drop_all(engine)
    engine.dispose()


def add_document(session_factory) -> Document:
    document = Document(
        id=uuid4(),
        user_id=TEST_USER_ID,
        filename="lecture.pdf",
        title="Lecture",
        total_pages=3,
        total_chunks=2,
        ingestion_status="completed",
    )
    with session_factory() as session:
        session.add(document)
        session.commit()
    return document


def create_conversation(client: TestClient, document_id: str | None = None) -> dict:
    response = client.post(
        "/api/v1/conversations",
        json={"title": "Revision", "document_id": document_id},
    )
    assert response.status_code == 201
    return response.json()


def test_create_general_conversation(client_and_session):
    client, _ = client_and_session
    response = client.post("/api/v1/conversations", json={"title": "General study"})

    assert response.status_code == 201
    assert response.json()["title"] == "General study"
    assert response.json()["document_id"] is None
    assert response.json()["conversation_id"]


def test_create_conversation_with_existing_document(client_and_session):
    client, session_factory = client_and_session
    document = add_document(session_factory)

    conversation = create_conversation(client, str(document.id))

    assert conversation["document_id"] == str(document.id)


def test_user_cannot_associate_another_users_document(client_and_session):
    client, session_factory = client_and_session
    document = Document(
        id=uuid4(),
        user_id=uuid4(),
        filename="private.pdf",
        title="Private lecture",
        total_pages=1,
        total_chunks=1,
        ingestion_status="completed",
    )
    with session_factory() as session:
        session.add(document)
        session.commit()

    response = client.post(
        "/api/v1/conversations",
        json={"title": "Should not see this", "document_id": str(document.id)},
    )

    assert response.status_code == 404


@pytest.mark.parametrize(
    ("document_id", "expected_status"),
    [("not-a-uuid", 400), (str(uuid4()), 404)],
)
def test_create_conversation_rejects_invalid_or_missing_document(
    client_and_session,
    document_id,
    expected_status,
):
    client, _ = client_and_session

    response = client.post(
        "/api/v1/conversations",
        json={"title": "Revision", "document_id": document_id},
    )

    assert response.status_code == expected_status


def test_list_and_get_conversations(client_and_session):
    client, _ = client_and_session
    first = create_conversation(client)
    second = create_conversation(client)

    listing = client.get("/api/v1/conversations")
    detail = client.get(f"/api/v1/conversations/{first['conversation_id']}")

    assert listing.status_code == 200
    assert {item["conversation_id"] for item in listing.json()} == {
        first["conversation_id"], second["conversation_id"]
    }
    assert detail.status_code == 200
    assert detail.json()["conversation_id"] == first["conversation_id"]


def test_user_cannot_retrieve_or_delete_another_users_conversation(client_and_session):
    client, session_factory = client_and_session
    conversation = Conversation(
        id=uuid4(),
        user_id=uuid4(),
        title="Private conversation",
    )
    with session_factory() as session:
        session.add(conversation)
        session.commit()

    detail = client.get(f"/api/v1/conversations/{conversation.id}")
    deletion = client.delete(f"/api/v1/conversations/{conversation.id}")

    assert detail.status_code == 404
    assert deletion.status_code == 404


@pytest.mark.parametrize("conversation_id, expected_status", [("bad-id", 400), (str(uuid4()), 404)])
def test_get_conversation_handles_invalid_and_missing_ids(
    client_and_session,
    conversation_id,
    expected_status,
):
    client, _ = client_and_session

    response = client.get(f"/api/v1/conversations/{conversation_id}")

    assert response.status_code == expected_status


def test_delete_conversation_cascades_messages(client_and_session):
    client, session_factory = client_and_session
    conversation = create_conversation(client)
    conversation_id = conversation["conversation_id"]
    conversation_uuid = UUID(conversation_id)
    with session_factory() as session:
        session.add(
            Message(
                id=uuid4(),
                conversation_id=conversation_uuid,
                role="user",
                content="Question",
            )
        )
        session.commit()

    response = client.delete(f"/api/v1/conversations/{conversation_id}")

    assert response.status_code == 200
    with session_factory() as session:
        assert session.get(Conversation, conversation_uuid) is None
        assert session.scalars(select(Message)).all() == []


def test_get_messages_returns_chronological_history(client_and_session):
    client, session_factory = client_and_session
    conversation = create_conversation(client)
    conversation_id = conversation["conversation_id"]
    conversation_uuid = UUID(conversation_id)
    older = datetime(2026, 1, 1, tzinfo=timezone.utc)
    newer = datetime(2026, 1, 2, tzinfo=timezone.utc)
    with session_factory() as session:
        session.add_all([
            Message(id=uuid4(), conversation_id=conversation_uuid, role="assistant", content="Answer", created_at=newer),
            Message(id=uuid4(), conversation_id=conversation_uuid, role="user", content="Question", created_at=older),
        ])
        session.commit()

    response = client.get(f"/api/v1/conversations/{conversation_id}/messages")

    assert response.status_code == 200
    assert [message["content"] for message in response.json()] == ["Question", "Answer"]


def test_send_message_persists_exchange_and_uses_conversation_document(client_and_session):
    client, session_factory = client_and_session
    document = add_document(session_factory)
    conversation = create_conversation(client, str(document.id))

    with patch("app.api.v1.conversations.RAGService") as rag_service:
        rag_service.return_value.answer_question.return_value = {
            "answer": "A grounded answer.",
            "sources": [
                {"document_id": str(document.id), "chunk_id": "chunk-1", "page_numbers": [2]}
            ],
        }
        response = client.post(
            f"/api/v1/conversations/{conversation['conversation_id']}/messages",
            json={"content": "  Explain this topic.  "},
        )

    assert response.status_code == 200
    payload = response.json()
    assert payload["user_message"]["content"] == "Explain this topic."
    assert payload["user_message"]["role"] == "user"
    assert payload["assistant_message"]["content"] == "A grounded answer."
    assert payload["assistant_message"]["role"] == "assistant"
    assert payload["sources"][0]["page_numbers"] == [2]
    rag_service.return_value.answer_question.assert_called_once_with(
        question="Explain this topic.",
        document_id=str(document.id),
        allowed_document_ids=None,
    )

    with session_factory() as session:
        saved = session.scalars(
            select(Message).where(Message.conversation_id == UUID(conversation["conversation_id"]))
        ).all()
        stored_conversation = session.get(Conversation, UUID(conversation["conversation_id"]))
    assert [message.role for message in saved] == ["user", "assistant"]
    assert stored_conversation.title == "Revision"


def test_send_message_without_document_uses_global_rag_scope(client_and_session):
    client, _ = client_and_session
    conversation = create_conversation(client)

    with patch("app.api.v1.conversations.RAGService") as rag_service:
        rag_service.return_value.answer_question.return_value = {"answer": "Answer", "sources": []}
        response = client.post(
            f"/api/v1/conversations/{conversation['conversation_id']}/messages",
            json={"content": "Question"},
        )

    assert response.status_code == 200
    rag_service.return_value.answer_question.assert_called_once_with(
        question="Question",
        document_id=None,
        allowed_document_ids=[],
    )


def test_send_message_rejects_empty_or_missing_conversation(client_and_session):
    client, _ = client_and_session
    conversation = create_conversation(client)

    empty_response = client.post(
        f"/api/v1/conversations/{conversation['conversation_id']}/messages",
        json={"content": "  "},
    )
    missing_response = client.post(
        f"/api/v1/conversations/{uuid4()}/messages",
        json={"content": "Question"},
    )

    assert empty_response.status_code == 422
    assert missing_response.status_code == 404


def test_rag_failure_keeps_user_message_without_assistant_message(client_and_session):
    client, session_factory = client_and_session
    conversation = create_conversation(client)

    with patch("app.api.v1.conversations.RAGService") as rag_service:
        rag_service.return_value.answer_question.side_effect = RuntimeError("Gemini unavailable")
        response = client.post(
            f"/api/v1/conversations/{conversation['conversation_id']}/messages",
            json={"content": "Question"},
        )

    assert response.status_code == 502
    with session_factory() as session:
        saved = session.scalars(
            select(Message).where(Message.conversation_id == UUID(conversation["conversation_id"]))
        ).all()
    assert [(message.role, message.content) for message in saved] == [("user", "Question")]
