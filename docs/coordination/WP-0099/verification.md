# What the chair verified

The [executable preview](../../../research/workspace-lla/README.md) and [working agreement](../../../research/workspace-lla/MODULE.md) are frozen at `20d1b9e911e165b21ee62edfe0ca27c3420acc83`. This is local research tooling. It can be evaluated without model weights, customer data, devices, online services or new Python packages. The command requires Linux with libseccomp. No real agent is launched by the module.

## Revising the prototype

- [First revision](https://github.com/jackgumpe/eledgercare/tree/3b6c712fc12d03547746784172ec0447d9f57cfb/research/workspace-lla) passed the initial 14 tests. On that revision I reproduced both /005 failures with an original investigator in the child math seat and by reducing the redesign loss count from one to zero. The first returned to the chair and the other looked promising.
- [Paired case revision](https://github.com/jackgumpe/eledgercare/tree/c55224350cc2a5dff2fb98ffd20b390863f3bcd1/research/workspace-lla) passed 16 tests. The /008 recheck accepted the fixes. On that revision I reproduced /006 with a parent having four starts and two outstanding seats. A same-author child with a new panel passed with eight commitments. A fresh author made nine. A response count cannot represent cost or a reservation.
- [Final revision](https://github.com/jackgumpe/eledgercare/tree/20d1b9e911e165b21ee62edfe0ca27c3420acc83/research/workspace-lla) passed all [18 tests](tests.txt). The test of the joint budget crosses four prior spend levels, three response counts, two author configurations and four proposed successor charges. It rejects both overspends. The [linked example](lineage.json) carries all three original commitments and adds two reserved seats.

## Reproduction from the product root

Use the final revision for all commands. Python 3.12.3 on Linux. The invoked CPU programs are independent of production projects.

```sh
cd research/workspace-lla
python3 -I -B test_lla.py
python3 -I -B lla.py demo
python3 -I -B lla.py probe
python3 -I -B examples/link.py | python3 -I -B lla.py lineage
cd ../..
python3 -I -B docs/research/WP-0097/verifier/check.py
python3 -I -B docs/coordination/WP-0098/recount.py
```

After publication, `sha256sum -c ../../docs/coordination/WP-0099/SHA256SUMS` from the module checks the final files. [Demo](demo.json) · [Probe](probe.json) · [Recount](replay.txt). I ran the Python snippets in the two native proposals after inspection. Both the two-bank example and the held-resource example passed. The verifier script reconstructed the seven relevant cases, with the wrong marker producing page two at position 896. The prior event reader checked 15,450 choices and four helper exits.

To check the two numerical cards directly, the following extracts only the saved sufficient counts. The first set of columns in the suffix report gives D, R, S, B and H at zero-based numeric indices 1, 5, 6, 7 and 9. The second check excludes each prompt record.

```sh
python3 -I -B - <<'PY'
from pathlib import Path
import json
reports = Path("docs/research")
lines = (reports / "WP-0097/proposals/results.txt").read_text().splitlines()
records = [list(map(int, s.split()[2:14])) for s in lines if s.startswith("suffix  w")]
assert len(records) == 16
d, r, s, b, h = (sum(v[i] for v in records) for i in (1, 5, 6, 7, 9))
assert (d, r, s, b, h) == (6105, 4477, 2032, 2445, 1628)
assert d - h == r and s + 2 * b == 6922
early = []
for slot in (3, 8):
    log = json.loads((reports / f"WP-0098/evidence/history-{slot}.json").read_bytes())
    assert log["arm"] == "H"
    early.extend(log["records"][1:])
assert len(early) == 3088 and all(x["polled"] == x["available"] for x in early)
PY
```

## Limits of the handoff

All four example input digests match their source files. I archived the [15 frozen files](SHA256SUMS) plus a manifest, extracted them to a new directory and ran all 18 tests there. All hashes matched. The demo and lineage output matched the repository byte for byte. Standalone sketch, plan and four case input redirects succeeded. The [limit checks](snapshot-limits.txt) confirm /010. Two separately submitted children can each consume five commitments in a standalone snapshot. Only a durable coordinator can prevent spending the same capacity twice. A failed baseline can also permit a promising screen, while its case remains explicitly named. Check original evidence before relying on a result.

An early attempt to use a separate namespace failed at loopback setup. No system setting was changed. The checker starts in a trusted environment, applies resource limits and a system call filter before reading input, and refuses setup failures. Its probe observed four denied operations. This is a restriction on a specific data-only program. The [kernel documentation](https://docs.kernel.org/userspace-api/seccomp_filter.html) explains why a filter alone cannot isolate arbitrary workloads. No general agent runner or shared host policy was installed.

## Additional chair check of paired cases

On the same frozen revision I enumerated three planned cases. Each redesign case has one missing state and sixteen returned pairs of correct, incorrect, failed or abstained outputs, for 17³ = 4,913 records. For complete records, the proposed set of correct IDs must strictly contain the original set for a promising screen. Otherwise a gain is absent or a regression is present. The separate exact exercise tested 2 × 5³ = 250 cases including both control states. All matched. These checks supply a different counting procedure from the same chair, with no independent authorship claim.

Run this snippet with `python3 -I -B -` from the repository root. It exercises the pure profile directly. The CLI tests separately cover process restrictions.

```python
from hashlib import sha256
from itertools import product
from pathlib import Path
import sys

sys.path.insert(0,str(Path("research/workspace-lla").resolve()))
from policy import evaluate

yes,no = (sha256(s).hexdigest() for s in (b"yes",b"no"))
possible = [yes,no,None,"abstain"]
variants = [()] + list(product(possible,repeat=2))
ids = ["a","b","c"]
n = 0
for batch in product(variants,repeat=3):
    data = {"target":"three known labels", "planned":dict.fromkeys(ids,yes),
            "rows":{i:dict(baseline=row[0],proposed=row[1]) for i,row in zip(ids,batch) if row}}
    summary,_,_ = evaluate(dict(mode="redesign",observation=data))
    baseline = {i for i,row in zip(ids,batch) if row and row[0]==yes}
    trial = {i for i,row in zip(ids,batch) if row and row[1]==yes}
    expected = "incomplete" if () in batch else "promising" if trial > baseline else "park"
    assert summary["screen"] == expected
    assert (summary["baseline_correct"],summary["proposed_correct"]) == (len(baseline),len(trial))
    assert set(summary["gains"]) == trial-baseline and set(summary["losses"]) == baseline-trial
    for j,prefix in enumerate(("baseline","proposed")):
        for value,suffix in [(None,"failures"),("abstain","abstentions")]:
            assert summary[prefix+"_"+suffix] == [i for i,row in zip(ids,batch) if row and row[j]==value]
    n+=1
print(n,"three-case comparisons checked by set inclusion")
n=0
for stable in (False,True):
    for batch in product(possible+["missing"],repeat=3):
        data = {"controls_stable":stable, "planned":dict.fromkeys(ids,yes),
                "rows":{i:dict(proposed=row) for i,row in zip(ids,batch) if row!="missing"}}
        summary,_,_ = evaluate(dict(mode="exact",observation=data))
        expected = ("inconclusive" if not stable else "counterexample" if no in batch else
                    "finite agreement" if set(batch)=={yes} else "incomplete")
        assert summary["result"] == expected
        n+=1
print(n,"three-case exactness states checked")
```
