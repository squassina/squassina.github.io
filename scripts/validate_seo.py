#!/usr/bin/env python3
"""Validate generated canonical URLs, social metadata, sitemap and hreflang pairs."""

from __future__ import annotations

import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlparse

SITE_ORIGIN = "https://ricardo.squassina.ia.br"
LEGACY_ORIGIN = "https://squassina.github.io"


class MetadataParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.canonicals: list[str] = []
        self.alternates: dict[str, str] = {}
        self.meta: dict[str, list[str]] = {}
        self.scripts: list[str] = []
        self._in_jsonld = False
        self._script_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        values = {key: value or "" for key, value in attrs}
        if tag == "link":
            rel = values.get("rel", "").lower().split()
            if "canonical" in rel:
                self.canonicals.append(values.get("href", ""))
            if "alternate" in rel and values.get("hreflang"):
                self.alternates[values["hreflang"]] = values.get("href", "")
        if tag == "meta":
            key = values.get("property") or values.get("name")
            if key:
                self.meta.setdefault(key.lower(), []).append(values.get("content", ""))
        if tag == "script" and values.get("type", "").lower() == "application/ld+json":
            self._in_jsonld = True
            self._script_parts = []

    def handle_data(self, data: str) -> None:
        if self._in_jsonld:
            self._script_parts.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "script" and self._in_jsonld:
            self.scripts.append("".join(self._script_parts))
            self._in_jsonld = False


def local_html(root: Path, url: str) -> Path | None:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.netloc != urlparse(SITE_ORIGIN).netloc:
        return None
    path = unquote(parsed.path)
    if path.endswith("/"):
        path += "index.html"
    candidate = (root / path.lstrip("/")).resolve()
    return candidate if candidate.is_file() and root.resolve() in candidate.parents else None


def main() -> int:
    root = Path(sys.argv[1] if len(sys.argv) > 1 else "_site").resolve()
    errors: list[str] = []
    pages: dict[Path, MetadataParser] = {}
    canonical_to_page: dict[str, Path] = {}

    html_files = sorted(root.rglob("*.html"))
    if not html_files:
        errors.append(f"No HTML pages found in {root}")

    for path in html_files:
        parser = MetadataParser()
        page_content = path.read_text(encoding="utf-8")
        if LEGACY_ORIGIN in page_content:
            errors.append(f"{path.relative_to(root)}: contains legacy GitHub Pages origin")
        parser.feed(page_content)
        pages[path] = parser
        relative = path.relative_to(root).as_posix()
        if len(parser.canonicals) != 1 or not parser.canonicals[0]:
            errors.append(f"{relative}: expected exactly one non-empty canonical link")
            continue
        canonical = parser.canonicals[0]
        parsed = urlparse(canonical)
        if parsed.scheme != "https" or parsed.netloc != urlparse(SITE_ORIGIN).netloc:
            errors.append(f"{relative}: canonical uses unexpected origin: {canonical}")
        if LEGACY_ORIGIN in canonical:
            errors.append(f"{relative}: legacy GitHub Pages origin in canonical")
        canonical_to_page[canonical] = path

        og_urls = parser.meta.get("og:url", [])
        if og_urls != [canonical]:
            errors.append(f"{relative}: og:url must equal canonical URL")
        if parser.meta.get("twitter:card") != ["summary_large_image"]:
            errors.append(f"{relative}: Twitter card must be summary_large_image")
        for key in ("og:url",):
            if any(LEGACY_ORIGIN in value for value in parser.meta.get(key, [])):
                errors.append(f"{relative}: legacy origin in {key}")
        if any(LEGACY_ORIGIN in script for script in parser.scripts):
            errors.append(f"{relative}: legacy origin in JSON-LD")

    for path, parser in pages.items():
        relative = path.relative_to(root).as_posix()
        alternates = parser.alternates
        if not alternates:
            continue  # English-only pages intentionally have no language pair.
        if not {"pt-BR", "en", "x-default"}.issubset(alternates):
            errors.append(f"{relative}: incomplete hreflang set: {sorted(alternates)}")
            continue
        pt_url, en_url = alternates["pt-BR"], alternates["en"]
        if alternates["x-default"] != pt_url:
            errors.append(f"{relative}: x-default must point to the pt-BR URL")
        pt_file, en_file = local_html(root, pt_url), local_html(root, en_url)
        if not pt_file or not en_file:
            errors.append(f"{relative}: hreflang target missing locally ({pt_url}, {en_url})")
            continue
        for target_file, label in ((pt_file, "pt-BR"), (en_file, "en")):
            target = pages.get(target_file)
            if not target:
                errors.append(f"{relative}: hreflang target is not a parsed HTML page: {target_file}")
                continue
            if target.alternates.get("pt-BR") != pt_url or target.alternates.get("en") != en_url:
                errors.append(f"{target_file.relative_to(root)}: hreflang pair is not reciprocal with {relative}")
        if pt_url not in canonical_to_page or en_url not in canonical_to_page:
            errors.append(f"{relative}: hreflang URLs must resolve to canonical pages")

    for name in ("sitemap.xml", "feed.xml", "robots.txt"):
        path = root / name
        if not path.is_file():
            errors.append(f"Missing generated {name}")
            continue
        content = path.read_text(encoding="utf-8")
        if LEGACY_ORIGIN in content:
            errors.append(f"{name}: contains legacy origin")
        if name == "robots.txt" and f"Sitemap: {SITE_ORIGIN}/sitemap.xml" not in content:
            errors.append("robots.txt: Sitemap directive does not use the canonical origin")

    if errors:
        print("\n".join(f"ERROR: {error}" for error in errors), file=sys.stderr)
        return 1
    print(f"SEO validation passed: {len(html_files)} HTML pages, canonical URLs, hreflang pairs, sitemap, feed and robots.txt.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
