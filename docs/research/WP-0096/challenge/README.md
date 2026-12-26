# Can one legal decision change the best finish?

This is the sealed synthetic challenge for the [finite contract](../../../coordination/WP-0096/contract.md). It tests Design 10 against simpler policies using known costs. The [paper](../../WP-0095/scheduling.typ) at `a2075afd9826069639f408b67a3433ca1309b458`, pages 4–6, 9 and 17, gives the model and controls. All times below count integer ticks of 0.5 ms. Storage is in MiB. No input represents a hardware measurement.

## Custody and reproduction

After both policy freeze and source review, give policies only one graph at a time from `cases.json`, omitting its id. Keep this directory, the oracle, labels, report and repository out of policy inputs. Preserve the complete first outputs before reading answers. The seal is procedural on the shared machine.

Run `python3 -I -B docs/research/WP-0096/challenge/oracle.py` from the repository root, or pass the absolute script path from anywhere. It checks the exact input and answer encodings, validates each saved witness, solves every case anew and prints the optimum or infeasibility. It writes nothing. Use `validate(graph, witness)` to score any non-null schedule, including a different optimum. Only the reference file itself must equal the deterministic search output. An invalid schedule, timeout or missing case is a failure. A heuristic dead end alone proves nothing.

The constructive templates in `examples()` define all costs, dependencies and mutations. Each id is the first twelve hex digits of SHA-256 over the compact sorted-key JSON graph without id. Both arrays follow ascending id, one object or null per line. Reproduce both files in memory from this directory with CPython 3.12 and its standard library.

```bash
python3 -I -B - <<'PY'
from pathlib import Path
from runpy import run_path
o = run_path("oracle.py")
graphs = o["examples"]()
answers = [o["solve"](g) for g in graphs]
for name, rows in (("cases", graphs), ("answers", answers)):
    assert o["pack"](rows) == Path(name + ".json").read_bytes()
PY
```

## Why the search is exact

The recursion assigns variables in a fixed topological order, choosing the smallest available name. **This orders assignments only.** An independent task assigned later can start earlier. For each eligible worker p, duration d, ready time r, lag L and latest predecessor finish F (zero if absent), enumerate starts s from max(r,F+L) through deadline minus d inclusive. The occupied bit mask excludes worker conflicts on [s,s+d). Distinct dispatch finishes are strictly ordered because they share I. Compare each G task with every assigned G task, bounding its start below by earlier-issued finishes and its finish above by later-issued starts. This also handles the case where the later-issued task was assigned first.

A buffer begins at its producer start. Its partial release is the maximum finish of producer and assigned users. Additional users can only extend it. Thus any partial excess is permanent. Net simultaneous release and allocation events before checking each pool. At a leaf this tests the complete lifetimes, with each buffer counted once. A separate direct validator scans worker ticks, issue-sorted operations and all live buffers.

After any task finishes, each successor path still needs at least its sum of minimum durations. The largest such sum, zero at a sink, is a lower bound by reverse induction. Discard a branch only on a violated constraint or when the current finish or that bound added to the trial finish reaches the incumbent. Later starts on this worker cannot improve that bound. The initial incumbent is deadline plus one, so equality with the deadline is allowed. Every feasible improvement survives these tests. Finite exhaustion proves the returned minimum or, with no incumbent witness, infeasibility by the deadline.

## Independent checks by family

The following unique four-digit prefixes identify all 19 graphs. Times refer to the required maximum finish, including tasks outside a join.

| Prefix | Change | Optimum in ticks |
| --- | --- | --- |
| d80e, c774, 20b7, 9ca2 | GPU m lasts 5, 8, 9, 12 respectively | 16, 18, 18, 18 |
| 15fa | At duration 5, f must wait for m | 23 |
| c5cb, 93c2 | Only a's arrival lag on J changes from 2 to 6 | 9, 12 |
| 13ad, 41fd, a7d6 | Fixed issues, relaxed tail, then shortened horizon | 18, 18, infeasible |
| 0a76, 108f | Host capacity 10 then 11 | infeasible, 8 |
| 0861 | Intentional waiting on J | 12 |
| 59bb, cd03 | Joint choice with host capacity 5 then 8 | 15, 14 |
| 5b2d, 75e5 | Free issue order then forced contradictory order | 7, infeasible |
| 6723, 5289 | Device capacity 6 then 7 | infeasible, 8 |

**Order and ranking.** With m lasting g, w before f costs 3 + max(2+g,15). The opposite order costs 3 + max(7+g,13). These earliest starts attain the respective lower bounds. At 8 both tie. At 9 (4.5 ms), upward ranks of w and f are 14 and 16. The paper's list rule schedules f first, producing a complete 19-tick schedule where 18 is feasible. This is a strict separator without a rank tie. Requiring m before f instead imposes a chain of 2+5+5+8+2+1 ticks.

**Placement.** H finishes a at 4+6=10. J finishes at max(4,3+lag)+2, giving 7 or 11. The GPU finishes at 6 and the join adds 2. The winning helper reverses.

**Stream.** In 13ad the 14-tick n forces q and d to issue at 2 and 4. The device cannot run k in the gap before m starts at 9. Its earliest completion is 9+3+4, then j takes 2. Shortening n removes the parallel lower bound. Illegal overtaking would now suggest 14, wrongly accepting deadline 17. In 75e5, i before u forces a before b on G while a needs b. Removing that CPU edge permits b first and the path u,b,a,v reaches 7.

**Lifetimes.** At y, both host results must coexist, including h through its transitive user. The 5 MiB device result belongs to another pool. At 11 host MiB the path h,i,x,y reaches 8. In 0861, k retains its buffer through z, so it must wait for t to finish at 8. Starting k then reuses space on the same tick and attains 12. In 6723, the two device buffers must serialize through their CPU users. Their combined lifetimes require at least 5+3 ticks after the earliest issue at 1, followed by s. Deadline 9 fails. At 7 MiB the buffers overlap and the second issue at 4 allows completion at 8.

**Joint choice.** With f first, b and m finish by 9 at earliest. At capacity 5 the buffer for r must start after m because it lasts through their join. J then finishes r at 12, followed by 3 ticks to finish. With b first, even H finishes r no earlier than 13. At capacity 8, f first lets H run r from 5 to 11 alongside the other branch, giving 14.

These cases test legal choices and finite optimality only. They give no estimate of scheduling costs on unseen graphs, live parallelism or OCR latency.
