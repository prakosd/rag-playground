# Streamlit App — Developer Guide

A browser-based UI for the `crawl4md` library. Non-technical users fill in a form, click
**Start**, watch live progress, and download their Markdown files. This guide explains how
the code is organised, how the pieces connect, and where to look when extending or debugging.

> **Live demo:** a hosted instance runs on Streamlit Community Cloud at
> **<https://rag-playground-prakosd.streamlit.app/>**.

---

## File Map

The top-level layout is compact enough for a diagram. The helper package details are easier
to scan as a table, and the test files are summarized in [Testing Map](#testing-map).

```mermaid
flowchart TD
  Root["apps/streamlit/"]
  Root --> Config["pyproject.toml<br/>.streamlit/config.toml"]
  Root --> App["streamlit_app.py<br/>UI entry point"]
  Root --> AppPages["app_pages/<br/>content pages"]
  Root --> HelpersRoot["src/app_support/<br/>helpers"]
  Root --> TestsRoot["tests/<br/>helper tests"]
  App --> AppPages
  App --> HelpersRoot
  AppPages --> HelpersRoot
  HelpersRoot --> Pages["pages.py<br/>page registry"]
```

| Helper module | Responsibility |
| --- | --- |
| `__init__.py` | Installable package marker |
| `app_runtime.py` | Shared shell runtime — settings-derived UI constants, job-state vocabulary, and shell helpers (session paths, job liveness/runtime, cached file discovery, auto-refresh fragment) imported by both the shell and the `downloads_ui`/`progress_ui` modules; breaks the import cycle |
| `controls.py` | Button definitions and state mapping |
| `crawl/crawl_jobs.py` | Background jobs, config building, progress events |
| `crawl/form_defaults.py` | Default crawl form payload |
| `crawl/form_ui.py` | Crawl settings form renderer |
| `vector_index/vector_form_ui.py` | Step 2 vector-index form renderer + pure option/validation helpers |
| `vector_index/vector_index_jobs.py` | Step 2 background indexing job (mirrors `crawl/crawl_jobs.py`) |
| `rag_shared/index_catalog.py` | Pure discovery of queryable Step-2 indexes in a session (Steps 3-5 index picker) |
| `rag_shared/llm_form_ui.py` | Steps 4-5 chat-model selector + pure helpers (`resolve_offered_from_pricing` filters `config/model_pricing.yaml` by `RAG_LLM_SIZE_BANDS` ∩ the callable catalog; `resolve_chat_model_choices` fallback; pricing-based label) |
| `model_pricing.py` | RAG chat-model display metadata + USD pricing loader for `config/model_pricing.yaml` (`get_model_price` / `estimate_cost` power the picker labels and the Token usage cost; `render_pricing_markdown` builds the read-only pricing-preview table) |
| `rag_shared/rag_ui.py` | Steps 3-5 `RagPageContext` and shared render helpers (tight section header, index picker, index metadata, collapsible ranked-results panel — optionally led by the query via a `question` heading — sources, messages, and `chunks_from_stored` to re-render persisted history results) |
| `rag_shared/result_snapshot.py` | `StoredResult` — a JSON-friendly snapshot of a retrieved chunk (source/score/text/metadata) so Step 3/4 history records embed the exact hits a query returned; `stored_results` / `stored_results_from_payload` (dependency-free, no `rag_engine` import) |
| `rag_shared/resource_cache.py` | App-layer `@st.cache_resource` reuse of heavy RAG clients across turns — cached chat + auxiliary chat models (`cached_chat_resolver` / `cached_aux_resolver`) and one warmed vector searcher per index (`cached_retriever`), injected into `rag_engine` through its `chat_resolver=` / `aux_resolver=` / `retriever=` hooks so the library stays fresh-per-call and unchanged |
| `rag_shared/token_usage_ui.py` | Shared **Token usage** panel renderer for Steps 4-5: `TokenPanelData` + `render_token_usage_panel` (Input / Output / Total / Quota / Usage metrics + a transaction-history table) + `format_cost` |
| `basic_rag_qa/basic_rag_qa_form_ui.py` | Step 4 pure helpers: `tone_choices` (.env tones + default), `token_totals` + `usage_percent` + `cost_usage_percent` (session Token usage panel: Input / Output / Total / Quota / Usage, each with its USD figure), and `apply_maximized_prompt` (Maximize dialog → inline prompt sync; **Apply** writes edits back, dismiss discards) |
| `basic_rag_qa/basic_rag_qa_history.py` | Step 4 per-session prompt history (`BasicQaRecord` incl. `answer` + `pinned`; JSONL + CSV under `basic_rag_qa_history/`; `set_basic_rag_qa_pinned` sorts pinned records first) |
| `focus.py` | Client-side focus helpers: `focus_widget` (focus a keyed input after a rerun, e.g., after a history replay), `select_widget_text` (focus + select-all, used by the folder-rename dialog so the prefilled label starts selected), `entered_page` (tracks page navigation), and `scroll_message_into_view` (pin a keyed message to the top of a scroll container, ChatGPT-style) |
| `generated_files.py` | Output listing, previews, downloads (labels include human-readable file sizes), per-file deletion, and folder rename/delete |
| `downloads_ui.py` | Output Files panel renderer: download tree, per-file preview/download, per-folder zip export + rename + delete, signed-zip import, **Sample data** one-click import of bundled `data/fixtures/` crawl/index archives, ready-result panel |
| `site_graph_3d/` | "Explore in 3D" viewer: pure `graph_data` (`site_graph.jsonl` → node/edge model, positions-free), `viewer_assembler` (self-contained Three.js + d3-force HTML), `viewer_labels` (EN/ID), `static_publish` (writes the viewer under `static/orrery/` for a refreshable `app/static` URL; `orrery_needs_refresh` rebuilds when the crawl data **or** the viewer/layout code changes), and `launcher.py` (inline CCv2 button that opens the published viewer in a new tab). Node positions are computed in the browser by a **d3-force** simulation (`assets/viewer.js`) — pages repel, parent→child links attract, collision + centre-gravity keep it compact — so a large, deep crawl reads as clustered constellations with the seed page pinned as the central sun |
| `progress_ui.py` | Crawl + vector-index live-area renderers: status boxes, cumulative charts, active/next URL rows, timing, activity log, vector-index status |
| `pages.py` | Pure navigation metadata for the crawl-to-RAG workflow pages |
| `session_manager.py` | Safe IDs, session records, paths, and cleanup |
| `support.py` | Compatibility exports for the split helper modules |
| `settings.py` | Typed, env-driven non-secret app settings (`pydantic-settings`) |
| `shell/` | Shell logic extracted from `streamlit_app.py` (now a thin entry: imports + the bootstrap script body). Modules: `constants.py` (shared scalar constants), `assets.py` (icon / portfolio-modal / language-selector CSS blobs + the theme-aware GitHub icon), `session_storage.py` (browser-localStorage CCv2 bridge + session-record read/normalize/server-validate), `session_records.py` (the record-normalization cache), `session_select.py` (language + session choose/create/load/extend + the session-controls row), `crawl_orchestration.py` (Step-1 job lifecycle + stop dialog + progress toasts + event loop), `vector_orchestration.py` (Step-2 index-job lifecycle + crawl-result/index list helpers), `page_router.py` (per-Step page contexts → `st.Page` navigation + page header) |

Workflow content modules live in `app_pages/`. Each module exposes `render_page()` and renders only the content area for one navigation step. The shared page shell stays in `streamlit_app.py`.

### Why a separate package?

`app_support` (`src/app_support/`) is installed as a proper Python package
(`pip install -e "apps/streamlit"`). This lets the helpers in `support.py`, `crawl/crawl_jobs.py`,
`crawl/form_defaults.py`, `generated_files.py`, `session_manager.py`, and `controls.py` be imported and unit-tested
independently of Streamlit — no Streamlit runtime needed in tests.
Streamlit imports are limited to UI modules such as `streamlit_app.py` and `crawl/form_ui.py`.

This package is a reference adapter over the core `crawl4md`, `vector_indexer`, and
`rag_engine` libraries, not a second crawl/index/RAG engine. It depends on
`rag-playground[crawl,vector,bedrock,openai,rag,rerank]`, so installing it pulls the
crawler, the indexing backends, the RAG engine, and the Step 5 re-ranker.
The library owns crawling, extraction, file writing, sorted and final outputs, run metadata,
progress events, and cooperative cancellation hooks. The Streamlit package owns form rendering,
browser-session persistence, background thread orchestration, and generated-file presentation.
If a feature is UI-agnostic and needed by other frontends, add it to the core library instead of
reimplementing it here.

---

## Component Responsibilities

### `streamlit_app.py` — UI shell

Everything the user sees and interacts with. Responsibilities:

- Initialises `st.session_state` keys on first load (`_init_state`).
- Hydrates browser-local session records through the inline CCv2 localStorage bridge.
- Preserves portfolio-modal localStorage timestamps so the personal intro prompt is not shown too often.
- Builds the top navigation with `st.navigation` from pure page metadata in `pages.py`.
- Renders the shared page shell: active page title/subtitle, session controls, language selector, selected `app_pages` content, footer, and portfolio modal.
- Renders the selected session ID, searchable session selector, create-session button, and the EN/ID language selector (a `st.segmented_control` with a small, dim, right-docked "Language" label that always defaults to EN and never renders unselected).
- Supplies the crawler page with shell-owned callbacks for job start / stop, ready results, live progress, and downloads.
- Runs the shell-level crawl event loop, drains background-thread events into UI state, and emits crawl progress toasts that remain visible while users navigate other workflow pages.
- Wires the crawl + vector-index live areas — progress metrics, active/next URL previews, cumulative
  totals + pace charts, and the activity log — rendered by `progress_ui` (`_render_live_area` /
  `_render_vector_index_live_area`). Their auto-refresh fragments only poll (every 3 seconds) while a
  job is active; when idle they schedule no timer, so an idle or navigated-away page leaves no
  stale fragment timer to log a "fragment ... does not exist anymore" warning.
- Wires the selected session's generated-file table and per-file download + preview tree, rendered by
  `downloads_ui` (`_render_downloads`, polling every 7 seconds only while a crawl or vector-index job
  is active).
- Runs a one-time startup cleanup of old session folders (`_run_startup_cleanup`, cached with
  `@st.cache_resource`).
- Renders the global footer and the browser-timed portfolio (intro) modal with
  translated copy. Its appear delay and repeat interval are operator-configurable via
  `PORTFOLIO_MODAL_FIRST_DELAY_SECONDS` / `PORTFOLIO_MODAL_REPEAT_DAYS` (see
  [CONFIGURATION.md](../../docs/CONFIGURATION.md)), and the modal's subtitle is its own
  string (`PORTFOLIO_MODAL_SUBTITLE`), independent of the footer tagline.

The current multipage pass uses dedicated modules in `app_pages/` for every workflow step. Step 1 (`app_pages/crawl4md.py`) renders the crawler content area and Step 2 (`app_pages/vector_index.py`) renders the vector-index content area, both through callbacks from the shared shell. Steps 3-5 (`semantic_search.py`, `basic_rag_qa.py`, `conversational_rag.py`) are implemented over the `rag_engine` library: each receives a `RagPageContext` with an index picker, runs synchronously (Steps 3-4 show a spinner; Step 5 shows a live `st.status` driven by the pipeline's `progress_callback`), and renders the structured `RagAnswer`/`RetrievalResult`/`ConversationalAnswer`. They reuse the same width, title/subtitle placement, session-control row, language selector placement, footer, and restrained Streamlit-native styling as the crawler page so navigation feels continuous.

### Toast Emission Model

App-wide toast notifications are emitted by the shared shell, not by page modules. This keeps background crawl updates visible while users navigate across workflow pages, because the shell runs before every selected page.

- Shell-owned toasts: crawl progress, background job completion/failure, session lifecycle, and other cross-page status.
- Page-local feedback: validation hints, inline warnings, and page-only status should render in the content area with `st.info`, `st.warning`, `st.success`, or a page-local panel.
- Future pages that need an app-wide toast should request it through a shell-provided callback or context instead of calling `st.toast()` directly.

### `app_pages/` — workflow content pages

Streamlit UI modules for individual workflow steps. These files may import Streamlit, but they should only render content that belongs between the shared session controls and footer. Do not add `st.title`, session controls, language selectors, footer UI, or direct `st.toast()` calls here.

| Page module | Responsibility |
| --- | --- |
| `crawl4md.py` | Step 1 crawler content area; receives shell callbacks through `CrawlPageContext` |
| `vector_index.py` | Step 2 vector-index content area; receives shell callbacks through `VectorIndexPageContext` |
| `semantic_search.py` | Step 3 semantic search over `rag_engine.retrieve`.<br>• Carded index picker + `manifest.json` metadata grid (Created shown in local time).<br>• Query form with a top-N input (plain closest-match search).<br>• Always-present collapsible **Search results** panel: neutral title + hint when empty; each hit a collapsed expander titled `#{rank} • {source}#{chunk} • {score}%` revealing a `Chunk #{n} · size · language` caption + Raw/Preview tabs; persists across reruns, opens + led by the query on a new search.<br>• **Search history** card list (per-session): each card leads with the query + pin & replay, a collapsed **:material/info: Metadata** grid, and its own **Search results** replay; pinned cards sort first; replay restores query + Vector DB and focuses the query.<br>• Output Files. |
| `basic_rag_qa.py` | Step 4 Basic RAG Q&A — a two-stage teaching flow with an index / model / tone / top-results panel.<br>• **Generate prompt** — `retrieve` + `build_rag_prompt` with a per-session template (`resolve_basic_rag_qa_prompt_template`; **Edit template** → `BASIC_RAG_QA_PROMPT_TEMPLATE_FILE`, a customer-service persona by default, → built-in default; placeholders validated via `save_`/`reset_basic_rag_qa_template`); retrieved hits render in an always-present **Search results** panel via the shared `render_results_panel`.<br>• Editable prompt with an icon-only **Maximize** full-screen dialog whose **Apply** writes edits back, dismiss discards (`apply_maximized_prompt`).<br>• **Send** — `stream_prompt` streams the answer (active UI language) into an **Answer** panel under the button + token/latency stats naming the model as `Model — …`.<br>• Per-session prompt history: cards with a **:material/info: Metadata** grid (a `search + answer = total` timing row), collapsed **Search results** / **:material/description: Prompt** / **:material/forum: Answer** expanders; replay reloads question + prompt + options; a session token summary sits above. |
| `conversational_rag.py` | Step 5 conversational RAG — a chat UI over the advanced `rag_engine.conversational_answer` pipeline (decomposition → multi-query retrieval → re-ranking → answer → validated follow-ups → conversation state); follow-ups run after the answer by default so they build on it (a `CONV_RAG_FOLLOWUPS_PARALLEL` setting runs them alongside the answer) and the grounded answer **streams** token-by-token via `conversational_answer_stream` + `st.write_stream` (persona mirrors Step 4; answer follows the active UI language).<br>• **Chat panel** — user turns as right-aligned bubbles, the answer as a compact left bubble inside a scrollable, CSS-styled `st.container` (no `height=`) so you can **drag its bottom edge** to resize — starting height from `CONV_RAG_CHAT_PANEL_HEIGHT_PX`, and the dragged height persists across reruns; the launched **showcase** shares the same resizable panel); the `st.chat_input` docks inline and autofocuses on entry/after sending (`focus.*`); a live `st.status` shows each stage.<br>• **Controls** — a bordered panel (Vector index + **Top results**, Answer model + Tone) and an **:material/tune: Advanced options** panel with a standalone **Inspect** toggle above collapsed pipeline-stage expanders (**Helper model** · **Retrieval** (decompose + re-rank) · **Answer** · **Follow-ups** · **Memory**): re-ranking `Off`/`Local`/`LLM`, a curated **Auxiliary model** selectbox (`CONV_RAG_AUX_SIZE_BANDS` via `aux_model_choices`), a follow-up threshold slider, a 1-5 **Decomposition limit** (`1` = off; sub-questions ordered most-important-first so the cap keeps the top ones) and a 0-5 **Follow-up limit** (`0` = off), six expert tuning knobs — **Follow-up check depth**, **Answerability passages**, **Memory summary start**, **Summary word limit**, **Recent turns in answers**, and **Recent turns for planning** — plus an **Answer creativity** temperature slider (0.0-1.0) and a **Prompt-injection prevention** toggle (default on — sanitises + spotlights the retrieved knowledge against a poisoned source/index) (both in the **Answer** group) (defaults from `CONV_RAG_FOLLOWUP_PROBE_K` / `CONV_RAG_ANSWERABILITY_CHUNKS` / `CONV_RAG_STATE_SUMMARY_START_TURN` / `CONV_RAG_STATE_SUMMARY_MAX_WORDS` / `CONV_RAG_ANSWER_RECENT_TURNS` / `CONV_RAG_PLAN_RECENT_TURNS` / `CONV_RAG_ANSWER_TEMPERATURE`) — an **Inspect mode** toggle (its on/off preference persists across session switches), and a tabbed **prompt-template editor** (LLM-stage tabs hide when off) plus app-only **Welcome** / **Error** / **Follow-up intro** / **No follow-ups** message tabs (one alternate per line, random per turn) — edits save to the session's `conversational_rag/snapshot.json` → shipped `config/conversational_*_prompt.txt` → library default.<br>• **Inspect mode** — a collapsed **:material/search: Inspect** expander: a two-column, 4-row metadata grid (left: **Decomposition / Retrieval** merged plus Re-ranking / Answer / Follow-ups as time·`Tok`/`kTok`; right: **State** then the models used) + per-stage tabs (Answer / Decomposition / Retrieval / Follow-ups / Conversation state / Diagnostics), each LLM stage holding its parsed result + nested **Prompt** / **Response** sub-tabs (persisted); **Decomposition** notes "showing N of M" when the model proposed more sub-questions than the limit, and **Retrieval** names the re-ranker that ran (`off`/`local`/`llm`, or `reused (no re-ranking)` when you clicked a follow-up — that reuses the follow-up's pre-checked passages, so planning, retrieval and re-ranking are skipped and you may see fewer passages with no badge), lists every sub-question's hits and tucks the lower-ranked passages the answer did not use into a **:material/visibility_off: Lower-ranked — not sent to the model** section; the **Follow-ups** tab numbers the Answerability list (`1 · `, `2 · `, …) and, directly beneath it, labels each answerability probe expander `Answerability probe N · 🔴 No · 56%` where **N is that follow-up's row in the list above** (so you can connect a probe to the question it checked) — verdict read from the probe's own YES/NO reply, confidence mapped to the follow-up (kept + dropped, falling back to the full `evaluated_followups` set for a borderline-kept candidate bumped out of the shown top-N); only borderline follow-ups (those between the drop/keep thresholds) get a probe, so the numbers are non-contiguous; **Conversation state** leads with **Recent questions** (the rewritten, standalone form of your last few questions, carrying the tab's hover hint) then **Summary** / **Entities** (tight bold-key `key: value` bullets) / **Open threads** — the full state (entities, recent questions, open threads, asked-history) is persisted per turn so a browser refresh restores it (not just the summary); benign re-rank / no-follow-up notices surface here.<br>• **Follow-ups** — validated suggestions render inside the chat panel as their own compact bubble under the answer (an editable intro + link-styled buttons, or a **No follow-ups** nudge).<br>• **Conversations** — a **:material/add: New** button + picker group a session's turns; each turn persists to `conversational_rag/transactions.jsonl` (pinnable) tagged with `conversation_id` + `transaction_id`, so reopening rehydrates the picker and replays a conversation from disk (titled from the rewriter's rolling summary). The page's live options + prompt edits also snapshot to `conversational_rag/snapshot.json` each turn (mirroring `build.json`), so a reload — or importing the exported session into a fresh session/browser — restores them.<br>• **Token usage** panel (shared `rag_shared/token_usage_ui.py`; Step 5's `conversational_token_ui` adds ms transaction times, merges repeated same-process calls into `N× …` rows, and a merged `ID` column (conversation_id + transaction_id, `CONV_RAG_TXN_ID_DELIMITER`-joined)) + the standard **Output Files** section.<br>• **Build & launch** (`conversational_rag_build_ui` + `build_manager`, pure `build_manager` is unit-tested) snapshots the settings and all 10 prompts into one `build.json` and copies the index into a `rag_build_<NN>_<word>/<timestamp>/` run folder (like `crawl_`/`vector_`) that references the session's index instead of copying it (deleting an index is blocked while a build references it; Export re-bundles a fresh copy so the zip stays portable); each build appears in the **Output Files** tree with **Export** (signed, re-importable), **Launch** (a readable 5-word `?showcase=<five_words>` link — rocket icon + label — that opens a chrome-less, read-only showcase chat in a new tab via `showcase_route.maybe_render_showcase` — private per visitor, the visitor's latest conversation auto-selected on load, with a **drag-resizable** chat panel; Inspect and the Token-usage panel opt-in via `?inspect`/`?showToken`), **Load** (confirm dialog), **Rename this folder** (keeps `build.json`'s name in sync via `rename_build`), and **Delete this folder** (red), with its Token usage panel (rendered directly under the showcase chat history it summarizes) above the action row.<br>• Non-UI helpers live in `app_support/conversational_rag/` (`conversation_manager`, `conversational_rag_form_ui`, `conversational_prompts`, `conversational_token_ui`, `followup_cache`, `conversational_rag_history`, `session_snapshot`, `showcase_conversation_storage`). |

When a page grows complex, keep page-specific state keys prefixed with the page id and move reusable non-UI logic into `src/app_support/` or the core `crawl4md` package instead of importing from `streamlit_app.py`.

### `pages.py` — workflow page registry

Pure logic; no Streamlit imports. `APP_PAGE_SPECS` defines the five workflow steps, translated navigation-label keys, title/subtitle keys, icons, URL paths, page module names, and placeholder-copy keys. `streamlit_app.py` turns these specs into `st.Page` entries and uses the selected spec to render the shared header.

Keep page metadata here when adding, renaming, or reordering workflow pages. Keep page content in `app_pages/`, and keep all visible page text in `i18n/en.py` and `i18n/id.py`.

### `controls.py` — button definitions

Pure logic; no Streamlit imports. `crawl_action_buttons(state, ...)` returns a tuple of
`CrawlActionButton` dataclasses describing which buttons to show, their labels, icons, and
disabled state. `streamlit_app.py` iterates the tuple and renders each one inside a
`st.form_submit_button`.

This separation makes it easy to unit-test state-machine transitions without needing a
Streamlit environment.

### `crawl/form_defaults.py` and `crawl/form_ui.py` — crawl settings

`crawl/form_defaults.py` is pure Python and owns the default crawl settings used when the form first
loads or resets after a terminal crawl state. That includes advanced crawler controls that map
directly into `CrawlerConfig`, such as the `max_concurrent` parallel fetch setting. `crawl/form_ui.py`
is a UI module: it imports Streamlit, renders the crawl settings form, and returns the submitted
values to `streamlit_app.py`.

`streamlit_app.py` still owns `st.session_state`; it passes the active strings, defaults, and
disabled state into `render_crawl_form()`.

### `auth/` — crawl authentication credentials

Per-session HTTP (Basic/Bearer) credentials so the crawler can open protected pages. The
**Authentication** panel (`auth/auth_ui.py`, a collapsed expander rendered below the crawl form)
adds and deletes credentials (add and delete only — no view or edit). App-layer only; the
libraries stay auth-agnostic and receive resolved headers through `CrawlerConfig.secret_headers`.

- `auth/crypto.py` — `CredentialCipher` / `derive_credential_key`: Fernet encryption keyed by the
  app's `ZIP_SIGNING_SECRET` joined with the session id, so each session's secrets encrypt under a
  distinct key and a file lifted to another session is undecryptable.
- `auth/credentials.py` — the pure Pydantic `HttpCredential` model plus `http_authorization_header`
  and the longest-URL-prefix matcher `select_http_secret_headers`. `SECRET_FIELDS` lists what the
  store encrypts.
- `auth/store.py` — encrypted persistence under `<session>/authentication/credentials.json` (only
  display metadata in clear text; sensitive fields in an encrypted `payload`). `list_credential_rows`
  reads metadata without the cipher (rendering never decrypts); `load_credentials` decrypts at crawl
  time; `resolve_http_secret_headers` matches a seed URL to an `Authorization` header;
  `delete_credentials` removes selected ids.

The shell's `_start_job` calls `resolve_http_secret_headers` and sets `CrawlerConfig.secret_headers`
after `build_configs`, so auth reaches the browser but never the form values or the run-metadata
front matter. The credential list renders as an `st.dataframe` with row-selection + a Delete selected
confirm. The credential file surfaces in the Output Files tree, encrypted, so a preview or download
never leaks a secret.

### Step 2 — Build Vector Index

Step 2 mirrors Step 1's shell pattern and is backed by the UI-independent
`vector_indexer` library (chunking, embeddings, and a ChromaDB vector store behind an
interface). The app owns only input collection, the background job, and result display.

- `app_pages/vector_index.py` — content area; receives a `VectorIndexPageContext` from the shell and renders the form, the start/stop confirmation dialog, the live progress/result area, and the reused output-files panel.
- `vector_index/vector_form_ui.py` — the form renderer plus pure, testable helpers: `crawl_result_options` (build the crawl-result multiselect), `has_index_inputs` (validate that at least one file is selected or uploaded), `embedding_model_info_for` (per-model dimension limits + local/cloud metadata, from the library catalog), `embedding_model_label` (tag a model as local or cloud), and `resolve_embedding_model_choices` (order the dropdown and pick its default from `VECTOR_EMBEDDING_MODELS` / `VECTOR_DEFAULT_EMBEDDING_MODEL`, validated against the library's supported models). The embedding model and dimension render above the form so the dimension input only offers values the selected model supports; the dropdown lists `all-MiniLM-L6-v2` first and pre-selects `amazon.titan-embed-text-v2:0` (a cloud model needing AWS credentials) by default. Crawl inputs are discovered with `artifact_store.crawl_results.list_crawl_result_files`.
- `vector_index/vector_index_jobs.py` — `start_vector_index_job` runs `VectorIndexer.run` in a daemon thread, saves uploaded files under the run directory, and emits `started` / `progress` / `completed` / `failed` / `cancelled` events through a queue. `progress` events carry either a pipeline `stage` or per-chunk counts; `vector_progress_fraction` maps them to a labelled progress bar. `IndexingResult` warnings/errors are emitted as structured `LibraryMessage` dicts (the UI localizes them via `i18n.localize_message`); `embedding_error_hint_key` maps an embedding error **code** (not string matching) to a cause-specific hint key so the UI can recommend a fix (set an API key, configure AWS credentials, check the network, or use the local offline model). `request_cancel` sets a cooperative cancel flag; `drain_events` feeds the live area.

Session keys are prefixed with `vector_index_` and kept separate from crawl keys. The shell
provides `_start_vector_index_job`, `_stop_vector_index_job`, a `vector_index_`-scoped stop
dialog, and a live-area fragment, then reuses the existing `_render_downloads` panel so vector
outputs appear in the same file tree. Outputs are written under
`outputs/streamlit_sessions/session_<id>/vector_<id>/<timestamp>/`.

Cloud embedding models (Amazon Titan, OpenAI) read credentials from the environment and fail
gracefully when unconfigured — indexing then reports a cause-specific error (missing API key, missing
AWS credentials, or a network problem) and recommends the local offline model; it never silently falls
back. The form defaults to that local model, which needs no credentials and downloads once (~80 MB) on
first use; set `SSL_CERT_FILE`/`REQUESTS_CA_BUNDLE` on a corporate network so that one-time download
can succeed.
See [../../src/vector_indexer/README.md](../../src/vector_indexer/README.md).

### `support.py` — compatibility exports

No Streamlit imports. Keeps the existing `app_support.support` import surface stable while
delegating implementation to smaller pure-Python modules:

| Group | Functions |
| --- | --- |
| **`session_manager.py`** | `SessionRecord`, ID generation, session serialization, safe paths, session cleanup |
| **`generated_files.py`** | `GeneratedFile`, `TextPreview`, output listing, download-tree building, activity-log lookup, text previews |
| **`crawl/crawl_jobs.py`** | `CrawlJob`, config building, progress estimates, crawl-thread lifecycle, event mapping |

New code can import from the focused module directly. Existing code may continue importing from
`support.py`.

---

## Event / State Lifecycle

Each crawl runs in a **background daemon thread**. The thread communicates with the UI through
a `queue.Queue[dict]` (the `CrawlJob.events` field). Events are drained on every Streamlit
rerun by `_drain_job_events`.

```mermaid
stateDiagram-v2
  state "idle" as Idle
  state "running" as Running
  state "cancel_requested" as CancelRequested
  state "stopped" as Stopped
  state "completed" as Completed
  state "failed" as Failed

  [*] --> Idle: app first load
  Idle --> Running: user clicks Start / emits started
  Running --> Running: emits crawl_status
  Running --> Running: emits page_processed
  Running --> CancelRequested: user clicks Stop / emits cancel_requested
  CancelRequested --> Stopped: thread emits cancelled
  Running --> Completed: thread emits completed
  Running --> Failed: thread emits failed
```

Full `job_state` values and the transitions that produce them:

| State | What triggered it |
| --- | --- |
| `idle` | App first load |
| `running` | User clicked **Start** |
| `cancel_requested` | User clicked **Stop** while running |
| `stopped` | Thread confirmed cancellation after a Stop request |
| `completed` | Thread finished all pages successfully |
| `failed` | Thread threw an unhandled exception |

Parallel crawl progress uses generic event fields from the core crawler. `active_url_count` and
`next_url_count` are authoritative counts; `active_urls` and `next_urls` are capped previews for
display. The app renders counts plus previews so any supported Parallel fetches value stays compact.
Activity logs record concurrent reads as batch entries such as `Reading page batch (5 concurrent)`.
Live charts are native Streamlit charts rendered right before the Activity log panel:

- Crawl totals by second, minute, or hour: discovered, successful, and failed cumulative areas
  with the page limit shown as a line
- Processing pace over time: seconds per processed page attempt, excluding discovered-only URL
  events

For reload-safe chart history, the app prefers `progress_history.jsonl` (written by the core crawler
in each crawl's `logs/` subdirectory) and falls back to in-memory samples captured from live events
when that file is not available yet. On a browser refresh mid-crawl the re-attached session reseeds
its in-memory history from that file, so the chart keeps the full series instead of a single point.

---

## Start / Stop Sequence

```mermaid
flowchart TD
  Initial["Initial load"] --> Idle["job_state = idle<br/>Start enabled<br/>settings editable"]
  Idle --> StartClick["User clicks Start"]
  StartClick --> StartJob["_start_job(values)"]
  StartJob --> BuildConfigs["build_configs(values)<br/>CrawlerConfig + PageConfig"]
  BuildConfigs --> CrawlId["create fresh crawl_id"]
  CrawlId --> LaunchJob["start_crawl_job(...)"]
  LaunchJob --> Running["job_state = running<br/>settings disabled<br/>visible action is Stop"]

  Running --> StopClick["User clicks Stop"]
  StopClick --> StopJob["_stop_job()<br/>job_state = cancel_requested"]
  StopJob --> RequestCancel["request_cancel(job)<br/>sets cancel_event<br/>queues cancel_requested"]
  RequestCancel --> WorkerStops["Background thread sees cancel_event<br/>finishes current page<br/>emits cancelled"]
  WorkerStops --> DrainCancelled["_drain_job_events()<br/>maps cancelled to stopped"]
  DrainCancelled --> Stopped["clear active job<br/>reset form defaults<br/>keep active_output_dir visible"]

  Stopped --> StartAgain["User clicks Start again"]
  StartAgain --> CrawlId
```

Stop is cooperative: the worker is not force-killed. `SiteCrawler` owns sidecars and final
output regeneration so completed pages are still written into the final output folder. The
app does not persist crawl state and does not load any previous crawl when starting again.

---

## Session and Path Safety

Each browser stores known session IDs and UTC creation times in localStorage under a versioned
`crawl4md` key. The same payload also stores portfolio-modal `last shown` and `last dismissed`
UTC timestamps so the personal intro prompt can respect its repeat interval. The app reads those
records through a small inline `st.components.v2` bridge, validates session IDs server-side, and
selects the newest valid session on page load. If localStorage has no valid sessions, the server
creates one safe ID, sends it back to the bridge for storage, and selects it. Users can switch
sessions with the searchable `st.selectbox()` or create a new session with the adjacent button.

**Load Session dialog** — the 📁 button next to the session selector opens a modal dialog that
accepts a session ID typed or pasted by the user. This lets someone restore a session from
another browser, device, or after clearing browser cache. The dialog:

1. Validates the pasted ID against `^[a-z0-9_-]+$` — rejects empty or unsafe values.
2. Checks that `outputs/streamlit_sessions/session_<id>/` exists on the server.
3. If the session is already in the browser's records, shows a toast and switches to it without
   creating a duplicate.
4. If found but not yet local, registers the record in browser localStorage, then selects it.
5. Calls `touch_session()` to reset the session's mtime so the retention clock (`SESSION_RETENTION_DAYS`, default 7) restarts.

The button is disabled while a crawl is running (`_STATE_RUNNING` / `_STATE_CANCEL_REQUESTED`)
to prevent switching sessions mid-job. Error messages are translated via the i18n catalog
(`DIALOG_LOAD_SESSION_INVALID_ID`, `DIALOG_LOAD_SESSION_NOT_FOUND`,
`DIALOG_LOAD_SESSION_ALREADY_LOADED`).

Session IDs use a readable format based on the EFF large wordlist. The pattern is controlled by
two constants in `session_manager.py`:

- `_READABLE_SESSION_WORD_COUNT` — number of EFF words per session ID (≥1)
- `_READABLE_ID_DIGITS` — digits appended after the words; `0` means words only

Examples: `2` words + `0` digits → `"boulder_river"` · `4` words + `6` digits →
`"stone_apple_river_oak_482917"` · `1` word + `2` digits → `"cedar_07"`.
Crawl IDs for Start clicks use a zero-padded sequence plus one readable word: `01_boulder`.
Existing timestamp-prefixed crawl IDs remain readable for older output folders.
To revert to the legacy `token_urlsafe` IDs, set `_USE_READABLE_IDS = False`.
Wordlist provided by the Electronic Frontier Foundation (eff.org), licensed CC-BY 4.0.

All output lives inside:

```mermaid
flowchart TD
  Browser["Browser localStorage<br/>known session IDs and creation times"] --> Bridge["inline CCv2 bridge"]
  Bridge --> Validate["validate_safe_id(id)<br/>server-side filtering"]
  Validate --> SessionsRoot["outputs/streamlit_sessions/"]
  SessionsRoot --> SessionFolder["session_{session_id}/<br/>one folder per browser session"]
  SessionFolder --> CrawlFolder["crawl_{crawl_id}/<br/>one folder per Start click"]
  CrawlFolder --> TimestampRoot["{timestamped-dir}/<br/>created by SiteCrawler"]
  TimestampRoot --> ReadRequest["file listing or preview request"]
  ReadRequest --> Containment["ensure_within_root(root, path)"]
  Containment --> Safe{"Path stays inside root?"}
  Safe -->|Yes| Serve["serve metadata or file content"]
  Safe -->|No| Reject["raise ValueError"]
```

`ensure_within_root(root, path)` is called before every file read or listing. It resolves
both paths and raises `ValueError` if `path` escapes `root`. This prevents path-traversal
attacks when any server-generated path is forwarded back into a file read. Browser-provided
session records are treated as untrusted input and filtered through `validate_safe_id()` before
they can affect any server-side path.

`validate_safe_id(id)` enforces that IDs only contain `[a-z0-9_-]` before they are
interpolated into directory names.

Session folders whose files have been inactive longer than the retention window
(`SESSION_RETENTION_DAYS`, default 7 — see [CONFIGURATION.md](../../docs/CONFIGURATION.md#settings-non-secret))
are removed by `cleanup_old_sessions_with_lock` after browser session hydration (using a
`.cleanup.lock` file so only one Streamlit worker runs the cleanup). The shell reads the window
from `get_settings().session_retention_days` and passes it into the cleanup call; loading or
crawling in a session calls `touch_session()`, which resets its clock. Session IDs known to the
browser are passed as active IDs so the selector does not point to folders removed during the
same startup.

---

## Generated Files in the App

The files shown in the download tree are produced by the core `crawl4md` library. The app
presents those files without transforming their content; when multiple successful content files
are ready, the ready-result button may create an app-owned `final/success_content.zip` archive
for a single download. For the full file reference (purposes, naming conventions, and cleanup
behavior), see [Output Structure](../../README.md#output-structure) in the root README.

**Exploring a crawl in 3D.** Each `crawl_*` folder's action row carries a second control —
**:material/bubble_chart: Explore in 3D**, sitting right of its **Export** button — and the
**📦 Crawl results ready** panel offers the same control beside its **Download** button (split 50/50).
Either opens an interactive Three.js "universe" of the crawl in a new browser tab: one planet per page (sized by page weight, surfaced by information richness, coloured by crawl status — **failed pages become realistic asteroids** (dark, irregular rocky bodies whose lumpy shape and cratered surface are procedurally generated from each page's URL — a displaced icosphere with a seeded canvas texture — so every failed page looks distinct; they emit no light and stay below the bloom threshold, so the scene's bloom lights only the suns and the trajectory lines) — ringed when large), the
seed page as a central sun, each page's children orbiting that page (a nested orrery) so busy pages
fling their sub-pages out into their own separated clusters, and orbit-links to the page each was
discovered from that shimmer with a lone **electron** drifting back and forth (random per-link
timing/direction) while the link is unselected; a **failed page** additionally keeps a **red**
spoke to its parent that carries its own travelling light, so failed pages stand out when you zoom
out (asteroid shape + moving red link). A HUD **Scale** slider (0.2×–5×, default 1×), docked at the
bottom, scales every body live while the orbits stay fixed. Hovering a
planet shows its details and lights the link chain back to the root in **yellow** (with a travelling
light too); clicking lights its
chain in **green** and opens a side panel
with the full record and a live preview of the page (with an "open in a new tab" fallback for sites
that block embedding). Ambient motion (planet orbits and spin, starfield drift, and a slow camera
auto-revolve) plays only while the viewer is idle and eases in/out, so grabbing the scene calms it
and it gently resumes about ten seconds after the last interaction. The viewer opens with its
**Controls** panel collapsed and is a self-contained page, published as a static file
(`app_support/site_graph_3d/static_publish`) under `static/orrery/<session>/` and served at the
`app/static` URL (`server.enableStaticServing`), so the tab is **refreshable and shareable** — the
crawler and libraries are untouched. Backend logic lives in the pure `app_support/site_graph_3d/`
package (`graph_data`, `viewer_assembler`, `viewer_labels`, `static_publish`); `launcher.py` mounts
the inline CCv2 component. Published files are namespaced by session id and pruned with their session
(readable by anyone with the link); three.js loads from a pinned CDN, so the new tab needs internet
access.

**Downloading a folder as a zip.** Each top-level `crawl_*`/`vector_*` run folder — plus the fixed
`search_history` and `basic_rag_qa_history` folders — carries an **Export** button (the
`:material/folder_zip:` icon) at the start of its action row, before the **Rename this folder** and
**Delete this folder** buttons (a `crawl_*` folder's **Explore in 3D** control sits after Export;
Rename is shown on `crawl_*`/`vector_*` run folders and `rag_build_*` folders, not the fixed history
folders). It serves an in-memory
archive of the folder's full contents — nested under the folder's own name so extracting recreates
it — named `<folder>.zip`. The pure
`generated_files.build_folder_zip_bytes(session_root, relative_path)` builds it (validating with
`ensure_within_root`, refusing the session root); `folder_zip_cache_token` keys an `@st.cache_data`
wrapper so the archive is rebuilt only when the folder's contents change. The button respects the
app download-size guard (`UI_DOWNLOAD_LIMIT_MB`): an oversized folder shows a disabled button with
a "too large" tooltip, like per-file downloads. Each download is signed with an HMAC `.crawl4md.sig`
sidecar (`ZIP_SIGNING_SECRET`) so it can later be re-uploaded. In the download tree each history
folder's panel is labelled with its created timestamp (read from the first record in `<folder>.jsonl`,
e.g. `search_history/2026-07-12_04-21-46 (12 July 2026 14:21 AEST)`) via
`generated_files.format_history_folder_label`, matching crawl/vector run-folder labels.

**Uploading a folder zip.** The Output Files subtitle links to an upload dialog (`Click here to
upload`). A chosen zip is verified with `verify_zip_bytes`; an altered file or a zip signed with a
different key is rejected in-dialog. A crawl/vector zip prompts a confirm dialog naming the
conflict-free folder it will become, then `generated_files.import_signed_zip` re-imports it under
the next free `crawl_*`/`vector_*` sequence and a success toast fires. A **history** zip
(`search_history`/`basic_rag_qa_history`) instead **replaces that history in place** via
`generated_files.import_history_zip` — whitelisted to those two folder names so a crafted zip can't
overwrite crawl/vector output. An upload always shows a confirm dialog first — a warning that the
existing history will be replaced when the session already holds it, otherwise a plain "imported
as" confirmation. The imported records (and, for Q&A,
the `prompt_template.txt`) reappear in the page's history panel on the next rerun. Extraction is
zip-slip-safe.

**Deleting a folder.** Each top-level `crawl_*`/`vector_*` run folder — and the fixed
`search_history` and `basic_rag_qa_history` folders — carries a red **Delete this folder** button
at the end of its action row. It opens a
confirmation dialog (permanent, advises downloading first) before
`generated_files.delete_generated_folder(session_root, relative_path)` removes the whole folder —
the pure helper validates with `ensure_within_root`, refuses the session root itself,
`shutil.rmtree`s the folder, and prunes emptied parents. All confirmation dialogs (crawl/index
stop, folder delete) share one `dialog_ui.render_confirm_dialog` helper (green keep + red
right-docked confirm) so they look and behave identically.

**Renaming a folder.** Each top-level `crawl_*`/`vector_*` run folder **and each `rag_build_*`
folder** carries a **Rename this folder** button (`:material/edit:`) to the left of Delete
(history folders are fixed-name system folders, so they get only Export + Delete). It opens a
dialog that shows the locked `<prefix>NN_` part (e.g. `crawl_01_`) inline **before** a text field
prefilled with — and auto-selected (`focus.select_widget_text`) — the editable **label only**, so
the prefix stays and the folder keeps its icon, collapsed label, and sort order. The field accepts
**letters, numbers, underscores, and dashes only** (no spaces or other symbols); the dialog is an
`st.form` (`enter_to_submit`) so **Enter** or the neutral **Confirm** button applies it in one step
and the Confirm handler runs in the render context (a successful rename `st.rerun()`s to close the
modal cleanly — no blank dialog). The pure
`generated_files.rename_generated_folder(session_root, relative_path, new_label)` rebuilds the name
from the locked part via `artifact_store.naming.split_sequence_label`, validates the label
(`ValueError` for an empty/unsafe/`<prefix>NN_`-breaking label, `FileExistsError` for a duplicate —
shown inline so the dialog stays open), and `os.rename`s within the session root
(`ensure_within_root`); a build routes through `build_manager.rename_build`, which also rewrites
`build.json`'s `name` so it stays in sync. Renaming a vector index that a Step 5 build references is
**blocked** with the same notice as delete (the build points at the folder by name), so no reference
silently breaks. On success the download caches clear and the tree refreshes.

**Folder layout under `outputs/streamlit_sessions/`:**

```mermaid
flowchart TD
  Session["session_{id}/<br/>browser session"] --> Crawl["crawl_01_{word}/<br/>one folder per Start click"]
  Session --> Search["search_history/<br/>semantic search log (JSONL + CSV)"]
  Crawl --> Timestamp["YYYY-MM-DD_HH-MM-SS/<br/>UTC SiteCrawler crawl root"]
  Timestamp --> Logs["logs/<br/>activity_log.*<br/>site_graph.jsonl<br/>progress_history.jsonl<br/>network_usage.csv"]
  Timestamp --> Rounds["round_N/<br/>intermediate snapshots"]
  Timestamp --> Final["final/<br/>primary output after merge and sort"]
```

**Why a new folder per Start click?** Each Start uses the next highest crawl number
(`crawl_01_word`, `crawl_02_word`, …, `crawl_10_word`) and `SiteCrawler` creates a fresh
UTC timestamped directory inside it. Previous crawls keep their files and remain downloadable
from the same session. Existing legacy folders such as `crawl_1_word` remain readable.

The download tree shows the UTC timestamp folder with a local-time companion label when the
timestamp can be parsed from the run folder or `logs/progress_history.jsonl`.

**Which files to open first:**

- `final/content_001_of_001.md` — the extracted content, sorted by URL path
- `final/diagnostics/` — supporting files: URL lists and any failed-page content
- `logs/activity_log.csv` — timestamped crawl diary in spreadsheet format

The `round_N/` folders are intermediate per-round snapshots. They are useful when a crawl was
stopped early or when you need to inspect a specific retry round; for a completed crawl, use
the files in `final/` instead.

---

## Data Flow (one crawl from click to download)

First, the UI turns form values into configs and starts one background worker.

```mermaid
flowchart TD
  User["User fills form and clicks Start"] --> Form["render_crawl_form()<br/>collect raw form values"]
  Form --> Configs["build_configs()<br/>validate and convert to CrawlerConfig + PageConfig"]
  Configs --> StartJob["start_crawl_job()<br/>create output dirs and spawn background thread"]
  StartJob --> Worker["Background worker thread"]
```

While the worker runs, queued events update live progress and generated files feed the
download area.

```mermaid
flowchart TD
  Worker["Background worker thread"] --> Crawl["SiteCrawler.crawl()"]
  Crawl --> Extract["ContentExtractor"]
  Extract --> Write["FileWriter"]
  Write --> GeneratedOutput["generated files on disk"]
  Crawl --> Events["job.events queue<br/>progress + terminal events"]

  Events --> ShellLoop["_render_crawl_event_loop()<br/>drain events + app-wide toasts"]
  ShellLoop --> LiveArea["_render_live_area()<br/>status, charts, activity log"]
  ShellLoop --> Downloads["_render_downloads()<br/>file table + previews"]
  GeneratedOutput --> Downloads
```

---

## Testing Map

| Test file | What it covers |
| --- | --- |
| `tests/test_controls.py` | Every `job_state` value → correct buttons (label, disabled, type) |
| `tests/test_form_defaults.py` | Default crawl form payload and independent dict creation |
| `tests/test_generated_files.py` | Pure generated-file tree building for nested downloads, human-readable file-size formatting, plus file and folder deletion with empty-parent pruning and path containment |
| `tests/test_dialog_ui.py` | Pure confirm-dialog CSS builder (scoped keys, green keep / red right-docked confirm) shared by every confirmation dialog |
| `tests/test_rag_ui.py` | Pure Steps 3-5 render helpers: ranked-result detail caption (chunk id / size / language), index-metadata rows (including `created_at` formatting), and Raw/Preview tab ordering |
| `tests/test_focus.py` | Client-side focus helper builds the correct `st-key-<key>` selector at zero height |
| `tests/test_progress_chart.py` | Pure chart helper behavior: live sample append, persisted JSONL parsing, cumulative/pace row derivation |
| `tests/test_pages.py` | Pure page-registry behavior for workflow ordering, placeholders, translated navigation labels, and importable page modules |
| `tests/test_support.py` | ID safety, browser session records, path helpers, file listing, session cleanup, progress, job start/stop with a fake `SiteCrawler` |
| `tests/test_support_facade.py` | Compatibility exports from the split helper modules |
| `tests/test_app_smoke.py` | App import/startup smoke coverage and preview CSS guardrails |
| `tests/test_streamlit_boundaries.py` | `.streamlit/config.toml` sets the right address and port; no config leaks to repo root; helper package stays Streamlit-free; page modules do not emit direct Streamlit toasts |

Tests mock `SiteCrawler` — no real network calls are made. The split between `streamlit_app.py`
(Streamlit imports) and the pure helper modules is what makes pure-Python testing possible.

---

## Common Extension Points

| Task | Where to look |
| --- | --- |
| Add a new form field | `render_crawl_form()` in `crawl/form_ui.py` + `default_form_values()` in `crawl/form_defaults.py` + `build_configs()` in `crawl/crawl_jobs.py` |
| Change action buttons or states | `controls.py` (`CrawlActionButton`, `crawl_action_buttons`) + `test_controls.py` |
| Add a new event type from the crawler | `job_state_from_event()` in `crawl/crawl_jobs.py` + `_drain_job_events()` in `streamlit_app.py` |
| Add a new output panel | A new page-local renderer in `app_pages/crawl4md.py` or a shell callback in `streamlit_app.py`; use `_render_live_area` for crawl-status panels and a separate fragment for selected-session downloads |
| Add or rename a workflow page | `app_pages/<page>.py` + `pages.py` + i18n keys in `en.py` / `id.py` + `tests/test_pages.py`; keep Steps 2-5 visually aligned with the crawler shell |
| Change retention or cleanup logic | `cleanup_old_sessions()` in `session_manager.py` + `test_support.py` |
| Add or change a confirmation dialog | `dialog_ui.render_confirm_dialog` (+ `confirm_dialog_css`) wrapped in a thin `@st.dialog` in `streamlit_app.py`; reuse for any keep/confirm modal |
| Change Semantic Search defaults | `app_pages/semantic_search.py` form + `RagConfig` top_k in `rag_engine` + `SEMANTIC_SEARCH_TOP_N` / `SEMANTIC_SEARCH_DEFAULT_TAB` in `settings.py` / `.env.defaults` |
| Change the Load Session dialog | `_load_session_dialog()` + `_register_and_select_session()` in `streamlit_app.py`; update i18n keys in `en.py` / `id.py` |
| Change the server port or theme | `apps/streamlit/.streamlit/config.toml` (theme inlined under `[theme]` / `[theme.light]` / `[theme.dark]`; set `base` to `"light"`/`"dark"` and drop the custom lines for the built-in look) |

---

## Running Locally

```bash
# From the repo root — install both packages (core + app):
pip install -e ".[dev]" -e "apps/streamlit[dev]"

# Recommended: launch from the repo root. dev.py forwards .streamlit/config.toml
# (theme + server settings) to Streamlit while keeping sessions under outputs/:
python dev.py run

# Manual alternatives — Streamlit also reads the script-level config.toml next to
# the entry point, so the inlined theme applies either way:
cd apps/streamlit && streamlit run streamlit_app.py   # sessions under apps/streamlit/outputs/
python -m streamlit run apps/streamlit/streamlit_app.py \  # from root; server flags explicit
  --server.address=0.0.0.0 --server.port=8501 \
  --server.enableStaticServing=true
```

The UI **theme** is a conservative blue/Inter/rounded look **inlined** in `config.toml` under `[theme]` / `[theme.light]` / `[theme.dark]`. `base` selects the built-in foundation — set it to `"light"` or `"dark"` and delete the custom lines to fall back to Streamlit's default look. The theme is inlined (not a separate file) so it loads identically whether the app runs from the repo root locally, in Docker, or on Streamlit Community Cloud — Streamlit resolves a `theme.base` *file* path against the working directory, which isn't the app folder in those setups. `dev.py run` also forwards the top-level scalars as flags and the Docker image copies the config into the container's working directory.

```bash
# Tests and lint:
python -m pytest apps/streamlit/tests/ -q
python -m ruff check apps/streamlit/streamlit_app.py apps/streamlit/app_pages/ apps/streamlit/src/ apps/streamlit/tests/
```
