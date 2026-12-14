"""Helpers for Yomitan structured-content trees."""

from __future__ import annotations

from collections.abc import Iterator
from typing import Any


def data(node: dict) -> dict:
    value = node.get("data")
    return value if isinstance(value, dict) else {}


def sc_content(node: dict) -> str | None:
    value = data(node).get("content")
    return value if isinstance(value, str) else None


def sc_class(node: dict) -> str | None:
    value = data(node).get("class")
    return value if isinstance(value, str) else None


def sc_code(node: dict) -> str | None:
    value = data(node).get("code")
    return value if isinstance(value, str) else None


def items(value: Any) -> list[Any]:
    """Normalize a structured-content `content` value to a list."""
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def iter_nodes(value: Any) -> Iterator[dict]:
    if isinstance(value, list):
        for item in value:
            yield from iter_nodes(item)
        return
    if not isinstance(value, dict):
        return
    yield value
    yield from iter_nodes(value.get("content"))


def find_nodes(value: Any, predicate) -> list[dict]:
    return [node for node in iter_nodes(value) if predicate(node)]


def find_first(value: Any, predicate) -> dict | None:
    for node in iter_nodes(value):
        if predicate(node):
            return node
    return None


def text(value: Any) -> str:
    if isinstance(value, str):
        return value
    if isinstance(value, list):
        return "".join(text(item) for item in value)
    if not isinstance(value, dict):
        return ""
    if value.get("tag") == "rt":
        return ""
    if value.get("tag") == "ruby":
        return "".join(text(item) for item in items(value.get("content")) if not isinstance(item, dict) or item.get("tag") != "rt")
    return text(value.get("content"))


def clean_text(value: Any) -> str:
    return " ".join(text(value).split())


def query_of(node: dict) -> str | None:
    from urllib.parse import parse_qs, urlparse

    href = node.get("href")
    if not isinstance(href, str):
        return None
    query = parse_qs(urlparse(href).query).get("query")
    return query[0] if query else None
