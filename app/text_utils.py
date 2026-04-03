import json
import re


def make_product_name(
    idea: str,
    max_tokens: int = 3,
    fallback: str = "Paperclip Factory",
) -> str:
    tokens = re.findall(r"[A-Za-z0-9가-힣]+", idea)
    if not tokens:
        return fallback
    chosen = tokens[:max_tokens]
    return " ".join(word[:1].upper() + word[1:] for word in chosen)


def shorten(text: str, limit: int = 180) -> str:
    cleaned = " ".join(text.split())
    if len(cleaned) <= limit:
        return cleaned
    return f"{cleaned[: limit - 1].rstrip()}…"


def parse_json_block(output_text: str) -> dict:
    candidate = output_text.strip()
    if candidate.startswith("```"):
        candidate = re.sub(r"^```(?:json)?\s*", "", candidate)
        candidate = re.sub(r"\s*```$", "", candidate)
    return json.loads(candidate)
