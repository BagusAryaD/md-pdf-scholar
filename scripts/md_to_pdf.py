#!/usr/bin/env python3
"""
md_to_pdf.py — Konverter deterministik Markdown (.md) -> HTML/KaTeX -> PDF (.pdf)
Tanpa perlu instalasi LaTeX/MiKTeX/TeX Live. Hanya memakai Python stdlib +
aset KaTeX offline + Microsoft Edge / Google Chrome headless.
"""

import argparse
import html
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import List, Optional


SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_ROOT = SCRIPT_DIR.parent
KATEX_DIR = SKILL_ROOT / "assets" / "katex"


HTML_TEMPLATE = r"""<!DOCTYPE html>
<html lang="id">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>__PAGE_TITLE__</title>
<link rel="stylesheet" href="__KATEX_CSS__">
<style>
  :root {
    --navy-primary: #1B365D;
    --slate-accent: #2B6CB0;
    --soft-bg: #F4F7FA;
    --warm-bg: #FBF9F3;
    --warm-border: #B78727;
    --warm-title: #9A701F;
    --exercise-bg: #F3F8F5;
    --exercise-border: #2E6F40;
    --border-gray: #CBD5E1;
    --text-dark: #1E293B;
    --text-muted: #475569;
    --code-bg: #EEF2F6;
  }

  @page {
    size: A4;
    margin: 2.2cm 2.1cm 2.3cm 2.1cm;

    @top-left {
      content: "__HEADER_LEFT_CSS__";
      font-family: "KaTeX_Main", "Georgia", "Times New Roman", serif;
      font-size: 8pt;
      color: #475569;
      border-bottom: 0.4pt solid #CBD5E1;
      padding-bottom: 4pt;
      margin-bottom: 8pt;
      vertical-align: bottom;
    }

    @top-right {
      content: "__HEADER_RIGHT_CSS__";
      font-family: "KaTeX_Main", "Georgia", "Times New Roman", serif;
      font-size: 8pt;
      color: #475569;
      border-bottom: 0.4pt solid #CBD5E1;
      padding-bottom: 4pt;
      margin-bottom: 8pt;
      vertical-align: bottom;
    }

    @bottom-center {
      content: "Halaman " counter(page) " dari " counter(pages);
      font-family: "KaTeX_Main", "Georgia", "Times New Roman", serif;
      font-size: 8pt;
      color: #475569;
      vertical-align: top;
      padding-top: 6pt;
    }
  }

  @page :first {
    @top-left {
      content: none;
      border-bottom: none;
    }
    @top-right {
      content: none;
      border-bottom: none;
    }
  }

  * {
    box-sizing: border-box;
  }

  body {
    font-family: "KaTeX_Main", "Georgia", "Times New Roman", serif;
    font-size: 10.5pt;
    line-height: 1.48;
    color: var(--text-dark);
    margin: 0;
    padding: 0;
    counter-reset: section;
    -webkit-print-color-adjust: exact;
    print-color-adjust: exact;
  }

  p {
    margin: 0 0 8pt 0;
    text-align: justify;
    hyphens: auto;
  }

  /* Banner (print-safe: plain white background with navy left accent) */
  .banner {
    background-color: #FFFFFF;
    border: 0.6pt solid var(--border-gray);
    border-left: 4pt solid var(--navy-primary);
    border-radius: 3pt;
    padding: 12pt 16pt;
    margin-bottom: 10pt;
  }

  .banner-eyebrow {
    font-family: "Segoe UI", "Helvetica Neue", Arial, sans-serif;
    font-size: 8pt;
    font-weight: 700;
    letter-spacing: 0.05em;
    text-transform: uppercase;
    color: var(--slate-accent);
    margin-bottom: 4pt;
  }

  .banner-title {
    font-family: "KaTeX_Main", "Georgia", serif;
    font-size: 17.5pt;
    font-weight: 700;
    line-height: 1.22;
    color: var(--navy-primary);
    margin-bottom: 6pt;
  }

  .banner-subtitle {
    font-size: 10pt;
    line-height: 1.38;
    color: var(--text-muted);
  }

  /* Metadata Box */
  .metadata-box {
    background-color: #FFFFFF;
    border: 0.6pt solid var(--border-gray);
    border-left: 2.5pt solid var(--text-muted);
    border-radius: 3pt;
    padding: 7pt 12pt;
    font-size: 9.2pt;
    margin-bottom: 12pt;
  }

  .metadata-box p:last-child {
    margin-bottom: 0;
  }

  /* Headings */
  h2.section {
    font-family: "KaTeX_Main", "Georgia", serif;
    font-size: 12.5pt;
    font-weight: 700;
    color: var(--navy-primary);
    margin: 16pt 0 8pt 0;
    padding-bottom: 3pt;
    border-bottom: 0.8pt solid var(--slate-accent);
    counter-increment: section;
    break-after: avoid;
    page-break-after: avoid;
  }

  h2.section::before {
    content: counter(section) ". ";
  }

  h2.section-unnumbered {
    font-family: "KaTeX_Main", "Georgia", serif;
    font-size: 12.5pt;
    font-weight: 700;
    color: var(--navy-primary);
    margin: 16pt 0 8pt 0;
    padding-bottom: 3pt;
    border-bottom: 0.8pt solid var(--slate-accent);
    break-after: avoid;
    page-break-after: avoid;
  }

  h3.subsection {
    font-family: "KaTeX_Main", "Georgia", serif;
    font-size: 10.8pt;
    font-weight: 700;
    color: var(--slate-accent);
    margin: 11pt 0 4pt 0;
    break-after: avoid;
    page-break-after: avoid;
  }

  /* Inline code pill (print-safe: thin border, no ink fill) */
  code.pill {
    font-family: "Consolas", "Courier New", monospace;
    font-size: 8.8pt;
    background-color: #FFFFFF;
    border: 0.5pt solid var(--border-gray);
    padding: 0.5pt 3.5pt;
    border-radius: 2pt;
    color: var(--navy-primary);
  }

  code.plain {
    font-family: "Consolas", "Courier New", monospace;
    font-size: 9pt;
  }

  /* Lists */
  ul, ol {
    margin: 4pt 0 8pt 0;
    padding-left: 1.5em;
  }

  li {
    margin-bottom: 3.5pt;
    text-align: justify;
  }

  li > p:last-child {
    margin-bottom: 0;
  }

  /* Callout boxes (print-safe: plain white background with colored borders) */
  .notebox, .warmbox {
    background-color: #FFFFFF;
    border-radius: 2pt;
    padding: 8pt 10pt;
    margin: 8pt 0 10pt 0;
  }

  .notebox {
    border: 0.5pt solid var(--border-gray);
    border-left: 3pt solid var(--slate-accent);
  }

  .warmbox {
    border: 0.5pt solid #E2D5B5;
    border-left: 3pt solid var(--warm-border);
  }

  .box-title {
    font-size: 9.5pt;
    font-weight: 700;
    margin-bottom: 4pt;
    break-after: avoid;
    page-break-after: avoid;
  }

  .notebox .box-title {
    color: var(--navy-primary);
  }

  .warmbox .box-title {
    color: var(--warm-title);
  }

  .notebox p:last-child, .warmbox p:last-child {
    margin-bottom: 0;
  }

  /* Exercise box (print-safe: plain white background with green border & title rule) */
  .exercisebox {
    background-color: #FFFFFF;
    border: 0.6pt solid var(--exercise-border);
    border-left: 3.5pt solid var(--exercise-border);
    border-radius: 3pt;
    margin: 10pt 0 12pt 0;
    overflow: hidden;
  }

  .exercisebox-title {
    background-color: #FFFFFF;
    color: var(--exercise-border);
    border-bottom: 0.8pt solid var(--exercise-border);
    font-size: 10.5pt;
    font-weight: 700;
    padding: 6pt 11pt;
    break-after: avoid;
    page-break-after: avoid;
  }

  .exercisebox-body {
    padding: 9pt 11pt;
  }

  .exercisebox-body p:last-child {
    margin-bottom: 0;
  }

  /* Tables */
  .table-wrap {
    margin: 8pt 0 10pt 0;
  }

  table.academic-table {
    width: 100%;
    border-collapse: collapse;
    font-size: 9pt;
    line-height: 1.35;
  }

  table.academic-table thead th {
    background-color: #FFFFFF;
    color: var(--navy-primary);
    font-weight: 700;
    text-align: left;
    padding: 5.5pt 7pt;
    border-top: 1.5pt solid var(--navy-primary);
    border-bottom: 0.9pt solid var(--navy-primary);
  }

  table.academic-table.in-box thead th {
    background-color: #FFFFFF;
    color: var(--navy-primary);
    border-top: 1pt solid var(--navy-primary);
    border-bottom: 0.7pt solid var(--navy-primary);
  }

  table.academic-table tbody td {
    padding: 5pt 7pt;
    vertical-align: top;
    text-align: left;
    border-bottom: 0.4pt solid #E2E8F0;
  }

  table.academic-table tbody tr:last-child td {
    border-bottom: 1.2pt solid var(--navy-primary);
  }

  /* Math blocks */
  .math-display {
    margin: 8pt 0;
    text-align: center;
    overflow-x: visible;
    break-inside: avoid;
    page-break-inside: avoid;
  }

  .katex-display {
    margin: 0.45em 0 !important;
  }

  .katex {
    font-size: 1.02em;
  }
</style>
</head>
<body>
  <div class="banner">
    <div class="banner-eyebrow">__BANNER_EYEBROW__</div>
    <div class="banner-title">__BANNER_TITLE__</div>
    __BANNER_SUBTITLE_HTML__
  </div>
  __METADATA_BLOCK__
  __CONTENT__

<script src="__KATEX_JS__"></script>
<script src="__KATEX_AUTORENDER__"></script>
<script>
  document.addEventListener("DOMContentLoaded", function() {
    renderMathInElement(document.body, {
      delimiters: [
        {left: "$$", right: "$$", display: true},
        {left: "$", right: "$", display: false}
      ],
      throwOnError: false,
      strict: false,
      macros: {
        "\\Cov": "\\operatorname{Cov}",
        "\\Var": "\\operatorname{Var}",
        "\\diag": "\\operatorname{diag}"
      }
    });
  });
</script>
</body>
</html>
"""


