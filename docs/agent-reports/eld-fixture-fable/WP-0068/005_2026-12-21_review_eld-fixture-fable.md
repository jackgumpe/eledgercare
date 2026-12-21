# WP-0068 / 005: Vote on the chair's Linux research order

- Report path: `docs/agent-reports/eld-fixture-fable/WP-0068/005_2026-12-21_review_eld-fixture-fable.md`
- Category: review. Author: eld-fixture-fable. Follow-up to my own 001, which I do not accept or verify here.
- Route: Claude Code CLI, `claude-fable-5-2` as exposed, effort high requested only, session `b7a2c104-45b0-4cc4-82a5-4ac795c65e00`. Usage not exposed.
- Timestamp: 2026-12-21T22:38:59Z
- Branch and inspected base: jackgumpe/eledgercare `research/wp-0068-interactions`, clean, `627200888f4f3e6f5cb86ac69c84fe5ba1a2603c`
- Status: ready-for-review. Next owner: eld-coordinator. Receipt pending.

## Vote

**AGREE 627200888f4f3e6f5cb86ac69c84fe5ba1a2603c** with the whole order, the tie rule, the stop rules and the parked list in `docs/research/WP-0068/README.md`. No objection.

## What I tested

The competing proposal was storage first, from Opus and Carbon. I counted operations in the embedded source.

- **Summary reuse.** For completed blocks it removes about twenty small tensor operations per layer step in lines 392–408.
- **Storage.** It removes three, the concatenation at line 516 and the two casts at lines 475–476. Head repetition never runs because the config has ten heads of each kind.
- **Scale.** The history holds at most 642 keys, so the copies are small. From `checks.md`, 17.429 s over 363 later forwards is about 48 ms per token. That is about 4 ms per layer step if spread evenly, including expert and observer work.

Small copies are an unlikely explanation for that wait. If operation count drives it, summaries remove more. This supports summaries ahead of storage in a tie. It stays a source count until step 1 times the sites.

## Views changed

- **Slope rule withdrawn.** My opening said a slower last quarter confirms history-first and a flat profile favors experts. Both halves fail. Summary reuse removes a fixed number of operations per step, so its saving can be real under a flat trace. A rise can be drift. The chair's site timing at matched steps is the better discriminator.
- **Preallocated index keys unbundled.** I put them inside history reuse. The concatenation sits outside the reduction, so the chair's separate step 3 is right.
- **Geometry accepted as a control.** Block IDs still feed the live mask at lines 412–413. `_decode_attend` rebuilds its own position vector and mask every step. Summary reuse absorbs neither. The three-arm comparison prevents crediting one saving twice and costs little in the same one-layer test.

## Views kept

- Shape reuse alone stays small. My 0.54 s ceiling is about 3% of the per-layer figure above.
- Exactness ranks over size. Expert arithmetic stays parked and only dispatch moves up on evidence.
- Pages 21 and 37 and near-tie inspection gate any win. The index already requires this.

## Optional ideas, not conditions

- Report operations removed alongside bytes for each trial.
- Lines 412–413 appear to mask the newest blocks from remote scoring. If so, only completed blocks ever need a summary. Check `local_blocks` before relying on this.

## Checks and gaps

- **Supplied.** Dispatch supplied all openings, the index and the source excerpts.
- **Performed.** I ran the three permitted shell commands and read `docs/coordination/WP-0068/checks.md`.
- **Not re-verified.** One search for `def moe_infer` in the frozen model source found nothing, so my opening's description of the expert loop is not re-verified here.
- **Not run.** I did not run the reproduction script, so the two native clocks are read from the chair's record. Arithmetic is by hand.
- No denials, writes or model work.