#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from xml.etree import ElementTree as ET

from docx import Document


NS = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "dcterms": "http://purl.org/dc/terms/",
}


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


def clean_text(text: str) -> str:
    return re.sub(r"[ \t]+", " ", text.replace("\u00a0", " ")).strip()


def cell_text(cell) -> str:
    return "\n".join(clean_text(p.text) for p in cell.paragraphs if clean_text(p.text))


def xml_paragraphs(xml_bytes: bytes) -> list[str]:
    root = ET.fromstring(xml_bytes)
    paragraphs: list[str] = []
    for paragraph in root.findall(".//w:p", NS):
        pieces: list[str] = []
        for node in paragraph.iter():
            if node.tag == f"{{{NS['w']}}}t" and node.text:
                pieces.append(node.text)
            elif node.tag == f"{{{NS['w']}}}tab":
                pieces.append("\t")
            elif node.tag == f"{{{NS['w']}}}br":
                pieces.append("\n")
        text = clean_text("".join(pieces))
        if text:
            paragraphs.append(text)
    return paragraphs


def find_reference_section(paragraphs: list[str]) -> tuple[int, list[str]]:
    for idx, text in enumerate(paragraphs):
        normalized = re.sub(r"\s+", " ", text.lower()).strip(" .:-")
        normalized = re.sub(r"^\d+(\.\d+)*\.?\s+", "", normalized)
        if normalized in REFERENCE_HEADINGS:
            return idx, paragraphs[idx + 1 :]
    return -1, []


def core_properties(zip_file: zipfile.ZipFile) -> dict[str, str]:
    if "docProps/core.xml" not in zip_file.namelist():
        return {}
    root = ET.fromstring(zip_file.read("docProps/core.xml"))
    props: dict[str, str] = {}
    for key, xpath in {
        "title": ".//dc:title",
        "subject": ".//dc:subject",
        "creator": ".//dc:creator",
        "description": ".//dc:description",
        "created": ".//dcterms:created",
        "modified": ".//dcterms:modified",
    }.items():
        node = root.find(xpath, NS)
        if node is not None and node.text:
            props[key] = node.text
    return props


def app_properties(zip_file: zipfile.ZipFile) -> dict[str, str | int]:
    if "docProps/app.xml" not in zip_file.namelist():
        return {}
    root = ET.fromstring(zip_file.read("docProps/app.xml"))
    props: dict[str, str | int] = {}
    ns = {"ep": "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties"}
    for key in ["Pages", "Words", "Characters", "CharactersWithSpaces", "Paragraphs", "Lines"]:
        node = root.find(f".//ep:{key}", ns)
        if node is not None and node.text:
            try:
                props[key.lower()] = int(node.text)
            except ValueError:
                props[key.lower()] = node.text
    return props


def main() -> int:
    parser = argparse.ArgumentParser(description="Extract structure and review aids from a DOCX thesis.")
    parser.add_argument("docx", type=Path)
    parser.add_argument("--outdir", type=Path, required=True)
    args = parser.parse_args()

    args.outdir.mkdir(parents=True, exist_ok=True)
    doc = Document(args.docx)

    paragraphs = []
    headings = []
    style_counts: Counter[str] = Counter()
    for idx, paragraph in enumerate(doc.paragraphs):
        text = clean_text(paragraph.text)
        if not text:
            continue
        style = paragraph.style.name if paragraph.style is not None else ""
        style_counts[style] += 1
        item = {"index": idx, "style": style, "text": text}
        paragraphs.append(item)
        if style.lower().startswith("heading") or re.match(r"^\d+(\.\d+)*\.?\s+\S", text):
            headings.append(item)

    tables = []
    for table_idx, table in enumerate(doc.tables, start=1):
        for row_idx, row in enumerate(table.rows, start=1):
            cells = [cell_text(cell) for cell in row.cells]
            if any(cells):
                tables.append({"table": table_idx, "row": row_idx, "cells": cells})

    with zipfile.ZipFile(args.docx) as zip_file:
        names = zip_file.namelist()
        full_paragraphs = xml_paragraphs(zip_file.read("word/document.xml"))
        image_files = [name for name in names if name.startswith("word/media/")]
        rels = zip_file.read("word/_rels/document.xml.rels").decode("utf-8", "ignore")
        core = core_properties(zip_file)
        app = app_properties(zip_file)

    ref_start, ref_items = find_reference_section(full_paragraphs)
    citation_re = re.compile(
        r"\([A-ZÀ-ŽА-ЯЁ][^()]{0,120},\s*(?:19|20)\d{2}[a-z]?(?:\s*;\s*[^()]+?(?:19|20)\d{2}[a-z]?)*\)"
        r"|\[\d+(?:\s*[-,;]\s*\d+)*\]"
        r"|https?://doi\.org/|DOI\s*:",
        flags=re.IGNORECASE,
    )
    citation_like = [text for text in full_paragraphs if citation_re.search(text)]
    figure_refs = [
        text for text in full_paragraphs
        if re.search(r"\b(рисунок|рис\.|figure|fig\.)\b", text, flags=re.IGNORECASE)
    ]
    table_refs = [
        text for text in full_paragraphs
        if re.search(r"\b(таблица|табл\.|table)\b", text, flags=re.IGNORECASE)
    ]

    stats = {
        "input": str(args.docx),
        "paragraph_count_docx_api": len(paragraphs),
        "paragraph_count_xml": len(full_paragraphs),
        "table_count": len(doc.tables),
        "table_row_count": len(tables),
        "image_count": len(image_files),
        "word_count_est": sum(len(re.findall(r"\w+", text)) for text in full_paragraphs),
        "char_count_est": sum(len(text) for text in full_paragraphs),
        "reference_section_start_index": ref_start,
        "reference_item_count_rough": len([item for item in ref_items if len(item) > 20]),
        "citation_like_paragraphs": len(citation_like),
        "figure_related_paragraphs": len(figure_refs),
        "table_related_paragraphs": len(table_refs),
        "has_mendeley_relationship": "mendeley" in rels.lower(),
        "style_counts": dict(style_counts.most_common()),
        "core_properties": core,
        "app_properties": app,
    }

    outputs = {
        "full_text.txt": "\n\n".join(full_paragraphs),
        "paragraphs.json": json.dumps(paragraphs, ensure_ascii=False, indent=2),
        "headings.json": json.dumps(headings, ensure_ascii=False, indent=2),
        "tables.json": json.dumps(tables, ensure_ascii=False, indent=2),
        "references_extracted.txt": "\n\n".join(ref_items),
        "citation_like.txt": "\n\n".join(citation_like),
        "figure_refs.txt": "\n\n".join(figure_refs),
        "table_refs.txt": "\n\n".join(table_refs),
        "stats.json": json.dumps(stats, ensure_ascii=False, indent=2),
    }
    for filename, content in outputs.items():
        (args.outdir / filename).write_text(content, encoding="utf-8")

    print(json.dumps(stats, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
