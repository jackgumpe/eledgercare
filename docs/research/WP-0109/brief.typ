#set document(title:"Adding a second Triton projection",author:"eLedgerCare Research",date:none)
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
#let tag(body, color: pine, size: 8.7pt) = text(font: mono, size: size, weight: "bold", fill: color, body)
#let paperline() = line(length: 100%, stroke: 0.55pt + hair)
#let plain(body) = text(size: 11.0pt, fill: slate, body)
#let caption(body) = block(width: 100%, above: 5pt, below: 10pt, {
  set par(leading: 0.42em)
  plain(body)
})
#let topic(body) = block(above: 20pt, below: 10pt, text(size: 14pt, weight: "bold", fill: pine, body))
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
  table(columns: cols, stroke: none, inset: (x: 7pt, y: 6.7pt),
    fill: (_, y) => if y == 0 {ink} else if calc.odd(y) {fog} else {white},
    ..items.pos().enumerate().map(((i, item)) => if i < n {text(weight: "bold",fill: white,item)} else {item}))
})
#let mark(title, page) = [#tag(title) #h(1fr) #tag(page, color: slate)]
#let blockbar(x, y, w, h, c, t, fg: white, sz: 9.8pt) = place(top + left, dx: x, dy: y,
  rect(width: w, height: h, fill: c, radius: 2pt, inset: 0pt, align(center + horizon, text(size: sz, fill: fg, weight: "bold", t))))
#let txt(x, y, t) = place(top + left, dx: x, dy: y, t)
#set text(font: "Libertinus Serif", size: 12.7pt, fill: ink, lang: "en")
#set par(leading: 0.6em, spacing: 0.86em)
#show math.equation: set text(font: "New Computer Modern Math")
#show math.equation.where(block: true): set block(above: 9pt, below: 9pt)
#show heading.where(level: 1): set text(size: 26.5pt, weight: "bold", fill: ink)
#show heading.where(level: 1): set block(above: 15pt, below: 15pt)
#show link: set text(fill: pine)
#set page(paper: "us-letter", margin: (left: 54pt, right: 54pt, top: 59pt, bottom: 55pt),
  fill: white,
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0109] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[KERNEL DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/419b3e2fcf5d6609bb66ad5fecd4bf99572d855d/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")


#section[Can we save time twice?][Yes. Using the custom kernel for up as well as gate reduced median time by another 13.8–20.5% across four changing input sequences. Both projections agreed bit for bit with the native results.]

#topic[Two separate calls share the same input]
#text(size:11.6pt)[The router selects six experts for each input row. Inside one expert, the gate and up matrices each map 1,280 inputs to 896 values. We call the same Triton kernel once per matrix. The last projection, down, stays native.]
#block(width:100%, fill:fog, inset:10pt, above:10pt,below:8pt,{
  let cell(t,c) = block(fill:c,width:100%,radius:2pt,inset:(x:4pt,y:7pt),
    align(center,text(fill:white,weight:"bold",size:11.5pt,t)))
  grid(columns:(1.15fr,18pt,1.2fr,18pt,1.23fr,18pt,1.14fr),align:horizon,
    cell([Input #linebreak() 1,280],ink),align(center)[$arrow.r$],
    stack(dir:ttb,spacing:5pt,cell([Gate #sym.arrow.r SiLU],blue),cell([Up],pine)),
    align(center)[$arrow.r$],cell([Multiply #linebreak() 896],plum),align(center)[$arrow.r$],
    cell([Native down #linebreak() 1,280],ink))
})
#caption[Inputs and outputs are stored in BF16. Each dot product uses 32 parallel sums of 40 products in FP32. Five merges at distances 16, 8, 4, 2 and 1 precede the final BF16 rounding.]
#text(size:11.8pt)[For output $j$, let $g_j$ and $u_j$ be the gate and up values. The input to down is a vector of rounded products $p_j$. Writing $R$ for nearest-even rounding to BF16, the stage boundaries are]
#boxeq[$ p_j = R(R("SiLU"(g_j)) dot u_j), quad j = 0, ..., 895. $]
#topic[Did every intermediate value agree?]
#tbl((1.3fr,1.35fr,1.15fr,1.15fr,0.95fr),
  [Projection],[Values tested],[Old errors],[Alone],[Both],
  [Gate],[18,649,344],[1,655],[0],[0],
  [Up],[18,649,344],[1,801],[0],[0])
#caption[Counts compare the same 2,070 natural rounds to the native result. “Alone” and “Both” count incorrect words. A zero gate can hide an up error at multiplication, so checking only the final sum would miss some failures.]
#note([CHECKING THE PREVIOUS FAILURES],[All 139 previously differing gate coordinates and 136 up coordinates matched when changed separately. Every one matched again when both changed. These 550 checks revisit 219 different rounds, since 56 have a target on each projection.])
#text(size:11.4pt,fill:slate)[All seven stages matched on 2,070 natural rounds and 16 forced cases. With five schedules and both joint and split execution for pairs, this covers 17,495 replays. The experiment used one RTX 5070 Ti and the first routed layer only.]
#pagebreak()

#section[What did the second change buy?][Adding up after gate saved 25 µs on single rows and 55–64 µs on pairs, using the median paired differences. The combination beat each of the four alternatives on every changing sequence.]
#topic[Median microseconds per routed round]
#tbl((1.58fr,1fr,1fr,1fr,1fr,1fr),
  [Sequence],[Packed],[Direct],[Gate],[Up],[Both],
  [Short, single],[202.000],[218.624],[176.172],[176.351],[#strong[151.150]],
  [Dense, single],[203.086],[219.905],[178.898],[178.861],[#strong[154.135]],
  [Short, pair],[349.306],[387.727],[314.530],[301.763],[#strong[250.124]],
  [Dense, pair],[353.957],[392.146],[309.104],[306.127],[#strong[254.135]])
#caption[Each cell is the median of ten passes over changing inputs. A pair counts as one round. Gate and Up replace one packed operation. Direct uses the original matrices. Both three-page windows are synthetic.]
#topic[The extra saving from up]
#text(size:11.6pt)[Let $P$, $G$, $U$ and $B$ denote time in a single pass for packed, gate, up and both, in microseconds per round. Positive $I$ means that adding up saved more time after the gate change.]
#boxeq[$ underbrace(G - B, "after gate") - underbrace((P - U), "alone") = I $]
#text(size:11.5pt)[On dense pairs the interaction was positive in all ten passes. The median was 7.976 µs per round, with a range of 5.457 to 10.528 µs. On the other three changing sequences the contrast crossed zero. The additional gain held up across all four, while the size of the interaction varied.]
#note([WHEN THE RESULT COUNTS],[Each win required ten favorable passes and a median paired saving larger than either schedule’s full range. Short singles came closest for Both against Gate, with 24.637 µs saved against a 20.892 µs range. Up alone and Gate alone could not be ranked reliably.])
#text(size:11.2pt,fill:slate)[The combined schedule cut 24.1–28.4% from packed time. Direct still used about 420 MiB less memory. The timings exclude setup, routing, the shared branch and the rest of generation. No result here establishes an end-to-end OCR gain.]
#v(4pt)
#text(size:11.2pt)[*Next test.* Keep both projections. Replace down using its own 896 inputs per expert. Reject the new schedule if any stage changes by one bit.]
#v(5pt)
#text(size:10.3pt)[#linkto("docs/research/WP-0109/findings.md")[Full evidence and trade-offs] #h(1fr) #linkto("docs/coordination/WP-0109/plan.md")[Frozen protocol and mathematics]]
