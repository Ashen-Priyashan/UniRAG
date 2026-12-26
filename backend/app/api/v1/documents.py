from uuid import uuid4

from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.services.document_service import DocumentService
from app.services.ingestion_service import IngestionService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class DocumentResponse(BaseModel):
    document_id: str
    filename: str
    total_pages: int
    pages: list[dict]
    metadata: dict
    total_chunks: int
    ingestion_status: str


@router.post("/upload", response_model=DocumentResponse)
async def upload_document(file: UploadFile = File(...)):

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

        result = document_service.extract_text_from_bytes(
            file_content
        )

        # Step 2: Generate a unique document ID
        document_id = str(uuid4())

        # Step 3: Process and store the document
        ingestion_service = IngestionService()

        ingestion_result = ingestion_service.ingest_document(
            pages=result["pages"],
            document_id=document_id,
            document_metadata=result["metadata"]
        )

        # Step 4: Return the response
        return DocumentResponse(
            document_id=document_id,
            filename=file.filename,
            total_pages=result["total_pages"],
            pages=result["pages"],
            metadata=result["metadata"],
            total_chunks=ingestion_result["total_chunks"],
            ingestion_status=ingestion_result["status"]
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
            status_code=400,
            detail="Unable to process the uploaded PDF."
        )

    finally:
        await file.close()