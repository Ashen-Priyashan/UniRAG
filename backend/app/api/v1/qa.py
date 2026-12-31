from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from uuid import UUID

from app.core.auth import AuthenticatedUser, get_current_user
from app.core.database import get_db
from app.repositories.document_repository import DocumentRepository
from app.services.rag_service import RAGService


router = APIRouter(
    prefix="/qa",
    tags=["Question Answering"]
)


class QuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=1,
        description="The question about uploaded lecture materials"
    )

    document_id: str | None = Field(
        default=None,
        description="Optional document ID to search within a specific lecture"
    )

    n_results: int = Field(
        default=5,
        gt=0,
        description="Number of relevant chunks to retrieve"
    )


class SourceResponse(BaseModel):
    document_id: str
    chunk_id: str
    page_numbers: list[int]


class QuestionResponse(BaseModel):
    answer: str
    sources: list[SourceResponse]


@router.post("/ask", response_model=QuestionResponse)
async def ask_question(
    request: QuestionRequest,
    db: Session = Depends(get_db),
    current_user: AuthenticatedUser = Depends(get_current_user),
):

    repository = DocumentRepository(db)
    owned_documents = repository.get_all_documents(current_user.id)
    allowed_document_ids = [str(document.id) for document in owned_documents]

    if request.document_id:
        try:
            requested_document_id = UUID(request.document_id)
        except ValueError as error:
            raise HTTPException(status_code=400, detail="Invalid document ID format.") from error
        if repository.get_document_by_id(requested_document_id, current_user.id) is None:
            raise HTTPException(status_code=404, detail="Document not found.")

    try:
        rag_service = RAGService()

        result = rag_service.answer_question(
            question=request.question,
            document_id=request.document_id,
            n_results=request.n_results,
            allowed_document_ids=allowed_document_ids,
        )

        return QuestionResponse(
            answer=result["answer"],
            sources=result["sources"]
        )

    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        )

    except RuntimeError:
        raise HTTPException(
            status_code=502,
            detail="The AI service is currently unavailable."
        )
