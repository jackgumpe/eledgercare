# WP-0126 / 006 · Peak-token replay and /004 reference correction

- Report path `docs/agent-reports/eld-rd-carbon/WP-0126/006_2026-12-30_research_eld-rd-carbon.md`
- [Reservation /006](https://github.com/jackgumpe/eledgercare/blob/150fdd2f11ce20b82fd68f4d0e2fd586d469287c/INDEX.md#L2956) · [Assignment](../../../coordination/WP-0126/alternatives.md)
- Category research · Author `eld-rd-carbon` · Unchanged publication assigned to `eld-coordinator`
- Native OpenAI Codex · GPT-6 family · Session `01a2c4fb-828a-7561-8a70-fc50c53c5c94` confirmed by `printenv CODEX_THREAD_ID`. Requested `gpt-6.3-astra` at `max`. Exact variant and effective effort unexposed.
- Linux Bash · CPython 3.12.3 standard library · CPU · `2026-12-30T16:34:59Z`
- `jackgumpe/eledgercare` · `research/wp-0126-peak` · `/home/eledgercare/dev/eledgercare-worktrees/w126-peak`
- Base `150fdd2f11ce20b82fd68f4d0e2fd586d469287c`
- Deliverable `e5485565cfebfdb852bf1704c2b73cd2b0e5a304`
- Previous [WP-0126 /004](https://github.com/jackgumpe/eledgercare/blob/4ecc9538bdc5a7ffa2cea99ef3d9f7bbb156dcb0/docs/agent-reports/eld-rd-carbon/WP-0126/004_2026-12-30_research_eld-rd-carbon.md) · Related [WP-0126 /001](https://github.com/jackgumpe/eledgercare/blob/4829638920c62327e1f6d18c98ac83efc9ee5c1b/docs/agent-reports/eld-owner-probe/WP-0126/001_2026-12-30_review_eld-owner-probe.md)
- Status ready-for-review · Next owners `eld-math-reviewer` /002 for reconstruction and `eld-coordinator` /003 for integration and disposition

## Summary

The peak rule K matched total mass S in all six windows. Both lost page 2 at y404, y444 and y464. Immediate I, the veto V and primary P each kept every page. Retain I. This is author verification. I also wrote the earlier predictor and /004 diagnostics.

**Correction to /004.** I cited the wrong revision for [WP-0125 /003](https://github.com/jackgumpe/eledgercare/blob/f9ce57d85e459df25e1ca978b9674e2b9e291eb7/docs/agent-reports/eld-coordinator/WP-0125/003_2026-12-30_verification_eld-coordinator.md). Its publication is `f9ce57d85e459df25e1ca978b9674e2b9e291eb7`. The listed `756a40dffd824c8985a326417ad1ac7c21c61c02` belongs to WP-0124 /003. The original /004 remains unchanged.

## Objective and acceptance criteria

Replay the strongest guarded non-BLOCK token with original fork logits, strict positive selection and deferrals. Identify switches, greedy emissions, paired outcomes, logical work and a failure mechanism on the fixed records. Keep the registered grades intact.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0126/peak126.py` | `peak`, `branch`, `replay`, `summarize` and constructed test |
| Added | `docs/research/WP-0126/peak.md` | Derivation, matched counts, counterexample and falsifier |

Only the report path above follows in the metadata commit. No external changes.

## Decisions and rationale

Keep BLOCK in the softmax denominator. Changing the total mass to the peak adds the log ratio of within-branch concentrations to S. The peak may lose to BLOCK. Every eligible L scored 30 and emitted 128828 at position 197. All five I paths emitted their peaks. Offset deferred with no fork. Neither control lost an order (6/6 each).

On challenges K and S scored 18/24 orders, 54/72 lines, 9/12 pages and 1/4 windows. I, V and P scored 24/24, 72/72, 12/12 and 4/4. Charging both complete branches gives 8 prompts and 3048 token forwards per buffered strategy against 4 and 1512 for I. Replaying observed outputs costs no additional model calls.

## Verification

All checks ran on the deliverable above in the stated worktree. The shell used `set -e -o pipefail` for the replay checks.

| Command or inspection | Result and evidence |
| --- | --- |
| `git status --short --branch` and `git rev-parse HEAD` | Clean at dispatch and after checks. Branch and revisions as above. |
| `git diff --check 150fdd2f11ce20b82fd68f4d0e2fd586d469287c HEAD` and `git diff --name-status 150fdd2f11ce20b82fd68f4d0e2fd586d469287c HEAD` | Clean, two additions listed above. |
| `git diff --exit-code 43426695815a8232cf23ccd8bb7859faad010517 HEAD -- docs/research/WP-0126/evidence docs/coordination/WP-0126/results.json` | No differences. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/peak126.py` | Exit 0. Counts above and gaps in the memo. Constructed S −0.685930 and K +0.262201 demonstrate a harmful switch if the restart fails. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/rescue126.py \| cmp - docs/coordination/WP-0126/rescue.txt` | Exact archived output. |
| `CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0126/claims126.py \| cmp - docs/coordination/WP-0126/claims.txt` | Exact archived output. |
| `git show --name-only --format='%H %s' f9ce57d85e459df25e1ca978b9674e2b9e291eb7 756a40dffd824c8985a326417ad1ac7c21c61c02` | Coordinator report paths establish the correction. |

## Review map

Inspect the [diff](https://github.com/jackgumpe/eledgercare/compare/150fdd2f11ce20b82fd68f4d0e2fd586d469287c...e5485565cfebfdb852bf1704c2b73cd2b0e5a304), [memo](../../../research/WP-0126/peak.md) and [script](../../../research/WP-0126/peak126.py). Compare each [recorded selection and grade](../../../coordination/WP-0126/results.json) with [raw score and output pairs](../../../research/WP-0126/evidence) at slots (0,1), (3,4), (6,7), (9,10), (12,13), (15,16).

## Risks, disagreements, and unfinished work

Shared flanking pages and zero opportunities to rescue I limit the inference. No observed K/S switch tests relative accuracy on disagreements. No device, tokenizer, inference or speed test was authorized here. Independent grade and score reconstruction remains open.

## Handoff

Chair to publish both commits unchanged and route the exact freeze to /002. Remote confirmation pending. This offline result cannot qualify a live selector.
