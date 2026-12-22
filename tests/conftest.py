"""Shared fixtures and helpers for the test suite."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch

import pytest

from crawl4md.config import CrawlResult, ExtractedPage


def make_fake_chat_model(reply: str | None = None):
    """Return a deterministic offline chat model for RAG (``rag_engine``) tests.

    With no *reply* it echoes the last human message (handy for asserting the
    question reached the model); otherwise it always returns *reply*. This is the
    deterministic test double that replaced the former offline echo chat model —
    it lives in the test suite only and is never shipped. The ``BaseChatModel``
    subclass is built lazily so importing this module never pulls langchain-core.
    """
    from langchain_core.language_models import SimpleChatModel

    class _FakeChatModel(SimpleChatModel):
        @property
        def _llm_type(self) -> str:
            return "fake"

        def _call(self, messages, stop=None, run_manager=None, **kwargs) -> str:
            if reply is not None:
                return reply
            return next(
                (
                    str(message.content)
                    for message in reversed(messages)
                    if getattr(message, "type", "") == "human"
                ),
                "",
            )

    return _FakeChatModel()


def _make_mock_result(
    url: str,
    html: str = "<p>hello</p>",
    markdown: str = "hello",
    *,
    redirected_url: str | None = None,
):
    """Create a mock crawl4ai result object."""
    result = MagicMock()
    result.url = url
    result.html = html
    result.markdown = markdown
    result.success = True
    result.redirected_url = redirected_url
    return result


@pytest.fixture(autouse=True, scope="session")
def _zero_round_cooldown():
    """Patch _ROUND_COOLDOWN to 0 for the entire test suite.

    The 30 s sleep between retry rounds exists to cool down real WAFs.
    Tests use mocked HTTP, so the sleep is unnecessary.
    """
    with patch("crawl4md.crawler._ROUND_COOLDOWN", 0):
        yield


@pytest.fixture(autouse=True, scope="session")
def _zero_async_sleep():
    """Patch asyncio.sleep to a no-op for the entire test suite.

    WAF back-off, jitter, and round-cooldown all call asyncio.sleep with
    real delays (3–15 s).  Tests that need to inspect sleep calls create
    their own function-scoped patch which shadows this one.
    """
    with patch("crawl4md.crawler.asyncio.sleep", new_callable=AsyncMock):
        yield


SIMPLE_HTML = """
<!DOCTYPE html>
<html>
<head><title>Test Page</title></head>
<body>
<nav><a href="/">Home</a></nav>
<main>
<h1>Hello World</h1>
<p>This is the main content of the test page.</p>
<p>It has <a href="https://example.com/other">a link</a> and some <strong>bold text</strong>.</p>
</main>
<footer>Copyright 2026</footer>
</body>
</html>
"""

HTML_WITH_LINKS = """
<!DOCTYPE html>
<html>
<head><title>Links Page</title></head>
<body>
<h1>Page with Links</h1>
<a href="/page1">Page 1</a>
<a href="/page2">Page 2</a>
<a href="https://external.com/about">External</a>
<a href="#section">Anchor</a>
</body>
</html>
"""

MINIMAL_HTML = "<html><body><p>Hello</p></body></html>"


@pytest.fixture
def simple_crawl_result() -> CrawlResult:
    return CrawlResult(
        url="https://example.com/test",
        html=SIMPLE_HTML,
        markdown="# Hello World\n\nThis is the main content of the test page.",
        success=True,
    )


@pytest.fixture
def failed_crawl_result() -> CrawlResult:
    return CrawlResult(
        url="https://example.com/fail",
        html="",
        markdown="",
        success=False,
        error="Connection timeout",
    )


@pytest.fixture
def sample_pages() -> list[ExtractedPage]:
    return [
        ExtractedPage(
            url="https://example.com/page1",
            title="Page One",
            markdown="# Page One\n\nContent of page one.",
        ),
        ExtractedPage(
            url="https://example.com/page2",
            title="Page Two",
            markdown="# Page Two\n\nContent of page two.",
        ),
        ExtractedPage(
            url="https://example.com/page3",
            title="Page Three",
            markdown="# Page Three\n\nContent of page three.",
        ),
    ]
