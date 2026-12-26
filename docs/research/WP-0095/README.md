# Heterogeneous CPU–GPU scheduling for Linux OCR

[Read the paper](scheduling.pdf) · [Editable Typst manuscript](scheduling.typ) · [Assignment](../../coordination/WP-0095/assignment.md)

The 18-page proposal begins with joint scheduling and works back through the ten designs. The order reversal on page 5 is a constructed example. The small capability test on page 6, online evaluation and document comparisons remain proposals. The paper describes no implemented heterogeneous scheduler. The historical research results are separate from the examples.

## What changed in review

In the initial edition at `669e05728c1870029efd3af5c961925a336a886b`, the capacity and nonoverlap constraints permitted overtaking within one stream. [Opus /001](../../agent-reports/eld-owner-probe/WP-0095/001_2026-12-26_review_eld-owner-probe.md) supplied the counterexample. Page 4 now ties each device start to issue and every later device start to the preceding finish. Page 9 limits insertion into earlier gaps to ordinary CPU work. Holding the example's two issue times fixed, the 11 ms schedule is illegal and the earliest completion is 14 ms. The single-device-task reversal on page 5 is unchanged.

The tiny challenge uses a half-millisecond grid to admit a strict counterexample to the ranking rule and requires a held-out distinction from that rule. Queue depth is an estimate, separation is confined to controlled workers, and the pipeline section gives the historical request and decode scales. [Neon /002](../../agent-reports/eld-math-reviewer/WP-0095/002_2026-12-26_review_eld-math-reviewer.md) reconstructed the example schedules and highlighted the need to bind buffer lifetimes and distinguish the two median statistics. The amended definitions on pages 3 and 4 address those points. None of these changes determines how much overlap is available in real OCR.

## Offline checks

Run `python3 -I -B docs/research/WP-0095/check.py` from this repository with Python 3.12. It uses only the standard library. It checks arithmetic, prior recorded pairs, CPU mask counts and the example schedules. It prints SHA-256 digests. It does not implement or test a scheduling policy. It reads no live device state.

The frozen evidence tree is `c96ea02a1a4327ba30772a737e8b30f52e1d8a87`. The links on page 18 map to the following local files. Each study includes its own primary evidence and limits.

- [WP-0088](../WP-0088/findings.md) and [the retrospective supplement](../../coordination/WP-0088/supplement.json) retain the withheld primary result. Earlier [placement measurements](../WP-0088/measurements.md) document the migration and run-queue comparison.
- [WP-0089](../WP-0089/findings.md) and [summary](../../coordination/WP-0089/summary.json) give three-page router replay results.
- [WP-0092](../WP-0092/findings.md) and [summary](../../coordination/WP-0092/summary.json) cover a joined 48-page document.
- [WP-0093](../WP-0093/findings.md) and [summary](../../coordination/WP-0093/summary.json) supply the full-request comparison. See its [decision rule](../WP-0093/README.md) for the origin of the paired screen.
- [WP-0094](../WP-0094/findings.md) and [summary](../../coordination/WP-0094/summary.json) describe the main projections in isolation.

For the independent hardware description on 26 December 2026, the Linux host reported one AMD Ryzen 5 3600 with one NUMA node. Under `/sys/devices/system/cpu/cpuN/`, the files `topology/thread_siblings_list`, `cache/index3/shared_cpu_list` and `cache/index3/size` gave the pairs and two 16384K L3 groups depicted on page 13. This diagram applies to that host. The offline check uses the transcribed topology.

## Rebuild the PDF

The manuscript stands alone. All diagrams and equations are vector content. Use the Python `typst==0.14.9` package with its bundled fonts in a private environment. Run from this directory. The example compiles in memory and compares the result to the paper without changing files.

```python
from pathlib import Path
import typst

source = Path("scheduling.typ").resolve()
pdf, warnings = typst.compile_with_warnings(
    str(source), root=str(source.parent), ignore_system_fonts=True
)
assert not warnings
assert pdf == source.with_suffix(".pdf").read_bytes()
```

The coordinator used CPython 3.12, PyMuPDF 1.26.7 and Poppler utilities to verify the file. No external fonts, images, network access or OCR software are required for rebuilding with Typst installed. Reviewing a proposal does not release execution.
