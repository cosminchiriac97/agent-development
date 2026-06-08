from sqlalchemy.orm import Session

from repositories import ChunkRepository
from models import DocumentChunk
from extraction_pipeline.embedder import embed

DEFAULT_THRESHOLD = 0.4


class RAGService:
    def __init__(self, db: Session) -> None:
        self.repo = ChunkRepository(db)

    def search(
        self,
        query: str,
        top_k: int = 5,
    ) -> list[tuple[DocumentChunk, float]]:
        return self.repo.similarity_search(embed(query), top_k=top_k)

    def get_context(
        self,
        query: str,
        top_k: int = 5,
        threshold: float = DEFAULT_THRESHOLD,
    ) -> str:
        results = self.search(query, top_k=top_k)
        relevant = [(chunk, score) for chunk, score in results if score >= threshold]
        if not relevant:
            return ""
        return "\n\n".join(
            f"[{chunk.document.filename}] {chunk.content}" for chunk, _ in relevant
        )
