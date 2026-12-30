from uuid import uuid4, UUID
from datetime import datetime

from fastapi import APIRouter, UploadFile, File, HTTPException, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from app.core.database import get_db
from app.repositories.document_repository import DocumentRepository
from app.services.document_service import DocumentService
from app.services.ingestion_service import IngestionService
from app.services.vector_store_service import VectorStoreService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    total_pages: int
    metadata: dict
    total_chunks: int
    ingestion_status: str


class DocumentListResponse(BaseModel):
    document_id: str
    filename: str
    title: str | None
    total_pages: int
    total_chunks: int
    ingestion_status: str
    created_at: datetime


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):

    if not file.filename or not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=415,
            detail="Only PDF files are supported."
        )

    if file.content_type != "application/pdf":
        raise HTTPException(
            status_code=415,
            detail="Invalid file content type. Please upload a PDF."
        )

    try:
        file_content = await file.read(MAX_FILE_SIZE + 1)

        if not file_content:
            raise HTTPException(
                status_code=400,
                detail="Uploaded file is empty."
            )

        if len(file_content) > MAX_FILE_SIZE:
            raise HTTPException(
                status_code=413,
                detail="File size exceeds the 10 MB limit."
            )

        # Step 1: Extract PDF content
        document_service = DocumentService()

        try:
            result = document_service.extract_text_from_bytes(
                file_content
            )
        except (ValueError, RuntimeError) as error:
            raise HTTPException(
                status_code=400,
                detail="Unable to read the uploaded PDF. Please upload a valid PDF."
            ) from error

        # Step 2: Generate a unique document ID
        document_id = uuid4()

        # Step 3: Save document information in PostgreSQL
        repository = DocumentRepository(db)

        repository.create_document(
            document_id=document_id,
            filename=file.filename,
            title=result["metadata"].get("title"),
            total_pages=result["total_pages"]
        )

        # Step 4: Process and store the document in ChromaDB
        try:
            ingestion_service = IngestionService()

            ingestion_result = ingestion_service.ingest_document(
                pages=result["pages"],
                document_id=str(document_id),
                document_metadata=result["metadata"]
            )

            # Step 5: Update document status
            repository.update_document_status(
                document_id=document_id,
                status="completed",
                total_chunks=ingestion_result["total_chunks"]
            )

        except Exception as error:
            repository.update_document_status(
                document_id=document_id,
                status="failed"
            )

            raise RuntimeError(
                "Unable to complete document ingestion."
            ) from error

        # Step 6: Return the response
        return DocumentResponse(
            document_id=str(document_id),
            filename=file.filename,
            total_pages=result["total_pages"],
            metadata=result["metadata"],
            total_chunks=ingestion_result["total_chunks"],
            ingestion_status="completed"
        )

    except HTTPException:
        raise

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=500,
            detail="Unable to process the uploaded PDF."
        )

    finally:
        await file.close()


# Retrieve all uploaded documents
@router.get("", response_model=list[DocumentListResponse])
def get_all_documents(
    db: Session = Depends(get_db)
):

    repository = DocumentRepository(db)

    documents = repository.get_all_documents()

    return [
        DocumentListResponse(
            document_id=str(document.id),
            filename=document.filename,
            title=document.title,
            total_pages=document.total_pages,
            total_chunks=document.total_chunks,
            ingestion_status=document.ingestion_status,
            created_at=document.created_at
        )
        for document in documents
    ]


# Retrieve a specific document
@router.get("/{document_id}", response_model=DocumentListResponse)
def get_document_by_id(
    document_id: str,
    db: Session = Depends(get_db)
):

    try:
        document_uuid = UUID(document_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID format."
        )

    repository = DocumentRepository(db)

    document = repository.get_document_by_id(document_uuid)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    return DocumentListResponse(
        document_id=str(document.id),
        filename=document.filename,
        title=document.title,
        total_pages=document.total_pages,
        total_chunks=document.total_chunks,
        ingestion_status=document.ingestion_status,
        created_at=document.created_at
    )


# Delete a document
@router.delete("/{document_id}")
def delete_document(
    document_id: str,
    db: Session = Depends(get_db)
):

    # Step 1: Validate document UUID
    try:
        document_uuid = UUID(document_id)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid document ID format."
        )

    repository = DocumentRepository(db)

    # Step 2: Check whether document exists
    document = repository.get_document_by_id(document_uuid)

    if document is None:
        raise HTTPException(
            status_code=404,
            detail="Document not found."
        )

    try:
        # Step 3: Mark document as deleting
        repository.update_document_status(
            document_id=document_uuid,
            status="deleting"
        )

        # Step 4: Delete associated vectors from ChromaDB
        vector_store = VectorStoreService()

        vector_store.delete_document(
            document_id=str(document_uuid)
        )

        # Step 5: Delete document record from PostgreSQL
        repository.delete_document(document_uuid)

        return {
            "message": "Document deleted successfully.",
            "document_id": str(document_uuid)
        }

    except Exception as error:
        db.rollback()

        raise HTTPException(
            status_code=500,
            detail="Unable to delete the document. Please try again."
        ) from error