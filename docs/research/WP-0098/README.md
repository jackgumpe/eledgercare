# Does a second CPU process finish the repeat scan in time?

For one verified Linux prefix, the next 35-ID exclusion mask depends only on the previous 1,024 committed IDs. Its computation can start before the next call scores that prefix. The device still runs the same operations in the same order. Only the issuer writes scores, then the native page guard and greedy choice run as before. This is a host scheduling test. It measures neither GPU offload nor intervals of simultaneous CPU and GPU instructions.

## What counts as early

Follow the [finite plan](../../coordination/WP-0098/plan.md) and [matched controls](../WP-0097/amendment.md). One block for pages 25–27 and one for 4–6. One real request per arm in each block. All use summary reuse, ordered Entmax, twelve replayed routers and eager main projections. Start with an additional unmodified warm-up. The first block uses rolling, inline, early, late and original in that order. The second reverses it. This is a diagnostic. The order does not cancel drift or provide a speed estimate.

For a given choice, let s and e be the issuer's send entry and exit, f the end of computation on the helper, g the issuer's entry into the host guard, p the end of its nonblocking readiness poll, a the return of any subsequent blocking poll and r the completion of receipt and identity checks. Timestamps use a shared monotonic clock in nanoseconds. A readiness hit means that the first poll found a reply and a=p. An early compute finish means f≤g. Those events differ because a response still needs serialization, transmission and scheduling. For example, f=80, g=90 and first receipt at 110 can give a 10-unit compute lead and a blocked poll.

For H, attribute e−s and r−g to the observed issuer brackets. For C, the late send is already inside r−g. For I and R, r−g covers inline work. The receive bracket stops before the final timing checks and any write. The whole request clock covers these costs, graph acquisition and disposal, helper lifetime, rendering, model call, parsing and output storage through synchronization. It excludes independent CPU reconstruction and diagnostic file publication after timing. It also excludes the one-time model load. Do not add the helper's elapsed time to issuer time.

Count all post-prefill decisions including stop. Also show the subset with prefix length at least 35 and the shorter prefixes separately. Use the original prefill choice as a separate observation. If most eligible H sends on either window lack a reply at the first poll, reject the idea that replies are usually ready across both. A first-poll hit can still have high handoff cost. Compare the issuer brackets with the same calculation inline and with the rolling index. A difference of whole requests from one block is descriptive only. Failed or missing decisions, changed outputs or unverified shutdown withhold the result.

## Source and invariants

[Bridge](bridge.py) uses the pinned generation code's line 1161 before prefill. Line 1189 follows nonterminal append. It independently evaluates the context bound and loop budget before releasing the next token. N keeps the original function. On R, I, C and H the observer records one replacement callback at the original site per guarded choice. The replacement receives the actual caller's arguments, validates the prefix and uses [the assigned host implementation](host.py). The old function and observer entry are restored on exit. The child sees committed IDs only and cannot write device scores.

At offset zero history is empty. A successful response matches its request, offset and last accepted ID. By induction each checked update extends the right history by exactly one ID. The helper only needs the longest suffix of length 1,024 since no candidate span starts earlier. The last 34 IDs are compared with each eligible earlier 34-ID prefix and every distinct following ID is banned. The reference and separated methods therefore identify the same set for this fixed unwhitelisted profile. The rolling implementation preserves multiplicity and expires the oldest span. For 35 consecutive identical IDs the repeated ID is already banned. At 34 it cannot be. [CPU checks](host_test.py) include nonempty sets, eviction and stale replies. The observed natural masks were empty in WP-0096. Real exposure to positive GPU writes remains an empirical limitation if the same histories recur.

[Worker](page_worker.py), [experiment](experiment.py) and [reader](report.py) adapt the WP-0092 worker, router lifetime checks and evidence chain. [Supervisor](page_lease.py) adapts the WP-0094 binding. IDs, bytes, pages, stops, observed calls and positions must agree with frozen stock for each request. For each arm substitute both tested windows in the 16-window register and require the original digest. Fourteen windows are saved evidence. No new 48-page run is claimed.

## Offline checks

Use CPython 3.12 from the repository root. No dependency installation or model invocation is required for the first two checks. The last command requires sealed evidence.

```bash
python3 -I -B docs/research/WP-0098/check.py
python3 -I -B docs/research/WP-0098/host_test.py
python3 -I -B docs/research/WP-0098/report.py
```

The chair additionally checks real CPU tensors before and after page processing with the isolated WP-0066 interpreter and `check.py --torch-cpu`. No instruction here grants a live release.
