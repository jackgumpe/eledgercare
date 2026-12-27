# Can LLA run beside another module without inheriting its privileges?

**Give Local LLM Advancement (LLA) its own experiments and keep a single local owner for shared resources.** Separate worktrees already separate edits. If two modules each keep their own “free” flag for the same device, both can start from free and both can grant it. Adding reviewers after launch cannot prevent this.

The Linux WP-0098 chair recorded the release, service invocation, one worker and four helpers. It checked service shutdown, reacquired the lock and observed zero compute jobs. Keep those checks. Add a way to tell *which* assignment a late return can close.

## My priorities for the team

1. Give the LLA investigator the choice of counterexample and permission to stop a failed idea inside a fixed offline allowance. For the proposed decoder test, start with the repeated control, then try the wrong marker at 895 cached positions. Failed recovery can stop work before timing.
2. Give one independent systems reviewer the frozen inputs and failure drills below. Add a process specialist only if a worker can outlive the supervisor or two accounts disagree about ownership. End that assignment at one reproducible trace or an explicit unknown.
3. Keep assignment, spending limits, live release, cross-module transfer and final disposition with the local chair. More authors can explore disjoint questions without acquiring another device slot or a vote on their own evidence.

## The smallest boundary I would adopt

The host fixes three sets of allowed operations on named objects. Let H be host policy, M the selected workload policy and A the exact assignment. Permit only H ∩ M ∩ A. Unknowns give no permission. Adding a permission to M alone cannot override an exclusion from H or A. Choose M at dispatch. If the sender could select a more permissive M, a workload restriction could disappear.

- **Adjacent policies.** LLA can inspect a pinned synthetic trace and return a counterexample. A hypothetical forms module can inspect its own sample and return a layout review. Neither loads the other's instructions, code, private notes or reviewer roster. To share an observation the chair selects permitted bytes, records origin, limitations and digest, and explicitly admits a read-only copy under a new assignment. A finding carries no right to execute.
- **Evidence.** The chair binds each attempt to its module, source, policy, inputs, plan, author, session, budget and output slots. Charge retries to the same total allowance. Take origin from the dispatch record and its return channel. Accept bounded data under fixed slot names, never a supplied path or executable. Freeze bytes once in chair custody. Review those bytes by digest. Count identical resubmissions once, quarantine conflicts and keep late or failed returns with their original attribution. A negative result can pass review.
- **Execution.** A cooperative offline exercise needs separate writable scratch and a read-only input snapshot per participant. Running untrusted code needs an enforced isolated runner with only those mounts, finite CPU, memory, time and disk, and no credentials, device, network or host sockets. Without that boundary keep it data-only. A shared account and this example provide no OS confinement.

## A delayed return must leave the new owner alone

For each exclusive resource, including devices, ports and writable caches, the chair serializes updates to one durable record. A ticket pairs a strictly increasing generation with the attempt. Open only from free after checking scope, ownership and availability. Record the grant before starting work. Timeout stops further dispatch on that resource and holds the resource. Only a fresh chair check of the exact current ticket, retired invocation and descendants, lock and resource can close it. A worker's message cannot provide that check. On restart hold uncertain resources until reconciled.

Starting free, only a grant installs an owner, and it requires no owner. Only a matching verified close removes one. Every other transition preserves ownership. Thus at most one ticket is current, and an earlier generation can never close a later one. This proof assumes one serialized writer, durable generations and no bypass. It cannot prove a process exited. Use the same physical identity across modules even when local device names differ.

## Try to break it offline

Inspect this example, then run it from the repository root with Python 3.12. The resource is imaginary. Each letter identifies a separate attempt. The host supplies the checks and the frozen review inventory.

~~~sh
sed -n '/^```python$/,/^```$/p' docs/research/WP-0099/boundaries.md | grep -v '^```' | python3 -I -B -
~~~

```python
from hashlib import sha256

host = {"trace", "layout"}
lla = {"trace", "device"}
assignment = {"trace", "layout", "device"}
assert host & lla & assignment == {"trace"}

a = (1, "LLA", "a")
b = (2, "forms", "b")
c = (3, "LLA", "c")

def step(state, event, ticket, checked=False):
    generation, owner, phase = state
    if event == "grant" and checked and phase == "free" and ticket[0] == generation + 1:
        return ticket[0], ticket, "busy"
    if owner is None or ticket != owner:
        return state
    if event == "timeout":
        return generation, owner, "held"
    if event == "close" and checked:
        return generation, None, "free"
    return state

busy = step((0, None, "free"), "grant", a, True)
held = step(busy, "timeout", a)
assert held == (1, a, "held")
assert step(held, "close", a) == held
assert step(held, "grant", b, True) == held
free = step(held, "close", a, True)
other = step(free, "grant", b, True)
assert other == (2, b, "busy")
assert step(other, "close", a, True) == other
new = step(step(other, "close", b, True), "grant", c, True)
assert new == (3, c, "busy")
assert step(new, "close", a, True) == new

raw = b"wrong marker"
inventory = {c: {"trace": sha256(raw).digest()}}

def eligible(origin, label, slot, body):
    return origin == label and inventory.get(origin, {}).get(slot) == sha256(body).digest()

assert eligible(c, c, "trace", raw)
assert not eligible(a, a, "trace", raw)
assert not eligible(b, c, "trace", raw)
assert not eligible(c, c, "../forms", raw)
assert not eligible(c, c, "trace", raw + b"!")
print("Late returns held apart. Only the current frozen trace qualified.")
```

**Cheapest challenge.** Replace `ticket != owner` with `ticket[1] != owner[1]`. The delayed close from `a` now frees `c` despite the intervening forms run. Replay this order against a proposed host before adding agents. Reject the design if any stale close succeeds, if a conflict reaches review or if the genuine current trace is blocked. Independent execution, crash recovery and actual OS enforcement remain open. No speed or cost advantage is assumed.

Evidence comes from `docs/research/WP-0098/evidence/return.json` at `2a1999dc9954452e1510a42f2aba66484b7498e5` and `docs/research/WP-0097/amendment.md` at `de79308a2e694e0f898e8bf307422ec8794f589c`. The late return and forms module are constructed examples. This proposal grants no live authority.
