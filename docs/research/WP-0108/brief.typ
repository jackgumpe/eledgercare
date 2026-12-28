#set document(title:"One native-order Triton gate",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0108] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[KERNEL DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/938b6ee18a3f0c80665eec5a167c8640c50bbd3f/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#section[Can Triton reproduce the native gate?][A custom gate matched all 18,649,344 gate words from two synthetic three-page windows. The old grid disagreed on 1,655. The replacement also reduced time in all four changing-input comparisons.]
#topic[How one output is built]
#text(size:11.8pt)[One 32-thread warp reads the packed weights for one expert and one output. Each lane multiplies and adds 40 terms in order. Every product and sum rounds to FP32. Lane zero writes the final BF16 word.]
#block(fill:fog,width:100%,inset:11pt,above:10pt,below:7pt,{
  grid(columns:(106pt,1fr),gutter:5pt,align:horizon,
    tag([INPUT COLUMNS]),grid(columns:(1fr,1fr,1fr,27pt,1fr),gutter:4pt,
      ..([Term 1],[Term 2],[Term 3],[…],[Term 40]).map(t=>align(center,plain(t)))))
  for (i, row) in ((0, (0,32,64,1248)),(1,(1,33,65,1249)),(31,(31,63,95,1279))){
    v(4pt)
    let cell(t)=block(width:100%,inset:4pt,fill:if i==0{pine}else{white},align(center,text(size:10.2pt,font:mono,fill:if i==0{white}else{ink},str(t))))
    grid(columns:(106pt,1fr),gutter:5pt,align:horizon,tag([LANE #i],color:slate),
      grid(columns:(1fr,1fr,1fr,27pt,1fr),gutter:4pt,align:horizon,cell(row.at(0)),cell(row.at(1)),cell(row.at(2)),align(center)[…],cell(row.at(3))))
  }
  v(7pt)
  grid(columns:(106pt,1fr),gutter:5pt,align:horizon,tag([MERGE DISTANCE]),grid(columns:(1fr,1fr,1fr,1fr,1fr),gutter:5pt,
    ..(16,8,4,2,1).map(d=>block(width:100%,inset:4pt,fill:ink,align(center,text(fill:white,size:11pt,weight:"bold",str(d)))))))
})
#caption[Three of 32 lanes shown. At each merge the lower half adds the corresponding upper half. The compiled PTX was checked for 40 products, 39 within-lane additions, five shuffle additions and one rounded store.]
#topic[Where the old result changed]
#text(size:11.7pt)[Put $+2^26$, $−2^26$ and $+1$ at columns 0, 32 and 33. The first two terms cancel in lane zero. Lane one retains the unit. The old grid added the last two terms first, rounding the unit away.]
#boxeq[$ (2^26 plus.circle (−2^26)) plus.circle 1 = 1 quad "versus" quad 2^26 plus.circle ((−2^26) plus.circle 1) = 0 $]
#caption[Each circled plus is a rounded FP32 addition. At the original failure on expert 4, slot 2, output 71, native and the new gate gave 0xbd31. The earlier grid gave 0xbd30.]
#tbl((1.22fr,1.58fr,1fr),[Test],[Coverage],[Result],
  [Fresh triples],[4,096 × 3 placements],[All matched],
  [Address and store],[296,948,736 output words],[Zero errors],
  [Previous failures],[128 natural and 11 forced],[139 corrected])
#note([SEVEN-STAGE AUDIT],[The new gate matched all seven stage boundaries on 2,070 natural and 16 forced rounds. All 18 invalid route replays were rejected. The experiment covered only the first routed layer. The decoder never consumed the custom output.])
#pagebreak()
#section[What changed on the clock?][In this isolated layer, the new gate cut median time by 11.3–12.6% against packed and 17.8–21.5% against direct on the same inputs.]
#topic[Median microseconds per routed round]
#tbl((1.7fr,0.9fr,1fr,1fr,1fr),
 [Changing inputs],[Rounds],[Packed],[Direct],[New gate],
 [Short · single],[100],[218.776],[235.350],[*193.574*],
[Dense · single],[571],[213.241],[237.384],[*186.270*],
[Short · pair],[73],[371.171],[407.467],[*329.171*],
[Dense · pair],[1,326],[374.460],[413.470],[*329.088*])
#caption[Twelve passes balanced the order on one RTX 5070 Ti. Packed uses three copy launches and direct uses 24. The new gate reads its matrix in place. Up and down still use packed transfers.]
#text(size:11.7pt)[When both rows were already scheduled, the gate handled a dense pair in 329.088 µs. Running those two rows separately took 408.313 µs. This comparison counts all work on discarded guesses.]
#topic[How convincing is the difference?]
#text(size:11.8pt)[A win requires 12 favorable passes and a median paired saving above the larger timing range. Values show microseconds per round against packed. The same rule applies to direct.]
#tbl((1.5fr,0.9fr,0.85fr,1.06fr,1fr),
  [Workload],[Saving],[Range],[vs packed],[vs direct],
  [Short · single],[25.122],[21.028],[Win],[Win],
[Dense · single],[25.706],[12.028],[Win],[Win],
[Short · pair],[47.072],[39.202],[Win],[Win],
[Dense · pair],[45.649],[17.059],[Win],[Win])
#caption[The gate won 12 of 12 passes against both controls in every changing population. In a separate test that repeated one identical round 32 times, none of the gate versus packed comparisons cleared the rule.]
#topic[What happened to memory?]
#text(size:11.6pt)[The gate avoids staging 13.125 MiB per input row. The other projections still need buffers. Peak extra Torch allocation was 478.441 MiB for gate, 478.444 MiB for packed and 58.444 MiB for direct.]
#v(3pt)
#caption[Memory was measured separately. Timing kept the reference bank resident in all three arms. The isolated direct profile used the original weights alone. Non-Torch driver allocations are outside these figures.]
#note([NEXT TEST],[The up projection has the same shape. Test up alone, then gate and up together. Use gate alone as the speed control. Keep down unchanged.])
#tag[READ MORE] #h(9pt) #text(size:10.8pt)[#linkto("docs/research/WP-0108/findings.md")[Full report]   ·   #linkto("docs/coordination/WP-0108/plan.md")[Equations]   ·   #linkto("docs/coordination/WP-0108/summary.json")[Results]   ·   #linkto("docs/research/WP-0108/recount108.py")[Reproduce]]
