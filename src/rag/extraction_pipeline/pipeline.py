from pathlib import Path
from typing import Type
from pydantic import BaseModel
from extraction_pipeline.registry import load
from extraction_pipeline.chunker import split
from extraction_pipeline.llm import LLMExtractor
from extraction_pipeline.helper import detect_schema
from extraction_pipeline.storage import save_json, save_to_db
from extraction_pipeline.embedder import embed


class ExtractionPipeline:
    def __init__(self, output_dir: str | None = None, persist: bool = False) -> None:
        self.llm = LLMExtractor()
        self.output_dir = output_dir
        self.persist = persist

    def process(self, file: str, schema: Type[BaseModel] | None = None) -> list[dict]:
        if schema is None:
            schema = detect_schema(Path(file).name)
        if schema is None:
            raise ValueError(f"Cannot detect schema for '{Path(file).name}'. Pass schema explicitly.")

        # 1. Load
        docs = load(file)
        full_text = "\n".join(d.page_content for d in docs)

        # 2. Chunk
        chunks = split(docs, chunk_size=800, chunk_overlap=100)

        # 3. Extract
        data = self.llm.with_structured_output(chunks, schema)

        # 4. Embed each chunk
        for item in data:
            item["embedding"] = embed(item["chunk"])

        # 5. Save to DB
        if self.persist:
            save_to_db(file, full_text, data)

        # 6. Save to disk
        if self.output_dir:
            save_json(file, data, self.output_dir)

        return data
