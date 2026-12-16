---
name: md-pdf-scholar
description: Convert academic, mathematical, or statistical Markdown (.md) notes deterministically into styled A4 academic PDFs using a bundled Python script, offline KaTeX, and headless Edge/Chrome without LLM rewriting or LaTeX installation. Use whenever the user asks to convert Markdown notes, lecture modules, math/statistics derivations, or study sheets (.md) to PDF, export Markdown to academic PDF, or batch-compile .md files with consistent academic typography.
---

# md-pdf-scholar

Convert academic Markdown (`.md`) notes containing LaTeX math, tables, callout boxes, and exercises into clean, consistently styled A4 PDF documents via `scripts/md_to_pdf.py`, bundled offline KaTeX (`assets/katex/`), and headless Microsoft Edge or Google Chrome.

## When to Use

- The user wants to convert one or more `.md` files (lecture notes, thesis theory modules, math/statistics derivations) into PDF.
- The user wants deterministic, zero-hallucination conversion that preserves every equation and wording verbatim.
- The user wants consistent academic PDF styling (navy header banner, callout boxes, exercise boxes, clean tables, and page numbering) without needing to install MiKTeX or TeX Live.

## Steps

1. Verify prerequisites in the environment before compiling:
   - Confirm Python 3.8+ is available (`python --version` or `python3 --version`).
   - Confirm `assets/katex/katex.min.css`, `assets/katex/katex.min.js`, and `assets/katex/auto-render.min.js` exist in the skill directory.
   - `scripts/md_to_pdf.py` automatically detects Microsoft Edge (`msedge`) or Google Chrome (`chrome`).

2. Run the bundled converter script for each input `.md` file:

```bash
python scripts/md_to_pdf.py <input.md> -o <output.pdf>
```

   - Add `--save-html <output.html>` if you need to inspect or debug the generated HTML/KaTeX output.
   - Always run with a reasonable timeout (e.g., 60 seconds) so malformed input never hangs.

3. Check the CLI summary printed by the script:
   - Confirm `[OK] PDF deterministik (zero-install) selesai` and verify the browser used, page count, and file size.

4. Return the generated PDF file(s) to the user and briefly report the page count.

## Supported Markdown Conventions

- `# Modul X: Judul`: Rendered as the top navy banner (text before `:` becomes the eyebrow label, text after `:` becomes the main title).
- `## Subtopik ...`: Rendered as the banner subtitle (works whether placed before or after the top `---` separator).
- Paragraph(s) between `#`/`##` and `---` (or first `###`): Rendered inside a light gray metadata box below the banner.
- `### 1. ...`: Rendered as numbered section headings with a horizontal accent rule.
- `### Latihan ...` (or titles containing `Latihan`, `Exercise`, `Soal`): Wrapped automatically in a green `exercisebox`.
- `#### ...`: Rendered as unnumbered subsection headings.
- Blockquotes (`> **Judul:** ...`): Rendered as a blue `notebox`, or amber `warmbox` if the title contains `padanan`, `peringatan`, `warning`, or `perhatian`.
- Inline math (`$...$`) and display math (`$$...$$`, including `\begin{aligned}...\end{aligned}`, matrices, `\underbrace`, etc.): Passed verbatim to offline KaTeX (`\Cov`, `\Var`, `\diag` macros pre-configured).
- Markdown tables (`| ... |`): Rendered as styled academic tables with alternating row shading.
- Explicit page breaks (`<!-- pagebreak -->` or `<div style="page-break-before: always;"></div>`): Forces a page break before the following content.

## Gotchas

- **Headless browser required:** At least one of Microsoft Edge or Google Chrome must be installed on the machine. If neither is found in standard paths or `PATH`, the script exits with code `2`.
- **Unsupported LaTeX-only macros:** KaTeX supports the vast majority of standard math/AMS macros, but document-level TeX packages (e.g., `tikz` diagrams) are not supported.
- **Verbatim fidelity:** Do not rewrite or summarize the user's Markdown content with an LLM before passing it to the script unless the user explicitly asks for content edits.
