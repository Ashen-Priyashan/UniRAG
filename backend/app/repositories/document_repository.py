from uuid import UUID

from sqlalchemy.orm import Session

from app.models.document import Document


class DocumentRepository:

    def __init__(self, db: Session):
        self.db = db

    def create_document(
        self,
        document_id: UUID,
        user_id: UUID,
        filename: str,
        title: str | None,
        total_pages: int,
        file_path: str | None = None
    ) -> Document:

        document = Document(
            id=document_id,
            user_id=user_id,
            filename=filename,
            title=title,
            total_pages=total_pages,
            file_path=file_path,
            total_chunks=0,
            ingestion_status="pending"
        )

        self.db.add(document)
        self.db.commit()
        self.db.refresh(document)

        return document

    def update_document_status(
        self,
        document_id: UUID,
        status: str,
        total_chunks: int | None = None
    ) -> Document:

        document = self.db.get(Document, document_id)

        if document is None:
            raise ValueError("Document not found.")

        document.ingestion_status = status

        if total_chunks is not None:
            document.total_chunks = total_chunks

        self.db.commit()
        self.db.refresh(document)

        return document

    def get_all_documents(self, user_id: UUID) -> list[Document]:
        return (
            self.db.query(Document)
            .filter(Document.user_id == user_id)
            .order_by(Document.created_at.desc())
            .all()
        )

    def get_document_by_id(self, document_id: UUID, user_id: UUID) -> Document | None:
        return (
            self.db.query(Document)
            .filter(Document.id == document_id, Document.user_id == user_id)
            .first()
        )

    def delete_document(self, document_id: UUID, user_id: UUID) -> bool:

        document = self.get_document_by_id(document_id, user_id)

        if document is None:
            return False

        self.db.delete(document)
        self.db.commit()

        return True
