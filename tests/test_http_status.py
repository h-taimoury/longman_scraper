import asyncio
from types import SimpleNamespace
from unittest.mock import AsyncMock

import pytest

from longman_scraper.browser import open_word_page
from longman_scraper.exceptions import PageLoadError


@pytest.mark.parametrize("status", [403, 429, 500, 502, 503])
def test_http_failure_is_load_error_and_closes_page(status):
    page = AsyncMock()
    page.goto.return_value = SimpleNamespace(status=status)
    browser = AsyncMock()
    browser.new_page.return_value = page
    with pytest.raises(PageLoadError, match=f"HTTP {status}"):
        asyncio.run(open_word_page(browser, "https://www.ldoceonline.com/dictionary/method"))
    page.close.assert_awaited_once()


@pytest.mark.parametrize("status", [200, 404])
def test_success_and_missing_word_pages_are_returned(status):
    page = AsyncMock()
    page.goto.return_value = SimpleNamespace(status=status)
    browser = AsyncMock()
    browser.new_page.return_value = page
    assert asyncio.run(open_word_page(browser, "https://www.ldoceonline.com/dictionary/example")) is page
    page.close.assert_not_awaited()
