#set document(title:"Completing the three expert projections",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0110] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[KERNEL DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/b8a6d4ce434774f74ee3a0e33f4af30f73469cd1/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")


#section[The last expert projection][Adding custom down cut another 18.5–23.6% from the time for one routed layer. All three projections together used 40.1–45.4% less time than the packed native control.]

#topic[Six experts need six different inputs]
#text(size:11.6pt)[Each expert applies its own gate and up matrices to the same 1,280 input values. After activation and multiplication, each slot has its own 896 values. Down projects that vector back to 1,280 outputs before routing combines the experts.]
#block(width:100%, fill:fog, inset:10pt, above:10pt,below:8pt,{
  let cell(t,c) = block(fill:c,width:100%,radius:2pt,inset:(x:4pt,y:7pt),
    align(center,text(fill:white,weight:"bold",size:11.5pt,t)))
  grid(columns:(1.15fr,18pt,1.2fr,18pt,1.23fr,18pt,1.14fr),align:horizon,
    cell([Input #linebreak() 1,280],ink),align(center)[$arrow.r$],
    stack(dir:ttb,spacing:5pt,cell([Gate #sym.arrow.r SiLU],blue),cell([Up],pine)),
    align(center)[$arrow.r$],cell([Multiply #linebreak() 896],plum),align(center)[$arrow.r$],
    cell([Custom down #linebreak() 1,280],pine))
})

#caption[Each down output uses a specific slot’s product, even if two rows selected the same expert. Swapping one such input in a deliberate CPU fault test changed every output of that slot on two passes.]
#text(size:11.7pt)[For one output, let $t_i$ be the product of input $i$ and its weight. Each of 32 lanes starts with one product, then adds 27 more in order. The operator $plus.circle$ rounds each addition to FP32. Lane $ell$ ranges from 0 to 31.]
#boxeq[$ a_(ell,0) = t_ell, quad a_(ell,h) = a_(ell,h-1) plus.circle t_(ell+32h), quad h=1,…,27. $]
#text(size:11.3pt)[Five merges at distances 16, 8, 4, 2 and 1 combine the 32 sums before one BF16 rounding. Rounding in a different order can change the answer.]
#topic[What did the old grid get wrong?]
#tbl((1.15fr,1.38fr,1.1fr,1.1fr,1.04fr),
  [Projection],[Words tested],[Old grid],[All three],[Revisited],
  [Gate],[18,649,344],[1,655],[0],[139],
  [Up],[18,649,344],[1,801],[0],[136],
  [Down],[26,641,920],[2,987],[0],[141])
#caption[Old grid and All three count mismatches against native arithmetic over 2,070 natural rounds. Old down errors use native products so earlier errors cannot propagate. Revisited coordinates also include forced cases.]
#note([CHECKING THE ENTIRE EXPERT],[All 17,495 replays matched native values at all seven stages. Every one of the 416 earlier errors we revisited matched in two schedules, including 141 down coordinates.])
#text(size:11.4pt,fill:slate)[*One example.* In the first forced single row, expert 0 in slot 4 produced the BF16 word `0x380d` at output 861. The old grid produced `0x380c`. Both tests of the new down kernel recovered the native word.]
#pagebreak()

#section[Where the gain held up][Dense pairs showed the largest relative gain. Median time fell from 364.836 µs with packed weights to 260.801 µs with gate and up, then to 199.260 µs with all three.]
#topic[Median microseconds per routed round]
#tbl((1.55fr,1fr,1fr,1fr,1fr,1fr),
  [Population],[Packed],[Direct],[Both],[Down],[All],
  [Short, single],[210.934],[225.993],[154.577],[179.818],[#strong[125.778]],
  [Dense, single],[211.988],[227.874],[155.828],[180.912],[#strong[127.044]],
  [Short, pair],[362.467],[402.632],[259.650],[310.071],[#strong[199.265]],
  [Dense, pair],[364.836],[404.365],[260.801],[312.190],[#strong[199.260]])
#caption[Each cell covers ten passes. Packed uses a second weight bank and Direct uses the original tensors. Both changes gate and up. Down changes only the final projection. All changes all three. A pair counts as one round.]
#text(size:11.7pt)[Every changing sequence passed the same rule. All beat Both in all ten passes and the median paired saving exceeded the larger timing range. For dense pairs that was 61.181 µs saved against a range of 1.845 µs.]
#topic[The last copy made a difference to memory]
#text(size:11.6pt)[Each row selects six expert matrices. For $R$ rows, the staging volume avoided per custom projection is]
#boxeq[$ 6R times 896 times 1 thin 280 times 2 " bytes" = 13.125R " MiB". $]
#text(size:11.6pt)[Gate and up left one native staging buffer in use. Replacing down as well cut peak allocation above the loaded model from 478.438 to 420.229 MiB for the two graph widths. Direct needed only 58.444 MiB.]
#note([THE NEXT QUESTION],[Can all 11 routed layers run together? Eleven duplicate banks alone would take 4.51 GiB. Check each layer against native outputs and measure the peak before testing the same 48-page document against stock.],warn:true)
#text(size:11.1pt,fill:slate)[One RTX 5070 Ti, two synthetic three-page windows and the first routed layer. These clocks exclude setup, router selection, the shared branch and the rest of generation. Document speed remains open.]
#v(6pt)
#text(size:10.3pt)[#linkto("docs/research/WP-0110/findings.md")[Full evidence and trade-offs] #h(1fr) #linkto("docs/coordination/WP-0110/plan.md")[Frozen protocol and mathematics]]
