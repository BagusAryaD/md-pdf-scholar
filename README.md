# md-pdf-scholar

An Agent Skill for deterministically converting academic, mathematical, and statistical Markdown (`.md`) notes into clean, publication-style PDFs without LLM rewriting or heavy LaTeX installations (`pdflatex` / TeX Live / MiKTeX).

It uses a deterministic Python parser, bundled offline **KaTeX** for math rendering, CSS Paged Media for A4 layout, and headless **Microsoft Edge** or **Google Chrome** for PDF generation.

## Folder Structure

```text
md-pdf-scholar/
├── SKILL.md                  # Agent Skill instructions & metadata
├── README.md                 # Repository documentation
├── assets/
│   └── katex/                # Bundled offline KaTeX CSS, JS, and fonts
├── examples/
│   ├── 01-model-umum-lmm-dan-struktur-kovarians.md   # Sample input Markdown
│   └── 01-model-umum-lmm-dan-struktur-kovarians.pdf  # Generated demo PDF
└── scripts/
    └── md_to_pdf.py          # Deterministic converter script (Python stdlib + headless browser)
```

## Prerequisites

- **Python 3.8+** (uses standard library only — no `pip install` required)
- **Microsoft Edge** or **Google Chrome** (pre-installed on most Windows/macOS systems; used in `--headless --print-to-pdf` mode)

## Direct Usage (CLI)

```bash
python scripts/md_to_pdf.py examples/01-model-umum-lmm-dan-struktur-kovarians.md -o output.pdf
```

Optional flag to save the intermediate `.html` file:

```bash
python scripts/md_to_pdf.py notes.md -o notes.pdf --save-html notes.html
```

## Supported Markdown Features

- `# Module X: Title`: Top navy banner with eyebrow label and main title
- `## Subtitle`: Banner subtitle
- Metadata paragraph(s) before `---` or first `###`: Light gray metadata box
- `### 1. ...`: Numbered sections with accent underline
- `### Latihan ...` / `Exercise` / `Soal`: Green exercise box
- `#### ...`: Unnumbered subsections
- `> **Title:** ...`: Blue note callout box (or amber warning box for `padanan` / `peringatan` / `warning` / `perhatian`)
- `$...$` and `$$...$$` (including `aligned`, `pmatrix`, `\underbrace`, etc.): Rendered offline via bundled KaTeX
- Markdown tables (`| ... |`): Styled full-width academic tables with alternating row shading
- `<!-- pagebreak -->` or `<div style="page-break-before: always;"></div>`: Explicit page break directive
