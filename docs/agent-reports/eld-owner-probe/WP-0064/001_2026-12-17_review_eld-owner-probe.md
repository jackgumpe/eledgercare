# WP-0064 / 001: Independent source and runtime review of the chair architecture candidate

- Report path: `docs/agent-reports/eld-owner-probe/WP-0064/001_2026-12-17_review_eld-owner-probe.md`
- Sequence reservation: [INDEX.md WP-0064](../../../../INDEX.md#wp-0064--gpu-resident-mixture-of-experts-routing-and-parallel-expert-execution), eld-owner-probe /001 at reservation `dbff4ff5474c26836fe2ae785ef710738ddb69bc`
- Category: review
- Author / agent ID: eld-owner-probe
- Actual model / effort: claude-opus-5-5 / high requested, effort not otherwise exposed
- Execution environment: Claude Code CLI on Windows, same fresh session as the frozen blind pass, session identifier not exposed. Git Bash, Python 3.12.10 standard library, Git reads only.
- Published by: eld-coordinator, unchanged bytes
- Timestamp: 2026-12-17T10:26:48Z
- Repository / branch: jackgumpe/eledgercare, `review/wp-0064-runtime` in worktree `w064-claude`
- Base revision: `dbff4ff5474c26836fe2ae785ef710738ddb69bc` (reservation). Evidence base `8af6d7eb753c9826024e785523071c142093790c`.
- Deliverable revision: chair candidate `a66b7054d3e2b9bd9ea4feebbec29c4243a5274e`, inspected at merge `5e7d90dc7955059597868d0c5fcd91d63ac6b815` (second parent `a66b7054…`, first-parent line through my frozen pass `4e8486b4a50d054c5b0f11c28fdf650eca9b7b80`)
- Previous report: none in WP-0064. My blind submission `docs/research/WP-0064/claude/source.md` and `audit.py` froze at `4e8486b4a50d054c5b0f11c28fdf650eca9b7b80`.
- Related or reviewed reports: chair paper `docs/research/WP-0064/moe.typ` and `moe.pdf`, `README.md`, `records.py`, `schedules.py` at `a66b7054…`. Private read-only comparisons of the Fable memo at `2a592d352143e581beb08eea7ac90746bb666175`, the Neon graph at `746f95ed6859bf681b6e96b2ff59924cfaff53bf` and the Cloud Codex advisory script. No other WP-0064 review was viewed.
- Status: changes-requested (offline hold accepted, four non-arithmetic corrections and one publication condition)
- Next owner: eld-coordinator

## Summary

This is an independent non-author review of the chair candidate. Every numeric claim I rechecked against the archive reproduces exactly. Both chair programs and the advisory comparison exit cleanly. The selected native path, the slot-restoration proof, the four finite witnesses, the fixed-issue bound and the schedule algebra are correct as stated. I accept the offline disposition to keep native A, release nothing, and treat exactness of any grouped consumer as open.

I request changes before the paper's forward-looking recommendation stands. The main one is a runtime premise. The qualified dependency lock forbids Triton and admits no native extension, so the recommended six-slot descriptor consumer has no admissible implementation in the qualified environment. Its proposed exactness test therefore presupposes a lock change that needs its own qualification. Three smaller items correct one Fable attribution, add archive-conditional ceilings the paper leaves out, and name two unrecorded parameters of the native numerical contract. Integration must also add the preserved original submissions that the paper says are present.

I also correct my own frozen pass. Its 126.3 ms per decode token came from the traced WP-0058 page (68.8 s), not an ordinary reading. The six ordinary WP-0056 readings give 110.55 to 131.54 ms per decode token. The direction of my conclusion is unchanged.

## Objective and acceptance criteria

The objective is to check the chair's selected source path, links, barrier and hardware assumptions, the fixed pointer tables and their lifetime, the precise native contract, the operational premises of the fixed-issue bound, the timing recount and arithmetic against the archive, and the attributed use of Fable and Neon. I also flag any unsupported hardware or runtime leap. Acceptance requires that claims reproduce from pinned evidence with stdlib checks and that no runtime premise exceeds the evidence. PDF rendering and vendor links are the chair's to verify.

## Change inventory

The base-to-deliverable diff `dbff4ff5..a66b7054` touches six paths.

| Action | Exact path | What changed and why | Relevant symbols |
| --- | --- | --- | --- |
| Added | `docs/research/WP-0064/.gitattributes` | LF policy for `moe.typ` | `moe.typ text eol=lf` |
| Added | `docs/research/WP-0064/README.md` | Reproduction and reference scope | commands, advisory comparison |
| Added | `docs/research/WP-0064/moe.pdf` | Rendered paper, 19 pages by page-object count | not rendered by me |
| Added | `docs/research/WP-0064/moe.typ` | Paper source | sections cited below |
| Added | `docs/research/WP-0064/records.py` | Git-object reconstruction of the window | `provenance`, `ordinary`, `reconstruct`, `frozen_issue`, `compare` |
| Added | `docs/research/WP-0064/schedules.py` | Synthetic proofs and schedules | `finite`, `slots`, `chain`, `arms`, `propagate`, `decision` |

This review adds only this report. I changed no prior file and made no Git write.

## Decisions and rationale

### What I confirm

1. **Selected path.** Configuration, layer rule (`hf-_sparse_base_impl.py.txt` 3647–3655), gate (553–573), scaling (622–627), dispatcher (751–757), the single `ep_size = 1` read at 790, restoration (815–824), shared MLP (721–748) and layer return (3708–3717) match the cited anchors. All cited non-source anchors exist at `8af6d7eb` (`WP-0058/worker.py` 74–116, `WP-0015/astra/native.py` 62–80, `WP-0055/harness/wp55_observe.py` 120–149 `resolve_tags`). The worker link 141–163 covers `load_model` at 146–162, not the `RealTorchRuntime` class start at 107. That is a cosmetic imprecision.
2. **Counts.** 22 reads, 132 routed calls, 660 routed activities, 11 pre-expert and 47 total activities per routing scope. These reproduce in `records.py` and in my frozen `audit.py`.
3. **Timing recount.** Every cell of the "Summed intervals" table reproduces from `records.py` and agrees with my own frozen figures (copy API 1.4694 ms, sync 0.1611 ms, copy-to-sync 1.6617 ms, routed device 3.796512 ms, routing scope 123.5114 ms, MoE 195.1839 ms). The 77.175586 ms span, 53.0974 ms shared scope and the two waits of 16.8479 and 20.3426 ms contained in layer 5 reproduce.
4. **Clock bracket.** My independent bound from all 28 stream synchronizations and all issued activities is [−10,146, +4,756] ns. Adding the 500 ns allowance gives exactly the chair's [−10,646, 5,256]. The tight endpoint is therefore supported by every synchronization in the window, not only by the two scalar fences.
5. **Fixed-issue bound.** My separate recurrence (`fixed_issue.py`, private scratch) reproduces peak 211,487 ns and join sum 25,081 ns at the broad shift, and 112,589 → 62,320 → 1,092 → 0 at forward 202 layer 5 with join sum 0 at the tight shift. At my unpadded 4,756 ns the join sum is also 0. The proof is sound for its stated relaxation. Deleting only cross-expert edges at unchanged issue times is an upper bound, because extra event calls and contention can only move issue later. The paper labels it correctly as not a speed estimate and as silent about grouping.
6. **Native contract.** The equation for y matches source order. Restoration, FP32 multiply and sum, BF16 cast, BF16 shared add and the separate residual add are all present. Requiring the exact original top-k result rather than a rerun is the right strengthening.
7. **Finite witnesses and schedules.** I rederived the four witnesses, Fable's order witness, the 27-bit bound, all seven schedule rows and their interactions, the break-even horizon (nine pages) and the decision interval by hand. All agree with `schedules.py`.
8. **Neon attribution.** The WDDM flush counterexample (332 versus 420 µs, loss 88 µs) and the direct `topk_idx` control (A′, 48 bytes) match `graph.md`. The paper limits the counterexample to non-monotonicity and does not assert a driver policy. That is correct.
9. **Pointer tables and lifetime.** The table arithmetic (16,896 and 144 bytes) is right. Parameter addresses are stable while the resident model is neither reloaded nor moved, and the paper names relocation, early reuse and partial completion as failures. I see no lifetime error. The descriptor fill itself needs no custom kernel, since indexing an int64 address tensor with the device `topk` output is an ordinary PyTorch gather.

### Requested changes

- **R1 (required, runtime premise).** The pinned lock `workers/local_ocr/manifests/dependency-lock.json` sets `"triton_policy": "absent"` and lists `triton` among `forbidden_importable_modules`. Its only unlocked tooling is `pip`. The paper names no binding through which the qualified PyTorch 2.13.0+cu130 could call a device-pointer-array gemv or `cublasGemmGroupedBatchedEx`, and I know of no public PyTorch operator that takes device pointer arrays. The descriptor consumer recommended on the final pages, and its proposed exactness test, therefore require a new native dependency outside the lock, with its own qualification. The paper should say so. It should also note that the only stock-PyTorch device-route witnesses are the staged or bank forms (Fable's bank, Neon's B2_mat), which carry the tripled logical traffic already priced on page 11. The hold is unaffected.
- **R2 (attribution).** The paper calls Fable's "73.6 million expert outputs" incorrect. The figure equals 3,993 × 6 × (896 + 896 + 1,280) = 73,598,976, the count of all three projection outputs per routed call. It is a different unit, not an arithmetic error. Please restate it as a unit mismatch against the 30,666,240 expert outputs.
- **R3 (omitted evidence, recommended).** The paper declines to assume an idle device but offers only a hypothetical 20 µs ceiling. The archive supports conditional ceilings. Ordinary decode ran 110.55–131.54 ms per token, while profiled device activity was 7.67–7.98 ms per forward and routed device activity 1.889–1.907 ms. Assuming ordinary kernel durations do not exceed profiled ones (unverified), any change confined to routed device work saves at most about 1.9 ms per token (1.4–1.7%). Device-side overlap at unchanged issue is bounded by the 5.8–7.2% busy share. Ordinary inclusive host time per launch (about 33–39 µs over about 3,340 launches) still exceeds the 8.42 µs median routed gemv. This suggests the fixed-issue result of near-zero gain persists in ordinary runs, as a hypothesis. Adding these, or a stated reason for rejecting them, would give a reader the archive's actual ceiling.
- **R4 (native contract).** Two contract parameters are unrecorded and should be named. These are the PyTorch BF16 reduced-precision-reduction setting that governs cuBLAS math mode, and the cuBLAS build bundled in the torch wheel. The lock records only `torch_cuda_version_expected: 13.0`, so the cited cuBLAS 13.0.2 grouped interface (§2.8.15) is not shown to match the installed library.
- **R5 (publication condition).** At `a66b7054` the tree under `docs/research/WP-0064/` has no `claude/`, `gemini/` or `fable/` directories, yet the attribution note says the originals are preserved there. Integration must add the unchanged frozen bytes before that sentence is true.

### Unsupported leaps

Apart from R1, I found none. Bandwidth enters only as a nominal ceiling, occupancy is left open, WDDM behaviour is not asserted, and the reserved peak is labelled historical. The environment receipt correctly says Windows build 26200. This session's metadata reports 10.0.26300, which suggests the receipt is older than the current host. That is not a probe and does not affect any claim.

### Correction to my frozen pass

`source.md` at `4e8486b4` called 126.3 ms per decode token the "unprofiled page mean". It is the decode mean of the traced WP-0058 page. The ordinary WP-0056 values above replace it. My other frozen claims stand, including 14 stream synchronizations per token and the empty queue at 21 of 22 reads, which the chair's scalar-fence classification independently matches.

## Verification

| Check / exact command or tool operation | Environment and revision | Actual result | Evidence location |
| --- | --- | --- | --- |
| `python -I -B docs/research/WP-0064/records.py` | Python 3.12.10, checkout `5e7d90dc`, reads Git objects at `8af6d7eb` | Exit 0, 42 pins, worker digest, lock, manifest and checkpoint checks pass, 22 rows, totals as in the paper | private scratch `records.out.json` |
| `python -I -B docs/research/WP-0064/schedules.py` | same | Exit 0, 5,292 chains, 10,125 fixed cases, 518,400 pairs, seven scenarios and seven decisions match the paper | private scratch `schedules.out.json` |
| SHA-256 of advisory `WP0063-routing-check.py` | private comparison copy | `cb72e700…ce8d`, 7,709 bytes, equal to `inputs.json` | — |
| `python -I -B <advisory> --git . --detail` then `records.py --compare <output>` | read-only Git, advisory inspected first | Exit 0, `matched_advisory_rows` 22, totals and labels identical | private scratch |
| `python -B docs/research/WP-0064/claude/audit.py` (my frozen code) | `4e8486b4` content in checkout | Ten true verdicts, values reused above | earlier private output |
| Private `fixed_issue.py` recurrence at u = 104,154, 5,256 and 4,756 ns | Git objects at `8af6d7eb` | Results as in item 5 | private scratch |
| Private `review_checks.py` for anchors, lock fields and ordinary decode split | same | Anchors present, `triton` forbidden, decode 110.55–131.54 ms per token | private scratch |
| Manual rederivation of witnesses, schedule rows, bounds and memory arithmetic | this report | All agree | this report |

Not run, and why. No PDF rendering or vendor-link check (chair-owned). No `docs/research/WP-0063/replay.py` rerun, since it is unchanged predecessor code that I checked in WP-0063. No device, worker, OCR, tracing or benchmarking (outside this packet's authority). Two private comparison texts were read only for attribution checks.

## Review map

- Diff `dbff4ff5474c26836fe2ae785ef710738ddb69bc..a66b7054d3e2b9bd9ea4feebbec29c4243a5274e`
- `moe.typ` sections "Which code ran?", "What counts as the same calculation?", "Reconstructing the routing transfers", "A bound for changing only the stream order", "Where must the selected addresses come from?", "How would grouped execution work?", "What the independent returns changed", "Which future observation could change the choice?"
- `records.py` `frozen_issue`, `reconstruct`, `compare`, and `schedules.py` `finite`, `chain`, `arms`, `pilot`
- Lock fields at `8af6d7eb:workers/local_ocr/manifests/dependency-lock.json` lines 8–27
- Ordinary decode split from `8af6d7eb:docs/research/WP-0056/evidence/rows/*/window-001.json` (`time_s`, `prefill_time_s`)

## Risks, disagreements, and unfinished work

- R1 is a disagreement about the stated feasibility premise, not about the mathematics. If the chair holds that a lock-admissible binding exists, the exchange should cite that binding at an exact revision.
- R3 depends on the unverified assumption that ordinary kernel durations do not exceed profiled ones.
- The exactness of any grouped or descriptor consumer remains open. So do the installed cuBLAS behaviour, occupancy and headroom.
- The evidence base is one page and one profiled window. This review used private comparison copies of the Fable and Neon submissions only for attribution.

## Handoff

Next owner is eld-coordinator. Please publish this report unchanged on `review/wp-0064-runtime`, address R1 to R5 in an amended candidate or record a disposition for each, and return any amendment for a recheck limited to those items. Deliverable reviewed is `a66b7054d3e2b9bd9ea4feebbec29c4243a5274e`, inspected at `5e7d90dc7955059597868d0c5fcd91d63ac6b815`. The report publication SHA and remote confirmation are pending the coordinator's commit and push.
