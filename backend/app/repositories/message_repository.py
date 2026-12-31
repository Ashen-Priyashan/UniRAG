from uuid import UUID, uuid4

from sqlalchemy.orm import Session

from app.models.message import Message


class MessageRepository:
    def __init__(self, db: Session):
        self.db = db

    def create_message(
        self,
        conversation_id: UUID,
        role: str,
        content: str,
    ) -> Message:
        message = Message(
            id=uuid4(),
            conversation_id=conversation_id,
            role=role,
            content=content,
        )
        self.db.add(message)
        self.db.flush()
        return message

    def get_messages_by_conversation(self, conversation_id: UUID) -> list[Message]:
        return (
            self.db.query(Message)
            .filter(Message.conversation_id == conversation_id)
            .order_by(Message.created_at.asc(), Message.id.asc())
            .all()
        )

    def get_message_by_id(
        self,
        message_id: UUID,
        conversation_id: UUID,
    ) -> Message | None:
        return (
            self.db.query(Message)
            .filter(
                Message.id == message_id,
                Message.conversation_id == conversation_id,
            )
            .one_or_none()
        )
