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
  footer: context [#rule()#v(-3pt)#tiny[WINDOWS   /   SINGLE-PAGE LATENCY #h(1fr) #counter(page).display("1")]])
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

#note[*Decision after independent review.* Keep the native path. Hold both the rotary change and the proposed delay test. A faster sixth read localizes a difference to generation but gives no positive lower bound on recoverable time. The test would miss plausible waits and its order can bias the result.]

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

In Neon's M1 model assume nested, fixed wall marks, one continuing thread, at most one CPU second per wall second and $abs(C-X-Y) <= epsilon$ for the whole delta. No calibration establishes $epsilon$. The bracket contains $D$ and fits in $P$, so $0 <= Y <= P-D$, $0 <= X <= D$. Subtract extreme values of $Y$ and intersect with the inner interval.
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

#tbl((1fr,1fr,1fr,1fr),th[M1 error],th[Minimum $L/D$],th[Low $Delta X$],th[High $Delta X$],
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
In a constructed 100 ms interval with 98 ms of CPU time, one schedule uses 90 ms for serial issue, 8 ms for other CPU work and 2 ms off CPU. Another uses 8 ms of issue while independent work runs, then 90 ms polling an endpoint fixed at 98 ms and 2 ms off CPU. Both can have identical charges. A 4 ms issue reduction saves 4 ms in the first and extends polling by 4 ms in the second. This is a counterexample for aggregate clocks. It assigns no actual device duty cycle. Waiting could also occur while an idle device awaits a driver flush.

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

== The smallest arithmetic candidate
#paper("WP-0057/rotary-audit.md","WP-0057") describes the cut. The profiled pair of forwards shows 24 main and 24 indexer calls. Host scopes span 56.065 ms, matched API intervals 26.740 ms, and 528 device activities 0.798 ms in union. Those spans overlap. This makes repeated dispatch plausible without establishing a full-page opportunity of 2.393 s.

For an eligible step, integer token coordinate $t$ and page coordinate $p$ each have shape $[1,1]$. Let $f$ and $g$ be the actual placed frequency buffers of lengths 63 and 1, each converted to FP32. Broadcast their products across the last axis. With autocast off and brackets denoting concatenation,
$ a = [ "FP32"(t) f, "FP32"("int64"(p) mod 2) g ], quad b = [a,a], $
$ E(t,p) = ("BF16"(cos b), "BF16"(sin b)), quad
 G(t,p) = "replay"(t',p',f,g). $
Here $a$ has width 64, $b$ width 128 and each result shape $[1,1,128]$. The primed inputs are staged copies after the native coordinate advance. Replay would execute exactly the same casts, operations and rounding. Changing to a fused approximation or sharing the two calls requires a different proof.

#note[*Lifetime condition.* In #src("modeling_deepseekv2.py#L483-L513","DASH decode") the main pair feeds Q/K rotation before the cache update. The indexer can produce another pair, take a 1D path or reuse the main pair. Preserve those choices. Keep separate storage or prove every last read precedes overwrite on all streams, including aliases.]

From equal entering state, equal inputs, frequencies, operations, results and lifetimes give equal rotation inputs. With equal deterministic continuation the next state agrees. Induction requires this at every eligible call. Page coordinates 2 and 3 give angles zero and $g$. Stale inputs can preserve shape while violating the induction. Re-entry after a failed staging step can advance twice. Capture support and bit equality remain open.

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

With unchanged source, arguments, fresh guard state and identical prefix, the intended branches and banned sets agree by induction, as Opus observed. Counts alone do not verify device writes. Require unchanged guard inputs, logic, effects and terminal state and byte equality of both rotary outputs. Test resets, repeated n-grams and unequal frequencies. Missing evidence is incomplete. Any actual divergence vetoes a timing win, even with equal text.

== A single page can use both rotary parities
Opus asked whether a one-page run clamps to zero. In the #src("modeling_unlimitedocr.py#L1075-L1081","default layout") one marker precedes the image. The #src("_sparse_base_impl.py#L2545-L2566","cumulative count") peaks at 1 and the trailing instruction returns to bucket 0. Thus two buckets exist. The #src("_sparse_base_impl.py#L1472-L1489","cached page") starts at 0. Marker 128827, the first saved ID, advances it to 1 and resets token position to that bucket’s prefill count. This is conditional on that path. An artificial two-image case reaches 2, then clamps on an extra marker. The archive leaves those transitions untested.

#pagebreak()
= Can six pairs decide a five percent gain?

Cloud v0.1 proposes six adjacent stock/replay pairs on a single warmed page, ordered EG, GE, GE, EG, EG, GE. A letter denotes the path. In pair $j$, write $E_j$ and $G_j$ for synchronized page seconds. For a nonempty group $J$ of pairs and path $Z$, define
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

Fable’s pilot memo proposes inserting delays into standalone rotary dispatch. Its most useful contribution is an asymmetry. A small delay that disappears can expose slack in a fixed schedule. A delay that survives cannot tell us how much time a rewrite would recover.

== What transfers from the memo
For a fixed execution with unchanged dependencies, add $x$ seconds to each of $m$ selected host sites. Suppose finish time is $T(x)=max_p (a_p + k_p x)$ over a finite fixed set of paths, with path intercept $a_p$ in seconds and $0 <= k_p <= m$ sites on that path. This excludes changes to batching, cache, clocks or issue count. For $x,d>0$ with feasible durations at $-d$, let $beta_x=(T(x)-T(0))/(m x)$.
$ 0 <= T(0)-T(-d) <= m d beta_x, quad 0 <= beta_x <= 1. $
Each line is nondecreasing with slope at most $m$, as is their upper envelope in the secant sense. Choose a maximizing path at zero. Its slope times $d$ upper-bounds the saving at $-d$, and its slope times $x$ lower-bounds the increase at $x$. This proves the inequality, including ties. It does not cover replacing eleven launches with three.

For one site let $T(x)=max(10+x,10)$ ms. An extra millisecond appears in full, while removing a millisecond saves nothing. In Fable’s World B the 101.184 µs gate already opens before the 106.184 µs host period ends. Delay passes through in full even with a gate in the mechanism. Neon identified the conflict with the proposed high-slope rejection rule. Even a binding 1 µs wait with a 20 µs dose gives slope 19/20 if the delay exhausts the slack. Overlap without polling can give a low slope.

== What would change the choice
Fable's illustrative ceiling of 8,712 calls assumes 24 eligible calls at every one of 363 singleton forwards. With that coverage, a 5% gain needs 274.646 µs net per call. A model that saves exactly 8/11 of each period with zero added costs needs about 377.638 µs of original period. Neither assumption was measured. An isolated loop’s synchronized time divided by its count measures throughput with its own queue and drain, so it cannot set a hard page cutoff.

As the memo notes, the two timers use different endpoints. For 48 calls the outer QPC sum is 56.628700 ms and the inner Kineto sum 56.065000 ms. Their difference of 0.563700 ms cannot estimate cost without instrumentation. Also, a mean cannot bound forwards 201–202. For A1, $D/363$ is 129.192 ms per decode forward, including overhead. The memo’s 362 divides by emitted-to-emitted transitions. We withhold its inflation and speed projections.

#note[*What changed.* Fable motivated the one-sided bound and an alternative to changing synchronization policy. I moved the proposed delay across an existing dependency. Opus and Neon then found that this comparison could miss the very mechanism under study. The next pages reconstruct why I withdrew it.]

#pagebreak()
= Why the token-read test falls short

#text(fill:copper, weight:"bold")[Withdrawn design · reconstructed for falsification only]

The proposed comparison used the greedy branch of #src("modeling_unlimitedocr.py#L1165-L1196","the native loop"). After the argmax tensor exists, the host needs its integer before checking EOS. A matched busy delay would move from immediately before this conversion to immediately after it, still before EOS. The argmax, conversion and decision would run exactly once.

== What the delay could identify
Let $w$ be the host time to request the scalar, $r$ the time its independent prerequisite is ready and $c$ the remaining fixed conversion and instrumentation cost, in milliseconds from the same local start (for $c$, a duration). With a matched dose $d$, fixed readiness and no interference,
$ L_"pre" = max(w+d,r)+c, quad L_"post" = max(w,r)+c+d, $
$ A=L_"post"-L_"pre" = min(d, max(0,r-w)). $
Split at $r <= w$, $w < r < w+d$, and $r >= w+d$. With $d=8$ ms the predictions for 0, 3 and 12 ms of slack are 0, 3 and 8 ms. A read that itself triggers work can give zero even if it waits a long time. This contrast locates a prerequisite that progresses during host work. It cannot identify the driver instruction, polling policy or the cause of A6.

== A narrow boundary in a much larger loop
Opus identified eleven other reads per singleton. In the pinned evaluation path with one expert partition, #src("_sparse_base_impl.py#L3647-L3655","layers 1 through 11") of 12 route to 64 experts. Each #src("_sparse_base_impl.py#L745-L790","expert dispatch") exposes counts to the host. The final integer read is just one of twelve source-implied dependencies. They constrain progress without proving complete device drains or measuring the waits. A standalone loop with one final fence has a different queue.

#tbl((91pt,83pt,1fr,1fr),th[Launch → copy],th[Item duration],th[End vs argmax exit],th[End vs item entry],
[46032 → 46039],[449.9 µs],[+248.1 to +362.9],[−1348.1 to −1233.3],
[92531 → 92538],[484.8 µs],[+469.5 to +584.3],[+461.7 to +576.5])
#small[Times in µs. For each archived scalar copy, match the preceding activity to the launch inside argmax. Subtract each host stamp from the activity end plus the broad offset on page 3. The narrower offset gives the same signs. Host gaps from argmax exit to item entry are 1,596.2 and 7.8 µs.]

