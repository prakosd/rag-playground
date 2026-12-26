from __future__ import annotations

import logging

import pytest
from pydantic import ValidationError

from app_support.settings import Settings, get_settings


def test_settings_load_values_from_env_defaults() -> None:
    # .env.defaults is the single source of truth: Settings() reads every value
    # from it, since the model declares no in-code fallbacks.
    settings = Settings()

    assert settings.rag_top_k == 5
    assert settings.basic_rag_qa_top_results == 5
    assert settings.basic_rag_qa_default_tone == "Neutral"
    assert (
        settings.basic_rag_qa_prompt_template_file
        == "apps/streamlit/config/basic_rag_qa_prompt.txt"
    )
    assert settings.conv_rag_prompt_template_dir == "apps/streamlit/config"
    assert settings.conv_rag_session_token_quota == 5700000
    assert settings.conv_rag_session_cost_quota == 1.0
    assert settings.conv_rag_reranker == "llm"
    assert settings.conv_rag_decomposition_limit == 3
    assert settings.conv_rag_max_live_turns == 30
    assert settings.conv_rag_txn_id_delimiter == "_"
    assert settings.conv_rag_chat_panel_height_px == 460
    assert settings.conv_rag_followup_probe_k == 3
    assert settings.conv_rag_answerability_chunks == 2
    assert settings.conv_rag_state_summary_start_turn == 4
    assert settings.conv_rag_state_summary_max_words == 150
    assert settings.conv_rag_answer_recent_turns == 5
    assert settings.conv_rag_plan_recent_turns == 2
    assert settings.basic_rag_qa_session_token_quota == 5700000
    assert settings.basic_rag_qa_session_cost_quota == 1.0
    assert "Neutral" in settings.basic_rag_qa_tones.split(",")
    assert "echo" not in settings.rag_llm_models.split(",")
    assert "qwen.qwen3-32b-v1:0" in settings.rag_llm_models.split(",")
    assert settings.rag_default_llm_model == "apac.amazon.nova-lite-v1:0"
    assert settings.semantic_search_top_n == 5
    assert settings.semantic_search_default_tab == "raw"
    assert settings.vector_chunk_size == 600
    assert settings.vector_embedding_dimension == 512
    assert settings.vector_default_embedding_model == "amazon.titan-embed-text-v2:0"
    assert "all-MiniLM-L6-v2" in settings.vector_embedding_models
    assert settings.crawl_timeout == 60.0
    assert settings.crawl_max_file_size_mb == 10.0
    assert settings.ui_download_limit_mb == 500
    assert settings.portfolio_modal_first_delay_seconds == 60
    assert settings.portfolio_modal_repeat_days == 7
    assert settings.sessions_root == "outputs/streamlit_sessions"
    assert settings.session_retention_days == 7
    assert settings.storage_backend == "local"
    assert settings.storage_s3_bucket == ""
    assert settings.storage_s3_prefix == ""
    assert settings.backend_mode == "inprocess"
    assert settings.backend_url == "http://localhost:8000"
    assert settings.log_level == "INFO"
    assert settings.log_file == "logs/app.log"
    assert settings.crawl_default_urls == "https://www.ato.gov.au/"
    assert settings.crawl_include_only_paths == "ato.gov.au"
    assert settings.crawl_exclude_paths == "ato.gov.au/api/"
    assert settings.crawl_exclude_tags == "nav, script, form, style"
    assert settings.crawl_default_output_extension == ".md"
    assert settings.crawl_proxy_on_initial is False
    assert settings.crawl_undetected_retry is True


