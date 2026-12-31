from uuid import UUID, uuid4

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.conversation import Conversation


class ConversationRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_conversation(
        self,
        title: str,
        user_id: UUID,
        document_id: UUID | None = None,
    ) -> Conversation:
        conversation = Conversation(
            id=uuid4(),
            title=title,
            user_id=user_id,
            document_id=document_id,
        )
        self.db.add(conversation)
        self.db.flush()
        return conversation

    def get_all_conversations(self, user_id: UUID) -> list[Conversation]:
        return (
            self.db.query(Conversation)
            .filter(Conversation.user_id == user_id)
            .order_by(Conversation.updated_at.desc(), Conversation.id.desc())
            .all()
        )

    def get_conversation_by_id(self, conversation_id: UUID, user_id: UUID) -> Conversation | None:
        return (
            self.db.query(Conversation)
            .filter(Conversation.id == conversation_id, Conversation.user_id == user_id)
            .first()
        )

    def update_conversation_title(self, conversation: Conversation, title: str) -> None:
        conversation.title = title
        conversation.updated_at = func.now()
        self.db.add(conversation)

    def update_conversation_timestamp(self, conversation: Conversation) -> None:
        conversation.updated_at = func.now()
        self.db.add(conversation)

    def delete_conversation(self, conversation: Conversation) -> None:
        self.db.delete(conversation)
