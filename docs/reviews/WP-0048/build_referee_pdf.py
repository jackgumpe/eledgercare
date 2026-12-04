"""Portable mechanical formatter for the combined WP-0048 Referee Report PDF.

Adapted from the coordinator-supplied optional mechanical formatter
(``make_report.py``) to preserve every word of the four independent referee
Markdown reports (``final-verdict.md``, ``first-review.md``,
``revision-review.md``, and ``proof-return.md``) while typesetting clean
booktabs tables, page breaks between review rounds, a clickable outline, and
embedded fonts.

Usage:
    <typeset-python> build_referee_pdf.py [--out Referee-report.pdf]

Dependencies:
    pypandoc-binary 1.17 (Pandoc 3.9), typst 0.14.9 (compiler 0.14.2).
The generated standalone ``Referee-report.typ`` compiles directly with Typst
without Pandoc.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

import pypandoc
import typst


PARTS: list[tuple[str, str, str]] = [
    ("Part I — Final Verdict (Final Edition)", "final-verdict.md", "part-final"),
    ("Part II — Original First Referee Report (Frozen Round 1)", "first-review.md", "part-round1"),
    ("Part III — Interim Revision Re-Examination (Frozen Round 2)", "revision-review.md", "part-round2"),
    ("Part IV — Proof-Return Verification (Frozen Round 3)", "proof-return.md", "part-round3"),
]

TYPST_HEADER = r'''#set document(
  title: "WP-0048 Independent Mathematical Referee Report",
  author: "Gemini 4 Neon (eld-rd-reviewer), independent non-author AI referee",
  date: none,
)
#set page(
  paper: "us-letter",
  margin: (x: 0.9in, top: 0.9in, bottom: 0.85in),
  header: context {
    if counter(page).get().first() > 1 {
      set text(size: 8pt, fill: luma(105))
      grid(
        columns: (1fr, auto),
        align(left)[WP-0048 Independent Mathematical Referee Report],
        align(right)[Independent AI Review (eld-rd-reviewer)],
      )
      v(-6pt)
      line(length: 100%, stroke: 0.3pt + luma(190))
    }
  },
  footer: context {
    set text(size: 8.5pt, fill: luma(90))
    align(center)[#counter(page).display("1 / 1", both: true)]
  },
)
#set text(font: "Libertinus Serif", size: 9.8pt, lang: "en")
#set par(leading: 0.56em, justify: false)
#set heading(numbering: none)
#show raw.where(block: false): x => text(font: "DejaVu Sans Mono", size: 7.7pt, x.text)
#show raw.where(block: true): x => block(
  fill: luma(247),
  inset: 6pt,
  radius: 2pt,
  width: 100%,
  text(font: "DejaVu Sans Mono", size: 7.6pt, x.text),
)
#show heading.where(level: 1): x => block(above: 0.5em, below: 0.65em, sticky: true)[
  #text(size: 15.5pt, weight: "bold", x.body)
]
#show heading.where(level: 2): x => block(above: 1.05em, below: 0.45em, sticky: true)[
  #text(size: 12pt, weight: "bold", x.body)
]
#show heading.where(level: 3): x => block(above: 0.9em, below: 0.35em, sticky: true)[
  #text(size: 10.6pt, weight: "bold", x.body)
]
#show heading.where(level: 4): x => block(above: 0.75em, below: 0.25em, sticky: true)[
  #text(size: 9.9pt, weight: "bold", x.body)
]
#let horizontalrule = line(length: 100%, stroke: 0.35pt + luma(170))
#let partbanner(label_text) = {
  block(
    above: 0pt,
    below: 6pt,
    fill: luma(242),
    inset: (x: 8pt, y: 4.5pt),
    radius: 2pt,
    width: 100%,
    text(size: 8.5pt, weight: "bold", fill: luma(55), tracking: 0.04em)[#upper(label_text)],
  )
}
#let booktable(columns: auto, align: left, headers: (), rows: ()) = {
  set text(size: 8.4pt)
  set par(leading: 0.46em)
  block(above: 0.55em, below: 0.7em, breakable: true)[
    #table(
      columns: columns,
      align: align,
      inset: (x: 4.5pt, y: 4pt),
      stroke: (x, y) => (
        top: if y == 0 { 0.85pt + luma(40) } else if y == 1 { 0.5pt + luma(70) } else { 0.25pt + luma(215) },
        bottom: 0.25pt + luma(215),
        left: none,
        right: none,
      ),
      fill: (x, y) => if y == 0 { luma(246) } else { none },
      table.header(..headers.map(h => strong(h))),
      ..rows.flatten(),
    )
    #v(-4pt)
    #line(length: 100%, stroke: 0.85pt + luma(40))
  ]
}

#align(left)[
  #text(size: 8.5pt, weight: "bold", fill: luma(90), tracking: 0.05em)[ELEDGERCARE RESEARCH PACKET WP-0048 · INDEPENDENT AI MATHEMATICAL REVIEW]
  #v(3pt)
  #text(size: 18pt, weight: "bold")[Combined Independent Mathematical Referee Report]
  #v(2pt)
  #text(size: 10.5pt, style: "italic", fill: luma(60))[Final Verdict and Preserved Rounds 1–3 Record for Papers I and II]
  #v(6pt)
  #block(
    fill: luma(247),
    stroke: (left: 2pt + luma(70)),
    inset: (x: 9pt, y: 7pt),
    width: 100%,
  )[
    #set text(size: 8.8pt)
    #set par(leading: 0.48em)
    *Referee role & model*: Independent non-author AI referee (`eld-rd-reviewer`, branch `review/wp-0048-papers`), local conversation initialized with *Gemini 4 Neon (XHigh)* (`--model gemini-4-neon-xhigh`, `--effort xhigh` requested; observed initialization disclosed without hidden effort attestation). This is an *independent AI review*, not journal peer review or human endorsement. \
    *Final audited author edition*: Deliverable commit `4ee42f641b2c3cfbac24f5f4128614d8384e4480`, definitive author response `493c09911cefdc77e90ccd28dc574992b39a159b`, and author report WP-0048 / 001 at `639c602d5b1110f43d0824647a731224be287fe0`. \
    *Paper I Final Verdict*: *ACCEPT (Publication-ready)* — 27 pp., SHA-256 `ed4afb0c37484f02f9555dba13041c22b1ec9ac00b9f69237f29465b5313bf5b`. \
    *Paper II Final Verdict*: *ACCEPT (Publication-ready)* — 20 pp., SHA-256 `52c91fe6261a59fd40f34426e863a495e45becc64213213e945cafcd7c237556`. \
    *Preserved review rounds included in full*: Final Verdict (`final-verdict.md`), immutable Round 1 (`first-review.md`, `df6c34b1`), immutable Round 2 (`revision-review.md`, `f06222f3`), and immutable Round 3 (`proof-return.md`, `f83982f1`). Unbroken machine-copyable SHA-256 hashes remain in the companion Markdown records.
  ]
]

#v(4pt)
#outline(title: [Contents], depth: 2, indent: 1.2em)
#pagebreak()
'''


def run_pandoc(pandoc: str, data: bytes, *args: str) -> bytes:
    proc = subprocess.run(
        [pandoc, *args],
        input=data,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=True,
    )
    return proc.stdout


def wrap_long_raw(typst_src: str, chunk: int = 16) -> str:
    """Insert print-only zero-width break points inside long inline raw spans."""
    def _brk(match: re.Match[str]) -> str:
        val = match.group(1)
        wrapped = re.sub(
            r"[^ ]{20,}",
            lambda m: "\u200b".join(m.group(0)[i:i + chunk] for i in range(0, len(m.group(0)), chunk)),
            val,
        )
        return "`" + wrapped + "`"

    # Protect fenced code blocks ```...``` while wrapping inline raw spans
    parts = re.split(r"(```[\s\S]*?```)", typst_src)
    for idx in range(0, len(parts), 2):
        parts[idx] = re.sub(r"(?<!`)`([^`\n]+)`(?!`)", _brk, parts[idx])
    return "".join(parts)


def blocks_to_typst(pandoc: str, blocks: list[dict]) -> str:
    if not blocks:
        return ""
    doc = {"pandoc-api-version": [1, 23, 1], "meta": {}, "blocks": blocks}
    out = run_pandoc(
        pandoc,
        json.dumps(doc, ensure_ascii=False).encode("utf-8"),
        "-f", "json",
        "-t", "typst",
        "--wrap=none",
    ).decode("utf-8")
    return out.strip()


def extract_visible_text(node: object) -> str:
    """Recursively collect visible text from Pandoc JSON AST nodes."""
    if isinstance(node, list):
        return "".join(extract_visible_text(x) for x in node)
    if not isinstance(node, dict):
        return ""
    t = node.get("t")
    c = node.get("c")
    if t == "Str":
        return str(c)
    if t in ("Space", "SoftBreak", "LineBreak"):
        return " "
    if t == "Code":
        return str(c[1]) if isinstance(c, list) and len(c) > 1 else ""
    if t == "Math":
        return str(c[1]) if isinstance(c, list) and len(c) > 1 else ""
    if t == "CodeBlock":
        return str(c[1]) if isinstance(c, list) and len(c) > 1 else ""
    return extract_visible_text(c)


def render_table_typst(pandoc: str, tbl_block: dict) -> str:
    _, _caption, colspecs, thead, tbodies, _tfoot = tbl_block["c"]
    head_rows = thead[1]
    headers_blocks = [cell[4] for cell in head_rows[0][1]] if head_rows else []
    body_rows_blocks: list[list[list[dict]]] = []
    for seg in tbodies:
        for row in seg[2] + seg[3]:
            body_rows_blocks.append([cell[4] for cell in row[1]])

    ncols = len(headers_blocks) or (len(body_rows_blocks[0]) if body_rows_blocks else 1)

    # Measure true visible character widths per column, giving hash columns and prose columns balanced proportions.
    col_weights: list[float] = []
    for c in range(ncols):
        hdr_txt = extract_visible_text(headers_blocks[c]).strip() if c < len(headers_blocks) else ""
        cell_txts = [extract_visible_text(r[c]).strip() for r in body_rows_blocks if c < len(r)]
        max_len = max([len(hdr_txt)] + [len(x) for x in cell_txts]) if cell_txts else len(hdr_txt)
        p80 = sorted(len(x) for x in cell_txts)[int(0.8 * (len(cell_txts) - 1))] if cell_txts else len(hdr_txt)
        has_hash = any(re.search(r"[0-9a-f]{32,}", x) for x in cell_txts)
        is_tiny_num = all(len(x) <= 10 for x in cell_txts) and len(hdr_txt) <= 12
        if is_tiny_num and not has_hash:
            w = max(0.55, min(0.85, max_len / 14.0))
        elif has_hash:
            # Give SHA-256 columns enough room for clean 2-3 line wrapping (22-32 hex chars/line)
            w = 2.15
        else:
            w = max(0.95, min(3.4, (0.35 * len(hdr_txt) + 0.65 * p80) / 28.0))
        col_weights.append(round(w, 2))

    col_fr = ", ".join(f"{w}fr" for w in col_weights)

    align_map = {
        "AlignLeft": "left",
        "AlignRight": "right",
        "AlignCenter": "center",
        "AlignDefault": "left",
    }
    aligns = ", ".join(align_map.get(spec[0]["t"], "left") for spec in colspecs)

    headers_typ = [blocks_to_typst(pandoc, cb) for cb in headers_blocks]
    rows_typ = [[blocks_to_typst(pandoc, cb) for cb in row] for row in body_rows_blocks]

    def _hdr_box(s: str) -> str:
        return "[" + wrap_long_raw(s, chunk=16) + "]"

    def _cell_box(s: str, atomic: bool) -> str:
        body = wrap_long_raw(s, chunk=16)
        if atomic:
            return f"table.cell(breakable: false)[{body}]"
        return f"[{body}]"

    hdr_str = ", ".join(_hdr_box(h) for h in headers_typ)
    rendered_rows: list[str] = []
    for row in rows_typ:
        # Keep rows atomic unless a single cell is very long (> 450 chars)
        row_atomic = max((len(c) for c in row), default=0) < 450
        rendered_rows.append("(" + ", ".join(_cell_box(c, row_atomic) for c in row) + ",)")
    rows_str = ",\n    ".join(rendered_rows)
    return (
        f"#booktable(\n"
        f"  columns: ({col_fr}),\n"
        f"  align: ({aligns}),\n"
        f"  headers: ({hdr_str},),\n"
        f"  rows: (\n    {rows_str}\n  ),\n"
        f")"
    )


def convert_markdown_part(pandoc: str, md_text: str) -> str:
    # Normalize two TeX-to-Typst edge cases in memory only (immutable Markdown files on disk remain untouched):
    # 1. Remove TeX negative thin-space `\!` inside math (Pandoc translates `\!` to negative h-space overlapping `\left`).
    # 2. Convert literal Python byte string `$u = b""$` in frozen proof-return.md to inline code so `$` does not leak.
    md_clean = md_text.replace('$u = b""$', '`u = b""`').replace(r"\!", "")
    ast_bytes = run_pandoc(
        pandoc,
        md_clean.encode("utf-8"),
        "-f", "markdown+tex_math_dollars",
        "-t", "json",
    )
    ast = json.loads(ast_bytes.decode("utf-8"))
    api_ver = ast.get("pandoc-api-version", [1, 23, 1])

    out_chunks: list[str] = []
    pending: list[dict] = []

    def _flush() -> None:
        if not pending:
            return
        frag_doc = {"pandoc-api-version": api_ver, "meta": {}, "blocks": pending}
        frag = run_pandoc(
            pandoc,
            json.dumps(frag_doc, ensure_ascii=False).encode("utf-8"),
            "-f", "json",
            "-t", "typst",
            "--wrap=none",
        ).decode("utf-8").strip()
        if frag:
            out_chunks.append(wrap_long_raw(frag))
        pending.clear()

    for blk in ast["blocks"]:
        if blk["t"] == "Table":
            _flush()
            out_chunks.append(render_table_typst(pandoc, blk))
        else:
            pending.append(blk)
    _flush()
    return "\n\n".join(out_chunks)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build combined WP-0048 Referee Report PDF.")
    parser.add_argument(
        "--out",
        default="Referee-report.pdf",
        help="Output PDF filename (relative to this script's directory unless absolute).",
    )
    args = parser.parse_args()

    here = Path(__file__).resolve().parent
    out_pdf = Path(args.out)
    if not out_pdf.is_absolute():
        out_pdf = here / out_pdf
    out_typ = out_pdf.with_suffix(".typ")

    pandoc = pypandoc.get_pandoc_path()
    sections: list[str] = [TYPST_HEADER]

    for idx, (banner, fname, label) in enumerate(PARTS):
        src_path = here / fname
        if not src_path.is_file():
            raise FileNotFoundError(f"Missing required report part: {src_path}")
        if idx > 0:
            sections.append("#pagebreak()")
        sections.append(f'#partbanner("{banner}")')
        body = convert_markdown_part(pandoc, src_path.read_text(encoding="utf-8"))
        sections.append(body)

    full_typ = "\n\n".join(sections) + "\n"
    out_typ.write_text(full_typ, encoding="utf-8", newline="\n")

    _, warnings = typst.compile_with_warnings(
        str(out_typ),
        output=str(out_pdf),
        root=str(out_pdf.parent),
        ignore_system_fonts=True,
    )
    if warnings:
        for w in warnings:
            print(f"TYPST WARNING: {w}", file=sys.stderr)
        sys.exit(2)

    pdf_bytes = out_pdf.read_bytes()
    typ_bytes = out_typ.read_bytes()
    print(json.dumps({
        "pdf": out_pdf.name,
        "pdf_bytes": len(pdf_bytes),
        "pdf_sha256": hashlib.sha256(pdf_bytes).hexdigest(),
        "typ": out_typ.name,
        "typ_bytes": len(typ_bytes),
        "typ_sha256": hashlib.sha256(typ_bytes).hexdigest(),
        "warnings": 0,
    }, indent=2))


if __name__ == "__main__":
    main()