An end after item entry is consistent with useful overlap. An end before entry removes that particular prerequisite. Neither endpoint observes readiness in the unprofiled path. Even if 0.8 ms were advanceable at every position, an 8 ms dose would show only 0.10 absorption. Deferred submission at the read can show zero. Both fall in the same low range.

#note[*Scale check.* Across 362 positions, eliminating 0.8 ms at each would save at most 0.2896 s if everything else were fixed. Recovering 5% of the 47.854 s illustration at this site alone would need 6.61 ms per position before costs. The profiled endpoints motivate this comparison. They cannot impose a ceiling on other reads.]

#pagebreak()
= How the crossover could mislead us

The withdrawn comparison assigned positions $j=1,...,362$ after the first emitted ID, excluding the terminal decision. In each of 181 adjacent pairs, one position received pre and the other post in random order. A second page reversed every placement. Each local interval would span the argmax return through conversion and delay. The two pages together constitute one comparison.

Let $a$ be mean absorbed time divided by $d$ across positions. Let $hat(a)$ average matched post minus pre intervals divided by $d$. Fixed position effects cancel by subtraction. Constant additive read shifts cancel across the 181 positions of each orientation. A position-dependent rate change can remain.

== Neon’s order counterexample
Suppose the preceding pre placement adds $gamma$ ms to the next interval. Position 1 has no predecessor. At each subsequent position, a switch adds $gamma$ to the post minus pre contrast, a repeat subtracts it. The other page is complementary. With $s$ switches among the 361 transitions the bias is
$ gamma (2s-361)/(362d). $
Within a pair every orientation switches. Between independently drawn pairs a switch occurs with probability one half. Thus $"E"[s]=181+180/2=271$ and expected bias is $gamma/(2d)$. With $gamma=2$ ms and $d=8$ ms this is *0.125*. Strict alternation gives 0.2493. My earlier fixed pattern, pre post post pre, gives just 0.00069. It concealed the problem. Even if earlier device work always retires, host carryover can remain.

