# Known-cost challenge for Design 10

The [paper](../../research/WP-0095/scheduling.pdf) at `a2075afd9826069639f408b67a3433ca1309b458`, pages 4–6, 9 and 17, supplies the model, derivations and public examples. Here the output is a feasible schedule of minimum finish time or an explicit infeasibility decision within a finite horizon. All numbers are constructed. The native Linux source audit must distinguish a data-independent operation from an operation actually dispatched concurrently today.

## Frozen interface

Use CPython 3.12 standard library and UTF-8 JSON. The challenge directory contains `cases.json` (list of graphs), `oracle.py` (standalone independent exact solver and validator), `answers.json` (same-order list of optimum witnesses or null), and `README.md` (case purposes, proof, generation and verification). No other files inside challenge/. A public, abbreviated example graph follows.

```json
{"id":"example","limit":12,"caps":{"host":8,"device":4},
 "tasks":{"a":{"run":{"I":2},"deps":[]},
          "b":{"run":{"H":3,"J":2},"deps":["a"],"lag":{"J":2}},
          "c":{"run":{"G":4},"deps":["a"],"issue":"a","ready":3},
          "z":{"run":{"I":1},"deps":["b","c"]}},
 "buffers":[["host",4,"b",["z"]]]}
```

Each graph has exactly these keys. Unique nonempty string graph IDs, distinct nonempty string task names. One to seven tasks, positive integer limit at most 36. One tick is 0.5 ms. Both capacities are positive integers in MiB. Each task has a nonempty run map of eligible workers to positive integer durations and a list of distinct direct dependencies. All tasks required and nonpreemptive. No dependency cycles. Optional lag map gives additional integer arrival delay for the selected worker only, default zero. Optional ready is an absolute lower bound on start, default zero. All durations, lags and ready values are integer ticks from 0 to 36, durations strictly positive.

The resources are one exclusive CPU issuer I, two exclusive CPU helpers H and J, and one ordered GPU stream G. Ordinary CPU tasks can have any nonempty subset of I, H and J. Each GPU operation has only G and requires the issue field naming its unique dispatch task, an I-only direct dependency. No dispatch may issue more than one GPU task. CPU tasks have no issue field. Issue time equals dispatch finish. GPU tasks cannot overtake any earlier-issued operation. There is no crossing devices or parallel GPU service.

For task v on resource p with start s and finish f, f = s + run[p]. Require s at least the maximum of ready and (latest dependency finish + lag[p]), taking the empty finish maximum as 0. Release times and lags are nonnegative. Require f at most limit and no overlapping [s,f) on a worker. Buffers are independent lists [pool, positive size, producer task, list of distinct direct or transitive downstream user tasks]. Each counts once from producer start through the last finish among producer and users, half-open. End and start on one tick can reuse capacity. At every tick, sum the live sizes separately in host and device. No alias, spill or early release.

A schedule is a JSON object mapping every task name to [worker, integer start]. Null means infeasible by the deadline. The goal is the maximum task finish minimized over all valid choices, including deliberate idle. For the public example, I issues at 2, c runs on G from 3 to 7, b on H from 2 to 5 and z on I from 7 to 8. The device path and join require 8 ticks.

## Independent challenge and custody

The designer supplies 12–20 fresh, opaque-ID instances. Include strict order reversal cases with only device duration changed, a tie, a placement reversal with only a delay changed, a dependency forbidding a shortcut, two ordered GPU issues with an idle gap, overlapping lifetimes that cannot fit, an exact capacity boundary, and a case where deliberate delay restores feasibility. Include a strict separator for the paper's rank heuristic. Include at least one graph combining placement, order and lifetime constraints. Vary names, costs and graph structure from the public examples. Keep sizes small enough for exhaustive reference enumeration. Obtain the optimum independently by searching tick-aligned starts and placements, preserving a witness for each feasible case and proving exclusions. Do not use the coordinator's implementation. The oracle must support `python3 -I -B oracle.py` in any directory, resolving siblings relative to itself and verifying its own cases and answers read-only. Do not contact the policy author about sealed details.

Commit challenge files first and record full deliverable ID plus each file digest in /001. The coordinator records the commitment without inspecting the branch, then freezes the policy, public tests and scoring path before any opening. Custody is procedural within the shared machine. The evaluation must separate policy inputs from label files. Preserve the exact first scored outputs before judging. Only the graph, excluding its ID, goes to the policy. The oracle is never imported by the policy. Open for independent reconstruction and publication after candidate freeze and preflight review.

## Decision

A full pass requires a valid zero-regret witness on every feasible case, correct rejection on every infeasible case and a strict feasible win over a completed graph-ranking schedule on at least one case. Verify the reversal families and the ordered-stream control. Report the full denominator for each policy. A timeout, malformed output, invalid witness or missing case precludes a pass. Freeze a 60 s CPU limit per policy over the entire suite on one process each and a separate 120 s CPU allowance for reference reproduction. A failure or veto is a result. Do not replace cases. Report times as solver cost, never as OCR latency. Use a simple fixed name-order rule and a downstream-rank list policy as controls. Both are nonbacktracking, never see answers and have the same workers and legality checks. A control may fail to find a schedule. Distinguish this from proven infeasibility. No claim about feasibility in the absence of a correct independent reference.