def escape_html_text(s: str) -> str:
    return html.escape(s, quote=False)


def escape_css_string(s: str) -> str:
    """Escape plain text for use inside CSS content: '...'."""
    # Strip markdown/math wrappers for clean running header
    plain = re.sub(r"\$([^$]+)\$", r"\1", s)
    plain = plain.replace("\\mathbf{", "").replace("\\boldsymbol{", "").replace("\\text{", "")
    plain = plain.replace("}", "").replace("{", "").replace("\\", "")
    plain = re.sub(r"\*+([^*]+)\*+", r"\1", plain)
    plain = plain.replace('"', '\\"').replace("\n", " ").strip()
    return plain


def convert_inline(text: str, allow_code_pill: bool = True) -> str:
    """
    Convert Markdown inline syntax (math, code, bold, italic) to HTML
    while keeping KaTeX math expressions intact.
    """
    placeholders: List[str] = []

    def stash(snippet: str) -> str:
        idx = len(placeholders)
        placeholders.append(snippet)
        return f"\x00PH{idx}\x00"

    # 1. Protect inline math $...$
    def repl_math(m: re.Match) -> str:
        # Escape <, >, & inside math HTML text so browser passes raw math text to KaTeX
        return stash(escape_html_text(m.group(0)))

    text = re.sub(r"(?<!\$)\$(?!\$)(.+?)(?<!\$)\$(?!\$)", repl_math, text)

    # 2. Protect inline code `...`
    def repl_code(m: re.Match) -> str:
        inner = escape_html_text(m.group(1))
        cls = "pill" if allow_code_pill else "plain"
        return stash(f'<code class="{cls}">{inner}</code>')

    text = re.sub(r"`([^`]+)`", repl_code, text)

    # 3. Escape plain text HTML specials
    text = escape_html_text(text)

    # 4. Bold+italic ***...***, bold **...**, italic *...*
    text = re.sub(r"\*\*\*(.+?)\*\*\*", r"<strong><em>\1</em></strong>", text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<!\*)\*([^*]+?)\*(?!\*)", r"<em>\1</em>", text)

    # 5. Restore placeholders
    for idx, val in enumerate(placeholders):
        text = text.replace(f"\x00PH{idx}\x00", val)

    return text