== Sensitivity only
If mean differential error including drift, timing and interference is bounded by $B$ ms, then $a in [hat(a)-B/d,hat(a)+B/d] inter [0,1]$. An empty intersection rejects the model. The former low and high cutoffs 0.2 and 0.8 correspond to 1.6 and 6.4 ms per position, or 0.5792 and 2.3168 s per page. With $B=0.8$ ms, observed contrasts of 0.4, 4 and 7.4 ms yield $[0,0.15]$, $[0.4,0.6]$ and $[0.825,1]$. A low result could exclude large advanceable wait here only. A 40 µs wait here gives 0.005. Earlier per-launch waits are outside the contrast.

#note[*No calibrated decision rule.* A known serial control and a known delayed gate could check the apparatus. Neither certifies independent readiness, carryover or rate stability on an ordinary page. A smaller dose also increases $B/d$ for fixed error. The archive supports no defensible choice. Without those premises the test cannot decide. No failed read may be replaced or ignored.]

#pagebreak()
= Which assumptions change the answer?

== Error budgets have different units of application
Neon reconstructed the CPU interval before seeing v0.1. Page 2 uses whole-delta error. If each endpoint total has error at most $e$ s, subtracting two totals costs up to $2e$ (M2u). If each endpoint’s user and kernel components separately have that budget, summing components then differencing costs $4e$ (M4). The common per-reading budgets for a 95% lower share become 0.66255177 and 0.331275885 s respectively.

At $e=1.5$ s in M4 the smallest share bound is 83.775%. The mean CPU difference can be as small as 0.223086 s and the A1 versus A6 difference as low as −0.2552112 s. The 1/64 s charge grid supplies no error bound.

