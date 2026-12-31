from datetime import datetime
from typing import Literal
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field, field_validator
from sqlalchemy.orm import Session

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.database import get_db
from app.repositories.conversation_repository import ConversationRepository
from app.repositories.document_repository import DocumentRepository
from app.repositories.message_repository import MessageRepository
from app.services.rag_service import RAGService


router = APIRouter(prefix="/conversations", tags=["Conversations"])


class ConversationCreateRequest(BaseModel):
    title: str = Field(default="New conversation", min_length=1, max_length=255)
    document_id: str | None = None

    @field_validator("title")
    @classmethod
    def normalize_title(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Conversation title cannot be empty.")
        return value


class ConversationResponse(BaseModel):
    conversation_id: str
    title: str
    document_id: str | None
    created_at: datetime
    updated_at: datetime


class MessageCreateRequest(BaseModel):
    content: str = Field(min_length=1, max_length=4000)

    @field_validator("content")
    @classmethod
    def normalize_content(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message content cannot be empty.")
        return value


class MessageResponse(BaseModel):
    message_id: str
    conversation_id: str
    role: Literal["user", "assistant"]
    content: str
    created_at: datetime


class SourceResponse(BaseModel):
    document_id: str
    chunk_id: str
    page_numbers: list[int]


class MessageExchangeResponse(BaseModel):
    conversation_id: str
    user_message: MessageResponse
    assistant_message: MessageResponse
    sources: list[SourceResponse]


def conversation_response(conversation) -> ConversationResponse:
    return ConversationResponse(
        conversation_id=str(conversation.id),
        title=conversation.title,
        document_id=str(conversation.document_id) if conversation.document_id else None,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
    )


def message_response(message) -> MessageResponse:
    return MessageResponse(
        message_id=str(message.id),
        conversation_id=str(message.conversation_id),
        role=message.role,
        content=message.content,
        created_at=message.created_at,
    )


def parse_uuid(value: str, label: str) -> UUID:
    try:
        return UUID(value)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=f"Invalid {label} format.") from error


@router.post("", response_model=ConversationResponse, status_code=201)
def create_conversation(
    request: ConversationCreateRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    document_id = None
    if request.document_id:
        document_id = parse_uuid(request.document_id, "document ID")
        if DocumentRepository(db).get_document_by_id(document_id, current_user.id) is None:
            raise HTTPException(status_code=404, detail="Document not found.")

    repository = ConversationRepository(db)
    conversation = repository.create_conversation(
        request.title,
        user_id=current_user.id,
        document_id=document_id,
    )
    db.commit()
    return conversation_response(conversation)


@router.get("", response_model=list[ConversationResponse])
def get_all_conversations(
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    conversations = ConversationRepository(db).get_all_conversations(current_user.id)
    return [conversation_response(item) for item in conversations]


@router.get("/{conversation_id}", response_model=ConversationResponse)
def get_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    parsed_id = parse_uuid(conversation_id, "conversation ID")
    conversation = ConversationRepository(db).get_conversation_by_id(parsed_id, current_user.id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")
    return conversation_response(conversation)


@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    parsed_id = parse_uuid(conversation_id, "conversation ID")
    repository = ConversationRepository(db)
    conversation = repository.get_conversation_by_id(parsed_id, current_user.id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    repository.delete_conversation(conversation)
    db.commit()
    return {"message": "Conversation deleted successfully.", "conversation_id": conversation_id}


@router.get("/{conversation_id}/messages", response_model=list[MessageResponse])
def get_conversation_messages(
    conversation_id: str,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    parsed_id = parse_uuid(conversation_id, "conversation ID")
    conversations = ConversationRepository(db)
    if conversations.get_conversation_by_id(parsed_id, current_user.id) is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    messages = MessageRepository(db).get_messages_by_conversation(parsed_id)
    return [message_response(item) for item in messages]


@router.post(
    "/{conversation_id}/messages",
    response_model=MessageExchangeResponse,
)
def send_conversation_message(
    conversation_id: str,
    request: MessageCreateRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):
    parsed_id = parse_uuid(conversation_id, "conversation ID")
    conversation_repository = ConversationRepository(db)
    conversation = conversation_repository.get_conversation_by_id(parsed_id, current_user.id)
    if conversation is None:
        raise HTTPException(status_code=404, detail="Conversation not found.")

    message_repository = MessageRepository(db)
    user_message = message_repository.create_message(
        conversation_id=parsed_id,
        role="user",
        content=request.content,
    )
    if conversation.title == "New conversation":
        conversation_repository.update_conversation_title(
            conversation,
            request.content[:255],
        )
    else:
        conversation_repository.update_conversation_timestamp(conversation)

    # Persist the user message before calling Gemini; no DB transaction stays open during RAG.
    db.commit()
    db.refresh(user_message)

    try:
        result = RAGService().answer_question(
            question=request.content,
            document_id=str(conversation.document_id) if conversation.document_id else None,
            allowed_document_ids=(
                None
                if conversation.document_id
                else [str(item.id) for item in DocumentRepository(db).get_all_documents(current_user.id)]
            ),
        )
    except (ValueError, RuntimeError) as error:
        raise HTTPException(
            status_code=502,
            detail="The AI service is currently unavailable.",
        ) from error

    try:
        assistant_message = message_repository.create_message(
            conversation_id=parsed_id,
            role="assistant",
            content=result["answer"],
        )
        conversation_repository.update_conversation_timestamp(conversation)
        db.commit()
        db.refresh(assistant_message)
    except Exception as error:
        db.rollback()
        raise HTTPException(
            status_code=500,
            detail="Unable to save the assistant response.",
        ) from error

    return MessageExchangeResponse(
        conversation_id=str(conversation.id),
        user_message=message_response(user_message),
        assistant_message=message_response(assistant_message),
        sources=result["sources"],
    )
