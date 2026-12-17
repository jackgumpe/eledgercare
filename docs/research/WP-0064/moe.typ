#set document(title: "GPU-Resident Mixture-of-Experts Routing and Parallel Expert Execution — Mathematical Architecture Investigation", author: "eLedgerCare research · eld-coordinator", date: none)
#let ink = rgb("#122c44")
#let teal = rgb("#006c65")
#let pale = rgb("#e6f3f0")
#let copper = rgb("#9c420f")
#let muted = rgb("#475e71")
#let grey = rgb("#edf2f5")
#let tiny(x) = text(font: "DejaVu Sans Mono", size: 8pt, fill: muted, x)
#let rule() = line(length: 100%, stroke: 0.5pt + rgb("#b7c9cf"))
#set page(paper: "us-letter", margin: (top: 0.82in, bottom: 0.75in, left: 0.83in, right: 0.83in),
  header: [#tiny[eLedgerCare   /   RESEARCH     #h(1fr) WP-0064    ·    17 DEC 2026]#v(-3pt)#rule()],
  footer: context [#rule()#v(-3pt)#tiny[ARCHITECTURE   /   SINGLE-PAGE OCR #h(1fr) #counter(page).display("1")]])
#set text(font: "Libertinus Serif", fill: ink, size: 12pt, lang: "en")
#set par(leading: 0.66em, spacing: 0.94em)
#show heading.where(level: 1): set text(size: 21pt, weight: "bold", fill: ink)
#show heading.where(level: 2): set text(size: 13pt, weight: "bold", fill: teal)
#show link: set text(fill: teal)
#let small(body) = block(text(size: 9.6pt, fill: muted, body))
#let note(body) = block(width: 100%, fill: pale, inset: (x: 11pt, y: 8pt), stroke: (left: 2pt + teal), body)
#let tbl(cols, ..args) = block(width: 100%, {
  set text(size: 10.6pt)
  set par(leading: 0.42em)
  table(columns: cols, inset: (x: 6pt,y: 5pt), stroke: none,
    fill: (_,r) => if r==0 {ink} else if calc.odd(r) {grey} else {white}, ..args)
})
#let th(s) = text(fill: white, weight: "bold", s)
#let repo = "https://github.com/jackgumpe/eledgercare/blob/8af6d7eb753c9826024e785523071c142093790c/"
#let paper(p, label) = link(repo + "docs/research/" + p, label)
#let src(p, label) = link(repo + "research/astra/sources/hf-" + p.replace(".py#", ".py.txt#"), label)
#let finding(k,r,label) = link(repo+"docs/agent-reports/eld-coordinator/WP-00"+k+"/"+r+"_verification_eld-coordinator.md", label)

#let base(lines, label) = src("_sparse_base_impl.py#L"+lines, label)
#let prev = "https://github.com/jackgumpe/eledgercare/blob/518b1ab0986653c591f9a3c8bc40de65f9c18942/docs/research/WP-0063/host.pdf"
#let blas = "https://docs.nvidia.com/cuda/archive/13.0.2/cublas/index.html"
#let cap(x) = block(inset: (top:3pt,bottom:4pt), text(size:9.8pt,weight:"bold",fill:copper,x))

#cap[MATHEMATICAL ARCHITECTURE INVESTIGATION]
#text(25pt,weight:"bold")[GPU-Resident Mixture-of-Experts Routing and Parallel Expert Execution]

#text(14pt,fill:teal)[Would six independent experts finish a ledger page sooner?]

A resident Baidu Unlimited-OCR-2 worker reads one page at a time on Windows. At each ordinary decode step it asks the CPU which expert networks to run, then issues work for six of them. Could a fixed device schedule carry that choice forward without changing even one native reading?

#note[*Decision.* Keep the original path for use. A fixed, device-selected set of six expert slots is algebraically sufficient. The archive gives no lower bound above zero on the resulting page gain. The most informative comparison changes who supplies the six addresses while holding the arithmetic and execution schedule fixed.]

== What the trace actually separates
In the only profiled window, the count-producing reduction had ended before all 22 host copy requests under either clock alignment. The gather following it was sometimes still in flight. The expert calls were also spread over time. Under the tighter alignment, at 109 of 110 boundaries one expert had finished before the first launch request for the next.

#tbl((58pt,129pt,1fr), th[Design],th[What changes],th[What can defeat it],
[A · Native],[Host counts, sequential calls],[A count copy can expose earlier work. A small payload need not imply a cheap dependency.],
[B · Device],[Device addresses, sequential calls],[Replacing a Python selection requires another way to bind weights. It may change kernels or add work.],
[C · Group],[Host route, grouped or concurrent calls],[Grouping can move issue earlier. Separate streams alone can run out of work to overlap.],
[D · Both],[Device addresses, grouped execution],[Timing and numerical interaction can reverse the ranking. A higher peak rate proves neither parity nor gain.])

#let band(label,n,q) = grid(columns:(94pt,1fr,54pt),gutter:5pt,align:horizon,
 tiny(label),block(width:100%,height:10pt,fill:grey,grid(columns:(n*1fr,(q+0.001)*1fr,1fr),block(width:100%,height:10pt,fill:teal),block(width:100%,height:10pt,fill:rgb("#b9cfda")),block(width:100%,height:10pt,fill:copper))),tiny(str(n)+" / 110"))
#band("Device fences",106,3)
#v(-5pt)
#band("Scalar fences",109,0)
#small[Earlier expert finished before next launch entry (teal), uncertain (gray), or later (orange). Both rows describe the same boundaries. See pages 7–8.]

The decision unit is the complete synchronized page. The factual base comprises six ordinary readings and a separate instrumented pair of forwards. The mathematical examples use artificial inputs and clocks. No candidate ran on hardware.

#pagebreak()
= Which code ran?

#cap[OBSERVATION AND SOURCE RECONSTRUCTION]
The target is the Ryzen 5 3600, RTX 5070 Ti with 16 GB, Windows 11, a resident worker, ordinary depth and batch one. The archived #link(repo+"docs/inputs/bootstrap-kit/04-ENVIRONMENT-RECEIPT.txt","inventory") reports Windows build 26200, 25H2, WDDM and a legacy registry label. The analysis uses the requested target and no fresh device probe.

