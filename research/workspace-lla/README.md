# Try the Local LLM Advancement module

**Workspace 2.0 · Linux preview 1**
Read [the proposed working agreement](MODULE.md). Run the desk from this directory using Linux, CPython 3.12 and libseccomp.so.2. The examples include a failed shortcut, a redesign, offline call counts and live readiness evidence. The roster and returns used in examples are synthetic. There is no installation into the host workspace.

```sh
python3 -I -B lla.py demo
python3 -I -B test_lla.py
python3 -I -B lla.py probe
python3 -I -B lla.py sketch < examples/sketch.json
python3 -I -B lla.py plan < examples/plan.json
python3 -I -B lla.py check < examples/exact.json
```

The checker reads one UTF-8 JSON object from standard input, up to 64 KiB. It emits advice only. Exit 0 means the input was processed, including possible objections or negative results. Exit 2 holds an invalid request and exit 3 stops if required setup is unavailable. Use trusted scripts and directory contents. The portable test harness starts local checker subprocesses.

## A daily workflow

**Sketch.** Copy the three fields of the sketch example. A conjecture stays cheap until it has a test. Do not include private text in a shared example.

**Plan.** Start with the investigator's turn counted. List distinct gaps in the chair's priority order. Mark work an existing reviewer already covers. Ownership uncertainty and a possible impossibility proof take precedence, one at a time. When a measurement is pending, first try a missing transition check that could stop the run. Defer other additions. Otherwise each uncovered question can get a distinct specialist while room remains. See the seven choices in policy.py. Suggestions authorize zero starts. The chair checks real availability, resources, the cost of rechecks and whether parallel work is useful.

**Check.** Copy a case with the same kind of claim. The outer object has a ticket and an initially empty returns array. Fill in the host-assigned packet, positive generation, full candidate Git revision, named contributors, prior turn count and planned independent reviewers. Use persistent principal IDs, distinct session IDs and actual route labels. Spent counts all starts before this panel, including errors and earlier attempts, plus any outstanding reservations inherited from a parent. Each reserved seat consumes one turn even if its result has already returned. Only a still-open conjecture uses an empty panel. The study names the question, comparator, falsifier, reopening condition, input SHA-256, optional parent record, mode and observations.

| Mode | Observation fields and meaning |
| --- | --- |
| conjecture | assumptions and counterexample, either null for an open question or a specific counterexample as text |
| work | decisions D, two-row attempts B, useful hits H. Every attempt commits one decision and each hit one extra. Singletons are D − B − H. Calls equal D − H and rows equal D + B − H. With all misses no calls are saved |
| readiness | due, ready and failed are counts. Late equals due − ready − failed. Failed events remain in the denominator |
| exact | planned reference digests and rows keyed by case, plus a Boolean controls_stable. Unstable controls suspend inference. A stable mismatch disproves exactness on that case. Only all planned matches yield finite agreement |
| redesign | target, planned label digests and paired rows by case. A missing row holds the comparison as incomplete. Count failures and abstentions as wrong. A positive gain with zero loss merits further investigation only |

For exact and redesign, the host freezes the planned mapping from each case ID to its expected SHA-256 before observations. Its size is the denominator. Each returned row supplies a proposed digest, plus a baseline digest for redesign. A null digest records failure and the string `abstain` records abstention. Both count as wrong for redesign and block finite agreement for exactness. Check the named failures on both sides before interpreting any gain. An absent row remains missing. Extra case IDs are invalid. The desk compares digests and lists divergences in ID order. It checks the supplied mapping. Host custody must prevent replacing that mapping or its labels. For the toy examples the hashed ASCII strings are `00|0` and `01|1` for output and final bank, or `0` and `1` for bank alone.

**Review.** Use the binding from check to label both review requests. For each return supply seat (runtime or math), session, binding, verdict (support, challenge or unknown), evidence (SHA-256 of the returned artifact) and check (one short description of the performed check). The host has to verify the bytes, source and sender outside the checker. A valid objection remains visible even when the other review supports the claim. Stale or foreign returns go into a quarantine count and hold the submission while valid objections stay visible. Malformed input or conflicting current reports within a seat reject the submission. Preserve all bytes outside the checker. Identical retransmissions collapse. The output record_id covers that binding plus the distinct current reviews. Quarantined messages are excluded. A favorable review can support a negative finding. No vote grants acceptance.

