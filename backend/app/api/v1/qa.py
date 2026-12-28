from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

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
async def ask_question(request: QuestionRequest):

    try:
        rag_service = RAGService()

        result = rag_service.answer_question(
            question=request.question,
            document_id=request.document_id,
            n_results=request.n_results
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