#tbl((103pt,1fr),th[Link in the chain],th[What binds the evidence],
[Runtime],[#paper("WP-0058/worker.py#L74-L116","WP-0058") loads ObservedNative. Its #paper("WP-0015/astra/native.py#L62-L80","inherited loader") calls #link(repo+"workers/local_ocr/local_ocr/worker.py#L141-L163","RealTorchRuntime") with BF16, evaluation mode and CUDA. Profile and ordinary preflight agree on the worker source digest, manifest and dependency lock.],
[Model],[#src("modeling_unlimitedocr.py#L1-L28","UnlimitedOCR") uses the #src("modeling_deepseekv2.py#L36-L58","DeepSeek wrapper"). The attention patch leaves the base expert path in place. The #link(repo+"research/astra/sources/hf-config.json.txt","configuration") and #base("3647-L3655","layer rule") select a dense first layer and MoE in layers 1–11 of 12.],
[Selection],[#paper("WP-0055/harness/wp55_observe.py#L120-L149","Resolved code tags") connect scopes to live functions. The 22 inference scopes, copies and single-row expert shapes fit the evaluation branch at expert parallel size one. No training dispatch or inter-rank exchange is needed.],
[Attention],[The ordinary and profiled records report 12 Triton starts, 12 unavailable results and 12 dense starts on the monitored path. This attention fallback coexists with routed MLPs. It does not turn the eleven expert layers dense.])

The #paper("WP-0058/page/source.json","archived environment") identifies Torch 2.13.0+cu130, Transformers 4.52.1 and NumPy 2.2.6. The loader locks checkpoint #tiny[0480966938291445591f69f08a13b041c073a96a]. Source identities are checked against the pinned manifest. The runtime records cannot attest every internal instruction, register or weight byte.

== Where the design applies
The 279-position prompt and visual prefill stay unchanged. Forwards 201 and 202 each have a single input row. A scored reading emitted 363 IDs and used 364 forwards including prefill and the terminal decision. Thus there are at most $363 times 11=3993$ eligible singleton layer invocations per such page if every decode invocation qualifies. The trace observes just 22. A longer page, other depth, training, batching or multiple ranks changes the problem.

#small[Reconstruction uses records.py, functions provenance, ordinary and reconstruct. Failure to match the pins, tags, shapes, stream or source identity invalidates the corresponding inference. No runtime probes are involved.]

#pagebreak()
= What information must survive routing?

Let $x in RR^h$ be a normalized row entering one MoE layer, written as a column, $h=1280$. The #base("553-L573","gate") has stored weights $W in RR^(64 times h)$. Let $F$ denote conversion to FP32, $B$ conversion to BF16. A superscript “nat” on an operation denotes the original machine operation including its evaluation order. In evaluation mode the observed operator inputs to the gate linear map are FP32.
$ z = "linear"^"nat"(F(x),F(W)), quad s_i = exp(z_i) / sum_(a=0)^63 exp(z_a). $
The latter is the real formula. The executable reference is native FP32 softmax. For slots $j=0,...,5$, let $(w_j,e_j)$ be the values and distinct indices returned by native greedy top-k with sorting disabled, after #base("622-L627","scaling") the values by 1. No normalization over six follows. In particular six weights of $1/8$ multiplying six unit outputs give $3/4$, whereas renormalizing gives 1.

== The permutation is a contract
The #base("751-L757","native dispatcher") scatters ones at those IDs, sums down the row dimension and sorts the flattened IDs. With a single row write
$ c_i = sum_(j=0)^5 bold(1)[e_j=i], quad e_(pi(0)) < dots < e_(pi(5)). $
Then $c_i in {0,1}$ and $sum_i c_i=6$. The sorted token at position $r$ is copied from input row $floor(pi(r)/6)=0$. Let $E_i$ be expert $i$. Iterating increasing expert index and skipping zero counts produces $Y_r=E_(e_(pi(r)))(x)$. Native #base("790-L824","concatenation and scatter") sets $Z_(pi(r))=Y_r$. Since $pi$ is bijective, setting $r=pi^(-1)(j)$ gives $Z_j=E_(e_j)(x)$ at every slot.

#tbl((96pt,1fr),th[Worked route],th[Zero-based entries, left to right],
[Top-k slots],[17, 2, 63, 5, 48, 31],
[Dispatch permutation],[1, 3, 0, 5, 4, 2],
[Evaluated IDs],[2, 5, 17, 31, 48, 63],
[Restore],[Result 2 goes to slot 1, result 5 to slot 3 and result 17 to slot 0. The remaining results go to slots 5, 4 and 2.])

For two tokens the sorted index is $6b+j$ for input row $b$. Equal expert counts can describe opposite token assignments. Even for one row, counts alone lose slot order. Preserve the actual emitted IDs and weights. A duplicate index, missing slot or changed pairing defeats the construction.

#pagebreak()
= Independent values, ordered arithmetic

For routed expert $i$, let $G_i,U_i in RR^(m times h)$ and $D_i in RR^(h times m)$ be three bias-free matrices with $m=896$. Define $sigma(v)=v/(1+exp(-v))$ componentwise and $⊙$ as elementwise product. The #base("503-L519","real expert") and real layer output are
$ E_i(x)=D_i (sigma(G_i x) ⊙ U_i x), quad y=sum_(j=0)^5 w_j E_(e_j)(x)+S(x). $
Here $S$ is one #base("721-L748","shared MLP") of the same form with width $1792=2m$. Replacing it by two separately rounded partial networks can change the output. The decoder then adds the residual, as in #base("3708-L3717","the layer return").

== What can commute
Freeze $x$, weights and route. Give each expert a private output row and protect every live intermediate from overwrite. Let $P_j$ write only slot $j$. It reads no other slot. For $i!=j$, the transforms $P_i P_j$ and $P_j P_i$ agree because they read the same immutable inputs, write disjoint rows and leave every other coordinate unchanged. Adjacent swaps give every schedule. Within one expert the two first projections read the same input. SiLU depends on the gate projection, the product on both branches and the down projection on that product. A shared branch can logically start at $x$.

#note[*Limit.* A shared scratch buffer invalidates the commutation proof. If one expert stores 2, another writes 3 to that location, then both read it, the first consumes 3. Protect scratch by disjoint ownership or a proved last-use event. A common input also has to stay live through the shared read.]

#block(inset:9pt,fill:grey,width:100%)[
#set text(size:10.5pt)
#grid(columns:(61pt,1fr,98pt),gutter:6pt,align:horizon,
 [*Input* $x$],[Gate → unsorted slots → six independent experts],[→ restore → reduce],
 [*Same* $x$],[Shared projection network, width 1,792],[→ shared result],
 [*Join*],[Reduced BF16 result + shared result → residual],[→ next state])
]
#small[Value dependencies. Native issue serializes the two branches. Concurrent evaluation requires an explicit join. No speculative cache advance is allowed.]

