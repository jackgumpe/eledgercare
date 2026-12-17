#set document(title: "How much page time can the CPU save?", author: "eLedgerCare research · eld-coordinator", date: none)
#let ink = rgb("#122c44")
#let teal = rgb("#006c65")
#let pale = rgb("#e6f3f0")
#let copper = rgb("#9c420f")
#let muted = rgb("#475e71")
#let grey = rgb("#edf2f5")
#let tiny(x) = text(font: "DejaVu Sans Mono", size: 8pt, fill: muted, x)
#let rule() = line(length: 100%, stroke: 0.5pt + rgb("#b7c9cf"))
#set page(paper: "us-letter", margin: (top: 0.82in, bottom: 0.75in, left: 0.83in, right: 0.83in),
  header: [#tiny[eLedgerCare   /   RESEARCH     #h(1fr) WP-0063    ·    17 DEC 2026]#v(-3pt)#rule()],
  footer: context [#rule()#v(-3pt)#tiny[WINDOWS   /   SINGLE-PAGE LATENCY #h(1fr) #counter(page).display("01")]])
#set text(font: "Libertinus Serif", fill: ink, size: 11.5pt, lang: "en")
#set par(leading: 0.59em, spacing: 0.88em)
#show heading.where(level: 1): set text(size: 21pt, weight: "bold", fill: ink)
#show heading.where(level: 2): set text(size: 13pt, weight: "bold", fill: teal)
#show link: set text(fill: teal)
#let small(body) = block(text(size: 9.6pt, fill: muted, body))
#let note(body) = block(width: 100%, fill: pale, inset: (x: 11pt, y: 8pt), stroke: (left: 2pt + teal), body)
#let tbl(cols, ..args) = block(width: 100%, {
  set text(size: 10pt)
  set par(leading: 0.42em)
  table(columns: cols, inset: (x: 6pt,y: 4pt), stroke: none,
    fill: (_,r) => if r==0 {ink} else if calc.odd(r) {grey} else {white}, ..args)
})
#let th(s) = text(fill: white, weight: "bold", s)
#let repo = "https://github.com/jackgumpe/eledgercare/blob/287db652faf967524798ed21b44e5fc6cc62688f/"
#let paper(p, label) = link(repo + "docs/research/" + p, label)
#let src(p, label) = link(repo + "research/astra/sources/hf-" + p.replace(".py#", ".py.txt#"), label)
#let finding(k,r,label) = link(repo+"docs/agent-reports/eld-coordinator/WP-00"+k+"/"+r+"_verification_eld-coordinator.md", label)

#text(26pt,weight:"bold")[How much page time can the CPU save?]
#v(-3pt)
#text(13pt,fill:teal)[How much of a seven-second difference could a change to submission recover?]

The baseline is a resident Baidu Unlimited-OCR-2 worker on Windows, ordinary depth, batch one, original BF16 checkpoint and greedy decoding. A useful change would deliver the same ledger page sooner. Changing any native token, text byte, guard decision, stop, page or source link disqualifies it.

#note[*Decision.* Keep the native path. A faster sixth read localizes a difference to generation. It supplies no positive lower bound on removable host work. Propose one matched delay test at the native token read before considering per-call rotary replay. No live trial is released.]

== Where the difference appears
#let bar(label,t,color) = grid(columns:(24pt,1fr,56pt),align:(left,horizon),column-gutter:6pt,
  tiny(label), block(height: 10pt, width:100%,fill:grey,block(height:10pt,width:(t/50)*100%,fill:color)),tiny(str(t)+" s"))
#block(inset:(x:10pt,y:7pt), width:100%, [
#bar("A1",47.636,teal)
#bar("A2",47.939,teal)
#bar("A3",47.417,teal)
#bar("A4",47.948,teal)
#bar("A5",48.331,teal)
#bar("A6",40.786,copper)
])
#small[Figure 1. Synchronized page seconds from zero to 50, in acquisition order. Six scored calls on one synthetic page in one resident session. One short warm-up excluded. #paper("WP-0056/evidence/summary.json","WP-0056 records").]

