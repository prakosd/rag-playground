---
description: "Use when editing the dev container, pyproject.toml, or adding/removing Python or system dependencies. Covers shm size, Tesseract, Streamlit auto-start, port 8501, apt source fixes, and setup order."
applyTo: ".devcontainer/**, pyproject.toml"
---

# Dev Environment & Dependencies

Dev container is defined in `.devcontainer/devcontainer.json` (Python 3.14 + Chromium via Playwright + Tesseract OCR + Streamlit app forwarding).

## Constraints

- `--shm-size=2g` is required — Chromium crashes with Docker's default 64 MB `/dev/shm`.
- Tesseract `eng` + `msa` are pre-installed to match `PageConfig.ocr_languages` defaults.
- The yarn apt source is removed before `apt-get update` (expired GPG key in the base image).
- Setup order: `pip install -e '.[dev,all]' -e 'apps/streamlit[dev]' -e 'apps/backend[dev]'` → `playwright install --with-deps chromium` → `crawl4ai-setup`. The `all` extra pulls every library (`crawl`, `vector`, `bedrock`, `openai`, `rag`, `rerank`, `s3`); `dev` adds the test/lint tools; `apps/backend[dev]` installs the FastAPI service.
- `crawl4ai-setup` installs browsers for **both** Playwright (standard round) and Patchright (undetected retries). The `[crawl]` extra pins both to the **same minor** (`playwright`/`patchright` `>=1.64,<1.65`) so they resolve to one shared Chromium revision (1248) — one ~170MB download, not two. Bump both together (Patchright trails Playwright by one minor); never let them float to "latest" independently.
- Port `8501` is forwarded for the Streamlit app and should keep the `Streamlit rag-playground app` label.
- `postAttachCommand` starts Streamlit with `python -m streamlit run apps/streamlit/streamlit_app.py --server.address=0.0.0.0 --server.port=8501`; keep `0.0.0.0` so forwarded ports work from containers and Codespaces.
- `ANONYMIZED_TELEMETRY=False` is set in `containerEnv` to disable ChromaDB telemetry.
- `CRAWL4AI_NO_CLOUD_NOTICE=1` is set in `containerEnv` to silence crawl4ai's "Cloud is live" banner (the root `Dockerfile`/`Dockerfile.backend` set it too; `dev.py` sets it for subprocesses).

## Dependencies

The distribution is named `rag-playground`. The base install carries **no**
third-party dependencies (the `artifact_store` library is pure standard library);
every library is an opt-in extra in the root `pyproject.toml` so installs stay
lightweight and atomic:

- `crawl` → `crawl4ai`, `trafilatura`, `markdownify`, `beautifulsoup4`, `mdformat`,
  `mdformat-gfm`, `httpx`, `truststore`, `pydantic`, `pymupdf4llm`, `mammoth`
  (the crawler; `truststore` lets direct PDF/DOCX downloads trust the OS certificate store
  — like the browser — so they verify behind a corporate TLS-intercepting proxy; `mammoth`
  converts `.docx` and is pure Python, so it needs no system package).
- `vector` → `langchain-chroma`, `chromadb`, `langchain-text-splitters`, `langchain-core`,
  `pydantic` (chunking + vector store; `chromadb` is imported directly and pinned below its
  next major so an untested Rust-backend threading change can't slip in; local offline
  embeddings work with just this).
- `bedrock` → `langchain-aws` (Amazon Titan embeddings + Bedrock chat models; pulls `boto3`).
- `openai` → `langchain-openai` (OpenAI embeddings + chat models; pulls `openai`).
- `rag` → `langchain` (umbrella) + `langchain-core` + `pydantic` (`rag_engine`: retrieval +
  QA + conversational RAG; `init_chat_model` for provider switching).
- `rerank` → `sentence-transformers` (optional cross-encoder re-ranking for conversational
  RAG Step 5; pulls `torch`, so it is heavy — the "llm" and "off" re-rankers need it not).
- `s3` → `boto3` (`artifact_store_s3`: the S3 object-storage `StorageBackend`; opt-in so the pure
  `artifact_store` foundation stays dependency-free — only cloud deployments need it).
- `api` → `fastapi`, `uvicorn` (the `apps/backend` FastAPI service, an additive HTTP transport over
  the libraries; pair with the library extras it serves).
- `all` → `crawl` + `vector` + `bedrock` + `openai` + `rag` + `rerank` + `s3` (convenience meta-extra).

Streamlit app dependencies, including `streamlit`, live in `apps/streamlit/pyproject.toml`;
the app depends on `rag-playground[crawl,vector,bedrock,openai,rag,rerank]` so installing it pulls the
crawler, indexing backends, the RAG engine, and the local cross-encoder re-ranker. It also pulls `python-dotenv` and
`pydantic-settings` for the app's env-driven, non-secret settings layer
(`app_support.settings`, loaded `.env.defaults` → `.env` → environment), `PyYAML`
for the RAG model pricing/metadata catalog (`config/model_pricing.yaml`, read by
`app_support.model_pricing`), and `cryptography` (Fernet) to encrypt session-scoped crawl
auth credentials at rest (`app_support.auth`). A pure pip dependency, it installs automatically
with the app — no `devcontainer.json` change is needed (unlike a system package such as Tesseract).

The FastAPI backend (`apps/backend/pyproject.toml`, package `app-backend`) depends on
`rag-playground[rag,vector,bedrock,openai]` plus `fastapi`/`uvicorn`; it is an additive HTTP
layer over the libraries and is not required to run the Streamlit app. Production images are
defined by the root `Dockerfile` (frontend) and `Dockerfile.backend`, composed by
`docker-compose.yml` (see docs/CLOUD_DEPLOYMENT.md).

Cloud embedding credentials are read from the environment (`AWS_ACCESS_KEY_ID`,
`AWS_SECRET_ACCESS_KEY`, `AWS_REGION`, `OPENAI_API_KEY`). See `.env.example`. In
Codespaces/CI, set them as environment secrets/variables; never commit real values.
The offline default embedding model needs no credentials.

When adding or removing a Python or system dependency, also update `.devcontainer/devcontainer.json` to keep the image in sync.
