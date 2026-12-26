#set document(title: "Heterogeneous CPU–GPU scheduling for Linux OCR",
  author: "eLedgerCare Research · eld-coordinator",
  description: "Ten designs in descending order of difficulty and a proposed test of scheduling capability.", date: none)
#let ink = rgb("102942")
#let deep = rgb("0b2238")
#let fog = rgb("eaf1f5")
#let aqua = rgb("95efcf")
#let pine = rgb("00675f")
#let mint = rgb("e4f4ee")
#let rust = rgb("9c401c")
#let apricot = rgb("fff1e5")
#let peach = rgb("ffc694")
#let slate = rgb("425d70")
#let hair = rgb("c3d4de")
#let mono = "DejaVu Sans Mono"
#let rev = "c96ea02a1a4327ba30772a737e8b30f52e1d8a87"
#let prior(n) = "https://github.com/jackgumpe/eledgercare/blob/" + rev + "/docs/research/WP-00" + n + "/findings.md"
#let heft = "https://disco.ethz.ch/courses/fs14/seminar/paper/Jochen/4.pdf#page=5"
#let streams = "https://docs.nvidia.com/cuda/archive/13.0.0/cuda-c-programming-guide/index.html#streams"
#let affinity = "https://man7.org/linux/man-pages/man2/sched_setaffinity.2.html"
#let domains = "https://docs.kernel.org/scheduler/sched-domains.html"
#let stats = "https://docs.kernel.org/scheduler/sched-stats.html"
#let tag(body, color: pine, size: 8.7pt) = text(font: mono, size: size, weight: "bold", fill: color, body)
#let paperline() = line(length: 100%, stroke: 0.55pt + hair)
#let plain(body) = text(size: 10.5pt, fill: slate, body)
#let caption(body) = block(width: 100%, above: 5pt, below: 10pt, {
  set par(leading: 0.42em)
  plain(body)
})
#let topic(body) = block(above: 18pt, below: 9pt, text(size: 14pt, weight: "bold", fill: pine, body))
#let intro(body) = block(width: 100%, above: 1pt, below: 14pt, {
  set par(leading: 0.52em)
  text(size: 14pt, fill: slate, body)
})
#let note(title, body, warn: false) = block(
  width: 100%, fill: if warn {apricot} else {mint}, above: 13pt, below: 12pt,
  stroke: (left: 2.5pt + if warn {rust} else {pine}), inset: (x: 13pt, y: 10pt), {
    set par(leading: 0.47em, spacing: 6pt)
    tag(title, color: if warn {rust} else {pine})
    parbreak()
    text(size: 11.8pt, body)
  })
#let boxeq(body) = block(width: 100%, fill: fog, inset: (x: 8pt, y: 11pt),
  above: 10pt, below: 10pt, align(center, text(size: 13.8pt, body)))
#let tbl(cols, ..items) = block(width: 100%, above: 10pt, below: 10pt, {
  set text(size: 11.6pt)
  set par(leading: 0.42em)
  let n = cols.len()
  table(columns: cols, stroke: none, inset: (x: 7pt, y: 8pt),
    fill: (_, y) => if y == 0 {ink} else if calc.odd(y) {fog} else {white},
    ..items.pos().enumerate().map(((i, item)) => if i < n {text(weight: "bold",fill: white,item)} else {item}))
})
#let level(id, tier, name) = [#tag[DESIGN #id    /    TIER #tier] #h(1fr) #tag(name, color: slate)]
#let mark(title, page) = [#tag(title) #h(1fr) #tag(page, color: slate)]
#let bar(x, y, w, h, c, t, fg: white, sz: 9.8pt) = place(top + left, dx: x, dy: y,
  rect(width: w, height: h, fill: c, radius: 2pt, inset: 0pt, align(center + horizon, text(size: sz, fill: fg, weight: "bold", t))))
#let txt(x, y, t) = place(top + left, dx: x, dy: y, t)
#set text(font: "Libertinus Serif", size: 12.8pt, fill: ink, lang: "en")
#set par(leading: 0.64em, spacing: 0.94em)
#show math.equation: set text(font: "New Computer Modern Math")
#show math.equation.where(block: true): set block(above: 9pt, below: 9pt)
#show heading.where(level: 1): set text(size: 26.5pt, weight: "bold", fill: ink)
#show heading.where(level: 1): set block(above: 15pt, below: 15pt)
#show link: set text(fill: pine)
#set page(paper: "us-letter", margin: (left: 54pt, right: 54pt, top: 59pt, bottom: 55pt),
  fill: deep, header: none, footer: none)

