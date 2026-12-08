import pytest
from bs4 import BeautifulSoup
from longman_scraper.parsers.head import parse_variant


@pytest.mark.parametrize("container,word_class,region_class,kind", [
    ("Variant", "LEXVAR", "GEO", "general"),
    ("Variant", "ORTHVAR", "geo", "general"),
    ("AmEVariant", "LEXVAR", "geo", "american"),
    ("AmEVariant", "ORTHVAR", "geo", "american"),
    ("BrEVariant", "ORTHVAR", "geo", "british"),
])
def test_variant_scopes_fields_and_keeps_only_first(container, word_class, region_class, kind):
    html = f'''<span class="Head"><span class="GEO">headword region</span>
    <span class="PronCodes">headword pronunciation</span>
    <span class="{container}"><span class="LINKWORD">also</span>
    <span class="{word_class}"> alternative </span>
    <span class="PronCodes"><span> /</span><span class="PRON">-wəd</span><span class="AMEVARPRON"><span> $ </span>-wərd</span><span>/</span></span>
    <span class="{region_class}"> especially American English </span></span>
    <span class="Variant"><span class="LEXVAR">ignored</span></span></span>'''
    assert parse_variant(BeautifulSoup(html, "html.parser")) == {
        "kind": kind, "word": "alternative", "pronunciation": "/-wəd $ -wərd/",
        "region": "especially American English",
    }


def test_optional_fields_and_no_variant():
    assert parse_variant(BeautifulSoup('<span class="Head"><span class="Variant"><span class="ORTHVAR">okay</span></span></span>', "html.parser")) == {
        "kind": "general", "word": "okay", "pronunciation": "", "region": "",
    }
    assert parse_variant(BeautifulSoup('<span class="Head"><span class="GEO">British English</span></span>', "html.parser")) == {}


@pytest.mark.parametrize("spelling", ["", '<span class="Variant"><span class="ORTHVAR">South</span></span>'])
def test_abbreviation_is_not_a_spelling_variant(spelling):
    html = f'''<span class="Head"><span class="Variant">
    <span class="LINKWORD">written abbreviation</span><span class="ABBR"> S</span>
    </span>{spelling}</span>'''
    expected = {"kind": "general", "word": "South", "pronunciation": "", "region": ""} if spelling else {}
    assert parse_variant(BeautifulSoup(html, "html.parser")) == expected