== A layer is still a dependency
The next layer consumes the combined result through the residual path. A nonzero expert weight can change a coordinate and hence change the next router’s scores. Even a scalar branch returning 1 instead of 0 can reverse a later comparison against $1/2$. Without certified insensitivity the new state must be available. Likewise the selected token and cache advance constrain the next decode step. This rules out treating 3,993 sites as one independent batch. Zero weights do not authorize skipping calls under an exact execution contract.

In real arithmetic the slot proof permits a direct write to $Z_j$. On the machine, even disjoint writes can indirectly change library workspace or algorithm selection. A finite execution must satisfy the stronger conditions on the next page.

#pagebreak()
= What counts as the same calculation?

#cap[REQUIRED INVARIANT · HARDWARE EQUIVALENCE IS OPEN]
Use the identical native gate invocation and preserve the returned slot IDs and weight bits. For each selected expert require the same input and parameter bytes, the same BF16 boundaries for gate projection, SiLU, up projection, product and down projection, and verified equivalent intermediate arithmetic. FP32 tensor inputs alone do not specify a dot-product tree, reduced-precision mode, activation approximation, denormal policy or fused operations.

#base("815-L824","Native restoration") produces a six by 1,280 BF16 tensor, viewed with a leading singleton. For coordinate $a=0,...,1279$, let $R_"nat"$ denote the actual reduction along the six slots and $⊕_B$ the original BF16 addition. The observed FP32 multiplication and sum are followed by a cast, then the shared addition.
$ y_a = B(R_"nat"((F(Z_(j,a)) times_"nat" w_j)_(j=0)^5)) ⊕_B S(x)_a. $
Keeping logical order alone leaves the reduction tree open. Preserve layout, strides, operation path and workspace or demonstrate equivalent operations. Reusing a top-k kernel on a new run is weaker than consuming the exact original result. #link("https://docs.pytorch.org/docs/stable/generated/torch.topk.html","PyTorch warns about tied indices"). That general warning does not certify a particular archived invocation.

== Four exact witnesses
#tbl((96pt,1fr),th[Change],th[Constructed scalar result, round to nearest with ties to even],
[Tie at rank six],[Seven scores of $1/8$ and 57 of $1/456$ sum to 1. Among the seven, let only expert 6 return 1. Selecting 0–5 gives 0. Selecting 1–6 gives $1/8$.],
[FP32 order],[Weights $1/8$ and BF16 outputs $8, 2^(-21), -8, 0, 0, 0$ give terms $1,2^(-24),-1,...$. Adding left to right loses the half-ulp and returns zero. Cancel the ones first and $2^(-24)$ survives even BF16.],
[Weight narrowed],[For outputs 8 and −8, weights $1/8+1/4096$ and $1/8$ give $1/512$. Narrow the first weight to BF16 and the difference vanishes.],
[Shared add moved],[A routed sum $1+1/256$ rounds to BF16 1. A shared −1 then gives zero. Add it before narrowing and $1/256$ survives.])

These are existence results for specified operations. The archive does not reveal the native reduction tree. Include signed zero and nonfinite handling in a byte check. Evaluating unused experts then multiplying their outputs by zero is unsafe for nonfinite terms.

== From a local equality to the whole reading
Induct over layers and decode steps. Start with identical checkpoint, raster, prompt, cache and guard state. If the gate returns identical bits and every slot, reduction, shared addition and residual satisfies the contract, the next hidden state agrees. With unchanged deterministic continuation the prefix, page markers and both guard branches therefore agree, including the terminal state. One mismatched intermediate breaks this proof even when the final argmax has the same ID. Hardware equivalence remains open.

#pagebreak()
= Reconstructing the routing transfers

#cap[ONE INSTRUMENTED PAGE · TWO FORWARDS · NO TIMING TRANSFER]
The #paper("WP-0058/page/timeline.json.gz","timeline") and #paper("WP-0059/evidence/operators.json.gz","operator projection") identify the same trace, process 9300, thread 20168. The #paper("WP-0058/page/page-clocks.json","window record") pins decode 201–202. All 6,974 device activities have distinct correlations on device 0, context 1, stream 7. None supplies a physical submission timestamp.

Start at every pageable device-to-host activity and follow its correlation back to a worker copy API. Find a unique enclosing copy operator, then its conversion parents and the enclosing routing, MoE, layer and forward scopes. Each tensor pair has shape [64] and type int64. A stream synchronization follows the copy API inside the operator. The 512 bytes per transfer are inferred from shape and type. Inside each routing scope the transfer precedes six MLPs. Outside it, one wider MLP belongs to the same MoE. Two dense layer-zero calls bring the total to $132+22+2=156$.

#tbl((1fr,65pt,65pt,75pt),th[Summed intervals in ms],th[201],th[202],th[Both],
[Count conversion on host],[1.5096],[1.1025],[2.6121],
[Within it, copy API],[0.7956],[0.6738],[1.4694],
[Within it, stream sync API],[0.0807],[0.0804],[0.1611],
[Device copy activity],[0.006911],[0.006784],[0.013695],
[Six routed MLP host scopes per layer],[39.7579],[35.1369],[74.8948],
[Their launch APIs],[17.6925],[16.3208],[34.0133],
[Their device activities],[1.907188],[1.889324],[3.796512],
[Whole routing function on host],[67.7667],[55.7447],[123.5114],
[Whole MoE on host, including shared],[102.7965],[92.3874],[195.1839])

