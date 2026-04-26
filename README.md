# Thesis Opponent Review

`thesis-opponent-review` is a Codex skill for evaluating academic theses and drafting formal opponent reports.

## What It Includes

- `SKILL.md`: the skill definition and workflow
- `scripts/extract_thesis_docx.py`: DOCX extraction for review-oriented analysis
- `scripts/reference_audit.py`: rough author-year bibliography audit
- `references/opponent_report_criteria.md`: review checklist and red flags
- `references/report_template.md`: English report template that can be adapted to the thesis language
- `agents/openai.yaml`: UI metadata for the skill

## Default Behavior

- The report language defaults to the thesis language unless the user explicitly requests another language.
- The source thesis should remain unchanged.
- Citation audit findings are rough until manually verified.

## Dependencies

Install the Python dependency used by the DOCX extractor:

```bash
pip install -r requirements.txt
```

## Intended Use

This repository is designed for use inside a Codex skill environment and can also serve as a reusable template for thesis review workflows.
