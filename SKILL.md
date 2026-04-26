---
name: thesis-opponent-review
description: Evaluate academic theses, dissertations, diploma works, bachelor's/master's theses, or PhD manuscripts and create a formal opponent/examiner/reviewer report. Use when Codex is asked to assess a thesis document in DOCX/PDF or extracted text, check scientific quality, methodology, statistics, literature, citations, structure, figures/tables, formatting, and then produce an opponent report with strengths, weaknesses, defense questions, and a recommendation, optionally as DOCX/PDF.
---

# Thesis Opponent Review

## Goal

Produce a rigorous, fair opponent report from a thesis-like document. Treat the task as academic review, not copyediting only: evaluate the scientific question, evidence, methods, limitations, writing, references, and readiness for defense.

Use companion skills when relevant:
- Use `doc` for DOCX extraction, editing, rendering, and DOCX output.
- Use `pdf` for PDF extraction, rendering, and PDF output.
- Use `citation-management` for DOI/PMID checks, bibliography validation, and targeted source verification.

## Default Assumptions

If the user does not specify details, assume:
- Report language: the thesis language inferred from the title page and main body. If the language is unclear, fall back to the user's language and disclose the assumption.
- Output location: `output/doc/` for DOCX and `output/pdf/` for PDF, with stable descriptive filenames.
- Working files: `tmp/docs/opponent_<thesis_stem>/`.
- Source document must not be modified.
- A grade is optional. Recommend defense readiness; assign a grade only if the user asks or the institution's scale is clear.

Always disclose any limitation such as failed rendering, missing dependencies, unreadable scans, or unavailable bibliography metadata.

## Workflow

### 1. Intake

Identify:
- Thesis file path(s), type (`.docx`, `.pdf`, text), title, author, supervisor, institution, year.
- Field and expected level: bachelor's, master's, PhD, habilitation, manuscript.
- Requested report language, output format, and grading scale if supplied.

If key metadata is absent, extract it from the title page and document properties. If report language is not specified, infer it from the thesis front matter and body text. Do not block on missing metadata unless the report cannot be attributed.

### 2. Extract And Render

Create a clean work directory, then extract both text and structure.

For DOCX:
```bash
python scripts/extract_thesis_docx.py /path/to/thesis.docx --outdir tmp/docs/opponent_stem
```

For PDF, use the `pdf` skill and prefer rendering pages with Poppler. For DOCX layout review, try LibreOffice DOCX-to-PDF conversion, then `pdftoppm`; if this hangs or fails, use QuickLook thumbnails on macOS or continue from structured extraction and disclose the limitation.

Minimum extracted artifacts to inspect:
- `full_text.txt`
- `headings.json`
- `stats.json`
- `tables.json`
- `references_extracted.txt` or the reference section in the text
- representative rendered pages or extracted figures when available

### 3. Audit References

Run the rough reference audit on extracted text:
```bash
python scripts/reference_audit.py tmp/docs/opponent_stem/full_text.txt --outdir tmp/docs/opponent_stem
```

Use the output as a triage aid, not as final truth. Verify suspicious items manually in the text before reporting them. Escalate to `citation-management` when:
- DOI accuracy matters.
- Several citations appear missing or malformed.
- The report explicitly needs a bibliography quality assessment.
- The thesis uses recent, obscure, or high-stakes biomedical/legal/clinical claims.

Citation checks to mention when relevant:
- Number of references and DOI coverage.
- Duplicate DOIs or duplicate reference keys.
- In-text citations not found in the bibliography.
- Bibliography entries that appear uncited.
- Inconsistent year suffixes (`2023a`/`2023b`).
- Mixed styles, incomplete publisher/report metadata, broken URLs, or tool artifacts.

### 4. Read For Academic Judgment

Read enough of each section to ground the report. Use `references/opponent_report_criteria.md` as the evaluation checklist.

Evaluate:
- Relevance, novelty, and fit to the degree level.
- Clarity of aims and whether aims match the results.
- Experimental or analytical design, controls, sample size, randomization, blinding, inclusion/exclusion criteria, batch effects, and reproducibility.
- Statistical methods, multiple-testing correction, effect sizes, uncertainty, and interpretation of non-significant results.
- Whether figures/tables support claims and remain readable.
- Whether conclusions stay within the data.
- Literature coverage, citation accuracy, and balance.
- Language, structure, formatting, title page, abstracts, table of contents, figure/table numbering, ethics approvals, and acknowledgments.

### 5. Draft The Report

Use a formal, balanced opponent voice:
- Lead with what the thesis is about and what was reviewed.
- State strengths concretely.
- Separate major methodological limitations from editorial issues.
- Phrase criticism as actionable defects or defense questions.
- Avoid overstating certainty when sample size, rendering, or citation checks were limited.
- Do not invent missing data, sources, grades, or institutional rules.
- By default, draft the report in the same language as the thesis unless the user explicitly requests another language.

Recommended sections:
1. General characterization.
2. Relevance and scientific framing.
3. Main strengths.
4. Methodological and interpretive remarks.
5. Writing, formatting, and presentation remarks.
6. Bibliography and citation remarks.
7. Questions for the defense.
8. Final conclusion and recommendation.

`references/report_template.md` provides reusable wording and section structure in English. Adapt or translate it to the actual report language; do not paste the template blindly.

### 6. Produce Output Artifacts

If the user asks for a written report, create a polished artifact:
- DOCX for editable review.
- PDF for final reading or signing.
- Both when the user likely needs to submit or share the report.

Use professional formatting: consistent font, clear headings, readable margins, and signature lines if appropriate. Render the final PDF or DOCX preview and inspect all pages. Confirm:
- Cyrillic/diacritics render correctly.
- Text is not clipped.
- Bullets and headings are aligned.
- Page count and output paths are correct.

In the final response, provide absolute file links and a short summary of the recommendation, main limitations, and validation performed.

## Quality Gates

Before final delivery:
- Source thesis remains unchanged.
- Report claims are traceable to extracted thesis content.
- Major limitations are separated from minor language/style issues.
- Defense questions target the real weaknesses or interesting findings.
- Citation audit findings are marked as rough unless manually verified.
- Rendering failures or missing dependencies are disclosed.
- Output artifacts open or render successfully.

## Resource Map

- `scripts/extract_thesis_docx.py`: Extract DOCX text, headings, tables, figures, document stats, and rough reference section.
- `scripts/reference_audit.py`: Rough APA/author-year bibliography audit from extracted text.
- `references/opponent_report_criteria.md`: Detailed review criteria and red flags.
- `references/report_template.md`: English opponent report template and reusable phrasing that can be adapted to the thesis language.
