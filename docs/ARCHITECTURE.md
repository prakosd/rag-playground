# Architecture

← Back to [README](../README.md)

The repository is organized in layers. A zero-dependency logging base (`log4py`)
sits beneath a shared foundation (`artifact_store`), which in turn sits under three
independent libraries: `crawl4md` (crawling), `vector_indexer` (indexing), and
`rag_engine` (retrieval + answering, building on `vector_indexer`). The Streamlit
app is a UI adapter over those libraries and owns only rendering, session/browser
state, background jobs, and downloads. For running the project as a three-tier
cloud deployment (frontend / backend / storage), see
[CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md).

## Contents

- [At a glance (helicopter view)](#at-a-glance-helicopter-view)
- [Package layers](#package-layers) — who depends on whom
- [Step 1 — how crawling works](#step-1--how-crawling-works)
- [Step 2 — how indexing works](#step-2--how-indexing-works)
- [Steps 3-5 — how RAG works](#steps-3-5--how-rag-works) · [how the libraries talk](#how-the-libraries-talk-during-a-question)
- [Library layers](#library-layers) — internals of each package

This guide zooms in **top-to-bottom**: helicopter flow → package layers → each step's pipeline → how the libraries talk → per-library internals.

## At a glance (helicopter view)

Five steps turn websites into grounded, cited answers (the same flow the [README](../README.md#how-it-works-at-a-glance) shows):

```mermaid
flowchart LR
  Web["Websites<br/>HTML · PDF · Word"] --> S1["① Crawl<br/>crawl4md"]
  S1 --> S2["② Index<br/>vector_indexer"]
  S2 --> S3["③ Search<br/>rag_engine"]
  S2 --> S4["④ Q&A<br/>rag_engine"]
  S2 --> S5["⑤ Chat<br/>rag_engine"]
  S3 --> Passages["Matching passages"]
  S4 --> Ans["Cited answer"]
  S5 --> Ans
```

## Package layers

Who depends on whom — a zero-dependency logging base and a pure-stdlib foundation under three independent libraries and the app:

```mermaid
flowchart TD
  Log4py["log4py<br/>logging base · zero-dependency stdlib"]
  ArtifactStore["artifact_store<br/>naming · paths · archives · crawl-result discovery"]
  Crawl4md["crawl4md<br/>crawl → extract → write → sort"]
  VectorIndexer["vector_indexer<br/>load → chunk → embed → vector store"]
  RagEngine["rag_engine<br/>retrieve → generate (QA / chat)"]
  App["apps/streamlit<br/>UI shell, pages, background jobs"]
  Log4py --> ArtifactStore
  Log4py --> Crawl4md
  Log4py --> VectorIndexer
  Log4py --> RagEngine
  Log4py --> App
  ArtifactStore --> Crawl4md
  ArtifactStore --> VectorIndexer
  ArtifactStore --> RagEngine
  VectorIndexer --> RagEngine
  Crawl4md --> App
  VectorIndexer --> App
  RagEngine --> App
```

Every library only *emits* log records via `log4py.get_logger(__name__)`; the app
turns logging on once with `log4py.configure_logging` and routes each browser
session's records to its own file. See [src/log4py/README.md](../src/log4py/README.md).

## Step 1 — how crawling works

```mermaid
flowchart TD
  Seeds["Seed URLs"] --> SiteCrawler["SiteCrawler.crawl()<br/>sync entry point"]
  SiteCrawler --> Crawl4AI["Crawl4AI<br/>browser crawl"]
  Crawl4AI --> CrawlResult["CrawlResult<br/>raw HTML"]
  CrawlResult --> Extractor["ContentExtractor"]
  Extractor --> ExtractedPage["ExtractedPage<br/>clean Markdown"]
  ExtractedPage --> RoundWriter["FileWriter<br/>round snapshots"]
  RoundWriter --> RoundFiles["round_N/<br/>content + URL lists"]
  ExtractedPage --> Sorter["ContentSorter<br/>URL-path order"]
  Sorter --> FinalWriter["FileWriter<br/>merged final output"]
  FinalWriter --> FinalFiles["final/<br/>sorted content + URLs"]
```

1. **Crawl** — seed URLs are crawled with link discovery up to `max_depth`. Discovered links are queued up to `limit` **per seed** — each seed URL gets its own budget so multiple seeds are explored fairly (a high-fan-out seed cannot starve the others); the limit is a soft per-seed guide, so total pages scale with the seed count.
2. **Retry** — failed/blocked pages are retried in subsequent rounds (up to `max_retries`), with a 30-second cooldown between rounds. Retry rounds automatically downgrade `wait_until` to `domcontentloaded`. Link discovery continues in retry rounds.
3. **Extract** — HTML is converted to Markdown via trafilatura or markdownify, then cleaned through a 7-step post-processing pipeline.
4. **Write** — pages are written to numbered, size-limited files. Per-round files are produced during the crawl; final merged and sorted files are written after all rounds complete.

```mermaid
flowchart TD
  Initial["Initial crawl round"] --> Failed{"Failed or blocked pages?"}
  Failed -->|No| Merge["Merge rounds and write final output"]
  Failed -->|Yes, retry budget remains| Cooldown["Cooldown before retry round"]
  Cooldown --> Downgrade["Retry round uses domcontentloaded"]
  Downgrade --> Retry["Retry failed or blocked URLs"]
  Retry --> Discover["Recovered pages may discover more links"]
  Discover --> Failed
  Failed -->|Retry limit reached| FinalFailures["Keep unresolved URLs in final fail files"]
  FinalFailures --> Merge
```

## Step 2 — how indexing works

Step 2 builds on the final `.md` / `.txt` outputs (or uploaded files) without
changing the crawl pipeline.

```mermaid
flowchart TD
  Inputs["selected crawl results + uploads<br/>.md / .txt / .zip"] --> Loader["document_loader<br/>(.zip → .md/.txt members)"]
  Loader --> Pages["page_source<br/>strip front matter · split pages"]
  Pages --> Chunker["chunking<br/>overlapping chunks + Source line"]
  Chunker --> Embed["LangChain Embeddings<br/>Titan / OpenAI / offline"]
  Embed --> Store["langchain-chroma (ChromaDB)<br/>vector_<id>/<timestamp>/chroma"]
  Store --> Result["IndexingResult + manifest.json"]
```

The vector store sits behind a two-facet abstraction so a backend can change without
touching the application layer: the write facet is `vector_indexer.VectorStore` (default
`ChromaVectorStore`), the read facet is `rag_engine.VectorSearcher` (default
`ChromaSearcher`), and the manifest's `store_backend` lets `open_searcher` reopen an index
with the matching searcher. Embeddings are LangChain `Embeddings` objects. Before chunking, the
indexer strips each file's leading YAML front matter (the crawl-date header) and
splits the body on the render-invisible page markers crawl4md emits, so run metadata
never reaches a chunk and every chunk carries its page's title/URL as
`source_title` / `source_url` / `crawl_date` metadata (the chunk body stays pure
content). Files without markers degrade to a single untitled page. The `manifest.json`
records the embedding model, dimension, collection name, `store_backend`, the run's `created_at`
timestamp, and the distinct `indexed_sources` (for the Step 3 source filter) so an index
can be reopened later. See
[src/vector_indexer/README.md](../src/vector_indexer/README.md).

## Steps 3-5 — how RAG works

Steps 3-5 read an index built by Step 2 without re-indexing. `rag_engine` reopens it
from the run directory (using the manifest), retrieves context, and generates an
answer with a chat model resolved through LangChain.

```mermaid
flowchart TD
  Query["user query / question"] --> Retrieve["retrieve()<br/>load_manifest + resolve_embedding"]
  Retrieve --> Chroma["VectorSearcher<br/>ChromaSearcher → langchain-chroma"]
  Chroma --> Chunks["RetrievedChunk[] (+ scores)"]
  Chunks --> Resolve["resolve_chat_model<br/>init_chat_model"]
  Resolve --> Generate["prompt | model | parser<br/>(defensive prompt)"]
  Generate --> Answer["RagAnswer<br/>answer + sources + warnings/errors"]
```

### How the libraries talk during a question

The app orchestrates; the libraries do the work and hand results back:

```mermaid
sequenceDiagram
  participant U as User
  participant App as Streamlit app
  participant RE as rag_engine
  participant VS as VectorSearcher
  participant LLM as Chat model
  U->>App: question
  App->>RE: retrieve(run_dir, query)
  RE->>VS: similarity search
  VS-->>RE: RetrievedChunk[] (+ scores)
  RE-->>App: chunks — Step 3 stops here
  App->>RE: answer_question / conversational_answer
  RE->>LLM: grounded, injection-fenced prompt
  LLM-->>RE: answer
  RE-->>App: RagAnswer / ConversationalAnswer
  App-->>U: streamed, cited answer
```

- **Step 3 (semantic search)** stops at `RetrievedChunk[]` — ranked snippets with
  scores and sources.
- **Step 4 (Basic RAG Q&A)** is a two-stage teaching flow: *Generate prompt* runs
  `retrieve` + `build_rag_prompt` to assemble an editable, injection-fenced prompt from
  the retrieved knowledge (the prompt template is operator-configurable via a file, with
  a built-in fallback); the editable field has an icon-only full-screen **Maximize**
  dialog, and *Send* streams the answer with `stream_prompt` into an **Answer** panel
  inside the prompt form and reports token usage + latency. `answer_question` remains a
  one-call convenience for other UIs.
- **Step 5 (conversational)** offers two entry points. `chat_answer` is the simple
  history-aware flow (rewrite the follow-up via `condense_question`, then retrieve and
  answer). The Streamlit page uses the advanced `conversational_answer` pipeline, which
  chains:
  - `plan_queries` — decompose the question into standalone sub-questions (small auxiliary
    model from `resolve_auxiliary_model`);
  - `retrieve_multi` — search each sub-question in parallel and de-dupe;
  - `rerank_chunks` — re-order the merged pool (off / local cross-encoder / LLM);
  - answer generation — streamed token-by-token via `conversational_answer_stream`, with
    an opt-in injection-prevention layer (`ConversationalConfig.injection_prevention`,
    default on) that sanitizes + spotlights/datamarks the retrieved knowledge before the
    grounded-answer prompt, with
    `suggest_followups` + `validate_followups` then propose only corpus-answerable
    follow-ups (by default after the answer so they build on it; a `followups_parallel`
    flag runs them alongside it), and `update_state` rolls conversation memory forward.

  It returns a `ConversationalAnswer` (answer + `QueryPlan` + sources + `ValidatedFollowup`s
  + next `ConversationState` + per-stage `timings`, `token_usage`, and `prompt_traces`). Every
  stage's built-in prompt is overridable via `ConversationalConfig.prompts`, and every stage
  degrades safely (missing re-rank dependency, unparsable output, no small aux model) with a
  recorded warning rather than an error. Heavy chat/auxiliary models and the vector searcher
  are cached app-side (`rag_shared/resource_cache.py`) and injected through `rag_engine`'s
  resolver/retriever hooks. For the full stage/prompt/token contract see
  [src/rag_engine/README.md](../src/rag_engine/README.md); for the Step 5 page UI (inspection
  panel, per-session conversations, token panel, message tabs) see
  [apps/streamlit/README.md](../apps/streamlit/README.md).

**Why Steps 4 and 5 retrieve differently.** Step 4 keeps chunks in pure
vector-similarity order — one question, one search, an editable prompt you can
inspect — which is predictable and transparent for focused lookups. Step 5 targets
exploratory, multi-turn use, so it decomposes complex or context-dependent questions,
retrieves each sub-question in parallel, and re-ranks the merged pool to surface the
most relevant chunks (a cross-encoder or LLM re-scores query↔chunk pairs more
precisely than bi-encoder similarity alone). Setting Step 5's re-ranking to **off**
falls back to Step 4's pure-similarity order.

Both Step 4 and Step 5 inject the active UI language (default English) into the answer
prompt, so generated replies match the selected UI language.

When a cloud chat model is unavailable, `resolve_chat_model` raises `ChatModelUnavailable`;
the QA/chat flow turns that into a `rag.model_unavailable` error (no answer). So Steps 4–5
need a configured cloud model, while Steps 1–3 run offline. See
[src/rag_engine/README.md](../src/rag_engine/README.md).

## Library layers

**Core library (crawl4md):**

```mermaid
flowchart TD
  PublicAPI["__init__.py<br/>public API"] --> Config["config.py<br/>models"]
  Config --> Crawler["crawler.py<br/>SiteCrawler"]
  Crawler --> Pipeline["extractor.py<br/>writer.py<br/>sorter.py"]
  Crawler --> Progress["progress.py<br/>ProgressReporter"]
```

**Streamlit adapter:**

```mermaid
flowchart TD
  App["streamlit_app.py<br/>UI shell"] --> Inputs["controls.py<br/>form_ui.py · vector_form_ui.py · llm_form_ui.py"]
  App --> Pages["pages.py<br/>navigation metadata"]
  Inputs --> Jobs["crawl_jobs.py · vector_index_jobs.py<br/>background jobs"]
  Inputs --> Rag["rag_ui.py · index_catalog.py<br/>RAG pages (sync, via rag_engine)"]
  Jobs --> Outputs["generated_files.py<br/>session_manager.py"]
  Support["support.py<br/>compat exports"] --> Jobs
  Support --> Outputs
```

**Adapter boundary:** the app builds configs and runs the libraries, then renders
their emitted events and generated files. It does not reimplement crawling or
indexing.

The crawl adapter passes optional integration hooks into `SiteCrawler`
(`output_base`, `session_id`, `progress_callback`, `should_cancel`) and reads
`progress_history.jsonl` from each crawl root's `logs/` subdirectory to restore
chart history after page reloads.
