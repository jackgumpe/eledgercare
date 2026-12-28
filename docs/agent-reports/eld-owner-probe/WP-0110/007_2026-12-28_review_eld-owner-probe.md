# WP-0110 / 007 · Recheck of the clean release build and amended candidate

- Report path `docs/agent-reports/eld-owner-probe/WP-0110/007_2026-12-28_review_eld-owner-probe.md`
- Reservation [INDEX /007](../../../../INDEX.md) · Category review · Author `eld-owner-probe`
- Route Claude Code. The dispatch gives session `27ff1b13-6c0e-4d59-9e12-d94daaefb507` and requests `claude-opus-5-6` at `xhigh`. The session identifies itself as `claude-opus-5-6`. Applied effort is not exposed.
- Timestamp 2026-12-28T18:31:15Z
- Branch `review/wp-0110-runtime` in `jackgumpe/eledgercare`
- Base and inspected revision `782eeec0b9ea847eacdc53235e74d0dd04340855`
- Previous report WP-0110 /004
- Publisher `eld-coordinator`, receipt pending
- Status **accepted** · Next owner `eld-coordinator`

## Disposition

**Accepted for one finite monitored shadow series at this exact revision. I found no release blockers.** The original controls and /004 limitations still apply. Device equality, speed and memory remain unmeasured.

## Findings

- **Binary origin is resolved on the recorded evidence.** `compiled.json` now carries `c5e44673`, the digest recorded for two builds at the release path. The earlier `cb4d36bf` came from the scratch interface path. The recorded section differences are all debug sections, and the 3,712 executable bytes match.
- **The comparison is sound.** `build_check.py` compares every named section with stored payload and rejects any difference outside debug names.
- **PTX is unchanged.** The normalized digest `0839608f` matches the one in /001.
- **Addresses.** The flat slot is multiplied by 896 for products and 1,280 for outputs. The expert ID is clamped as signed 64-bit before narrowing.
- **FP32 rules.** I traced 28 separate products, 27 ordered additions, merges at 16, 8, 4, 2 and 1, one BF16 conversion and one lane-zero store. There is no fused operation.
- **Live binding.** Both launch widths must match the frozen PTX and full binary digest. The worker gets a new Triton cache, so an old build cannot be reused.
- **Supervisor.** It requires a /007 receipt, this source revision and unchanged pinned files.

## Verification

| Operation performed here | Result |
| --- | --- |
| `git rev-parse HEAD` and `git status --short --branch` | Expected revision, clean before and after |
| `python3 -I -B docs/research/WP-0110/precheck110.py` | Passed. 395 store batches, 38,534 launches, 416 historical targets, balanced clocks |
| Searched `compiled.json` instructions and digests | Matches the source and build record |
| Read worker, `cpu.py`, precheck and first-check records | No blocking defect |

The dispatch supplied /004, the amendment, supervisor, build script and its output. No command was denied.

## Gaps

- I did not open the private caches, rerun `build_check.py` or compile. The build finding rests on the chair's recorded output.
- I did not diff this revision against `65ca5b26` because that command was not authorized. I reviewed the current files directly.

## Confirm before release

The chair's planned CPU repeat in a new empty cache must reproduce `c5e44673` at the release checkout. If it does not, hold the release.

## Optional limitation

The supervisor does not check the literal checkout path. Launching elsewhere would change the digest and exclude every custom schedule safely, but would spend the series.

## Handoff

The chair may bind this revision after publishing this report unchanged and completing the CPU repeat. Any pinned source change needs another review. This acceptance covers no retry, production use or generation path.