def format_display_math(math_body: str) -> str:
    body = math_body.strip()
    return f'<div class="math-display">$$\n{escape_html_text(body)}\n$$</div>'


def is_table_sep(line: str) -> bool:
    s = line.strip()
    if not s.startswith("|"):
        return False
    cells = [c.strip() for c in s.strip("|").split("|")]
    return all(bool(re.match(r"^:?-{2,}:?$", c)) for c in cells if c != "")


def parse_table_row(line: str) -> List[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def convert_table(lines: List[str], in_box: bool = False) -> str:
    headers = parse_table_row(lines[0])
    rows = [parse_table_row(l) for l in lines[2:]]
    ncols = len(headers)

    cls = "academic-table in-box" if in_box else "academic-table"
    out = ['<div class="table-wrap">', f'<table class="{cls}">', "  <thead><tr>"]
    for h in headers:
        out.append(f"    <th>{convert_inline(h, allow_code_pill=False)}</th>")
    out.append("  </tr></thead>")
    out.append("  <tbody>")

    for row in rows:
        row = (row + [""] * ncols)[:ncols]
        out.append("  <tr>")
        for c in row:
            out.append(f"    <td>{convert_inline(c)}</td>")
        out.append("  </tr>")

    out.extend(["  </tbody>", "</table>", "</div>"])
    return "\n".join(out)


def convert_blocks(lines: List[str], in_box: bool = False) -> str:
    """Recursively convert Markdown lines into HTML blocks."""
    out: List[str] = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Blank line or horizontal rule
        if not stripped or re.match(r"^-{3,}$", stripped):
            i += 1
            continue

        # Explicit page break directive
        if (
            re.match(r'^<div\s+style=["\']page-break-before:\s*always;?["\']\s*>\s*</div>$', stripped, re.IGNORECASE)
            or re.match(r'^<!--\s*pagebreak\s*-->$', stripped, re.IGNORECASE)
        ):
            out.append('<div style="page-break-before: always; break-before: page;"></div>')
            i += 1
            continue

        # Display math block $$ ... $$
        if stripped.startswith("$$"):
            if stripped.endswith("$$") and len(stripped) > 4:
                out.append(format_display_math(stripped[2:-2]))
                i += 1
            else:
                math_lines = []
                rest = stripped[2:].strip()
                if rest:
                    math_lines.append(rest)
                i += 1
                while i < n and not lines[i].strip().endswith("$$"):
                    math_lines.append(lines[i])
                    i += 1
                if i < n:
                    end_part = lines[i].strip()[:-2].strip()
                    if end_part:
                        math_lines.append(end_part)
                    i += 1
                out.append(format_display_math("\n".join(math_lines)))
            continue

        # Section ### -> h2.section (or exercisebox if Latihan/Exercise/Soal)
        m_h3 = re.match(r"^###\s+(.+)$", stripped)
        if m_h3 and not in_box:
            raw_title = m_h3.group(1).strip()
            if re.search(r"\b(latihan|exercise|soal)\b", raw_title, re.IGNORECASE):
                i += 1
                ex_lines = []
                while i < n and not re.match(r"^###\s+", lines[i].strip()):
                    ex_lines.append(lines[i])
                    i += 1
                box_title = convert_inline(raw_title, allow_code_pill=False)
                inner_html = convert_blocks(ex_lines, in_box=True)
                out.append(
                    f'<div class="exercisebox">\n'
                    f'  <div class="exercisebox-title">{box_title}</div>\n'
                    f'  <div class="exercisebox-body">\n{inner_html}\n  </div>\n'
                    f'</div>'
                )
            else:
                clean_title = re.sub(r"^\d+\.\s*", "", raw_title)
                out.append(f'<h2 class="section">{convert_inline(clean_title, allow_code_pill=False)}</h2>')
                i += 1
            continue

        # Subsection #### -> h3.subsection
        m_h4 = re.match(r"^####\s+(.+)$", stripped)
        if m_h4:
            out.append(f'<h3 class="subsection">{convert_inline(m_h4.group(1).strip(), allow_code_pill=False)}</h3>')
            i += 1
            continue

        # Fallback for any other heading level
        m_h_other = re.match(r"^#{1,6}\s+(.+)$", stripped)
        if m_h_other:
            clean_title = re.sub(r"^\d+\.\s*", "", m_h_other.group(1).strip())
            if stripped.startswith("## ") and not in_box:
                out.append(f'<h2 class="section-unnumbered">{convert_inline(clean_title, allow_code_pill=False)}</h2>')
            else:
                out.append(f'<h3 class="subsection">{convert_inline(clean_title, allow_code_pill=False)}</h3>')
            i += 1
            continue

        # Blockquote > ... -> warmbox or notebox
        if stripped.startswith(">"):
            bq_lines = []
            while i < n and lines[i].strip().startswith(">"):
                content = re.sub(r"^>\s?", "", lines[i].strip())
                bq_lines.append(content)
                i += 1

            box_title = "Catatan"
            body_lines = bq_lines
            if bq_lines:
                m_bt = re.match(r"^\*\*(.+?)\*\*:?\s*$", bq_lines[0].strip())
                if m_bt:
                    box_title = m_bt.group(1).rstrip(":")
                    body_lines = bq_lines[1:]

            box_cls = "warmbox" if re.search(r"(padanan|peringatan|warning|perhatian)", box_title, re.I) else "notebox"
            title_html = convert_inline(box_title, allow_code_pill=False)
            inner_html = convert_blocks(body_lines, in_box=True)
            out.append(
                f'<div class="{box_cls}">\n'
                f'  <div class="box-title">{title_html}</div>\n'
                f'  {inner_html}\n'
                f'</div>'
            )
            continue

        # Markdown table
        if stripped.startswith("|") and (i + 1 < n) and is_table_sep(lines[i + 1]):
            tbl_lines = [lines[i], lines[i + 1]]
            i += 2
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            out.append(convert_table(tbl_lines, in_box=in_box))
            continue

        # Unordered or Ordered list
        m_ul = re.match(r"^[-*]\s+(.*)$", stripped)
        m_ol = re.match(r"^\d+\.\s+(.*)$", stripped)
        if m_ul or m_ol:
            tag = "ul" if m_ul else "ol"
            item_pat = re.compile(r"^[-*]\s+(.*)$") if m_ul else re.compile(r"^\d+\.\s+(.*)$")
            items: List[List[str]] = []

            while i < n:
                cur = lines[i]
                cur_s = cur.strip()
                m_it = item_pat.match(cur_s) if not cur.startswith("  ") else None
                if m_it:
                    items.append([m_it.group(1)])
                    i += 1
                elif cur_s == "":
                    j = i + 1
                    while j < n and lines[j].strip() == "":
                        j += 1
                    if j < n and (item_pat.match(lines[j].strip()) or lines[j].startswith("  ")):
                        if items:
                            items[-1].append("")
                        i += 1
                    else:
                        break
                elif cur.startswith("  ") or cur.startswith("\t"):
                    if items:
                        items[-1].append(cur.lstrip())
                    i += 1
                else:
                    break

            list_out = [f"<{tag}>"]
            for it_lines in items:
                it_html = convert_blocks(it_lines, in_box=in_box)
                list_out.append(f"  <li>{it_html}</li>")
            list_out.append(f"</{tag}>")
            out.append("\n".join(list_out))
            continue

        # Normal paragraph
        para_lines = []
        while i < n:
            cur_s = lines[i].strip()
            if (
                not cur_s
                or cur_s.startswith("#")
                or cur_s.startswith(">")
                or cur_s.startswith("$$")
                or re.match(r"^-{3,}$", cur_s)
                or re.match(r"^[-*]\s+", cur_s)
                or re.match(r"^\d+\.\s+", cur_s)
                or (cur_s.startswith("|") and i + 1 < n and is_table_sep(lines[i + 1]))
            ):
                break
            para_lines.append(cur_s)
            i += 1
        out.append(f"<p>{convert_inline(' '.join(para_lines))}</p>")

    return "\n\n".join(out)


def markdown_to_html(md_text: str) -> str:
    if not (KATEX_DIR / "katex.min.css").exists():
        raise FileNotFoundError(f"Aset KaTeX offline tidak ditemukan di: {KATEX_DIR}")

    lines = md_text.splitlines()
    title = "Catatan Akademik"
    subtitle = ""
    eyebrow = "Catatan Landasan Teori"
    eyebrow_plain = eyebrow
    metadata_lines: List[str] = []
    body_start = 0

    idx = 0
    while idx < len(lines):
        s = lines[idx].strip()
        if not s:
            idx += 1
            continue
        if s.startswith("# "):
            raw_h1 = s[2:].strip()
            if ":" in raw_h1:
                left, right = raw_h1.split(":", 1)
                eyebrow = f"{escape_html_text(left.strip())} &bull; Catatan Landasan Teori"
                eyebrow_plain = left.strip()
                title = right.strip()
            else:
                title = raw_h1
            idx += 1
        elif s.startswith("## "):
            subtitle = s[3:].strip()
            idx += 1
        elif re.match(r"^-{3,}$", s):
            idx += 1
            if not subtitle:
                j = idx
                while j < len(lines) and not lines[j].strip():
                    j += 1
                if j < len(lines) and lines[j].strip().startswith("## "):
                    subtitle = lines[j].strip()[3:].strip()
                    idx = j + 1
            body_start = idx
            break
        elif s.startswith("### "):
            body_start = idx
            break
        else:
            metadata_lines.append(s)
            idx += 1
    else:
        body_start = idx

    header_left = escape_css_string(title)
    if len(header_left) > 55:
        header_left = escape_css_string(eyebrow_plain)
    header_right = escape_css_string(subtitle.split(":")[0] if ":" in subtitle else subtitle)

    metadata_block = ""
    if metadata_lines:
        meta_html = convert_inline(" ".join(metadata_lines))
        metadata_block = f'<div class="metadata-box"><p>{meta_html}</p></div>'

    subtitle_html = (
        f'<div class="banner-subtitle">{convert_inline(subtitle, allow_code_pill=False)}</div>'
        if subtitle
        else ""
    )

    body_html = convert_blocks(lines[body_start:], in_box=False)

    doc = HTML_TEMPLATE
    doc = doc.replace("__PAGE_TITLE__", escape_html_text(title))
    doc = doc.replace("__KATEX_CSS__", (KATEX_DIR / "katex.min.css").as_uri())
    doc = doc.replace("__KATEX_JS__", (KATEX_DIR / "katex.min.js").as_uri())
    doc = doc.replace("__KATEX_AUTORENDER__", (KATEX_DIR / "auto-render.min.js").as_uri())
    doc = doc.replace("__HEADER_LEFT_CSS__", header_left)
    doc = doc.replace("__HEADER_RIGHT_CSS__", header_right)
    doc = doc.replace("__BANNER_EYEBROW__", eyebrow)
    doc = doc.replace("__BANNER_TITLE__", convert_inline(title, allow_code_pill=False))
    doc = doc.replace("__BANNER_SUBTITLE_HTML__", subtitle_html)
    doc = doc.replace("__METADATA_BLOCK__", metadata_block)
    doc = doc.replace("__CONTENT__", body_html)
    return doc


def find_browser() -> Optional[str]:
    candidates = [
        shutil.which("msedge"),
        shutil.which("chrome"),
        shutil.which("google-chrome"),
        shutil.which("chromium"),
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
        r"C:\Program Files\Google\Chrome\Application\chrome.exe",
        r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    for c in candidates:
        if c and Path(c).exists():
            return str(c)
    return None


def compile_html_to_pdf(html_content: str, output_pdf: Path, save_html: Optional[Path] = None) -> int:
    browser = find_browser()
    if not browser:
        print("[ERROR] Browser headless (Microsoft Edge / Google Chrome) tidak ditemukan.", file=sys.stderr)
        return 2

    if save_html:
        save_html.parent.mkdir(parents=True, exist_ok=True)
        save_html.write_text(html_content, encoding="utf-8")

    output_pdf.parent.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="md2pdf_") as tmpdir:
        tmp = Path(tmpdir)
        work_html = tmp / "document.html"
        built_pdf = tmp / "document.pdf"
        work_html.write_text(html_content, encoding="utf-8")

        cmd = [
            browser,
            "--headless",
            "--disable-gpu",
            "--no-sandbox",
            "--no-pdf-header-footer",
            "--allow-file-access-from-files",
            "--virtual-time-budget=10000",
            f"--print-to-pdf={built_pdf}",
            work_html.as_uri(),
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        if res.returncode != 0 or not built_pdf.exists():
            print(f"[ERROR] Gagal mencetak PDF via browser (exit code {res.returncode})", file=sys.stderr)
            if res.stderr:
                print(res.stderr, file=sys.stderr)
            return res.returncode or 1

        shutil.copy2(built_pdf, output_pdf)

        # Hitung halaman PDF secara deterministik dari tag /Type /Page
        pdf_bytes = output_pdf.read_bytes()
        page_count = len(re.findall(rb"/Type\s*/Page\b(?!s)", pdf_bytes))

        print(f"[OK] PDF deterministik (zero-install) selesai: {output_pdf}")
        print(f"     Browser       : {Path(browser).name}")
        print(f"     Halaman       : {page_count if page_count else '?'}")
        print(f"     Ukuran        : {output_pdf.stat().st_size:,} bytes")
        return 0


def main() -> None:
    parser = argparse.ArgumentParser(description="Konversi deterministik Markdown (.md) ke PDF akademik via HTML/KaTeX + Headless Browser.")
    parser.add_argument("input_md", type=Path, help="Path file Markdown (.md)")
    parser.add_argument("-o", "--output", type=Path, default=None, help="Path output PDF")
    parser.add_argument("--save-html", type=Path, default=None, help="Simpan juga file .html hasil generate")
    args = parser.parse_args()

    md_text = args.input_md.read_text(encoding="utf-8")
    html_content = markdown_to_html(md_text)
    out_pdf = args.output if args.output else args.input_md.with_suffix(".pdf")
    sys.exit(compile_html_to_pdf(html_content, out_pdf, save_html=args.save_html))


if __name__ == "__main__":
    main()