Every call returned the same 363 IDs, UTF-8 text, linked page and native stop. The six times span 18.497854% of the minimum. For any clock $Z$ define $Delta Z = (sum_(i=1)^5 Z_i)/5 - Z_6$ in seconds. The first five pages averaged 47.8542666 s. Read six took 40.7860450 s. Both groups used exactly the same treatment. The contrast describes these six reads on this host and this page.

#tbl((1fr, 96pt), th[Disjoint pieces of the page clock],th[Mean less A6],
[First to last streamer entry, including intervening work],[+7.06334578 s],
[Last streamer entry to generation return],[+0.01893652 s],
[Before the first callback and after generation return],[−0.01406070 s],
[*Synchronized page*],[*+7.06822160 s*])

The two streamer stamps are taken inside entry callbacks. The first-to-last span covers 362 transitions, with callback overhead at the edges. It includes intervening decode work and excludes the final return. A6 was selected after seeing the results. It has no randomized comparator and may reflect a change of execution rate. The evidence identifies where to ask the next question.

#pagebreak()
= What the submitting thread clock can prove

For each read, let $P$ be the wall span between progress marks, $T$ the synchronized page and $D$ the interval from first streamer entry to generation return. All durations are in seconds. $C$ is the submitting thread’s user plus kernel charge between samples. Write $X$ for its actual running time inside $D$ and $Y$ for running time elsewhere between the samples.

#small[#paper("WP-0056/stock.py#L54-L73","stock.py") brackets #paper("WP-0055/harness/wp55.py#L317-L374","run_row"). The first synchronization precedes the page clock. A final synchronization precedes its end. Parity, fingerprinting and publication extend the CPU bracket. #paper("WP-0015/astra/native.py#L23-L54","StageMonitor") records callbacks. The ordinary arm keeps #paper("WP-0055/harness/wp55_observe.py#L54-L95","CommonMonitor") and its vision fences.]

Assume nested, fixed wall marks, one continuing thread, at most one CPU second per wall second and $abs(C-X-Y) <= epsilon$ for the entire delta. No calibration establishes $epsilon$. The bracket contains $D$ and fits in $P$, so $0 <= Y <= P-D$, $0 <= X <= D$. Subtract the largest and smallest possible $Y$ and intersect with the inner interval.
$ L = max(0, C-epsilon-(P-D)) <= X <= min(D, C+epsilon) = U $
For any $x$ in this interval choose $y=max(0,C-epsilon-x)$. Then $y <= P-D$ and $C-epsilon <= x+y <= C+epsilon$. This proves sharpness in the relaxed model with unknown bracketing slack. It does not claim all schedules physically occur. Reject $L>U$. If $P=D$ and $epsilon=0$, feasible $X=C$. If $C<=P-D$ the lower endpoint is zero.

#tbl((35pt,1fr,1fr,1fr,1fr,1fr), th[Read],th[$P$],th[$D$],th[$C$],th[$L$ at 0],th[$U$ at 0],
[A1],[47.6760],[46.8967],[46.6563],[45.8769],[46.6563],
[A2],[47.9871],[47.3223],[47.1250],[46.4603],[47.1250],
[A3],[47.4586],[46.7809],[46.7656],[46.0879],[46.7656],
[A4],[47.9874],[47.3240],[47.1250],[46.4615],[47.1250],
[A5],[48.3744],[47.7482],[47.5156],[46.8895],[47.5156],
[A6],[40.8241],[40.1321],[40.3125],[39.6206],[40.1321])

For A6, outside time is at most 0.6919367 s. Its zero-error lower bound is $40.3125-0.6919367=39.6205633$. The difference lies in $[overline(L) - U_6, overline(U) - L_6]$, where bars average reads 1–5. Subtracting opposite extrema requires no independent sampling assumption.

#tbl((1fr,1fr,1fr,1fr),th[Error per read],th[Minimum $L/D$],th[Low $Delta X$],th[High $Delta X$],
[0 s],[97.826%],[6.2231 s],[7.4169 s],
[0.10 s],[97.612%],[6.1231 s],[7.6000 s],
[1.00 s],[95.693%],[5.2231 s],[8.5939 s],
[1.50 s],[94.627%],[4.7231 s],[9.0939 s])

