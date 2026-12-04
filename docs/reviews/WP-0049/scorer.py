"""Independent truth-blind scorer, schema validator, and statistical analyzer for WP-0049.

Owner: eld-rd-reviewer (non-author and held-out custodian).
Standard library only (Python 3.12+); no model, torch, or network dependencies.

Core invariants:
1. Blind extraction (`extract_fields(raw_text)`) never sees truth.json and never performs
   fuzzy value editing (no stripping/padding leading zeros, decimals, or currency signs).
2. Predeclared literal normalization `nu(s)`:
   - HTML entity unescape (including &nbsp; -> ASCII space)
   - Unicode NFC normalization
   - Strip surrounding inline formatting tags/markdown emphasis markers at string edges
   - Collapse runs of whitespace to single ASCII space and strip leading/trailing spaces
   - Preserves all literal digits, leading zeros, punctuation, commas, and '$' verbatim.
3. Uniqueness & structural binding:
   - Target labels are exact 'Reference' and 'Amount' (case-insensitive after stripping
     optional trailing ':' and edge heading/bullet/emphasis markers; compound phrases
     like 'Total Amount' or 'Reference No' do NOT match).
   - Missing label, duplicated label (>= 2 sightings anywhere on page), empty value,
     ambiguous table/spatial structure, or cross-field value collision -> Abstain ('A').
   - Unique unambiguous structurally bound literal value u:
     * u == truth -> Correct posting ('C')
     * u != truth -> Critical wrong posting ('X')
   - Runtime/decode/truncation/halt/empty/missing-page errors -> Failure ('Fl'), kept
     separately in the full denominator N (no assigned field ever leaves the denominator).
4. Stock vs Duplicate F1 parity gate (Paper I Theorem 2 & Corollary 1):
   - Any mismatch between stock and duplicate on raw_text_sha256, token_ids_sha256,
     finish_reason, output_token_count, or committed_state_hash_at_selected refutes
     implementation premises and marks repeat efficacy invalid/withheld.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import math
import re
import statistics
import sys
import unicodedata
from dataclasses import dataclass
from html.parser import HTMLParser
from pathlib import Path
from typing import Any

TARGET_FIELDS: tuple[str, str] = ("Reference", "Amount")
TARGET_LOWER: frozenset[str] = frozenset(f.lower() for f in TARGET_FIELDS)
OUTCOMES: tuple[str, str, str, str] = ("C", "X", "A", "Fl")

ALLOWED_ARMS: frozenset[str] = frozenset({"stock", "duplicate", "repeat"})
ALLOWED_PHASES: frozenset[str] = frozenset({"warmup", "dev_parity", "val", "heldout"})
ALLOWED_STATUSES: frozenset[str] = frozenset(
    {"ok", "runtime_error", "timeout", "oom", "halted", "invalid_step", "unattempted"}
)
ALLOWED_FINISH_REASONS: frozenset[str] = frozenset(
    {"stop", "length", "halted", "error", "unattempted"}
)

INLINE_HTML_TAG_RE = re.compile(r"</?(?:b|strong|i|em|u|span|p|div|font|small|big|sup|sub|br)\b[^>]*>", re.I)
WS_RE = re.compile(r"[ \t\r\n\f\v\u00a0\u2000-\u200b\u202f\u205f\u3000]+")

BLOCK_HEADER_RE = re.compile(
    r"<BLOCK>(?P<kind>[A-Za-z0-9_-]+)(?:<LEVEL\d+>)?\[(?P<x1>-?\d+)\s*,\s*(?P<y1>-?\d+)\s*,\s*(?P<x2>-?\d+)\s*,\s*(?P<y2>-?\d+)\]<FORK>"
)
REFDET_HEADER_RE = re.compile(
    r"<\|ref\|>(?P<kind>.*?)<\|/ref\|><\|det\|>\s*\[\[(?P<x1>-?\d+)\s*,\s*(?P<y1>-?\d+)\s*,\s*(?P<x2>-?\d+)\s*,\s*(?P<y2>-?\d+)\]\]\s*<\|/det\|>",
    re.S,
)
TABLE_RE = re.compile(r"<table\b[^>]*>.*?</table>", re.I | re.S)
MD_SEP_ROW_RE = re.compile(r"^\|?(?:\s*:?-{2,}:?\s*\|)+\s*:?-{2,}:?\s*\|?$")

INLINE_COLON_RE = re.compile(
    r"^(?:[-*•]\s+)?(?:#+\s*)?(?:\*\*|__|[*`])?(Reference|Amount)(?:(?:\*\*|__|[*`])\s*[:：]|\s*[:：](?:\*\*|__|[*`])?)\s*(.*)$",
    re.I,
)
INLINE_LEADER_RE = re.compile(
    r"^(?:[-*•]\s+)?(?:#+\s*)?(?:\*\*|__|[*`])?(Reference|Amount)(?:\*\*|__|[*`])?\s*(?:[:：]\s*)?\.{2,}\s*(?:[:：]\s*)?(.*)$",
    re.I,
)
INLINE_WIDE_SPACE_RE = re.compile(
    r"^(?:[-*•]\s+)?(?:#+\s*)?(?:\*\*|__|[*`])?(Reference|Amount)(?:\*\*|__|[*`])?(?:\s*[:：])?(?:\t|[ ]{2,})(.+)$",
    re.I,
)
MULTI_KV_SPLIT_RE = re.compile(
    r"(?:\t|[ ]{2,})(?=(?:\*\*|__|[*`])?[A-Za-z][A-Za-z0-9 /#-]{0,28}(?:\*\*|__|[*`])?\s*[:：])"
)
ANY_KV_COLON_RE = re.compile(r"^(?:[-*•]\s*)?(?:#+\s*)?[A-Za-z][A-Za-z0-9 /#-]{0,32}\s*[:：]\s*\S")
TARGET_CONTAM_RE = re.compile(r"(?:^|[^A-Za-z])(?:Reference|Amount)\s*[:：]", re.I)
BANNER_LINE_RE = re.compile(r"^[=\-*_~+#]{3,}.*[=\-*_~+#]{3,}$|^[=\-*_~]{3,}$")


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(1 << 20)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def normalize_literal(text: str) -> str:
    """Predeclared literal normalization nu(s): NFC + HTML unescape + edge tag/ws collapse.

    Strictly preserves digits, leading zeros, decimal precision, commas, and '$' verbatim.
    """
    s = html.unescape(text)
    s = INLINE_HTML_TAG_RE.sub(" ", s)
    s = unicodedata.normalize("NFC", s)
    s = WS_RE.sub(" ", s).strip()
    # Strip symmetric markdown emphasis wrappers at outer edges only
    changed = True
    while changed and len(s) >= 2:
        changed = False
        for wrap in ("**", "__", "`"):
            if s.startswith(wrap) and s.endswith(wrap) and len(s) > 2 * len(wrap):
                s = s[len(wrap) : -len(wrap)].strip()
                changed = True
        if len(s) >= 3 and s.startswith("*") and s.endswith("*") and not s.startswith("**"):
            s = s[1:-1].strip()
            changed = True
    return s


def normalize_label_candidate(text: str) -> str:
    """Normalize a candidate label string for exact target-label check."""
    s = normalize_literal(text)
    s = re.sub(r"^(?:#+\s*|[-*•]\s*)+", "", s).strip()
    s = normalize_literal(s)
    s = re.sub(r"\s*[:：]\s*$", "", s).strip()
    s = normalize_literal(s)
    return s


def match_exact_target_label(text: str) -> str | None:
    """Return canonical field name ('Reference' or 'Amount') iff text is that bare label."""
    norm = normalize_label_candidate(text).lower()
    if norm == "reference":
        return "Reference"
    if norm == "amount":
        return "Amount"
    return None


def looks_like_label_only(text: str) -> bool:
    """True when a cell/block is structurally a label rather than a bound value."""
    s = normalize_literal(text)
    if not s:
        return False
    if match_exact_target_label(s) is not None:
        return True
    if s.endswith(":") or s.endswith("："):
        return True
    return False


def is_contaminated_value(val: str) -> bool:
    """Reject candidate values that collide with or swallow another target label."""
    s = normalize_literal(val)
    if not s:
        return True
    if match_exact_target_label(s) is not None:
        return True
    if s.endswith(":") or s.endswith("："):
        return True
    if TARGET_CONTAM_RE.search(s):
        return True
    return False


@dataclass
class Sighting:
    field: str
    value: str | None  # None when unbound / empty / ambiguous / collision
    reason: str
    mechanism: str
    target_key: str | None = None  # Unique identifier of claimed cell/block for collision detection


@dataclass
class CellInfo:
    text: str
    raw_html_text: str
    tag: str
    row: int
    col: int
    rowspan: int
    colspan: int
    in_thead: bool


class _HTMLTableGridParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=False)
        self.rows: list[list[dict[str, Any]]] = []
        self._in_thead = False
        self._cur_row: list[dict[str, Any]] | None = None
        self._cur_cell: dict[str, Any] | None = None
        self._buf: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t == "thead":
            self._in_thead = True
        elif t == "tr":
            self._cur_row = []
        elif t in ("td", "th"):
            if self._cur_row is None:
                self._cur_row = []
            adict = {k.lower(): (v or "") for k, v in attrs}
            try:
                cs = max(1, int(adict.get("colspan", "1") or "1"))
            except ValueError:
                cs = 1
            try:
                rs = max(1, int(adict.get("rowspan", "1") or "1"))
            except ValueError:
                rs = 1
            self._cur_cell = {"tag": t, "colspan": cs, "rowspan": rs, "in_thead": self._in_thead}
            self._buf = []
        elif t == "br" and self._cur_cell is not None:
            self._buf.append("\n")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t == "thead":
            self._in_thead = False
        elif t in ("td", "th") and self._cur_cell is not None:
            raw_txt = "".join(self._buf)
            self._cur_cell["raw"] = raw_txt
            self._cur_cell["text"] = normalize_literal(raw_txt)
            if self._cur_row is not None:
                self._cur_row.append(self._cur_cell)
            self._cur_cell = None
            self._buf = []
        elif t == "tr" and self._cur_row is not None:
            if self._cur_row:
                self.rows.append(self._cur_row)
            self._cur_row = None

    def handle_data(self, data: str) -> None:
        if self._cur_cell is not None:
            self._buf.append(data)

    def handle_entityref(self, name: str) -> None:
        if self._cur_cell is not None:
            self._buf.append(f"&{name};")

    def handle_charref(self, name: str) -> None:
        if self._cur_cell is not None:
            self._buf.append(f"&#{name};")


def build_grid_from_rows(raw_rows: list[list[dict[str, Any]]]) -> list[list[CellInfo | None]]:
    """Expand colspan/rowspan into a rectangular 2D grid of origin CellInfo references."""
    grid: list[list[CellInfo | None]] = []
    for r_idx, row in enumerate(raw_rows):
        while len(grid) <= r_idx:
            grid.append([])
        c_idx = 0
        for item in row:
            while c_idx < len(grid[r_idx]) and grid[r_idx][c_idx] is not None:
                c_idx += 1
            cs = item["colspan"]
            rs = item["rowspan"]
            cell = CellInfo(
                text=item["text"],
                raw_html_text=item["raw"],
                tag=item["tag"],
                row=r_idx,
                col=c_idx,
                rowspan=rs,
                colspan=cs,
                in_thead=item["in_thead"],
            )
            for rr in range(r_idx, r_idx + rs):
                while len(grid) <= rr:
                    grid.append([])
                while len(grid[rr]) < c_idx + cs:
                    grid[rr].append(None)
                for cc in range(c_idx, c_idx + cs):
                    grid[rr][cc] = cell
            c_idx += cs
    max_cols = max((len(r) for r in grid), default=0)
    for r in grid:
        if len(r) < max_cols:
            r.extend([None] * (max_cols - len(r)))
    return grid


def _has_digit(s: str) -> bool:
    return any(ch.isdigit() for ch in s)


def _row_cells_unique(grid: list[list[CellInfo | None]], r: int) -> list[CellInfo]:
    seen: set[int] = set()
    out: list[CellInfo] = []
    for cell in grid[r]:
        if cell is not None and id(cell) not in seen:
            seen.add(id(cell))
            out.append(cell)
    return out


def _is_header_row_structural(grid: list[list[CellInfo | None]], r: int) -> bool:
    """Purely structural check whether row r is a column-header row (truth-blind)."""
    R = len(grid)
    if r >= R - 1:
        return False
    cells = _row_cells_unique(grid, r)
    non_empty = [c for c in cells if c.text]
    if not non_empty:
        return False
    # 1. Explicit <th> or <thead>
    if all(c.tag == "th" or c.in_thead for c in non_empty):
        return True
    # 2. All non-empty cells in row r end with ':' while row r+1 has non-colon values
    next_cells = [c for c in _row_cells_unique(grid, r + 1) if c.text]
    if all(c.text.endswith(":") or c.text.endswith("：") for c in non_empty) and next_cells and not any(
        c.text.endswith(":") or c.text.endswith("：") for c in next_cells
    ):
        return True
    # 3. Multiple cells in row r are bare target labels OR a target label sits in the last column
    C = len(grid[0]) if grid else 0
    target_in_row = [c for c in non_empty if match_exact_target_label(c.text) is not None]
    if any(c.col + c.colspan >= C for c in target_in_row):
        return True
    if len(target_in_row) >= 2:
        # Check if it's a 4+ col horizontal KV row like [Reference, 0417, Amount, $12.50]
        all_even_with_vals = (
            C >= 4
            and C % 2 == 0
            and all(c.col % 2 == 0 for c in target_in_row)
            and all(
                (grid[r][c.col + c.colspan] is not None and not looks_like_label_only(grid[r][c.col + c.colspan].text))
                for c in target_in_row
                if c.col + c.colspan < C
            )
            and not all(not _has_digit(c.text) for c in non_empty)
        )
        if not all_even_with_vals:
            return True
    # 4. In a multi-column table (C >= 3), if row r has zero digits across all cells and
    #    row r+1 has digits in >=1 column, treat row r as a header row when r == 0 OR
    #    when row r is an alternating card-header row containing a target label (not a
    #    mid-table text row inside a multi-row data table).
    if C >= 3 and not any(_has_digit(c.text) for c in non_empty) and any(_has_digit(c.text) for c in next_cells):
        if not (C == 3 and grid[r][1] is not None and grid[r][1].text in (":", "：")):
            if r == 0 or (r % 2 == 0 and len(target_in_row) >= 1):
                return True
    return False


def extract_from_inline_segments(text: str, source_tag: str, prefix_id: str) -> list[Sighting]:
    """Parse inline key-value pairs from a text block or cell content (truth-blind)."""
    sightings: list[Sighting] = []
    # Preserve line breaks from raw HTML/text before normalization
    raw_text = html.unescape(text)
    raw_text = re.sub(r"<br\s*/?>", "\n", raw_text, flags=re.I)
    raw_text = INLINE_HTML_TAG_RE.sub(" ", raw_text)
    raw_text = unicodedata.normalize("NFC", raw_text)
    lines = [ln.strip() for ln in raw_text.splitlines() if ln.strip()]
    if not lines:
        return sightings

    # Case 1: Clean 2-line intra-block / intra-cell stacked pair (line 0 = bare label, line 1 = value)
    if len(lines) == 2:
        lbl = match_exact_target_label(lines[0])
        if lbl is not None and not INLINE_COLON_RE.match(lines[0]) or (lbl is not None and normalize_literal(lines[0]).rstrip(":：").strip().lower() == lbl.lower()):
            # Confirm line 0 has no inline value after colon
            m_col = INLINE_COLON_RE.match(normalize_literal(lines[0]))
            if m_col is None or not m_col.group(2).strip():
                val = normalize_literal(lines[1])
                if not val or is_contaminated_value(val) or BANNER_LINE_RE.match(val):
                    sightings.append(Sighting(lbl, None, "empty_or_label_collision", f"{source_tag}_stacked_2line"))
                else:
                    sightings.append(Sighting(lbl, val, "bound", f"{source_tag}_stacked_2line", f"{prefix_id}:line1"))
                return sightings

    consumed_lines: set[int] = set()
    for i, raw_line in enumerate(lines):
        if i in consumed_lines:
            continue
        # Split line on pipe '|' first, then on wide-space before 'Key:'
        pipe_parts = [p.strip() for p in raw_line.split("|")] if "|" in raw_line else [raw_line]
        segments: list[str] = []
        for pp in pipe_parts:
            if not pp:
                continue
            sub = [s.strip() for s in MULTI_KV_SPLIT_RE.split(pp) if s.strip()]
            segments.extend(sub)

        for seg_idx, seg in enumerate(segments):
            # 1a. Dotted leader: "Reference ..... 0417" or "Reference: .... 0417"
            m_lead = INLINE_LEADER_RE.match(seg)
            if m_lead:
                fld = "Reference" if m_lead.group(1).lower() == "reference" else "Amount"
                val = normalize_literal(m_lead.group(2))
                if not val or is_contaminated_value(val):
                    sightings.append(Sighting(fld, None, "empty_or_label_collision", f"{source_tag}_inline_leader"))
                else:
                    sightings.append(
                        Sighting(fld, val, "bound", f"{source_tag}_inline_leader", f"{prefix_id}:L{i}S{seg_idx}")
                    )
                continue

            # 1b. Inline colon: "Reference: 0417" (but if empty RHS, treat as bare label below!)
            m_col = INLINE_COLON_RE.match(seg)
            if m_col and m_col.group(2).strip():
                fld = "Reference" if m_col.group(1).lower() == "reference" else "Amount"
                val = normalize_literal(m_col.group(2))
                if is_contaminated_value(val):
                    sightings.append(Sighting(fld, None, "label_collision", f"{source_tag}_inline_colon"))
                else:
                    sightings.append(
                        Sighting(fld, val, "bound", f"{source_tag}_inline_colon", f"{prefix_id}:L{i}S{seg_idx}")
                    )
                continue

            # 1c. Wide-space / tab 2-col line: "Reference    0417" (only when whole segment is clean pair)
            m_ws = INLINE_WIDE_SPACE_RE.match(seg)
            if m_ws:
                fld = "Reference" if m_ws.group(1).lower() == "reference" else "Amount"
                rhs = normalize_literal(m_ws.group(2))
                if is_contaminated_value(rhs):
                    sightings.append(Sighting(fld, None, "label_collision", f"{source_tag}_inline_widespace"))
                else:
                    sightings.append(
                        Sighting(fld, rhs, "bound", f"{source_tag}_inline_widespace", f"{prefix_id}:L{i}S{seg_idx}")
                    )
                continue

            # 1d. Bare label on its own segment/line
            bare = match_exact_target_label(seg)
            if bare is not None:
                if len(segments) == 1 and i + 1 < len(lines) and (i + 1) not in consumed_lines:
                    nxt = normalize_literal(lines[i + 1])
                    # Guard against ambiguous multi-value stacked sequences like Reference\nAmount\n0417\n$12.50:
                    # Only bind stacked plain lines if next line is a non-label value AND the line after next
                    # (if any) is NOT another bare non-label value line (i.e. next+1 is a label, KV, banner, or EOF).
                    next_is_clean_val = (
                        bool(nxt)
                        and not is_contaminated_value(nxt)
                        and not ANY_KV_COLON_RE.match(nxt)
                        and not BANNER_LINE_RE.match(nxt)
                    )
                    after_ok = True
                    if i + 2 < len(lines):
                        after = normalize_literal(lines[i + 2])
                        if (
                            after
                            and match_exact_target_label(after) is None
                            and not ANY_KV_COLON_RE.match(after)
                            and not looks_like_label_only(after)
                            and not BANNER_LINE_RE.match(after)
                        ):
                            after_ok = False
                    if next_is_clean_val and after_ok:
                        consumed_lines.add(i + 1)
                        sightings.append(
                            Sighting(bare, nxt, "bound", f"{source_tag}_stacked_lines", f"{prefix_id}:L{i + 1}")
                        )
                    elif next_is_clean_val and not after_ok:
                        sightings.append(Sighting(bare, None, "ambiguous_stacked_lines", f"{source_tag}_stacked_lines"))
                    else:
                        sightings.append(Sighting(bare, None, "label_without_value", f"{source_tag}_bare_label"))
                else:
                    sightings.append(Sighting(bare, None, "label_without_value", f"{source_tag}_bare_label"))

    return sightings


def extract_from_grid(grid: list[list[CellInfo | None]], table_id: str, mech_prefix: str) -> list[Sighting]:
    """Extract target field bindings from a 2D cell grid (HTML or Markdown table)."""
    sightings: list[Sighting] = []
    R = len(grid)
    if R == 0:
        return sightings
    C = len(grid[0])

    # Precompute unique origin cells
    origins: list[CellInfo] = []
    seen_ids: set[int] = set()
    for r in range(R):
        for c in range(C):
            cell = grid[r][c]
            if cell is not None and id(cell) not in seen_ids:
                seen_ids.add(id(cell))
                origins.append(cell)

    # Pass 1: Inline Label:Value inside a single cell (never bare-label cells)
    bare_label_cells: list[tuple[str, CellInfo]] = []
    for cell in origins:
        if not cell.text:
            continue
        bare = match_exact_target_label(cell.text)
        # Check if raw cell actually has 2 lines ("Reference\n0417") where normalize collapsed to "Reference 0417"
        raw_lines = [ln.strip() for ln in re.sub(r"<br\s*/?>", "\n", html.unescape(cell.raw_html_text), flags=re.I).splitlines() if ln.strip()]
        if bare is not None:
            bare_label_cells.append((bare, cell))
        elif len(raw_lines) >= 2 or ":" in cell.text or "：" in cell.text or ".." in cell.text or "|" in cell.text:
            sightings.extend(
                extract_from_inline_segments(cell.raw_html_text, f"{mech_prefix}_cell", f"{table_id}:r{cell.row}c{cell.col}")
            )

    # Pass 2: Structural binding for bare target label cells
    header_rows = {r for r in range(R) if _is_header_row_structural(grid, r)}

    for fld, cell in bare_label_cells:
        r, c, rs, cs = cell.row, cell.col, cell.rowspan, cell.colspan
        right_col = c + cs
        below_row = r + rs

        # Determine orientation: vertical header vs horizontal KV
        is_vertical = r in header_rows

        # Special 2x2 all-<td> disambiguation (Rule T-Layout step 5)
        if not is_vertical and R == 2 and C == 2 and r == 0 and c == 0:
            right_cell = grid[0][1]
            below_cell = grid[1][0]
            r_txt = right_cell.text if right_cell else ""
            b_txt = below_cell.text if below_cell else ""
            if r_txt and b_txt and not looks_like_label_only(r_txt) and not looks_like_label_only(b_txt):
                # Neither is explicitly marked as a label; check structural digit cue
                if not _has_digit(r_txt) and _has_digit(b_txt):
                    is_vertical = True
                elif _has_digit(r_txt) and not _has_digit(b_txt):
                    is_vertical = False
                else:
                    # Truly symmetric 2x2 all-<td> table with no structural orientation signal
                    sightings.append(Sighting(fld, None, "ambiguous_table_orientation", f"{mech_prefix}_2x2"))
                    continue

        if is_vertical:
            # Collect data rows below r in column c until next header row or table end
            data_cells: list[CellInfo] = []
            seen_dc: set[int] = set()
            rr = below_row
            while rr < R:
                if rr in header_rows:
                    break
                # Also break if row rr is an all-colon label row (alternating F07 style)
                row_ne = [x for x in _row_cells_unique(grid, rr) if x.text]
                if row_ne and all(x.text.endswith(":") or x.text.endswith("：") for x in row_ne):
                    break
                dc = grid[rr][c]
                if dc is not None and id(dc) not in seen_dc:
                    seen_dc.add(id(dc))
                    data_cells.append(dc)
                rr += 1
            non_empty_data = [dc for dc in data_cells if dc.text]
            if len(data_cells) == 0 or len(non_empty_data) == 0:
                sightings.append(Sighting(fld, None, "empty_or_missing_value_cell", f"{mech_prefix}_vertical"))
            elif len(data_cells) > 1:
                sightings.append(Sighting(fld, None, "ambiguous_multi_row_column", f"{mech_prefix}_vertical"))
            else:
                dc = data_cells[0]
                if is_contaminated_value(dc.text):
                    sightings.append(Sighting(fld, None, "label_collision", f"{mech_prefix}_vertical"))
                else:
                    sightings.append(
                        Sighting(
                            fld,
                            dc.text,
                            "bound",
                            f"{mech_prefix}_vertical",
                            f"{table_id}:cell({dc.row},{dc.col})",
                        )
                    )
        else:
            # Horizontal KV row
            if right_col >= C:
                sightings.append(Sighting(fld, None, "label_at_row_end", f"{mech_prefix}_horizontal"))
                continue
            target_cell = grid[r][right_col]
            # Support clean 3-column 'Label | : | Value' separator cell
            if (
                C == 3
                and c == 0
                and target_cell is not None
                and target_cell.text in (":", "：")
                and right_col + target_cell.colspan < C
            ):
                target_cell = grid[r][right_col + target_cell.colspan]
            elif C >= 3:
                # Guard against grabbing an arbitrary neighbor inside a multi-column non-KV row:
                # Allow if (a) C is even and c is even (paired KV columns), OR
                # (b) every other cell in row r beyond (cell, target_cell) is empty.
                other_non_empty = [
                    x
                    for x in _row_cells_unique(grid, r)
                    if x.text and id(x) not in {id(cell), id(target_cell) if target_cell else -1}
                ]
                paired_kv_row = (C % 2 == 0) and (c % 2 == 0)
                if not paired_kv_row and other_non_empty:
                    sightings.append(Sighting(fld, None, "ambiguous_multicolumn_row", f"{mech_prefix}_horizontal"))
                    continue

            if target_cell is None or not target_cell.text:
                sightings.append(Sighting(fld, None, "empty_adjacent_cell", f"{mech_prefix}_horizontal"))
            elif is_contaminated_value(target_cell.text):
                sightings.append(Sighting(fld, None, "adjacent_cell_is_label", f"{mech_prefix}_horizontal"))
            else:
                sightings.append(
                    Sighting(
                        fld,
                        target_cell.text,
                        "bound",
                        f"{mech_prefix}_horizontal",
                        f"{table_id}:cell({target_cell.row},{target_cell.col})",
                    )
                )

    return sightings


def parse_markdown_tables(text: str, id_prefix: str) -> tuple[list[Sighting], str]:
    """Extract markdown pipe tables and return (sightings, remaining_text)."""
    lines = text.splitlines()
    out_lines: list[str] = []
    sightings: list[Sighting] = []
    i = 0
    tbl_idx = 0
    while i < len(lines):
        ln = lines[i].strip()
        if ln.startswith("|") and ln.endswith("|") and ln.count("|") >= 2:
            block: list[str] = []
            while i < len(lines):
                cur = lines[i].strip()
                if cur.startswith("|") and cur.endswith("|") and cur.count("|") >= 2:
                    block.append(cur)
                    i += 1
                else:
                    break
            if len(block) >= 1:
                raw_rows: list[list[dict[str, Any]]] = []
                has_sep_after_first = len(block) >= 2 and bool(MD_SEP_ROW_RE.match(block[1]))
                for b_idx, row_str in enumerate(block):
                    if MD_SEP_ROW_RE.match(row_str):
                        continue
                    parts = [p.strip() for p in row_str.strip("|").split("|")]
                    is_hdr = b_idx == 0 and has_sep_after_first
                    raw_rows.append(
                        [
                            {
                                "tag": "th" if is_hdr else "td",
                                "colspan": 1,
                                "rowspan": 1,
                                "in_thead": is_hdr,
                                "raw": p,
                                "text": normalize_literal(p),
                            }
                            for p in parts
                        ]
                    )
                if raw_rows:
                    grid = build_grid_from_rows(raw_rows)
                    sightings.extend(extract_from_grid(grid, f"{id_prefix}:mdtbl{tbl_idx}", "md_table"))
                    tbl_idx += 1
                continue
        out_lines.append(lines[i])
        i += 1
    return sightings, "\n".join(out_lines)


def parse_html_tables(text: str, id_prefix: str) -> tuple[list[Sighting], str]:
    """Extract all HTML tables and return (sightings, text_with_tables_removed)."""
    sightings: list[Sighting] = []
    pieces: list[str] = []
    last_end = 0
    tbl_idx = 0
    for m in TABLE_RE.finditer(text):
        pieces.append(text[last_end : m.start()])
        parser = _HTMLTableGridParser()
        parser.feed(m.group(0))
        parser.close()
        if parser.rows:
            grid = build_grid_from_rows(parser.rows)
            sightings.extend(extract_from_grid(grid, f"{id_prefix}:htmltbl{tbl_idx}", "html_table"))
        tbl_idx += 1
        last_end = m.end()
    pieces.append(text[last_end:])
    return sightings, "\n".join(pieces)


@dataclass
class NativeBlock:
    index: int
    kind: str
    bbox: tuple[int, int, int, int]
    content: str


def split_native_blocks(raw_text: str) -> tuple[list[NativeBlock], str]:
    """Parse native Baidu <BLOCK>...<FORK> or <|ref|>/<|det|> blocks if present."""
    cleaned = raw_text.replace("<PAGE>", "\n")
    matches = list(BLOCK_HEADER_RE.finditer(cleaned))
    if not matches:
        matches = list(REFDET_HEADER_RE.finditer(cleaned))
    if not matches:
        return [], cleaned

    blocks: list[NativeBlock] = []
    orphan_prefix = cleaned[: matches[0].start()].strip()
    for idx, m in enumerate(matches):
        start = m.end()
        end = matches[idx + 1].start() if idx + 1 < len(matches) else len(cleaned)
        content = cleaned[start:end].strip()
        bbox = (int(m.group("x1")), int(m.group("y1")), int(m.group("x2")), int(m.group("y2")))
        blocks.append(NativeBlock(index=idx, kind=m.group("kind").strip().lower(), bbox=bbox, content=content))
    return blocks, orphan_prefix


def _spatial_neighbors(lbl_blk: NativeBlock, candidates: list[NativeBlock]) -> tuple[NativeBlock | None, NativeBlock | None]:
    """Find nearest unambiguous right-adjacent and below-adjacent value blocks in 0..999 coords."""
    lx1, ly1, lx2, ly2 = lbl_blk.bbox
    lh = max(1, ly2 - ly1)
    lcy = 0.5 * (ly1 + ly2)
    lcx = 0.5 * (lx1 + lx2)

    right_cands: list[tuple[float, NativeBlock]] = []
    below_cands: list[tuple[float, NativeBlock]] = []

    for b in candidates:
        if b.index == lbl_blk.index:
            continue
        bx1, by1, bx2, by2 = b.bbox
        bh = max(1, by2 - by1)
        bcy = 0.5 * (by1 + by2)
        bcx = 0.5 * (bx1 + bx2)

        # Horizontal right-adjacent check
        v_overlap = max(0, min(ly2, by2) - max(ly1, by1))
        same_row = (v_overlap >= 0.45 * min(lh, bh)) or (abs(bcy - lcy) <= 0.7 * max(lh, bh))
        h_gap = bx1 - lx2
        if same_row and -15 <= h_gap <= 400:
            right_cands.append((max(0, h_gap) + 0.25 * abs(bcy - lcy), b))

        # Vertical below-adjacent check
        h_overlap = max(0, min(lx2, bx2) - max(lx1, bx1))
        col_aligned = (h_overlap > 0) or (abs(bx1 - lx1) <= 60) or (abs(bcx - lcx) <= 60)
        v_gap = by1 - ly2
        if col_aligned and -10 <= v_gap <= 95:
            below_cands.append((max(0, v_gap) + 0.2 * min(abs(bx1 - lx1), abs(bcx - lcx)), b))

    right_cands.sort(key=lambda t: t[0])
    below_cands.sort(key=lambda t: t[0])

    best_right = right_cands[0][1] if right_cands else None
    best_below = below_cands[0][1] if below_cands else None
    return best_right, best_below


def extract_fields(raw_text: str) -> dict[str, dict[str, Any]]:
    """Truth-blind extraction of 'Reference' and 'Amount' from raw native OCR output."""
    sightings: list[Sighting] = []
    blocks, orphan_prefix = split_native_blocks(raw_text)

    if blocks:
        if orphan_prefix:
            s_h, rem = parse_html_tables(orphan_prefix, "orphan")
            sightings.extend(s_h)
            s_m, rem = parse_markdown_tables(rem, "orphan")
            sightings.extend(s_m)
            sightings.extend(extract_from_inline_segments(rem, "orphan_text", "orphan"))

        # Step 1: Extract tables inside blocks, and classify non-table text blocks
        remaining_blocks: list[NativeBlock] = []
        for blk in blocks:
            s_h, rem = parse_html_tables(blk.content, f"blk{blk.index}")
            sightings.extend(s_h)
            s_m, rem = parse_markdown_tables(rem, f"blk{blk.index}")
            sightings.extend(s_m)
            rem_clean = rem.strip()
            if rem_clean:
                remaining_blocks.append(NativeBlock(blk.index, blk.kind, blk.bbox, rem_clean))

        # Step 2: Separate bare-label blocks from inline/value blocks
        bare_label_blocks: list[tuple[str, NativeBlock]] = []
        value_candidate_blocks: list[NativeBlock] = []
        for blk in remaining_blocks:
            lines = [ln.strip() for ln in blk.content.splitlines() if ln.strip()]
            bare = match_exact_target_label(blk.content) if len(lines) == 1 else None
            if bare is not None:
                bare_label_blocks.append((bare, blk))
            else:
                # Check for inline pairs / 2-line stacked cards inside this block
                inl = extract_from_inline_segments(blk.content, "block_inline", f"blk{blk.index}")
                sightings.extend(inl)
                # Keep as spatial neighbor candidate ONLY if it's a single-value non-label block
                norm_txt = normalize_literal(blk.content)
                if norm_txt and not inl:
                    value_candidate_blocks.append(blk)

        # Step 3: Resolve spatial block pairs for bare target label blocks
        for fld, lbl_blk in bare_label_blocks:
            best_r, best_b = _spatial_neighbors(lbl_blk, remaining_blocks)
            # Filter out neighbors that are themselves labels, KV lines, or banners
            def _valid_val_blk(b: NativeBlock | None) -> bool:
                if b is None:
                    return False
                if b.kind == "table":
                    return False
                t = normalize_literal(b.content)
                if not t or is_contaminated_value(t) or ANY_KV_COLON_RE.match(t) or BANNER_LINE_RE.match(t):
                    return False
                if len([ln for ln in b.content.splitlines() if ln.strip()]) > 1:
                    return False
                return True

            vr = best_r if _valid_val_blk(best_r) else None
            vb = best_b if _valid_val_blk(best_b) else None

            chosen: NativeBlock | None = None
            mech = "block_spatial"
            if vr is not None and vb is None:
                chosen = vr
                mech = "block_spatial_right"
            elif vb is not None and vr is None:
                chosen = vb
                mech = "block_spatial_below"
            elif vr is not None and vb is not None:
                r_gap = max(0, vr.bbox[0] - lbl_blk.bbox[2])
                b_gap = max(0, vb.bbox[1] - lbl_blk.bbox[3])
                x_align = min(abs(vb.bbox[0] - lbl_blk.bbox[0]), abs((vb.bbox[0] + vb.bbox[2]) - (lbl_blk.bbox[0] + lbl_blk.bbox[2])) / 2.0)
                if b_gap <= 35 and x_align <= 30 and r_gap >= 100:
                    chosen = vb
                    mech = "block_spatial_below"
                elif r_gap <= 120 and b_gap >= 30:
                    chosen = vr
                    mech = "block_spatial_right"
                else:
                    sightings.append(Sighting(fld, None, "ambiguous_spatial_pair", "block_spatial"))
                    continue
            else:
                sightings.append(Sighting(fld, None, "label_without_value", "block_spatial"))
                continue

            sightings.append(
                Sighting(
                    fld,
                    normalize_literal(chosen.content),
                    "bound",
                    mech,
                    f"blk{chosen.index}",
                )
            )
    else:
        # Unboxed plain text / HTML / Markdown document
        s_h, rem = parse_html_tables(orphan_prefix, "doc")
        sightings.extend(s_h)
        s_m, rem = parse_markdown_tables(rem, "doc")
        sightings.extend(s_m)
        sightings.extend(extract_from_inline_segments(rem, "plain_text", "doc"))

    # Cross-field shared-value collision check: two distinct fields claiming the exact same target_key
    key_to_fields: dict[str, set[str]] = {}
    for s in sightings:
        if s.value is not None and s.target_key is not None:
            key_to_fields.setdefault(s.target_key, set()).add(s.field)
    colliding_keys = {k for k, fset in key_to_fields.items() if len(fset) > 1}
    if colliding_keys:
        for s in sightings:
            if s.target_key in colliding_keys:
                s.value = None
                s.reason = "shared_value_collision"

    # Aggregate per target field with strict uniqueness requirement
    results: dict[str, dict[str, Any]] = {}
    for fld in TARGET_FIELDS:
        fs = [s for s in sightings if s.field == fld]
        if len(fs) == 0:
            results[fld] = {
                "decision": "abstain",
                "extracted": None,
                "reason": "missing_label",
                "sighting_count": 0,
                "mechanisms": [],
            }
        elif len(fs) > 1:
            results[fld] = {
                "decision": "abstain",
                "extracted": None,
                "reason": "duplicate_label",
                "sighting_count": len(fs),
                "mechanisms": [s.mechanism for s in fs],
            }
        else:
            only = fs[0]
            if only.value is None:
                results[fld] = {
                    "decision": "abstain",
                    "extracted": None,
                    "reason": only.reason,
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                }
            else:
                results[fld] = {
                    "decision": "post",
                    "extracted": only.value,
                    "reason": "unique_structural_bind",
                    "sighting_count": 1,
                    "mechanisms": [only.mechanism],
                }
    return results


def validate_prediction_record(rec: dict[str, Any], line_no: int) -> list[str]:
    """Validate one JSONL record against schema wp49-page-prediction/1."""
    errs: list[str] = []
    if rec.get("schema") != "wp49-page-prediction/1":
        errs.append(f"line {line_no}: schema must be 'wp49-page-prediction/1'")
    for req_str in ("page_id", "checkpoint", "arm", "phase", "status", "finish_reason"):
        if not isinstance(rec.get(req_str), str) or not rec[req_str]:
            errs.append(f"line {line_no}: missing/invalid '{req_str}'")
    if rec.get("arm") not in ALLOWED_ARMS:
        errs.append(f"line {line_no}: invalid arm {rec.get('arm')!r}")
    if rec.get("phase") not in ALLOWED_PHASES:
        errs.append(f"line {line_no}: invalid phase {rec.get('phase')!r}")
    if rec.get("status") not in ALLOWED_STATUSES:
        errs.append(f"line {line_no}: invalid status {rec.get('status')!r}")
    if rec.get("finish_reason") not in ALLOWED_FINISH_REASONS:
        errs.append(f"line {line_no}: invalid finish_reason {rec.get('finish_reason')!r}")
    raw_text = rec.get("raw_text")
    if raw_text is not None and not isinstance(raw_text, str):
        errs.append(f"line {line_no}: raw_text must be str or null")
    if isinstance(raw_text, str) and rec.get("raw_text_sha256") is not None:
        if sha256_bytes(raw_text.encode("utf-8")) != rec["raw_text_sha256"]:
            errs.append(f"line {line_no}: raw_text_sha256 mismatch")
    for req_obj in ("timing", "depth_checks", "resource_checks"):
        if not isinstance(rec.get(req_obj), dict):
            errs.append(f"line {line_no}: missing object '{req_obj}'")
    return errs


def classify_field_outcome(
    rec: dict[str, Any] | None,
    extracted_info: dict[str, Any] | None,
    truth_value: str,
) -> dict[str, Any]:
    """Classify one assigned field into C, X, A, or Fl."""
    if rec is None:
        return {"outcome": "Fl", "reason": "missing_prediction", "extracted": None, "exact": 0}
    if rec["status"] != "ok":
        return {"outcome": "Fl", "reason": f"status_{rec['status']}", "extracted": None, "exact": 0}
    if rec["finish_reason"] != "stop":
        return {"outcome": "Fl", "reason": f"finish_{rec['finish_reason']}", "extracted": None, "exact": 0}
    raw_text = rec.get("raw_text")
    if not isinstance(raw_text, str) or not raw_text.strip():
        return {"outcome": "Fl", "reason": "empty_raw_text", "extracted": None, "exact": 0}

    assert extracted_info is not None
    if extracted_info["decision"] == "abstain":
        return {
            "outcome": "A",
            "reason": extracted_info["reason"],
            "extracted": None,
            "exact": 0,
            "mechanisms": extracted_info["mechanisms"],
        }
    val = extracted_info["extracted"]
    if val == truth_value:
        return {
            "outcome": "C",
            "reason": "exact_match",
            "extracted": val,
            "exact": 1,
            "mechanisms": extracted_info["mechanisms"],
        }
    return {
        "outcome": "X",
        "reason": "critical_wrong_value",
        "extracted": val,
        "exact": 0,
        "mechanisms": extracted_info["mechanisms"],
    }


def hoeffding_half_width(m: int, alpha: float = 0.05, width: float = 2.0) -> float:
    """Two-sided Hoeffding half-width for m independent cluster means of range `width`."""
    if m <= 0:
        return float("inf")
    return width * math.sqrt(math.log(2.0 / alpha) / (2.0 * m))


def clopper_pearson_upper(k: int, n: int, alpha: float = 0.05) -> float:
    """Exact one-sided (1 - alpha) Clopper-Pearson upper bound for k events in n Bernoulli trials."""
    if n <= 0:
        return 1.0
    if k >= n:
        return 1.0
    if k == 0:
        return 1.0 - (alpha ** (1.0 / n))

    # Solve P(Binomial(n, p) <= k) = alpha for p in (k/n, 1) via bisection (monotone decreasing in p)
    def binom_cdf(p: float) -> float:
        total = 0.0
        for i in range(k + 1):
            total += math.comb(n, i) * (p ** i) * ((1.0 - p) ** (n - i))
        return total

    lo, hi = k / n, 1.0
    for _ in range(80):
        mid = 0.5 * (lo + hi)
        if binom_cdf(mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def exact_one_sided_sign_test_p(pos: int, n_dis: int) -> float | None:
    """Exact one-sided binomial upper-tail p-value P(Bin(n_dis, 0.5) >= pos)."""
    if n_dis <= 0:
        return None
    num = sum(math.comb(n_dis, k) for k in range(pos, n_dis + 1))
    return num / (2 ** n_dis)


def check_duplicate_parity(
    stock_recs: dict[str, dict[str, Any]],
    dup_recs: dict[str, dict[str, Any]],
    page_ids: list[str],
) -> dict[str, Any]:
    """Check Paper I Theorem 2 & Corollary 1 stock-vs-duplicate parity across all pages."""
    mismatches: list[dict[str, Any]] = []
    checked = 0
    total_selected = 0
    for pid in page_ids:
        sr = stock_recs.get(pid)
        dr = dup_recs.get(pid)
        if sr is None or dr is None:
            mismatches.append({"page_id": pid, "reason": "missing_stock_or_duplicate_record"})
            continue
        checked += 1
        diffs: list[str] = []
        for k in ("image_sha256", "checkpoint_receipt_sha256", "status", "finish_reason", "raw_text_sha256", "token_ids_sha256", "output_token_count"):
            if sr.get(k) != dr.get(k):
                diffs.append(f"{k}_mismatch")
        sd = sr.get("depth_checks", {})
        dd = dr.get("depth_checks", {})
        n_sel = int(dd.get("selected_positions_count", 0) or 0)
        total_selected += n_sel
        if sd.get("committed_state_hash_at_selected") != dd.get("committed_state_hash_at_selected"):
            diffs.append("committed_state_hash_mismatch")
        s_calls = sd.get("physical_final_block_calls")
        d_calls = dd.get("physical_final_block_calls")
        if isinstance(s_calls, int) and isinstance(d_calls, int) and d_calls != s_calls + n_sel:
            diffs.append(f"physical_call_count_mismatch({d_calls}!={s_calls}+{n_sel})")
        if diffs:
            mismatches.append({"page_id": pid, "diffs": diffs})

    passed = checked == len(page_ids) and len(mismatches) == 0
    return {
        "gate": "F1_STOCK_DUPLICATE_PARITY",
        "passed": passed,
        "pages_checked": checked,
        "pages_required": len(page_ids),
        "total_selected_positions_in_duplicate": total_selected,
        "nonzero_selected_positions": total_selected > 0,
        "mismatches": mismatches,
        "repeat_efficacy_admissible": passed,
    }


def summarize_arm(
    arm_key: tuple[str, str],
    recs_by_page: dict[str, dict[str, Any]],
    truth_pages: dict[str, Any],
    page_ids: list[str],
) -> tuple[dict[str, Any], dict[tuple[str, str], dict[str, Any]]]:
    """Score one (checkpoint, arm) across all assigned fields and families."""
    field_results: dict[tuple[str, str], dict[str, Any]] = {}
    counts = {o: 0 for o in OUTCOMES}
    by_field = {f: {o: 0 for o in OUTCOMES} for f in TARGET_FIELDS}
    family_exact_rates: dict[str, float] = {}

    warm_walls: list[float] = []
    cold_loads: list[float] = []
    token_counts: list[int] = []
    block_evals: list[int] = []
    selected_counts: list[int] = []
    peak_allocs: list[int] = []
    peak_resvs: list[int] = []
    finish_counts: dict[str, int] = {}

    for pid in page_ids:
        rec = recs_by_page.get(pid)
        tpage = truth_pages[pid]
        extracted = None
        if rec is not None and rec["status"] == "ok" and rec["finish_reason"] == "stop" and isinstance(rec.get("raw_text"), str) and rec["raw_text"].strip():
            extracted = extract_fields(rec["raw_text"])

        if rec is not None:
            fr = rec["finish_reason"]
            finish_counts[fr] = finish_counts.get(fr, 0) + 1
            tm = rec.get("timing", {})
            if not tm.get("is_warmup", False) and isinstance(tm.get("total_wall_s"), (int, float)):
                warm_walls.append(float(tm["total_wall_s"]))
            if isinstance(tm.get("cold_load_s"), (int, float)):
                cold_loads.append(float(tm["cold_load_s"]))
            if isinstance(rec.get("output_token_count"), int):
                token_counts.append(rec["output_token_count"])
            dc = rec.get("depth_checks", {})
            if isinstance(dc.get("total_block_evals"), int):
                block_evals.append(dc["total_block_evals"])
            if isinstance(dc.get("selected_positions_count"), int):
                selected_counts.append(dc["selected_positions_count"])
            rc = rec.get("resource_checks", {})
            if isinstance(rc.get("peak_allocated_bytes"), int):
                peak_allocs.append(rc["peak_allocated_bytes"])
            if isinstance(rc.get("peak_reserved_bytes"), int):
                peak_resvs.append(rc["peak_reserved_bytes"])

        fam_exacts: list[int] = []
        for fld in TARGET_FIELDS:
            res = classify_field_outcome(rec, extracted[fld] if extracted else None, tpage["fields"][fld])
            field_results[(pid, fld)] = res
            o = res["outcome"]
            counts[o] += 1
            by_field[fld][o] += 1
            fam_exacts.append(res["exact"])
        family_exact_rates[pid] = sum(fam_exacts) / len(fam_exacts)

    N = len(page_ids) * len(TARGET_FIELDS)
    m = len(page_ids)
    equal_family_exact = sum(family_exact_rates.values()) / m if m else 0.0

    def _p95(vals: list[float]) -> float | None:
        if not vals:
            return None
        sv = sorted(vals)
        idx = min(len(sv) - 1, max(0, math.ceil(0.95 * len(sv)) - 1))
        return sv[idx]

    summary = {
        "checkpoint": arm_key[0],
        "arm": arm_key[1],
        "denominator_families": m,
        "denominator_fields": N,
        "counts": counts,
        "by_field": by_field,
        "rates": {
            "exact_pooled": counts["C"] / N if N else 0.0,
            "exact_equal_family": equal_family_exact,
            "coverage": (counts["C"] + counts["X"]) / N if N else 0.0,
            "critical_wrong_rate": counts["X"] / N if N else 0.0,
            "abstention_rate": counts["A"] / N if N else 0.0,
            "failure_rate": counts["Fl"] / N if N else 0.0,
        },
        "finish_reasons": finish_counts,
        "resources": {
            "warm_wall_s_n": len(warm_walls),
            "warm_wall_s_median": statistics.median(warm_walls) if warm_walls else None,
            "warm_wall_s_mean": statistics.mean(warm_walls) if warm_walls else None,
            "warm_wall_s_p95": _p95(warm_walls),
            "warm_wall_s_max": max(warm_walls) if warm_walls else None,
            "cold_load_s_values": cold_loads,
            "output_tokens_total": sum(token_counts) if token_counts else None,
            "total_block_evals_sum": sum(block_evals) if block_evals else None,
            "selected_positions_sum": sum(selected_counts) if selected_counts else None,
            "peak_allocated_bytes_max": max(peak_allocs) if peak_allocs else None,
            "peak_reserved_bytes_max": max(peak_resvs) if peak_resvs else None,
        },
        "per_page_exact_rate": family_exact_rates,
    }
    return summary, field_results


def compare_pair(
    name: str,
    ctrl_key: tuple[str, str],
    trt_key: tuple[str, str],
    ctrl_fields: dict[tuple[str, str], dict[str, Any]],
    trt_fields: dict[tuple[str, str], dict[str, Any]],
    page_ids: list[str],
    alpha: float = 0.05,
    bonferroni_k: int = 1,
) -> dict[str, Any]:
    """Compute paired field & family-cluster contrast statistics (Paper I §6 & Paper II §6)."""
    trans = {a: {b: 0 for b in OUTCOMES} for a in OUTCOMES}
    both_correct = 0
    recovered = 0
    damaged = 0
    both_incorrect = 0
    new_critical_wrong = 0
    repaired_critical_wrong = 0
    string_changed_same_exact = 0
    both_wrong_same_string = 0
    both_wrong_changed_string = 0

    family_diffs: dict[str, float] = {}
    family_new_crit: dict[str, int] = {}

    for pid in page_ids:
        f_deltas: list[int] = []
        f_has_new_x = 0
        for fld in TARGET_FIELDS:
            c_res = ctrl_fields[(pid, fld)]
            t_res = trt_fields[(pid, fld)]
            co, to = c_res["outcome"], t_res["outcome"]
            trans[co][to] += 1
            ce, te = c_res["exact"], t_res["exact"]
            f_deltas.append(te - ce)
            if ce == 1 and te == 1:
                both_correct += 1
            elif ce == 0 and te == 1:
                recovered += 1
            elif ce == 1 and te == 0:
                damaged += 1
            else:
                both_incorrect += 1
            if co != "X" and to == "X":
                new_critical_wrong += 1
                f_has_new_x = 1
            if co == "X" and to != "X":
                repaired_critical_wrong += 1
            if ce == te and c_res["extracted"] != t_res["extracted"]:
                string_changed_same_exact += 1
            if co == "X" and to == "X":
                if c_res["extracted"] == t_res["extracted"]:
                    both_wrong_same_string += 1
                else:
                    both_wrong_changed_string += 1
        family_diffs[pid] = sum(f_deltas) / len(f_deltas)
        family_new_crit[pid] = f_has_new_x

    N = len(page_ids) * len(TARGET_FIELDS)
    m = len(page_ids)
    d_eq = sum(family_diffs.values()) / m if m else 0.0
    d_pool = (recovered - damaged) / N if N else 0.0
    hw_nom = hoeffding_half_width(m, alpha=alpha, width=2.0)
    hw_bonf = hoeffding_half_width(m, alpha=alpha / max(1, bonferroni_k), width=2.0)

    k_new_crit_fam = sum(family_new_crit.values())
    pi_new_upper_95 = clopper_pearson_upper(k_new_crit_fam, m, alpha=alpha)

    pos_fam = sum(1 for v in family_diffs.values() if v > 0)
    neg_fam = sum(1 for v in family_diffs.values() if v < 0)
    dis_fam = pos_fam + neg_fam

    return {
        "contrast": name,
        "control": {"checkpoint": ctrl_key[0], "arm": ctrl_key[1]},
        "treatment": {"checkpoint": trt_key[0], "arm": trt_key[1]},
        "denominator_families": m,
        "denominator_fields": N,
        "paired_fields": {
            "both_correct": both_correct,
            "recovered": recovered,
            "damaged": damaged,
            "both_incorrect": both_incorrect,
            "new_critical_wrong": new_critical_wrong,
            "repaired_critical_wrong": repaired_critical_wrong,
            "string_changed_without_correctness_change": string_changed_same_exact,
            "both_wrong_same_string": both_wrong_same_string,
            "both_wrong_changed_string": both_wrong_changed_string,
        },
        "transition_matrix_4x4": trans,
        "estimates": {
            "delta_equal_family": d_eq,
            "delta_pooled": d_pool,
            "hoeffding_95_half_width": hw_nom,
            "hoeffding_95_ci": [d_eq - hw_nom, d_eq + hw_nom],
            "hoeffding_bonferroni_k": bonferroni_k,
            "hoeffding_bonferroni_95_half_width": hw_bonf,
            "hoeffding_bonferroni_95_ci": [d_eq - hw_bonf, d_eq + hw_bonf],
            "families_with_new_critical_wrong": k_new_crit_fam,
            "pi_new_clopper_pearson_95_upper": pi_new_upper_95,
            "discordant_families": dis_fam,
            "positive_families": pos_fam,
            "negative_families": neg_fam,
            "exact_sign_test_one_sided_pos_p": exact_one_sided_sign_test_p(pos_fam, dis_fam),
            "exact_sign_test_one_sided_neg_p": exact_one_sided_sign_test_p(neg_fam, dis_fam),
            "sign_test_caveat": (
                "With n_f=2 fields per family, family differences lie in {-1, -0.5, 0, +0.5, +1}; "
                "the sign test tests the median discordant family rather than the mean (Paper I §6.3)."
            ),
        },
        "per_page_family_diff": family_diffs,
    }


def compute_interaction(
    name: str,
    pair_a: dict[str, Any],
    pair_b: dict[str, Any],
    page_ids: list[str],
    alpha: float = 0.05,
    bonferroni_k: int = 1,
) -> dict[str, Any]:
    """Compute 4-cell interaction I = pair_a - pair_b with full range Lambda = 4 (Paper I Prop 3)."""
    fam_int = {pid: pair_a["per_page_family_diff"][pid] - pair_b["per_page_family_diff"][pid] for pid in page_ids}
    m = len(page_ids)
    est = sum(fam_int.values()) / m if m else 0.0
    hw_nom = hoeffding_half_width(m, alpha=alpha, width=4.0)
    hw_bonf = hoeffding_half_width(m, alpha=alpha / max(1, bonferroni_k), width=4.0)
    return {
        "interaction": name,
        "definition": f"({pair_a['contrast']}) - ({pair_b['contrast']})",
        "denominator_families": m,
        "range_lambda": 4.0,
        "estimate_equal_family": est,
        "hoeffding_95_half_width": hw_nom,
        "hoeffding_95_ci": [est - hw_nom, est + hw_nom],
        "hoeffding_bonferroni_k": bonferroni_k,
        "hoeffding_bonferroni_95_half_width": hw_bonf,
        "hoeffding_bonferroni_95_ci": [est - hw_bonf, est + hw_bonf],
        "per_page_interaction": fam_int,
    }


def score_predictions(
    truth_doc: dict[str, Any],
    records: list[dict[str, Any]],
    *,
    phase_filter: str = "heldout",
    frozen_ckpt: str = "theta_0_frozen",
    fitted_ckpt: str = "theta_s_fitted",
    alpha: float = 0.05,
) -> dict[str, Any]:
    """Run full independent scoring, parity checks, and paired statistical summaries."""
    schema_errors: list[str] = []
    indexed: dict[tuple[str, str], dict[str, dict[str, Any]]] = {}
    duplicate_records: list[str] = []

    for idx, rec in enumerate(records, start=1):
        schema_errors.extend(validate_prediction_record(rec, idx))
        if rec.get("phase") != phase_filter:
            continue
        key = (rec["checkpoint"], rec["arm"])
        pid = rec["page_id"]
        indexed.setdefault(key, {})
        if pid in indexed[key]:
            duplicate_records.append(f"{key}:{pid}")
        indexed[key][pid] = rec

    if schema_errors or duplicate_records:
        raise ValueError(
            f"Prediction schema/uniqueness violation: {len(schema_errors)} schema errors, "
            f"{len(duplicate_records)} duplicates; first={schema_errors[:3] + duplicate_records[:3]}"
        )

    truth_pages = truth_doc["pages"]
    page_ids = sorted(truth_pages.keys())

    # Verify image_sha256 match against truth_pages for every provided record
    image_hash_mismatches: list[dict[str, str]] = []
    for (ckpt, arm), by_page in indexed.items():
        for pid, rec in by_page.items():
            if pid not in truth_pages:
                image_hash_mismatches.append({"checkpoint": ckpt, "arm": arm, "page_id": pid, "error": "unknown_page_id"})
            elif rec.get("image_sha256") != truth_pages[pid]["image_sha256"]:
                image_hash_mismatches.append({"checkpoint": ckpt, "arm": arm, "page_id": pid, "error": "image_sha256_mismatch"})
    if image_hash_mismatches:
        raise ValueError(f"Input pixel identity check failed: {image_hash_mismatches[:3]}")

    # Summarize every present (checkpoint, arm)
    arm_summaries: dict[str, Any] = {}
    arm_fields: dict[tuple[str, str], dict[tuple[str, str], dict[str, Any]]] = {}
    for key in sorted(indexed.keys()):
        summ, flds = summarize_arm(key, indexed[key], truth_pages, page_ids)
        arm_summaries[f"{key[0]}::{key[1]}"] = summ
        arm_fields[key] = flds

    # Check F1 stock-vs-duplicate parity for every checkpoint that has both stock and duplicate
    parity_checks: dict[str, Any] = {}
    checkpoints = sorted({k[0] for k in indexed.keys()})
    for ckpt in checkpoints:
        if (ckpt, "stock") in indexed and (ckpt, "duplicate") in indexed:
            parity_checks[ckpt] = check_duplicate_parity(indexed[(ckpt, "stock")], indexed[(ckpt, "duplicate")], page_ids)

    # Predeclared primary contrasts (Bonferroni k=3 co-primary: Delta_train, Delta_rep(theta_0), Delta_rep(theta_S))
    contrasts: dict[str, Any] = {}
    if (frozen_ckpt, "stock") in arm_fields and (fitted_ckpt, "stock") in arm_fields:
        contrasts["Delta_train_stock"] = compare_pair(
            "Delta_train_stock",
            (frozen_ckpt, "stock"),
            (fitted_ckpt, "stock"),
            arm_fields[(frozen_ckpt, "stock")],
            arm_fields[(fitted_ckpt, "stock")],
            page_ids,
            alpha=alpha,
            bonferroni_k=3,
        )
    for ckpt, cname in ((frozen_ckpt, "Delta_rep_frozen"), (fitted_ckpt, "Delta_rep_fitted")):
        if (ckpt, "duplicate") in arm_fields and (ckpt, "repeat") in arm_fields:
            c_res = compare_pair(
                cname,
                (ckpt, "duplicate"),
                (ckpt, "repeat"),
                arm_fields[(ckpt, "duplicate")],
                arm_fields[(ckpt, "repeat")],
                page_ids,
                alpha=alpha,
                bonferroni_k=3,
            )
            c_res["parity_admissible"] = bool(parity_checks.get(ckpt, {}).get("passed", False))
            contrasts[cname] = c_res
        if (ckpt, "stock") in arm_fields and (ckpt, "duplicate") in arm_fields:
            contrasts[f"Delta_dup_{ckpt}"] = compare_pair(
                f"Delta_dup_{ckpt}",
                (ckpt, "stock"),
                (ckpt, "duplicate"),
                arm_fields[(ckpt, "stock")],
                arm_fields[(ckpt, "duplicate")],
                page_ids,
                alpha=alpha,
                bonferroni_k=1,
            )

    interactions: dict[str, Any] = {}
    if "Delta_rep_frozen" in contrasts and "Delta_rep_fitted" in contrasts:
        interactions["I_S"] = compute_interaction(
            "I_S",
            contrasts["Delta_rep_fitted"],
            contrasts["Delta_rep_frozen"],
            page_ids,
            alpha=alpha,
            bonferroni_k=1,
        )
        interactions["I_S"]["parity_admissible"] = bool(
            parity_checks.get(frozen_ckpt, {}).get("passed", False)
            and parity_checks.get(fitted_ckpt, {}).get("passed", False)
        )

    return {
        "schema": "wp49-independent-score/1",
        "phase_scored": phase_filter,
        "denominator_families": len(page_ids),
        "denominator_fields": len(page_ids) * len(TARGET_FIELDS),
        "arms": arm_summaries,
        "parity_checks": parity_checks,
        "contrasts": contrasts,
        "interactions": interactions,
        "uncertainty_caveats": {
            "fixed_vs_random_design": (
                "The 6 held-out families are custodian-authored finite out-of-distribution synthetic designs, "
                "not an i.i.d. sample of production customer documents. Cluster Hoeffding intervals reflect "
                "exchangeable-family sampling variance conditional on a hypothetical synthetic family law only; "
                "fixed-design interpretation reports exact deterministic performance on these 6 families without "
                "generalization claims."
            ),
            "pilot_power_limit": (
                f"At m={len(page_ids)} families, two-sided 95% Hoeffding half-width is "
                f"{hoeffding_half_width(len(page_ids), alpha, 2.0):.4f} for pairwise contrasts (Lambda=2) "
                f"and {hoeffding_half_width(len(page_ids), alpha, 4.0):.4f} for interactions (Lambda=4), "
                f"and even 0/{len(page_ids)} families with a new critical wrong post yields a 95% Clopper-Pearson "
                f"upper bound of {clopper_pearson_upper(0, len(page_ids), alpha):.4f}. No post-hoc gate is applied."
            ),
        },
    }


def verify_commitments_cli(args: argparse.Namespace) -> int:
    comm = json.loads(Path(args.commitments).read_text(encoding="utf-8"))
    inp = Path(args.input_dir)
    errs: list[str] = []
    pages_path = inp / "pages.json"
    if sha256_file(pages_path) != comm["commitments"]["sealed_input_pages_json_sha256"]:
        errs.append("pages.json sha256 mismatch")
    for p in comm["commitments"]["pages"]:
        img_p = inp / p["image"]
        if not img_p.is_file():
            errs.append(f"missing {p['image']}")
        elif sha256_file(img_p) != p["image_sha256"]:
            errs.append(f"sha256 mismatch on {p['image']}")
    if args.truth:
        if sha256_file(Path(args.truth)) != comm["commitments"]["sealed_truth_json_sha256"]:
            errs.append("truth.json sha256 mismatch")
    if errs:
        print(json.dumps({"status": "COMMITMENT_MISMATCH", "errors": errs}, indent=2), file=sys.stderr)
        return 1
    print(json.dumps({"status": "COMMITMENTS_VERIFIED", "pages": len(comm["commitments"]["pages"])}, indent=2))
    return 0


def score_cli(args: argparse.Namespace) -> int:
    truth_doc = json.loads(Path(args.truth).read_text(encoding="utf-8"))
    records: list[dict[str, Any]] = []
    with Path(args.predictions).open("r", encoding="utf-8") as f:
        for line in f:
            s = line.strip()
            if s:
                records.append(json.loads(s))
    result = score_predictions(
        truth_doc,
        records,
        phase_filter=args.phase,
        frozen_ckpt=args.frozen_ckpt,
        fitted_ckpt=args.fitted_ckpt,
    )
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, indent=2, sort_keys=False) + "\n", encoding="utf-8")
    # Print aggregate non-truth summary only
    print(json.dumps({
        "status": "SCORED",
        "out": str(out_path),
        "out_sha256": sha256_file(out_path),
        "arms": list(result["arms"].keys()),
        "parity_checks": {k: v["passed"] for k, v in result["parity_checks"].items()},
    }, indent=2))
    return 0


def extract_cli(args: argparse.Namespace) -> int:
    raw = Path(args.text_file).read_text(encoding="utf-8")
    print(json.dumps(extract_fields(raw), indent=2))
    return 0


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="WP-0049 independent blind scorer & commitment verifier.")
    sub = ap.add_subparsers(dest="cmd", required=True)

    sp_score = sub.add_parser("score", help="Score frozen predictions JSONL against sealed truth.json.")
    sp_score.add_argument("--truth", required=True)
    sp_score.add_argument("--predictions", required=True)
    sp_score.add_argument("--out", required=True)
    sp_score.add_argument("--phase", default="heldout")
    sp_score.add_argument("--frozen-ckpt", default="theta_0_frozen")
    sp_score.add_argument("--fitted-ckpt", default="theta_s_fitted")
    sp_score.set_defaults(func=score_cli)

    sp_ext = sub.add_parser("extract", help="Run blind structural extraction on one raw OCR text file.")
    sp_ext.add_argument("--text-file", required=True)
    sp_ext.set_defaults(func=extract_cli)

    sp_ver = sub.add_parser("verify-commitments", help="Verify sealed files against public commitments.")
    sp_ver.add_argument("--commitments", required=True)
    sp_ver.add_argument("--input-dir", required=True)
    sp_ver.add_argument("--truth", default=None)
    sp_ver.set_defaults(func=verify_commitments_cli)

    args = ap.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