#small[Sum disjoint intervals within each row. Never add nested or overlapping rows. Host scope includes instrumentation and descheduling. Copy duration is neither the wait nor its removable fraction.]

Each routed row shows three BF16 linear operations with GEMV-named kernels, SiLU and multiply, five activities per call and 660 in total. Their time from first start to last finish summed over 22 layers is 77.175586 ms including gaps. The shared MLP host scopes total 53.0974 ms. Two WP-0059 waits of 16.8479 and 20.3426 ms lie inside their outer observer brackets in layer 5. This is containment, with no causal attribution to shared arithmetic.

#pagebreak()
= Was the device waiting for the host?

Let a recorded device end $v$ map to host time $v+delta$ in ns with a single unknown offset $delta in [l,u]$. For host entry $a$, set $d=v-a$. Completion is earlier throughout if $d+u<0$, later throughout if $d+l>0$, and unresolved otherwise. A tie stays unresolved. These are interval tests on timestamps, conditional on a common shift.

#link(prev,"WP-0063 page 3") derives $l=-10646$ and $u=104154$ from entry and device fences. Two extra scalar dependencies reduce $u$ to 5256. Both use a 500 ns allowance in fitting the shift. The allowance is already in the endpoints. Independent additional timestamp error would require further widening.

#tbl((1fr,84pt,84pt),th[Device end relative to host entry],th[Device fences],th[Plus scalar fences],
[Count reduction vs count copy API],[22 / 0 / 0],[22 / 0 / 0],
[Immediately preceding gather vs copy API],[2 / 1 / 19],[21 / 1 / 0],
[One expert’s last kernel vs next expert’s first launch],[106 / 1 / 3],[109 / 1 / 0])
#small[Cells give counts earlier / later / unresolved. The last row covers five transitions per route times 22. These dependent events share one calibration.]

== The relevant fence reaches beyond the count
The count sum is followed by sorting, position mapping and gathering six copies of the input on the recorded stream. Its largest $d$ is −538,928 ns, so even the broad upper endpoint leaves 434,774 ns before the copy API. The immediately preceding gather in forward 202, layer 5 instead has $d=41345$ ns. It finishes at least 30,699 ns after that entry. Thus early completion of the count calculation does not imply a dependency-free read. Conversely the observation cannot isolate queue delay, active or blocked host time, transfer setup, or the effect of moving that fence.

== An expert boundary can have the opposite sign
At that same layer the fourth expert’s last device activity ends 107,333 ns after the fifth expert’s first launch entry before shifting clocks. Even the lower shift puts it 96,687 ns later. The device still executes those activities in order. Overlapping requests are possible here, but no scheduler can exploit the other 109 tightly classified boundaries by merely allowing simultaneous execution at their original issue times if previous work cannot be delayed.

#note[*Scope.* The 22 transfers, 11,264 logical bytes and 132 calls establish the repeated structure in these two forwards. They reveal neither the selected ID values nor ordinary waiting cost. A conflicting join, unstable shift or an additional unobserved stream would invalidate the affected timing inference.]

#pagebreak()
= A bound for changing only the stream order

#cap[CONDITIONAL COUNTERFACTUAL · NOT A SPEED ESTIMATE]
Consider each sequence of 30 consecutive routed device activities, five per expert. Keep the actual API entries, durations, within-expert stream order and every delay outside the removed dependency fixed. Remove just the five edges between adjacent experts. Allow unlimited resources. How much earlier could all six finish?

For activity $i=1,...,30$, let $s_i,f_i$ denote original device start and finish, $a_i$ its launch entry in host ns, and $r_i=a_i-delta$ its earliest issue floor on the device clock. In this model an enqueue cannot execute before entry. For $i>1$ write
$ s_i=max(r_i,f_(i-1))+q_i, quad q_i>=0. $
Hold the residual $q_i$ fixed after a stage becomes eligible. Treat the first activity as unchanged. This is one way to model unobserved delays. If an additional absolute release is unchanged, the benefit can only shrink relative to the fixed residual model. Accelerator contention, later issue and extra synchronization can further reduce benefit. Changed delays or earlier issue require a new model.

== Propagation proof
Let $b_i=max(0,f_(i-1)-a_i+u)$. Starting with $p_1=0$, bound the finish advance of stage $i$ by
$ p_i = cases(b_i & "first stage of a later expert", min(p_(i-1),b_i) & "otherwise"). $
At a deleted edge, replacing the previous finish by the launch floor can save at most the positive difference. At a retained edge, bringing a predecessor forward by $x>=0$ saves $min(x,max(0,f_(i-1)-r_i))$ by subtracting two maxima. All operations are monotone in the shift, so $u$ suffices. Equal durations pass that bound to the finish. The join cannot precede its own last indexed activity. Its advance is at most $p_30$, even if another expert becomes last.

#tbl((1fr,1fr,1fr),th[Across 22 routes],th[Largest stage bound],th[Sum of join bounds],
[Device fences],[211.487 µs],[25.081 µs],
[Plus scalar fences],[112.589 µs],[0 µs])

In forward 202, layer 5, $107333+5256=112589$ ns is available at the fifth expert’s first stage. Subsequent launch floors reduce that to 62,320, then 1,092 ns, and the sixth expert starts with zero. With the broad upper shift only this layer retains a positive join bound. An explicit recurrence replay and 10,125 small schedules check the derivation. This says nothing about grouping that brings launch requests forward.

#pagebreak()
= Where must the selected addresses come from?

#cap[CONSTRUCTION FOR B AND D · ONE SINGLETON INVOCATION]
Fable’s strongest observation is about information. Suppose only the device knows the six distinct IDs, every six-element set is possible, host arguments name exactly the selected weight objects, and objects have distinct addresses. No host-side predictor or duplicate computation is available. Two routes requiring different arguments cannot share an indistinguishable host transcript. Thus the host needs route information. A fixed-length message distinguishing all sorted sets needs
$ ceil(log_2 binom(64,6)) = ceil(log_2 74974368) = 27 "bits". $
For arbitrary slot order there are $6!$ times as many sequences. This is a distinguishability bound, independent of transfer granularity. With a known constant set or host recomputation the premise fails. Native 512-byte counts are one implementation.

