import pytest

from app.text_utils import make_product_name, parse_json_block, shorten


class TestMakeProductName:
    def test_extracts_first_tokens_from_idea(self):
        name = make_product_name("운영팀 자동화 플랫폼")
        assert name == "운영팀 자동화 플랫폼"

    def test_limits_tokens_to_max(self):
        name = make_product_name("운영팀 자동화 플랫폼 서비스", max_tokens=2)
        assert name == "운영팀 자동화"

    def test_returns_default_fallback_for_empty_input(self):
        name = make_product_name("")
        assert name == "Paperclip Factory"

    def test_returns_custom_fallback_for_empty_input(self):
        name = make_product_name("", fallback="Launch Orbit")
        assert name == "Launch Orbit"

    def test_returns_fallback_for_punctuation_only(self):
        name = make_product_name("---!!!")
        assert name == "Paperclip Factory"

    def test_capitalizes_first_letter(self):
        name = make_product_name("hello world app")
        assert name == "Hello World App"

    def test_mixed_korean_english(self):
        name = make_product_name("AI 기반 서비스")
        assert name == "AI 기반 서비스"


class TestShorten:
    def test_returns_text_unchanged_when_under_limit(self):
        result = shorten("short text")
        assert result == "short text"

    def test_truncates_long_text_with_ellipsis(self):
        long_text = "a" * 200
        result = shorten(long_text, limit=180)
        assert len(result) <= 180
        assert result.endswith("…")

    def test_collapses_whitespace(self):
        result = shorten("hello   world\n\tfoo")
        assert result == "hello world foo"

    def test_exact_boundary(self):
        text = "x" * 180
        result = shorten(text, limit=180)
        assert result == text


class TestParseJsonBlock:
    def test_parses_plain_json(self):
        result = parse_json_block('{"key": "value"}')
        assert result == {"key": "value"}

    def test_parses_json_with_markdown_fence(self):
        raw = '```json\n{"product": "factory"}\n```'
        result = parse_json_block(raw)
        assert result == {"product": "factory"}

    def test_parses_fence_without_language_tag(self):
        raw = '```\n{"a": 1}\n```'
        result = parse_json_block(raw)
        assert result == {"a": 1}

    def test_strips_surrounding_whitespace(self):
        result = parse_json_block('  \n  {"ok": true}  \n  ')
        assert result == {"ok": True}

    def test_raises_on_invalid_json(self):
        with pytest.raises(ValueError):
            parse_json_block("not json at all")