def test_settings_read_overrides_from_environment(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("RAG_TOP_K", "9")
    monkeypatch.setenv("VECTOR_CHUNK_SIZE", "900")
    monkeypatch.setenv("UI_PREVIEW_LIMIT_KB", "512")
    monkeypatch.setenv("SESSION_RETENTION_DAYS", "30")
    monkeypatch.setenv("SESSIONS_ROOT", "/data/sessions")
    monkeypatch.setenv("SEMANTIC_SEARCH_DEFAULT_TAB", "preview")
    monkeypatch.setenv("PORTFOLIO_MODAL_FIRST_DELAY_SECONDS", "5")
    monkeypatch.setenv("PORTFOLIO_MODAL_REPEAT_DAYS", "14")

    # The process environment takes precedence over the .env.defaults file.
    settings = Settings()

    assert settings.rag_top_k == 9
    assert settings.vector_chunk_size == 900
    assert settings.ui_preview_limit_kb == 512
    assert settings.session_retention_days == 30
    assert settings.sessions_root == "/data/sessions"
    assert settings.semantic_search_default_tab == "preview"
    assert settings.portfolio_modal_first_delay_seconds == 5
    assert settings.portfolio_modal_repeat_days == 14


def test_settings_warns_when_signing_secret_is_default(caplog: pytest.LogCaptureFixture) -> None:
    # .env.defaults ships the public development ZIP_SIGNING_SECRET; constructing
    # Settings with it must log a warning so an operator knows to override it.
    caplog.set_level(logging.WARNING, logger="app_support.settings")
    target = logging.getLogger("app_support.settings")
    target.addHandler(caplog.handler)
    try:
        Settings()
    finally:
        target.removeHandler(caplog.handler)

    assert any("ZIP_SIGNING_SECRET" in record.getMessage() for record in caplog.records)


def test_settings_no_warning_when_signing_secret_overridden(
    monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture
) -> None:
    monkeypatch.setenv("ZIP_SIGNING_SECRET", "a-unique-per-deployment-secret")
    caplog.set_level(logging.WARNING, logger="app_support.settings")
    target = logging.getLogger("app_support.settings")
    target.addHandler(caplog.handler)
    try:
        settings = Settings()
    finally:
        target.removeHandler(caplog.handler)

    assert settings.zip_signing_secret == "a-unique-per-deployment-secret"
    assert not any("ZIP_SIGNING_SECRET" in record.getMessage() for record in caplog.records)


def test_settings_rejects_default_secret_when_backend_http(monkeypatch: pytest.MonkeyPatch) -> None:
    # Networked (BACKEND_MODE=http) + the shipped default secret must fail fast, not just warn.
    monkeypatch.setenv("BACKEND_MODE", "http")
    with pytest.raises(ValidationError) as exc:
        Settings()
    assert "ZIP_SIGNING_SECRET" in str(exc.value)


def test_settings_rejects_default_secret_when_storage_s3(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("STORAGE_BACKEND", "s3")
    with pytest.raises(ValidationError) as exc:
        Settings()
    assert "ZIP_SIGNING_SECRET" in str(exc.value)


def test_settings_networked_ok_when_secret_overridden(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("BACKEND_MODE", "http")
    monkeypatch.setenv("ZIP_SIGNING_SECRET", "a-unique-per-deployment-secret")
    settings = Settings()  # networked but the secret is overridden → allowed
    assert settings.backend_mode == "http"


def test_sessions_root_setting_drives_default_root() -> None:
    # The per-session file root is env-driven; its default matches the historical
    # local path, so the seam changes nothing until an operator overrides it.
    from pathlib import Path

    from app_support import session_manager

    assert get_settings().sessions_root == "outputs/streamlit_sessions"
    assert Path("outputs") / "streamlit_sessions" == session_manager.DEFAULT_SESSIONS_ROOT
    assert Path(get_settings().sessions_root) == session_manager.DEFAULT_SESSIONS_ROOT


def test_settings_ignore_unrelated_secret_env_vars(monkeypatch: pytest.MonkeyPatch) -> None:
    # Secret credentials live alongside config in ".env"; the settings model must
    # ignore them rather than fail on unknown keys.
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "should-be-ignored")

    settings = Settings()

    assert not hasattr(settings, "aws_secret_access_key")


def test_settings_require_env_defaults_present(monkeypatch: pytest.MonkeyPatch) -> None:
    # With no env file and the relevant variables unset, the required fields are
    # missing — .env.defaults is mandatory because the model carries no in-code
    # fallbacks, so construction fails fast.
    for key in ("RAG_TOP_K", "VECTOR_CHUNK_SIZE", "CRAWL_LIMIT", "UI_DOWNLOAD_LIMIT_MB"):
        monkeypatch.delenv(key, raising=False)

    with pytest.raises(ValidationError):
        Settings(_env_file=None)


def test_get_settings_is_cached_singleton() -> None:
    assert get_settings() is get_settings()
