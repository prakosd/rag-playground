"""Typed, env-driven configuration for the Streamlit app.

This is the app's single source of deployment-tunable settings — the Python
equivalent of a React ``config.ts`` that loads ``process.env`` into a typed
``EnvironmentVariables`` object. Values are read (in increasing precedence) from
``.env.defaults`` (committed defaults), ``.env`` (local, git-ignored overrides),
and the process environment — which is what Streamlit Community Cloud uses, since
it exposes root-level ``secrets.toml`` keys as environment variables.

Only **non-secret** knobs live here. Credentials (``AWS_*``, ``OPENAI_API_KEY``)
stay as plain environment variables read by their own SDKs, so secrets never mix
with regular configuration.

The library config models (``crawl4md``/``vector_indexer``/``rag_engine``) remain
authoritative; these settings just let an operator change the *starting* values
per environment without editing code or redeploying.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from log4py import get_logger
from pydantic import model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_logger = get_logger(__name__)

_REPO_ROOT = Path(__file__).resolve().parents[4]
_ENV_DEFAULTS = _REPO_ROOT / ".env.defaults"
_ENV_LOCAL = _REPO_ROOT / ".env"

# The ZIP_SIGNING_SECRET shipped in .env.defaults for local development. It signs
# downloadable zips AND derives the per-session credential-encryption key, so any
# shared/hosted deployment must override it — the public default makes exported zips
# forgeable and stored credentials decryptable. Kept in sync with .env.defaults.
_DEV_DEFAULT_ZIP_SIGNING_SECRET = "rag-playground-prakosd-dev-zip-key"

__all__ = ["Settings", "get_settings"]


class Settings(BaseSettings):
    """Deployment-tunable, non-secret settings for the app.

    Each field maps to an UPPER_SNAKE_CASE environment variable of the same name
    (case-insensitive). Change a value in ``.env`` (local) or the Streamlit Cloud
    Secrets console (deployed) and restart the app — no code change or redeploy.

    Fields are **required** and carry no in-code fallbacks: ``.env.defaults``
    (committed) is the single source of truth for every default. Constructing
    ``Settings`` without that file — and without the matching environment
    variables — is a configuration error and fails fast.
    """

    model_config = SettingsConfigDict(
        env_file=(_ENV_DEFAULTS, _ENV_LOCAL),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── Step 1 · Crawl (crawl4md) ────────────────────────────────────────────
    # Default *starting* values for the crawl form; users can still override any
    # of these per crawl in the UI. Changing them sets the deployed app's
    # out-of-the-box defaults.
    #
    # Pages to crawl per seed URL before it stops discovering (the crawl breadth).
    crawl_limit: int
    # How many links deep to follow from each seed URL.
    crawl_max_depth: int
    # Parallel page fetches. Higher = faster but more load and WAF risk.
    crawl_max_concurrent: int
    # Pages buffered before each incremental flush to disk.
    crawl_flush_interval: int
    # Polite delay (seconds) between page fetches.
    crawl_delay: float
    # Extra retry rounds for failed pages (the crawler enforces a minimum of 3).
    crawl_max_retries: int
    # Seconds to wait for late content after a page loads.
    crawl_wait_for: float
    # Per-page navigation/extraction timeout, in seconds.
    crawl_timeout: float
    # Maximum size (MB) of a single extracted page file (larger pages are split).
    crawl_max_file_size_mb: float
    # Lines of activity log retained for the live crawl view.
    crawl_activity_log_size: int
    # Default seed URL(s) pre-filled in the crawl form (comma-separated for more
    # than one). Users can still edit these per crawl.
    crawl_default_urls: str
    # Default "only include" URL filter(s), comma-separated (substring or regex).
    crawl_include_only_paths: str
    # Default "skip" URL filter(s), comma-separated (substring or regex).
    crawl_exclude_paths: str
    # Default HTML tags stripped before extraction, comma-separated.
    crawl_exclude_tags: str
    # Default output file extension for extracted pages (".md" or ".txt").
    crawl_default_output_extension: str
    # When True, the initial crawl also routes through the configured proxies
    # (the CRAWL_PROXIES secret); when False (default) proxies are used only on
    # retry rounds. Has no effect unless CRAWL_PROXIES is set.
    crawl_proxy_on_initial: bool
    # Opt-in SSRF guard for crawling: when True, the crawler refuses seed/discovered/download
    # URLs that resolve to private, loopback, or link-local addresses (including cloud-metadata
    # endpoints). Default False preserves local use; enable it for a shared/hosted deployment
    # where untrusted users submit crawl URLs. See docs/SECURITY.md.
    crawl_block_private_networks: bool
    # When True (default), retry rounds escalate to the undetected (Patchright) browser and a
    # domain flagged blocked during the standard round has its remaining URLs deferred straight
    # to that retry. When False, retries reuse the standard stealth browser (faster/lighter,
    # weaker against WAFs). See docs/CONFIGURATION.md.
    crawl_undetected_retry: bool

    # ── Step 2 · Vector index (vector_indexer) ───────────────────────────────
    # Tokens per chunk. Larger keeps more context together but retrieves coarser
    # matches; smaller is more precise but produces more chunks.
    vector_chunk_size: int
    # Overlap between adjacent chunks, so context is not cut at boundaries.
    vector_chunk_overlap: int
    # Default embedding vector size. Must be supported by the chosen model;
    # smaller = cheaper/faster search, larger = potentially higher quality.
    vector_embedding_dimension: int
    # Default number of parallel embedding workers. Cloud models (Titan/OpenAI)
    # index faster with more; the local ONNX model is forced to 1 worker.
    vector_index_workers: int
    # Embedding models offered in the Vector Index dropdown, in display order
    # (comma-separated). Unknown ids are ignored; supported models not listed
    # here are still appended so none disappear.
    vector_embedding_models: str
    # The embedding model pre-selected in that dropdown.
    vector_default_embedding_model: str

    # ── Steps 3-5 · RAG (rag_engine) ─────────────────────────────────────────
    # Chunks retrieved as context for QA/conversational answers. More = broader
    # context but more tokens/noise.
    rag_top_k: int
    # Top matches (highest similarity) retrieved as knowledge on the Simple RAG
    # Q&A page (Step 4).
    basic_rag_qa_top_results: int
    # Tones offered on the Step 4 Tone selector (comma-separated), in order.
    basic_rag_qa_tones: str
    # The tone pre-selected on the Step 4 Tone selector.
    basic_rag_qa_default_tone: str
    # Path (relative to the repo root) to the Step 4 prompt template file. Edit
    # that file to reword the generated prompt without a code change; a missing
    # or empty file falls back to the built-in rag_engine default.
    basic_rag_qa_prompt_template_file: str
    # Per-session token budget shown on the Step 4 Token usage panel. The panel's
    # % Usage is the session total divided by this quota. Display-only; it does
    # not block sending.
    basic_rag_qa_session_token_quota: int
    # Per-session USD cost budget shown beside the token quota (drives the panel's
    # $ Usage %). Display-only; overridable per deploy; it does not block sending.
    basic_rag_qa_session_cost_quota: float
    # Language models offered on the RAG pages (comma-separated rag_engine
    # catalog ids), in display order. Unknown ids are ignored.
    rag_llm_models: str
    # The language model pre-selected on the RAG pages.
    rag_default_llm_model: str
    # Comma-separated size bands (XS, Small, Medium, Large, XL, Frontier) shown in
    # the RAG model picker; models outside these bands are hidden.
    rag_llm_size_bands: str
    # Default number of ranked matches shown on the Semantic Search page.
    semantic_search_top_n: int
    # Default open tab for each Semantic Search result card: "raw" or "preview".
    semantic_search_default_tab: str

    # ── Step 5 · Conversational RAG (rag_engine) ────────────────────────
    # Default re-ranking strategy: "off", "local" (on-device cross-encoder), or
    # "llm" (reuses the auxiliary model). Users can switch it per session; set
    # "llm"/"off" on memory-limited hosts to avoid loading the local model.
    conv_rag_reranker: str
    # Passages kept (after re-ranking) as context for the answer.
    conv_rag_rerank_top_n: int
    # Small helper models offered as the Step 5 "Auxiliary model" (comma-separated
    # rag_engine catalog ids) for decomposition/state/follow-ups/LLM re-rank.
    conv_rag_aux_models: str
    # The auxiliary model pre-selected on Step 5.
    conv_rag_default_aux_model: str
    # Comma-separated size bands (XS, Small, …) the auxiliary-model list is limited
    # to, so only genuinely small helper models (micro/mini/lite) are offered;
    # larger or unpriced ids are dropped even if listed in conv_rag_aux_models.
    conv_rag_aux_size_bands: str
    # Decomposition limit (1-5): 1 = off (treat the message as one question), 2-5 =
    # split a multi-part question into at most this many standalone sub-questions.
    conv_rag_decomposition_limit: int
    # Whether follow-up suggestions start on (toggleable).
    conv_rag_followups_enabled: bool
    # When True, follow-ups run concurrently with the answer (faster, no answer
    # awareness); False (default) runs them after the answer for better continuity.
    conv_rag_followups_parallel: bool
    # Follow-up validation thresholds (0-1 similarity): at/above keep, at/below
    # drop, in between the model decides. Keep drop <= min.
    conv_rag_followup_min_score: float
    conv_rag_followup_drop_score: float
    # Number of validated follow-up buttons shown.
    conv_rag_followup_show_count: int
    # When validating a suggested follow-up, how many passages its probe search pulls
    # back (the depth checked for answerability). Users adjust it per session.
    conv_rag_followup_probe_k: int
    # How many of those top passages the model reads to judge a borderline follow-up's
    # answerability (never more than the probe depth above).
    conv_rag_answerability_chunks: int
    # Turn from which the model starts summarising the rolling conversation memory;
    # earlier turns just track recent questions verbatim.
    conv_rag_state_summary_start_turn: int
    # Word cap for the rolling conversation summary the model keeps as its memory.
    conv_rag_state_summary_max_words: int
    # Recent back-and-forth turns shown to the answer prompt so the model can resolve
    # references like "it"/"that"; 0 = none.
    conv_rag_answer_recent_turns: int
    # Recent turns shown to the query-planner prompt (and kept as the memory's
    # "recent questions" window); 0 = none.
    conv_rag_plan_recent_turns: int
    # Answer-model sampling temperature (exposed 0.0-1.0 in Step 5): 0 = focused and
    # repeatable, higher = more varied wording. 0 suits grounded RAG answers; the
    # auxiliary model stays deterministic (0) regardless of this.
    conv_rag_answer_temperature: float
    # Default state of the Step 5 prompt-injection prevention toggle (users override per
    # session): on sanitises + spotlights the retrieved knowledge before the answer prompt to
    # blunt a poisoned source/index; off sends it verbatim. A mitigation, not a guarantee.
    conv_rag_injection_prevention: bool
    # Directory (relative to the repo root) holding the six Step 5 default prompt
    # files (answer/decompose/rerank/followups/answerability/state). Edit those to
    # reword a default without a code change; a per-session edit from the app's
    # prompt editor takes precedence, and a missing/empty file falls back to the
    # built-in library template.
    conv_rag_prompt_template_dir: str
    # Per-session token / USD budgets shown on the Step 5 Token usage panel (its %
    # Usage). Display-only; they never block a send. Mirror the Step 4 quotas but
    # cover every conversational LLM stage.
    conv_rag_session_token_quota: int
    conv_rag_session_cost_quota: float
    # Most recent Step 5 turns kept fully in memory; older turns keep their
    # question/answer text but shed retrieved-chunk payloads (they remain on disk
    # and reload via the conversation picker). Bounds a long chat's memory.
    conv_rag_max_live_turns: int
    # Delimiter joining a turn's conversation id and transaction id into the single
    # "ID" column of the Step 5 Token usage transaction table (e.g. p8dtwc_z50nla).
    # Use a URL-unreserved character so the combined id survives URL encode/decode.
    conv_rag_txn_id_delimiter: str
    # Height (px) of the Step 5 scrollable conversation panel; taller shows more of
    # the chat at once but pushes the composer and panels below it further down.
    conv_rag_chat_panel_height_px: int

    # ── Session lifecycle ────────────────────────────────────────────────────
    # Filesystem root under which every browser session's files (crawls, indexes,
    # histories, logs) are written. Relative paths resolve against the app's working
    # directory; set an absolute path (e.g. a mounted volume) for a containerized or
    # cloud deployment.
    sessions_root: str
    # Days an inactive browser session's files are kept before the startup
    # cleanup deletes them. Loading or crawling in a session resets its clock.
    session_retention_days: int
    # Storage backend for session artifacts: "local" (the default filesystem,
    # unchanged) or "s3" (Amazon S3 via the [s3] extra). Currently only session
    # cleanup consults it; library writes remain local (see docs/CLOUD_DEPLOYMENT.md).
    storage_backend: str
    # Target bucket and key prefix used only when STORAGE_BACKEND=s3.
    storage_s3_bucket: str
    storage_s3_prefix: str
    # How the app runs RAG compute: "inprocess" (default, libraries in-process) or
    # "http" (offload all compute — the Step 1 crawl + Step 2 index jobs and the read
    # path: retrieval, the Step 4 send, and the Step 5 conversational turn — to the
    # FastAPI backend at BACKEND_URL). See docs/CLOUD_DEPLOYMENT.md.
    backend_mode: str
    backend_url: str
    # Shared secret the frontend sends as the X-Backend-Token header to an authenticated
    # backend (when BACKEND_MODE=http). Empty (default) sends no header. Set the same value
    # here and in the backend's BACKEND_AUTH_TOKEN for a networked deployment; keep the real
    # value in .env / Cloud secrets, never in committed config.
    backend_auth_token: str

    # ── App UI limits ────────────────────────────────────────────────────────
    # Largest file (MB) the app will serve as a download (above this it is
    # shown but view-only).
    ui_download_limit_mb: int
    # Largest inline text preview (KB) before previews are truncated.
    ui_preview_limit_kb: int
    # Seconds between auto-refreshes of the live crawl/index progress panels.
    ui_live_refresh_sec: int
    # Seconds between auto-refreshes of the Output Files download panel.
    ui_downloads_refresh_sec: int
    # Shared key that signs downloadable zips so an exported folder can be
    # re-uploaded to an instance using the same key. Overridable per deployment.
    zip_signing_secret: str

    # ── Portfolio intro modal ────────────────────────────────────────────────
    # Seconds the personal intro pop-up waits after a first visit before it
    # appears (it is non-blocking — the app stays usable meanwhile). Lower shows
    # it sooner (0 ≈ immediately); raise waits longer.
    portfolio_modal_first_delay_seconds: int
    # Days before the intro pop-up may reappear after it is dismissed (the
    # dismissal time is kept in that browser's local storage). Lower brings it
    # back sooner; raise shows it less often.
    portfolio_modal_repeat_days: int

    # ── Logging ──────────────────────────────────────────────────────────
    # Minimum log level shown in the terminal and the log file (threshold model:
    # DEBUG < INFO < WARNING < ERROR; the user-facing WARN is accepted for
    # WARNING). Lower shows more detail; raise to WARNING/ERROR in production to
    # quiet the per-page developer traces without a redeploy.
    log_level: str
    # Per-session developer log file, written under each browser session's folder
    # (path relative to that session's directory) and surfaced in the Files panel.
    log_file: str

    @model_validator(mode="after")
    def _guard_default_signing_secret(self) -> Settings:
        # The secret protects both zip integrity and credential confidentiality.
        if self.zip_signing_secret != _DEV_DEFAULT_ZIP_SIGNING_SECRET:
            return self
        # On a networked deployment the public default is exploitable by others, so refuse to
        # start; locally (single-user) it is acceptable, so only warn loudly.
        if self.backend_mode == "http" or self.storage_backend == "s3":
            raise ValueError(
                "ZIP_SIGNING_SECRET is the shipped development default on a networked deployment "
                "(BACKEND_MODE=http or STORAGE_BACKEND=s3). Override it with a unique, "
                "high-entropy value per deployment — it signs downloadable zips and derives the "
                "credential-encryption key, so the public default is unsafe when the app is "
                "reachable by others."
            )
        _logger.warning(
            "ZIP_SIGNING_SECRET is the shipped development default; override it per "
            "deployment (it signs downloadable zips and derives the credential-"
            "encryption key, so the public default weakens both)."
        )
        return self


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide settings singleton (loaded once)."""
    return Settings()
