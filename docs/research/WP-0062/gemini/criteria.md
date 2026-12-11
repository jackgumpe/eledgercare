# WP-0062 Sealed Independent Recovery Criteria (`eld-math-reviewer`)

- **Role / session:** `eld-math-reviewer`, Gemini 4 Neon (requested `xhigh`), conversation `0c581e00-fe3a-4924-8603-fd9d3abb70c2`
- **Owned branch / worktree / base:** `review/wp-0062-recovery`, `w062-gemini`, base `9e091af8a58554e5f386d275cf5c59a757611791` (reservation parent `6f28b71ac071a51737c973cffefe7d2fe1f83ef8`)
- **Sealed status:** Authored before opening any WP-0062 candidate source, logs, or disk data.
- **Question:** Do pre-export ETW recorder loss counts survive bit-for-bit on disk across both a normal WPR stop and a deliberate caller-timeout, and what exact temporal and numeric bounds do those records prove?

## 1. Symbols, Units, and Original Components

- **Arms:** $a \in \{\text{normal}, \text{timeout}\}$ (two serial fixed-work CRC runs, one named WPR instance at a time).
- **Loggers (tracked separately, never merged):** $\ell \in \{\text{system}, \text{marker}\}$ (owned ETW System logger and WPR marker logger).
- **Original counter components (tracked separately, never summed or collapsed):**
  $$c \in \{E, L, R\} \equiv \{\texttt{EventsLost},\ \texttt{LogBuffersLost},\ \texttt{RealTimeBuffersLost}\}.$$
  Each is an unsigned 32-bit `ULONG` in $\{0, 1, \dots, 2^{32}-1\}$. `EventsLost` is measured in **events**; `LogBuffersLost` and `RealTimeBuffersLost` are measured in **buffers**. Summing them is dimensionally invalid. All six pre-export values ($2\text{ loggers} \times 3\text{ components}$) must be recovered and reported individually per arm.
- **Query brackets:** Each `QueryAllTracesW` call $k \in \{1, \dots, K_a\}$ is bracketed by $[t_k^{\text{pre}}, t_k^{\text{post}}]$ on one common monotonic clock (explicit units: ticks, ns, or ms; wall-clock UTC is never used to prove ordering). Each logger $\ell$ is read at an unknown instant $\tau_{k,\ell} \in [t_k^{\text{pre}}, t_k^{\text{post}}]$; System and marker read instants inside one call need not coincide.
- **Presence:** $p_{a,k,\ell} \in \{0, 1\}$ denotes absence ($0$) or unique matching presence ($1$) of logger $\ell$ in snapshot $k$. Duplicate matching entries in one snapshot are an identity failure, not simple presence.
- **Arm milestones (when present in durable records):** CRC work interval $W_a = [t_a^{\text{work\_start}}, t_a^{\text{work\_end}}]$, WPR export start/return $t_a^{\text{exp\_start}}, t_a^{\text{exp\_ret}}$, and post-cleanup query bracket $[t_{\text{clean}}^{\text{pre}}, t_{\text{clean}}^{\text{post}}]$.

## 2. Identical-Session Identity Rule

Two snapshots $k_1 < k_2$ may be compared as counters of one continuous logger lifetime **only if**:
1. Both `QueryAllTracesW` calls succeeded (`ERROR_SUCCESS` / `0`, non-truncated session array) with $p_{a,k_1,\ell} = p_{a,k_2,\ell} = 1$;
2. All recorded static session-identity fields for $\ell$ match identically (owned logger name, `Wnode.Guid`, `LoggerId` / `HistoricalContext` session ID, and any recorded immutable mode/file/creation fields);
3. No intervening snapshot shows $p_{a,j,\ell} = 0$ or a different session identity; and
4. No monotonic session counter regresses.

**ABA restart boundary:** Windows can reuse a `LoggerId` and fixed System GUID if a logger stops and restarts between queries. Continuity across an unobserved gap is therefore **conditional on no intervening session restart** (a runtime/custody assumption reviewed in `/001`, not algebraically proved by snapshot identity fields alone unless a unique per-instance creation nonce/timestamp is recorded).

## 3. Temporal and Numeric Inference Rules

