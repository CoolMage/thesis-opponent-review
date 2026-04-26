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

## Recommended Companion Skills

This skill works better when the following Codex skills are available:

- [`doc`](https://github.com/openai/skills/blob/main/skills/.curated/doc/SKILL.md) for `.docx` extraction, editing, rendering, and layout checks. Install with `$skill-installer doc`.
- [`pdf`](https://github.com/openai/skills/blob/main/skills/.curated/pdf/SKILL.md) for PDF extraction, rendered page review, and final artifact validation. Install with `$skill-installer pdf`.
- `citation-management` for DOI or PMID checks, bibliography validation, and targeted source verification. If it is already installed in your Codex environment, use it alongside this skill. If not, install it from your preferred upstream with the [`skill-installer`](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md) workflow.

Useful links:

- [OpenAI skills catalog](https://github.com/openai/skills)
- [Skill installer documentation](https://github.com/openai/skills/blob/main/skills/.system/skill-installer/SKILL.md)

Example install commands:

```bash
$skill-installer doc
$skill-installer pdf

# If citation-management is not already installed, use your chosen upstream:
$skill-installer install <github-url-to-your-citation-management-skill>
```

After installing additional skills, restart Codex so they become available in new sessions.

## Dependencies

Install the Python dependency used by the DOCX extractor:

```bash
pip install -r requirements.txt
```

## Intended Use

This repository is designed for use inside a Codex skill environment and can also serve as a reusable template for thesis review workflows.