Requiring $L >= 0.95 D$ gives $epsilon <= C-P+0.05 D$ on a feasible row. A1 limits the common budget to 1.32510354 s. The submitter’s 275.5 of 281.65625 process CPU seconds (97.8143%) has a different denominator. Neither ratio distinguishes useful computation from active waiting.

The charge contrast is 6.725 s, of which 4.290625 s is user time and 2.434375 s is kernel time over the full brackets. Both include potentially unrelated work. If the outer span could be understated by $u$ or the inner span overstated by $v$, add $u+v$ to the margin subtracted in $L$ and cap $U$ at an independently justified upper bound on $D$.

#pagebreak()
= Late entry is visible in a different run

#finding("58","002_2026-12-08","WP-0058") profiled forwards 201 and 202 on one page without an OCR warm-up. #paper("WP-0059/findings.md","WP-0059") revisited that same trace. The 6,686 kernels and 288 copies are 6,974 uniquely correlated device activities on one recorded stream. The 6,973 positive interior gaps share a worker and a clock calibration. Treating them as independent pages would create spurious precision.

== Two ways to align the same timeline
Let device time $z$ map to host time $z+delta$ with one offset across this window. In nanoseconds, an activity $i$ has device endpoints $s_i,e_i$ and matched host API entry and return $a_i,b_i$. A device start requires a prior host entry, so $s_i+delta >= a_i$. Completion must precede a covering fence return $r_i$. With the archived 500 ns allowance on each difference,
$ ell = max_i (a_i-s_i)-500, quad u = min_(i " fenced") (r_i-e_i)+500. $
First use the next device synchronization begun after the host call returned. Additionally using the two identified blocking scalar reads requires the same-stream copy-to-return dependency to be correct. The latter upper bounds are 344,335 and 5,256 ns. Offset stability is an assumption. The allowance is inherited from the archive.

For gap $i$ from $e_i$ to $s_(i+1)$, classify late if $a_(i+1)> e_i+u$, returned if $b_(i+1)< e_i+ell$, and uncertain otherwise. For $f_i=min_(j>i) a_j$, the least duration before any future visible issue is
$ l_i = max(0,min(s_(i+1)-e_i, f_i-e_i-u)). $
The clipped duration falls as the offset increases, so the common upper endpoint minimizes the whole sum. For a 50 µs gap with $f_i-e_i=20$ µs, an upper shift of 5 µs leaves 15 µs. A 25 µs shift leaves no guaranteed delay.

#tbl((1fr,44pt,61pt,65pt,69pt),th[Offset interval, µs],th[Late],th[Returned],th[Uncertain],th[Sum, ms],
[−10.646 to +104.154],[991],[91],[5,891],[193.479],
[−10.646 to +5.256],[6,846],[91],[36],[592.898],
[−110.646 to +204.154],[211],[25],[6,737],[145.455])
#small[The third row expands the first by 100 µs at both ends. A returned API may still have work queued below it. Physical submission was unobserved. The sum bounds time in this trace only.]

== Why the timings stay separate
In #finding("55","004_2026-12-06","WP-0055"), stock varied by 7.577 s between reads, exceeding both observer differences of 5.171 and 3.914 s. WP-0059 localized three waits totaling 72.438 ms with frame-walk and storage-completion evidence. Their origin and frequency without profiling remain unknown.

#finding("60","004_2026-12-08","WP-0060") had 15 fully valid recorder outcomes in 16 checksum runs. #finding("61","006_2026-12-10","WP-0061") left the across-eight-pair CRC contrast unresolved. #finding("62","003_2026-12-11","WP-0062") recovered all 12 pre-export zero loss counters, leaving terminal losses unknown. None calibrates observer cost for ordinary OCR.

#pagebreak()
= What would make a page finish earlier?

Write one execution as an acyclic graph of ordered events, with a vertex for each non-overlapping piece of work on each resource. For a given realized path $z$ (eager $E$ or candidate $G$), let $d_v^z$ be the duration of vertex $v$ in seconds. Include stalls or external releases as time constraints, resource serialization as edges, and synchronization as a join. Let $F_v^z$ denote finish time measured from the page start.
$ F_v^z = d_v^z + max_(w in "pred"_z(v)) F_w^z, quad T_z = F_"end"^z. $
An empty maximum is zero. By induction over the order, this is the longest predecessor path plus the current duration. A join takes the later endpoint. Represent a wait by that dependency, charging only extra overhead separately. Do not charge the wait again as a full serial task. A change may alter the edges or timings, so the two graphs need separate evaluation.

