# Case Study — rag-playground

← Back to [README](../README.md) · see also [ARCHITECTURE.md](ARCHITECTURE.md) · [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md)

A case study of **what** this project solves, **how** it is engineered, and the
**results**. For the story of *how it was built* — an experiment in agentic, AI-assisted
software engineering — see **[How it was built](HOW_IT_WAS_BUILT.md)**. Written to be
readable by both engineers and non-technical reviewers.

> **One line:** turn messy public websites into **grounded, cited, injection-resistant
> answers** — crawl → index → search → ask → converse — with **offline** crawling,
> indexing, and search, shipped as small independent libraries plus a browser app.

---

## TL;DR (for a quick skim)

| | |
| --- | --- |
| **What** | An end-to-end Retrieval-Augmented Generation (RAG) playground: crawl a site → build a vector index → semantic search → grounded Q&A → history-aware chat. |
| **Why it's interesting** | Crawls, indexes, and searches **offline** (answer generation uses a cloud LLM), defends against **prompt injection** from crawled text, and is split into **reusable libraries** a non-Streamlit UI can drive. |
| **Stack** | Python 3.11–3.14 · Crawl4AI/Playwright · LangChain · ChromaDB · Streamlit · FastAPI · pydantic v2 · pytest/ruff. |
| **Scale** | ~36k lines of library/app code, **2,000+ tests** (~1:1 test-to-code), 6 import packages, boundary-enforced layering. |
| **Live demo** | <https://rag-playground-prakosd.streamlit.app/> |
| **How it was built** | Most code authored by **GitHub Copilot** working as an agent; my role was architect, instruction-writer, reviewer, and tester — see [How it was built](HOW_IT_WAS_BUILT.md). |

---

## The problem

Organizations constantly need to answer questions grounded in their **own** web content,
product docs, and FAQs. Doing that well is deceptively hard:

1. **Web content is messy.** Pages hide the real text inside navigation, banners,
   accordions, and scripts; some sites sit behind bot/WAF protection; some content is in
   PDFs or Word files.
2. **Naïve RAG is untrustworthy.** Answers need **citations** back to the source, must
   avoid hallucination, and must say "I don't know" when the index can't support an answer.
3. **Crawled text is hostile input.** A crawled page can contain **prompt-injection**
   ("ignore previous instructions…"), so retrieved text must be treated as untrusted.
4. **Cloud LLMs are a barrier to learning.** Keys, cost, and quotas make it hard to simply
   *try* RAG and understand each moving part.

## The solution

A RAG pipeline — offline crawling, indexing, and search, with cloud-powered answers —
exposed as **five independent, single-purpose libraries**
plus a thin Streamlit app, so each stage is understandable, testable, and reusable:

1. **Crawl → Markdown** (`crawl4md`): drives a real browser, extracts the *main* content
   (trafilatura + fallbacks, PDF/OCR and `.docx` support), handles WAF/bot retries, and
   writes size-limited, sorted Markdown.
2. **Index** (`vector_indexer`): chunks the Markdown and builds a ChromaDB vector store
   with pluggable embeddings (Amazon Titan, OpenAI, or an offline default).
3. **Search / Q&A / Chat** (`rag_engine`): semantic search, grounded single-turn Q&A, and
   history-aware conversational RAG with query decomposition, multi-query retrieval,
   re-ranking, validated follow-ups, and an opt-in prompt-injection defense.
4. **Shared foundations** (`artifact_store`, `log4py`): pure-stdlib naming/path-safety/
   archive helpers and a zero-dependency logging layer every package can use.

**Engineering decisions worth highlighting:**

- **Strict separation of concerns.** Libraries never import the UI; the Streamlit app is
  just one adapter. This is **enforced by boundary tests**, so the layering can't silently
  rot. (See [BUILDING_ANOTHER_UI.md](BUILDING_ANOTHER_UI.md).)
- **Atomic, opt-in dependencies.** The base install has **zero third-party dependencies**;
  each capability is an extra (`[crawl]`, `[vector]`, `[bedrock]`, `[openai]`, `[rag]`,
  `[rerank]`, `[s3]`). You never download a browser stack just to build an index.
- **Graceful degradation.** Crawling, indexing, and semantic search run without any LLM;
  when no cloud model is configured, Steps 4–5 surface a clear, localized **"configure a
  cloud model"** message instead of crashing or faking an answer. A mis-configured cloud
  key fails the same clear way.
- **Structured, localizable messaging.** Libraries emit stable message **codes** (never UI
  strings); the app localizes them (English + Indonesian), so the libraries stay UI- and
  language-agnostic.
- **Security-aware.** Retrieved text is sanitized and "spotlighted"/datamarked before it
  reaches the answer prompt; downloadable archives are signed and extracted zip-slip-safe.
- **Cloud-ready by design.** A 12-factor config, a storage-backend seam (local **or** S3),
  and an additive FastAPI service let the same libraries run as a scalable backend. (See
  [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) and [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md).)

## Results & impact

- **A working, hosted product.** Five-step pipeline live on Streamlit Community Cloud,
  usable in-browser with zero setup.
- **Quality bar held high.** **2,000+ automated tests** across 129 files with a ~1:1
  test-to-code ratio and **~91% coverage on the libraries / ~88% on the app**; HTTP and model
  downloads are mocked, so the suite is fast and deterministic. Lint/format (ruff) and type
  hints on all public APIs are part of "done."
- **Genuinely reusable.** Any front end (React, a CLI, an API) can drive the libraries;
  the included FastAPI backend proves the seam.
- **Breadth of modern techniques** in one codebase: web crawling, content extraction,
  OCR, chunking/embeddings, vector search, re-ranking, conversational memory, query
  decomposition, prompt-injection defense, and token/cost accounting.

---

## Explore further

- **Try it:** [live demo](https://rag-playground-prakosd.streamlit.app/) ·
  [run it locally](../README.md#set-up-local-development)
- **Understand it:** [ARCHITECTURE.md](ARCHITECTURE.md) (helicopter → magnified views)
- **See how it was built:** [HOW_IT_WAS_BUILT.md](HOW_IT_WAS_BUILT.md) (agentic AI development · vibe vs agentic coding)
- **Deploy it:** [CLOUD_DEPLOYMENT.md](CLOUD_DEPLOYMENT.md) ·
  [AWS_DEPLOYMENT.md](AWS_DEPLOYMENT.md) · [CI/CD](CICD_GITHUB_ACTIONS.md)
- **Extend it:** [BUILDING_ANOTHER_UI.md](BUILDING_ANOTHER_UI.md)
