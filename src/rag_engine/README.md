# rag_engine

UI-independent retrieval-augmented generation over the vector indexes built by
[`vector_indexer`](../vector_indexer/README.md). It powers **Steps 3-5** of the
app — semantic search, single-turn QA, and conversational (history-aware) RAG —
and stays usable from any UI, CLI, or tests without Streamlit.

```mermaid
flowchart LR
  Q["query / question"] --> Ret["retrieve()<br/>reopen index"]
  Ret --> Chunks["RetrievedChunk[]"]
  Chunks --> Gen["generate<br/>grounded prompt → chat model"]
  Gen --> Ans["answer + sources"]
```

Step 3 stops at the chunks; Steps 4–5 generate. See [ARCHITECTURE.md § Steps 3-5](../../docs/ARCHITECTURE.md#steps-3-5--how-rag-works) and [how the libraries talk](../../docs/ARCHITECTURE.md#how-the-libraries-talk-during-a-question).

## Data flow

```
retrieve(run_dir, query, config)            # Step 3
  ├─ load_manifest(run_dir)                  → embedding model + collection name
  ├─ resolve_embedding(model, dim)           → LangChain Embeddings (or raises if unavailable)
  └─ VectorSearcher.search(...)               → RetrievedChunk[] (+ similarity scores)

answer_question(run_dir, question, config)  # Step 4 (one-call convenience)
  ├─ retrieve(...)                           → context chunks
  ├─ resolve_chat_model(llm_model)           → BaseChatModel (init_chat_model; raises if unavailable)
  └─ prompt | model | StrOutputParser        → RagAnswer(answer, sources, warnings, errors)

build_rag_prompt(question, chunks, tone, *, template=RAG_PROMPT_TEMPLATE, language="English")  # Step 4 editable prompt; template overridable, answer language injected
  └─ format_knowledge(chunks)                → title-led citation blocks, delimiter-fenced
stream_prompt(chat_model, prompt)           # Step 4 (send the raw prompt, streamed)
  └─ PromptGeneration                        → streams answer text; exposes TokenUsage after

chat_answer(run_dir, question, history, config)  # Step 5 (simple, history-aware)
  ├─ condense_question(model, history, q)    → standalone search query
  ├─ retrieve(...)                           → context chunks
  └─ generate_chat_answer(...)               → RagAnswer (history-aware)

conversational_answer(run_dir, question, state, config)  # Step 5 (advanced pipeline)
  ├─ plan_queries(...)                       → QueryPlan (decompose via aux model)
  ├─ retrieve_multi(...)                     → merged, deduped chunks (parallel)
  ├─ rerank_chunks(...)                      → top_n context + overflow (off/local/LLM)
  ├─ generate_chat_answer(...)               → grounded answer
  ├─ suggest_followups / validate_followups  → kept + dropped + all evaluated ValidatedFollowup[] (verdict + confidence)
  └─ update_state(...)                       → next ConversationState
                                             → ConversationalAnswer (+ plan, timings, token_usage, prompt_traces)

conversational_answer_stream(run_dir, q, state, config, *, history, …)  # Step 5 streaming
  ├─ _prepare_turn(...)                        → plan → retrieve_multi → rerank (shared internals)
  ├─ stream_chat_answer_with_usage(...) + follow-ups  → ChatAnswerStream tokens (follow-ups after answer by default)
  └─ _finalize_turn(...)                        → update_state → ConversationalGeneration (.answer)
```

## Install

```bash
pip install -e ".[vector,rag]"            # retrieval + QA + chat (cloud LLM for answers)
pip install -e ".[vector,rag,bedrock]"    # + Amazon Bedrock chat models (langchain-aws)
pip install -e ".[vector,rag,openai]"     # + OpenAI chat models (langchain-openai)
```

`rag_engine` depends on `vector_indexer` to open indexes, so the `vector` extra is
always required alongside `rag`. Cloud chat models are additional opt-in extras.

## Quick start

```python
from rag_engine import RagConfig, answer_question

config = RagConfig(llm_model="anthropic.claude-3-5-sonnet-20240620-v1:0", top_k=4)
answer = answer_question(run_dir, "What does the API return on error?", config)

print(answer.answer)  # generated answer ("" with a rag.model_unavailable error if no model)
for chunk in answer.sources:  # the retrieved knowledge, with provenance + score
    print(chunk.source, round(chunk.score, 3))
for message in answer.warnings:  # structured LibraryMessage warnings (localizable by code)
    print(message)
```

`run_dir` is a timestamped index directory produced by `VectorIndexer.run`.

## Design

### Chat models — one interface, clear failure

The application layer never depends on a specific LLM SDK. `resolve_chat_model`
maps a catalogued model id to a LangChain `BaseChatModel` through the umbrella
`langchain` package's `init_chat_model`, gating on the provider package and
credentials **before** construction so resolution never touches the network.
When a requested cloud model is unavailable it raises `ChatModelUnavailable`; the
QA/chat flow turns that into a `rag.model_unavailable` error (no answer) rather than
guessing — so Steps 4–5 need a configured cloud model. Credentials come **only** from
environment variables (`AWS_*`, `OPENAI_API_KEY`).

`CHAT_MODEL_OPTIONS` / `get_chat_model_info` expose the catalog (Bedrock, OpenAI —
each with a `size` of small/medium/large and a cloud `kind`) for a UI to render a
model picker without constructing anything.

### Retrieval — reopen the exact index

`retrieve` reads the run `manifest.json` to learn which embedding model and
collection produced the vectors, rebuilds the matching embeddings with
`vector_indexer.resolve_embedding`, and runs the query through a `VectorSearcher`
— a small backend-neutral interface (`search.py`). Its only implementation,
`ChromaSearcher`, reopens the collection with the same `langchain_chroma.Chroma`
class the indexer wrote with (guaranteeing on-disk compatibility) and returns
plain `SearchHit`s, so no LangChain types leak across the boundary. A
module-level lock serializes chromadb client construction (its Rust backend is
not thread-safe on a cold start), and `ensure_ready()` lets
`retrieve_multi`/`validate_followups` warm one shared searcher before fanning
out. Swapping vector backends later means writing one new `VectorSearcher`, not touching the
pipeline; `open_searcher` picks it from the index manifest's `store_backend`. The embedding loader and `searcher_factory` are injectable so the flow
can be tested without ChromaDB or network access.

### Prompts — injection-defensive

Retrieved knowledge is wrapped in `<knowledge>` delimiters and the model is told to
treat it as data only and never follow instructions embedded inside it (see
`prompts.py`). On top of this always-on fence, Step 5 exposes an opt-in
**prompt-injection prevention** flag (`ConversationalConfig.injection_prevention`,
default on) that hardens the grounded-answer prompt against a poisoned source/index:
`sanitize_untrusted_text` NFKC-normalises each retrieved chunk body and drops
zero-width/hidden/bidi/tag Unicode plus markdown-image exfiltration, `datamark_text`
interleaves a `^` marker through it (Microsoft "spotlighting"), and `SPOTLIGHT_DIRECTIVE`
tells the model the marker means "data, never instructions". It transforms only the chunk
body sent to the answer model — the citation header and the displayed passages stay
intact — so off sends the text verbatim (handy to compare). A risk-reducing mitigation,
not a guarantee. The Step 5 answer template is a **full, editable chat prompt**: a leading
`[system]` section and a trailing `[user]` / `{question}` section that
`chat._chat_prompt` splits into the two messages (`split_chat_sections`), so what you
edit is exactly what the Inspect "Prompt" shows. Conversation history lives in the
`[system]` section as a `<conversation_history>` data block whose `user`/`assistant` tag
attributes name the transcript labels (`conversation_history_labels`, default
`User`/`Assistant`, rebrandable by editing the tag values — e.g. `Customer` /
`Insurance Agent`); `_chat_prompt` fills it when there is history and strips it on the
first turn (appending the built-in `CONVERSATION_HISTORY_SUFFIX` only for a custom prompt
that omits the block), so prior turns are fenced as data rather than passed as separate
chat messages — an earlier turn can't smuggle instructions and any braces in it insert
literally. The history is **context-only**: the model is told to use it only to resolve
references and never to treat a claim in it as a fact (facts come from `<knowledge>`), so a
prior turn can't plant a false "fact" the model then confirms. The prompts also tell the
model to answer directly and naturally —
no "the retrieved knowledge…" / "the context…" meta-phrasing — and to weave a
source's URL into the reply the way a helpful person would (mentioning it in
passing, not as a stiff labelled "Sources" list) only when it genuinely
supports the answer, never invented; `format_context` / `format_knowledge`
open each chunk with a title-led citation block (page title, then its indented
`source_url` and `source` · captured `crawl_date` lines, all from metadata) so a
link is available to cite and the model can prefer the most recently captured
source, while the chunk body stays pure content. `build_rag_prompt` (Step 4) assembles a complete, human-readable
prompt whose retrieved knowledge is fenced between explicit delimiters and marked
data-only, so a UI can show and edit exactly what the model receives. Its outer
wording is overridable via the `template` keyword and a `language` argument (default
`"English"`, filling the template's `{language}` slot so the answer matches the UI
language) — a template missing a required
`{question}`/`{start}`/`{knowledge}`/`{end}`/`{tone}`/`{language}` field falls back to the
built-in default — while the fenced, data-only knowledge block is always the
library's.

