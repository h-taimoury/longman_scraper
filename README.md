# longman_scraper

A standalone, framework-agnostic Python package that scrapes word entries from
the Longman Dictionary of Contemporary English (ldoceonline.com).

It has **no dependency on Django, Celery, or any web framework** — it only
scrapes a page with Playwright and parses it with BeautifulSoup, returning
plain dataclasses. Business-dictionary entries are always excluded; only the
general (and phrasal-verb) dictionary entries are returned.

## Install

From a sibling project's virtualenv (editable install, so local edits are
picked up immediately):

```bash
pip install -e ../longman_scraper
playwright install chromium
```

## Usage

```python
import asyncio
from longman_scraper import scrape_word, scrape_words

async def main():
    result = await scrape_word("head")
    for entry in result.entries:
        print(entry.word, entry.part_of_speech)
        for sense in entry.senses:
            print(" ", sense.title, "-", sense.definition)

    results = await scrape_words(["book", "freak"])
    print(results["book"].entries[0].word)

asyncio.run(main())
```

## Data shape

`scrape_word` returns a `WordResult`:

```
WordResult
├── word: str
├── source_url: str
└── entries: list[Entry]
    ├── word: str
    ├── part_of_speech: str
    ├── pronunciation: Pronunciation
    ├── frequency: list[FrequencyLabel]  # e.g. ["S1", "W3"]; one of S1/S2/S3/W1/W2/W3
    ├── inflections: str | None
    └── senses: list[Sense]
        ├── sense_number: str | None
        ├── title: str                  # e.g. "head_n_2"
        ├── lex_unit: str | None
        ├── definition: str
        ├── geo: str | None
        ├── register: str | None
        ├── synonyms: list[str]
        ├── opposites: list[str]
        └── examples: list[Example]
```

See `src/longman_scraper/schema.py` for the full dataclass definitions and
docstrings.

## Notes

- Business-dictionary entries (`bussdictEntry` blocks on the page) are never
  scraped or returned — this is hardcoded into entry detection in `parser.py`,
  not a configurable option.
- Cross-reference senses (e.g. "→ books") are resolved by fetching the target
  HTML through the already-open word page’s JavaScript session (without a
  new tab or navigation) and parsing it: the target page's first sense that actually has a
  definition is substituted in place of the pointer. This resolution is
  transparent to callers — the resulting `Sense` looks like any other sense,
  with no field marking that it originated from a cross-reference or
  recording which page it came from.
- If the target page has no sense with a definition (e.g. it turns out to be
  another pointer), the cross-reference sense is simply
  dropped rather than included with empty data. Fetch failures raise
  `PageLoadError`, including HTTP errors; they are not silently dropped.
  Cross-reference requests remain sequential, with the existing four-minute
  timeout and no cache or automatic retries.
- `scrape_words` runs all words concurrently via `asyncio.gather`, sharing a
  single browser instance (mirrors the original Node scraper's behavior).

### Trademark audio failures

For pronunciation groups used exclusively by entries with a head-level
`REGISTERLAB` of `trademark` (case-insensitive), an audio download failure
logs a warning and leaves only that accent's audio field empty (`None`).
British and American audio are attempted independently. Pronunciation text
and successful audio are retained. Groups shared with ordinary entries remain
strict, and disk-write errors still propagate. Audio timeouts are unchanged.
