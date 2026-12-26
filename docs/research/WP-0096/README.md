# Can the next OCR step release CPU work before its GPU scores exist?

The native Linux path leaves the model unchanged and retains summary reuse, ordered Entmax and router replay. A dispatcher could send some work to a helper while submitting the next device operations. Before spending a device run, two questions matter. Is there an actual task whose inputs arrive early? Can a policy choose legal schedules on small unseen graphs with known costs? [WP-0095](../WP-0095/scheduling.pdf) at `a2075afd9826069639f408b67a3433ca1309b458` supplies the complete model and derivations on pages 4–6 and 9. The [finite contract](../../coordination/WP-0096/contract.md) fixes the interface, population, controls, timeouts and failure rule. Sources and stored records below are pinned to `17441250797bbc544b948190d5d85cc07fc5e2b7`.

## A movable host task inside one request

[Native generation](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L1166-L1195) computes token scores, runs repeat suppression, applies the page guard, chooses one token and checks for stop. After appending a nonterminal choice and checking length, it submits the next model step. The next repeat scan already has its inputs at that point. The [scan](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L608-L623) first touches the scores at line 622, when it writes negative infinity to the banned indices. The [page guard](../../../research/astra/sources/hf-modeling_unlimitedocr.py.txt#L583-L605) can preserve one of those scores. Its position relative to the mask must stay fixed.

| Stage | Inputs | Earliest legal use and boundary |
| --- | --- | --- |
| Commit token | Prior masks, page guard and chosen ID | After stop and length checks, advance only if another step will be taken. A stop is never appended. |
| Plan bans on H | Request generation, prefix length and committed tokens | Release before the next model submission. The empty prefix is known at prefill. A helper owns a suffix, never model storage. |
| Submit on I and run on G | Committed token, position, model weights and current request cache | Preserve full device order, the router bank and all normal host waits. The logits branch does not consume the ban list. |
| Join on I | Matching response for this request and offset, plus newly issued score operations | Enqueue the same mask on the original stream after the score producer. The device must finish the producer before executing the mask. Never move this write before the logits operation. |
| Page guard then choice | Masked scores and current prefix | Keep the guard and scalar read ordered. Only a committed choice can release the next token. Finish all pending work on reset, cancellation or fault. |

The baseline issues the score operations before beginning the host scan. It may already overlap the scan with device service. Let $h$ be independent host scan time, $i$ the issuer's work from the split through score submission, and $g$ the device tail after submission, all in milliseconds. Ignoring other waits and common downstream work gives the earliest joining times

$$
 T_{\mathrm{base}}=i+\max(g,h),\qquad
 T_{\mathrm{helper}}=\max(i+g,d+h')+r.
$$

Here $d$ is helper start latency, $h'$ its processing time and $r$ exposed join cost. Assume no extra delay to the issuer, unchanged device order and constant service. With $d=r=0$ and $h'=h$, the ideal saving is $\min(i,\max(0,h-g))$, by subtracting the two maxima for $h\le g$, $g<h<i+g$ and $h\ge i+g$. An illustrative 5 ms issuer, 1 ms device tail and 3 ms scan give 8 versus 6 ms. A 4 ms tail hides the same scan, making both 9 ms before costs. The symbols are unmeasured. IPC, interpreter overhead, other host tasks or queueing can consume the gain.

## What the CPU replay can establish

At prefix length $k$, let $x_0,\ldots,x_{k-1}$ denote committed token IDs. For the saved 35-gram rule, empty whitelist and window 1,024, the exact suppressed set is empty for $k<35$. Otherwise it is

$$
 B_k=\{x_{j+34}:\max(0,k-1024)\le j\le k-35,\quad
          (x_j,\ldots,x_{j+33})=(x_{k-34},\ldots,x_{k-1})\}.
$$

[history.py](history.py) sends only the previous token, a window number and a prefix length to a persistent, separate CPU process. Reset starts with an empty suffix. Appending one committed ID and keeping the last 1,024 maintains the suffix by induction. Subtracting the suffix start from every admissible j maps the scanned spans bijectively to the helper's local spans. The suffix contains the entire 34-token prefix. Both methods therefore choose the same set. For example, a 34-token sequence followed by 777 and the same sequence bans 777. Advance the start of that old occurrence just outside the 1,024-token suffix and this reason to suppress 777 expires.

The reference compiles only the pinned pure Python history function, intercepting its single indexed write. It never imports the model or reads logits. Compare the exact index set at every step including the final stop decision on the first P document of [WP-0092](../WP-0092/page_worker.py#L155-L194), slots 17–32. Verify hashes through the [joined record](../WP-0092/evidence/document-1.json), outputs, steps, saved settings and trace choices. Count candidate spans as $\max(0,\min(k,1024)-34)$ per decision. Add constructed positive, duplicate, expiry, reset and stale-message tests. Any discrepancy invalidates this replay. No future token participates in the decision. The saved IDs supply inputs, so no token or full-output equivalence is inferred for a changed live model.

The existing [observer](../WP-0067/paired_observer.py#L73-L81) counts the original function call. A live replacement needs an independently checked new observation path and response validation, a bounded single outstanding job, abort handling and full cleanup. This offline replay tests handoff and plan identity only. There is no simultaneous GPU work. Across windows, [rendering](../WP-0086/inputs.py#L44-L66) also uses only a fixed PDF and page numbers. Prefetch would need separate storage and failure handling while the [serial worker](../WP-0092/page_worker.py#L57-L112) still gates actual inference, validation and the ordered final join. We did not pipeline those windows.

## Exact finite policy

Use the contract's half-millisecond grid, up to seven tasks, exclusive issuer I, helpers H and J, and one FIFO device G. [policy.py](policy.py) takes public graph fields without IDs. For each possible nondecreasing start order, break equal starts arbitrarily and enumerate permitted placements. From a scheduled prefix consider each task with all predecessors placed. For a device task its issue must be placed, and every earlier-issued operation must already be placed. Later dispatches cannot insert an earlier issue because dispatch takes positive time on I.

For each choice, the first possible start is at least the last start, the worker's free time, the task's absolute release, and maximum parent finish plus the worker-specific lag. Include the task's new buffers. Old buffers with unscheduled users must remain live. The others leave at the latest producer or user finish. Between further starts, the load can only fall. If the choice does not fit, jump to the first release at which it fits or reject that prefix. A task that would finish no earlier than the best complete solution cannot improve it. The initial bound is the deadline plus one tick.

**Why this covers deliberate idle.** Take any feasible witness with this order and placement. Induct on its start order. All previously placed finishes in the search are at most their witness values. At the next witness start, completed lifetimes can only have ended earlier, and an unscheduled reader would still be live in either schedule since its duration is positive. The new allocation therefore fits by the witness start. The earliest legal choice for this prefix is no later. This proves coverage for that order. Different orders cover waiting for a different task to start first. For example, two 6 MiB allocations in a 10 MiB pool cannot coexist. One helper can wait until the first buffer's consumer finishes and reuse the released capacity on that tick. If both must survive to one join, no amount of waiting suffices. The proof assumes the stated lifetimes, deterministic durations, immediate releases and no implicit resources.

## Comparators, checks and claim

The two list schedulers choose respectively lexicographic name order and decreasing upward rank, ties by name. Rank equals mean eligible duration plus the maximum successor rank and mean arrival lag for that edge, zero continuation for a leaf. They pick the first admissible task, minimizing finish then start then worker. Only ordinary CPU tasks may fill earlier gaps. Dispatches and device tasks append on their own lanes. Check currently determined lifetimes after each insertion. Unscheduled readers may extend a lifetime and strand the heuristic. A null heuristic result means abstention. A null joint result claims infeasibility. Report both distinctly. These comparisons are against the specified implementations only.

[judge.py](judge.py) checks every concrete witness separately by tick occupancy, dependency delays, issue order and live pool capacities. A result earlier than the independent optimum or a legal witness where none was expected vetoes the comparison. For each feasible case subtract the reference finish from each completed policy finish in ticks. Require zero regret for every feasible joint result, correct infeasibility on the remainder, no execution failures and a strict completed rank loss. Verify reversal families and the stream control separately. A rank abstention cannot satisfy the strict comparison. Only one prediction batch counts. Replaying stored evidence after opening checks reproducibility.

Run `python3 -I -B docs/research/WP-0096/check.py` from the repository root. It checks public examples including 4.5 ms, invalid witnesses, stale messages, a 128-graph grid cross-check and both history populations. After publication, `python3 -I -B docs/research/WP-0096/reproduce.py` checks the independent challenge and replays the saved predictions and host audit. No device, third-party dependency or network needed.

The next discriminating observation is whether the scan actually extends a request's critical path after charging helper communication and checking output identity. That needs a separate live comparison. A small known-cost optimum alone cannot answer it.