**Link.** For one alternative within the same question, run `python3 -I -B lla.py lineage` with an object containing original and child cards. Set the child's study.parent to the original record_id, keep the packet, increment generation, and charge every parent review exactly once, including unanswered requests. Each new author identity or session costs another turn. Rebind on any change. A linked study requires the lineage command. Neither an original author’s principal nor their session may review a child. The host records all historical authors, even across new packets. The following example demonstrates the workflow with a counterexample and a changed target. The same author sketches the child within their initial turn. The original spends one turn and reserves two. The child carries three into spent and reserves two more. Five commitments leave one turn. Read only the child’s remaining capacity for the combined exercise.

```sh
python3 -I -B examples/link.py | python3 -I -B lla.py lineage
```

## Scope of the checks

- The host, source tree and Python environment are trusted. The command loads fixed local modules, hashes the active policy and code, and preloads its fixed demo files when needed. It closes extra descriptors and sets process limits. Before decoding the case it applies a Linux system call filter. This restricts the checker itself. The probe tests opening a file, creating a socket, listing a directory and making a pipe. See [the kernel's scope and limitations](https://docs.kernel.org/userspace-api/seccomp_filter.html).
- Standard streams remain available. The host must supply safe streams, enforce wall time and isolate other processes. The filter does not contain agents or arbitrary code, authenticate people, prove a live resource free or verify externally supplied measurements. No guest code, paths from inputs, network requests, device jobs, writes to a ledger or automatic provider calls. The host is still responsible for private data, durable counters, admission, separate execution and rollback.
- The binding is SHA-256 over canonical JSON of the ticket and a digest of the active module files. Keys are sorted, strings use ASCII escapes and separators have no spaces. The record adds normalized reviews by seat. Changing a ticket, active code or MODULE.md changes the binding under the usual assumption of distinct digests for the inputs encountered. A digest alone does not identify the submitter. Reject obsolete attempts by checking against the host's current ticket. A complete older snapshot still describes that older state.
- A separate future workload can reuse core.py with its own trusted profile. This entry point fixes LLA. New fields, another workload, a different review role or a path in place of an ID fail validation. All permissions remain external.

## Reconstruct the examples

The WP-0097 [offline counts](https://github.com/jackgumpe/eledgercare/blob/de79308a2e694e0f898e8bf307422ec8794f589c/docs/research/WP-0097/proposals/results.txt) give 6,105 decisions, 2,445 attempts and 1,628 hits. Substitution yields 4,477 calls and 6,922 rows. This simulation says nothing about measured speed. The WP-0098 [summary](https://github.com/jackgumpe/eledgercare/blob/2a1999dc9954452e1510a42f2aba66484b7498e5/docs/coordination/WP-0098/summary.json) records 210 and 2,878 early replies at the first poll in slots 3 and 8. One observation per arm per window leaves whole-request speed unresolved.

In the [two-bank example](https://github.com/jackgumpe/eledgercare/blob/25689d75d1d9a185cbdbab02974b63112f97e02a/docs/research/WP-0099/discovery.md), a rejected switch that survives in state changes the next query. A different proposal merges two switches. On two identical observations with opposite labels, the merger repairs one case and breaks one. Either deterministic answer gets at most one right. The child stays parked until new information can distinguish the events.

The page drill follows [the amended cases](https://github.com/jackgumpe/eledgercare/blob/de79308a2e694e0f898e8bf307422ec8794f589c/docs/research/WP-0097/amendment.md) and the Fable objection. For one-based input t, row i starting at zero has position 827 + t − 1 + i and width 1 + floor(position / 32). Consume a page marker by incrementing the page before reading it. Stopping becomes legal on page three. Discard uncommitted rows. At t = 70 the pair goes from page one to two. At t = 71 the marker comes first, so both rows need page two. A last-input-only rule passes 70 and fails 71. A wrong tentative marker at 69 must leave one retained row. For each constructed defect the drill compares the ordered retained triples (page, width, stop permission) with the reference. A differing triple or extra row rejects that variant. The original five nominal rows miss two defects, the two additional cases catch both. This counts five chosen defects in a reduced state model. It does not test full caches, logits, an actual model or how likely reviewers are to discover those cases.