== A third representation beyond staging or evaluating all 64
At initialization let $P_(l,i,b)$ point at the existing immutable matrix of layer $l$, expert $i$, projection $b in {G,U,D}$. Sentinels or stale addresses are disallowed. Populate a device descriptor for each sorted row from the original indices and permutation.
$ Q_(r,b) = P_(l,e_(pi(r)),b), quad r=0,...,5. $
For the worked example the first descriptor names expert 2, the second expert 5. Every reader uses a fixed address of the descriptor array. Only its contents vary. A preceding device operation fills all 18 pointers and establishes happens-before order. Preserve the native sorted input, concatenation and scatter initially. Allow no implicit host scalar read or shape-dependent allocation. The descriptor operation requires no CPU decision about the selected set.

#note[*B · sequential witnesses.* Six ordered expert invocations can use an indexed matrix-vector routine, or six one-member pointer batches per matrix, on one stream with private output slices. The latter is an interface hypothesis. A different witness stages the six selected weight sets into fixed scratch and uses the old call shapes. A binds the selected addresses at launch, so retaining its exact host call interface while eliminating the information edge is impossible under the stated assumptions.]

The table proposal needs 16,896 bytes for $11 times 64 times 3$ eight-byte addresses, plus 144 bytes for the selected weights per in-flight layer. Input, output and workspace descriptors are additional. No weight bank is logically required. Pointer lifetime and backend support remain open. Fable’s contiguous-bank construction is a distinct option with a different price.

#pagebreak()
= How would grouped execution work?

#cap[C AND D · SAME ARITHMETIC CONTRACT, DIFFERENT RELEASE CONDITIONS]
*C with streams.* Retain the native host count loop. Record availability of inputs on the producing stream. Let other streams wait for that event, evaluate each expert with disjoint workspace, signal completion, then join all six before concatenation. Serial host issue still limits overlap. Equal addresses do not lock the library algorithm. #link(blas+"#results-reproducibility","cuBLAS reproducibility guidance") identifies workspace selection across streams as a concern. Pin handles and independent workspaces and verify results. Serialization remains a legal schedule.

*C with grouping.* Keep the read, sorted order and input rows. Build the pointer list on the host and transfer it, or gate otherwise identical device descriptors on the host decision. Do not omit the host work from a comparison. Three batches of six independent matrix-vector products plus two pointwise stages can express the six experts. Order them gate projection, SiLU, up projection, multiply and down projection. One launch per stage is an assumption. A library call may expand to many kernels.

*D with grouping.* Supply the descriptor array from the device and launch the same stage shapes. The host knows only fixed sizes. One plausible interface is #link(blas+"#cublasgemmgroupedbatchedex","cuBLAS 13.0 grouped batched GEMM, §2.8.15"). The documented interface has device pointer arrays and host dimensions and group sizes. BF16 inputs and outputs with FP32 compute are listed. That does not establish availability, internal synchronization, latency or identical bits for this installed workload.

#tbl((97pt,1fr),th[Layout witness],th[One group of six independent products],
[Gate and up],[Each row-major weight [896, 1280] is a column-major [1280, 896] view. Transpose that view against an operand of shape [1280, 1]. Matrix dimensions $(M,N,K)=(896,1,1280)$.],
[Down],[Row-major [1280, 896] gives the transposed operand at $(1280,1,896)$. In both cases choose leading dimensions $K,K,M$, scale 1 and output coefficient 0.],
[Conditions],[Use non-overlapping output ranges. Check actual strides, alignment, workspace, pointer residency and lifetime. Both input widths times two bytes are multiples of 16. Retain the native elementwise casts.])

A host pointer argument that still depends on an expert ID, an internal metadata copy to the CPU, or a hidden stream-wide fence defeats the claimed isolation. A changed GEMV result or altered tie selection defeats exactness even if the page happens to match.

#pagebreak()
= Can parallel execution fit the machine?

#cap[PAYLOAD CALCULATIONS · NO OBSERVED BANDWIDTH OR OCCUPANCY]
One BF16 routed expert uses $3 h m$ values, two bytes each. Each selected weight participates in one multiply and one addition under the two-FLOP convention. We count logical matrix reads once. Cache hits, rereads, spills, activations and metadata change physical traffic.

#tbl((1fr,103pt,112pt),th[Object],th[Logical bytes],th[Meaning],
[One expert],[6,881,280],[6.5625 MiB],
[Six routed experts],[41,287,680],[39.375 MiB per site],
[Shared width 1,792],[13,762,560],[13.125 MiB per site],
[All routed weights],[4,844,421,120],[4.512 GiB in 11 layers],
[Six routed experts over 3,993 sites],[164,861,706,240],[One pass per site])

Logical arithmetic intensity of the routed projections is $6 times 3 times 2 h m / 41287680=1$ FLOP/byte. Let $W$ be bytes that must cross a specified bottleneck, $b$ its upper rate in bytes/s, $F_o$ operations, $f$ a matching compute-rate ceiling, and $L$ a dependency-chain floor in seconds. Every completion time $T$ obeys $T>=max(W/b,F_o/f,L)$ by conservation and precedence. Use a maximum because service may overlap.

At the #link("https://www.nvidia.com/en-me/geforce/graphics-cards/50-series/rtx-5070-family/","RTX 5070 Ti nominal 896 GB/s"), a cold full read from device memory would alone require at least 46.08 µs for six experts at that ceiling. At half that rate the example doubles. If half the values are already in cache the original traffic premise fails. A fully utilized channel moving unchanged bytes gives no bandwidth saving from extra streams. A staged copy also reads and writes the selection before its consumer reads it. Staging can triple logical payload, though cache can absorb some traffic.

== Space and lifetime are separate constraints
Gathered inputs and routed outputs each take 15,360 bytes. Gate and up together take 21,504, their product 10,752 and the FP32 terms 30,720. These are individual payloads. Let $M(t)$ sum unique live allocations, library scratch and allocator slack at instant $t$. Require $max_t M(t)$ within an independently available budget, counting aliases once. The archived 7,480,541,184-byte reserved peak is historical. A display adapter shared under WDDM offers no guaranteed spare capacity from that number.

#pagebreak()
= A legal schedule can still be serial

