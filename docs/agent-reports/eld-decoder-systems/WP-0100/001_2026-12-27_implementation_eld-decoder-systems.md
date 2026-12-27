# WP-0100 / 001 · A silent page-state error after a rejected marker

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0100/001_2026-12-27_implementation_eld-decoder-systems.md`
- **Reservation** [INDEX /001](https://github.com/jackgumpe/eledgercare/blob/792e28090e9bd8304260b1b68a33eab81b87cc07/INDEX.md#L2584) and [assignment](../../../coordination/WP-0100/assignment.md)
- **Category** implementation
- **Author** `eld-decoder-systems`, continuing OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Chair-reported native `gpt-6.3-astra` at `xhigh`. The runtime exposed Codex and the session ID to me. Exact backend and applied effort lack separate provider confirmation.
- **Environment** Linux shell, Python 3.12.3 standard library, Git 2.43.0
- **Publisher** Local author commits awaiting unchanged publication by `eld-coordinator`
- **Timestamp** 2026-12-27T18:19:36Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0100-controls` in `/home/eledgercare/dev/eledgercare-worktrees/w100-systems`
- **Base** `792e28090e9bd8304260b1b68a33eab81b87cc07`
- **Deliverable** `aa10f728507914e7f50cd6e83937d7f1093fbc0b`
- **Previous report** None in WP-0100
- **Related evidence** [WP-0097 /004](../../eld-owner-probe/WP-0097/004_2026-12-27_review_eld-owner-probe.md), [amendment](../../../research/WP-0097/amendment.md), WP-0092 [output](../../../research/WP-0092/evidence/output-25.json) and [trace](../../../research/WP-0092/evidence/trace-25.json) at the base above
- **Status** ready-for-review
- **Next owner** `eld-owner-probe` through the chair

## Summary

All seven scripted trials recovered serial metadata and callbacks through stop. A deliberately faulty rollback kept the same 210 emitted IDs and stop while failing the first retained comparison at t=69. This is author verification of an independent symbolic control. I did not implement or review the chair's paired model path.

## Objective and acceptance criteria

Use pinned source and synthetic evidence to check repeated serial reconstruction, both marker positions, rejection and resumption, guarded decisions, both terminal rows, context and loop limits, and cleanup. Require a known defect to pass token comparison and fail state comparison.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0100/control.py` | Offline replay, prefix reconstruction and fault injection |
| Added | `docs/research/WP-0100/control.md` | Contract, examples, assumptions and limits |
| Added afterward | `docs/agent-reports/eld-decoder-systems/WP-0100/001_2026-12-27_implementation_eld-decoder-systems.md` | Author evidence |

Only local Git and assigned files changed. No external effects or push.

## Decisions and rationale

Holding the choices fixed makes token equality deliberately uninformative about latent state. After the incorrect PAGE draft, leaking only the rotary pair yielded (2,275) upon consuming 201 instead of (1,343). Both lengths reached 897. The ordinary recovery preserved the true marker and continuation. The reduced 34-token page cap makes a banned forced marker possible inside the repeat window.

## Verification

I executed the following checks at the clean deliverable above.

| Command or inspection | Observed result |
| --- | --- |
| `git diff --check HEAD^ HEAD`, `git diff --name-status HEAD^ HEAD`, `git status --short --branch` | Clean. Only both deliverables added. |
| `python3 -I -B docs/research/WP-0100/control.py` | Exit 0. Retained lengths 897, 896, 898, 899, 969, 1037 and 1037 in case order. Fault detected. All guard, budget and cleanup checks passed. |
| Repeat the preceding command piped to `sha256sum` under Bash `pipefail` | Standard output digest `acdf524e18fd1be560abb67cd06309d6c54ee76fb2d0d78027b6da411b51df1c` |
| `python3 -I -B docs/research/WP-0097/verifier/check.py` | Exit 0. Width change at 69, second and third markers at starts 70 and 141, EOS at 210. |
| Python pathlib inspection of local memo targets | All present. |

## Review map

Inspect [the exact change](https://github.com/jackgumpe/eledgercare/commit/aa10f728507914e7f50cd6e83937d7f1093fbc0b), [contract](../../../research/WP-0100/control.md) and [control](../../../research/WP-0100/control.py). Compare `consume` with `reference`, then examine `replay` at the miss, both stop paths and the reduced budget cases in `main`.

## Risks, disagreements and unfinished work

The saved script supplies the target choices. Score rows and stream events are artificial. The cache represents discrete dimensions and page metadata shared across layers. No live model, tensor, device, numerical parity, latency or real stream checks ran here. An unstable repeated live control would withhold any inference.

## Handoff

The chair can publish the local commits unchanged and bind the integrated candidate for independent source review by `eld-owner-probe`. Remote verification, independent acceptance and any live release remain pending.