== Why a busy thread need not be the limiting path
In a 100 ms inner interval with 98 ms of thread time, one schedule uses 90 ms for serial issue, 8 ms for other CPU work and 2 ms off CPU. Another uses 8 ms of host issue while independent work already runs, then 90 ms polling an endpoint fixed at 98 ms and 2 ms off CPU. Both can consume the same user and kernel totals. A 4 ms reduction in exposed issue saves 4 ms in the first and extends polling by 4 ms in the second. A log of CPU totals alone has no way to choose.

More generally a join at $max(h,g)$, host readiness $h$ and independent device readiness $g$, saves $min(x,max(0,h-g))$ for a host reduction $0 <= x <= h$ with $g$ fixed. Split the cases $h<=g$, $h-x >= g$ and $h-x<g<h$. This formula does not apply if the change also shifts the release of the device work. In particular, a later submission can move both endpoints.

== A page-level opportunity budget
Let $N$ be the number of pages using one setup, $H$ incremental setup seconds and $q$ the required fractional saving. The exact criterion is $sum_j (T_(E,j)-T_(G,j)) >= q sum_j T_(E,j) + H$. For a representative stock time of 47.8542666 s, the following amounts must be recovered per page before setup. The reference is the first-five mean, chosen for illustration.

#tbl((1fr,1fr,1fr,1fr),th[5%],th[10%],th[15%],th[20%],
[2.392713 s],[4.785427 s],[7.178140 s],[9.570853 s])

If $m$ covered calls account for the entire end-to-end difference, their average net contribution must reach $(q T_E + H/N)/m$. With 8,000 hypothetical covered calls and no setup, 5% needs 299.09 µs per call. Zero coverage cannot qualify. Copies, buffer protection, waits and fallback are inside $T_G$. A count of calls times an inclusive host span can double-count overlap or miss new bottlenecks. Actual coverage and the exposed saving per call are unknown.

#pagebreak()
= Which change is small enough to evaluate?

#tbl((119pt,1fr),th[Candidate],th[What would make it worth choosing],
[Host launch or Python work],[Earlier completion when useful issue is shortened. Inclusive framework frames can also contain recording and driver waits.],
[Allocation or routing],[Identify repeated exposed allocation on ordinary calls. A few heap samples or a gate projection leading under just one calibration cannot rank a rewrite.],
[Device or token dependence],[If progress is gated by the selected token or device completion, shortening parallel issue may have no effect. Preserve both dependencies.],
[Observer or blocking cost],[Resolve measurement-specific effects if the claimed gain exists only under observation. The durable CRC journal cannot establish this.],
[Per-call rotary replay],[A small reversible arithmetic boundary with explicit parity tests. Useful as a future comparison if exposed cost and coverage are credible.])

== A concrete candidate, conditional on identity
#paper("WP-0057/rotary-audit.md","WP-0057") describes the cut. The profiled pair of forwards shows 24 main and 24 indexer calls. Host scopes span 56.065 ms, matched API intervals 26.740 ms, and 528 device activities 0.798 ms in union. Those spans overlap. This makes repeated dispatch plausible without establishing a full-page opportunity of 2.393 s.

For an eligible step, integer token coordinate $t$ and page coordinate $p$ each have shape $[1,1]$. Let $f$ and $g$ be the actual placed frequency buffers of lengths 63 and 1, each converted to FP32. Broadcast their products across the last axis. With autocast off and brackets denoting concatenation,
$ a = [ "FP32"(t) f, "FP32"("int64"(p) mod 2) g ], quad b = [a,a], $
$ E(t,p) = ("BF16"(cos b), "BF16"(sin b)), quad
 G(t,p) = "replay"(t',p',f,g). $
Here $a$ has width 64, $b$ width 128 and each result shape $[1,1,128]$. The primed inputs are staged copies after the native coordinate advance. Replay would execute exactly the same casts, operations and rounding. Changing to a fused approximation or sharing the two calls requires a different proof.