On a streaming multiprocessor let $R,S,T,B$ be the available register, shared-memory byte, thread and block limits. Let one block require $r,s,t$ in those units after allocation rounding. Its resident block count is at most
$ n <= min(floor(R/r),floor(S/s),floor(T/t), B). $
Omit zero-demand constraints. Every launch must fit each resource. Occupancy is bounded by resident warps over maximum warps, also subject to warp-allocation limits. This is a necessary capacity test. It gives no sufficiency guarantee for concurrent scheduling.

In an artificial example, 64 register units and two blocks requiring 40 each permit only one on the same multiprocessor. At 32 each, two fit that constraint but may still contend for memory. Independent kernels may occupy different multiprocessors. Registers, actual grid shape, allocations and occupancy are unknown here. See #link("https://docs.nvidia.com/cuda/archive/13.0.0/pdf/CUDA_C_Best_Practices_Guide.pdf#page=65","CUDA 13.0 Best Practices §11.5") for the distinction between stream ordering and possible overlap.

== A lifetime proof by construction
Let $u$ name an allocation, $w(u)$ its producing write and $r_j(u)$ its consuming reads. Require completion of $w(u)$ before every read, and every last read before any conflicting reuse. For a common stream, enqueue order enforces this if the operations obey stream semantics. For multiple streams, place an event after production and join all consuming completions before reuse. Apply the same test to descriptor arrays, views, weights, scratch, outputs and the route itself. Keep parameters owned and addresses stable until retirement. Bound in-flight slots or wait for a slot to retire.

#tbl((101pt,1fr),th[Failure],th[Consequence and required response],
[Pointer moves],[A valid descriptor can name the wrong storage after relocation. Invalidate and rebuild only at a safe boundary. Price that work.],
[One early reuse],[One lane consumes a later token’s operand. Even a matching final ID cannot rescue this violation.],
[Partial completion],[Retire all live work. A second cache advance or duplicate guard invocation invalidates the comparison. Abandon the page unless a proved pristine fallback exists.])

#note[*Scope.* This schedule gives a race-free dependency order under the named contracts. It cannot establish which kernels will be selected, how many will overlap or how much wall time is exposed. Those are separate empirical obligations.]

#pagebreak()
= When do fewer launches pay?

For a fixed schedule let vertices denote non-overlapping pieces of work on each resource. Include issue, routing, allocation, copies, resource serialization and joins. Write $d_v$ for the duration of vertex $v$ and $F_v$ for its finish relative to the page start, both in seconds. Resources with contention need durations or service curves for that actual schedule.
$ F_v = d_v + max_(u in "pred"(v)) F_u, quad T=F_"page end". $
An empty maximum is zero. Induction over this acyclic order gives the longest path. Waiting for a predecessor is already in the maximum. Charge only separate overhead. Removing work off the longest path need not advance the page. A substitution that changes edges needs its own schedule.

== A solvable one-stream example
Use arbitrary time units from one common local origin. Let $R$ be device completion of input preparation, $h_0$ the host’s earliest readiness to request the count, and $c$ the remaining read, loop and binding cost after both are ready. In A and grouped C let device readiness $U=R$ and first-issue preparation finish $H=max(R,h_0)+c$. In B and D let $p$ be host completion of descriptor-kernel submission and $m_0$ its device duration. Then $U=max(R,p)+m_0$, $H=p$. Preparation costs are included once. This model assumes no additional release constraint. Real C may need a separate transfer vertex.

Let $n$ be serial launches with issue interval $a$ and effective service $s$ each. The CPU can issue while the device runs. For $i=1,...,n$, let $F_0=U$ and
$ F_i=max(F_(i-1),H+i a)+s, quad
F_n=max(U+n s, H+a+n s, H+n a+s). $
Unrolling gives terms $H+i a+(n-i+1)s$ plus the initial term. These are affine in $i$, so an endpoint maximizes them. If $a=s$ the endpoints tie. If $U$ dominates, reducing issue interval alone can have zero effect. Final local time is $max(F_n,L)+k$ with independent competing finish $L$ and additional exposed cost $k$. This competitor is hypothetical. The native shared call follows routed evaluation.

#note[*Break-even.* For a target below local time $t$ require every term inside both maxima to be below $t-k$. Necessity and sufficiency follow from the definition of maximum. Setting $t$ to the comparator makes a strict local win test. Page savings still depend on downstream joins and setup.]

#pagebreak()
= A counterexample for every favorite

#cap[SYNTHETIC SCHEDULES · NO CALIBRATION TO OCR]
Use the preceding model with $n=30$ for A and B, $n=5$ for grouped C and D. The single-launch cost $s$ changes to $s_g$ for a grouped launch. In these cases $R=10$, $h_0=8$ and $k$ is zero except where charged to D. Inputs in the second column are $(c,p,m_0,a,s,s_g,L,k_D)$ in arbitrary time units.

#tbl((96pt,1fr,35pt,35pt,35pt,35pt,29pt),th[Case],th[Parameters],th[A],th[B],th[C],th[D],th[$I$],
[Issue pressure],[3,9,2,4,1,6,0,0],[134],[130],[47],[43],[0],
[Service pressure],[3,9,2,1,4,24,0,0],[134],[132],[134],[132],[0],
[Costly group],[3,9,9,1,4,26,0,0],[134],[139],[144],[149],[0],
[Serial device wins],[8,9,2,1,4,28,0,0],[139],[132],[159],[152],[0],
[Extra joint cost],[3,9,2,4,1,6,0,8],[134],[130],[47],[51],[−8],
[Masked at join],[3,9,2,4,1,6,200,0],[200],[200],[200],[200],[0],
[Fast grouped stage],[6,6,1,3,5,1,0,0],[169],[161],[32],[22],[2])

In the first row A finishes at $max(40,47,134)=134$. D finishes at $max(42,43,35)=43$. In the second row service takes 120 units for either launch shape. Grouping alone adds no value. In the third row it increases cost. In the last row an unusually fast grouped stage deliberately changes the limiting term. Its rates are chosen to test the algebra.

