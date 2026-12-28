#set document(title:"Can reusing the position speed up predictive OCR?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0103] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[POSITION REUSE     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/cdbb5005403d3a1a4ec0eb48fc64913932865754/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let plots(head, low, high, dots, target, variation, med, labels) = block(width: 100%, height: 79pt, above: 3pt, below: 3pt, {
  let at(v) = 103pt + 382pt * ((v - low) / (high - low))
  txt(0pt, 18pt, tag(head))
  txt(0pt, 34pt, text(size: 11.6pt, weight: "bold")[#med])
  txt(0pt, 49pt, text(size: 10pt, fill: slate)[median saving])
  txt(103pt, 33pt, line(length:382pt,stroke:0.7pt+hair))
  for (p, title) in labels {
    txt(at(p), 29pt, line(end:(0pt,8pt),stroke:0.7pt+slate))
    txt(at(p)-17pt, 42pt, block(width:34pt,align(center, text(size: 10pt, fill:slate)[#title])))
  }
  txt(at(0), 20pt, line(end:(0pt,18pt),stroke:0.9pt+ink))
  txt(at(variation), 20pt, line(end:(0pt,21pt),stroke:0.9pt+slate))
  txt(at(variation), 52pt, line(end:(0pt,6pt),stroke:0.9pt+slate))
  txt(at(variation)-44pt, 60pt,block(width:88pt,align(center,tag([range #calc.round(variation,digits:3) s],color:slate,size:8pt))))
  txt(at(target), 13pt, line(end:(0pt,27pt),stroke:1.3pt+rust))
  txt(at(target)-45pt, 0pt,block(width:90pt,align(center,tag([goal #calc.round(target,digits:3) s],color:rust,size:8pt))))
  for (n,v) in dots.enumerate() {
    let offset = if calc.odd(n) {4pt} else {-4pt}
    txt(at(v)-4.1pt, 28.9pt+offset,circle(radius:4.1pt,fill:if v < 0 {rust} else {pine},stroke:0.55pt + white))
  }
})
#section[Serial still finished first][The predictor reused a position it had already checked. It beat the original predictor on all four dense runs, yet finished behind serial decoding in every comparison.]

#tag[01   /   COMPLETE REQUESTS]
#v(3pt)
For each guess, the original predictor reads the same position from the GPU 25 times to check its work. Reuse keeps the integer already checked by the caller. It removes 33,150 reads on the dense window and leaves the model’s arithmetic and every guess unchanged.

#tbl((1.18fr,0.98fr,1.04fr,1fr,1.04fr),
  [Window], [Serial], [Prediction], [With reuse], [Gap to serial],
  [Short], [9.725 s], [11.061 s], [11.038 s], [#text(fill: rust, weight: "bold")[+1.312 s]],
  [Dense], [127.606 s], [140.618 s], [138.520 s], [#text(fill: rust, weight: "bold")[+10.914 s]])
#caption[Mean of four matched runs per version, from rendering to synchronized cleanup. Differences use unrounded times. Both inputs are synthetic three-page windows on one RTX 5070 Ti.]

#topic[How much time did reuse save over prediction?]
Each dot compares the two predictors in one matched run. Right of zero means reuse was faster. The scales differ. We required four wins and a median saving above repeat variation and at least 25% of the earlier gap to serial. “Range” marks the largest spread between repeats of the same version in this comparison or the earlier control.

#v(5pt)
#plots([SHORT   ·   3/4], -0.5, 1.05, (-0.384916,0.085398,0.105681,0.288911), 0.211201, 0.891513, [+0.096 s], ((-0.5,[−0.5]),(0,[0]),(0.5,[0.5]),(1,[1 s])))
#plots([DENSE   ·   4/4], -0.15, 5.2, (0.650211,1.123484,2.210598,4.408977),3.277993,2.940157,[+1.667 s], ((0,[0]),(1,[1]),(2,[2]),(3,[3]),(4,[4]),(5,[5 s])))
#note([WHAT WE CAN CONCLUDE], [Neither window cleared both thresholds. On dense pages, reuse saved a median 1.19% against prediction and took 8.83% longer than serial. Only the dense loss to serial exceeded repeat variation. The short loss to serial remains unresolved.],warn:true)
#caption[All eight detailed audits and 24 timed requests matched the expected text, token sequence and stopping point. The two reuse audits checked 34,975 position values. Timed calls omitted those copies. Four repeats on two windows cannot establish performance on larger documents.]

#pagebreak()
#section[Can two rows share more work?][The dense predictor saved 981 decoder rounds. It still evaluated 345 extra rows per layer because of discarded guesses. That makes the work done inside each pair the next question.]

#tag[02   /   THE DENSE WINDOW]
#boxeq[$ underbrace(2 878 - 981, "rounds") = 1 897 quad quad underbrace(2 878 + 345, "rows per layer") = 3 223 $]
A hit keeps both rows. A miss discards the speculative row after paying to evaluate it. The model chooses six experts per row in 11 layers. The verifier calls the expert networks separately for each row. After attention, both inputs are ready to use together.

#topic[How much must a shared implementation save?]
Let $s$ be extra milliseconds saved per pair and $r$ milliseconds saved per physical row on both serial and predictive paths. Holding the guesses and all other costs fixed, subtract the savings from the mean dense gap.
#boxeq[$ "gap in ms" = 10 913.836 - 1 326 s - 345 r $]
Only the 345 extra rows help prediction catch serial when both paths benefit equally per row. With $r=0$, a tie takes *8.23 ms per pair* across 1,326 attempts. This is the required net saving including setup, dispatch and cleanup.

#topic[First measure how often two rows use the same experts]
#let rowlabel(y,name,arr) = {
  txt(0pt, y+5pt, tag(name))
  for (i,v) in arr.enumerate() {
    let common = v==7 or v==31
    blockbar(99pt+48pt*i, y, 42pt, 22pt, if common {pine} else {fog}, [#v],fg:if common {white} else {ink},sz:11pt)
  }
}
#block(width:100%,height:54pt,above:10pt,below:6pt,{
  rowlabel(0pt,[Current row],(2,7,15,21,31,48))
  rowlabel(27pt,[Draft row],(5,7,16,24,31,60))
  txt(399pt,3pt,tag([12 calls]))
  txt(399pt,17pt,text(size:11pt,fill:slate)[could become])
  txt(399pt,32pt,tag([10 calls]))
})
#caption[Illustrative IDs for six of 64 experts per row. Experts 7 and 31 could each process both inputs in one call. All twelve input evaluations remain. Actual overlap and speed are unknown.]
#note([RECOMMENDATION], [Test one routed layer with shared experts, disjoint experts and a rejected guess. Preserve ordered weights, output bytes and recovery. If overlap is rare, compare GPU-resident dispatch on both serial and predictive paths.])
#plain[#linkto("docs/research/WP-0103/findings.md")[Full study and raw timings] #h(10pt)·#h(10pt) #linkto("docs/coordination/WP-0103/plan.md")[Frozen protocol] #h(10pt)·#h(10pt) #linkto("docs/research/WP-0103/budget.py")[Reproduce the calculation]]