#note[*Lifetime condition.* In #src("modeling_deepseekv2.py#L483-L513","DASH decode") the main pair feeds Q/K rotation before the cache update. The indexer can produce another pair, take a 1D path or reuse the main pair. Preserve those choices. Keep separate storage or prove every last read precedes overwrite on all streams, including aliases.]

From equal entering state, equal inputs, frequencies, operations, results and lifetimes give equal rotation inputs. With equal deterministic continuation the next state agrees. Induction requires this at every eligible call. At page 2 the page angle is zero. At page 3 it uses $g$. Reusing a stale input can preserve the shape and violate the induction. Re-entering after a failed staging step can advance twice. Capture support and bit equality remain open.

#pagebreak()
= Which native decisions are protected?

For step $j=0,...,363$, let $y_(0:j)$ be the first $j$ emitted IDs, excluding EOS. The stock state contains this prefix, per-layer coordinates and caches, page count and length, guard history and the next hidden vector. The greedy path forms logits, applies the two guards in order, selects an integer ID, then stops at EOS or appends the ID and continues. The selected ID is a causal input to the next decode. Initial prefill and final EOS explain why 363 emitted IDs can have 364 forward and guard counts.

== What the prefix reveals
Read the #src("modeling_unlimitedocr.py#L583-L628","two guard functions") and the #src("modeling_unlimitedocr.py#L1138-L1199","greedy loop") at the pinned revision. With an empty whitelist, a 35-gram guard and a window of 128, the set of banned next IDs is
$ B_j = { y_(i+34) : max(0,j-128) <= i <= j-35, quad y_(i:i+34)=y_(j-34:j) }. $
Indices start at zero and slice ends are excluded. An empty candidate range gives an empty set. A possible ban must complete a prior 35-gram whose first 34 IDs equal the current suffix. Conversely every match in that index range contributes its last ID. For 35 copies of ID 9, the next 9 is banned. A prefix shorter than 35 has no complete 35-gram.

Let $m_j$ count page markers 128827 in the prefix. Let $k_j$ count IDs since the last marker, or $j$ before the first. Starting at zero, a marker increments $m$ and resets $k$ to zero. Each other ID increments $k$. This is exactly the one-ID update of the stock scanned-prefix rule, hence valid by induction for this append-only path.

#tbl((1fr,1fr),th[First applicable case, one expected page],th[Page guard action],
[$m_j > 1$],[Keep only the current EOS logit],
[$k_j >= 20000$],[Keep marker if $m_j=0$, otherwise EOS],
[$m_j=0$],[Suppress EOS (ID 1)],
[Otherwise],[Leave logits unchanged])

#note[*Reconstruction.* Across all 364 prefixes on this one saved output, the predicted 35-gram ban is always empty. The page guard suppresses EOS once at the empty prefix and otherwise leaves logits unchanged. This is weak coverage of the guard branches. A second marker would require retaining only EOS.]

Equal prefixes and parameters determine the intended actions. The saved call totals cannot show that each actual mask, suppressed position or state transition matched. A future qualification must establish branch and banned-set equivalence, including terminal state, and validate byte equality of both rotary outputs before any positive timing decision. Include marker reset, repeated n-grams and unequal placed frequencies as controls. Treat missing evidence as incomplete and any actual divergence as a veto, even when final text agrees.

#pagebreak()
= Can six pairs decide a five percent gain?

Cloud v0.1 proposes six adjacent stock/replay pairs on a single warmed page, ordered EG, GE, GE, EG, EG, GE. A letter denotes the path, not a timing interval. In pair $j$, write $E_j$ and $G_j$ for synchronized page seconds. For a nonempty group $J$ of pairs and path $Z$, define
$ s(J)=1-(sum_(j in J) G_j + abs(J) H/6)/(sum_(j in J) E_j), quad r(Z)=(max_j Z_j-min_j Z_j)/(min_j Z_j). $
The two disjoint order groups together pay setup $H$ once. Keep all twelve assigned slots. Changed output vetoes a positive finding. Missing parity evidence, a changed schedule, unpriced setup, timeout, unexplained fallback, unqualified coverage or a failed safety check makes it incomplete. The draft flags either $r>5%$ as unstable, then requests review only if both order groups save at least 5%. A complete miss is a hold. This is a local screen.