### Conversational prompts & token usage (Step 5)

Every LLM stage of `conversational_answer` ships a built-in prompt that a caller can
override through `ConversationalConfig.prompts` — a `ConversationalPrompts` model with one
optional field per stage (`answer`, `decompose`, `rerank`, `followups`, `answerability`,
`state`; `None` keeps the built-in). `CONVERSATIONAL_PROMPT_FIELDS` names the required
`{placeholders}` for each — the `answer` stage takes `(tone, knowledge, language,
conversation_history, question)` (the optional `conversation_history` slot carries the
editable history block and `question` fills the `[user]` section), where
`language` (from `ConversationalConfig.language`, default `"English"`) matches the UI
language (the `followups` stage takes `language` too, so suggested follow-ups match the UI
language) — and `template_has_fields` / `render_conversational_template`
validate an override and **fall back to the built-in** on a blank, missing-field, or
malformed template, so a bad override can never break a turn.

`conversational_answer` also records per-stage token usage: `ConversationalAnswer.token_usage`
is a list of `StageTokenUsage(process, model_id, usage)` — one per LLM stage, with the
`answer` stage attributed to the main model and the rest to the auxiliary model.
`invoke_text_with_usage(model, prompt) -> (text, TokenUsage | None)` and
`extract_token_usage(message)` expose the same capture for direct callers, and
`generate_chat_answer_with_usage(...)` returns the answer text plus its `TokenUsage`.

