from sqlalchemy import select
from sqlalchemy.orm import Session

from models.document import Document


class DocumentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    # WRITE

    def create(self, filename: str, content: str, metadata: dict = {}) -> Document:
        doc = Document(filename=filename, content=content, doc_metadata=metadata)
        self.db.add(doc)
        self.db.flush()
        return doc

    def delete(self, document_id: int) -> None:
        doc = self.get_by_id(document_id)
        if doc:
            self.db.delete(doc)

    # READ

    def get_by_id(self, document_id: int) -> Document | None:
        return self.db.get(Document, document_id)

    def get_by_filename(self, filename: str) -> Document | None:
        stmt = select(Document).where(Document.filename == filename)
        return self.db.execute(stmt).scalar_one_or_none()

    def get_all(self) -> list[Document]:
        stmt = select(Document).order_by(Document.created_at.desc())
        return list(self.db.execute(stmt).scalars())

    def exists(self, filename: str) -> bool:
        return self.get_by_filename(filename) is not None
