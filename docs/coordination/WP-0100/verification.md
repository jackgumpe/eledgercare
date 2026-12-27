# WP-0100 verification notes

The [first control](../../research/WP-0100/findings.md) and [restored startup](../../research/WP-0100/primed/findings.md) have separate frozen sources, launches and records. The unwarmed service returned at revision `558ae9da7750f0b6ce176a6e69ffafabf9046199`. The chair checked the process IDs, service, lock and device, then repeated the installation, checkpoint and raster checks before proposing the amendment. The second service was bound only after [independent recheck](primed/source-review.json). The original failure stays in the record.

| Check | Unwarmed | Stock startup and fixtures |
| --- | --- | --- |
| Frozen candidate | `3226a3e71bc4fbd667cef591a59baef816e858a5` | `0db80460c388d076b501c221158731b675b07340` |
| Launch | [One series](release.json) | [Different service and output root](primed/release.json) |
| Terminal | [1 control of 9, no pairs](../../research/WP-0100/evidence/terminal.json) | [9 of 9 plus the separate startup](../../research/WP-0100/primed/evidence/terminal.json) |
| Service interval from supervisor opening through terminal | 35.287 s | 117.393 s |
| Maximum observed GPU use by worker | 7,528 MiB | 8,012 MiB |
| Lowest observed free filesystem space | 13,308,030,976 bytes | 13,282,709,504 bytes |
| Return receipt | [17 samples](../../research/WP-0100/evidence/return.json) | [57 samples](../../research/WP-0100/primed/evidence/return.json) |

Service intervals include different numbers of calls, cold loading, hashing and checks. They do not estimate decode latency. In the second series the Torch reserved peak per w09 request rose from 7,192 to 7,656 MiB in 58 MiB steps. This design created a new graph set and stream each time. [WP-0091](../../research/WP-0091/findings.md) measured an increment of that size for that policy. These peaks do not isolate its components or establish unbounded growth. Keep the lifetime fixed in a cost comparison.

## Before and after

Both [release objects](release.json) and [the amended binding](primed/release.json) preserve operational commands under `operations`. Each worker ran offline from read-only inputs with new caches. Compare the earlier full reference with the WP-0092 saved object and check the second startup record against WP-0098. Both checks passed. Both post-run CPU captures matched the WP-0066 installation, checkpoint and notices and WP-0098 synthetic raster manifest. No Git change to the transaction, observer, schedule or verdict between live studies.

```sh
git diff --exit-code 3226a3e71bc4fbd667cef591a59baef816e858a5 0db80460c388d076b501c221158731b675b07340 -- docs/research/WP-0100/{transaction,probe,judgment,design}.py
python3 -I -B docs/research/WP-0097/verifier/check.py
python3 -I -B docs/research/WP-0100/control.py
python3 -I -B docs/research/WP-0100/check.py
python3 -I -B docs/research/WP-0100/recount.py
python3 -I -B docs/research/WP-0100/primed/recount.py
```

The first source review noted that lexicographic key order need not give the earliest mismatch. We compared saved choices in numeric order and compared the two initial controls' score digests directly. [Recheck /005](../../agent-reports/eld-owner-probe/WP-0100/005_2026-12-27_review_eld-owner-probe.md) raised a question about startup polling. The [actual supervisor](../../research/WP-0100/page_lease.py#L213) calls the 420-second test while warming and then calls the 600-second startup test unconditionally when the slot stamp is absent. The offline checks below allowed 600, rejected 601 for startup and rejected 431 for a warm-up starting at 10. A polling check is sampled. No claim of instantaneous enforcement.

```sh
python3 -I -B - <<'PY'
import sys
sys.path.insert(0,'docs/research/WP-0100')
import page_lease as p
for started,warm,check_at in ((0,300,600),(0,300,601),(0,10,431)):
 try:
  p.deadline(0,check_at*p.SECOND,warm*p.SECOND,started*p.SECOND)
  p.deadline(0,check_at*p.SECOND,None,started*p.SECOND)
  print(check_at,"allowed")
 except RuntimeError as e:print(check_at,str(e))
PY
```

## Can the comparison detect a stale page when the text is identical?

Yes for the following in-memory mutations of the observed rejection record. In turn, substitute just one layer's discarded rotary digest for its retained digest. All twelve checks reported the affected field and layer. No evidence file changed. This tests the reader's sensitivity to recorded differences. The separate [symbolic test](../../research/WP-0100/control.md) tests generation of an erroneous state.

```sh
python3 -I -B - <<'PY'
from copy import deepcopy
from pathlib import Path
import json, sys
here = Path('docs/research/WP-0100')
sys.path.insert(0,str(here))
from judgment import judge
read = lambda p:json.loads(p.read_bytes())
ref = read(here.parent/'WP-0092/evidence/output-25.json')
trial = lambda i:read(here/f'primed/evidence/trial-{i}.json')
base, negative = trial(0)['retained'],trial(3)
assert judge(3,negative,base,ref) is None
for i in range(12):
    bad = deepcopy(negative)
    bad['retained']['rows']['70']['state'][i]['rotary'] = bad['staged']['state'][i]['rotary']
    assert bad['retained']['choices'] == base['choices']
    assert bad['retained']['streamed'] == base['streamed']
    assert judge(3,bad,base,ref)==f'retained/rows/70/state/{i}/rotary'
print('All 12 single-layer stale rotary digests detected with unchanged choices and streaming')
PY
```

The LLA preview was advisory. The sketch named the speculative page switch as the hazard. The following planning input treated the state and accounting questions as covered by the assigned investigator, challenger and two reserved reviewers. It suggested no other starts and had no resource effects. These checks confer no authority.

```sh
echo '{"idea":"Precompute two cached hidden rows using a supplied guess and commit only the verified prefix.","risk":"An incorrect speculative page switch could outlive discarded tokens in a layer cache.","test":"Check page and router histories against a serial rebuild before and after rejecting PAGE at t=69."}' | python3 -I -B research/workspace-lla/lla.py sketch
echo '{"spent":2,"gaps":["transition","work"],"covered":["transition","work"]}' | python3 -I -B research/workspace-lla/lla.py plan
```

The [brief](../../research/WP-0100/brief.pdf) was built with `python3 -I -B docs/coordination/WP-0100/brief.py` using the earlier local Typst 0.14.9 package. Rebuilding reproduced the same SHA-256. Both rendered pages and all three pinned links were checked.