== Interaction can have either sign
Write $G_Z=T_A-T_Z$ for the gain of design $Z$ over A in the same unit. Then
$ I=G_D-G_B-G_C=T_B+T_C-T_D-T_A. $
Zero means additive gains on that scale. The fifth row costs D eight extra units, hence $I=-8$. In the last row device selection is worth 8 units at single shape and 10 at grouped shape, giving $I=2$. This contrast concerns design packages. If changing the route also changes workspace or kernels, it cannot separate a pure barrier effect.

#note[*Necessary controls.* Freeze a common descriptor consumer in serial and grouped forms. Toggle a redundant native read with identical device inputs to test that dependency alone. Compare host-filled with device-filled descriptors separately to price useful binding. Retain original A for end-to-end attribution.]

#pagebreak()
= What would pay for an exact page?

Let $Z$ denote one candidate, $N$ the number of completed assigned pages per setup, $J_Z$ its incremental setup time in seconds and $T_(Z,i)$ synchronized time from the same entry through page publication and the same terminal fence as stock $T_(A,i)$. Include all within-page setup, qualification overhead required in use, staging, synchronization, cleanup and any proved safe fallback. Do not count those again in $J_Z$.
$ G_Z^(N) = sum_(i=1)^N (T_(A,i)-T_(Z,i))-J_Z, quad
g_Z=G_Z^(N) / sum_(i=1)^N T_(A,i). $
Only a positive total reduces elapsed time. With constant gain $r>0$ seconds per page, the smallest paying integer horizon is $floor(J_Z/r)+1$. With $J_Z=2$ s and $r=0.25$ s, eight pages tie and nine pay. With $r<=0$ and nonnegative setup no horizon pays. This is economic break-even. A business minimum has not been specified.

== A useful upper bound needs exposed work
For a fixed graph with nonnegative reductions only, take any original critical path of length $T_A$. If durations along it can fall by at most $X$, its surviving length is at least $T_A-X$, so gain is at most $X$. Parallel work can hide all of it. If only $q$ of 3,993 sites qualify and each can remove at most $b$ seconds on that path, then $X<=q b$ for those sites, with disjoint accounting. At 1,000 sites and a hypothetical 20 µs each, even the ceiling is only 20 ms. Grouping that changes edges invalidates this argument unless an equivalent surviving chain is proved.

== Decision under uncertainty
Use complete assigned pairs with identical page and entry conditions. Let measured stock minus candidate times be $d_i$ seconds. Suppose independent evidence bounds each paired error including drift and order by $b_i$ and setup is known. Summing inequalities bounds net gain by $sum_i d_i - J_Z plus.minus sum_i b_i$. Add any setup uncertainty to the radius. A positive lower endpoint supports a win for that population. A nonpositive upper endpoint refutes a positive gain. Otherwise abstain. At differences 4 and 5, budgets 1 each and setup 7, zero remains possible.

Changed bytes or decisions veto the claim. Missing evidence, timeouts, partial attempts, unsupported execution, unpriced fallback or absent error bounds are incomplete. Keep failures in the assigned denominator. Freeze a balanced randomized comparison, drift and carryover controls, and a sample size justified by observed variability before any future timing trial. There is no such calibration today.

#pagebreak()
= What the independent returns changed

#cap[ONE BOUNDED MEMO AND TWO FROZEN RECONSTRUCTIONS]
*Fable* supplied the launch-argument objection, a staged alternative and an arithmetic witness. In FP32, sum $1,2^(-8),2^(-24),2^(-24)$ left to right. Both small terms round away at a half-ulp tie. BF16 then gives 1. Summing small terms first gives $1+2^(-8)+2^(-23)$ and BF16 gives 1.0078125. The offline check reproduces both. I retain the counterexample and reject the claim that reusing the same input addresses alone settles exactness.

Fable estimated 39 activities through slot restoration from the source. There are 11 before the expert calls, 30 for the calls and two for concatenation and restoration, hence 43. Four further activities complete the combine. Sorting can require multiple operations. At width 1,280, 23,958 calls yield 30,666,240 output elements. The memo’s 73.6 million is incorrect. The model keeps Fable’s duplicate-bank option but the pointer construction disproves its necessity. Neither a constant per-launch price nor utilization times wall time is a certified device or savings bound. The proposed stopwatch around the read excludes the subsequent Python loop.

*Opus* independently measured 1.6617 ms from copy API entry through synchronization return across the 22 sites. It fits inside 2.6121 ms of conversions. Neither measures how long the CPU was blocked. A queued event query could test readiness at the query but changes the stream and cannot establish the counterfactual saving. We use Opus’s kernel and lifetime qualifications without assuming that the unprofiled device is mostly idle.

*Neon* supplied an important counterexample to removing a fence. Suppose a synthetic queue releases every 20 activities or at a forced flush, all times in µs. Issue ten light jobs at ten each, service one each. Then issue twenty heavy jobs at one each, service ten each, and do 200 units of CPU-only work before final flush.
#tbl((80pt,1fr),th[Case],th[Derivation of makespan],
[With fence],[At 100 pay 1 to flush, finish light service at 111, pay 1 to return. Issue all heavy jobs by 132. Device and host both finish at 332.],
[Without],[First ten heavy jobs join ten light at 110, finishing by 220. The last ten stay buffered until 320 and finish at 420.])

Removing the fence loses 88 µs here. This disproves unconditional monotonicity when releases change. It does not identify a Windows driver policy. A repeatable gap after an API return is compatible with deferred submission and other mechanisms.

#pagebreak()
= What carries over from WP-0063?

The exact companion #link(prev,"How much page time can the CPU save?") and #link(repo+"docs/research/WP-0063/host.typ","its editable source") are part of this handoff. The unchanged, adjacent WP-0063 directory is required for the full predecessor proof. The following identifies the applicable sections and their continued limits.

#tbl((81pt,1fr),th[Prior pages],th[Result retained, and what changes here],
[1–2, 11],[Six stock reads of one synthetic page span 40.786045–48.3305879 s. The post-hoc first-five mean exceeds A6 by 7.0682216 s, with 7.06334578 s between callback entries. Whole-delta and endpoint uncertainty remain distinct. A CPU contrast cannot price a route.],
[3–4],[Keep clock calibration, error, censoring, fixed-graph and join proofs. WP-0058/59 are one trace. We now follow the routing operators and their own kernels. Only the fixed-release question preserves the original timing edges.],
[5–6],[Preserve rotary state, guard and buffer conditions, including untested branches. The candidate touches only singleton expert evaluation. No rotary replay is introduced.],
[7–8],[Fixed order can manufacture a benefit at zero effect. Shared shocks can reject a genuine gain. The delay secant upper bound assumes unchanged paths and site count. Grouping breaks that premise.],
[9–12],[Retain withdrawal of the 8 ms experiment, the carryover and error examples and the hold. The extra routing analysis neither revives that experiment nor settles the sixth read.])

