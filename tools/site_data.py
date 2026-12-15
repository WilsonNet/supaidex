#!/usr/bin/env python3
"""Build the static data files for the Supaidex GitHub Pages site.

Reads the built full dictionary zip (Supaidex full port, which is itself generated from
the pinned Jitendex source plus data/full/definitions.jsonl.gz) and writes compact,
sharded, browser-friendly JSON under site/public/dict/.

Search architecture (see docs/site.md):
- word index: sorted normalized (term + reading) keys split into small shards; a tiny
  manifest carries shard key ranges; single-character prefixes covered by top files.
- entry detail: parsed semantic HTML per sequence in sequence-bucket chunks.
- definition index: character-bigram postings sharded into hash buckets (delta-varint
  base64), plus a compact term/reading table loaded lazily when definition search opens.
- browse/random: kana-row top entries and a compact common-word sequence pool.
- media: graphics and HanaMinA glyphs copied from the zip.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import html
import json
import math
import re
import shutil
import sys
import time
import unicodedata
import zipfile
from collections import defaultdict
from pathlib import Path
from urllib.parse import parse_qs, quote, urlparse

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_ZIP = ROOT / "dist" / "supaidex-full.zip"
DEFAULT_OUT = ROOT / "site" / "public" / "dict"
DEFS_JSONL = ROOT / "data" / "full" / "definitions.jsonl.gz"

WORD_CHUNK_ENTRIES = 350
WORD_CHUNK_BYTES = 60_000
TOP_CHAR_THRESHOLD = 400
TOP_PER_CHAR = 36
ENTRY_BUCKET_SIZE = 2048
DEF_BUCKETS = 512
DEF_BUCKET_NAME = "postings"
POOL_SIZE = 2048
BROWSE_PER_ROW = 24

KANA_ROWS = [
    ("あ", "あいうえおぁぃぅぇぉ"),
    ("か", "かきくけこがぎぐげご"),
    ("さ", "さしすせそざじずぜぞ"),
    ("た", "たちつてとだぢづでどっ"),
    ("な", "なにぬねの"),
    ("は", "はひふへほばびぶべぼぱぴぷぺぽ"),
    ("ま", "まみむめも"),
    ("や", "やゆよゃゅょ"),
    ("ら", "らりるれろ"),
    ("わ", "わをんゎゐゑゔ"),
]
ROW_OF: dict[str, str] = {}
for _row, _chars in KANA_ROWS:
    for _c in _chars:
        ROW_OF[_c] = _row


def norm_word(value: str) -> str:
    """Normalize a term/reading/query for prefix lookup."""
    text = unicodedata.normalize("NFKC", value).lower()
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            ch = chr(code - 0x60)
        if ch.isspace() or ch in "・･·":
            continue
        out.append(ch)
    return "".join(out)


def norm_def(value: str) -> str:
    """Normalize definition text for bigram indexing: NFKC, lowercase, kana folded, alnum only."""
    text = unicodedata.normalize("NFKC", value).lower()
    out: list[str] = []
    for ch in text:
        code = ord(ch)
        if 0x30A1 <= code <= 0x30F6:
            ch = chr(code - 0x60)
        if ch.isalnum():
            out.append(ch)
    return "".join(out)


def utf16_key(value: str) -> bytes:
    return value.encode("utf-16-be")


def kana_row(value: str) -> str | None:
    if not value:
        return None
    return ROW_OF.get(value[0])


def esc(value: str) -> str:
    return html.escape(value, quote=True)


def text_of(node) -> str:
    if isinstance(node, str):
        return node
    if isinstance(node, list):
        return "".join(text_of(x) for x in node)
    if isinstance(node, dict):
        return text_of(node.get("content", ""))
    return ""


def data_of(node: dict) -> dict:
    value = node.get("data")
    return value if isinstance(value, dict) else {}


def dc(node) -> str:
    if not isinstance(node, dict):
        return ""
    value = data_of(node).get("content")
    return value if isinstance(value, str) else ""


def dcl(node) -> str:
    if not isinstance(node, dict):
        return ""
    value = data_of(node).get("class")
    return value if isinstance(value, str) else ""


def children(node) -> list:
    value = node.get("content") if isinstance(node, dict) else None
    if value is None:
        return []
    return value if isinstance(value, list) else [value]


def find_nodes(node, predicate, stop=None) -> list[dict]:
    out: list[dict] = []

    def walk(value) -> None:
        if isinstance(value, list):
            for item in value:
                walk(item)
            return
        if not isinstance(value, dict):
            return
        if predicate(value):
            out.append(value)
            return
        if stop is not None and stop(value):
            return
        if "content" in value:
            walk(value["content"])

    walk(node)
    return out


class Renderer:
    def __init__(self, link_lookup: dict[tuple[str, str], int], term_lookup: dict[str, int]):
        self.link_lookup = link_lookup
        self.term_lookup = term_lookup
        self.pos_labels: list[str] = []
        self.first_defs: list[str] = []

    # ----- inline rich text -------------------------------------------------
    def inline(self, node) -> str:
        if node is None:
            return ""
        if isinstance(node, str):
            return esc(node)
        if isinstance(node, list):
            return "".join(self.inline(item) for item in node)
        if not isinstance(node, dict):
            return esc(str(node))
        tag = node.get("tag", "")
        content = node.get("content")
        cls = dcl(node)
        content_kind = dc(node)
        title = node.get("title")
        title_attr = f' title="{esc(str(title))}"' if title is not None else ""
        if tag == "ruby":
            return f"<ruby>{self.inline(content)}</ruby>"
        if tag == "rt":
            return f"<rt>{self.inline(content)}</rt>"
        if tag == "br":
            return "<br>"
        if tag == "img":
            return self.image(node)
        if tag == "a":
            return self.link(node, self.inline(content))
        if tag == "span":
            if cls == "tag":
                label = "tag"
                category = content_kind
                if category == "part-of-speech-info":
                    label += " tag--pos"
                elif category == "misc-info":
                    label += " tag--misc"
                elif category == "field-info":
                    label += " tag--field"
                elif category == "dialect-info":
                    label += " tag--dialect"
                elif category == "forms-label":
                    label += " tag--forms"
                return f'<span class="{label}"{title_attr}>{self.inline(content)}</span>'
            if content_kind == "example-keyword":
                return f'<span class="kw">{self.inline(content)}</span>'
            if content_kind == "registered-trademark":
                return f'<span class="tm">{self.inline(content)}</span>'
            if content_kind == "lang-source-wasei":
                return f'<span class="wasei"{title_attr}>{self.inline(content)}</span>'
            extra_cls = f" sc-{esc(cls)}" if cls else ""
            return f'<span class="inline{extra_cls}"{title_attr}>{self.inline(content)}</span>'
        if tag in ("div", "p"):
            block_cls = f"sc-{esc(content_kind)}" if content_kind else ""
            return f'<div class="{block_cls}">{self.inline(content)}</div>'
        if tag:
            return self.inline(content)
        return esc(str(node))

    def link(self, node: dict, inner: str) -> str:
        href = str(node.get("href") or "")
        if href.startswith("?query=") or href.startswith("?"):
            parsed = parse_qs(urlparse(href).query)
            query = (parsed.get("query") or [""])[0]
            reading = (parsed.get("primary_reading") or [""])[0]
            target = None
            if query:
                if reading:
                    target = self.link_lookup.get((norm_word(query), norm_word(reading)))
                if target is None:
                    target = self.term_lookup.get(norm_word(query))
            if target is not None:
                return (
                    f'<a class="dict-link" href="?entry={target}" '
                    f'data-q="{esc(query)}">{inner}</a>'
                )
            if query:
                return f'<a class="dict-link" href="?q={quote(query)}">{inner}</a>'
            return f'<span class="dict-link">{inner}</span>'
        if href.startswith("http://") or href.startswith("https://"):
            return (
                f'<a class="ext-link" href="{esc(href)}" target="_blank" '
                f'rel="noopener noreferrer">{inner}</a>'
            )
        return f'<span class="dict-link">{inner}</span>'

    def image(self, node: dict) -> str:
        path = str(node.get("path") or "")
        if not path or ".." in path:
            return ""
        src = f"dict/media/{esc(path)}"
        alt = str(node.get("alt") or "")
        title = node.get("title")
        title_attr = f' title="{esc(str(title))}"' if title is not None else ""
        width = node.get("width")
        height = node.get("height")
        size_attrs = ""
        if isinstance(width, (int, float)) and width > 0:
            size_attrs += f' width="{int(round(width))}"'
        if isinstance(height, (int, float)) and height > 0:
            size_attrs += f' height="{int(round(height))}"'
        return (
            f'<img class="sc-img" src="{src}" alt="{esc(alt)}"{title_attr}{size_attrs} '
            f'loading="lazy" decoding="async">'
        )

    # ----- root structure ---------------------------------------------------
    def render_glossary(self, glossary) -> tuple[str, list[str], list[str]]:
        root = glossary
        if isinstance(root, list) and root and isinstance(root[0], dict):
            if root[0].get("type") == "structured-content":
                root = root[0].get("content")
        if isinstance(root, dict):
            root = [root]
        if not isinstance(root, list):
            root = []

        group_nodes = find_nodes(root, lambda n: dc(n) == "sense-group")
        html_parts: list[str] = []
        if group_nodes:
            for group in group_nodes:
                html_parts.append(self.render_group(group))
        else:
            senses = find_nodes(root, lambda n: dc(n) == "sense")
            if senses:
                html_parts.append(self.render_senses(senses))

        # Forms tables and attribution are top-level siblings of the sense nodes.
        for node in self.top_nodes(root, "forms"):
            html_parts.append(self.render_forms(node))
        for node in self.top_nodes(root, "attribution"):
            rendered = self.inline(node.get("content", ""))
            html_parts.append(f'<footer class="entry-attribution"><span class="src-label">出典</span> {rendered}</footer>')
        for node in self.top_nodes(root, "graphic"):
            html_parts.append(self.render_graphic(node))
        return "".join(html_parts), self.pos_labels, self.first_defs

    def top_nodes(self, root: list, kind: str) -> list[dict]:
        out: list[dict] = []

        def walk(value) -> None:
            if isinstance(value, list):
                for item in value:
                    walk(item)
                return
            if not isinstance(value, dict):
                return
            if dc(value) == kind:
                out.append(value)
                return
            if dc(value) in ("sense-group", "sense"):
                return
            if "content" in value:
                walk(value["content"])

        walk(root)
        return out

    def render_group(self, group: dict) -> str:
        tags: list[tuple[str, str, str]] = []
        for node in find_nodes(
            group.get("content", []),
            lambda n: n.get("tag") == "span" and dcl(n) == "tag",
            stop=lambda n: dc(n) == "sense",
        ):
            kind = dc(node)
            label = text_of(node.get("content", "")).strip()
            if not label:
                continue
            title = str(node.get("title") or "")
            tags.append((kind, label, title))
            if kind == "part-of-speech-info" and label not in self.pos_labels:
                self.pos_labels.append(label)
        tag_html = "".join(
            f'<span class="tag {self.tag_class(kind)}" title="{esc(title)}">{esc(label)}</span>'
            for kind, label, title in tags
        )
        senses = self.sense_nodes(group)
        body = self.render_senses(senses)
        tags_block = f'<div class="entry-tags">{tag_html}</div>' if tag_html else ""
        return f'<section class="sense-group">{tags_block}{body}</section>'

    @staticmethod
    def tag_class(kind: str) -> str:
        return {
            "part-of-speech-info": "tag--pos",
            "misc-info": "tag--misc",
            "field-info": "tag--field",
            "dialect-info": "tag--dialect",
        }.get(kind, "tag--plain")

    def sense_nodes(self, group: dict) -> list[tuple[dict, str | None]]:
        senses: list[tuple[dict, str | None]] = []

        def marker_from(node: dict) -> str | None:
            style = node.get("style")
            if isinstance(style, dict):
                value = style.get("listStyleType")
                if isinstance(value, str):
                    return value.strip().strip('"')
            return None

        def walk(value, marker: str | None) -> None:
            if isinstance(value, list):
                for item in value:
                    walk(item, marker)
                return
            if not isinstance(value, dict):
                return
            own_marker = marker_from(value)
            if own_marker is not None:
                marker = own_marker
            if dc(value) == "sense":
                senses.append((value, marker))
                return
            if "content" in value:
                walk(value["content"], marker)

        walk(group.get("content", []), None)
        return senses

    def render_senses(self, senses: list[tuple[dict, str | None]]) -> str:
        items: list[str] = []
        for sense, marker in senses:
            gloss = find_nodes(sense, lambda n: dc(n) == "glossary")
            def_parts: list[str] = []
            if gloss:
                lis = find_nodes(gloss[0], lambda n: n.get("tag") == "li")
                if not lis:
                    value = gloss[0].get("content")
                    if value is not None:
                        lis = [{"tag": "li", "content": value}]
                for li in lis:
                    inner = self.inline(li.get("content", ""))
                    plain = text_of(li.get("content", "")).strip()
                    if plain and not self.first_defs:
                        self.first_defs.append(plain)
                    def_parts.append(f"<li>{inner}</li>")
            defs_html = f'<ul class="defs">{"".join(def_parts)}</ul>' if def_parts else ""
            extras = self.render_extras(sense)
            marker_attr = f' data-sense-no="{esc(marker)}"' if marker else ""
            marker_html = (
                f'<span class="sense-no" aria-hidden="true">{esc(marker)}</span>'
                if marker
                else '<span class="sense-no sense-no--none" aria-hidden="true"></span>'
            )
            items.append(
                f'<li class="sense"{marker_attr}>{marker_html}<div class="sense-body">{defs_html}{extras}</div></li>'
            )
        return f'<ol class="senses">{"".join(items)}</ol>'

    def render_extras(self, sense: dict) -> str:
        boxes = find_nodes(
            sense.get("content", []),
            lambda n: dcl(n) == "extra-box" or dc(n) == "graphic",
        )
        out: list[str] = []
        for box in boxes:
            # For extra-box nodes, data.content is the kind (example-sentence, xref, ...)
            kind = dc(box)
            if kind == "graphic":
                out.append(self.render_graphic(box))
            elif kind == "example-sentence":
                out.append(self.render_example(box))
            elif kind in ("sense-note", "info-gloss", "lang-source"):
                out.append(self.render_note(box, kind))
            elif kind in ("xref", "antonym"):
                out.append(self.render_reference(box, kind))
            else:
                # Unknown extra box: render its content conservatively.
                inner = self.inline(box.get("content", ""))
                if inner:
                    out.append(f'<div class="extra extra--plain">{inner}</div>')
        return f'<div class="sense-extras">{"".join(out)}</div>' if out else ""

    def render_note(self, box: dict, kind: str) -> str:
        label_node = find_nodes(box, lambda n: dcl(n) == "extra-label")
        content_node = find_nodes(box, lambda n: dcl(n) == "extra-content")
        label = text_of(label_node[0].get("content", "")).strip() if label_node else ""
        content = self.inline(content_node[0].get("content", "")) if content_node else ""
        if not content:
            content = self.inline(box.get("content", ""))
        kind_cls = {
            "sense-note": "note",
            "info-gloss": "info",
            "lang-source": "etymology",
        }.get(kind, "plain")
        label_html = f'<span class="extra-label">{esc(label)}</span>' if label else ""
        return f'<div class="extra extra--{kind_cls}">{label_html}<div class="extra-content">{content}</div></div>'

    def render_example(self, box: dict) -> str:
        a_node = find_nodes(box, lambda n: dc(n) == "example-sentence-a")
        b_node = find_nodes(box, lambda n: dc(n) == "example-sentence-b")
        ja = ""
        if a_node:
            value = a_node[0].get("content")
            if isinstance(value, list):
                for child in value:
                    if isinstance(child, dict) and child.get("tag") == "span":
                        ja += self.inline(child.get("content", ""))
                    else:
                        ja += self.inline(child)
            elif isinstance(value, dict) and value.get("tag") == "span":
                ja = self.inline(value.get("content", ""))
            else:
                ja = self.inline(value)
        para = ""
        if b_node:
            value = b_node[0].get("content")
            if isinstance(value, list):
                for child in value:
                    if isinstance(child, dict) and child.get("tag") == "span":
                        para += self.inline(child.get("content", ""))
                    else:
                        para += self.inline(child)
            elif isinstance(value, dict) and value.get("tag") == "span":
                para = self.inline(value.get("content", ""))
            else:
                para = self.inline(value)
        source = str(box.get("source") or "")
        source_type = str(box.get("source-type") or "")
        if source_type == "tat" and source.isdigit():
            source_html = (
                f'<a class="example-source" href="https://tatoeba.org/en/sentences/show/{source}" '
                f'target="_blank" rel="noopener noreferrer">Tatoeba #{esc(source)}</a>'
            )
        elif source_type == "ai" or source in ("supaidex", "agentdex"):
            source_html = '<span class="example-source example-source--ai">Supaidex 作例</span>'
        else:
            source_html = ""
        ja_html = f'<p class="example-ja" lang="ja">{ja}</p>' if ja else ""
        if para:
            para_prefix = "言い換え："
            if para.startswith(para_prefix):
                para = f'<span class="para-label">言い換え</span>：{para[len(para_prefix):]}'
        para_html = f'<p class="example-para" lang="ja">{para}</p>' if para else ""
        source_caption = f"<figcaption>{source_html}</figcaption>" if source_html else ""
        return f'<figure class="example">{ja_html}{para_html}{source_caption}</figure>'

    def render_reference(self, box: dict, kind: str) -> str:
        content_node = find_nodes(box, lambda n: dc(n) in ("xref-content", "antonym-content"))
        gloss_node = find_nodes(box, lambda n: dc(n) in ("xref-glossary", "antonym-glossary"))
        label = ""
        link_html = ""
        if content_node:
            for child in children(content_node[0]):
                if isinstance(child, dict) and dc(child) == "reference-label":
                    label = text_of(child.get("content", "")).strip()
                    continue
                link_html += self.inline(child)
        if not link_html and content_node:
            link_html = self.inline(content_node[0].get("content", ""))
        gloss_html = self.inline(gloss_node[0].get("content", "")) if gloss_node else ""
        label_text = label or ("参照" if kind == "xref" else "対義語")
        kind_cls = "xref" if kind == "xref" else "antonym"
        gloss_span = f'<span class="ref-gloss">{gloss_html}</span>' if gloss_html else ""
        return (
            f'<div class="extra extra--{kind_cls}">'
            f'<span class="extra-label">{esc(label_text)}</span>'
            f'<span class="ref-link">{link_html}</span>'
            f'{gloss_span}'
            f'</div>'
        )

    def render_graphic(self, node: dict) -> str:
        imgs = find_nodes(node, lambda n: n.get("tag") == "img")
        attr = find_nodes(node, lambda n: dc(n) == "graphic-attribution")
        img_html = self.image(imgs[0]) if imgs else ""
        attr_html = self.inline(attr[0].get("content", "")) if attr else ""
        if not img_html and not attr_html:
            return ""
        attr_caption = f"<figcaption>{attr_html}</figcaption>" if attr_html else ""
        return f'<figure class="entry-graphic">{img_html}{attr_caption}</figure>'

    def render_forms(self, node: dict) -> str:
        label = ""
        tables = []
        for child in children(node):
            if isinstance(child, dict) and dc(child) == "forms-label":
                label = text_of(child.get("content", "")).strip()
            elif isinstance(child, dict) and child.get("tag") == "table":
                tables.append(child)
        if not tables:
            return ""
        table_html = "".join(self.render_table(table) for table in tables)
        label_html = f'<h2 class="entry-forms-title">{esc(label or "表記")}</h2>'
        return f'<section class="entry-forms">{label_html}<div class="forms-wrap">{table_html}</div></section>'

    def render_table(self, table: dict) -> str:
        rows = []
        for tr in find_nodes(table.get("content", []), lambda n: n.get("tag") == "tr"):
            kind = dc(tr)
            attrs = f' class="{esc(kind)}"' if kind else ""
            rows.append(f"<tr{attrs}>{self.render_cells(tr)}</tr>")
        return f'<table class="forms-table">{"".join(rows)}</table>'

    def render_cells(self, node: dict) -> str:
        out = ""
        for child in children(node):
            if not isinstance(child, dict):
                continue
            tag = child.get("tag")
            if tag == "tr":
                out += self.render_cells(child)
                continue
            if tag in ("th", "td"):
                attrs = ""
                if child.get("rowSpan") not in (None, 1):
                    attrs += f' rowspan="{int(child["rowSpan"])}"'
                if child.get("colSpan") not in (None, 1):
                    attrs += f' colspan="{int(child["colSpan"])}"'
                if dc(child):
                    attrs += f' data-role="{esc(dc(child))}"'
                cls = dcl(child)
                if cls:
                    attrs += f' class="form-cell {esc(cls)}"'
                elif tag == "th":
                    attrs += ' class="form-head"'
                value = child.get("content")
                inner = self.inline(value)
                if cls in ("form-pri", "form-irr", "form-out", "form-old", "form-rare", "form-valid"):
                    title = ""
                    if isinstance(value, dict):
                        title = str(value.get("title") or "")
                    labels = {
                        "form-pri": "主要な表記・読みの組み合わせ",
                        "form-irr": "不規則な表記・読み",
                        "form-out": "古い表記・読み",
                        "form-old": "旧字体",
                        "form-rare": "まれな表記・読み",
                        "form-valid": "有効な表記・読みの組み合わせ",
                    }
                    label = title or labels.get(cls, cls)
                    inner = (
                        f'<span class="form-mark" role="img" aria-label="{esc(label)}" '
                        f'title="{esc(label)}"></span>'
                    )
                out += f"<{tag}{attrs}>{inner}</{tag}>"
                continue
            if tag in ("table", "thead", "tbody"):
                out += self.render_cells(child)
        return out


def priority_key(record: tuple) -> tuple:
    """Sort order for summaries/docs (most common first)."""
    seq, _term, _reading, score, flags, _pos, _short, redir = record
    star = 1 if "★" in flags else 0
    return (redir, -(score if score is not None else -999), -star, _term, seq)


def fnv1a(text: str) -> int:
    h = 0x811C9DC5
    for byte in text.encode("utf-8"):
        h ^= byte
        h = (h * 0x01000193) & 0xFFFFFFFF
    return h


def encode_varints(nums: list[int]) -> bytes:
    out = bytearray()
    prev = 0
    for num in nums:
        delta = num - prev
        prev = num
        while delta >= 128:
            out.append((delta & 0x7F) | 0x80)
            delta >>= 7
        out.append(delta)
    return bytes(out)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build static dictionary data for the Supaidex site.")
    parser.add_argument("--zip", type=Path, default=DEFAULT_ZIP)
    parser.add_argument("--out", type=Path, default=DEFAULT_OUT)
    parser.add_argument("--entry-bucket", type=int, default=ENTRY_BUCKET_SIZE)
    args = parser.parse_args()

    started = time.time()
    zip_path = args.zip
    if not zip_path.exists():
        raise SystemExit(f"missing {zip_path}; run `python tools/full_port.py build --date ...` first")
    out = args.out
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    zf = zipfile.ZipFile(zip_path)
    index = json.loads(zf.read("index.json"))
    banks = sorted(
        (name for name in zf.namelist() if re.fullmatch(r"term_bank_\d+\.json", name)),
        key=lambda name: int(re.search(r"(\d+)", name).group(1)),
    )
    print(f"reading {len(banks)} banks from {zip_path} ({zip_path.stat().st_size/1e6:.1f} MB)", flush=True)

    real_rows: dict[int, list[list]] = defaultdict(list)
    redirect_rows: dict[int, list[list]] = defaultdict(list)
    for bank in banks:
        for row in json.loads(zf.read(bank)):
            seq = int(row[6])
            if seq > 0:
                real_rows[seq].append(row)
            elif seq < 0:
                redirect_rows[-seq].append(row)
    print(
        f"loaded {sum(map(len, real_rows.values()))} real rows / {sum(map(len, redirect_rows.values()))} redirect rows "
        f"across {len(real_rows)} sequences in {time.time()-started:.1f}s",
        flush=True,
    )

    # Link resolution maps for xrefs/antonyms/redirect glossaries.
    link_lookup: dict[tuple[str, str], int] = {}
    term_lookup: dict[str, int] = {}
    for seq in sorted(real_rows):
        rows = sorted(real_rows[seq], key=lambda r: (-int(r[4] or 0), r[0], r[1]))
        for row in rows:
            nterm, nreading = norm_word(row[0]), norm_word(row[1])
            if nterm and nreading:
                link_lookup.setdefault((nterm, nreading), seq)
            if nterm:
                term_lookup.setdefault(nterm, seq)
    for seq in sorted(redirect_rows):
        if seq not in real_rows:
            continue
        for row in redirect_rows[seq]:
            nterm = norm_word(row[0])
            if nterm:
                term_lookup.setdefault(nterm, seq)

    # ---- render entries + summaries ------------------------------------------
    summaries: dict[int, dict] = {}
    entries_by_bucket: dict[int, dict] = defaultdict(dict)
    parse_errors = 0
    total_senses = 0
    for count, seq in enumerate(sorted(real_rows), start=1):
        rows = sorted(real_rows[seq], key=lambda r: (-int(r[4] or 0), r[0], r[1]))
        primary = rows[0]
        renderer = Renderer(link_lookup, term_lookup)
        try:
            entry_html, pos_labels, first_defs = renderer.render_glossary(primary[5])
        except Exception as exc:  # noqa: BLE001
            parse_errors += 1
            print(f"render error seq {seq}: {exc}", file=sys.stderr)
            entry_html, pos_labels, first_defs = "<p>定義を表示できませんでした。</p>", [], []
        # Count senses in the rendered html for a sanity metric.
        total_senses += entry_html.count('class="sense"')
        short = " ".join(part.strip() for part in first_defs[:2] if part.strip())
        if len(short) > 120:
            short = short[:119] + "…"
        pos = " ".join(pos_labels[:4])
        flags = str(primary[2] or "").strip()
        score = int(primary[4] or 0)
        row_list = []
        seen_rows = set()
        for row in rows:
            row_key = (row[0], row[1], row[2], row[3], row[4])
            if row_key in seen_rows:
                continue
            seen_rows.add(row_key)
            row_list.append([row[0], row[1], str(row[2] or ""), str(row[3] or ""), int(row[4] or 0)])
        summaries[seq] = {
            "seq": seq,
            "term": primary[0],
            "reading": primary[1],
            "score": score,
            "flags": flags,
            "pos": pos,
            "short": short,
            "rows": row_list,
            "primary": primary,
        }
        bucket = seq // args.entry_bucket
        entries_by_bucket[bucket][str(seq)] = {
            "r": row_list,
            "s": short,
            "h": entry_html,
        }
        if count % 25_000 == 0:
            print(f"rendered {count}/{len(real_rows)} entries ({time.time()-started:.1f}s)", flush=True)

    print(
        f"rendered {len(real_rows)} entries with {parse_errors} errors, {total_senses} senses counted "
        f"({time.time()-started:.1f}s)",
        flush=True,
    )

    # Write entry chunks.
    entries_dir = out / "entries"
    entries_dir.mkdir()
    entry_raw = 0
    for bucket, mapping in sorted(entries_by_bucket.items()):
        data = json.dumps(mapping, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        entry_raw += len(data)
        (entries_dir / f"{bucket}.json").write_bytes(data)
    print(f"wrote {len(entries_by_bucket)} entry chunks ({entry_raw/1e6:.1f} MB raw)", flush=True)

    # ---- word search entries -------------------------------------------------
    word_entries: list[tuple[str, list]] = []
    for seq in sorted(real_rows):
        info = summaries[seq]
        for row in info["rows"]:
            term, reading, flags, _rules, score = row
            record = [
                seq,
                term,
                reading,
                int(score),
                flags,
                _rules,
                info["pos"],
                info["short"],
                0,
            ]
            for key in sorted({norm_word(term), norm_word(reading)} - {""}):
                word_entries.append((key, [key, *record]))
    for seq in sorted(redirect_rows):
        info = summaries.get(seq)
        if info is None:
            continue
        for row in redirect_rows[seq]:
            term, reading, flags, rules = row[0], row[1], str(row[2] or ""), str(row[3] or "")
            record = [
                seq,
                term,
                reading,
                -50,
                flags,
                rules,
                info["pos"],
                info["short"],
                1,
            ]
            for key in sorted({norm_word(term), norm_word(reading)} - {""}):
                word_entries.append((key, [key, *record]))

    word_entries.sort(key=lambda item: (utf16_key(item[0]), item[1][1], item[1][2], item[1][7]))
    print(f"word index entries: {len(word_entries)} ({time.time()-started:.1f}s)", flush=True)

    # Single-char top lists for frequent first characters.
    by_first: dict[str, list[list]] = defaultdict(list)
    for key, record in word_entries:
        by_first[key[0]].append(record)

    def rank_record(record: list) -> tuple:
        _key, seq, term, reading, score, flags, _rules, _pos, _short, redir = record
        return (redir, -score, 0 if "★" in flags else 1, len(term), term, seq)

    top_chars: list[str] = []
    top_dir = out / "word" / "top"
    top_dir.mkdir(parents=True)
    for first, records in sorted(by_first.items()):
        if len(records) <= TOP_CHAR_THRESHOLD:
            continue
        # Keep unique (seq, term, reading, redir) summaries, best match first.
        seen = set()
        chosen: list[list] = []
        for record in sorted(records, key=rank_record):
            ident = (record[1], record[2], record[3], record[8])
            if ident in seen:
                continue
            seen.add(ident)
            chosen.append(record)
            if len(chosen) >= TOP_PER_CHAR:
                break
        top_chars.append(first)
        fname = f"{ord(first):x}.json"
        (top_dir / fname).write_text(
            json.dumps(chosen, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
        )

    # Chunk word entries without splitting equal keys.
    chunks: list[list[list]] = []
    starts: list[str] = []
    ends: list[str] = []
    current: list[list] = []
    current_bytes = 0
    current_last_key = ""
    for key, record in word_entries:
        record_bytes = len(json.dumps(record, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        if current and current_last_key != key and (
            len(current) >= WORD_CHUNK_ENTRIES or current_bytes + record_bytes > WORD_CHUNK_BYTES
        ):
            chunks.append(current)
            starts.append(current[0][0])
            ends.append(current[-1][0])
            current = []
            current_bytes = 0
        current.append(record)
        current_bytes += record_bytes
        current_last_key = key
    if current:
        chunks.append(current)
        starts.append(current[0][0])
        ends.append(current[-1][0])

    chunks_dir = out / "word" / "chunks"
    chunks_dir.mkdir(parents=True)
    chunk_gzip_est = 0
    import gzip

    for i, chunk in enumerate(chunks):
        raw = json.dumps(chunk, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        chunk_gzip_est += len(gzip.compress(raw, 6))
        (chunks_dir / f"{i}.json").write_bytes(raw)
    manifest = {
        "starts": starts,
        "ends": ends,
        "top": top_chars,
        "chunkEntries": WORD_CHUNK_ENTRIES,
        "topEntries": TOP_PER_CHAR,
        "topThreshold": TOP_CHAR_THRESHOLD,
    }
    (out / "word" / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(
        f"word shards: {len(chunks)} (estimated gzip {chunk_gzip_est/1e6:.1f} MB, "
        f"top chars {len(top_chars)}) in {time.time()-started:.1f}s",
        flush=True,
    )

    # ---- browse rows + pool --------------------------------------------------
    row_counts: dict[str, int] = {row: 0 for row, _ in KANA_ROWS}
    row_candidates: dict[str, list[list]] = {row: [] for row, _ in KANA_ROWS}
    for seq, info in summaries.items():
        reading_key = norm_word(info["reading"] or info["term"])
        row = kana_row(reading_key)
        if row is None:
            continue
        row_counts[row] += 1
        row_candidates[row].append(info)
    browse_rows: dict[str, list[list]] = {}
    for row, _ in KANA_ROWS:
        candidates = row_candidates[row]
        seen_seq: set[int] = set()
        chosen: list[list] = []
        for info in sorted(
            candidates,
            key=lambda x: (
                -x["score"],
                0 if "★" in x["flags"] else 1,
                len(x["term"]),
                x["seq"],
            ),
        ):
            if info["seq"] in seen_seq:
                continue
            seen_seq.add(info["seq"])
            chosen.append(
                [
                    info["seq"],
                    info["term"],
                    info["reading"],
                    info["score"],
                    info["flags"],
                    info["primary"][3],
                    info["pos"],
                    info["short"],
                    0,
                ]
            )
            if len(chosen) >= BROWSE_PER_ROW:
                break
        browse_rows[row] = chosen
    (out / "browse.json").write_text(
        json.dumps(
            {
                "rows": browse_rows,
                "counts": row_counts,
                "order": [row for row, _ in KANA_ROWS],
            },
            ensure_ascii=False,
            separators=(",", ":"),
        ),
        encoding="utf-8",
    )

    # Pool for word of the day / random: deterministic sample of common starred entries.
    pool_candidates = []
    for seq, info in summaries.items():
        term = info["term"]
        if info["score"] < 200 or "★" not in (info["flags"] + " " + info.get("pos", "")):
            continue
        if not term or len(term) > 8:
            continue
        if any(ch in term for ch in "（）()「」『』【】[]・･/／＼\\〜~"):
            continue
        if any(not (unicodedata.category(ch)[0] in "LNS" or ch.isalpha()) for ch in term):
            continue
        if not info["reading"] or not info["short"]:
            continue
        if kana_row(norm_word(info["reading"])) is None:
            continue
        pool_candidates.append((seq, info))
    pool_candidates.sort(
        key=lambda item: (
            -item[1]["score"],
            0 if "★" in item[1]["flags"] else 1,
            len(item[1]["term"]),
            item[0],
        )
    )
    pool: list[int] = []
    if len(pool_candidates) > POOL_SIZE:
        step = len(pool_candidates) / POOL_SIZE
        indexes = [int(i * step) for i in range(POOL_SIZE)]
        # Deterministic spread across the ranked list while keeping sequence ids unique.
        used: set[int] = set()
        for idx in indexes:
            seq = pool_candidates[idx][0]
            if seq not in used:
                used.add(seq)
                pool.append(seq)
        for seq, _ in pool_candidates:
            if len(pool) >= POOL_SIZE:
                break
            if seq not in used:
                used.add(seq)
                pool.append(seq)
    else:
        pool = [seq for seq, _ in pool_candidates]
    print(f"pool candidates: {len(pool_candidates)}, pool: {len(pool)}", flush=True)

    # ---- SEO static entry pages ------------------------------------------------
    # Static, crawlable pages cover the word-of-the-day pool plus every kana-row top
    # entry (2k+ common words), with same-reading peers precomputed for internal links.
    seo_sequences = sorted(
        set(pool)
        | {int(record[0]) for records in browse_rows.values() for record in records}
    )
    reading_groups: dict[str, list[int]] = defaultdict(list)
    for seq in seo_sequences:
        info = summaries.get(seq)
        if info is None:
            continue
        reading_groups[norm_word(info["reading"] or info["term"])].append(seq)
    seo_set = set(seo_sequences)
    seo_entry_data: dict[int, dict] = {}
    for mapping in entries_by_bucket.values():
        for seq_str, data in mapping.items():
            seq = int(seq_str)
            if seq in seo_set:
                seo_entry_data[seq] = data

    def peer_key(peer: int) -> tuple:
        info = summaries[peer]
        return (
            -info["score"],
            0 if "★" in info["flags"] else 1,
            len(info["term"]),
            peer,
        )

    seo_entries: dict[str, dict] = {}
    for seq in seo_sequences:
        info = summaries.get(seq)
        data = seo_entry_data.get(seq)
        if info is None or data is None:
            continue
        reading_key = norm_word(info["reading"] or info["term"])
        peers = [peer for peer in reading_groups.get(reading_key, []) if peer != seq]
        peers.sort(key=peer_key)
        same_reading = []
        for peer in peers[:6]:
            pinfo = summaries[peer]
            same_reading.append(
                [
                    peer,
                    pinfo["term"],
                    pinfo["reading"],
                    pinfo["flags"],
                    pinfo["pos"],
                    pinfo["short"],
                ]
            )
        seo_entries[str(seq)] = {
            "seq": seq,
            "term": info["term"],
            "reading": info["reading"],
            "flags": info["flags"],
            "pos": info["pos"],
            "short": info["short"],
            "rows": data["r"],
            "h": data["h"],
            "sameReading": same_reading,
        }
    seo_payload = {
        "sequences": [seq for seq in seo_sequences if str(seq) in seo_entries],
        "entries": seo_entries,
    }
    seo_raw = json.dumps(seo_payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    (out / "seo.json").write_bytes(seo_raw)
    print(
        f"SEO static pages: {len(seo_payload['sequences'])} sequences, seo.json raw "
        f"{len(seo_raw)/1e6:.2f} MB",
        flush=True,
    )

    # ---- definition bigram index + docs table -------------------------------
    import gzip as gzip_mod

    docs_order: list[dict] = []
    defs_text: dict[int, str] = {}
    with gzip_mod.open(DEFS_JSONL, "rt", encoding="utf-8") as fh:
        for line in fh:
            item = json.loads(line)
            seq = int(item["sequence"])
            if seq not in summaries:
                continue
            info = summaries[seq]
            info["_star"] = "★" in info["flags"]
            docs_order.append({"seq": seq, **item, "_info": info})
            parts: list[str] = []
            for sense in item.get("senses", []):
                parts.extend(sense.get("defs", []))
                parts.extend(sense.get("notes", []))
                parts.extend(sense.get("info", []))
            defs_text[seq] = norm_def("".join(str(part) for part in parts))

    docs_order.sort(
        key=lambda item: (
            -item["_info"]["score"],
            0 if item["_info"]["flags"] and "★" in item["_info"]["flags"] else 1,
            len(item["_info"]["term"]),
            item["_info"]["seq"],
        )
    )
    docs_meta = {
        "seq": [],
        "term": [],
        "reading": [],
        "tags": [],
        "pos": [],
    }
    postings: dict[str, list[int]] = defaultdict(list)
    for doc_id, item in enumerate(docs_order):
        info = item["_info"]
        docs_meta["seq"].append(info["seq"])
        docs_meta["term"].append(info["term"])
        docs_meta["reading"].append(info["reading"])
        docs_meta["tags"].append(info["flags"])
        docs_meta["pos"].append(info["pos"])
        text = defs_text.get(info["seq"], "")
        if len(text) < 2:
            continue
        seen_grams: set[str] = set()
        for i in range(len(text) - 1):
            gram = text[i : i + 2]
            if gram in seen_grams:
                continue
            seen_grams.add(gram)
            postings[gram].append(doc_id)

    defs_dir = out / "defs"
    (defs_dir / DEF_BUCKET_NAME).mkdir(parents=True)
    buckets: list[dict[str, str]] = [dict() for _ in range(DEF_BUCKETS)]
    for gram, ids in postings.items():
        encoded = base64.b64encode(encode_varints(ids)).decode("ascii")
        buckets[fnv1a(gram) % DEF_BUCKETS][gram] = encoded
    for bucket_id, bucket in enumerate(buckets):
        if not bucket:
            continue
        raw = json.dumps(bucket, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        (defs_dir / DEF_BUCKET_NAME / f"{bucket_id}.json").write_bytes(raw)
    docs_raw = json.dumps(docs_meta, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    (defs_dir / "docs.json").write_bytes(docs_raw)
    print(
        f"definition index: {len(postings)} bigrams, {sum(len(v) for v in postings.values())} postings, "
        f"{DEF_BUCKETS} buckets, docs table raw {len(docs_raw)/1e6:.1f} MB "
        f"({time.time()-started:.1f}s)",
        flush=True,
    )

    # ---- media ---------------------------------------------------------------
    media_root = out / "media"
    media_count = 0
    media_bytes = 0
    for info in zf.infolist():
        name = info.filename
        if name.endswith("/") or name.startswith("term_bank_"):
            continue
        if not name.startswith("jitendex/"):
            continue
        if ".." in name:
            raise SystemExit(f"unsafe media path: {name}")
        target = media_root / name
        target.parent.mkdir(parents=True, exist_ok=True)
        data = zf.read(name)
        target.write_bytes(data)
        media_count += 1
        media_bytes += len(data)
    print(f"media: {media_count} files ({media_bytes/1e6:.1f} MB)", flush=True)

    # ---- meta ----------------------------------------------------------------
    defs_count = len(docs_order)
    sense_count = sum(len(item.get("senses", [])) for item in docs_order)
    meta = {
        "title": index.get("title", "Supaidex"),
        "revision": index.get("revision", ""),
        "description": index.get("description", ""),
        "attribution": index.get("attribution", ""),
        "source": {
            "title": "Jitendex",
            "revision": "2026.11.23.0",
            "url": "https://jitendex.org",
        },
        "counts": {
            "sequences": len(real_rows),
            "rows": sum(map(len, real_rows.values())) + sum(map(len, redirect_rows.values())),
            "realRows": sum(map(len, real_rows.values())),
            "redirectRows": sum(map(len, redirect_rows.values())),
            "senses": sense_count,
            "definitions": defs_count,
        },
        "entryBucket": args.entry_bucket,
        "entryBuckets": sorted(entries_by_bucket),
        "pool": pool,
        "rows": browse_rows,
        "rowCounts": row_counts,
        "rowOrder": [row for row, _ in KANA_ROWS],
        "word": {
            "chunks": len(chunks),
            "entries": len(word_entries),
            "top": top_chars,
        },
        "defs": {
            "buckets": DEF_BUCKETS,
        },
    }
    (out / "meta.json").write_text(
        json.dumps(meta, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    # Remove browse duplicate (kept separate for lazy fetch) from meta? Keep small: strip rows.
    meta_light = dict(meta)
    meta_light.pop("rows", None)
    (out / "meta.json").write_text(
        json.dumps(meta_light, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"
    )
    print(f"done: {time.time()-started:.1f}s -> {out}", flush=True)


if __name__ == "__main__":
    main()
