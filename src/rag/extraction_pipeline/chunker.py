from langchain_text_splitters import RecursiveCharacterTextSplitter


def split(docs: list, chunk_size: int = 1000, chunk_overlap: int = 200) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    full_text = "\n".join(d.page_content for d in docs)
    return splitter.split_text(full_text)
