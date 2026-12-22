# WP-0080 / 002 · Independent source and runtime review of the six-ID schedule

- Report path: `docs/agent-reports/eld-owner-probe/WP-0080/002_2026-12-22_review_eld-owner-probe.md`
- Reservation: [INDEX.md WP-0080 row 002](../../../../INDEX.md#wp-0080--six-selected-experts-on-native-linux)
- Category: review
- Author / agent ID: eld-owner-probe
- Route: requested Claude Opus 5.5 (`claude-opus-5-5`), effort high requested only, Claude Code CLI, session `45f3bd0d-9e41-4084-bd1b-20bfc670e65d`
- Timestamp: 2026-12-22T20:32:19Z (`date -u` at check time)
- Repository / branch: jackgumpe/eledgercare · `review/wp-0080-runtime` · w080-claude
- Packet base: `5fb0bd2390f81fe938babf6725a8d6d9b8c9a016`
- Inspected revision: `f5359e49639df3d4327c49295c61e5a3cc4d78bd`. `git rev-parse HEAD` returned this SHA and `git status --short --branch` showed a clean tree.
- Reviewed: WP-0080 /001, `docs/research/WP-0080/{dispatch,probe,series,page_worker,page_lease,report,check}.py`, plan, assignment
- Status: accepted for release, with the caveats below
- Next owner: eld-coordinator

## Summary

This is an independent review. I did not write any of the reviewed source. I wrote the earlier WP-0079 advisory review, and nothing else upstream. I recommend admitting this exact source for one sole supervised Linux release under the WP-0080 plan, pending the coordinator's ownership and lease checks. I found no release blocker.

## Supplied readings and my own work

The following results come from the chair and I did not reproduce them. The pinned environment and inputs matched, and the `--torch-cpu` hidden-device tensor, observer and fault tests passed. My own work was one command, `python3 -I -B docs/research/WP-0080/check.py`, which printed `PASS. Source bindings, 720 schedules, guards, 21 slots, deadlines, timing and phase rules.` I also read the native source at lines 503–522 and 681–824 and grepped the sys.monitoring tool IDs. I ran no Torch, hardware or model.

## Findings

- **Same arithmetic.** In native `moe_infer` (line 750 onward) with `ep_size == 1`, the only host read is `tokens_per_expert.cpu()` at line 790. It moves 64 int64 values, which is 512 bytes. B (`six`) keeps the same `argsort`, the same `x[idxs // 6]` packing, the same `torch.cat`, the same inverse scatter `new_x[idxs]` and the same weighting cast and sum. B leaves out only the count and scatter step and replaces the scan with one read of the (1,6) IDs, which is 48 bytes. With six distinct IDs every count is one, so both arms call the same experts in ascending order on identical `[r:r+1]` views. This gives 1,250,304 and 117,216 logical bytes per order, which agrees with /001.
- **Who gets the new path.** `candidates` checks the native body, its line-750 decorator anchor, `ep_size`/`ep_rank`, 64 experts, greedy softmax top-6 and eval mode before anything runs. `route` sends prefill (step 0) to the native code and accepts only `(1,1280)` decode visits for steps 1 to 222. Any other shape raises an error and stops the run. B never silently falls back to native code, and the coverage check requires exactly 223×11 calls.
- **Equal wrappers.** Both arms in timed slots install the same `route`, use the same `no_grad` wrapping, run the same per-visit `require` and restore the same way, all inside the clock window. The ID validation and sort that only B does are charged to B. Timed slots carry no probe.
- **Single host read guard.** The `TorchFunctionMode` in `capture` rejects scalar reads, requires exactly one `cpu` call and checks the source tensor identity and shape. It is active only in G and H. The probe's tool ID is 2, the WP-0078 comparison uses 3 and the observer uses 4, so they do not collide. `compare` works on snapshots taken after the read-monitoring scope closes.
- **Stops.** Any error, divergence, missing slot or timeout raises in the worker. The supervisor then sends TERM followed by KILL to the process group and keeps partial records. Every order's output must match `WP-0074/evidence/output-3.json`. `contrast` follows the WP-0078 `decide` rule and requires the phase times to add up to each pair difference.

## Caveats that do not block release

1. The sleep inhibitor, the systemd unit with `RuntimeMaxSec 2500`, `TimeoutStopSec 8` and `KillMode control-group` are not in this source. The release should bind them and record them.
2. `release_check` accepts a launch only before `until-2600`. Because the lease is at most 3600 s, launch has to happen within roughly the first 1000 s of the window.
3. The single-read guard is checked only in diagnostic H. Timed B relies on running the same code without the probe.
4. If the 279-row prefill assumption is wrong, slot G will stop the run before any timing. That is a safe failure.
5. A shorter host read does not show that the device waits less. A miss or an unclear decode median leaves the mechanism unexplained, as /001 states.
6. `release.json`, `source-review.json`, `checks.json` and `summary.json` do not exist yet. That is expected before release.

## Disposition

Admit `f5359e49639df3d4327c49295c61e5a3cc4d78bd` for one release with no corrections. The coordinator should bind the systemd and inhibitor settings in the release and confirm ownership, free memory and absence of foreign compute at admission. If the source changes after this point, it needs another exact independent check.

## Handoff

The only change is this report. Publication by eld-coordinator on `review/wp-0080-runtime` is pending, and so is remote receipt. Next comes eld-math-reviewer /003 after the evidence is published.