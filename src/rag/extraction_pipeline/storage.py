import json
from pathlib import Path
from database.database import transaction
from repositories import DocumentRepository, ChunkRepository


def save_json(file_path: str, records: list[dict], output_dir: str = "Output") -> None:
    out = Path(output_dir)
    out.mkdir(parents=True, exist_ok=True)
    filename = Path(file_path).stem + ".json"

    serializable = [
        {
            "chunk":    item["chunk"],
            "metadata": item["metadata"].model_dump() if item["metadata"] else None,
        }
        for item in records
    ]

    payload = serializable[0] if len(serializable) == 1 else serializable
    (out / filename).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )


def save_to_db(file_path: str, full_text: str, data: list[dict]) -> None:
    filename = Path(file_path).name

    with transaction() as db:
        doc_repo = DocumentRepository(db)

        if doc_repo.exists(filename):
            return

        doc = doc_repo.create(filename=filename, content=full_text)

        ChunkRepository(db).create_batch([
            {
                "document_id":    doc.id,
                "content":        item["chunk"],
                "chunk_index":    i,
                "embedding":      item["embedding"],
                "chunk_metadata": item["metadata"].model_dump() if item["metadata"] else {},
            }
            for i, item in enumerate(data)
        ])
