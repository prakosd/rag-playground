# rag-playground

[![Open in GitHub Codespaces](https://github.com/codespaces/badge.svg)](https://codespaces.new/prakosd/rag-playground)
[![Open in Streamlit](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://rag-playground-prakosd.streamlit.app/)

> **Live demo:** a hosted instance runs on Streamlit Community Cloud at **<https://rag-playground-prakosd.streamlit.app/>** — crawl a small site, build a searchable index, then ask it questions right in the browser. New here? The [five steps in plain words](#the-five-steps-in-plain-words) below explain what that means.

> **Case study & how it was built:** this project doubles as a hands-on showcase of **agentic, AI-assisted engineering** — most of the code was written by GitHub Copilot while I owned the architecture, the written instructions, the reviews, and the tests. See the **[case study](docs/CASE_STUDY.md)** for the real-world problem it solves and the results, and **[how it was built](docs/HOW_IT_WAS_BUILT.md)** for the agentic method (including vibe-vs-agentic coding).

A practical RAG playground that bundles five independent Python libraries plus a browser-based Streamlit app. **Step 1** crawls websites into clean Markdown (wrapping [Crawl4AI](https://github.com/unclecode/crawl4ai) with a synchronous Python API) and **Step 2** builds a searchable vector index from those outputs. **Steps 3–5** add semantic search, single-turn RAG Q&A, and conversational (history-aware) RAG over those indexes. Steps 1–3 run fully offline; Steps 4–5 generate answers with a cloud LLM (configure a model and its credentials).

**Naming:** the pip **distribution** is `rag-playground`. The **import packages** are unchanged — `import crawl4md`, `import vector_indexer`, `import rag_engine`, `import artifact_store`, `import log4py` (and `app_support` for the app). Installing `rag-playground` does not create an `import rag_playground`; you import the individual libraries you need.

## The five steps in plain words

Think of this as building your own **open-book research assistant**: you give it the pages, it reads and organizes them, and then it answers your questions *using only those pages* — and shows you exactly where each answer came from. Each step builds on the one before it, so you can follow them like a short course:

| Step | What it does | Everyday analogy |
|---|---|---|
| **1 · Crawl** | Visits a website and saves its pages as clean text (Markdown) | Photocopying the pages of a book you care about |
| **2 · Index** | Turns those pages into a searchable "memory" (a vector index) | Writing an index card for every paragraph so you can find it fast |
| **3 · Semantic search** | Finds the passages closest to your question — by *meaning*, not just keywords | Asking a librarian "where does it talk about X?" |
| **4 · Grounded Q&A** | Writes one answer built *only* from those passages, with citations | An open-book exam: answer in your own words, cite the page |
| **5 · Conversational RAG** | Like Step 4, but it remembers the chat so you can ask follow-ups | A back-and-forth with that same assistant |

> **RAG** stands for *Retrieval-Augmented Generation*. In plain terms: the model first **retrieves** the most relevant pages you crawled, then **generates** an answer from them — so answers stay grounded in your own sources instead of guessed. **Steps 1–3** (crawl, index, semantic search) run fully **offline**; **Steps 4–5** generate answers, so they need a cloud LLM with its API key configured.

## How it works (at a glance)

Crawl a website into clean Markdown, turn it into a searchable vector index, then ask questions and get **grounded, cited answers**. Steps 1–3 run fully offline; Steps 4–5 generate answers with a cloud LLM.

```mermaid
flowchart LR
  Web["Websites<br/>HTML · PDF · Word"] --> S1["① Crawl<br/>clean Markdown"]
  S1 --> S2["② Index<br/>vector store"]
  S2 --> S3["③ Semantic search"]
  S2 --> S4["④ Grounded Q&A"]
  S2 --> S5["⑤ Conversational RAG"]
  S3 --> Passages["Matching passages"]
  S4 --> Ans["Cited answer"]
  S5 --> Ans
```

Want to zoom in? The [architecture guide](docs/ARCHITECTURE.md) goes from this helicopter view down to each library and [how they talk to each other](docs/ARCHITECTURE.md#how-the-libraries-talk-during-a-question).

## What's inside

| Package | Role |
|---|---|
| [`crawl4md`](src/crawl4md/README.md) | Core crawling library — crawl, extract, sort, write Markdown |
| [`log4py`](src/log4py/README.md) | Logging base layer — zero-dependency `get_logger`/`configure_logging` (pure stdlib) |
| [`artifact_store`](src/artifact_store/README.md) | Shared helpers every library reuses — consistent file/folder naming, safe path handling, zip archive create/extract, and finding past crawl results (pure standard library, no extra installs) |
| [`vector_indexer`](src/vector_indexer/README.md) | UI-independent chunking + embedding + vector store (LangChain embeddings + langchain-chroma) |
| [`rag_engine`](src/rag_engine/README.md) | UI-independent retrieval + RAG — semantic search, QA, and conversational answers (LangChain chat models; answer generation needs a cloud LLM) |
| [`apps/streamlit`](apps/streamlit/README.md) | Browser UI adapter for non-technical users (Steps 1–5 implemented) |

The libraries are UI-independent and kept that way by boundary tests: they do the real work — crawling, indexing, searching, answering — and know nothing about any web UI. The Streamlit app is just **one example front-end**: a thin *adapter* that calls the libraries and renders what they return. You could replace it with a React app, a CLI, or an API server without touching the libraries ("reference adapter" simply means it is the reference example of how to drive them — see [Building another UI](docs/BUILDING_ANOTHER_UI.md)).

## Features

- **Synchronous API** — no `async`/`await`; call it from any Python program
- **PDF support** — detects and extracts PDF URLs via pymupdf4llm; scanned PDFs via OCR (requires [Tesseract](https://github.com/tesseract-ocr/tesseract))
- **Word (.docx) support** — detects and extracts `.docx` URLs via mammoth, converting them to Markdown alongside crawled pages (legacy `.doc` is not supported)
- **Smart content extraction** — trafilatura with markdownify fallback, plus supplementary recovery for FAQs, accordions, and product metadata
- **WAF / bot-detection handling** — two-stage detection with automatic retry rounds and cooldown (round 1 uses the standard stealth browser; retries escalate to Crawl4AI's undetected browser), plus opt-in direct-first proxy rotation on retry rounds, logged to `logs/network_usage.csv` for cost tracking (see [Configuration](docs/CONFIGURATION.md))
- **Size-limited, sorted output** — pages are never split across files; final files are sorted by URL path
- **Scan-only mode** — a toggle that maps a site's *structure* without saving any content: it discovers pages and links to build the interactive 3D view, so you can size a site and decide which URLs to exclude before a full crawl. Much lighter on CPU, memory, and storage (nothing is written to disk), though it still visits each page to find its links. Off by default (see [Configuration](docs/CONFIGURATION.md))
- **Real-time progress** — browser charts in Streamlit, plain-text ETA in terminal
- **Stop-safe output** — stopping a crawl still writes final output for completed pages
- **Vector indexing (Step 2)** — index `.md` / `.txt` / `.zip` outputs into a langchain-chroma (ChromaDB) vector store with configurable chunking and embedding backends (Amazon Titan, OpenAI, or an offline default); crawl run metadata is dropped and each chunk keeps its page title/URL as metadata for source citation
- **RAG Q&A (Steps 3–4)** — semantic search plus a Basic RAG Q&A page that retrieves knowledge, builds an editable, grounded prompt, and streams a language-model answer with token/latency stats
- **Conversational RAG (Step 5)** — history-aware chat that decomposes each question, retrieves and re-ranks across the sub-questions, then **streams** a grounded answer with validated follow-ups (both in the app's language) while keeping in-session memory; an optional prompt-injection prevention toggle spotlights + sanitizes retrieved text against a poisoned source, per-stage prompt templates are editable, and a token-usage panel tracks cost
- **Start from sample data** — a one-click **Sample data** panel imports a ready-made crawl or vector index from `data/fixtures/`, so you can skip Steps 1–2 (crawling and indexing) and jump straight to semantic search and RAG
- **LangChain backends** — embeddings, vector store, and chat models are wrapped with LangChain, so you can swap providers (Amazon Titan/Bedrock, OpenAI) without changing the libraries

## Set up local development

These steps install **all five libraries** (`log4py`, `artifact_store`, `crawl4md`, `vector_indexer`, `rag_engine`) and the **Streamlit app** so you can work on everything.

### Quick setup (one command)

After cloning and installing the [Tesseract prerequisite](#1-prerequisites), let the bundled task runner create the virtual environment and install everything:

```bash
python dev.py install   # create .venv and install all libraries + the app + browser
python dev.py run       # launch the Streamlit app at http://localhost:8501
```

`dev.py` uses only the standard library, so it runs before any dependency exists. Prefer to do it by hand (or on Windows)? Follow the numbered steps below.

### 1. Prerequisites

- **Python 3.11+** (3.14 recommended).
- **Python 3.15 note:** current `crawl4ai` dependency chain (`fastuuid`/PyO3) does not yet build on
  3.15, so use 3.14 for now.
- **Tesseract OCR** — only needed to read scanned/image PDFs while crawling:
  - macOS: `brew install tesseract tesseract-lang`
  - Debian/Ubuntu: `sudo apt-get install -y tesseract-ocr tesseract-ocr-eng tesseract-ocr-msa`
  - Windows: see the [Tesseract project](https://github.com/tesseract-ocr/tesseract).

### 2. Clone and create a virtual environment

```bash
git clone https://github.com/prakosd/rag-playground.git
cd rag-playground
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install --upgrade pip
```

### 3. Install everything (editable)

```bash
pip install -e ".[dev,all]" -e "apps/streamlit[dev]"
```

- `[dev]` adds the test/lint tools (pytest, ruff); `[all]` pulls every library extra — see [Optional extras](docs/INSTALLATION.md#optional-extras) for the full matrix.
- The app package depends on `rag-playground[crawl,vector,bedrock,openai,rag,rerank]`, so installing it alongside the root package wires the libraries together.

### 4. Finish the crawler setup

The crawler drives a real browser, so run this once after the pip step:

```bash
playwright install --with-deps chromium
crawl4ai-setup
```

### 5. Run the Streamlit app

```bash
python dev.py run
```

Open `http://localhost:8501`. Step 1 crawls a site; Step 2 turns the results into a vector index; Steps 3–5 run semantic search, RAG Q&A, and conversational RAG over it. Outputs are saved under `outputs/streamlit_sessions/`.

> `python dev.py run` launches from the repo root (so sessions stay under `outputs/`) and forwards `apps/streamlit/.streamlit/config.toml` — including the UI **theme** — to Streamlit. A bare `python -m streamlit run apps/streamlit/streamlit_app.py` from the root skips that forwarding. Toggle or disable the theme via the `[theme] base` line in that config file.

### 6. Run the tests

```bash
pytest                      # core library tests (root)
pytest apps/streamlit/tests # Streamlit app tests
ruff check .                # lint
```

**Prefer not to install anything?** Open the repo in GitHub Codespaces (badge above) or VS Code Dev Containers — the container installs all of the above and auto-starts the app at `http://localhost:8501`. See [docs/INSTALLATION.md](docs/INSTALLATION.md).

## Start from sample data (skip crawling)

New to the app, or want to explore the RAG steps without spending the time and cost of a crawl and index? Import a bundled sample instead:

1. Run the app and open the **Output Files → Sample data** panel.
2. Expand **Crawl results** or **Vector indexes** and click a sample (e.g. `vector_01_slate.zip • 20 MB`).
3. It imports into your session as a normal `crawl_*` / `vector_*` folder. A **Vector indexes** sample is a ready-made index — jump straight to **Step 3 (Semantic search)**; a **Crawl results** sample lets you run **Step 2 (indexing)** without crawling.

The samples live in [`data/fixtures/`](data/fixtures). Importing works offline, but *querying* an imported index re-embeds your question with the embedding model recorded in its manifest — the bundled index uses Amazon Titan on Bedrock, so semantic search over it needs those credentials (see [Configuration](docs/CONFIGURATION.md)).

## Using the app — the five steps

The browser app walks left-to-right through the [pipeline above](#how-it-works-at-a-glance). It works the same whether you run it **locally** (`http://localhost:8501` after [setup](#set-up-local-development)) or open the **[live demo](https://rag-playground-prakosd.streamlit.app/)**. Steps 1–3 (crawl, index, semantic search) work with no setup; Steps 4–5 generate answers with a cloud LLM.

1. **① Crawl** — paste one or more site URLs, set depth/limit, and start. The app streams progress and writes clean Markdown under `outputs/`.
2. **② Index** — pick crawl results (or [sample data](#start-from-sample-data-skip-crawling)) and build a vector index, choosing an embedding model (offline default, Amazon Titan, or OpenAI).
3. **③ Semantic search** — type a query and see the top-matching passages with scores and sources.
4. **④ Basic RAG Q&A** — retrieve + assemble an editable, grounded prompt, then stream a cited answer with token/latency stats.
5. **⑤ Conversational RAG** — history-aware chat that decomposes the question, retrieves and re-ranks across sub-questions, then streams a grounded answer with suggested follow-ups.

New here? Start with **[sample data](#start-from-sample-data-skip-crawling)** to skip Steps 1–2, or follow the deeper [architecture walkthrough](docs/ARCHITECTURE.md).

## Use the libraries without Streamlit

The libraries are UI-independent — install only the component you need and drive it from your own frontend (React, Vue, PHP, a CLI, an API server, …). Each library returns plain Python result objects and emits structured progress / warning / error **events** (stable codes + data, with no UI strings baked in), so any UI can render them in its own language. See [docs/BUILDING_ANOTHER_UI.md](docs/BUILDING_ANOTHER_UI.md).

### Atomic installs — pull only what you use

The base install has **zero third-party dependencies** (`artifact_store` is pure standard library). Everything else is an opt-in extra, so you never download the crawler's browser stack just to build a vector index:

| You want… | Install (from a clone) | Pulls Crawl4AI + browser? |
|---|---|---|
| Shared helpers (`artifact_store`) only | `pip install -e .` | No |
| Crawl websites → Markdown (`crawl4md`) | `pip install -e ".[crawl]"` | Yes |
| Vector index, offline embeddings (`vector_indexer`, langchain-chroma) | `pip install -e ".[vector]"` | **No** |
| Vector index + Amazon Titan embeddings (langchain-aws) | `pip install -e ".[vector,bedrock]"` | No |
| Vector index + OpenAI embeddings (langchain-openai) | `pip install -e ".[vector,openai]"` | No |
| RAG Q&A / chat (`rag_engine`; cloud LLM for answers) | `pip install -e ".[vector,rag]"` | No |
| + Step 5 local cross-encoder re-ranker (`sentence-transformers`) | `pip install -e ".[vector,rag,rerank]"` | No |
| Everything | `pip install -e ".[all]"` | Yes |

The `bedrock` and `openai` extras serve both embeddings **and** cloud chat models (via `langchain-aws` / `langchain-openai`); add them alongside `[vector,rag]` to generate answers in Steps 4–5. See [Optional extras](docs/INSTALLATION.md#optional-extras) for the complete matrix (including `s3` and `dev`).

Not yet on PyPI — install from a local clone (above) or straight from GitHub, e.g.:

```bash
pip install "rag-playground[vector] @ git+https://github.com/prakosd/rag-playground.git"
```

Import the library names, not the distribution name — e.g. after installing `[vector]` you `from vector_indexer import VectorIndexer`.

### How the packages depend on each other

```mermaid
graph TD
    crawl4md --> artifact_store
    vector_indexer --> artifact_store
    rag_engine --> vector_indexer
    rag_engine --> artifact_store
```

`artifact_store` is the shared, pure-stdlib foundation. **`crawl4md`, `vector_indexer`, and `rag_engine` all require it** (it always ships in the base install). `crawl4md` and `vector_indexer` never depend on each other — so you can install one without the other — while `rag_engine` builds on `vector_indexer` to read the indexes it queries. There is no separate `pip install artifact_store`; it comes with the `rag-playground` distribution automatically.

### Library quick start

```python
from crawl4md import SiteCrawler, CrawlerConfig, PageConfig

config = CrawlerConfig(urls=["https://example.com"], limit=20, max_depth=2)
crawler = SiteCrawler(config, PageConfig())
results = crawler.crawl()
crawler.print_summary(results)  # timestamped folder; primary: final/content_*.md
```

For step-by-step control, use `ContentExtractor`, `ContentSorter`, and `FileWriter` individually (see [src/crawl4md/README.md](src/crawl4md/README.md)). To index the results, see [src/vector_indexer/README.md](src/vector_indexer/README.md).

## Documentation

| Topic | Doc |
|---|---|
| Project story & case study | [docs/CASE_STUDY.md](docs/CASE_STUDY.md) |
| How it was built (agentic AI) | [docs/HOW_IT_WAS_BUILT.md](docs/HOW_IT_WAS_BUILT.md) |
| Install & environments | [docs/INSTALLATION.md](docs/INSTALLATION.md) |
| Configuration & output reference | [docs/CONFIGURATION.md](docs/CONFIGURATION.md) |
| Architecture & data flow | [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) |
| Cloud deployment & readiness | [docs/CLOUD_DEPLOYMENT.md](docs/CLOUD_DEPLOYMENT.md) |
| AWS deployment (hands-on runbook) | [docs/AWS_DEPLOYMENT.md](docs/AWS_DEPLOYMENT.md) |
| Bedrock IAM policy (least privilege) | [docs/BEDROCK_IAM_POLICY.md](docs/BEDROCK_IAM_POLICY.md) |
| CI/CD with GitHub Actions | [docs/CICD_GITHUB_ACTIONS.md](docs/CICD_GITHUB_ACTIONS.md) |
| Development (tests, lint, conventions) | [docs/DEVELOPMENT.md](docs/DEVELOPMENT.md) |
| Code review (architecture · security · performance) | [docs/CODE_REVIEW.md](docs/CODE_REVIEW.md) |
| Security posture & audit | [docs/SECURITY.md](docs/SECURITY.md) |
| Health check & uptime monitoring | [docs/HEALTH_CHECK.md](docs/HEALTH_CHECK.md) |
| Building another UI over the libraries | [docs/BUILDING_ANOTHER_UI.md](docs/BUILDING_ANOTHER_UI.md) |
| Core crawler | [src/crawl4md/README.md](src/crawl4md/README.md) |
| Shared foundation | [src/artifact_store/README.md](src/artifact_store/README.md) |
| S3 storage backend | [src/artifact_store_s3/README.md](src/artifact_store_s3/README.md) |
| Vector indexer | [src/vector_indexer/README.md](src/vector_indexer/README.md) |
| RAG engine | [src/rag_engine/README.md](src/rag_engine/README.md) |
| Streamlit app | [apps/streamlit/README.md](apps/streamlit/README.md) |

## Acknowledgements

[![Powered by Crawl4AI](https://img.shields.io/badge/Powered%20by-Crawl4AI-blue?style=flat-square)](https://github.com/unclecode/crawl4ai)

Step 1 crawling is powered by [Crawl4AI](https://github.com/unclecode/crawl4ai), an
open-source LLM-friendly web crawler and scraper by UncleCode, licensed under the
[Apache License 2.0](https://github.com/unclecode/crawl4ai/blob/main/LICENSE).

Three.js agent skill files (`.agents/skills/threejs-*`) are sourced from
[CloudAI-X/threejs-skills](https://github.com/CloudAI-X/threejs-skills) (MIT),
installed via [skills.sh](https://www.skills.sh/). These skill files provide the
AI coding agent with accurate Three.js API references, working code examples, and
performance guidance for building 3D and interactive experiences.

If you use this project in research, please also cite Crawl4AI:

```bibtex
@software{crawl4ai2024,
  author = {UncleCode},
  title = {Crawl4AI: Open-source LLM Friendly Web Crawler & Scraper},
  year = {2024},
  publisher = {GitHub},
  journal = {GitHub Repository},
  howpublished = {\url{https://github.com/unclecode/crawl4ai}}
}
```

> UncleCode. (2024). *Crawl4AI: Open-source LLM Friendly Web Crawler & Scraper*
> [Computer software]. GitHub. https://github.com/unclecode/crawl4ai

## License

MIT
