from typing import Type
from pydantic import BaseModel
from google import genai


class LLMExtractor:
    def __init__(self, model: str = "gemini-3.1-flash-lite") -> None:
        self.model = model
        self._client: genai.Client | None = None

    @property
    def client(self) -> genai.Client:
        if self._client is None:
            self._client = genai.Client()
        return self._client

    def with_structured_output(
        self,
        chunks: list[str],
        schema: Type[BaseModel],
    ) -> list[dict]:
        results = []
        for chunk in chunks:
            response = self.client.models.generate_content(
                model=self.model,
                contents=chunk,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": schema,
                },
            )
            results.append({
                "chunk": chunk,
                "metadata": response.parsed,
            })
        return results
