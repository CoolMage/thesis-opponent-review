#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
from collections import Counter
from pathlib import Path


REFERENCE_HEADINGS = {
    "references",
    "reference list",
    "bibliography",
    "literature",
    "works cited",
    "список литературы",
    "библиографический список",
    "литература",
    "seznam literatury",
    "použitá literatura",
}


AUTHOR = r"[A-ZÀ-ŽА-ЯЁ][A-Za-zÀ-žА-яЁёŠšŽžÖöÜüÄäÉéÁáÍíÓóÚúÇçÑñØøÅåÆæß'\-]{2,}"
YEAR = r"(?:19|20)\d{2}[a-z]?"


def normalize_heading(text: str) -> str:
    text = re.sub(r"\s+", " ", text.lower()).strip(" .:-")
    text = re.sub(r"^\d+(\.\d+)*\.?\s+", "", text)
    return text


def split_text(path: Path) -> list[str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    return [part.strip() for part in re.split(r"\n\s*\n", raw) if part.strip()]


def find_references(paragraphs: list[str]) -> tuple[int, list[str]]:
    for idx, paragraph in enumerate(paragraphs):
        if normalize_heading(paragraph) in REFERENCE_HEADINGS:
            return idx, paragraphs[idx + 1 :]
    return -1, []


def parse_reference_key(ref: str) -> tuple[str, str] | None:
    match = re.match(rf"^({AUTHOR})\b.*?\(({YEAR})\)", ref)
    if not match:
        return None
    return match.group(1).lower(), match.group(2)


def parse_in_text_keys(body: str) -> list[tuple[str, str]]:
    keys = []
    parenthetical = re.compile(rf"\(([^()]*?{YEAR}[^()]*)\)")
    inside_citation = re.compile(rf"^\s*({AUTHOR})(?:\s+et al\.|\s*&\s*{AUTHOR})?[^,;]*,\s*({YEAR})")
    for parenthetical_match in parenthetical.finditer(body):
        content = parenthetical_match.group(1)
        for part in re.split(r";", content):
            match = inside_citation.search(part.strip())
            if match:
                keys.append((match.group(1).lower(), match.group(2)))

    narrative = re.compile(rf"({AUTHOR})(?:\s+et al\.)?\s*\(({YEAR})\)")
    for match in narrative.finditer(body):
        keys.append((match.group(1).lower(), match.group(2)))
    return keys


def main() -> int:
    parser = argparse.ArgumentParser(description="Rough author-year bibliography audit for extracted thesis text.")
    parser.add_argument("full_text", type=Path)
    parser.add_argument("--outdir", type=Path)
    args = parser.parse_args()

    paragraphs = split_text(args.full_text)
    ref_start, refs = find_references(paragraphs)
    if ref_start == -1:
        report = {
            "error": "reference heading not found",
            "reference_count": 0,
            "missing_from_references_rough_count": None,
        }
        print(json.dumps(report, ensure_ascii=False, indent=2))
        return 1

    body = "\n\n".join(paragraphs[:ref_start])
    reference_keys = [key for ref in refs if (key := parse_reference_key(ref))]
    in_text_keys = parse_in_text_keys(body)

    doi_re = re.compile(r"https?://doi\.org/([^\s)]+)", flags=re.IGNORECASE)
    doi_values = [match.group(1).rstrip(".,") for ref in refs for match in doi_re.finditer(ref)]

    ref_counter = Counter(reference_keys)
    doi_counter = Counter(doi_values)
    body_key_set = set(in_text_keys)
    ref_key_set = set(reference_keys)

    missing = sorted(body_key_set - ref_key_set)
    uncited = sorted(ref_key_set - body_key_set)
    duplicate_reference_keys = {
        f"{author} {year}": count
        for (author, year), count in ref_counter.items()
        if count > 1
    }
    duplicate_dois = {doi: count for doi, count in doi_counter.items() if count > 1}
    refs_without_doi = [ref for ref in refs if not doi_re.search(ref)]
    suffix_in_text = sorted(key for key in body_key_set if re.search(r"[a-z]$", key[1]))
    suffix_in_refs = sorted(key for key in ref_key_set if re.search(r"[a-z]$", key[1]))

    report = {
        "reference_heading_index": ref_start,
        "reference_count": len(refs),
        "parsed_reference_key_count": len(reference_keys),
        "in_text_author_year_count": len(in_text_keys),
        "doi_count": len(doi_values),
        "refs_without_doi_count": len(refs_without_doi),
        "duplicate_reference_keys": duplicate_reference_keys,
        "duplicate_dois": duplicate_dois,
        "missing_from_references_rough_count": len(missing),
        "missing_from_references_rough_sample": missing[:80],
        "uncited_references_rough_count": len(uncited),
        "uncited_references_rough_sample": uncited[:80],
        "year_suffixes_in_text": suffix_in_text,
        "year_suffixes_in_references": suffix_in_refs,
        "refs_without_doi_sample": refs_without_doi[:40],
    }

    if args.outdir:
        args.outdir.mkdir(parents=True, exist_ok=True)
        (args.outdir / "reference_audit.json").write_text(
            json.dumps(report, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        (args.outdir / "references_extracted.txt").write_text(
            "\n\n".join(refs),
            encoding="utf-8",
        )

    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
