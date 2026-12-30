# WP-0119 / 006 · Byte boundaries and genuine repeats

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0119/006_2026-12-30_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/173ea4aaf97e075be9445ccff68ae3117ca7d79c/INDEX.md#L2846) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged publication by eld-coordinator pending. |
| Timestamp | 2026-12-30T00:30:10Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0119-edge` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w119-edge` |
| Base revision | `173ea4aaf97e075be9445ccff68ae3117ca7d79c` |
| Deliverable revision | `3c9411e063f24da2e03b627e73b7e1f6421faebf` |
| Previous report | None in WP-0119 |
| Related reports | I authored [WP-0118 /006](https://github.com/jackgumpe/eledgercare/blob/cd33bed21ac28ffaf5c3784ab27b3d376b520b50/docs/agent-reports/eld-decoder-discovery/WP-0118/006_2026-12-29_research_eld-decoder-discovery.md), WP-0117 /006, WP-0116 /006, WP-0115 /007, WP-0113 /003 and WP-0105 through WP-0112 /003. WP-0119 /004 supplied the classifier. |
| Status | ready-for-review |
| Next owners | eld-owner-probe /001 then eld-math-reviewer /002 and chair /003 |

## Summary

All 1,362,428 calls matched the independent byte expectations. After a confirmed comma, byte `82` cannot start a character. Elsewhere it can finish valid whitespace or a digit. Restoring a space can suppress a correct old number in the constructed aligned control. My verification covers my challenge suite and black-box tests of /004. I authored neither the byte classifier nor the unchanged selectors and scorer. Independent acceptance remains open.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0119/assignment.md) requires independent UTF-8 probes against /004, genuine repeated orders and illicit copies on constructed histories, a placement counterexample and explicit requirements for the native control. Every test must agree with the byte language or the stated decision or scoring expectation. No change to inference.

## Change inventory

| Action | Exact path or resource | Scope |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0119/challenge119.py` | byte_tests, repeats, archived and isolated entry point |
| Added in deliverable | `docs/research/WP-0119/challenges.md` | Expectations, assumptions and falsifiers |
| Read only | `$HOME/eLedgerCare-Speed/WP-0119/edge/bytes119.py` | Exact chair archive left unchanged |
| Added later | `docs/agent-reports/eld-decoder-discovery/WP-0119/006_2026-12-30_research_eld-decoder-discovery.md` | Author verification and review handoff |

No historical or shared edits, installations, renderer, model, device, tokenizer, network operation or push.

## Decisions and rationale

The byte expectations come from enumerating Unicode scalars and their canonical encodings. Each proper prefix has a concrete completing suffix. Negative cases test impossible strings including a surrogate prefix. The saved byte receipt supports an interpretation at the observed boundary. It grants no license to skip a fragment on an unverified boundary. I coordinated the declared signature with /004 and flagged the surrogate edge case after freezing my own source.

The order tests supply invented logits to unchanged WP-0118 logic. The counterexample reuses an actual order-701 prefix and tests two possible top coordinates against both archived references. The new wider layouts and any actual generated histories are separate evidence.

## Verification

I verified the clean branch, identity and 334 earlier manifest entries before work. The following commands ran on the frozen deliverable. At integration, check the source bytes before adapting the HEAD assertion or using sibling imports.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
set -eo pipefail
base=173ea4aaf97e075be9445ccff68ae3117ca7d79c
test "$(git rev-parse HEAD)" = 3c9411e063f24da2e03b627e73b7e1f6421faebf
git diff --check "$base" HEAD
git diff --name-status "$base" HEAD
sha256sum --quiet -c docs/coordination/WP-0118/offline-inputs.sha256
python3 -I -B - <<'PY'
import sys
sys.path.insert(0, "docs/research/WP-0119")
import challenge119 as c
c.repeats(c.archived(c.PLAN / "byte-parts.json"))
PY
policy=ed7fdf828a78bdb495834257833f05030bfefd1b
file="$HOME/eLedgerCare-Speed/WP-0119/edge/bytes119.py"
git show "$policy:docs/research/WP-0119/bytes119.py" | cmp - "$file"
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0119/challenge119.py --policy "$file"
git status --short --branch
```

The two-file diff and manifest checks passed. A separate isolated Python check confirmed the mixed whitespace and decimal header, replacement encoding and all four `archived` receipts. The archive matched /004 byte for byte with SHA-256 `5728bf310742cdf6047b8c1dd4615397ae32e6c81458db08e98a6ed6fab6aab4`. Classification totals were 1,166,583 complete, 99,052 unknown and 96,793 impossible. The calls include repeated inputs under different checks, all 1,112,064 scalar values and 17,651 distinct proper nonempty scalar prefixes. The checkout remained clean.

All four constructed placement checks had exact text and both expected copies of 701. A passed moved and failed aligned. The constructed B passed aligned and failed moved. Both same-page copy probes failed scoring as intended. A second 701 alone escaped the three-copy ID check and was caught by text. Three consecutive copies gave a loop starting at 149 with period 42.

## Review map

Inspect the [challenge diff](https://github.com/jackgumpe/eledgercare/compare/173ea4aaf97e075be9445ccff68ae3117ca7d79c...3c9411e063f24da2e03b627e73b7e1f6421faebf), [/004 source](https://github.com/jackgumpe/eledgercare/blob/ed7fdf828a78bdb495834257833f05030bfefd1b/docs/research/WP-0119/bytes119.py) and the [reasoning](../../../research/WP-0119/challenges.md). The frozen checkout includes the unchanged [selector](https://github.com/jackgumpe/eledgercare/blob/e0992c71c69f808e65256ccb592d93e42f348d23/docs/research/WP-0118/policy118.py), [scorer](https://github.com/jackgumpe/eledgercare/blob/98ae703a802ffc5e1753043e1791c78ff346ba06/docs/research/WP-0118/grade118.py) and [byte receipt](https://github.com/jackgumpe/eledgercare/blob/d36df0bc6a594a9efed2f44aa3ed4cd4967a4148/docs/coordination/WP-0118/byte-parts.json).

## Risks, disagreements, and unfinished work

No classifier disagreement emerged. Short exhaustive byte checks and selected longer fragments leave arbitrary concatenations open. The native control must demonstrate a distinct following block at the actual repeated key and displacement by the space ban. A winning old coordinate must then be displaced on A’s own path before attributing harm to that next ban. A new spelling can still recover it. Neither live generation nor tokenizer extraction was assigned to me.

## Handoff

Return both local commits for unchanged chair publication. Remote confirmation is pending. Source and runtime review /001 and independent evidence review /002 remain outstanding.
