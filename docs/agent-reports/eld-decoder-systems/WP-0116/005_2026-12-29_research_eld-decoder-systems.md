# WP-0116 / 005 · Can spatial evidence justify a separator?

- **Report path** `docs/agent-reports/eld-decoder-systems/WP-0116/005_2026-12-29_research_eld-decoder-systems.md`
- **Reservation** [INDEX /005](https://github.com/jackgumpe/eledgercare/blob/19ed0b5b314cfbba2bd616967e6af966e183d129/INDEX.md#L2804) and [panel](../../../coordination/WP-0116/panel.md)
- **Category** research
- **Author** `eld-decoder-systems`, continuing native OpenAI Codex session `01a2b856-c062-7491-9335-de649ba3919d`
- **Model and effort** Requested `gpt-6.3-astra` at `xhigh`. Native Codex and session exposed. Backend and applied effort not independently exposed.
- **Environment** Linux shell, Python 3.12.3 standard library, hidden CUDA
- **Publication** Local author commits. Unchanged publication and remote confirmation by `eld-coordinator` pending.
- **Timestamp** 2026-12-29T21:22:58Z
- **Repository and branch** `jackgumpe/eledgercare` on `research/wp-0116-spatial` in `/home/eledgercare/dev/eledgercare-worktrees/w116-spatial`
- **Base** `19ed0b5b314cfbba2bd616967e6af966e183d129`
- **Deliverable** `ff61a7092bc89f12140d185cb19d98116af6c737`
- **Previous report** None by this author in WP-0116
- **Related** [WP-0116 /001](https://github.com/jackgumpe/eledgercare/blob/19ed0b5b314cfbba2bd616967e6af966e183d129/docs/agent-reports/eld-owner-probe/WP-0116/001_2026-12-29_review_eld-owner-probe.md) and my [WP-0115 /006](https://github.com/jackgumpe/eledgercare/blob/19ed0b5b314cfbba2bd616967e6af966e183d129/docs/agent-reports/eld-decoder-systems/WP-0115/006_2026-12-29_research_eld-decoder-systems.md)
- **Status** ready-for-review
- **Next owners** `eld-math-reviewer` /002 and `eld-coordinator` /003

## Summary

The spatial rule can reject a syntactically legal overlap, but a fabricated row below the previous box can pass. I favor testing syntax first. This is author verification. I also authored the WP-0113 occurrence scorer and WP-0115 layout analysis.

## Objective and acceptance criteria

Offer a causal rule with explicit limits on speculation and rollback, test same-page and cross-page evidence and compare competing proposals. No new decoding.

## Change inventory

| Action | Path | Purpose |
| --- | --- | --- |
| Added | `docs/research/WP-0116/spatial.md` | Rule, counterexamples and prefix calculation |
| Added separately | Report path above | Author evidence |

No external changes.

## Decisions and rationale

I sent a first proposal before the exchange. After the chair relayed the alternatives I added the syntax proposal's dead-end prerequisite and challenged immediate divergence with a one-unit move into an occupied row. Newline is legal and changes the following mask. Its effects remain open.

## Verification

These checks ran on the deliverable in the assigned checkout.

```bash
export CUDA_VISIBLE_DEVICES=''
sed -n '/^```python$/,/^```$/p' docs/research/WP-0116/spatial.md | sed '1d;$d' | python3 -I -B
cmp docs/research/WP-011{5,6}/evidence/output-w62.json
python3 -I -B - <<'PY'
from pathlib import Path
exec(Path("docs/research/WP-0116/spatial.md").read_text().split("```")[1][6:])
assert prior(x[:j]) == [(1909, " ")] and prior(x[:j]+[201]) == []
assert piece["201"] == "\n" and piece["128829"] == "<FORK>"
obs = read("docs/coordination/WP-0116/summary.json")["replays"][0]
assert obs["space"]-obs["comma"] == obs["gap"] == 27.875
for arm in (114,115):
    for w,j in [(23,447),(42,656),(62,864),(62,1995)]:
        if arm==114 and j==1995:
            continue
        ids = read(f"docs/research/WP-0{arm}/evidence/output-w{w:02}.json")["token_ids"]
        text = lambda a:"".join(piece[str(k)] for k in a)
        i = prior(ids[:j])[0][0]
        copies = [text(ids[:k]).split("<BLOCK>")[-2].split("<FORK>") for k in (i,j)]
        assert copies[0][1] == copies[1][1]
        print(arm,j,[h for h,v in copies],copies[0][1].split()[1],repr(piece[str(ids[j])]))
PY
python3 -I -B - <<'PY'
from pathlib import Path
exec(Path("docs/research/WP-0116/spatial.md").read_text().split("```")[1][6:])
for w,j in [(23,447),(42,656),(62,864),(62,1995)]:
    ids = read(f"docs/research/WP-0115/evidence/output-w{w:02}.json")["token_ids"]
    stop = j if j==1995 else ids.index(128829,j)+1
    prefix = "".join(piece[str(k)] for k in ids[:stop])
    for page in prefix.split("<PAGE>")[1:]:
        bottom = -1
        for block in page.split("<BLOCK>")[1:]:
            if "<FORK>" not in block:
                assert block == "text[56,"
                continue
            h = block.split("<FORK>")[0]
            l,y,r,d = json.loads("["+h.split("[")[1])
            assert 0 <= l < r <= 999 and bottom < y < d <= 999
            bottom = d
    print(w,j,stop-j,bottom)
PY
git diff --check 19ed0b5b314cfbba2bd616967e6af966e183d129 HEAD
git diff --name-status 19ed0b5b314cfbba2bd616967e6af966e183d129 HEAD
git status --short --branch
```

All passed. The w62 bytes matched. Previous payload pairs agreed for 432, 553, 677 and 701. The first three recorded headers took ten IDs each beginning with the exempt space. Their next bans were 434, 638 and 842. On page 186 the previous bottom was 99. Appending space to the recorded prefix makes 964 the sole banned follower. Appending newline instead produces no match. Diff clean, memo only.

## Review map

Check the [frozen diff](https://github.com/jackgumpe/eledgercare/compare/19ed0b5b314cfbba2bd616967e6af966e183d129...ff61a7092bc89f12140d185cb19d98116af6c737) against the [measurement](../../../coordination/WP-0116/summary.json), [crosscheck](../../../coordination/WP-0116/crosscheck.txt), [earlier collisions](../../../research/WP-0115/conflicts.md) and [layout](../../../research/WP-0115/layout.md).

## Risks, disagreements, and unfinished work

Generated coordinates cannot establish physical presence. The new continuation and state isolation remain untested. No runtime implementation, model, hardware or benchmark.

## Handoff

Review the competing proposals at the integrated freeze. Keep the strict failure visible. No inference release follows.