Assume one unbroken session lifetime and **no 32-bit wrap** ($N_c < 2^{32}$), so $v_c(\tau)$ is non-negative and non-decreasing. From a single valid snapshot $k$ reading $v_c(k)$:
- For all $t \le t_k^{\text{pre}}$: $0 \le v_c(t) \le v_c(k)$ (latest guaranteed upper-bound time is $t_k^{\text{pre}}$).
- For all $t \ge t_k^{\text{post}}$: $v_c(t) \ge v_c(k)$ (earliest guaranteed lower-bound time is $t_k^{\text{post}}$; unbounded above).
- Inside $(t_k^{\text{pre}}, t_k^{\text{post}})$: a single snapshot gives neither a guaranteed upper bound nor a guaranteed lower bound $> 0$.

All six cases below follow directly:

1. **Equality ($v_c(k_1) = v_c(k_2) = m$, ordered $t_{k_1}^{\text{post}} \le t_{k_2}^{\text{pre}}$):**
   - **Guaranteed plateau (inner bracket):** $v_c(t) = m$ and $\Delta v_c = 0$ identically for every $t \in [t_{k_1}^{\text{post}}, t_{k_2}^{\text{pre}}]$.
   - **Earliest vs latest knowledge for $m > 0$:** Earliest guaranteed time $v_c \ge m$ is $t_{k_1}^{\text{post}}$ (earliest possible read instant $t_{k_1}^{\text{pre}}$; before $t_{k_1}^{\text{post}}$, only $0 \le v_c(t) \le m$ holds). Latest guaranteed time $v_c \le m$ is $t_{k_2}^{\text{pre}}$ (latest possible read instant $t_{k_2}^{\text{post}}$; after $t_{k_2}^{\text{pre}}$, only $v_c(t) \ge m$ holds, unbounded above). If $W_a \subseteq [t_{k_1}^{\text{post}}, t_{k_2}^{\text{pre}}]$, zero additional loss during work is still proved even when $m > 0$.
2. **Zeros ($v_c(k^*) = 0$ at the latest zero snapshot $k^*$):**
   - Because $v_c(t) \ge 0$ from session start $t_{\text{start}}$, zero pins the lower bound back to session start without requiring an earlier query.
   - **Earliest vs latest knowledge:** Guaranteed $v_c(t) = 0$ for every $t \in [t_{\text{start}}, t_{k^*}^{\text{pre}}]$ (covering all of $W_a$ whenever session start precedes $t_a^{\text{work\_start}}$ and $t_a^{\text{work\_end}} \le t_{k^*}^{\text{pre}}$). The latest guaranteed zero-loss instant is $t_{k^*}^{\text{pre}}$, **not** $t_{k^*}^{\text{post}}$ (losses could occur inside $(t_{k^*}^{\text{pre}}, t_{k^*}^{\text{post}}]$ if $\tau_{k^*} = t_{k^*}^{\text{pre}}$). After $t_{k^*}^{\text{pre}}$, counts are unbounded above.
3. **Change ($v_c(k_2) \ne v_c(k_1)$, ordered $t_{k_1}^{\text{post}} \le t_{k_2}^{\text{pre}}$):**
   - *Increase* ($v_c(k_2) > v_c(k_1)$): At least $\Delta = v_c(k_2) - v_c(k_1)$ losses occurred inside the **outer** window $(t_{k_1}^{\text{pre}}, t_{k_2}^{\text{post}}]$; losses cannot be excluded from either call bracket's interior. If $t_{k_1}^{\text{pre}} \ge t_a^{\text{work\_end}}$, the increase is strictly post-work; if $(t_{k_1}^{\text{pre}}, t_{k_2}^{\text{post}}]$ overlaps $W_a$, work-window zero-loss is falsified/unproved.
   - *Decrease* ($v_c(k_2) < v_c(k_1)$): Impossible under single-session no-wrap monotonicity. Classify `ANOMALY_DECREASE_OR_WRAP` and invalidate monotonic bounds on that series.