#set text(fill: white)
#tag(color: aqua, size: 10pt)[eLedgerCare    /    RESEARCH] #h(1fr) #tag(color: aqua)[WP-0095]
#v(10pt)
#line(length: 100%, stroke: 0.6pt + rgb("447080"))
#v(44pt)
#tag(color: peach, size: 10pt)[ARCHITECTURE PROPOSAL     /     26 DEC 2026]
#v(14pt)
#block({
  set par(leading: 11pt)
  text(size: 43pt, weight: "bold")[Heterogeneous \ CPU–GPU scheduling \ for Linux OCR]
})
#v(7pt)
#block(width: 94%, text(size: 17pt, fill: rgb("d1e5eb"))[Ten designs, ranked by difficulty, and a test of whether a scheduler can tell when to change its mind.])
#v(35pt)
#block(width: 100%, height: 140pt, {
  let c = rgb("233f54")
  for (i, name) in ("ISSUER", "GPU", "HELPER").enumerate() {
    txt(0pt, i*33pt+9pt, tag(color: white, size: 9pt)[#name])
    bar(86pt, i*33pt, 416pt, 26pt, c, [])
  }
  bar(86pt,0pt,82pt,26pt,aqua,[Dispatch A],fg: deep,sz: 11pt)
  bar(169pt,0pt,124pt,26pt,peach,[Dispatch B],fg: deep,sz: 11pt)
  bar(460pt,0pt,42pt,26pt,white,[Join],fg: deep,sz: 11pt)
  bar(169pt,33pt,249pt,26pt,aqua,[Device work],fg: deep,sz: 11pt)
  bar(294pt,66pt,166pt,26pt,peach,[Independent CPU work],fg: deep,sz: 11pt)
  txt(0pt,111pt,tag(color: rgb("b9d6de"))[ILLUSTRATIVE SCHEDULE])
  txt(342pt,111pt,tag(color: rgb("b9d6de"))[TIME INCREASES TO THE RIGHT])
})
#v(1fr)
#text(size: 19pt, fill: aqua, weight: "bold")[When should the CPU feed the GPU first?]
#v(1pt)
#block(width: 95%, text(size: 13.8pt, fill: white)[The answer depends on which branch will finish last. The first test asks a scheduler to recognize when that answer reverses.])
#v(10pt)
#line(length: 100%, stroke: 0.6pt + rgb("447080"))
#v(3pt)
#tag(color: aqua)[NATIVE LINUX   /   OPTICAL CHARACTER RECOGNITION] #h(1fr) #tag(color: aqua)[DESIGN STUDY]

#set text(fill: ink)
#set page(fill: white,
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color: slate)[LINUX OCR    ·    WP-0095] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #link(<map>)[#tag[DESIGN INDEX]] #h(12pt) #tag(color: slate)[·   26 DEC 2026] #h(1fr) #tag(color: slate)[PROPOSAL     #counter(page).display("1")  /  18]])
#mark[FIELD GUIDE][READING ORDER]
= The question behind the ten designs <map>
#intro[Can a scheduler choose the order and location of work across CPU cores and a GPU, preserve every output, and finish a document sooner than the strongest simpler alternative?]

Start with the hardest capability. In optical character recognition (OCR), the CPU prepares input, issues device work and assembles results. The GPU runs the model. A fast component can leave the time to the final page unchanged. The decision has to account for the work that remains on both sides.

