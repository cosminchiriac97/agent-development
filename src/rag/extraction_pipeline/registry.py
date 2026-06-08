from pathlib import Path
from langchain_community.document_loaders import (
    PyPDFLoader, Docx2txtLoader, TextLoader, CSVLoader,
)

LOADER_REGISTRY = {
    "pdf":  lambda p: PyPDFLoader(p),
    "docx": lambda p: Docx2txtLoader(p),
    "txt":  lambda p: TextLoader(p, encoding="utf-8"),
    "csv":  lambda p: CSVLoader(p, encoding="utf-8"),
}

def load(path: str):
    """Load document with comprehensive error handling."""
    try:
        # Check if file exists
        file_path = Path(path)
        if not file_path.exists():
            raise FileNotFoundError(f"File not found: {path}")
        
        # Check if it's a file (not a directory)
        if not file_path.is_file():
            raise IsADirectoryError(f"Invalid path, not a file: {path}")
        
        # Get file extension
        ext = file_path.suffix.lstrip(".").lower()
        
        # Check if file type is supported
        if ext not in LOADER_REGISTRY:
            supported = ", ".join(LOADER_REGISTRY.keys())
            raise ValueError(f"Unsupported file type: .{ext}. Supported types: {supported}")
        
        # Load document
        loader = LOADER_REGISTRY[ext](str(file_path))
        documents = loader.load()
        
        if not documents:
            raise ValueError(f"Failed to extract documents from: {path}")
        
        return documents
    
    except UnicodeDecodeError as e:
        raise UnicodeDecodeError(
            e.encoding, e.object, e.start, e.end,
            f"Encoding error in file. Try UTF-8 or another encoding: {path}"
        )

