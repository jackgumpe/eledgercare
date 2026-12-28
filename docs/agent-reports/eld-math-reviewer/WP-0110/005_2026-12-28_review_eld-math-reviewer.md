# WP-0110 / 005 · Mathematical and outcome review of down and all-projection replay

- Report path `docs/agent-reports/eld-math-reviewer/WP-0110/005_2026-12-28_review_eld-math-reviewer.md`
- Reservation [INDEX /005](../../../../INDEX.md) · Category review · Author `eld-math-reviewer`
- Route Antigravity CLI, session `60417b9e-788b-4e0c-831d-96695cab7a0b` (auto-assigned, recorded by chair). Requested `gemini-4-neon-xhigh` at `xhigh`. Running as Gemini Neon, effort requested only and actual effort not exposed.
- Timestamp 2026-12-28T18:42:53Z · Branch `review/wp-0110-outcomes` in `jackgumpe/eledgercare`
- Base and inspected revision `b8a6d4ce434774f74ee3a0e33f4af30f73469cd1` (pinned source `782eeec0b9ea847eacdc53235e74d0dd04340855`)
- Reviewed WP-0110 /004 and /007 · Publisher `eld-coordinator`, receipt pending
- Status **accepted** · Next owner `eld-coordinator`

## Disposition

**Accepted for the bounded layer-1 shadow findings.** I found no release or outcome blockers and require no corrections. Every exactness, binary, speed, interaction and memory conclusion in [findings.md](../../../research/WP-0110/findings.md) follows from [plan.md](../../../coordination/WP-0110/plan.md) and the reconstructed evidence. This session authored none of the reviewed work.

## Findings

- **Per-slot products.** [down110.py](../../../research/WP-0110/down110.py) and [compiled.json](../../../coordination/WP-0110/compiled.json) scale flat slot `q` by 896 for products and 1,280 for outputs after signed 64-bit clamping. [experiment110.py](../../../research/WP-0110/experiment110.py) joins products in `q` order. Distinct per-slot scales across shared experts in [probes110.py](../../../research/WP-0110/probes110.py) and 38,534 launches in [stores110.py](../../../research/WP-0110/stores110.py) showed zero addressing, poison or guard faults.
- **Native agreement.** Both `down` and `all` matched native across 1,474,560 probe words per arm (the old grid differed on 5 panel probes and 2,748 of 4,096 fresh triples), 471,444,480 store words, 2,466,176 guard words, 30 rejected invalid routes with valid recovery, 832 of 832 WP-0107 witnesses and 17,495 seven-stage joint and split replays.
- **Live binaries.** Both `R=1` and `R=2` launches in `trial-6` matched clean-build digests (`0839608f` PTX, `c5e44673` cubin for down and `aecd461f` PTX, `22229708` cubin upstream), closing `/004` and `/007`. [negative.py](../../../coordination/WP-0110/negative.py) rejected matched wrong cubins and upstream drift.
- **Denominators and eligibility.** Natural down exactness uses 26,641,920 words over 3,469 rows against the native-product old grid (2,987 errors across 1,516 rounds). The 1,003,904,000 total discloses repeated shared-input checks and the 416 witnesses make no prevalence claim. Eligibility is strictly all-or-nothing across diagnostics, isolation, audit and witnesses, and all five arms qualified.
- **Speed, interaction and memory.** `All` beat `Both` 10/10 on all four changing populations by 18.5–23.6% (1.67–1.83× over `Packed`, 100/100 decisions resolved with balanced positions and neighbors). Paired interaction `I` shifts from -2.420 µs on changing dense singletons (0/10 positive) to +8.964 µs on dense pairs (10/10 positive), refuting uniform gains. Repeated dense singletons hit 2.05× over `Packed`, showing repetition exaggerates speedups. All arms began and ended at 6,837,998,592 allocated and 6,880,755,712 reserved bytes. `All` cut incremental peak allocation by 58.209 MiB versus `Both` (420.229 MiB allocated, 426 MiB reserved) yet stayed 361.785 MiB above `Direct`. Peak Torch reservation hit 7,666.0 MiB under 12 GiB.

## Verification and gaps

| Executed here | Result |
| --- | --- |
| `date -u`, `git status --short --branch`, `git rev-parse HEAD` | Clean `review/wp-0110-outcomes` at `b8a6d4ce...`, UTC verified |
| `python3 -I -B docs/research/WP-0110/precheck110.py` | Passed (PTX, 4,096 triples, 395 batches, balanced clocks) |
| `python3 -I -B docs/research/WP-0110/recount110.py` | Passed (custody, diagnostics, audit, memory, 100 decisions) |
| `python3 -I -B docs/coordination/WP-0110/negative.py` | Passed (all 23 single-field mutations rejected) |
| `python3 -I -B docs/coordination/WP-0110/crosscheck.py` | Passed (832 witnesses, 17,495 replays, 0 exceptions, 7,666.0 MiB peak) |
| Direct reads of `/004`, `/007`, `compiled.json`, `probes110.py`, `stores110.py`, `page_lease.py`, `page_worker.py`, `build_check.py`, `release.json` and WP-0105 to WP-0109 code | Confirmed addressing, PTX, eligibility, contrast and lease bounds |

Dispatch supplied routing, assignment, plan, findings and core WP-0110 scripts. No command was denied. Unrun checks are GPU work, author tests, offline compile, private cache inspection and direct raw large JSON reads outside the readers.

## Optional limitations and next test

Non-blocking limits remain. Exactness covers layer 1 on two synthetic histories and one `sm_120` stack, excluding other layers and unseen inputs. Clocks exclude routing, the shared branch and other layers without confidence bounds. The strongest uncertainty is whether eleven 420 MiB duplicate banks (4,620 MiB) plus graphs fit inside 12 GiB with the 6.41 GiB model. The smallest next test is eleven-layer shadow qualification on `w09` and `w02` verifying per-layer seven-stage BF16 equality and peak memory, testing a no-copy bank layout if duplication hits the cap.

## Handoff

Return to `eld-coordinator` for verbatim publication on `review/wp-0110-outcomes` (receipt pending). No successor or production change is authorized.
