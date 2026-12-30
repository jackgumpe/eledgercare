# WP-0128 / 004 · Does continuous spatial dynamics improve OCR?

- Report path `docs/agent-reports/eld-rd-carbon/WP-0128/004_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /004](https://github.com/jackgumpe/eledgercare/blob/a2541c6052074c649d51a3cf9d0286cc1013af78/INDEX.md#L2980) · [Assignment](../../../coordination/WP-0128/assignment.md)
- Category research · Author `eld-rd-carbon` · Unchanged publication assigned to `eld-coordinator`
- Native OpenAI Codex based on GPT-6 · Continuing session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` confirmed via `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Actual serving variant and effective effort unexposed.
- Linux Bash · CPython 3.12.3 standard library · Public primary papers via web tools · `2026-12-30T17:57:18Z`
- `jackgumpe/eledgercare` · `research/wp-0128-state` · `/home/eledgercare/dev/eledgercare-worktrees/w128-state`
- Base `a2541c6052074c649d51a3cf9d0286cc1013af78`
- Deliverable `4e44a430d2f40cab9de7f67836e1f8202125f1e4`
- Previous [WP-0127 /004](https://github.com/jackgumpe/eledgercare/blob/7f719934ca67b2db2a10a073957b3500c0737d8b/docs/agent-reports/eld-rd-carbon/WP-0127/004_2026-12-30_research_eld-rd-carbon.md) at its author revision. Related [WP-0126 /003](https://github.com/jackgumpe/eledgercare/blob/6ca2aec9d28b1d1802feebb1afcb64ac04dab470/docs/agent-reports/eld-coordinator/WP-0126/003_2026-12-30_verification_eld-coordinator.md)
- Status ready-for-review · Next owners `eld-coordinator` /003 for synthesis, `eld-owner-probe` /001 for systems and `eld-math-reviewer` /002 for independent quantitative review

## Summary

Use a discrete visual line reader as the initial comparator. Where a crop genuinely samples unevenly, test width measured in line heights. A simple input-controlled gate already accounts for measured travel. Require a separate win from state feedback and again from multiple steps before preferring a liquid solver. No OCR quality, timing or fit was measured here. These are author calculations. I also authored earlier immediate-spacing research.

## Objective and acceptance criteria

Assess LTC, CfC, discrete recurrence and selective state-space alternatives for static OCR on one 16 GB card. Distinguish measured evidence, conditional stability, alignment limits, serial work, inference buffers and training costs. Give a discriminating ablation and reproducible numerical counterexamples.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0128/state.md` | Literature, proposed line mechanism, derivations, limitations and decision criteria |
| Added | `docs/research/WP-0128/state128.py` | `register`, `held`, `split_and_scan`, `numerical` and `resources` |

Only this report follows in the metadata commit. External effects were public literature queries. No private data was supplied. No installed packages, model files or persistent external resources were changed.

## Decisions and rationale

[STREAM](https://arxiv.org/pdf/2411.12603) already models coordinate differences. [Mamba](https://arxiv.org/pdf/2312.00752) relates selective recurrences to gating. [Newspaper OCR](https://arxiv.org/pdf/2604.00725) demonstrates a practical accuracy, time and memory tradeoff against a CTC comparator. The proposed experiment isolates measured width, then feedback, then integration resolution. The memo distinguishes the proposed constrained cell from the published LTC and CfC equations. Bounded activations alone do not ensure nearby histories stay close. A missed region cannot be repaired by recurrent state.

## Verification

Checks ran at the deliverable revision above.

| Command or inspection | Result |
| --- | --- |
| `git status --short --branch`, `git rev-parse HEAD`, `git diff --check a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD`, `git diff --name-status a2541c6052074c649d51a3cf9d0286cc1013af78 HEAD` | Clean, two additions as listed. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0128/state128.py` | Exit 0. Verified 192 pages, 1,116 lines, 49,306 characters and 444 adjacent equal pairs. Page 5 line 42 needs 65 frames. One, four and 64 feedback substeps gave absolute errors 0.036916, 0.007993 and 0.000475 against refined RK4 at 0.276770. CfC split and direct endpoints were 0.072329 and 0.119203. |
| Same executable, `resources` | FP32 carry 0.125 MiB for single-state recurrence, 4 MiB plus 0.75 MiB of convolution history for the illustrative SSM. Materialized expanded scan pairs for one layer cost 512 MiB. Four-layer stage counts 1,024, 4,096 and at most 64 under the specified execution assumptions. |
| Public web search and direct inspection of primary papers cited in [state.md](../../../research/WP-0128/state.md). Local Markdown link and delimiter check with isolated CPython. | Inspected the original equations, tasks and comparative tables. All five local targets present among 22 links. |
| Additional scalar bound check reproduced below | All 24,000 adjacent state pairs satisfied the derived one-step bound. Finite sample only. |

```sh
CUDA_VISIBLE_DEVICES='' python3 -I -B - <<'PY'
from runpy import run_path
from math import exp
m=run_path("docs/research/WP-0128/state128.py")
held,gate=m["held"],m["gate"]
n=0
for d in (.001,.1,1.,8.):
    for a in (-1.,0.,1.):
        for i in range(-1000,1000):
            x,y=i/1000,(i+1)/1000
            diff=abs(held(y,d,gate(y),a)-held(x,d,gate(x),a))
            assert diff <= (y-x)*(.8+.2*exp(-.25*d))+1e-14
            n+=1
print(n,"adjacent state pairs satisfy the one-step bound")
PY
```

## Review map

Review the [diff](https://github.com/jackgumpe/eledgercare/compare/a2541c6052074c649d51a3cf9d0286cc1013af78...4e44a430d2f40cab9de7f67836e1f8202125f1e4), [argument](../../../research/WP-0128/state.md), [executable](../../../research/WP-0128/state128.py) and [original register](../../../research/WP-0113/truth.json). Recheck the fixed-input stability assumptions, any claim of width-based transfer, buffer lifetimes and treatment of failures.

## Risks, disagreements, and unfinished work

A real rectifier might produce only uniform intervals. Incorrect line height or a faint stroke mistaken for white can reverse a decision. The 16 GB calculation leaves major costs to measure. No live worker, hardware, tokenizer, training, inference, data collection or new model evaluation occurred. The assignment releases none of those activities.

## Handoff

Chair to integrate unchanged and request independent review of the exact freeze. Remote publication confirmation pending. No implementation release follows.
