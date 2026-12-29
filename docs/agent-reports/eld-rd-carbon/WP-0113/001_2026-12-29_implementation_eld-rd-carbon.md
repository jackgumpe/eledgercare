# WP-0113 / 001 · Fresh 192-page register with repeated orders

- Report path `docs/agent-reports/eld-rd-carbon/WP-0113/001_2026-12-29_implementation_eld-rd-carbon.md`
- [Sequence reservation](https://github.com/jackgumpe/eledgercare/blob/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3/INDEX.md#L2758) · [Assignment](../../../coordination/WP-0113/assignment.md)
- Implementation · Author `eld-rd-carbon`
- Continuing native OpenAI Codex session `01a2b856-7997-7780-a6d6-5dd786a8932a`. Requested `gpt-6.3-astra` at `max`. Separate backend model and applied effort attestation were not exposed.
- Local Bash · isolated CPython 3.12.3 and WP-0066 CPython 3.12.10 · CPU PDFium 159.0.8149.0@sourcebuild-toolchained · `2026-12-29T05:59:15Z`
- `jackgumpe/eledgercare` · branch `research/wp-0113-register` · `/home/eledgercare/dev/eledgercare-worktrees/w113-team`
- Base `70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3` over common parent `7540cd0f2dc98e8df8891fa3ff0dedee192e100c`
- Deliverable `72fb2a3df7353f880e2584dae1a3d3db5ebb3394`
- Previous [WP-0112 /001](../WP-0112/001_2026-12-29_research_eld-rd-carbon.md) at `1afe8b3fd91896ff0d4a1037ed3990f3c644dea0`. Related [WP-0112 /007](../../eld-coordinator/WP-0112/007_2026-12-29_verification_eld-coordinator.md) at `9901f4544bd7f8b2aa2914bb30cb061e1a2cc9b2`.
- Status ready-for-review · Next owner `eld-owner-probe` for /004 · Publisher `eld-coordinator` unchanged, remote confirmation pending

## Summary

The register contains 192 distinct page labels, 444 order occurrences, 429 distinct codes and 9,680 lowercase alphanumeric words. Five CPU tests passed. PDFium recovered the expected line sequence and all 444 codes. This is author verification. I previously authored the WP-0111 resident bank owner and earlier projection components.

## Objective and acceptance criteria

Produce one deterministic, synthetic four-quarter register with the WP-0086 fonts, dimensions, light and dense sentence layouts, and ordered truth format. Preserve every intentional repeated occurrence. Require all other codes, page labels and printed lines to be fresh, and check fit on every page.

## Change inventory

| Action | Exact path or resource | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0113/fixture113.py` | Deterministic `material()`, returning PDF and truth bytes |
| Added | `docs/research/WP-0113/fixture113_test.py` | Regeneration, layout, content, occurrence and PDFium checks |
| Added | `docs/research/WP-0113/register.pdf` | Printable 192-page source, 130,016 bytes |
| Added | `docs/research/WP-0113/truth.json` | One-based ordered page records, 145,281 bytes |
| Added separately | `docs/agent-reports/eld-rd-carbon/WP-0113/001_2026-12-29_implementation_eld-rd-carbon.md` | Author evidence and limits |
| Local only | `~/eLedgerCare-Speed/WP-0113/team` | Private temporary paths and three rendered inspection PNGs, about 104 KiB retained |

## Decisions and rationale

The 52 ordinary windows use 612 × 792 point pages. Eight expanded light windows and dense windows 2, 23, 42 and 62 use 792 × 1,224 points. Each quarter has 39 ordinary pages, six expanded light pages and three dense pages. Light pages carry one order each and dense pages 22, giving 111 occurrences per quarter. Each header and footer shares a single-word label found on no other page. Codes run from 300 through 728. Independent cycles of lengths 19 and 23 prevent the goods wording from repeating for 437 distinct indices. Person and location repeat together only after 17 × 29 = 493 indices.

| Intentional pair | Codes, each used twice |
| --- | --- |
| Two positions on one dense page | 306, 432, 553, 677 |
| Consecutive pages in a dense window | 345, 466, 582, 701 |
| Consecutive ordinary light windows | 375, 421, 528, 635 |
| Consecutive expanded light windows across quarters | 407, 514, 621 |

Thus 414 codes occur once and 15 twice. A repeated two-line entry reproduces both sentences. For example, order 407 ends window 16 and begins window 17. Collapsing that pair leaves a missing occurrence.

## Verification

| Check | Environment and revision | Actual result | Evidence |
| --- | --- | --- | --- |
| Initial branch, HEAD and reservation | Base | Clean and matched dispatch | Header |
| Generator | CPython 3.12.3 before freeze | Wrote both assigned files using exclusive creation | Hashes below |
| Frozen diff and five tests | Deliverable, WP-0066 CPU venv | Passed. Two byte-identical regenerations. No prior labels, printed lines or order codes reused. Parsed all PDF streams and 40,742 nonspace glyph boxes. Minimum margin 24.277 points and minimum line gap 3.748 points. | Commands below |
| Render and visual check | Same | 192 pages, 1,116 separate ink bands, minimum 24 pixels from page edge at 72 dpi. Viewed pages 1, 4 and 7 in the private scratch directory. Expanded, dense and ordinary examples were legible with order 306 visibly repeated. | Render command and local PNGs |

Generation command before freezing, with CUDA hidden, was `python3 -I -B docs/research/WP-0113/fixture113.py`. The tests regenerate in memory without overwriting files.

```bash
set -eo pipefail
export CUDA_VISIBLE_DEVICES=''
private="$HOME/eLedgerCare-Speed/WP-0113/team"
py="$HOME/eLedgerCare-Speed/WP-0066/venv/bin/python"
export TMPDIR="$private/tmp" XDG_CACHE_HOME="$private/cache"
mkdir -p "$TMPDIR" "$XDG_CACHE_HOME"
git rev-parse HEAD
git diff --check 70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3 HEAD
git diff --name-status 70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3 HEAD
python3 -I -B --version
"$py" -I -B --version
"$py" -I -B docs/research/WP-0113/fixture113_test.py
"$py" -I -B - "$private" <<'PY'
import json, re, sys
from pathlib import Path
from contextlib import closing
import pypdfium2 as pdfium
root = Path("docs/research/WP-0113")
truth = json.loads((root / "truth.json").read_bytes())
ink_rows = 0
margin = 1000
with pdfium.PdfDocument((root / "register.pdf").read_bytes()) as pdf:
    for i, item in enumerate(truth):
        with closing(pdf[i]) as page, closing(page.render(scale=1, grayscale=True)) as raster:
            with raster.to_pil() as image:
                assert image.size == (item["width"], item["height"])
                if i+1 in (1,4,7):
                    image.save(Path(sys.argv[1]) / f"page-{i+1}.png")
                with image.point([255]*231+[0]*25) as ink:
                    left, top, right, bottom = ink.getbbox()
                    margin = min(margin, left, top, image.width-right, image.height-bottom)
                    _, y = ink.getprojection()
                    bands = len(re.findall(b"\x01+", bytes(y)))
                    assert bands == len(item["lines"]), (i+1, bands)
                    ink_rows += bands
assert margin > 12
print("Rendered pages",len(truth),"ink bands",ink_rows,"minimum pixel margin",margin)
print("Truth words", sum(len(re.findall("[a-z0-9]+", line[0].lower())) for item in truth for line in item["lines"]))
PY
```

- PDF SHA256 `2ace6c5af45f7e310326172c8431c3ac243e6f11d2a330957426c15e72edeb18`
- Truth SHA256 `d36f905a4022d589b48e970c490183743062e98e2f4e2b827c6233ac74fa2bae`

## Review map

Read the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/70ab339f4f2fafb7b88325dc0522bbc4cba7dbf3...72fb2a3df7353f880e2584dae1a3d3db5ebb3394), [generator](../../../research/WP-0113/fixture113.py), [checks](../../../research/WP-0113/fixture113_test.py), [register](../../../research/WP-0113/register.pdf) and [truth](../../../research/WP-0113/truth.json). Adapted the [earlier PDF layout](https://github.com/jackgumpe/eledgercare/blob/86066fc27fae2ece07c9993cf9edafe8811ce7dc/docs/research/WP-0086/fixture.py). The new generator is self-contained.

## Risks, disagreements, and unfinished work

Text extraction and rendering verify the source only. The repeated templates, clean type and predictable codes do not establish OCR accuracy on real forms. No OCR, model, GPU, installation, benchmark or push.

## Handoff

Reviewer /004 should rerun the five tests in the assigned renderer environment and check the integrated input and scoring paths. The chair retains unchanged publication, remote verification and any later live release.
