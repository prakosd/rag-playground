from __future__ import annotations

import importlib.util
from pathlib import Path

import pytest

_DEV_PATH = Path(__file__).resolve().parent.parent / "dev.py"


def _load_dev():
    spec = importlib.util.spec_from_file_location("dev_runner", _DEV_PATH)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


dev = _load_dev()


def test_venv_bin_uses_platform_dir(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dev.os, "name", "posix")
    assert dev._venv_bin("python") == dev.VENV_DIR / "bin" / "python"
    monkeypatch.setattr(dev.os, "name", "nt")
    assert dev._venv_bin("python") == dev.VENV_DIR / "Scripts" / "python.exe"


def test_playwright_args_adds_with_deps_only_on_linux(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dev.platform, "system", lambda: "Linux")
    assert dev._playwright_args() == ["install", "--with-deps", "chromium"]
    monkeypatch.setattr(dev.platform, "system", lambda: "Darwin")
    assert dev._playwright_args() == ["install", "chromium"]


def test_install_builds_editable_install_command(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(dev, "VENV_DIR", tmp_path)  # exists → skip venv creation
    monkeypatch.setattr(dev.platform, "system", lambda: "Darwin")
    monkeypatch.setattr(dev.subprocess, "run", lambda cmd, **_: calls.append(cmd))

    dev.install()

    assert any(".[dev,all]" in c and "apps/streamlit[dev]" in c for c in calls)
    assert any(c[-1].endswith("crawl4ai-setup") for c in calls)
    assert any("playwright" in c and "chromium" in c for c in calls)


def test_run_requires_venv(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(dev, "VENV_DIR", tmp_path / "missing")
    with pytest.raises(SystemExit):
        dev.run()


def test_run_silences_crawl4ai_cloud_banner(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: dict[str, object] = {}
    monkeypatch.delenv("CRAWL4AI_NO_CLOUD_NOTICE", raising=False)
    monkeypatch.setattr(dev.subprocess, "run", lambda cmd, **kwargs: captured.update(kwargs))

    dev._run(["echo", "hi"])

    assert captured["env"]["CRAWL4AI_NO_CLOUD_NOTICE"] == "1"


def test_streamlit_flag_renders_booleans_lowercase() -> None:
    assert dev._streamlit_flag(True) == "true"
    assert dev._streamlit_flag(False) == "false"
    assert dev._streamlit_flag(8501) == "8501"


def test_app_config_flags_forwards_server_and_inlined_theme() -> None:
    flags = dev._app_config_flags()

    assert "--server.address=0.0.0.0" in flags
    assert "--server.port=8501" in flags
    assert "--server.enableStaticServing=true" in flags
    # The theme is inlined in config.toml: base is a built-in keyword (never a file
    # path, which would not resolve when Streamlit runs from the repo root), and the
    # top-level scalar theme options are forwarded verbatim.
    assert "--theme.base=light" in flags
    assert any(flag.startswith("--theme.baseRadius=") for flag in flags)
    assert any(flag.startswith("--theme.font=") for flag in flags)
    # Nested [theme.light] / [theme.dark] tables are not forwarded as scalar flags;
    # Streamlit loads them from the script-level config itself.
    assert not any(flag.startswith("--theme.light") for flag in flags)
    assert not any(flag.startswith("--theme.dark") for flag in flags)


def test_app_config_flags_absent_config_returns_empty(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(dev, "APP_CONFIG", tmp_path / "missing.toml")
    assert dev._app_config_flags() == []


def test_app_config_flags_passes_builtin_theme_base_through(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    config = tmp_path / "config.toml"
    config.write_text('[theme]\nbase = "light"\n', encoding="utf-8")
    monkeypatch.setattr(dev, "APP_CONFIG", config)

    # "light"/"dark" are built-in names, forwarded verbatim (not resolved to a path).
    assert dev._app_config_flags() == ["--theme.base=light"]


def test_test_runs_pytest_then_ruff_lint_and_format(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[list[str]] = []
    monkeypatch.setattr(dev, "_require_venv", lambda: Path("python"))
    monkeypatch.setattr(dev.subprocess, "run", lambda cmd, **_: calls.append(cmd))

    dev.test()

    ruff = str(dev._venv_bin("ruff"))
    assert any("pytest" in call for call in calls), "test() must run pytest"
    # Both ruff gates run locally so `dev.py test` mirrors CI and catches format drift
    # before GitHub Actions does.
    assert [ruff, "check", "."] in calls
    assert [ruff, "format", "--check", "."] in calls


def test_run_forwards_app_config_flags(monkeypatch: pytest.MonkeyPatch) -> None:
    captured: list[list[str]] = []
    monkeypatch.setattr(dev, "_require_venv", lambda: Path("python"))
    monkeypatch.setattr(dev, "_app_config_flags", lambda: ["--theme.base=light"])
    monkeypatch.setattr(dev.subprocess, "run", lambda cmd, **_: captured.append(cmd))

    dev.run()

    assert captured, "run() should invoke subprocess.run"
    cmd = captured[0]
    assert "run" in cmd and str(dev.APP_ENTRY) in cmd
    assert "--theme.base=light" in cmd
