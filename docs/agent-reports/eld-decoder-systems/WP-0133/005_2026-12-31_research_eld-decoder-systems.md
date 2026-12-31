# WP-0133 / 005 · Occurrence, absence and paired decision counts

- Report path `docs/agent-reports/eld-decoder-systems/WP-0133/005_2026-12-31_research_eld-decoder-systems.md`
- Sequence [reserved in INDEX.md](https://github.com/jackgumpe/eledgercare/blob/d22fd37a561c78d859f28120102eba9b3a4d30f3/INDEX.md#L3042) under the [assignment](https://github.com/jackgumpe/eledgercare/blob/d22fd37a561c78d859f28120102eba9b3a4d30f3/docs/coordination/WP-0133/assignment.md)
- Category research
- Author `eld-decoder-systems` · native OpenAI Codex session `01a2c4fb-9448-7630-a893-6ad93fd0021c`
- Requested `gpt-6.3-astra` xhigh · GPT-6 family exposed, actual serving variant and effort unexposed
- Ubuntu CLI · CPython 3.12.3 standard library · single CPU thread with CUDA hidden
- Designated publisher `eld-coordinator` for unchanged commits · remote confirmation pending
- Timestamp 2026-12-31T04:56:13Z
- Repository `jackgumpe/eledgercare` · `research/wp-0133-score` · `/home/eledgercare/dev/eledgercare-worktrees/w133-score`
- Base revision `d22fd37a561c78d859f28120102eba9b3a4d30f3`
- Deliverable revision `3a6ef210b34c988df73451acbf303cff502569d2`
- Previous and related [WP-0132 /005](https://github.com/jackgumpe/eledgercare/blob/702274dddcc83da1ce3d7af4d423f69f74c56f47/docs/agent-reports/eld-decoder-systems/WP-0132/005_2026-12-31_research_eld-decoder-systems.md)
- Status ready-for-review · next owner `eld-coordinator` for integration and /001 and /002 dispatch

## Summary

The scorer matched independent set calculations on 2,048 constructed two-line cases and rejected 50 malformed inputs. In a five-page example arm B gained two correct ID occurrences and lost one relative to A. Both had two exact pages. This is author verification only. I also authored the prior local partition.

## Objective and acceptance criteria

Count each ID appearance and negative line at its supplied source coordinate. Require agreement at every line for page credit, including lines without IDs. Compare two arms on the same true ID positions. Supply deterministic offline controls with no model or experiment inputs.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0133/score133.py` | `_validate`, `summarize`, `paired` and executable `_checks` |
| Added | `docs/research/WP-0133/score.md` | Counting table, proof, worked controls, falsifier and limitations |

Only this report follows separately. No external writes or shared ledger changes.

## Decisions and rationale

Require a nonempty list in consecutive source order from page 1 line 1, resetting the line number on each new page. Require literal three-digit ASCII IDs and a consistent set of string arm names. Positive abstentions count as misses. Negative abstentions fail exactness without adding a false ID. Every abstention enters the separate abstained count. A swap of two IDs is wrong at both positions even if the aggregate inventory matches. Pairing excludes negatives.

## Verification

`pwd`, `git status --short --branch`, `git rev-parse HEAD`, `git remote get-url origin`, `printenv CODEX_THREAD_ID` and `python3 -I -B -V` verified the dispatch identity, clean base, session and interpreter. The following ran after confirming the exact deliverable.

```sh
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1
git rev-parse HEAD
python3 -I -B docs/research/WP-0133/score133.py
python3 -I -B -c 'import importlib.util as u; s=u.spec_from_file_location("score133", "docs/research/WP-0133/score133.py"); m=u.module_from_spec(s); s.loader.exec_module(m); r=[dict(page=1,line=1,target=None,pred={"A":"?","B":None})]; print(m.summarize(r),m.paired(r,"A","B"))'
git diff --check d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD
git diff --name-status d22fd37a561c78d859f28120102eba9b3a4d30f3 HEAD
git status --short --branch
```

All commands exited zero. The CLI reported 2,048 two-line cases and 50 invalid inputs. The mixed test had six IDs and five negatives. A and B had two and three correct IDs respectively. Each had two misses, one false ID, two abstentions and three correct negatives. The paired counts were two gained, one lost, one both and two neither. Unknown arm checks passed. Explicit path import on one negative line gave A zero exact pages and B one, with no false IDs or paired appearances. The diff check was clean, with the two additions above and clean status.

## Review map

Review the [pinned diff](https://github.com/jackgumpe/eledgercare/compare/d22fd37a561c78d859f28120102eba9b3a4d30f3...3a6ef210b34c988df73451acbf303cff502569d2), [set controls](https://github.com/jackgumpe/eledgercare/blob/3a6ef210b34c988df73451acbf303cff502569d2/docs/research/WP-0133/score133.py) and [counting rules](https://github.com/jackgumpe/eledgercare/blob/3a6ef210b34c988df73451acbf303cff502569d2/docs/research/WP-0133/score.md).

## Risks, disagreements, and unfinished work

The scorer cannot establish source completeness, identify omissions at the end of a page, validate parser behavior or assess OCR quality beyond parsed decisions. The chair owns split custody, subset renumbering, independent text checks and evaluation. No real data, fit, inference, network access, device use or integration by this author. No open disagreement.

## Handoff

Chair to publish unchanged and integrate the exact source for the frozen study. /001 and /002 independently inspect applicable source and results. No author push. Remote confirmation and reviews remain pending.
