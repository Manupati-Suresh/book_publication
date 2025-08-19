
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
import os

from src.ai.schemas import AIRequest, AIResponse


class AIReviewer:
    def __init__(self, model_name: str = "gemini-1.5-flash-latest", temperature: float = 0.5):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set.")
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=temperature, google_api_key=api_key)
        self.prompt_template = PromptTemplate(
            input_variables=["text_input", "context"],
            template=(
                "You are an AI reviewer. Your task is to critically assess the provided text, focusing on grammar, spelling, "
                "cohesion, clarity, and adherence to the given context or instructions. Provide constructive feedback "
                "and suggest improvements. If the text is good, just say 'Good'."
                "Consider the following context and instructions:\n\n"
                "Context: {context}\n\n"
                "Text to Review:\n{text_input}\n\n"
                "Critique and Suggestions:"
            ),
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def review_text(self, request: AIRequest) -> AIResponse:
        response = self.chain.invoke(
            {"text_input": request.text_input, "context": request.context}
        )
        # Assuming the reviewer provides a critique and the original text is returned as generated_text
        return AIResponse(generated_text=request.text_input, critique=response["text"].strip())