4. **Reorder / Overlap:**
   - Inverted bracket ($t_k^{\text{post}} < t_k^{\text{pre}}$) or recorded call order reversing monotonic timestamps: reject affected temporal bounds (`INVALID_BRACKET_OR_REORDER`).
   - Overlapping brackets ($t_{k_1}^{\text{post}} > t_{k_2}^{\text{pre}}$): sampling order between $\tau_1$ and $\tau_2$ is unknown; the guaranteed equality plateau $[t_{k_1}^{\text{post}}, t_{k_2}^{\text{pre}}]$ is empty ($\emptyset$).
5. **Wrap (modulo $2^{32}$):**
   - `QueryAllTracesW` returns residues modulo $2^{32}$. A gain of $q \cdot 2^{32}$ ($q \ge 1$) leaves a counter unchanged; a partial wrap appears as a decrease. Every zero or equality bound is **conditional on no 32-bit wrap** ($N_c < 2^{32}$); ruling out wrap requires an auxiliary rate/capacity assumption, not counter arithmetic alone.
6. **Absence ($p_{a,k,\ell} = 0$ or failed/missing record):**
   - Absence in a valid `ERROR_SUCCESS` non-truncated snapshot is **never** equal to zero loss; the counter at $k$ is unobserved (`NA`).
   - Present at $k_{\text{last}}$ followed by absent at $k_{\text{abs}}$ ($t_{k_{\text{last}}}^{\text{post}} \le t_{k_{\text{abs}}}^{\text{pre}}$) bounds session stop to $t_{\text{stop},\ell} \in [t_{k_{\text{last}}}^{\text{pre}}, t_{k_{\text{abs}}}^{\text{post}}]$.
   - Absence of one logger proves nothing about the other logger.
   - A failed `QueryAllTracesW` call (e.g., `ERROR_MORE_DATA`), missing file, or corrupt record is `INVALID / UNOBSERVED`, never absence or zero.

## 4. Data-vs-Export Semantics

Keep three distinct concepts separate:
1. **Pre-export counter durability (the WP-0062 target):** Bit-for-bit survival and verified disk readback of pre-export (and post-attempt/cleanup) `QueryAllTracesW` records across both normal stop and caller-timeout.
2. **In-session capture loss vs memory-mode ring overwrite:** Pre-export counters reflect ETW kernel drops up to $t_{k_{\text{last}}}^{\text{pre}}$. In WPR memory mode, overwriting older circular buffers is normal ring behavior and is not necessarily reported as `EventsLost` or `LogBuffersLost`.
3. **Export completeness (not tested or proved by pre-export counters):** Recovering pre-export $(0,0,0)$ does **not** prove zero loss during stop/flush/rundown, does **not** prove the `.etl` file is complete or uncorrupted, and does **not** prove `wpr -stop` succeeded. Conversely, a caller-timeout on `wpr -stop` does **not** invalidate surviving pre-export counter records or imply losses occurred during CRC work.

## 5. Duration vs Numeric Bound

- **Duration bound (provable):** From last present snapshot $k_{\text{last}}$ to first subsequent absent snapshot $k_{\text{abs}}$, the unobserved loss-exposure tail $\Delta t_{\text{unobs},\ell} = t_{\text{stop},\ell} - \tau_{\text{last}}$ satisfies:
  $$0 \le \Delta t_{\text{unobs},\ell} \le t_{k_{\text{abs}}}^{\text{post}} - t_{k_{\text{last}}}^{\text{pre}}.$$
  If logger $\ell$ is never observed absent, $\Delta t_{\text{unobs},\ell} \in [0, \infty)$.
