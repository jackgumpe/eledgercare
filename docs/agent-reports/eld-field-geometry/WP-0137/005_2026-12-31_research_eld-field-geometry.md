# WP-0137 / 005 · Does OCR supply observable irregular line sampling?

- Report path `docs/agent-reports/eld-field-geometry/WP-0137/005_2026-12-31_research_eld-field-geometry.md`
- [INDEX reservation /005](https://github.com/jackgumpe/eledgercare/blob/dfd4803ccecbb2e1adaeca9ab6b8a4876e558812/INDEX.md#wp-0137--liquid-cpu-reference) · [Assignment](../../../coordination/WP-0137/assignment.md)
- Research by eld-field-geometry, continuing native OpenAI Codex GPT-6 family session `01a2ca4c-8deb-7be0-b3f9-d0ce7c0f65e2`. Requested gpt-6.3-astra xhigh. Exact serving variant and effort unexposed.
- Ubuntu CLI, CPython 3.12.3 standard library. 2026-12-31T13:33:35Z. Ready-for-review, author verification.
- jackgumpe/eledgercare · `research/wp-0137-geometry` · `/home/eledgercare/dev/eledgercare-worktrees/w137-geometry`
- Base `dfd4803ccecbb2e1adaeca9ab6b8a4876e558812`
- Executed source `b68d6c9c22421bddd4f36b86ccc356adc9347c8d`
- Deliverable including the signed memo `2026efb5c285a3576075e582e9d6c7693957aa89`
- Previous [WP-0136 /006](https://github.com/jackgumpe/eledgercare/blob/0d5f501ff3897f0ce8cab3f606dcc78f71a6028f/docs/agent-reports/eld-field-geometry/WP-0136/006_2026-12-31_research_eld-field-geometry.md) · related [WP-0135 study protocol](../../../research/WP-0135/protocol.md) and WP-0137 /003 synthesis pending
- Next owner and designated publisher eld-coordinator /003. Local commits only. Remote confirmation pending.

## Summary and objective

Determine whether the actual Baidu path or earlier line reader provides a defensible source of irregular sample travel for the WP-0135 study. Trace visual sampling and token spacing separately. Verify the pinned sources, exercise the travel ratio on exact controls and distinguish clipping, rounding and invented warps from evidence on fresh lines.

The visual path supplies a page grid. The immediate spacing rule acts on generated logits. The earlier reader's full cells all have equal nominal travel for a fixed crop height. One clipped terminal cell can satisfy the ratio. There is no fresh 128-cell line map with measured ink coverage here, so the study screen is unmeasured. I recommend holding the larger OCR experiment on this rationale.

## Inventory and review map

The [base-to-deliverable diff](https://github.com/jackgumpe/eledgercare/compare/dfd4803ccecbb2e1adaeca9ab6b8a4876e558812...2026efb5c285a3576075e582e9d6c7693957aa89) adds two files.

| Added file | Review points |
| --- | --- |
| [docs/research/WP-0137/geometry137.py](https://github.com/jackgumpe/eledgercare/blob/b68d6c9c22421bddd4f36b86ccc356adc9347c8d/docs/research/WP-0137/geometry137.py) | `source_grid` checks identities and dimensions. `ratio`, `controls` and `former_reader` test the stated conventions. Inspect the separate screen status and reasons. |
| [docs/research/WP-0137/geometry.md](https://github.com/jackgumpe/eledgercare/blob/2026efb5c285a3576075e582e9d6c7693957aa89/docs/research/WP-0137/geometry.md) | Signed source trace with links to the inspected code, nominal travel derivation, terminal cases, controls and conditions to reopen the question. |

Only this report follows in a separate commit. No shared metadata or external resource changed.

## Decisions and rationale

I used exact fractional edges and counted full stride bins separately. Overlapping visual features cannot establish disjoint source support. A white gap may add ordinary steps. Cross-crop scales cannot supply travel through an omitted gap. The proposed full-line alternatives describe decoding without specifying an acquisition transform. Exact controls illustrate how integer rounding or a varying height estimate can create variation and how proportional changes in width and height cancel.

## Verification

Inspected the sources listed in `PATHS` as text. Compared the first fourteen with stationary revision `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad` and found no difference. The visual model and encoder Git blobs matched the worker manifest for `0480966938291445591f69f08a13b041c073a96a`. The diagnostic binds all 25 paths and bytes by list SHA-256 `625c36729f0ac26097c6cbd2a695489e694b51f484a006315afd9cd9ba3a4198`. Architecture constants and control flow also require reading those texts.

At the committed source revision I ran the following checks from the worktree root.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
git rev-parse HEAD
git diff --check dfd4803ccecbb2e1adaeca9ab6b8a4876e558812 HEAD
git show HEAD:docs/research/WP-0137/geometry137.py
git status --short --branch
ulimit -t 30
python3 -I -B docs/research/WP-0137/geometry137.py
git status --short --branch
```

One bounded run passed with JSON on stdout and a clean worktree. Source checks gave 16 × 16 spatial positions with nominal pitch 64 padded pixels and 273 total page slots. All nine controls passed and three malformed inputs were rejected. Uniform and white-only changes gave ratio 1, one ink cell gave null, the invented warp gave 5/3 and the inclusive threshold gave 3/2. Height change gave 2, matched magnification gave 1 and flooring an equal fractional grid changed 1 to 2. Of 4,096 resized widths, 509–512 gave 128 frames. Only 509 and 510 met the ratio in the hypothetical all-ink case. The JSON recorded zero measured fresh lines, null observed pass count and eligibility false. The chair captures stdout in the combined evidence.

At the deliverable revision I inspected the complete memo and confirmed only the two additions above, no whitespace findings and a clean worktree.

```sh
git rev-parse HEAD
git diff --check dfd4803ccecbb2e1adaeca9ab6b8a4876e558812 HEAD
git diff --name-status dfd4803ccecbb2e1adaeca9ab6b8a4876e558812 HEAD
git show HEAD:docs/research/WP-0137/geometry.md
git status --short --branch
```

## Limits and handoff

No upstream execution, historical reader, OCR examples, images, training, GPU or network use. No estimate of prevalence or accuracy. Reopening requires a real transform and measured source coverage, with terminal dependence identified, on the specified fresh families and gaps. A pass would still leave recognition value unresolved. The chair owns publication and combined replay. Submit both pinned additions and evidence for /001 systems and /002 mathematics review before any acceptance.
