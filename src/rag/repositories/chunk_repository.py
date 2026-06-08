from sqlalchemy import select
from sqlalchemy.orm import joinedload, Session

from models.chunk import DocumentChunk


class ChunkRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # WRITE

    def create(
        self,
        document_id: int,
        content: str,
        chunk_index: int,
        embedding: list[float],
        chunk_metadata: dict = {},
    ) -> DocumentChunk:
        chunk = DocumentChunk(
            document_id=document_id,
            content=content,
            chunk_index=chunk_index,
            embedding=embedding,
            chunk_metadata=chunk_metadata,
        )
        self.db.add(chunk)
        self.db.flush()
        return chunk

    def create_batch(self, chunks: list[dict]) -> list[DocumentChunk]:
        objects = [DocumentChunk(**c) for c in chunks]
        self.db.add_all(objects)
        self.db.flush()
        return objects

    # READ

    def get_by_document(self, document_id: int) -> list[DocumentChunk]:
        stmt = (
            select(DocumentChunk)
            .where(DocumentChunk.document_id == document_id)
            .order_by(DocumentChunk.chunk_index)
        )
        return list(self.db.execute(stmt).scalars())

    def get_by_id(self, chunk_id: int) -> DocumentChunk | None:
        return self.db.get(DocumentChunk, chunk_id)

    # SEARCH

    def similarity_search(
        self,
        query_embedding: list[float],
        top_k: int = 5,
    ) -> list[tuple[DocumentChunk, float]]:
        similarity = (
            1 - DocumentChunk.embedding.cosine_distance(query_embedding)
        ).label("score")

        stmt = (
            select(DocumentChunk, similarity)
            .options(joinedload(DocumentChunk.document))
            .order_by(DocumentChunk.embedding.cosine_distance(query_embedding))
            .limit(top_k)
        )

        rows = self.db.execute(stmt).all()
        return [(chunk, float(score)) for chunk, score in rows]

    def search_with_threshold(
        self,
        query_embedding: list[float],
        min_score: float = 0.4,
        top_k: int = 5,
    ) -> list[tuple[DocumentChunk, float]]:
        results = self.similarity_search(query_embedding, top_k=top_k)
        return [(chunk, score) for chunk, score in results if score >= min_score]
