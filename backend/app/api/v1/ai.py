from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field

from app.services.llm_service import LLMService
from app.core.auth import AuthenticatedUser, get_current_user


router = APIRouter(
    prefix="/ai",
    tags=["AI"]
)


class GenerateRequest(BaseModel):
    prompt: str = Field(
        ...,
        min_length=1,
        description="The prompt to send to Gemini"
    )


class GenerateResponse(BaseModel):
    response: str


@router.post("/generate", response_model=GenerateResponse)
async def generate_response(
    request: GenerateRequest,
    current_user: AuthenticatedUser = Depends(get_current_user),
):

    try:
        llm = LLMService()

        response = llm.generate_response(request.prompt)

        return GenerateResponse(
            response=response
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
