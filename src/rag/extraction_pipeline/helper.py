from typing import Type
from pydantic import BaseModel

from extraction_pipeline.schemas.invoice import Invoice
from extraction_pipeline.schemas.contract import Contract


def detect_schema(filename: str) -> Type[BaseModel] | None:
    name = filename.lower()
    if "factura" in name or "facturi" in name:
        return Invoice
    if "contract" in name:
        return Contract
    return None