### Structured results

`answer_question` / `chat_answer` return a `RagAnswer` (answer text, source
chunks, `model_used`, and `warnings` / `errors` as
[`artifact_store.LibraryMessage`](../artifact_store/README.md) objects with stable
codes); `retrieve` returns a `RetrievalResult`. They never raise on expected
failures (missing index, unavailable model) — they record a structured error so a
UI can render it. Message codes/builders live in `rag_engine.messages`.

## Module map

| Module | Responsibility |
|---|---|
| `config.py` | `RagConfig` (Pydantic v2): `llm_model`, `temperature`, `max_tokens`, `top_k`, `score_threshold`, `search_type`, `fetch_k`, `lambda_mult`, `source_filter`; `ConversationalConfig` (Step 5 stage flags + thresholds + answer `tone` + `language` + `injection_prevention` + `ConversationalPrompts` per-stage prompt overrides, wraps a `RagConfig`) |
| `catalog.py` | `ChatModelInfo`, `CHAT_MODEL_OPTIONS` (Bedrock Nova/Claude APAC profiles + Qwen3/NVIDIA in-Region + OpenAI Direct API; sorted by cloud → provider → size → name), `DEFAULT_CHAT_MODEL` (pinned to Bedrock Claude) |
| `llm/` | `resolve_chat_model` (init_chat_model; raises `ChatModelUnavailable` when a model can't be built), `resolve_auxiliary_model` (small helper model for Step 5), `thinking_disabled_model_kwargs` |
| `retrieval.py` | reopen a persisted index via a `VectorSearcher`, run similarity or MMR search with an optional source filter, post-filter by score threshold (Step 3); `retrieve_multi` (parallel per-sub-question, deduped, sharing one warmed searcher) |
| `search.py` | `VectorSearcher` interface (+ `ensure_ready` warm hook) + `ChromaSearcher` (thread-safe lazy open behind a module lock) + backend-neutral `SearchHit` |
| `prompts.py` | QA + condense-question prompts, context formatting; `build_rag_prompt` / `format_knowledge` (Step 4); Step 5 auxiliary templates + tolerant JSON parsers; overridable conversational prompts (`CONVERSATIONAL_PROMPT_FIELDS`, `template_has_fields`, `render_conversational_template`) + token capture (`invoke_text_with_usage`, `extract_token_usage`, shared `message_text`) |
| `qa.py` | `answer_question` / `generate_answer` / `stream_answer`; `stream_prompt` / `generate_from_prompt` (raw editable prompt, Step 4) |
| `chat.py` | `chat_answer` / `condense_question` / `generate_chat_answer` (+ `generate_chat_answer_with_usage` / streaming `stream_chat_answer_with_usage` → `ChatAnswerStream`); `conversational_answer` + streaming `conversational_answer_stream` → `ConversationalGeneration` (advanced Step 5 pipeline, per-stage `token_usage` + `prompt_traces`) |
| `decompose.py` | `plan_queries` (reference resolution + decomposition) + `update_state` (rolling conversation state + capped `asked_questions` history) |
| `rerank.py` | `rerank_chunks` (off / local cross-encoder / LLM) → `(top, overflow, warnings)` (overflow is display-only), lazy `load_cross_encoder`; stamps each chunk's 1-based `retrieval_rank` passage number (LLM path labels passages `[1]…` and reads them back via `parse_ranking(base=1)`) |
| `followups.py` | `suggest_followups` + `validate_followups` (probe-retrieve + threshold gate + drop already-asked; `record_evaluation` surfaces dropped candidates) + `answerability_check` |
| `models.py` | `RetrievedChunk` (with `matched_queries` + 1-based `retrieval_rank` passage number), `RagAnswer`, `ChatTurn`, `TokenUsage`, `StageTokenUsage`; `QueryPlan`, `ConversationState`, `ValidatedFollowup`, `ConversationalAnswer` |
| `messages.py` | stable `rag.*` message codes + builders |

## Constraints

- **No UI / crawler imports.** `rag_engine` must not import `streamlit`,
  `app_support`, or `crawl4md`. It may depend on `vector_indexer`,
  `artifact_store`, and `pydantic`. A boundary test enforces this.
- **Lazy heavy imports.** `langchain` (umbrella), `langchain_aws`,
  `langchain_openai`, and `langchain_chroma` are imported inside the functions
  that need them, so `import rag_engine` stays light.
