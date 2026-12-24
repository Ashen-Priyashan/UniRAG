from fastapi import APIRouter, UploadFile, File, HTTPException
from pydantic import BaseModel

from app.services.document_service import DocumentService


router = APIRouter(
    prefix="/documents",
    tags=["Documents"]
)

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


class DocumentResponse(BaseModel):
    filename: str
    total_pages: int
    pages: list[dict]
    metadata: dict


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

        document_service = DocumentService()

        result = document_service.extract_text_from_bytes(file_content)

        return DocumentResponse(
         filename=file.filename,
         total_pages=result["total_pages"],
         pages=result["pages"],
         metadata=result["metadata"]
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