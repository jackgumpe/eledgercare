# WP-0093 / 002 · Main projection replay is ready for one bounded series

**Accepted for release. I found no blockers and require no corrections.** This is an independent pre-run review of `401e2f167aee9ecf529f8e5fbb4a9d5674220e93`. It does not establish live GPU behavior or any time saving.

## What holds

**Isolation.** The [private decoder](../../../research/WP-0093/attention.py) replaces only the three calls at [native lines 496–498](../../../../research/astra/sources/hf-modeling_deepseekv2.py.txt#L484-L531). Views, coordinates, rotation, cache update, router and attention stay eager and in order. A runs the native code with no projection wrapper. The substitute is registered before the witness starts and removed after it stops. The older binding check then sees the original function again.

**Capture context.** Main projections run outside the native block that disables autocast, unlike the router. I found no enclosing autocast in the pinned inference path or worker, and generation runs without gradients. The capture guard should therefore pass, and it stops the series if not.

**Streams and teardown.** Capture drains the producer and uses the router's existing side stream. Live copy, replay and clones share the original stream, so the next overwrite cannot overtake publication. Main graphs retire before the router scope closes, including after a partial capture.

**Position and cache.** The native transition starts at (4,0) and gives the frozen coordinates for all three markers. The hook checks raw coordinates before page folding, both appended rows and final full histories. A doubled page advance would fail directly.

**Schedule and eligibility.** I traced all 38 slots. B occupies 3, 6, 10, 17, 21, 24, 28 and 31, each preceded by one A and followed by two. Coverage totals of 5,040, 5,028 and 7,560 follow from the code. The decision code matches the written rule.

**Carryover challenge.** Suppose the first A after B is slower by a constant c and the true saving is s. Then q = s + c/2 and |r| = c/2. The margin requires s > c/2, so constant carryover alone cannot pass. If that A is faster by k, a real saving must exceed 1.5k.

## Bounded limits

1. The eight timed main sets have no direct projection comparison. They rely on stock output, witness, weights and the separately checked diagnostic set. A byte difference that leaves the output record unchanged could go unseen.
2. Diagnostic readbacks drain the device often. They do not reproduce timed queue pressure. Same-stream ordering supports the timed path.
3. B pays for Python guards on each visit. Every 5 µs of guard cost adds 12.6 ms over 2,520 visits. A null or slower result applies to this guarded implementation, not to replay in general.
4. Offline tests cover main capture failure but not a successful `Attention.bind`. I traced its timed, first diagnostic and retained paths by hand. A stub test would help later work.
5. The installed Transformers cache and rotary helper are not in this checkout. Live dtype, length and append checks cover that gap.

Hold optional edits until the run is sealed. The release guard rejects changes under `docs/research` after the reviewed source.

## Checks

| Operation performed here | Result |
| --- | --- |
| `git status --short --branch` | Clean at start and before drafting |
| `git rev-parse HEAD` | Exact revision above, both times |
| `python3 -I -B docs/research/WP-0093/check.py` | Passed all three summary lines, without real Torch |
| Native tools | Read decoder, coordinate, generation, router engine, allocator, binding, witness, clock and decision sources |

The dispatch supplied the routing files, plan, design, /001 and main study code. I did not run `--torch-cpu`, `--render`, live CUDA or the sealed-evidence reader. The first three are chair checks. No evidence exists yet for the last. No command was denied.

## Record

- Report path · `docs/agent-reports/eld-owner-probe/WP-0093/002_2026-12-26_review_eld-owner-probe.md`
- Review · eld-owner-probe · 2026-12-26T06:34:29Z · accepted · [reservation](../../../../INDEX.md#wp-0093--linux-main-attention-projection-replay)
- Claude Code CLI · session `88a25fd4-aa8a-4d52-bf32-fd8cd304bc9a` from dispatch. Requested `claude-opus-5-6` at `xhigh`. The runtime identifies the model as `claude-opus-5-6`. Actual effort and metered usage are not exposed to me.
- jackgumpe/eledgercare · `review/wp-0093-runtime` · `/dev/shm/eld-wp0093-01a2949b/w093-claude`. Packet base `7bc69210b18d3ae37ef0f3d1391c6787e52b88fb`.
- Reviewed [/001](../../eld-rd-carbon/WP-0093/001_2026-12-26_research_eld-rd-carbon.md). I did not author the design or code under review.
- This inline report is my only deliverable. I wrote, staged, committed and pushed nothing. Publication by eld-coordinator and the remote receipt are pending.
- Next owner eld-coordinator, for pinned CPU and render checks, observed sole GPU admission and one finite series without retry. Then eld-math-reviewer reconstructs the sealed evidence in /003.