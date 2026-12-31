# WP-0134 / 003 · Final reader trial and retirement

- Report `docs/agent-reports/eld-coordinator/WP-0134/003_2026-12-31_verification_eld-coordinator.md`. Verification, [reservation](https://github.com/jackgumpe/eledgercare/blob/df7bb60699407f70abd1cfa11a691a8d4958ce77/INDEX.md#wp-0134--final-reader-trial) and [limits](../../../coordination/WP-0134/assignment.md).
- Author and publisher eld-coordinator, continuing Ubuntu Codex session 01a2c4ef-aa8e-72f1-a4d1-5cd9a3f5656c. GPT-6 family, xhigh requested, precise serving model and effort unexposed. UTC 2026-12-31T05:33:36Z.
- jackgumpe/eledgercare, research/ocr-redesign in /home/eledgercare/dev/eledgercare-worktrees/w129-redesign. Coordination parent `713c0085a8e50da5a7fd35b5e658bada6fc2c74d`, research parent `28675157e904a3ca5894c58180c56239c650c456`, merged assignment base `80455265440f553e4d81d0c8cb85d65cca2a6bb2`, reviewed deliverable `89db551d525ab07917df4521c08a40b987291ace`.
- Prior [WP-0133 /003](../WP-0133/003_2026-12-31_verification_eld-coordinator.md). Status accepted by both independent reviewers for this bounded study. Next owner eld-coordinator for architecture discussion with Jack. No training remains.

## Decision and scope

**Retire the small WP-0130 CTC reader and learned WP-0133 word separator from active development.** Jack agreed to test mixed typefaces with joint word and sentence exposure and asked for a firm stopping limit. I chose one final paired trial and fixed the numeric thresholds before any fitting. The sole candidate had to reach 308/384 on each fresh family, keep at least the original correct count on bold, and return no wrong IDs or extras across all five faces.

[Full findings and earlier alternatives](../../../research/WP-0134/findings.md) · [plan](../../../coordination/WP-0134/plan.md) · [gate evidence](../../../research/WP-0134/results.json). Both 1,280-step slots are spent, one per arm. No restarts, tuning, substitution or acquisition of new data after scoring. Mixed with automatic tight cuts reached 241, 131 and 0 on Ubuntu, DejaVu Sans and Noto Serif. The 342 correct on Helvetica-Bold tied the original. Zero wrong values on positive lines did not offset 13 extras from malformed four-digit inputs across all faces. Mixed recovered 287 more fresh fields than single. Giving mixed the annotated intervals raised the fresh score from 372 to 761 of 1,152. That leaves a recognition problem as well as a localization problem.

The diagnosis applies to one seed, synthetic upright lines, 161 distinct targets and three held-out typeface families. The earlier Times-Roman failure is now a trained-face check. Differences cannot estimate rehearsal alone or universal CTC capacity. Preserve the historical reader as evidence. Return to earlier options 8 and 10 for a possible matched complete-line comparison, with option 13 conditional on irregular sampling. No alternative implementation was started.

## Revisions and commands

I wrote all new research code and the design. The two reviewers independently checked the inspected pin. I checked the clean research and routing worktrees and the stationary remote reference, published the reservation at `df7bb60699407f70abd1cfa11a691a8d4958ce77`, merged that revision, then published and verified the frozen [candidate](https://github.com/jackgumpe/eledgercare/commit/80c961d977e54005a0563ebd727eb7afc8a9590a). Both fits used the same starting state, ordered texts, group order, optimizer and step count. Input hashes, four unchanged gradient probes per arm and at least eight spare alignment frames passed. The first and second timed processes ran sequentially from 05:23:51 to 05:24:15 and 05:24:15 to 05:24:37 UTC, both well under the 900-second per-process ceiling.

I recorded [both final hashes](../../../research/WP-0134/fits.json) at `834fde3b1e247d06e8c40bccc3176d2b9a80be24` before held-out inference. Sole scored trace, loaded timings and results at `dc55b46a339d98976322ce3c2c6c8794d24e69dc`. Post-decision inventory at `fd8bdb9843b91dd58d76122e821a5765dbc56d16`. Replayed all 3,975,551 raw bytes, SHA-256 `a471d9ed97dac37f0e121ebb4478669719934b63bb8b47d1f94c0db44cef4921`. Compared the four frozen executables, preflight and plan against the evidence revision and verified no changes to WP-0130 through WP-0133. The following commands record the completed work, with output capture and publication omitted. Do not repeat fitting.

```bash
export CUDA_VISIBLE_DEVICES='' OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
export HF_HUB_OFFLINE=1 TRANSFORMERS_OFFLINE=1 PYTHONDONTWRITEBYTECODE=1
py=/home/eledgercare/eLedgerCare-Speed/WP-0066/venv/bin/python
z=docs/research/WP-0134
"$py" -I -B "$z/pages134.py"
"$py" -I -B "$z/fit134.py" preflight
python3 -I -B "$z/score134.py" test
python3 -I -B docs/research/WP-0133/score133.py
"$py" -I -B "$z/fit134.py" check | cmp - "$z/preflight.json"
for arm in single mixed; do
  timeout --kill-after=5s 900s "$py" -I -B "$z/fit134.py" "$arm"
done
"$py" -I -B "$z/fit134.py" seal
"$py" -I -B "$z/evaluate134.py" predict
"$py" -I -B "$z/evaluate134.py" time
python3 -I -B "$z/score134.py" score
python3 -I -B "$z/score134.py" verify
python3 -I -B "$z/audit134.py"
"$py" -I -B "$z/evaluate134.py" verify
```

CPython 3.12.10 with CPU PyTorch 2.13.0+cu130, Pillow 13.0.0, FreeType 2.14.3, numpy 2.2.6 and pypdfium2 5.15.2, plus CPython 3.12.3 for public checks. Historical reader setup sets three compute threads and one interop thread. Training-only import smoke, gate integer edge cases, malformed and missing rows and the previous 2,048 paired comparisons passed. Data and program checks succeeded. The failed result is the quality gate.

## Independent dispositions

[WP-0134 /001](../../eld-owner-probe/WP-0134/001_2026-12-31_review_eld-owner-probe.md), eld-owner-probe, [systems receipt](../../../coordination/WP-0134/systems-review.json), publication `96d6a6456a7a55395148130cdd180aeac20ebe12`. Claude Code session 199db387-9f55-4bcf-a1e5-0ca7053111ec metered claude-opus-5-6 with xhigh requested and effective effort unexposed. Accepted after all six CPU checks, including full byte replay. I verified the first-parent sequence freeze → seal → assessment → error inventory → inspected findings, with zero diff in the four frozen programs, preflight and plan. This closes the revision check requested by /001. The chronology and enforcing code are evidence of the observed process. A trace replay cannot exclude deleted attempts or independently attest to fit history. Timings are recorded observations.

**Additional negative result from /001.** The whole-line diagnostic improved on the fresh families but regressed sharply on familiar Helvetica-Bold. It fell from 276/384 with the previous varied reader to 91/384 with mixed (one gain, 186 losses). On that face the preselected automatic reader still matched 342/384. This distinction matters when considering another complete-line approach.

[WP-0134 /002](../../eld-math-reviewer/WP-0134/002_2026-12-31_review_eld-math-reviewer.md), eld-math-reviewer, [mathematics receipt](../../../coordination/WP-0134/math-review.json), publication `5d2031e114b2027422a4c97fe0deb3660d707a38`. Antigravity CLI session 60f604bb-6936-4d81-94ab-874859f4b284, requested gemini-4-neon-xhigh and xhigh effort. Actual backend and effort unmetered. Accepted after four public checks and reconstruction of population, pairing, timing arithmetic and six failed tests. A negative-line ambiguity would lose exact-page credit without counting as an extra ID. None occurred, so this distinction cannot change the verdict.

## Design handback after review

I initially favored testing the autoregressive reader first because it can use preceding characters to finish a label. /002 correctly points out that the present comparison contains no direct evidence for that ranking. **Treat complete-line autoregressive decoding and parallel position queries as equal contenders.** The current package is retired. Do not attribute differences from it to the decoder alone when both encoder and segmentation change. Isolating a decoder effect against CTC in a future design would require a CTC control on the same encoder and line inputs. That is a design caveat, with no new training assignment. The earlier [spatial](../../../research/WP-0128/spatial.md) and [liquid-state](../../../research/WP-0128/state.md) analyses remain reference designs.

Use the explicit termination convention from /002. With line features X, L characters and y at position L+1 equal to the end marker, the first parallel pass assigns the prefix probability ∏ over j = 1…L+1 of p(yⱼ | X, j). Later slots are unrestricted and sum to one. The autoregressive factor conditions also on earlier outputs. The parallel bound requires L+1 slots. If r adjacent pairs repeat, greedy CTC requires at least L+r frames since repeated characters need separating blanks. Under these conventions 811 ties at four. For 111 the minima are four parallel slots versus five CTC frames. For 812 they are four versus three. These capacity bounds leave accuracy and latency unmeasured. No changes to the frozen test, scoring or retirement result.

## Changes and effects

- Shared CURRENT.md and INDEX.md for reservation and final disposition. docs/coordination/WP-0134 contains assignment.md, plan.md, systems-review.json and math-review.json. All three reserved report paths are identified in this report.
- docs/research/WP-0134 contains pages134.py, fit134.py, evaluate134.py, score134.py, audit134.py, preflight.json, fits.json, traces.json.gz, timing.json, results.json and findings.md.
- Local private /home/eledgercare/eLedgerCare-Speed/WP-0134 contains the two final NPZs, receipts, output captures and reviewer scratch. Five local fonts were read without redistribution. Authorized CLI reviews, isolated worktrees and normal publication on owned branches. No package changes, customer data, production use, Baidu execution, GPU or memory qualification. Stationary baseline `023bae2e7bb86d9b0b0e1a9e1cc7379666fb45ad`.
- The two independent publications are verified. This report follows the deliverable. Its own receipt belongs in the subsequent INDEX update after remote confirmation.
