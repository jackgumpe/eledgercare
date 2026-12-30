# WP-0130 / 005 · Line proposals from grayscale pixels

- Report path `docs/agent-reports/eld-decoder-systems/WP-0130/005_2026-12-30_research_eld-decoder-systems.md`
- Sequence [reserved in INDEX.md](https://github.com/jackgumpe/eledgercare/blob/b18b198a9146cef05128daa92620e06dc8ae0669/INDEX.md#L3001) under the [assignment](https://github.com/jackgumpe/eledgercare/blob/b18b198a9146cef05128daa92620e06dc8ae0669/docs/coordination/WP-0130/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, serving variant and effort unexposed
- Linux CLI · CPython 3.12.10 · Pillow 13.0.0 · CPU
- Designated publisher `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-30T20:32:28Z
- Repository `jackgumpe/eledgercare` · `research/wp-0130-lines` · `/home/eledgercare/dev/eledgercare-worktrees/w130-lines`
- Base revision `b18b198a9146cef05128daa92620e06dc8ae0669`
- Deliverable revision `ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5`
- Previous report by this author [WP-0128 /005, spatial design](https://github.com/jackgumpe/eledgercare/blob/3d13df6b8933fbe21cdfcbd318a7f7ebe5ad63e7/docs/agent-reports/eld-decoder-systems/WP-0128/005_2026-12-30_research_eld-decoder-systems.md)
- Related [WP-0129 /001, baseline preservation](https://github.com/jackgumpe/eledgercare/blob/b18b198a9146cef05128daa92620e06dc8ae0669/docs/agent-reports/eld-coordinator/WP-0129/001_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · next owner `eld-coordinator` for integration and /001 and /002 reviews

## Summary

Eight author tests passed on the frozen detector. The whole-page and region paths agree with a set-based calculation on every binary 3 × 3 page and positive subrectangle. The detector uses only supplied pixels and rectangles. Its single-column assumptions can fail even when every dark pixel is covered. Register scoring and independent review remain pending.

## Objective and acceptance criteria

Produce tight half-open page-pixel rectangles around maximal consecutive occupied rows using the strict threshold below 128. Restrict each scan to its own supplied rectangle. Preserve supplied order and multiplicity. Reject malformed geometry and test blank, clipped, duplicated, merged and ambiguous examples.

## Change inventory

| Action | Exact path | Role |
| --- | --- | --- |
| Added | `docs/research/WP-0130/lines130.py` | `detect`, `_bounds`, `_project` validate inputs and scan each region |
| Added | `docs/research/WP-0130/lines130_test.py` | `Projection` adversarial tests and independent `oracle` |
| Added | `docs/research/WP-0130/lines.md` | Definitions, run invariant, bounds, counterexamples and falsifier |

Only the reserved report follows separately. No external effects or changes to earlier files.

## Decisions and rationale

`detect(image, regions=None, mode="raw")` accepts a nonempty Pillow L image. None scans the whole page. A list of four-integer tuples or lists scans those regions in order. Empty input regions yield no proposals. The returned list contains integer tuples (left, top, right, bottom) ordered top to bottom within each region. Crop before thresholding so outside ink cannot join two internal runs. Every empty row separates runs. This is the only mode because a one-row gap can equally represent separate lines or a disconnected character. The code never fills gaps or expands clipped boxes.

## Verification

`pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin` and `printenv CODEX_THREAD_ID` confirmed the clean assignment identity. The following shell commands used the read-only environment. The version check preceded the freeze. The test command ran at the exact deliverable above.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B -c 'import PIL,sys; print(sys.version, PIL.__version__)'
/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python -I -B docs/research/WP-0130/lines130_test.py -v
git diff --check b18b198a9146cef05128daa92620e06dc8ae0669 HEAD
git diff --name-status b18b198a9146cef05128daa92620e06dc8ae0669 HEAD
git status --short --branch
```

All eight tests passed in 0.508 s. The exhaustive test checked 512 whole pages and 18,432 regional calls. All 256 grayscale values were tested. Only values 0 through 127 contributed ink. A surrounding black border merged two lines on the whole page. Restricting the scan to the interior produced the expected two boxes. Repeated and overlapping inputs produced six proposals in the specified order while preserving source inputs. The diff check was clean and showed exactly three additions. The working tree was clean.

## Review map

Inspect the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/b18b198a9146cef05128daa92620e06dc8ae0669...ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5), particularly [projection and coordinate translation](https://github.com/jackgumpe/eledgercare/blob/ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5/docs/research/WP-0130/lines130.py) and the [set-based oracle and counterexamples](https://github.com/jackgumpe/eledgercare/blob/ab2927c28ca38b2bb11a7bbaf33b295fcd9674d5/docs/research/WP-0130/lines130_test.py). Compare the proof in `lines.md` with the implementation.

## Risks, disagreements, and unfinished work

A clipped character can disappear, a detached dot can split, and touching rows or columns can merge. Repeated proposals can reflect repeated input boxes. The detector establishes neither text identity nor reading order beyond the stated scan order. No register evaluation, model execution, training, device access or integration by this author. No open disagreement.

## Handoff

Chair to publish unchanged and freeze integrated source before evaluating the development register. /001 and /002 independently review source and evidence. Publication, remote confirmation and acceptance remain pending. No push by this author.