For clarity, let $P$ be outer progress duration, $D_0$ the post-first interval, $C_0$ the bracket thread charge, $X$ true execution inside $D_0$, and $Y$ true execution outside it but inside the bracket. In seconds, $0<=Y<=P-D_0$ and $abs(C_0-X-Y)<=epsilon$ imply
$ max(0,C_0-epsilon-(P-D_0)) <= X <= min(D_0,C_0+epsilon). $
Intersect the allowable sum with the outside-time range. At 0.1 s whole-delta error the six-read minimum share is 97.612%. Even 100% would permit polling. This paper assigns no cost by dividing CPU time among launches.

#small[WP-0055 paired observations had 7.577 s stock variation exceeding both observed between-arm differences. WP-0057’s rotary contract supplies preservation conditions. WP-0060–62 used checksum controls. Recorder qualification, an unresolved timing contrast and 12 zero pre-export counts leave ordinary OCR cost and terminal losses uncalibrated.]

#pagebreak()
= Which future observation could change the choice?

#note[*Hold for use.* The strongest design to investigate is a common six-slot descriptor consumer with unchanged gate, permutation, restore, reduction and shared path. It can express B and D without copying the expert bank. The archive cannot rank it ahead of native A or host-grouped C on ordinary pages.]

== First discriminate exactness
Before any timing interpretation, compare the original six expert calls with one grouped consumer on one identical, permitted singleton input with an actual selected route, still using the same gate result. Preserve sorted input rows and the native recombination. This is the smallest proposed rejection test for this grouped design. It is conditional on a separate authorization, an available input and an admissible implementation. The archive has no saved tensor fixture for it.

Record every selected projection, activation, product and output bit, IDs and FP32 weights, restored rows, reduction and shared result. Any difference falsifies that implementation’s exactness. Missing evidence is incomplete. One passing case establishes only that case. A failure with the same input addresses motivates isolating the library path. If the new consumer accepts only staged addresses, insert an otherwise unchanged single-call staging control to distinguish address from grouping effects.

== Then discriminate mechanism, only if qualified
#tbl((76pt,1fr),th[Hypothesis],th[Contrast and falsifier under the page rule on page 15],
[B vs A],[Earlier host progress exceeds descriptor and kernel costs. A nonpositive upper endpoint rejects a gain for the tested workload.],
[C vs A],[Grouped issue saves enough to beat changed arithmetic scheduling, workspace and synchronization. Include a same-route serial control. A loss despite fewer launches refutes launch count as a sufficient criterion.],
[D vs C],[Keeping the same grouped consumer, device selection pays beyond the host route. An upper endpoint at or below zero rejects incremental benefit, even if D beats A.],
[D vs B],[Grouping adds value with device selection fixed. A null with channel saturation is consistent with a service floor. It does not prove saturation.])

Neon’s proposed direct six-ID host read is a useful control. It also changes sorting, accounting and possibly restoration. Vary those separately. Retain matched inputs and a shared descriptor consumer across comparisons. A weaker output-only tolerance would violate the required numerical contract.

#small[Every completed page must also preserve the checkpoint, all gate and expert states, cache and page transitions, all 364 guard and stop decisions on the reference, 363 returned IDs, exact UTF-8, page and source linkage. Neither a passing microcase nor a faster instrumented window qualifies a page.]

#pagebreak()
= Reproduce and challenge the result

From the root of a local clone containing the pinned objects, with Python 3.12 and Git, run
#block(fill:grey,inset:9pt,width:100%, text(font:"DejaVu Sans Mono",size:9pt)[
python -I -B docs/research/WP-0064/records.py \
python -I -B docs/research/WP-0064/schedules.py \
python -I -B docs/research/WP-0063/replay.py])
The first program uses Git objects, reads no device and prints JSON with all 22 rows. The second uses synthetic numbers only. The third reconstructs the predecessor clocks, negative controls and guard examples. The examples and record joins require no model code. These checks cannot verify an unexecuted kernel.

#tbl((98pt,1fr),th[Check],th[How to falsify or reproduce],
[Record joins],[Recompute the common fingerprint, forward coverage, conversion ancestors, shape, dtype, correlation, API order and adjacent device indices. A contradiction breaks attribution.],
[Fixed issue],[For each endpoint inspect the positive slack before each launch. Compare the upper recurrence with an explicit residual-preserving schedule. The 10,125 artificial cases include gains and ties.],
[Equivalence],[For one fixed set, enumerate $720 times 720=518400$ slot and finish-order pairs with unique labels. Finite tests use explicitly rounded normal numbers and zero. These examples cannot certify a library reduction.],
[Schedules],[5,292 integer cases compare the unrolled formula to event recurrence. Seven scenarios and seven decision cases include veto, incomplete evidence and unresolved margins.])

== Attribution and source identities
#small[Chair · eld-coordinator, local Codex. Opus supplied the source audit, Gemini Neon the independent graph, Fable the launch-argument memo. Original submissions are preserved in the claude, gemini and fable subdirectories. Cloud Codex’s external routing calculation was checked against all 22 rows, timing intervals, correlation identities and both shift classifications. Its scope is advisory.

Input base #tiny[8af6d7eb753c9826024e785523071c142093790c] \
Trace archive #tiny[287db652faf967524798ed21b44e5fc6cc62688f] \
WP-0063 #tiny[518b1ab0986653c591f9a3c8bc40de65f9c18942] \
Reservation #tiny[dbff4ff5474c26836fe2ae785ef710738ddb69bc]

The input register binds the exact source trees, manifest and external digest. Provider receipts and the final disposition govern publication status. External references describe interface possibilities and hardware ceilings. They supply no measured results for this host. No implementation or live experiment is released.]