== Two ways the rule can mislead
#tbl((1fr,105pt,122pt),th[Constructed schedules],th[Screen],th[Known effect],
[Use the six ordinary times as $E_j$ and $G_j=0.94E_j$ with zero setup. Both paths share every shock.],[Unstable. Each spread is 18.50%.],[Exactly 6% faster in every pair.],
[Assign intrinsic slot times (s) 1, .94, .94, 1, .94, 1, 1, .94, 1, .94, .94, 1. Each slot takes its assigned time whichever path runs.],[Review. Both orders save 6% and spreads are zero.],[Zero causal effect in every slot.])

The second example fixes the slot sequence in advance. Reversing some pairs balances a common position effect but cannot defeat an arbitrary time pattern aligned with a known schedule. The first example shows why failure of a stability requirement alone cannot refute an effect. Preserve that warning separately from a paired estimate.

== The smallest detectable claim depends on assumptions
Uniformly randomizing which three pairs start with E gives $binom(6,3)=20$ balanced assignments. Under a sharp null of no effect in any slot, no interference and fixed outcomes, enumerate $sum_j(E_j-G_j)$ over those assignments. In the second example the four sums −360, −120, 120 and 360 ms occur 1, 9, 9 and 1 times. The most extreme one-sided tail is 1/20 and the absolute two-sided tail 2/20. This illustration gives no p-value for the fixed order, no power guarantee and no test of a 5% minimum effect.

For each order, define slack $M_J=sum_(j in J)(0.95E_j-G_j)-abs(J)H/6$. If nuisance shifts each paired margin by at most $b$ seconds and setup can be understated by $h$ seconds, the margin can lose $abs(J)(b+h/6)$ by summation. A robust pass needs at least that much slack. With 1 s versus 0.94 s and $H=0.060$ s, the slack is zero. One extra nanosecond fails. No archive bound on $b$ justifies a six-pair promise. If $b=0.02$ s and $h=0$, even a 1 s versus 0.94 s comparison without setup leaves only 0.01 s per pair of slack. That would fail the robust criterion.

#pagebreak()
= A delay can test one side of the argument

The first completed Fable pilot memo proposes inserting delays into standalone rotary dispatch. Its most useful contribution is an asymmetry. A small delay that disappears can expose slack in a fixed schedule. A delay that survives cannot tell us how much time a rewrite would recover.

== What transfers from the memo
For a fixed execution with unchanged dependencies, add $x$ seconds to each of $m$ selected host sites. Suppose finish time is $T(x)=max_p (a_p + k_p x)$ over a finite fixed set of paths, with path intercept $a_p$ in seconds and $0 <= k_p <= m$ sites on that path. This excludes changes to batching, cache, clocks or issue count. For $x,d>0$ with feasible durations at $-d$, let $beta_x=(T(x)-T(0))/(m x)$.
$ 0 <= T(0)-T(-d) <= m d beta_x, quad 0 <= beta_x <= 1. $
Each line is nondecreasing with slope at most $m$, as is their upper envelope in the secant sense. Choose a maximizing path at zero. Its slope times $d$ upper-bounds the saving at $-d$, and its slope times $x$ lower-bounds the increase at $x$. This proves the inequality, including ties. It does not cover replacing eleven launches with three.

For one site let $T(x)=max(10+x,10)$ ms. An extra millisecond appears in full, while removing a millisecond saves nothing. Alternatively, one unit of measured slope can coexist with almost universal waiting if most waits are short relative to the dose. A high slope does not refute waiting in general. Low slope can come from overlap without polling.

== What would change the choice
Fable's illustrative ceiling of 8,712 calls assumes 24 eligible calls at every one of 363 singleton forwards. With that coverage, a 5% gain needs 274.646 µs net per call. A model that saves exactly 8/11 of each period with zero added costs needs about 377.638 µs of original period. Neither assumption was measured. An isolated loop’s synchronized time divided by its count measures throughput with its own queue and drain, so it cannot set a hard page cutoff.

