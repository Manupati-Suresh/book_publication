
from langchain.prompts import PromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain.chains import LLMChain
import os

from src.ai.schemas import AIRequest, AIResponse


class AIWriter:
    def __init__(self, model_name: str = "gemini-1.5-flash-latest", temperature: float = 0.7):
        api_key = os.getenv("GOOGLE_API_KEY")
        if not api_key:
            raise ValueError("GOOGLE_API_KEY environment variable not set.")
        self.llm = ChatGoogleGenerativeAI(model=model_name, temperature=temperature, google_api_key=api_key)
        self.prompt_template = PromptTemplate(
            input_variables=["text_input", "context"],
            template=(
                "You are an AI writer specializing in re-writing content for books. Your goal is to 'spin' the provided text, "
                "making it fresh, engaging, and unique while retaining its core meaning and factual accuracy. "
                "Consider the following context and instructions:\n\n"
                "Context: {context}\n\n"
                "Original Text:\n{text_input}\n\n"
                "Please provide the re-written text. Only provide the re-written text, no other conversational text."
            ),
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def spin_chapter(self, request: AIRequest) -> AIResponse:
        response = self.chain.invoke(
            {"text_input": request.text_input, "context": request.context}
        )
        return AIResponse(generated_text=response["text"].strip())
