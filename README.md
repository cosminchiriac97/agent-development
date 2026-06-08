# AI Agent – ReAct Loop with Tools

## Setup

```bash
pip install langchain-google-genai langchain-core pydantic jinja2 pyyaml \
            sentence-transformers psycopg2-binary sqlalchemy pgvector \
            langchain langchain-community pypdf docx2txt alembic google-generativeai
```

Set your API key:
```bash
set GOOGLE_API_KEY=your_key_here
```

## Project structure

```
agent-development/
└── src/
    ├── agent.py              # ReAct loop agent + tests
    ├── prompts/              # Jinja2 YAML prompt templates
    ├── tools/                # Tool definitions and registry
    └── rag/
        ├── Init.py           # Document ingestion entry point
        ├── RAGService.py     # Semantic search service
        ├── Sampels/          # Source documents (txt, csv)
        ├── Output/           # Extracted JSON (git-ignored)
        ├── alembic/          # DB migrations
        ├── alembic.ini
        ├── database/         # SQLAlchemy engine + docker-compose
        ├── models/           # ORM models (Document, DocumentChunk)
        ├── repositories/     # Data access layer
        └── extraction_pipeline/
            ├── pipeline.py   # Orchestrates load → chunk → embed → store
            ├── registry.py   # File loader registry
            ├── chunker.py    # Text splitter
            ├── embedder.py   # SentenceTransformer (384-dim multilingual)
            ├── llm.py        # Gemini structured-output extractor
            ├── storage.py    # save_to_db / save_json
            ├── helper.py     # Schema auto-detection by filename
            └── schemas/      # Pydantic schemas (Contract, Invoice)
```

## Database setup (PostgreSQL + pgvector)

Start the database with Docker:

```bash
cd src/rag/database
docker compose up -d
```

Run Alembic migrations to create tables and the HNSW index:

```bash
cd src/rag
python -m alembic upgrade head
```

## Ingest documents

`Init.py` reads every file from `src/rag/Sampels/`, runs it through the
`ExtractionPipeline` (load → chunk → LLM extraction → embed → save), and
writes results to both PostgreSQL and `src/rag/Output/`.

```bash
cd src/rag
python Init.py
```

Expected output:
```
Found 5 files in Sampels/

[PROC]  contract_consultanta.txt
  OK   saved to DB + Output/contract_consultanta.json
[PROC]  contract_servicii.txt
  OK   saved to DB + Output/contract_servicii.json
...
Done.
```

Re-running is idempotent — already-ingested documents are skipped.

## Run the agent

```bash
cd src
python agent.py
```

## Tests

| Test | What it does |
|------|-------------|
| `test_vat_calculation` | Asks the LLM to calculate VAT (19%) on a 500 lei electronics purchase using the `calculator` tool |
| `test_tax_deductions_search` | Asks the LLM to find tax deductions for a Romanian freelancer using the `web_search` tool |
| `test_appointment_reminder` | Asks the LLM to generate a reminder for an upcoming appointment using the `get_datetime` tool |
| `test_rag_search` | Runs 3 Romanian-language questions against the ingested documents using the `search_documents` tool and RAGService |

### RAG test questions

The `test_rag_search` test covers:

1. `"Ce clauze de confidențialitate avem?"` — retrieves confidentiality clauses from contracts
2. `"Care este totalul facturii FV-2024-001 fara TVA?"` — looks up invoice totals excluding VAT
3. `"Care sunt obligațiile prestatorului în contractul de consultanță CC-2024-008?"` — retrieves contractor obligations from a specific contract

The agent uses the `search_documents` tool which performs cosine-similarity search
(HNSW index, `paraphrase-multilingual-MiniLM-L12-v2` embeddings, top-5 chunks).

> **Note:** Run `Init.py` before `test_rag_search` — the test requires documents
> to be ingested in the database first.

To enable/disable individual tests, comment/uncomment their calls at the bottom of `agent.py`.