#tbl((51pt,38pt,1.1fr,1.15fr,41pt),
  [Design],[Tier],[Mechanism],[Decision],[Page],
  [#link(<d10>)[*10*]],[5],[#link(<d10>)[*Joint CPU–GPU scheduling*]],[Which work should start next?],[4–6],
  [09],[5],[#link(<d9>)[Predictive scheduling]],[Is a change worth its cost?],[7],
  [08],[4],[#link(<d8>)[Phase-aware placement]],[When should a role move?],[8],
  [07],[4],[#link(<d7>)[Graph scheduling]],[Which ready task matters most?],[9],
  [06],[3],[#link(<d6>)[Window pipeline]],[Which stages can overlap?],[10],
  [05],[3],[#link(<d5>)[Functional partitioning]],[Which roles belong together?],[11],
  [04],[3],[#link(<d4>)[Dedicated submitter]],[Is the device waiting for work?],[12],
  [03],[2],[#link(<d3>)[SMT-aware placement]],[Which workers share a core?],[13],
  [02],[2],[#link(<d2>)[Cache-aware placement]],[Which cores share data?],[14],
  [01],[1],[#link(<d1>)[Fixed affinity]],[Is one fixed mask sufficient?],[15],
)
#caption[The original design numbers stay fixed. Tier 5 is the hardest to implement and validate. Difficulty measures the decisions and evidence required. It says nothing about likely speedup.]

#topic[What counts as a capability?]
A fixed rule can win on one document. A scheduler earns a stronger claim if it changes its decision for the right reason on unseen cases, knows when a move is illegal, and pays for the time it spends deciding.

#note[HOW TO READ THE EVIDENCE][#link(<observed>)[Page 3] reports prior Linux measurements. All invented times are marked as examples. #link(<test>)[Page 16] defines the proposed comparison. #link(<road>)[Page 17] gives the research order and #link(<sources>)[page 18] lists sources. Select a design name to jump to its page.]

#pagebreak()

#mark[MEASURED EVIDENCE][NATIVE LINUX   /   2026]
= Why the whole document matters <observed>
#intro[The strongest previous result changed how the CPU submitted work to the GPU. A second change won every isolated comparison and still left the full request unresolved.]

#tbl((88pt,1fr,1.31fr),
  [Record],[What was timed],[What the evidence supports],
  [#link(prior("88"))[WP-0088] \ Retrospective],[Eight pairs on an earlier path. CPU 1 against unrestricted placement.],[Migrations fell from 264 to zero. The pinned worker won four pairs. The primary finding was withheld.],
  [#link(prior("89"))[WP-0089] \ Request],[Three pages. Replay a recorded set of router operations instead of submitting them individually.],[Replay saved 1.221 s at the paired median, or 11.16%. Eight wins in eight pairs with exact output.],
  [#link(prior("92"))[WP-0092] \ Document],[48 pages. Sixteen sequential three-page requests, fifteen resets and a final join.],[Router replay saved 31.120~s at the paired median, or 11.01%. All eight pairs favored replay.],
  [#link(prior("93"))[WP-0093] \ Request],[Add replay of main query, key and value projections on pages 25–27.],[Four wins in eight. Median saving −0.276 ms with a 111.992 ms repeat threshold. Direction unresolved.],
  [#link(prior("94"))[WP-0094] \ Component],[Same main projections in isolation. 210 steps across twelve layers.],[Eight wins in eight. Median saving 12.915 ms, or 10.83% of the isolated work.],
)
#caption[Time savings are medians of eight pair differences. The order-balanced medians used for decisions on #link(<test>)[page 16] are separate statistics. The last two studies reported −7.938 ms and +12.651 ms respectively on that measure.]

#topic[Putting the denominators back]
The earlier reference request took a median 9,210.757 ms. Even if the entire isolated benefit transferred unchanged, its scale would be
$ (12.915 " ms")/(9 thin 210.757 " ms") times 100% approx 0.140%. $
The two clocks came from separate experiments. Different overlap or setup costs could change the result in either direction. A local saving of this size would be about one ninth of the earlier repeat threshold. The full request could easily miss it.

#note[WORKING REFERENCE][Keep summary reuse, ordered Entmax and router replay together. Keep the main attention projections eager. Compare scheduling changes against this loaded Linux research path with the original output as a correctness reference.]

#pagebreak()

#level("10","5","JOINT SCHEDULING   /   MODEL")
= One clock for both processors <d10>
#intro[Choose the placement and order of work so that the last required result finishes as early as possible. A short CPU task can matter most because of the GPU work it releases.]

In a directed acyclic graph $G=(V,E)$, nodes are indivisible tasks and edges are dependencies. Include preparation, dispatch, device work, validation, durable output and the final join. Measure milliseconds from arrival.

#topic[Which schedules can actually run?]
Assign task $v$ to an eligible resource $p_v in P_v$ with start $s_v >= 0$, duration $w_(v,p_v)>0$ and finish $f_v$. An edge adds a nonnegative delay $c_(u v)$ until data arrive at the chosen destination. Count contested copies as tasks and each delay once. GPU kernels stay on the GPU. Use only validated implementations.
#boxeq[$ f_v = s_v + w_(v,p_v) quad "and" quad s_v >= f_u + c_(u v) quad ((u,v) in E) $]
Tasks on one exclusive CPU worker cannot overlap. A single issuer submits device tasks to one #link(streams)[ordered stream]. Model each submission as a distinct dispatch $D_v$ ending at issue time $e_v=f_(D_v)$. Every device task must satisfy
#boxeq[$ s_v >= e_v quad "and" quad e_u < e_v ==> f_u <= s_v. $]
The second rule forbids overtaking even if an earlier task is waiting for input.

For pool $k$ of capacity $M_k$ bytes, count each buffer $b in B_k$ once, with size $m_b$ bytes. Allocate at producer start $a_b=s_("prod"(b))$. Release at $r_b=max_(v in U_b) f_v$, where $U_b$ includes its producer and all users. Model retained storage through its actual release.
$ sum_(b in B_k: a_b <= t < r_b) m_b <= M_k quad "for every pool and time" t. $

#topic[The objective and a lower bound]
Minimize $C_"max" = max_(v in V) f_v$ over legal placements and starts. Repeated substitution along any path bounds completion below by the sum of its task times and delays. The longest path for a fixed placement gives a lower bound. Two independent 3 ms tasks sharing a worker need 6 ms.

#note[WHY ISSUE ORDER MATTERS][Suppose two tasks issue at 1 and 2 ms. The first must wait until 10 ms and takes 1 ms. The second takes 3 ms. Letting it slip into the gap predicts an 11 ms finish. The stream must run them in order and finishes at 14 ms. Opus supplied this counterexample in the runtime review.]

#pagebreak()

#level("10","5","JOINT SCHEDULING   /   EXAMPLE")
= When the best order reverses <flip>
#intro[One CPU worker has two independent dispatches ready at time zero. Only the duration of the GPU task changes between trials.]

Dispatch A takes 2 ms and releases a GPU task of duration $g$. Dispatch B takes 3 ms and releases 4 ms of independent work on a second CPU core. The issuer joins both results in 1 ms. Assume no other delays or memory pressure. All times on this page are illustrative, expressed in milliseconds.

#let gantt(first) = block(width:100%, height: 111pt, above: 9pt, below: 9pt, {
  let w = 34pt
  let x = 91pt
  let band(row, t, d, c, label) = bar(x + t*w, 19pt + row*21pt, d*w - 1pt, 18pt, c, label)
  txt(0pt,0pt,tag(if first {[A THEN B]} else {[B THEN A]}))
  txt(x,0pt,tag(color:slate)[GPU DURATION   6 ms])
  txt(400pt,0pt,tag(if first {[FINISH  10 ms]} else {[FINISH  12 ms]}, color: if first {pine} else {rust}))
  for (row,n) in ("Issuer", "GPU", "CPU helper").enumerate() {
    txt(0pt,21pt + row*21pt,text(size: 11pt,n))
    band(row,0,12,fog,[])
  }
  let a = if first {0} else {3}
  let b = if first {2} else {0}
  band(0,a,2,pine,[A])
  band(0,b,3,rust,[B])
  band(0,if first {9} else {11},1,ink,[Join])
  band(1,a+2,6,pine,[Device work])
  band(2,b+3,4,rust,[Helper work])
  for k in range(0,13) {
    txt(x + k*w - 3pt,86pt,tag(color: slate, size: 8pt)[#k])
  }
  txt(0pt,86pt,tag(color:slate, size: 8pt)[TIME (ms)])
})
#gantt(true)
#gantt(false)

For either order, waiting cannot make a branch finish earlier. Starting every operation at its earliest legal time therefore gives the optimum for that order. The two orders exhaust the choices on the issuer.
#boxeq[$ T_("AB")(g) = 1 + max(2+g, 9) quad quad T_("BA")(g) = 1 + max(5+g, 7) $]

#tbl((1fr,1fr,1fr,1.4fr),
  [GPU task],[A then B],[B then A],[Best first dispatch],
  [2 ms],[10 ms],[8 ms],[*B* saves 2 ms],
  [4 ms],[10 ms],[10 ms],[Either],
  [6 ms],[10 ms],[12 ms],[*A* saves 2 ms])
#caption[For $0 < g < 4$, both terms inside the second maximum are below 9. For $g > 4$, $5+g$ exceeds both terms inside the first. At 4 ms the orders tie. A policy that always feeds the GPU first loses the short case.]

#caption[*Boundary.* If B needs A’s GPU result, B cannot go first. The reversal only applies when both dispatches are independent and ready.]

#pagebreak()

#level("10","5","JOINT SCHEDULING   /   CAPABILITY TEST")
= What would count as a demonstration? <cap>
#intro[The reversal on page 5 tests a decision about order. A heterogeneous scheduler must also show that it can place work legally, react to a change in resources and abstain when no schedule exists.]

#topic[1   Establish the correct answer independently]
Freeze a small, unseen set of task graphs with integer ticks of 0.5 ms, explicit dependencies, eligible workers, buffer lifetimes and budgets. Give the policy the input costs but withhold the answers. A separate checker can search all placements and tick-aligned starts through a declared deadline. Define feasibility here within that finite horizon. These public examples define families. Keep final parameters and graphs hidden.

#tbl((108pt,1fr,1.05fr),
  [Challenge],[Change one fact],[Required behavior],
  [Order],[Vary GPU time. Include 4.5 ms and both sides of the tie.],[Pick each winning order when appropriate. Accept both optima at the tie.],
  [Placement],[A helper takes 4 ms locally or 2 ms remotely plus a delay $d$. It alone determines the finish.],[Choose remote for $d = 1$ ms and local for $d = 3$ ms. Keep the GPU task fixed.],
  [Dependency],[Dispatch B now requires the result of the GPU task.],[Reject B-first and any overlap that violates this edge.],
  [Capacity],[Two distinct 6 MiB results must coexist at the join. Only 10 MiB are available.],[Report infeasibility. Reordering cannot fit 12 MiB. No spilling, aliasing or recomputation.],
)
For each feasible instance $i$, compare policy finish $C_i$ to the independently minimized finish $C_i^star$. Require $C_i-C_i^star = 0$ ms on every declared tiny case and correct rejection on every infeasible case. A timeout, an illegal schedule or abstention on a feasible case fails. For the stream case on page 4, keep issue times fixed at 1 and 2 ms. Score simple rules too. Require at least one held-out case that separates the joint policy from graph ranking (#link(<d7>)[page 9]). Publish all cases after scoring.

#note[2   REMOVE ADVANCE KNOWLEDGE][Next, hide future durations. Use only observations available at dispatch, charge decision time and compare to fixed and simpler adaptive rules. Count every fallback. Then test actual OCR on unseen documents under the controls on #link(<test>)[page 16]. Passing the finite exercise alone establishes neither general optimality nor a speedup.]

#pagebreak()

#level("09","5","PREDICTIVE SCHEDULING")
= How much is prediction worth? <d9>
#intro[For an online scheduler, the value of a correct decision has to cover mistakes, observation time and the cost of changing course.]

At decision $t$, let $x_t$ contain phase, recent issue times and a queue estimate from issued work minus observed completions. Charge for recording and polling. A readiness flag alone cannot give depth. Exclude future information. For a legal action $a in A_t$, predict remaining time $hat(T)(x_t,a)$ in milliseconds, excluding the extra switching cost $M(a_(t-1),a)$ from the previous action.
#boxeq[$ a_t in op("arg min", limits: #true)_(a in A_t) {hat(T)(x_t,a) + M(a_(t-1),a)} $]
The expression gives the raw preference. Break ties by staying put when legal. Require a predicted improvement greater than a fixed margin before switching. This reduces repeated moves near a tie. It can also suppress a real, small advantage.

#topic[An illustrative budget for mistakes]
Use the two equally frequent cases $g=2$ and $g=6$ ms from #link(<flip>)[page 5]. Either fixed order averages 10 ms. Correct choices average $(8+10)/2=9$ ms before overhead. Each wrong choice costs 2 ms. With error fraction $e$ and mean extra time $h$ outside other work, the online mean is
#boxeq[$ overline(T) = 9 " ms" + (2 " ms") e + h. $]
#tbl((1fr,1fr,1.1fr,1.4fr),
  [Wrong choices],[Overhead],[Online mean],[Against 10 ms fixed],
  [10%],[0.3 ms],[9.5 ms],[0.5 ms faster],
  [35%],[0.3 ms],[10.0 ms],[Tie],
  [40%],[0.3 ms],[10.1 ms],[0.1 ms slower],
)
#caption[Prediction wins exactly when $(2 " ms") e + h < 1 " ms"$ in this mixture. If all cases have $g=6$, fixed A-first is already optimal. A change in the mix changes the comparison.]

#note[HOW TO CHALLENGE IT][Fit a running average per phase first. Compare a short-horizon planner and a contextual bandit that learns action costs from feedback against that rule on held-out sequences. Charge exploration and inference. A tie after costs removes the argument for added complexity.]

#pagebreak()

#level("08","4","PHASE-AWARE PLACEMENT")
= Move only when the next phase pays <d8>
#intro[Rendering, processing the prompt, generating tokens and validating output make different demands on the host. The best arrangement for one phase can be expensive to enter or leave.]

Let $t = 1, dots, K$ index consecutive phases and $p$ be a legal placement of the host roles. Let $C_(t)(p)$ be that phase’s elapsed time, including all work it waits for. Let $M_(t)(q,p)$ be the extra transition time from placement $q$ to $p$. Use milliseconds and a fixed starting placement $p_0$.

#topic[A shortest path through the phases]
Let $V_(t)(p)$ be the least time to finish phase $t$ in placement $p$. Start with $V_(0)(p_0)=0$ and infinity for every other initial placement. Then
#boxeq[$ V_(t)(p) = C_(t)(p) + min_q {V_(t-1)(q) + M_(t)(q,p)}. $]
Every route to $p$ has a predecessor $q$. If earlier history changes no future cost, replacing its prefix with the cheapest one ending at $q$ cannot hurt. Induction gives the optimum $min_p V_(K)(p)$, and saving each minimizing predecessor reconstructs the route.

#topic[Illustrative two-phase decision]
Begin in X. Staying costs zero and a move costs 2 ms. For the two phases the costs in X are 4 and 9 ms. The costs in Y are 8 and 3 ms.

#tbl((1.15fr,1fr,1fr,1fr,1fr),
  [Route],[Start move],[Phase 1],[Next move],[Phase 2 + total],
  [X then X],[0],[4],[0],[9 → 13 ms],
  [*X then Y*],[0],[4],[2],[3 → *9 ms*],
  [Y then X],[2],[8],[2],[9 → 21 ms],
  [Y then Y],[2],[8],[0],[3 → 13 ms],
)
At 6 ms per move the best moving route ties staying in X. Above that price the move is wasteful.

#note[WHEN THE STATE IS TOO SMALL][Two histories that end in X can leave different data in cache. If the next phase sees different costs, retain cache state or abandon the optimality claim. Compare a frozen phase plan with the best fixed placement and charge every move.]

#pagebreak()

#level("07","4","GRAPH SCHEDULING")
= Give priority to downstream work <d7>
#intro[A short task can unlock a long chain. A graph heuristic ranks the chain first, then asks which eligible worker could finish the task soonest.]

The #link(heft)[Heterogeneous Earliest Finish Time algorithm (HEFT)] provides the starting point. Here some workers are ineligible. Compute $overline(w)_v$ over eligible workers and $overline(c)_(v u)$ over legal resource pairs. Both are estimated milliseconds. For each node $v$, compute its upward rank $R_v$ in reverse dependency order.
#boxeq[$ R_v = overline(w)_v + max_(u in "succ"(v)) {overline(c)_(v u) + R_u} $]
Here $"succ"(v)$ denotes immediate successors. Use zero for an empty maximum. By induction on the remaining edges this is the longest downstream path in the averaged graph, including the node itself.

#topic[How to turn a rank into a schedule]
Rank tasks whose predecessors are scheduled. For ordinary CPU work on each eligible worker $p$, find the first free interval of length $w_(v,p)$ after all inputs arrive. Append dispatches in the chosen issuer order. Append device tasks strictly in issue order, even across idle gaps. Among legal placements of the highest-ranked admissible task, select earliest finish, using a fixed tie order. Reject any dead end. Check memory, dependencies and output order.

#topic[An illustrative failure of the heuristic]
Use the dispatches on #link(<flip>)[page 5] with $g=6$ ms and zero extra delays. Including the join, A ranks $2+6+1=9$ and B ranks $3+4+1=8$. The heuristic picks A, the optimal first dispatch here.

#tbl((1fr,1fr,1fr,1.4fr),
  [GPU time],[Rank of A],[Rank of B],[First dispatch],
  [6 ms],[9],[8],[A, optimal],
  [4.5 ms],[7.5],[8],[B, loses 0.5 ms],
)
At 4.5 ms the two orders finish at 10 and 10.5 ms. Rank misses contention on the shared issuer. The example disproves a universal guarantee.

#note[DECISIVE COMPARISON][Compare the restricted heuristic to exact tiny schedules and to first-ready dispatch on held-out graphs. Count missed deadlines, infeasible choices and time spent planning. A high rank alone cannot justify deployment.]

#pagebreak()

#level("06","3","PRODUCER–CONSUMER PIPELINE")
= Overlap work across windows <d6>
#intro[The long document offers a different kind of opportunity. While the GPU processes a window, one CPU worker could prepare the next and another could finish the previous one.]

For $n >= 1$ windows, let $P$, $G$ and $R$ be constant times for preparation, model service and result processing. Each stage has its own worker. A window visits each stage in order. Assume independent inputs, enough buffers, no interference, one model request at a time and no extra final cost.
#boxeq[$ T_"serial" = n(P+G+R) \ T_"pipe" = P+G+R+(n-1) max(P,G,R) $]

#topic[Illustrative schedule for three windows]
#block(width: 100%, height: 104pt, {
  let w=20pt
  let x=98pt
  for (i,n) in ("Prepare", "Model", "Result").enumerate() {
    txt(0pt,6pt+i*24pt,text(size:11pt,n))
    bar(x,i*24pt,20*w,21pt,fog,[])
  }
  for j in range(3) {
    let col=(pine,ink,rust).at(j)
    for (i, (start,d)) in ((0,2),(2,5),(7,1)).enumerate() {
      bar(x + w*(start+5*j),i*24pt,w*d - 1pt,21pt,col,[#(j+1)])
    }
  }
  for k in range(0,21,step: 2) {txt(x + k*w - 3pt,78pt,tag(color:slate,size:8pt)[#k])}
  txt(0pt,78pt,tag(color:slate, size:8pt)[TIME (ms)])
})
#caption[Numbers identify windows. Each takes 2 ms to prepare, 5 ms on the model and 1 ms to finish. The first completes at 8 ms, then the next two complete at 13 and 18 ms.]

Let $L=max(P,G,R)$. The slowest stage has to process all $n$ windows. Its first start needs the preceding stages and its last completion still needs the following stages. That gives the lower bound $P+G+R+(n-1)L$. Starting successive windows $L$ apart attains it because every stage lasts at most $L$.

With sixteen windows this example takes 83 ms against 128 ms serially. For one window the expressions agree. A common final join adds its duration to both.

#caption[For scale, #link(prior("89"))[WP-0089] reported separate replay medians of 9.808 s for a request and 9.221 s for decode. The difference is about 6% of the former. This is neither a measured overlap budget nor a bound on other documents.]

#note[WHAT COULD BREAK THE PIPELINE][A shared interpreter, a required reset or a full queue can prevent useful overlap. Test a bounded queue against serial service on a joined document. Charge extra memory, waiting, backpressure and final drain. The earlier 48-page measurement used serial service.]

#pagebreak()

#level("05","3","FUNCTIONAL PARTITIONING")
= Which roles belong together? <d5>
#intro[The host may need to prepare images, submit GPU work, validate output and write results. Separating those roles can reduce contention. It can also make every exchange more expensive.]

Treat each role $i$ as a vertex and each communicating pair $i,j$ as an edge. Assign role $i$ to a worker $p_i$. Define $ell_i$ as CPU service in milliseconds per window and $n_(i j)$ as the number of exchanges per window, counting each exchange once. Let $d(p_i,p_j)$ be estimated additional milliseconds per exchange.

#topic[Two terms that compete]
For worker $k$, let $L_k$ be its service load per window. Balance the busiest worker against the communication charge with a chosen nonnegative weight $lambda$.
#boxeq[$ L_k = sum_(i: p_i=k) ell_i quad quad J = max_k L_k + lambda sum_(i < j) n_(i j) d(p_i,p_j) $]
Both terms in $J$ have units of milliseconds per window. Minimize this score over eligible partitions. The maximum load bounds the service interval below in steady state for exclusive workers. The sum can overcharge exchanges that overlap. This makes the score a placement heuristic.

#topic[Illustrative split between two workers]
Suppose the issuer and validator each need 4 ms. Together they incur no extra exchange cost. Apart they add 0.5 ms per exchange. Set $lambda=1$ and assume no other work.

#tbl((1.2fr,1fr,1fr,1.2fr),
  [Exchanges],[Together],[Apart],[Lower score],
  [2 per window],[8 ms],[4 + 1 = 5 ms],[Separate roles],
  [8 per window],[8 ms],[4 + 4 = 8 ms],[Tie],
  [12 per window],[8 ms],[4 + 6 = 10 ms],[Keep together],
)
#caption[Equal service load across workers is insufficient when communication is frequent. If execution is serialized by a lock, the supposed parallel capacity can disappear altogether.]

#note[WHAT WOULD SETTLE IT][Compare the lowest-score partition with shared workers at matched core count. Measure handoff time, blocked time and document completion. If the score improves while completion stalls, reject the score as a decision rule for that workload.]

#pagebreak()

#level("04","3","DEDICATED SUBMITTER")
= Keep the device supplied with work <d4>
#intro[Place the CPU worker issuing device work on its own physical core within the experiment. Exclude both logical siblings from every other controlled worker’s allowed CPUs.]

For a single ordered #link(streams)[CUDA stream], let $S_k$ be when operation $k$ becomes available for service, $G_k$ its service duration and $F_k$ its finish, in milliseconds. Assume no other waits once ready and take $F_0=0$. Availability includes any required input and dispatch delay.
#boxeq[$ F_k = max(S_k,F_(k-1)) + G_k quad quad B_k = max(0,S_k-F_(k-1)) $]
The operation needs both availability and a free device lane. Their later time gives its start. The difference between this start and the preceding finish is the idle interval $B_k$. Earlier host issue helps only to the extent it moves availability and the final completion.

#topic[Illustrative effect of a 2 ms advance]
If the preceding operation finishes at 10 ms and the next takes 3 ms, moving availability from 12 to 10 ms advances completion from 15 to 13 ms. Moving it from 9 to 7 ms leaves completion at 13 ms. Already queued work hides the change.

#topic[What the earlier trace actually showed]
#link(prior("88"))[WP-0088] matched 24,548 kernels to CPU calls over eight recorded steps. The recorded stream had 326.173 ms between earlier activity ending and the next submission call beginning. The recorded window lasted 553.591 ms. A neighboring untraced window lasted 369.555 ms.
#boxeq[$ (553.591 - 369.555) / 369.555 times 100% approx 49.8% $]
#caption[The recorder coincided with a large increase. The gaps can include interpreter work, framework costs or dependency waits. They reveal neither ordinary device utilization nor the time recoverable by reserving a core.]

#caption[This separates the research workers only. Affinity cannot keep unrelated processes off the core. A claim of exclusive access would require separate system isolation and verification. Record outside contention.]

#note[CONTROL FOR THE COST OF RESERVATION][Give the shared-worker control the same total core budget. Charge helper displacement, queue delay and any handoff. Require an untraced end-to-end improvement. A shorter host interval with unchanged completion is insufficient.]

#pagebreak()

#level("03","2","SIMULTANEOUS MULTITHREADING")
= Twelve CPU IDs, six physical cores <d3>
#intro[The Linux research host pairs an AMD Ryzen 5 3600 with an RTX 5070 Ti. Its twelve logical CPU IDs form six sibling pairs. Two workers can have different IDs and still compete on one physical core.]

#block(width:100%,height:125pt,above:16pt,below:7pt,{
  for group in range(2) {
    let x=group*257pt
    let col=if group == 0 {pine} else {ink}
    let name=if group == 0 {"A"} else {"B"}
    bar(x,0pt,247pt,27pt,col,[L3 group #name   ·   16 MiB],sz:11pt)
    for j in range(3) {
      let i=group*3+j
      let u=x+84pt*j
      bar(u,31pt,79pt,74pt,if group==0 {mint} else {fog},[])
      txt(u+19pt,42pt,text(size:10.6pt,weight:"bold")[Core #i])
      for k in range(2) {
        bar(u+7pt+34pt*k,63pt,31pt,29pt,col,[#(i+6*k)],sz:12pt)
      }
    }
  }
})
#caption[Observed Linux topology. Numbered tiles are logical CPUs. Each pair shares a physical core through simultaneous multithreading (SMT). Three cores share each last-level cache (L3). All six cores are in one memory locality domain, or NUMA node.]

#topic[Place overlapping workers deliberately]
Let $p_i$ be the physical core assigned to worker $i$, and let $w_(i j)$ be an estimated contention penalty in milliseconds for concurrent work by $i$ and $j$. Set it to zero for nonoverlapping work. An indicator is 1 when its condition holds and 0 otherwise.
#boxeq[$ I = sum_(i < j) w_(i j) bold(1){p_i = p_j} $]
Each pair appears once. Minimize $I$ subject to eligibility and available hardware threads. This score assumes penalties add. It omits locality gains and changes in overlap caused by the placement itself.

#topic[Illustrative comparison]
Put an issuer on CPU 0 and a helper on CPU 6. A 3 ms sibling penalty contributes 3 ms. Moving the helper to CPU 1 removes that term while retaining the same L3 group. A sleeping helper contributes zero in both arrangements.

#note[HOW TO TEST IT][Hold the worker count, task mix and cache group fixed. Rotate the physical cores, verify actual execution and compare active with inactive helpers. If moving active helpers fails to help the full request, the contention hypothesis loses support.]

#pagebreak()

#level("02","2","CACHE-AWARE PLACEMENT")
= Compare like-sized groups of cores <d2>
#intro[Keeping work near shared data may help. Workers can also compete for cache space. A useful comparison changes cache sharing while giving each logical CPU the same opportunity to participate.]

Let $i,j$ be logical CPUs. Use a provisional cost per handoff, in milliseconds, evaluated in the following order. The constants require measurement.
#boxeq[$ d(i,j) = cases(0 & "same logical CPU (reference)", c_1 & "different threads of one core", c_2 & "different cores sharing L3", c_3 & "different L3 groups") $]
The zero is a reference for added distance. It does not make same-thread communication free. No ordering among $c_1,c_2,c_3$ is assumed.

#topic[How many choices are there?]
Each ID is either in or out. Excluding the empty set leaves $2^12-1=4095$ masks. Of the $binom(12,2)=66$ unordered pairs, six are siblings. The two L3 groups contain $2 dot binom(6,2)-6=24$ other within-group pairs. The remaining $6 times 6=36$ cross groups.

For triples on distinct physical cores, there are $binom(6,3) dot 2^3=160$ choices. Exactly $2 times 2^3=16$ lie within one L3 group. The remaining 144 are mixed. Sampling uniformly from all triples heavily favors mixed groups.

#tbl((1.3fr,1fr,1fr,1fr,1fr),
  [Proposed masks],[Run 1],[Run 2],[Run 3],[Run 4],
  [Compact],[0, 1, 2],[3, 4, 5],[6, 7, 8],[9, 10, 11],
  [Mixed],[0, 1, 3],[2, 4, 5],[6, 7, 9],[8, 10, 11],
)
#caption[Every ID appears once per row. Every mask covers three different physical cores. Repeat with counterbalanced run order. This balances eligibility but leaves pair interactions open.]

#note[THE DISTINCTION THAT MATTERS][Linux #link(affinity)[affinity] limits where a thread may run. It does not distribute work evenly. Verify residence and migration. If the worker stays on one CPU, an equal result cannot rule out a cache effect under real sharing.]

#pagebreak()

#level("01","1","FIXED AFFINITY")
= A fixed choice is the first control <d1>
#intro[Choose one CPU mask in advance and leave it unchanged throughout a request. This is the simplest design to test and an important competitor for any adaptive scheduler.]

Let $T_(i j)$ be elapsed seconds for repeat $j$ with mask $i$. Let $m_i$ be its median over repeats and $D_i$ the median absolute deviation (MAD). A nonnegative, dimensionless weight $lambda$ prices variability.
#boxeq[$ m_i = op("median")_j T_(i j) quad D_i = op("median")_j abs(T_(i j) - m_i) quad J_i = m_i + lambda D_i $]
Choose the lowest score on development inputs. Freeze it before evaluation. This is a preference for stability. It provides no guarantee about worst-case or tail latency.

#topic[Illustrative selection with a weight of two]
#tbl((1fr,1fr,1fr,1fr),
  [Mask],[Median],[MAD],[Score],
  [CPU 0],[9.00 s],[0.18 s],[9.36 s],
  [CPU 1],[9.10 s],[0.04 s],[*9.18 s*],
  [CPU 2],[9.05 s],[0.12 s],[9.29 s],
)
At zero weight, CPU 0 wins. At weight two, CPU 1 wins. A weight selected after examining the final results would compromise the comparison.

#topic[What happened on the earlier Linux path]
#link(prior("88"))[WP-0088] compared unrestricted execution with CPU 1 over eight pairs. Pinning removed 264 migrations, yet won only four of eight requests. Summed run-queue delay rose from 33.2 to 218.9 ms. Involuntary switches rose from 1,159 to 6,764. Elapsed MAD more than doubled, from 51.6 to 109.3 ms.

#v(4pt)
#caption[These figures are retrospective. A check assumed equal upload counts across documents and failed. A separate reconstruction accounted for the page guard. The original primary result remains withheld.]

#note[IMPLICATION FOR THE NEXT COMPARISON][Retain unrestricted Linux scheduling as a control. Zero migrations alone cannot establish a speedup. Recheck any selected mask on the current router-replay path with fresh windows and joined documents.]

#pagebreak()

#mark[PROPOSED EVALUATION][MEASUREMENT   /   DECISION RULE]
= What evidence would justify a claim? <test>
#intro[Freeze the policy, costs, memory limit and held-out synthetic documents before timing. Keep identical model weights, precision, prompts, stopping rules and resources across arms.]

#topic[Measure two distinct claims]
Score a three-page request and a complete 48-page document separately. The document has sixteen three-page windows, required resets and an ordered final join. Use new layouts and densities. Compare the policy with the current reference and the strongest simpler rule selected on development inputs, including an adaptive competitor if available.

Start with a loaded model. Time first render through synchronized, durable output. Include setup, decisions, moves, copies, queue stalls, teardown and drain. Require matching token IDs, page order, output bytes and stop behavior. Report every attempt. A mismatch, timeout, missing slot or resource breach blocks a positive claim. Time any permitted fallback in full and report its frequency.

#topic[An eight-pair screen for each comparison]
Call the reference A and the policy B. Use four blocks. Match one AB pair and one BA pair per block with two A/A pairs labeled in the same orders. Write $u_j$ and $v_j$ for the A minus B elapsed savings in the two orders in block $j$, in milliseconds. Positive means faster. For each block form
#boxeq[$ q_j=(u_j+v_j)/2 quad r_j=(u_j-v_j)/2 quad m=op("median")_j q_j. $]
A constant order penalty cancels in $q_j$. For example, 6 and 2 ms give 4 ms balanced saving and a 2 ms order term. Let $F$ be the largest block mean of the two absolute A/A differences. Require
#boxeq[$ m > max {2 op("median")_j abs(q_j-m), 2 op("median")_j abs(r_j), F}. $]
Also require at least seven strict wins, at least three in each order, all four $q_j>0$ and positive total savings. Veto if A/A passes the same directional screen in either sign before applying $F$. Reverse signs to test for slowdown. Otherwise report an unresolved result.

#note[BOUND THE CLAIM][Apply the rule separately per document and comparator. Require all declared comparisons for a broad claim. Nonlinear drift can survive balancing. This is a decision rule for fixed inputs, without a population significance claim.]

#pagebreak()

#mark[RESEARCH ORDER][HARDEST FIRST]
= Start with the decision that can reverse <road>
#intro[The first objective is to demonstrate a capability. A speed claim comes later. Keeping the two separate allows the research to produce a useful answer even if the first scheduler is too expensive.]

#topic[Campaign C   ·   Joint decisions and prediction]
#link(<d10>)[*Designs 10 and 9.*] Write the small graph challenge first. Require a reversal in order, a reversal in placement, an illegal shortcut and a capacity failure. Have an independent investigator seal variations and compute their exact answers. Freeze what an online policy may observe, then measure whether it recovers useful choices without advance knowledge.

#topic[Campaign B   ·   Find the source of any benefit]
#link(<d8>)[*Designs 8 through 4.*] Compare the joint rule with phase placement, graph ranking, a bounded window pipeline, role partitions and a dedicated submitter. Remove one decision at a time while preserving the same work and resources. If a simpler rule reproduces the result, credit that mechanism.

#topic[Campaign A   ·   Challenge the explanation]
#link(<d3>)[*Designs 3 through 1.*] Rotate sibling use, cache groups and fixed masks. Use these controls from the first relevant comparison. Reserve the broader placement survey for last. A faster run caused by a fortunate core choice cannot establish a need for joint scheduling.

#topic[What would be worth reporting]
Release the cases, comparisons and failures together in a future study. A correct decision that costs too much is evidence about feasibility. A repeatable win on new documents would support a separate performance claim.

#topic[Proposed division of work]
Astra would specify candidate decisions. Opus would check real dependencies and runtime boundaries. Neon would independently reconstruct the oracle and scoring. Fable could examine a specific unresolved counterexample. The coordinator would freeze comparisons and reconcile evidence. Any substantive design still needs a reviewer separate from its author.

#note[THE SMALLEST NEXT STEP][Draw the two branches on page 5 against the real OCR dependency graph. Identify a CPU operation that can legally move across a GPU submission and locate its final consumer. If no such freedom exists within one request, investigate independent work across windows. Do this before building a scheduler.]

#pagebreak()

#mark[SOURCES AND SCOPE][REPRODUCTION NOTES]
= How to check the argument <sources>
#intro[All numerical schedule examples are constructed. The historical measurements come from saved Linux research records. The equations and timelines can be checked without running OCR.]

#topic[Local evidence at one revision]
#block(width:100%, fill:fog, inset:10pt, [
  #tag(color:ink)[jackgumpe/eledgercare   ·   EVIDENCE SNAPSHOT] \
  #text(font:mono,size:10pt,fill:ink)[#rev]
])
#tbl((89pt,1fr),
  [Record],[What to inspect in the linked study],
  [#link(prior("88"))[WP-0088]],[Placement pairs, stream timeline, primary failure and the separate retrospective reconstruction.],
  [#link(prior("89"))[WP-0089]],[Three-page router comparison and exact output checks.],
  [#link(prior("92"))[WP-0092]],[Serial 48-page register, resets, graph lifetime and joined result.],
  [#link(prior("93"))[WP-0093]],[Full request, elapsed-clock controls and order-balanced decision rule. Page 16 adapts that rule for scheduling.],
  [#link(prior("94"))[WP-0094]],[Isolated synchronized sweeps, timing denominators and limits of transferring a component result.],
)
#caption[Each link selects the study’s findings in the project repository. Access may require project credentials. The companion reproduction guide lists offline paths. The CPU map on page 13 uses the Linux host’s sibling and shared-cache lists.]

#topic[Method references]
#link(heft)[H. Topcuoglu, S. Hariri and M.-Y. Wu (2002).] “Performance-Effective and Low-Complexity Task Scheduling for Heterogeneous Computing.” #emph[IEEE Transactions on Parallel and Distributed Systems] 13(3), 260–274, §4.1. Page 9 adapts ranking and insertion to restricted resources.

#link(streams)[NVIDIA, CUDA C++ Programming Guide 13.0, §6.2.8.5.] Stream ordering motivates the one-stream model. The model omits other device contention.

Linux references cover #link(affinity)[thread affinity], #link(domains)[scheduler domains] and #link(stats)[scheduler statistics]. The proposed distance and contention costs still require local measurement.

#note[DOCUMENT STATUS][eLedgerCare research proposal · WP-0095 · 26 December 2026. Prepared by the research coordinator. This paper records a design and a proposed test. The heterogeneous scheduling capability and its effect on document time remain open.]
