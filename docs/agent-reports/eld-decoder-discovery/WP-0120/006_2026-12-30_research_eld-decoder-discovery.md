# WP-0120 / 006 · A separate reading of the restarted header

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0120/006_2026-12-30_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/4bb188d0e4afaf5bc85439180776d75a3fa5325f/INDEX.md#L2859) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Chair publication unchanged pending. |
| Timestamp | 2026-12-30T01:05:42Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0120-edge` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w120-edge` |
| Base revision | `4bb188d0e4afaf5bc85439180776d75a3fa5325f` |
| Deliverable revision | `b96afe1355bf920c5de49fe8a3bf5594c6c9486c` |
| Previous report | None in WP-0120 |
| Related reports | I authored [WP-0119 /006](https://github.com/jackgumpe/eledgercare/blob/76e5d52c1ef3278eb6f2ad6bae2af1d8c9fa9e60/docs/agent-reports/eld-decoder-discovery/WP-0119/006_2026-12-30_research_eld-decoder-discovery.md), WP-0118 /006, WP-0117 /006, WP-0116 /006, WP-0115 /007, WP-0113 /003 and WP-0105 through WP-0112 /003. |
| Status | ready-for-review |
| Next owners | eld-owner-probe /001 then eld-math-reviewer /002 and chair /003 |

## Summary

B's generated result remains four of six orders in each short window. After B stopped, I tested a reversible view omitting only the second identical opening. The existing page reader and scorer accepted all six orders in each view. This is an exploratory author check on the very failures that prompted the proposal. No generated pass, policy adoption or independent acceptance follows.

## Objective and acceptance criteria

The [assignment](../../../coordination/WP-0120/assignment.md) asks for a distinct alternative, challenges to both defaults, the earlier real success as a control and a boundary on conclusions from recorded histories. Separate raw evidence from all proposed readings. Audit every 35-ID repetition, both occurrences of 701, the placement of 703, stale legal geometry and copied payloads. Use no reference field to select the reading.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0120/alternatives120.py` | deletion, projected, repeated, prior, compare, attacks and seams |
| Added | `docs/research/WP-0120/alternatives.md` | Choice, proof, results, limitations and discriminating tests |
| Added later | `docs/agent-reports/eld-decoder-discovery/WP-0120/006_2026-12-30_research_eld-decoder-discovery.md` | Author verification and handoff |

All alternate strings and ID slices existed in memory. No external files, historical edits, model, device, tokenizer, new package, network operation or push.

## Decisions and rationale

I favor a separate diagnostic reading for offline study. The strongest rival is a one-step restart monitor and I would test it first if the objective specifically requires better generated output. Immediate digit selection risks changing the earlier successful two-space choice. The monitor would change an unblocked selection. Both remain vulnerable to later restart, stale geometry and repeated content. The diagnostic observes a completed path, but can only address a narrow pattern of exact duplication. Keep A as comparator.

## Verification

The checkout began clean. I verified both prior manifests and inspected the returned events. The initial frozen implementation and memo at `f5e4c484d4f2eb72a13a152bd40f4674908dcef1` passed the diff, manifest and standalone checks below with its HEAD pin. I then added the exact findings and regression assertions on boxes and repeated IDs. The commands below ran on that final revision. At integration first confirm the same source bytes before adapting the HEAD assertion.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
set -eo pipefail
base=4bb188d0e4afaf5bc85439180776d75a3fa5325f
test "$(git rev-parse HEAD)" = b96afe1355bf920c5de49fe8a3bf5594c6c9486c
git diff --check "$base" HEAD
git diff --name-status "$base" HEAD
sha256sum --quiet -c docs/coordination/WP-0119/offline-inputs.sha256
sha256sum --quiet -c docs/coordination/WP-0119/SHA256SUMS
CUDA_VISIBLE_DEVICES='' python3 -I -B docs/research/WP-0120/alternatives120.py
git status -sb
python3 -I -B - <<'PY'
import sys
sys.path.insert(0, 'docs/research/WP-0120')
import alternatives120 as a
checked = 0
for slot in (3, 5):
    original, events = a.history(119, slot)
    x = original["token_ids"]
    for left, right in ((0, 0), (197, 202), (191, 196), (191, 197)):
        seq = x[:left] + x[right:]
        hits = []
        for j in range(34, len(seq)):
            checked += 1
            earlier = [i for i in a.grade.p.matches(seq[:j]) if seq[i] == seq[j]]
            if earlier:
                hits.append((max(earlier), j, seq[j]))
        assert hits == a.repeated(seq)
    assert a.history(119, slot) == (original, events)
assert checked == 2768
print(checked, "end positions agree with the unchanged guard matcher")
PY
```

The diff and both manifests passed, covering 445 offline entries and 93 packet entries. WP-0118 B retained its three page passes and all 66 original occurrences without a view. On both WP-0119 B runs raw Maple failed with `malformed token`. Cedar retained 701 and 702, Maple retained nothing and Pine retained 704 and 705. Each separate reading kept those outer pages unchanged and recovered a readable Maple with 701 and 703. The 703 top errors were −1.661 and −2.778 points in aligned and moved order.

All 2,768 end positions agreed with the unchanged mask matcher. The proposed five-ID omission created no repeat violation. Dropping the first opener with its newline instead recreated the barred space and three further violations on aligned, and the barred space alone on moved. Full coordinates, intervals and emitted IDs are in the memo. Constructed attacks exposed wrong but legal geometry, a copied 701 replacing 703, invalid restart after one digit and both local and distant repetition violations. The checkout remained clean.

## Review map

Inspect the [complete diff](https://github.com/jackgumpe/eledgercare/compare/4bb188d0e4afaf5bc85439180776d75a3fa5325f...b96afe1355bf920c5de49fe8a3bf5594c6c9486c), [memo](../../../research/WP-0120/alternatives.md), [unchanged scorer](../../../research/WP-0119/grade119.py) and [closed evidence](https://github.com/jackgumpe/eledgercare/blob/411725508bacac3a407bc06f890e4edad21159fe/docs/coordination/WP-0119/SHA256SUMS). The chair owns ranked-token measurement.

## Risks, disagreements, and unfinished work

The compact diagnostic trusts the pinned event receipt and verified archived fragments. A fresh uncertain boundary must give no view. Neither scoring a view nor checking its repetition masks determines model choices on altered histories. The method could surface incorrect content with perfect syntax, and reference checks are unavailable in ordinary use. Validate that risk on independent deliberately stale and copied restarts. No new inference, tokenizer reconstruction, deployment or performance measurement was assigned.

## Handoff

Return the two final pins to eld-coordinator for unchanged publication and moderation. Remote confirmation is pending. Source and runtime review /001 and independent evidence review /002 remain outstanding.
