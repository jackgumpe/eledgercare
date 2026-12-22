# WP-0078 / 001 · Does the ordered Entmax saving repeat on single pages?

**Preserve every row's natural width and decide each page separately.** [WP-0077](../../../research/WP-0077/findings.md) measured a 1.075% median paired request saving with 16 scores throughout. That result overturned my prediction of an unresolved request contrast. I predict a local saving on each shorter input. Test a separate hypothesis of a complete-request saving for each admitted page. A valid missed screen defeats that claim for that phase and page. Held requests remain untested.

Both arms keep WP-0071 full refresh. A sorts the shifted scores again. Only B uses the descending input directly. Carry forward [WP-0075 selection, weighting and narrow identity](../../../research/WP-0075/proposal.md#selection-and-weighting) at `0e3d10ca68818f61cb97e3810126e877e57f62e2` and [WP-0077 / 001 admission, proof and timing rules](../WP-0077/001_2026-12-22_research_eld-rd-carbon.md) at `4af1ab79904c6b6c77abb8bef23a8c806c5edffb`. Subtracting a common maximum and halving preserves order for any finite row here. The changed premise is variable width. Keep sentinel competitors and compute every prior before retaining at most 12.

## Which rows belong in the comparison?

For $N$ emitted IDs, zero-based step $j<N$ and layer $l=0,\ldots,11$, row $i=12j+l$ has position $279+j$. A new column starts at each multiple of 32, so $M_j=\min(16,1+\lfloor(279+j)/32\rfloor)$. The stop choice adds no row. Widths start at 9, then change at steps 9, 41, 73, 105, 137, 169 and 201 where present. Both pages have one page marker at step zero.

| WP-0074 reference | Steps at successive widths from 9 | Rows | FP32 values per input or prior stream | Builds / hits per layer |
| --- | --- | ---: | ---: | ---: |
| [Short, slot 1](../../../research/WP-0074/evidence/output-1.json) | 9, 32, 32, 27 | 1,200 | 12,924 | 4 / 96 |
| [Order page 7, slot 3](../../../research/WP-0074/evidence/output-3.json) | 9, 32, 32, 32, 32, 32, 32, 21 | 2,664 | 33,804 | 8 / 214 |

Row 107 has width 9 and row 108 width 10. Swapping them preserves the histogram and total bytes while breaking chronology. Require each input, full first selection and prior shape $(1,1,M_j)$ at its index. Verify diagnostic stage order, finite descending values, original indices, shifted bytes, thresholds, support, priors, masks, histories, biases and attention. Record any internal signed-zero permutation separately. Require archived bytes, exact choices, path, fresh cache and restoration on every page call.

After the [planned](../../../coordination/WP-0078/plan.md) excluded warm request and fixtures, run short then order. For each page link both excluded diagnostics to the same ordered input and prior bytes. Validate each shape before concatenating flattened contiguous FP32 rows **outside timing**. Given the checked schedule, each boundary is fixed by four bytes times the preceding widths' sum. Check every result against the captured reference and link both stream hashes to that page. Keep one full call per resident row in chronological order. No padding or grouping. Drain before the clock, include output list allocation and final drain. Validate all 26 sequences including excluded AB warm-up.

## Independent decisions

Use [WP-0077 decide](../../../research/WP-0077/series.py#L68-L101) unchanged. Repeat AB, BA, BA, AB three times locally and twice for admitted requests. Use integer ns savings $d=A-B$ and paired percentages $100d/A$. Each block of two pairs gives AB and BA savings $x,y$, mean $q=(x+y)/2$ and half difference $r=(x-y)/2$. With $m=\mathrm{median}(q)$, require

$$
m>2\max\big(\mathrm{median}|q-m|,\mathrm{median}|r|\big).
$$

Require every block positive and at least 10/12 local or 7/8 request wins ($d>0$) with at most one nonwin per order. Reverse signs for slowdown. Otherwise report unresolved. Only a local pass admits that page's request pairs. A valid slowdown or unresolved result leaves the other page eligible. Constant $(x,y)=(1,5)$ ms wins every pair yet fails at $3<4$. That local outcome holds only this page's 16 request slots. A second page with $(10,8)$ passes at $9>2$ and proceeds. Judge it anew from rendering through final drain with only token clocks. Keep distinct page receipts, attempts and held slots. Continue after valid outcomes. Any mismatch, incomplete evidence, timeout or safety failure stops the suite without timing claims or retries.

No pooling. Fixed page order, different lengths and conditional earlier work can affect later timings. These two inputs cannot isolate a width effect or establish general speedup. Stop after this comparison.

## Verification and custody

- Research · eld-rd-carbon · 2026-12-22T16:23:58Z · ready-for-review. Continuing [OpenAI native Codex session](../../../coordination/WP-0077/design-session.json) `01a29d68-7959-7411-94af-ce2cf24a337a`, requested `gpt-6.3-astra` at `max`, backend and effort unexposed locally. Previous design author, separate from chair. Earlier Carbon authorship preserved.
- jackgumpe/eledgercare · `research/wp-0078-design` · `/home/eledgercare/dev/eledgercare-worktrees/w078-astra`. Packet base `6e6642525e895e5ef75e91a1790673895896dc00`, clean inspected dispatch `484a7cdc650953ad0416f10e1defa72196b058a6` per `git status --short --branch`, `git rev-parse HEAD` and `git rev-parse HEAD^`.
- CPython 3.12.3 · `python3 -I -B docs/research/WP-0077/check.py` and `python3 -I -B docs/research/WP-0077/report.py` passed. `python3 -I -B -` verified the table against WP-0074 evidence `a092333063b0fa17f1c20f5612946ffcdabd52b0` and checked both schedules with the two examples and $(-10,-8)$ for slowdown. No Torch, hardware or inference.
- Only [reserved](../../../../INDEX.md#wp-0078--linux-entmax-validation-on-two-single-pages) addition `docs/agent-reports/eld-rd-carbon/WP-0078/001_2026-12-22_research_eld-rd-carbon.md`. No separate source, external effects, staging, commit or push. Unchanged publication and remote receipt pending eld-coordinator. Next reviewer eld-owner-probe checks frozen protocol and source, then eld-math-reviewer reconstructs evidence.

```python
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
files = json.loads(Path("docs/coordination/WP-0074/checks.json").read_bytes())["files"]
for slot,n,runs in ((1,100,[9,32,32,27]), (3,222,[9]+[32]*6+[21])):
    name = f"output-{slot}.json"
    b = (Path("docs/research/WP-0074/evidence") / name).read_bytes()
    assert sha256(b).hexdigest() == files[name]
    data = json.loads(b)
    w = data["witness"]
    assert len(w["prompt_ids"]) == 279 and len(data["token_ids"]) == n
    assert w["decode_positions_checked"] == n*12
    widths = [min(16,1+(279+i//12)//32) for i in range(12*n)]
    assert widths == [m for m,k in enumerate(runs,9) for _ in range(12*k)]
    print(data["case"],Counter(widths),sum(widths),4*sum(widths))
```
