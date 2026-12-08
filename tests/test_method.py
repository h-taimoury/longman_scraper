import asyncio
from pathlib import Path
from unittest.mock import AsyncMock, patch

from longman_scraper.parser import parse_word_page


def test_method_keeps_general_entry_despite_nested_business_wrapper():
    html = (Path(__file__).parent / "fixtures" / "method.html").read_text(encoding="utf-8")
    with patch("longman_scraper.parser.resolve_pronunciations", new=AsyncMock(return_value=[None])) as pronunciations, patch(
        "longman_scraper.parser.fetch_cross_reference_sense", new=AsyncMock(return_value=None)
    ):
        entries = asyncio.run(parse_word_page(html, None, None, "https://www.ldoceonline.com", "method", "unused"))
    assert len(entries) == 1
    entry = entries[0]
    assert entry.word == "method"
    assert entry.part_of_speech == "noun"
    assert entry.source_entry_id == "sense:method__1"
    assert len(entry.senses) == 2  # Cross-reference fetch is deliberately mocked.
    assert "know about and use" in entry.senses[0].definition
    assert "well-organized" in entry.senses[1].definition
    parsed_elements = pronunciations.call_args.args[0]
    assert len(parsed_elements) == 1
    assert parsed_elements[0].select_one(".bussdictEntry") is None
