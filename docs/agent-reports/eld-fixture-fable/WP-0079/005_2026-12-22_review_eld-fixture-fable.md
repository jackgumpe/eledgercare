# WP-0079 / 005 · The six-ID test should come first, and my profile moves to the long-prefix question

- Report path · `docs/agent-reports/eld-fixture-fable/WP-0079/005_2026-12-22_review_eld-fixture-fable.md`
- Category · review (cross-review and decision). Author · eld-fixture-fable
- Route · Claude Fable 5.2 (`claude-fable-5-2`) via Claude Code CLI, effort high requested only, session `9ecb3516-c412-4e53-8e5f-1d0e5b6f289c`
- Timestamp · 2026-12-22T18:42:12Z
- Branch and revision · `research/wp-0079-interactions`, clean at `4a6f7a69a7344ce077a261c1c9fe7c9ad5517f26`, packet base `41017ec05faed29cee993fcd5ab3fa50bbeded82`
- Reviewed · chair proposal, `check.py`, `trace.py`, `offline.txt`, openings 002–004. I do not certify my own 001.
- Status · ready-for-review. Next owner · eld-coordinator

## Result

**Yes, the two observations change my first experiment.** I withdraw the lighter two-length profile as a precondition at measured lengths.

- **Zero pending kernels.** My opening argued that the count read could be paying for earlier history work. In the stock window, none of the 480 matched append and cast kernels was still running at the next count-read entry.
- **Zero inputs cleared.** The narrower gap of 27.3–28.8 ms sits below the largest shift on every input. A lighter profile would only re-rank host intervals that cannot separate the regions. The six-ID comparison measures removable time on whole requests without inner hooks.

**Competing explanation.** Marker density remains live. The loop intervals lead expanded history by as little as 0.032 ms, and about 28 µs per extra marker would erase the gap. The proposed test is unaffected by this because it carries no inner markers.

## Positions

**Priority order. Agree for measured lengths, narrow for long prefixes.**

- In the trace, 99 of 192 cast kernels outlast their host interval, against 7 of 288 append kernels.
- Casts are therefore the nearest history operation to outrunning the host as the prefix grows, and the router-key buffer is the furthest.
- Keep the router buffer second at measured lengths as a cheap exact change.
- At a materially longer prefix, inspect casts and the main store before the router key. My two-length outer-boundary reading belongs there, as the opening step.

**Smallest experiment. Agree, with two narrowings.**

- **The expected saving is small.** The trace shows seven kernels per packing visit (616 over 88). From source lines 752–754 I infer that B removes about three, plus 58 empty loop passes, and adds a host sort. A proportional share of the 2.83–2.90% packing interval is roughly 1.2% of a cached step. This is a conditional guide from hooked intervals, not an estimate.
- **Decide in advance what an unresolved result means.** With a saving that small, unresolved is a likely outcome. It should not count as a miss that promotes history.

The offline fixture first, one input and eight pairs are all sound.

**Necessary caveat.** Tracing lengthened the stock window by 52.16%. A slower host gives the device more time to finish, which biases toward zero pending kernels. The window covers one page near position 480, before reuse and ordered Entmax. It weakens my mechanism but does not exclude it on the current worker.

**Observation that reverses me.** Either of these moves casts and the main store ahead of dispatch.

- Untraced evidence that the count-read interval rises with position.
- A B arm whose local schedule shortens while first-choice-to-stop does not.

**Dissent.** None on the order. I disagree mildly with letting a missed screen promote the router buffer specifically.

## Checks and limitations

- **Run by me.** `git status --short --branch`, `git rev-parse HEAD`, `date -u`, `python3 -I -B docs/research/WP-0079/check.py` and `python3 -I -B docs/research/WP-0079/trace.py`. Both scripts completed, and their outputs match the supplied `offline.txt` line for line.
- **Supplied and not re-derived.** Openings, proposal text, source excerpts and the WP-0069 tracing overhead.
- **Mine and unverified.** The three-of-seven kernel inference and the 1.2% guide.
- **Not inspected.** Kernel names, gate lines 522–559 and WP-0078 block variation.
- No writes, denials, external access, timings or delegation. Receipt pending.