- **Numeric bound (never implied by duration):** Any positive unobserved duration ($\Delta t_{\text{unobs},\ell} > 0$) gives **no upper numeric bound** on terminal loss counts: $v_c(t_{\text{stop},\ell}) \in [v_c(k_{\text{last}}), \infty)$ (conditional on no wrap/restart). Never convert a short unobserved duration into a numeric loss bound.
- **Worked checks and counterexample:**
  - *Zero case:* $k_1$ at $[10.000, 10.002]\text{ s}$ reads $(0,0,0)$; same-session post-timeout $k_2$ at $[12.000, 12.003]\text{ s}$ reads $(0,0,0)$; post-cleanup $k_3$ at $[13.000, 13.002]\text{ s}$ sees absence. Guaranteed $(0,0,0)$ holds on $[t_{\text{start}}, 12.000\text{ s}]$; stop lies in $[12.000, 13.002]\text{ s}$; $\Delta t_{\text{unobs}} \le 1.002\text{ s}$; terminal numeric count is $\ge (0,0,0)$ and **unbounded above**.
  - *Non-zero equality:* If $k_1$ and $k_2$ both read $(2,0,0)$, `EventsLost` $= 2$ is guaranteed only on $[10.002, 12.000]\text{ s}$ (before $10.002\text{ s}$, `EventsLost` $\in [0, 2]$), while `LogBuffersLost` and `RealTimeBuffersLost` remain $0$ on $[t_{\text{start}}, 12.000\text{ s}]$.
  - *Duration $\not\Rightarrow$ count counterexample:* $k_1$ at $[10.000, 10.001]\text{ s}$ reads $(0,0,0)$ and $k_2$ at $[10.050, 10.051]\text{ s}$ sees absence. Here $\Delta t_{\text{unobs}} \le 51\text{ ms}$, yet rundown/flush can still drop $10^5$ events in those $51\text{ ms}$; terminal count stays unknown.

## 6. Independent Disk Readback and Sealed Decision Rule

### Readback Requirements
- Read raw durable disk files directly (never rely on chair summaries or derived reports).
- Recompute exact byte lengths and SHA-256 hashes of every disk record and verify bit-for-bit equality against recorded manifests/checksums.
- Independently parse arm/mode linkage (normal stop vs deliberate caller-timeout), fixed CRC unit ID, `QueryAllTracesW` return status, monotonic brackets, System and marker session identities, presence/absence, and all three original counter components.
- Check pre-export persistence ordering ($t_{k_{\text{pre}}}^{\text{post}} \le t_a^{\text{persist}} \le t_a^{\text{exp\_start}}$) when recorded; if no persistence timestamp is recorded, report that ordering as unverified from disk bytes alone. Note that post-hoc disk readback verifies survival across process exit/timeout, not power-loss hardware cache flushing.

### Sealed Verdicts (Evaluated Per Arm and Jointly)
1. **Counter Durability Verdict (primary WP-0062 gate):**
   - **`DURABLE_PASS`:** Both arms pass bit-for-bit disk readback and SHA-256 verification; arm modes match intent (`normal` completed, `timeout` actually hit caller-timeout); both owned loggers (`system`, `marker`) are uniquely identified and present pre-export with all 6 original components recovered per arm; all brackets are valid monotonic intervals with no ordering or counter-decrease anomalies.
   - **`DURABLE_PARTIAL`:** Pre-export disk records survive bit-for-bit with all 6 components per arm, **but** an execution condition or post-attempt check failed (e.g., `timeout` arm did not actually time out, or post-export/post-cleanup record is missing/failed).
   - **`DURABLE_FAIL`:** Either arm fails bit-for-bit readback or checksum verification, misses either required logger or any original component pre-export, shows duplicate/ambiguous logger identity, or exhibits inverted brackets or an unresolvable counter decrease.
2. **Cleanup Verdict (reported separately):**
   - **`CLEANUP_PASS`:** Valid `ERROR_SUCCESS` post-cleanup disk records confirm absence ($p = 0$) of both owned loggers on both arms.
   - **`CLEANUP_FAIL`:** Either owned logger remains present ($p = 1$) in a post-cleanup snapshot.
   - **`CLEANUP_UNVERIFIED`:** Post-cleanup snapshot is missing, failed, or fails readback/checksum verification.
3. **Knowledge Bounds Output:** For every one of the 12 original series ($2\text{ arms} \times 2\text{ loggers} \times 3\text{ components}$), report separately: pre-export and post-attempt raw values, identical-session linkage status, guaranteed temporal interval(s) (under no wrap/restart), unobserved tail duration bound, and explicit `UNBOUNDED / UNKNOWN` terminal loss count.

### Falsifiers
Any single byte/hash mismatch on disk readback, missing logger or counter component pre-export, failed timeout trigger on the timeout arm, leaked post-cleanup session, inverted bracket, or same-session counter decrease falsifies the corresponding `PASS` verdict.
