# WP-0119 / 002 · Independent outcome, mathematics and coverage review

- Report path `docs/agent-reports/eld-math-reviewer/WP-0119/002_2026-12-30_review_eld-math-reviewer.md`
- Reservation `INDEX.md#wp-0119--aligned-coordinates-and-byte-boundaries` (`WP-0119 / 002`)
- Category review
- Author `eld-math-reviewer`
- Route Antigravity CLI, requested `gemini-4-neon-xhigh` at xhigh. Actual model is Gemini Neon. Effort is requested only.
- Session `65e81a83-439b-415d-90ed-76b2d753e7de` (chair confirms on return)
- Published by `eld-coordinator`, receipt pending
- Timestamp `2026-12-30T00:39:34Z`
- Branch `jackgumpe/eledgercare`, `review/wp-0119-math`
- Inspected base `cf2b306194f36fbcd3af05f38b539754ede85f10`
- Status accepted
- Next owner `eld-coordinator`, /003

## Disposition

**Accepted** for six completed slots, zero skipped slots, the offline byte study and retaining A as provisional comparator. This grants no GPU release or rule adoption. I authored no reviewed artifact and found no release blocker.

## Checks run versus supplied readings

At clean `cf2b306194f36fbcd3af05f38b539754ede85f10`, all ten listed standalone commands passed with zero denials. `offline-inputs.sha256` matched, `check119.py` passed 5 tests, `challenge119.py` passed 1,362,428 byte calls (`17,651` proper scalar prefixes, `bytes119.py` `5728bf31...fab6aab4`) plus repeat controls, `crosscheck.py` verified all six slots, custody, worker return, `details.json` and `summary.json`, `independent.py` scanned 2,275 IDs matching `independent.txt`, `bytes119.py` reproduced WP-0118 slot 8 ranks 1–10 and witness, and `shift119.py` matched `shift.txt`.

I directly read `hf-modeling_unlimitedocr.py.txt` (583–625, 1126–1205), `formats.py`, `headings.py`, `recovery115.py`, `layout118.py`, `grade118.py`, `check119.py`, `challenge119.py`, `crosscheck.py`, `worker119.py`, `lease119.py`, `bytes`/`layout` tests and docs, `independent.txt` and `/001`, `/004`–`/006`. Routing, plan, policy, probes, grader, recount, `bytes119.py`, `shift119.py`, `findings.md`, `cpu.txt` and `review-points.txt` were supplied. I skipped executing `bytes119_test.py`, `layout119_test.py`, `cpu119.py`, tokenizer, raster, tensor, model, device checks and raw large JSONs. Aligned `377` text and B's restarted coordinates come from `findings.md`, while `shift119.py` confirms `[201, 128828]` (`\n`, `<BLOCK>`).

## Findings and mathematical critique

- **Coverage and attribution.** All six slots stopped normally with zero skips, zero loops (periods 1–64) and 10 of 48 guard events. Both native controls triggered uniquely at `(70, 196)` (`126 <= 990`), blocking space (`223`, `43.5` aligned, `47.0` moved). Prefixes and score hashes agreed through 196 within each layout, isolating each single edit. A passed 3/3 pages, 18/18 lines and 6/6 orders (retaining both 701 copies), while S and B failed pages 2 and 5 (`12/18` lines, `4/6` orders).
- **Shifted ban and counterfactual.** Restoring `223` shifted 34-ID matches to `(71, 197)`, banning `10925` (`172`). On moved A, `10925` (`14.6875`) lost to tied `[18862, 19083]` (`31.375`, `319` won, `390.847` pt, delta `-1.553` pt). On aligned A, `10925` (`35.0`) fell to `10857` (`171`, `33.5`), moving top from `210.739` (`-1.661` pt) to `209.514` (`-2.886` pt, `+1.225` pt error inside `±8` pt limits and `17` pt right). That compares one local token against an unrolled branch rather than whole pages, underscored by two shifted page-3 boxes on both A runs. `shift119.py` proves only a mask cascade (`14` at 198, `223` at 199) without unobserved logits, which multi-token spellings could escape or identical box tails could extend.
- **Live B versus CPU byte study.** Live B never hit byte uncertainty. It chose `\n` (`201`, ranks 21 and 2) then unblocked `<BLOCK>` (`128828`, `16.75` and `16.5`), abandoning the header. Separately, `bytes119.classify` matches the strict UTF-8 prefix DFA (`128` complete, `51` repairable, `77` impossible starts) given external boundary and mapping proofs, ruling out archived WP-0118 ID `227` (`0x82`) after `,` to expose conditional `\n` that live WP-0119 now shows fails recovery.
- **Alternative and proposal.** A won because B accepted `\n` rather than requiring a digit and `171` stayed inside `±8` pt. Testing digit forcing on B's **step 197** vectors (zero repeat bans, `172` already down to `1.6328125` and `1.15625`) crosses from repeat-conflict recovery to unconstrained syntax forcing.

## Minimal notes and limitations

1. **Closeout file (non-blocker).** Add `docs/coordination/WP-0119/verification.md` linked in `findings.md`.
2. **Offline proposal check (non-blocker).** Also test B's recorded **step 196** vectors with `\n` excluded, since `formats.py` permits zero whitespace (`\s*`) before a top digit without touching unblocked steps.
3. **Optional limitations.** Two synthetic windows sharing pages 1 and 3 yield no accuracy, copy-loop safety, ink-coverage or speed claim.

## Handoff

Return to `eld-coordinator` (`/003`) for verbatim publication on `review/wp-0119-math` at `cf2b306194f36fbcd3af05f38b539754ede85f10` (receipt pending).
