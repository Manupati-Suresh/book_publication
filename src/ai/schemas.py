
from pydantic import BaseModel, Field


class AIResponse(BaseModel):
    generated_text: str = Field(..., description="The AI generated or reviewed text.")
    critique: str = Field(default="", description="Critique or feedback on the generated text.")


class AIRequest(BaseModel):
    text_input: str = Field(..., description="The input text for the AI.")
    context: str = Field(default="", description="Additional context for the AI, e.g., tone, style.")
