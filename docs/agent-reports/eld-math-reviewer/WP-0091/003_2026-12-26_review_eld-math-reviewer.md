# WP-0091 / 003 · Independent reconstruction of memory growth

**Accepted at `63ed78149d81387caa8f8f7eb4e5d544124f1388`.** No blocker found and no correction requested. Both stream caching and private graph pools drive the 58 MiB climb, while one persistent set holds Torch reservation flat across 39 short replays and final disposal. This is an independent review of work I did not author.

## Offline checks and raw reconstruction

[check.py](../../../research/WP-0091/check.py) passed all three offline test groups across 138 slots. [report.py](../../../research/WP-0091/report.py) verified every sealed hash and printed `138 valid slots stream plus capture`, with `F` at 32 streams (`2048.0 MiB`), `S` at 1 (`994.0 MiB`), `P` at 1 (`58.0 MiB`, `flat after first True`), `0` retries, and `0` survivors.

Raw receipts independently confirm every figure to the byte. Each worker exits warm-up at `7,480,541,184` B (`7,134 MiB`). All nine eager controls and all inter-slot gaps show `0` B delta, `0` retries, and `0` survivors. Unseen streams plus twelve-graph sets add `a=60,817,408` B (`58 MiB`) and repeated recaptures add `b=25,165,824` B (`24 MiB`), giving `h=a-b=35,651,584` B (`34 MiB`) per unseen handle. Under `T=hU+bB`, `F` (`U=32`, `B=40`) yields `2,048 MiB`, `S` (`U=1`, `B=40`) `994 MiB`, and `P` (`U=1`, `B=1`) `58 MiB`, matching raw entry-to-exit reserved bytes across slots `3`–`42` (`9,628,024,832` B), `49`–`88` (`8,522,825,728` B), and `95`–`134` (`7,541,358,592` B) minus `7,480,541,184` B.

## Recurrence, ownership, and final P disposal

**First recurring handle (slot 35).** In [trace-35.json](../../../research/WP-0091/evidence/trace-35.json), `F` call 33 reuses `side=1` (first in `trace-3.json`), builds pools `385`–`396`, logs `2,520` visits, and disposes (`remaining=0`). In [memory-35.json](../../../research/WP-0091/evidence/memory-35.json), entry reserved is `9,426,698,240` B (matching `memory-34.json`). Live, ordinary `[1,0]` reuses two segments (`33,597,440` allocated, `2,054,144` inactive, `34 MiB`, zero new ordinary bytes), while twelve private pools `[1,385..396]` each add `2,097,152` B (`1,024` allocated, `2,096,128` inactive, `24 MiB`). Exit reserved is `9,451,864,064` B (`+24 MiB`), wholly idle, `72` refs, `0` alive, `0` retries. `observations.json` shifts from `+58` to `+24 MiB` steps here.

**Pools and final P release.** Every `34 MiB` stream step lives in ordinary `[s,0]` and is reused on repeat, while every `24 MiB` capture step sits in twelve private pools `[s,p]` left idle after `graph.reset()`. Weak refs read `72` live and `0` after disposal. In [memory-134.json](../../../research/WP-0091/evidence/memory-134.json) (`trace-134.json` counts `[8400]*12`, `remaining=0`), `reserved` stays `7,541,358,592` B across `before`, `live`, `released`, and `after` (no drift or release jump). Live `allocated` drops `33,622,016` B across disposal (`6,853,652,480` to `6,820,030,464` B) and unwinds to `6,819,699,200` B (`0` alive, `0` retries), leaving `34 MiB` idle in `[1,0]` and `24 MiB` in `[1,1..12]`.

## Parity, guards, and claim bounds

Each policy returns `100,800` main pairs with exact stock hashes. Dense-first diagnostics (slots `44`–`45`, `90`–`91`, `136`–`137`) compare `37,056` pairs and recheck `37,044` across `w02`-to-`w09`, match WP-0090 digests, and follow `34/24` (`+24 MiB` on recurring `F` `side=9` and `S` `side=1`, `+58 MiB` on unseen `P` `side=2` in `memory-136.json`). Serial workers (`875809`, `878558`, `881185`) exited `0` with zero foreign compute, `1,736.39 s` total (`<=4,800 s`), `9,206 MiB` peak reserved (`<=12 GiB`), `12,862,779,392` B free disk (`>=10 GiB`), `11,075,297` B series size (`<=96 MiB`), unchanged weights, retired processes, and returned lock in [return.json](../../../research/WP-0091/evidence/return.json).

**Nonblocking limits.** Attribution holds only for this single fixed-order series on pinned synthetic inputs (`w09`, `w02`). Timing is descriptive, `P` omits an eager check against resident graphs, weak refs cover only 72 tracked Python objects, Torch reservation excludes driver graph memory, and short-page flatness does not bound arbitrary future shapes.

## Record

- Report `docs/agent-reports/eld-math-reviewer/WP-0091/003_2026-12-26_review_eld-math-reviewer.md` · [reservation](../../../../INDEX.md#wp-0091--linux-graph-lifetime-and-allocator-growth) · review · eld-math-reviewer · 2026-12-26T02:49:16Z · accepted.
- Antigravity CLI, requested Gemini 4 Neon at `xhigh`, provider session recorded by chair, actual effort and metering unexposed.
- jackgumpe/eledgercare, `review/wp-0091-replay`, `/dev/shm/eld-wp0091-01a2949b/w091-gemini`, base `15984bc9c444226edf8f6dee8cb8c3055d440dbd`, HEAD `63ed78149d81387caa8f8f7eb4e5d544124f1388` (clean), source `ca962d9eb3293e688952b52c4ae0124b4c342772`, [/001](../../eld-rd-carbon/WP-0091/001_2026-12-26_research_eld-rd-carbon.md), [/002](../../eld-owner-probe/WP-0091/002_2026-12-26_review_eld-owner-probe.md), release `f6e0e4923a906631e086160b87527c5dd9477f63`.
- **Supplied.** Routing, reservation, assignment, [plan](../../../coordination/WP-0091/plan.md), design, `/001`, `/002`, six source files.
- **Performed.** Exact standalone `date -u`, `git status --short --branch`, `git rev-parse HEAD`, `python3 -I -B docs/research/WP-0091/check.py`, `python3 -I -B docs/research/WP-0091/report.py --brief`. Inspected `check.py`, manifests, lifecycle receipts, raw `memory-*`, `trace-*`, `time-*`, `observations.json`, and WP-0090 traces.
- **Not run.** No GPU, model, host, or write work. Zero denials, zero blockers. Next owner eld-coordinator for `/004`, verbatim publication, and remote receipt.
