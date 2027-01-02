#!/usr/bin/env python3
"""Developer task runner: one-command environment setup and app launch.

Run with the system Python (no virtualenv needed for ``install``)::

    python dev.py install   # create .venv and install everything
    python dev.py run       # launch the Streamlit app
    python dev.py test      # run the test suite and ruff checks

Every task operates on the project ``.venv``; ``install`` creates it on first
run. Uses only the standard library so it works before any dependency exists.
"""

from __future__ import annotations

import argparse
import os
import platform
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
VENV_DIR = ROOT / ".venv"
APP_ENTRY = ROOT / "apps" / "streamlit" / "streamlit_app.py"
APP_CONFIG = ROOT / "apps" / "streamlit" / ".streamlit" / "config.toml"
# crawl4ai prints a "Cloud is live" banner from crawl4ai-setup and the first crawl; this
# env var silences it so `install`/`run` output stays clean. Honoured by crawl4ai itself.
CRAWL4AI_NO_CLOUD_NOTICE = "CRAWL4AI_NO_CLOUD_NOTICE"


def _venv_bin(name: str) -> Path:
    """Return the path to an executable inside the project virtualenv."""
    if os.name == "nt":
        return VENV_DIR / "Scripts" / f"{name}.exe"
    return VENV_DIR / "bin" / name


def _playwright_args() -> list[str]:
    """Browser-install arguments; ``--with-deps`` needs apt, so Linux only."""
    if platform.system() == "Linux":
        return ["install", "--with-deps", "chromium"]
    return ["install", "chromium"]


def _child_env() -> dict[str, str]:
    """Environment for subprocesses: inherit ours, defaulting the crawl4ai banner off."""
    env = dict(os.environ)
    env.setdefault(CRAWL4AI_NO_CLOUD_NOTICE, "1")
    return env


def _run(cmd: list[str | Path]) -> None:
    printable = " ".join(str(part) for part in cmd)
    print(f"\n$ {printable}", flush=True)
    subprocess.run([str(part) for part in cmd], cwd=str(ROOT), check=True, env=_child_env())


def _require_venv() -> Path:
    python = _venv_bin("python")
    if not python.exists():
        sys.exit("Virtualenv not found — run `python dev.py install` first.")
    return python


def install() -> None:
    if VENV_DIR.exists():
        print(f"Using existing virtualenv at {VENV_DIR}")
    else:
        print(f"Creating virtualenv at {VENV_DIR} ...")
        venv.EnvBuilder(with_pip=True).create(VENV_DIR)
    python = _venv_bin("python")
    _run([python, "-m", "pip", "install", "--upgrade", "pip"])
    _run([python, "-m", "pip", "install", "-e", ".[dev,all]", "-e", "apps/streamlit[dev]"])
    _run([python, "-m", "playwright", *_playwright_args()])
    _run([_venv_bin("crawl4ai-setup")])
    print("\nSetup complete. Start the app with:  python dev.py run")


def _streamlit_flag(value: object) -> str:
    """Render a scalar TOML value as a Streamlit CLI flag value."""
    if isinstance(value, bool):
        return "true" if value else "false"
    return str(value)


def _app_config_flags() -> list[str]:
    """Forward ``apps/streamlit/.streamlit/config.toml`` as ``streamlit run`` CLI flags.

    ``run`` launches Streamlit from the repo root so session/output paths stay
    root-relative. Streamlit also reads the *script-level* ``config.toml`` next to the
    app entry point, but forwarding the config's top-level scalars (server + theme
    settings) as flags keeps them applied regardless of Streamlit's config-discovery
    rules. Nested theme tables (``[theme.light]`` / ``[theme.dark]``) are not forwarded
    as scalar flags — Streamlit loads them from the script-level config itself. The
    theme is inlined in ``config.toml`` (no external theme file), so ``theme.base`` is a
    built-in keyword and nothing needs path rewriting.
    """
    try:
        import tomllib
    except ModuleNotFoundError:  # Python < 3.11 bootstrap interpreter
        return []
    try:
        config = tomllib.loads(APP_CONFIG.read_text(encoding="utf-8"))
    except (OSError, tomllib.TOMLDecodeError) as exc:
        print(
            f"warning: {APP_CONFIG} unreadable ({exc}); launching without its settings",
            file=sys.stderr,
        )
        return []
    flags: list[str] = []
    for section, options in config.items():
        if not isinstance(options, dict):
            continue
        for key, value in options.items():
            if isinstance(value, (dict, list)):
                continue  # nested tables / arrays are not forwarded as scalar flags
            flags.append(f"--{section}.{key}={_streamlit_flag(value)}")
    return flags


def run() -> None:
    python = _require_venv()
    _run([python, "-m", "streamlit", "run", APP_ENTRY, *_app_config_flags()])


def test() -> None:
    python = _require_venv()
    _run([python, "-m", "pytest", "tests", "apps/streamlit/tests", "-q"])
    # Mirror CI's two ruff gates (lint + format) so `dev.py test` catches format-only
    # drift locally, before it fails GitHub Actions.
    _run([_venv_bin("ruff"), "check", "."])
    _run([_venv_bin("ruff"), "format", "--check", "."])


_COMMANDS = {"install": install, "run": run, "test": test}


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Developer task runner for rag-playground.")
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("install", help="Create .venv and install all dependencies.")
    sub.add_parser("run", help="Launch the Streamlit app.")
    sub.add_parser("test", help="Run the test suite and ruff lint + format checks.")
    args = parser.parse_args(argv)
    try:
        _COMMANDS[args.command]()
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)


if __name__ == "__main__":
    main()