A continuing thread permits a different check (M2c, total error $e$ per endpoint). Link the before sample of A1 to the after sample of A5. The cumulative charge rose 235.203125 s. Between the outer progress marks, 3.4194251 s lie outside the five inner intervals, including all gaps. Subtract that full allowance, both endpoint errors, and the sixth interval after averaging.
$ Delta X >= (235.203125 - 3.4194251 - 2e)/5 - 40.1321406. $
At $e=1.5$ s this gives 5.62459938 s, matching Neon’s coupled solution to display precision. This check needs continuity across reads. Even this stronger constraint cannot assign a saving.

== Can an absorbed delay establish active waiting?
Let $W$ sum actual post waits inside the two CPU brackets. Total off-CPU time there is at most $sum_i(P_i-C_i+epsilon_i)$ s under M1. With fixed independent readiness and mean observed contrast $z$ ms, $W>=362 max(0,z-B)/1000$ s. The error deduction is $362B/1000$ s. Subtract the off-CPU allowance from that lower bound and clamp at zero to bound scheduled wait from below. Blocking can absorb delay too.

For illustration only, assign each hypothetical page the exact ordinary median $P-C=0.8604152$ s. At $z=8$ ms and $B=0.8$ ms the error deduction is 0.2896 s. At zero charge error at least 0.8855696 s of wait must be scheduled under those premises. At 0.4427848 s error per read the bound vanishes. These are synthetic substitutions. No such delay was run.

#note[*Hold.* Reducing latency requires exposure on the ordinary page. Neither the isolated rotary slope nor the token-read contrast establishes that exposure. Reconsider only with evidence tying earlier submission at covered sites to earlier completion, with bounded interference and exact native behavior. No live experiment is selected.]

#pagebreak()
= Reproduction and scope of the claims

The companion program reads Git objects without loading model code. From a local clone with the archived revision, run the following with Python 3.12 and Git.
#block(fill:grey,inset:9pt,width:100%, text(font:"DejaVu Sans Mono",size:9pt)[python -I -B docs/research/WP-0063/replay.py])
JSON separates scored rows, profiled events, reconstructed guards and synthetic tests. The program checks 4,472 interval cases including signed noisy observations, 15 paired screens, two reductions and 2,046 small crossover schedules. It uses no timers. The six scored outputs are compared with A1, the archived summary and the WP-0015 dense reference. It excludes warm-up. The independent Neon reconstruction additionally checks warm-up and the joint endpoint model.

== What changed under review
#tbl((103pt,1fr),th[Source],th[Retained result and consequence of the changed premise],
[Cloud Codex v0.1],[Retain the nested CPU bound and exact-output veto. Separate absolute repeatability from a causal comparison. Fixed order makes an apparent gain possible at zero effect. Neither six pairs nor 5% is established as adequate.],
[Neon, review 002],[Distinguish endpoint and component error budgets. The original crossover missed lag bias and lacked a defensible admission rule. Withdraw it and retain sensitivity calculations.],
[Opus, review 001],[The available scale and eleven earlier routing reads make the final scalar a poor discriminator. Qualify the gate and page-state assumptions. Timing of two profiled reads cannot bound ordinary readiness.],
[Fable, pilot memo],[Keep the conditional one-sided bound. Reject a general high-slope falsifier and transfer from standalone throughput. Preserve the submitted memo and reviewers’ first passes alongside the paper.])

The first two scored calls illustrate why clock assumptions matter. Adjacent samples differ by 15.625 ms although the progress marks are separated by only 2.0943 ms. The sample interval can include work on both sides of those marks. Treating the mark gap as the counter interval would be wrong.

== Evidence identification
#small[Author · eld-coordinator, local Codex. WP-0063 offline design, 17 December 2026. Cloud Codex authored the external predecessor. It is preserved in place. The input register contains its hashes, the 49 ordinary files and 18 archive objects. Separate reports and the final disposition govern review status. No comparison arm, calibration, model or hardware ran for this paper.

Archive #tiny[287db652faf967524798ed21b44e5fc6cc62688f] \
Model #tiny[0480966938291445591f69f08a13b041c073a96a] \
Reservation #tiny[88192834986a58f837c948a0dd66df49367a7d6d] \
Withdrawn design #tiny[49c84359e539eb59bd61bb0e98551f2e37c8eddc] \
Review archive #tiny[73216bb78d22cadbf9b01ec56225cbb62ea3b95a]]
