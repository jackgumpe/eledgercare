#set document(title:"Eleven routed layers on a 48-page register",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0111] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[DOCUMENT TEST     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/49ee6ac32205ae1269a1d784d264d49c96736121/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")


#mark[01   /   THE 48-PAGE TEST][RTX 5070 Ti   ·   ONE LOADED MODEL]
#section[Eleven layers save another 56 seconds][The new engine read 48 pages in *3 minutes 52 seconds* on average. That cut elapsed time by 19.5% against our previous engine and 28.7% against stock. All six reads returned the same 6,105 tokens in the same order.]

#block(width:100%,height:104pt,above:3pt,below:5pt)[
  #for (i,name,t,c) in ((0,"Stock",325.068,slate),(1,"Router",287.835,blue),(2,"Eleven",231.715,pine)) {
    let y = i * 34pt
    txt(0pt, y + 5pt, text(weight:"bold",name))
    blockbar(59pt, y, 380pt, 24pt, fog, [])
    blockbar(59pt, y, (380pt*t/325.068), 24pt, c, [])
    txt(448pt, y+5pt, text(size:11.6pt,weight:"bold",fill:c,str(calc.round(t,digits:1))+" s"))
  }
]
#caption[Mean elapsed time, including graph setup, checks between windows, cleanup and joining the pages. Initial model loading, warm-up and qualification preceded the document clock.]

#tbl((1fr, 0.9fr, 0.9fr, 1.06fr, 1.02fr),
 [Engine],[Pass 1 (s)],[Pass 2 (s)],[Seconds/page],[Pages/min],
 [Stock],[329.06],[321.08],[6.77],[8.86],
 [Router],[281.52],[294.15],[6.00],[10.01],
 [*Eleven*],[*230.92*],[*232.51*],[*4.83*],[*12.43*])
#caption[*Stock* runs Unlimited OCR 2. *Router* adds block reuse, ordered Entmax and persistent attention router graphs. *Eleven* also uses custom Triton projections for the experts in all eleven routed layers.]

#topic[Did the advantage hold in reverse order?]
The first block ran Stock, Router, Eleven. The second reversed the order. Eleven saved 50.60 and 61.64 seconds against Router. The mean saving exceeded the larger change between repeats, 12.64 seconds. All 16 three-page groups also passed this check.
#topic[How much faster than stock?]
Across 48 pages, the mean saving rose to 93.35 seconds against the original model. A speed ratio compares throughput. The time reduction uses stock seconds as the denominator.
#boxeq[$ "Speed ratio" = 325.068/231.715 = 1.403 times quad "Time saved" = 1 - 231.715/325.068 = 28.72% $]
#note[HOW TO READ THE AVERAGE][Each engine made two passes over the same synthetic register. That supports a decision on this workload. It cannot predict how long every page or a different document will take.]

#pagebreak()
#mark[02   /   WHAT CHANGED][OUTPUT   ·   MEMORY   ·   LIMITS]
#section[Where did the 56 seconds go?][Pages 4–6 held 47.1% of the tokens. The dense group saved 24.3 seconds against Router. The other 45 pages together saved even more.]

#tbl((1.46fr,0.88fr,0.88fr,0.88fr,1.06fr),
 [Group],[Stock],[Router],[Eleven],[Saved#sym.ast.basic],
 [Pages 4–6],[149.65 s],[129.74 s],[105.42 s],[24.31 s],
 [Other 45 pages],[174.27 s],[156.87 s],[124.98 s],[31.89 s])
#caption[#sym.ast.basic Savings compare Eleven with Router. These are sums of mean window times. The full clock adds 1.31 seconds for Eleven. Its per-page averages within groups are 35.14 and 2.78 seconds, respectively.]

#topic[What stayed identical?]
Each generated step selects six experts per routed layer. Two custom kernels compute the gate, up and down projections with a fixed order of floating-point operations. The weights, activation, shared branch and sequential generation stay unchanged.

Before the full reads, the team replayed each layer’s own recorded inputs, including proposed rows that the decoder later discarded. Seven stages matched, including the weighted result and the final addition.
#boxeq[$ 11 " layers" times "6,325 rows" times "31,744 words" = "2,208,588,800 checks" $]
#caption[Zero BF16 differences, including repeated rows. All 66 invalid routes were rejected. In generation, each Eleven pass used 67,155 routed calls. The 96 three-page outputs and six joined files matched stock byte for byte.]

#note(warn:true)[THE COST IS GPU MEMORY][The packed weights occupy 4,620 MiB alongside the originals. Peak allocator reservation rose from 7,178 to 11,824 MiB, leaving *464 MiB* under the cap. Both passes released every extra byte of live allocation.]
#topic[Next test]
Use a fresh, longer synthetic register with repeated dense groups. Retain three-page windows so we can isolate repeated use before increasing context length.
#v(4pt)
#caption[#linkto("docs/research/WP-0111/findings.md")[Full results and raw evidence]  ·  #linkto("docs/coordination/WP-0111/plan.md")[Methods and mathematics]  ·  Research use only]
