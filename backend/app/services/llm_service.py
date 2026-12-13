from google import genai
from google.genai import errors

from app.core.config import settings


class LLMService:

    def __init__(self):
        if not settings.GEMINI_API_KEY:
            raise ValueError("Gemini API key is not configured.")

        self.client = genai.Client(
            api_key=settings.GEMINI_API_KEY
        )

        self.model = "gemini-3.8-flash"

    def generate_response(self, prompt: str) -> str:

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty.")

        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=prompt
            )

            if not response.text:
                raise RuntimeError("Gemini returned an empty response.")

            return response.text

        except errors.APIError as error:
            raise RuntimeError(
                f"Gemini API error: {error.message}"
            ) from error