The memo's 56.629 ms and the trace's 56.065 ms use distinct endpoints. Summing all 48 matched outer QPC brackets gives 56.628700 ms and the inner Kineto brackets give 56.065000 ms. The 0.563700 ms difference is a bracket difference. It is no estimate of the overhead absent instrumentation. Nor is a page mean an upper bound on forwards 201 and 202. We withhold the memo's estimated inflation, projected speed and rules based on them.

#note[*Choice.* Preserve Fable’s delay idea, move the delay across one existing native dependency and compare equal doses. This avoids modifying the inside of a CUDA issue or assuming standalone timing transfers. It tests local readiness. Opus’s alternative of changing synchronization policy would also alter wake-up costs across many sites.]

#pagebreak()
= One proposed test at the native token read

#text(fill:copper, weight:"bold")[Design only. Two matched, instrumented stock reads of the existing exposed page.]
Use the greedy branch of #src("modeling_unlimitedocr.py#L1165-L1196","the native generation loop"). After the argmax tensor exists, the host needs its integer before checking EOS. Keep the argmax, conversion and control flow exactly once. Move a calibrated busy delay from immediately before that conversion to immediately after it, still before the EOS test. No extra fence, replay, graph, Kineto or stack capture.

== Why this contrast
Let $w$ be the host time to request the scalar, $r$ the time its independent prerequisite is ready and $c$ the remaining fixed conversion and instrumentation cost, in milliseconds from the same local start (for $c$, a duration). With a matched dose $d$, fixed readiness and no interference,
$ L_"pre" = max(w+d,r)+c, quad L_"post" = max(w,r)+c+d, $
$ A=L_"post"-L_"pre" = min(d, max(0,r-w)). $
Split at $r <= w$, $w < r < w+d$, and $r >= w+d$. With $d=8$ ms the predictions for 0, 3 and 12 ms of slack are 0, 3 and 8 ms. A read that itself triggers work can give zero even if it waits a long time. This contrast locates a prerequisite that progresses during host work. It cannot identify the driver instruction, polling policy or the cause of A6.

== Minimum comparison under position and run effects
Use positions $j=1,...,362$ after the first emitted ID and before the terminal decision. Leave positions 0 and 363 untouched. Randomize one pre and one post within each adjacent pair on read one. Reverse assignments on read two. This is the smallest crossover giving both placements at every retained position. Measure the local interval from just after argmax through conversion and delay, with identical wrappers. Also retain full synchronized page clocks. Two pages supply one diagnostic, never 362 independent pages.

Average post minus pre at matched positions, then divide by $d$ to get $hat(a)$. A fixed position effect cancels by subtraction. An additive shift common to a whole read cancels because 181 positions have each orientation. If residual contrast error averages at most $B$ ms in absolute value, bound mean absorbed fraction by $hat(a) plus.minus B/d$ intersected with $[0,1]$. Reject an empty interval. Arbitrary carryover is not covered. A post-only stall of 8 ms on a serial path mimics full absorption.

#note[Eight milliseconds is an illustrative stress dose. It adds 2.896 s of requested host work per page, above the 2.393 s opportunity scale. A smaller dose caps the observable contrast. Neither the dose nor the absorbed time is a proposed speedup. Changing the host regime invalidates the fixed-readiness interpretation.]

#pagebreak()
= What result would change the decision?

A material difference would redirect investigation to readiness before the integer read. A null would remove that one explanation for large absorbable delays under the stated controls. A small local overlap can coexist with a large page cost elsewhere. Neither observation releases a graph substitution.

== Admission, falsifiers and abstention
Before a later release, qualify the unchanged source contract, same raster, resident state, native entry conditions, monotonic time, dose accuracy and safety limits. Freeze the random draw, position log, error budget and all stopping criteria before outcomes. A purely serial control must show near-zero absorption and a separately known ready-late gate must show near-unit absorption for the same wrappers. Record both actual doses and clock overhead. These controls test apparatus only. They cannot certify natural drift or interference on a page.

*Proposed local contrast.* Define near-serial as mean absorbed fraction at most 0.2 and long overlap as at least 0.8 of this dose across the 362 positions. These are separated operating hypotheses, not a partition of nature. Require a justified $B$ covering differential dose error, clock placement, perturbation, carryover and position-by-run effects. For $d=8$ ms and illustrative $B=0.8$ ms, a mean difference of 7.4 ms gives $[0.825,1]$ after clipping. A 0.4 ms difference gives $[0,0.15]$. A 4 ms difference gives $[0.4,0.6]$, excluding both extremes. Missing justification leaves only sensitivity analysis.

