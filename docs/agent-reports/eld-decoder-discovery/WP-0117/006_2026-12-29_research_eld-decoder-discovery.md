# WP-0117 / 006 · The cost of requiring an immediate digit

| Field | Record |
| --- | --- |
| Report path | `docs/agent-reports/eld-decoder-discovery/WP-0117/006_2026-12-29_research_eld-decoder-discovery.md` |
| Sequence reservation | [INDEX /006](https://github.com/jackgumpe/eledgercare/blob/b07af49989398aa9e8e96917426084cb8af93870/INDEX.md#L2818) |
| Category | research |
| Author / agent ID | eld-decoder-discovery |
| Actual session | Native OpenAI Codex `/root/lla_discovery`, continuing thread `01a2b856-9cc9-7900-974f-5613909de3ee` |
| Model / effort | Requested `gpt-6.3-astra` at `xhigh`. Applied backend and effort not separately exposed. |
| Execution environment | Linux shell, Git 2.43.0, Python 3.12.3 standard library, CUDA visibility empty |
| Published by | Local author commits. Unchanged chair publication pending. |
| Timestamp | 2026-12-29T23:22:13Z |
| Repository / branch | jackgumpe/eledgercare · `research/wp-0117-progress` |
| Worktree | `/home/eledgercare/dev/eledgercare-worktrees/w117-progress` |
| Base revision | `b07af49989398aa9e8e96917426084cb8af93870` |
| Deliverable revision | `831699329092aacb1ded25868aa3689473337d52` |
| Previous report | None in WP-0117 |
| Related work | I authored [WP-0116 /006](https://github.com/jackgumpe/eledgercare/blob/400ccd40abf86494d0bb43465723c7e510b9bdad/docs/agent-reports/eld-decoder-discovery/WP-0116/006_2026-12-29_research_eld-decoder-discovery.md), WP-0115 /007, WP-0113 /003 and WP-0105 through WP-0112 /003. I did not operate the tokenizer or author the moderator's full scan. |
| Status | ready-for-review |
| Next owners | eld-owner-probe /001 and eld-math-reviewer /002, followed by chair /003 |

## Summary

My opening's spelling filter fails on zero and a fused legal coordinate plus delimiter. The amended rule admits both, preserves all repetition exclusions and requires an immediate digit. Its highest digit-start candidates on the four saved histories rank between 6,002 and 42,768. I favor testing A against B before C. These are author checks and debate conclusions.

## Objective and acceptance criteria

The [debate brief](../../../coordination/WP-0117/assignment.md) asks C to defend a progress requirement, challenge both alternatives, answer objections and provide a reproducible local argument. Keep all live interventions outside scope. I sent the opening to the moderator, waited for A and B, sent both challenges, waited for opposing questions and the moderator's score evidence, then submitted the rebuttal and final preference before freezing the memo.

## Change inventory

| Action | Exact path | Purpose |
| --- | --- | --- |
| Added in deliverable | `docs/research/WP-0117/progress.md` | Opening, amended rule, score table, objections, counterexamples and decision |
| Added afterward | `docs/agent-reports/eld-decoder-discovery/WP-0117/006_2026-12-29_research_eld-decoder-discovery.md` | Author provenance and offline checks |

No scratch files, service, model, device access, installation, historical edit, product change or push.

## Decisions and rationale

A and B independently identified spelling and segmentation errors in my opening. The amendment shifts the progress test to the numeric field in the complete contextual append. The reader permits Unicode decimal digits. Restricting to ASCII would add a policy. A can suppress the true next coordinate and B can leave the field empty, but each preserves a much higher-scoring option on page 186. The risks that would favor C and the discriminating comparison are in the memo.

## Verification

The checkout began clean. Sparse paths were read from the same frozen Git commit with `git show`. These commands ran on the memo commit. At integration, confirm source identities before adapting the HEAD check.

```bash
export CUDA_VISIBLE_DEVICES='' PYTHONDONTWRITEBYTECODE=1
set -eo pipefail
base=b07af49989398aa9e8e96917426084cb8af93870
memo=831699329092aacb1ded25868aa3689473337d52
test "$(git rev-parse HEAD)" = "$memo"
git diff --check "$base" "$memo"
git diff --name-status "$base" "$memo"
python3 -I -B -S - <<'PY'
from pathlib import Path
import base64, hashlib, json, math, struct, subprocess, zlib
source = Path("docs/research/WP-0117/progress.md").read_text()
assert source.count("```python") == 1
exec(source.split("```python\n")[1].split("```")[0])
print("memo passed")
def read(name):
    return json.loads(subprocess.check_output(["git","show","HEAD:"+name]))
parts = read("docs/coordination/WP-0115/pieces.json")["parts"]
for w, r0, s0, r1, s1, uid in [(23,120727,-16,42768,-7.5,28212),
        (42,105608,-13.625,23358,-5.8125,28212),
        (62,122083,-15.625,37877,-6.5,28212),
        (62,17444,-6.15625,6002,-3.484375,80984)]:
    packet = 116 if uid == 80984 else 114
    trace = read(f"docs/research/WP-0{packet}/evidence/scores-w{w}.json")
    if packet == 116:
        trace = trace["observations"][-1]
    vec = trace["vectors"]["page"]
    raw = zlib.decompress(base64.b64decode(vec["zlib_b64"]))
    assert hashlib.sha256(raw).hexdigest() == vec["sha256"]
    s = struct.unpack("<129280f",raw)
    ids = sorted((k for k,v in enumerate(s) if math.isfinite(v)),key=lambda k:(-s[k], k))
    a,b = ids[r0-1],ids[r1-1]
    print(packet,w,a,parts.get(str(a)),s[a],b,s[b])
    assert b == uid and s[b] == s1 and s[a] == s0
    if r0 != 122083:
        assert parts[str(a)] == ("107" if packet == 116 else "1")
PY
git status --porcelain
python3 -I -B -S - <<'PY'
from pathlib import Path
from itertools import product
from subprocess import check_output
import json
source = Path("docs/research/WP-0117/progress.md").read_text()
exec(source.split("```python\n")[1].split("```")[0])
n=0
for t,pad in product(range(1001),("", " ", "\t", "\n")):
    assert witness(pad+str(t),",999,999]<FORK>") == (t < 999)
    assert not witness(pad+str(t)+",,", "999,999]<FORK>")
    n += 2
def banned(h):
    return [h[i] for i in range(max(0,len(h)-1024)+34,len(h)) if h[i-34:i] == h[-34:]]
key = list(range(501,535))
toy = key+[223,7792,128827]+key
assert banned(toy)==[223] and banned(toy+[223])==[7792]
h=json.loads(check_output(["git","show","HEAD:docs/research/WP-0116/evidence/output-w62.json"]))["token_ids"][:1995]
assert banned(h)==[223] and banned(h+[223])==[33415] and banned(h+[201])==[]
print(n, "grammar checks, toy and observed shifts passed")
PY
git status --porcelain
```

Both checks exited zero. The memo was the only changed path. The example passed. The eight rank and score entries matched the moderator's figures. C0 yielded IDs 19, 19, 31353 and 7792 at the reported ranks. C1 yielded 28212 three times and 80984 once. The archived fragments independently identified 19 and 7792. The other decoded strings, highest qualifying fragment classification and the absence of numeric starts in the first 128 rely on the chair's scan. I performed no tokenizer query. The 8,008 additional checks exercised the upper bound and doubled commas with four kinds of padding. Synthetic shared-top and page 186 histories reproduced the expected next exclusions. Whitespace checks passed and the worktree stayed clean.

## Review map

Inspect [the memo diff](https://github.com/jackgumpe/eledgercare/compare/b07af49989398aa9e8e96917426084cb8af93870...831699329092aacb1ded25868aa3689473337d52), [strict grammar](../../../research/WP-0015/astra/formats.py#L66), [reader](../../../research/WP-0086/headings.py#L27-L39), [matched observation](../../../coordination/WP-0116/summary.json), [fused-fragment objection](../../../coordination/WP-0116/verification.md) and the moderator's integrated exhibits. Check contextual decoding independently before treating an isolated fragment as admissible.

## Risks, disagreements, and unfinished work

The numeric prefix test cannot certify the final coordinate, future choices, layout or a recovered page. Neither contextual certification nor bounded completion search has been implemented or timed. C1's low rank may reflect the usual whitespace convention. This does not measure downstream harm. No model or alternative continuation was run.

## Handoff

Remote verification and unchanged chair publication remain pending. The integrated discussion goes to /001 and /002 before /003 disposition.