#tbl((125pt,1fr),th[First applicable outcome],th[Disposition for this local question],
[Changed native decision],[Veto. Include all 364 decisions, 363 IDs and text, page and source bytes or links, on both reads.],
[Missing data or invalid control],[Incomplete. Include timeouts, altered order, unverified readiness assumptions, failed dose or safety gates. No replacement.],
[Lower bound at least 0.8],[Reject near-serial. Prioritize the prerequisite at this boundary before considering dispatch changes.],
[Upper bound at most 0.2],[Reject long advanceable overlap here. Keep host dispatch in consideration without claiming its cost.],
[Other feasible results],[Report which hypotheses are excluded. Hold selection.])

If a waiter is off CPU, it may absorb delay just like a polling loop. For the two reads combined, let $W$ sum the true wait spans in post positions inside the CPU brackets. The total off-CPU allowance is at most $sum_i(P_i-C_i+epsilon_i)$ for feasible whole-delta budgets. Thus at least $max(0,W-sum_i(P_i-C_i+epsilon_i))$ seconds of the waits must be scheduled on CPU. Under the fixed join, $W$ is at least the total absorbed time, after converting units and deducting error. A zero bound is uninformative. Even a positive one cannot prove a specific spin loop.

#note[*Stop.* If a defensible nuisance bound or the native guard evidence is unavailable, hold the comparison. No live experiment is authorized by the analysis.]

#pagebreak()
= Reproduction and scope of the claims

The companion program reads Git objects without loading model code. From a local clone with the archived revision, run the following with Python 3.12 and Git.
#block(fill:grey,inset:9pt,width:100%, text(font:"DejaVu Sans Mono",size:9pt)[python -I -B docs/research/WP-0063/replay.py])
The JSON separates the ordinary rows, the profiled run, reconstructed guards and synthetic tests. Arithmetic uses integer nanoseconds or rational comparisons before display. The small-grid test enumerates the feasible inside and outside busy ticks and rejects impossible charges. The dose example includes an artificial position-by-treatment bias to show why a control can fail. It never waits or invokes a device.

== Amendments to the prior proposal
#tbl((103pt,1fr),th[Source],th[Retained result and consequence of the changed premise],
[Cloud Codex v0.1],[Retain the nested CPU bound and exact-output veto. Separate absolute repeatability from a causal comparison. Fixed order makes an apparent gain possible at zero effect. Neither six pairs nor 5% is established as adequate.],
[Neon, initial bounds],[The assumed error applies to a whole delta. If each cumulative total has error at most $e$, subtraction allows $2e$ per delta. Separate per-component endpoint budgets allow $4e$. The 1/64 s grid cannot supply any of those budgets.],
[Opus, source audit],[Keep the synchronization and observer caveats. Sampled utilization times wall duration cannot certify device service or recoverable host time. Use the observed source ordering to choose an existing scalar boundary.],
[Fable, pilot memo],[Keep the conditional one-sided sensitivity proof. Abandon per-issue delay injection and a standalone cutoff. The endpoint, costs and state of an isolated loop differ from a page.])

The first two scored reads illustrate the distinction between charge and actual execution. Their adjacent samples differ by 15.625 ms even though the progress marks are separated by only 2.0943 ms. The sample interval can include work on both sides of those marks. Treating the mark gap as the counter interval would be wrong. The full independent analysis considers cross-row restrictions. This paper uses the looser row-by-row bound throughout.

== Evidence identification
#small[Author · eld-coordinator, local Codex. WP-0063 offline design, 17 December 2026. Cloud Codex authored the external predecessor. It is preserved in place. The input register contains its hashes, the 49 ordinary files and 18 archive objects. Separate reports and the final disposition govern review status. No comparison arm, calibration, model or hardware ran for this paper.

Archive #tiny[287db652faf967524798ed21b44e5fc6cc62688f] \
Model #tiny[0480966938291445591f69f08a13b041c073a96a] \
Reservation #tiny[88192834986a58f837c948a0dd66df49367a7d6d]]
