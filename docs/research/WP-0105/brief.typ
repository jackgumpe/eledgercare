#set document(title:"Can the GPU schedule the model’s experts?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0105] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[GPU SCHEDULING     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/1967171486f4d82b7c8c3296b6cd5dcee1114a7c/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let figure(v, label, color:pine) = block(width:100%,inset:(x:10pt,y:10pt), fill:if color==pine {mint} else {fog}, {
  set par(spacing:7pt,leading:0.4em)
  text(size:21pt,fill:color,weight:"bold",v)
  parbreak()
  text(size:10.4pt,fill:ink,label)
})
#section[Can the GPU schedule the experts?][Yes, at the first routed layer. A CUDA graph selected changing expert weights while preserving every checked value. A second design routed correctly on tagged inputs but changed real calculations.]

#grid(columns:(1fr,1fr,1fr),gutter:8pt,
  figure[3,469][Real decoder rows, including discarded guesses],
  figure[0][Changed BF16 values with the gather design],
  figure([2.53–2.97×],[Speedup on six timed layer segments],color:ink)
)
#topic[What moved onto the device]
For each row the model selects six of 64 experts. Native code copies counts to the CPU, which decides which expert functions to call. Both new designs put the six ordered slots of each row on the GPU. The host still launches the graph and checks a validity flag.

#boxeq[$q = 6r + j quad quad r = floor(q/6) quad quad j = q mod 6$]
#caption[Row $r$ is 0 or 1 and slot $j$ runs from 0 to 5. Each slot has its own result. Even when two rows use the same expert, they must keep their distinct inputs and outputs.]

*Gather* copies the selected weights on device and applies the original one-row linear operations. *Grid* reads the weights directly in custom Triton kernels. Both passed all 16 tagged routing cases and rejected six invalid inputs each.

#topic[How many rounds changed?]
#tbl((1.35fr,0.8fr,0.88fr,1.18fr,1.1fr),
  [Input],[Rounds],[Gather],[Grid · any],[Grid · final],
  [Short],[173],[0],[158],[25],
  [Dense],[1,897],[0],[1,793],[426],
  [Forced routes],[16],[0],[16],[5])
#caption[Each round contains one or two rows. Seven stages were checked against the singleton reference, including the weighted reduction and shared expert addition. The two real windows supplied 110,119,936 BF16 values. The forced cases added 952,320.]
#note([WHY THE GRID WAS EXCLUDED],[The first difference was one BF16 step in a single row’s gate projection. The grid changed the final layer output in 451 of 2,070 real rounds. A different summation order is plausible. The precise cause remains open.],warn:true)
*Across 1,413 pairs,* each design produced the same stage values when a pair ran together or in two separate calls. Pairing alone cannot explain the grid’s errors.
#pagebreak()
#section[The gain starts with a single row][Gather beat native dispatch on every timed case. Running a pair together still has to beat running the improved single row twice.]
#let row(name,n,g,ns,gs,rate) = block(width:100%,above:5pt,below:8pt, {
  grid(columns:(103pt,1fr,58pt),gutter:7pt,
    align(horizon,text(size:11.3pt,weight:"bold",name)),
    stack(dir:ttb,spacing:2pt,
      rect(width:n*0.217pt,height:15pt,inset:(left:5pt,y:0pt),fill:ink,align(horizon,text(size:10.3pt,fill:white,weight:"bold",ns))),
      rect(width:g*0.217pt,height:15pt,inset:(left:5pt,y:0pt),fill:pine,align(horizon,text(size:10.3pt,fill:white,weight:"bold",gs)))),
    align(right+horizon,text(size:13pt,weight:"bold",fill:pine,rate)))
})
#mark[ROUTED COMPUTATION   /   MEDIAN µs PER CALL][RATIO]
#v(2pt)
#text(fill:ink,size:10.9pt,weight:"bold")[■  Native CPU dispatch] #h(18pt) #text(fill:pine,size:10.9pt,weight:"bold")[■  GPU gather and replay]
#row([Short · single],703,236,[702.6],[236.5],[2.97×])
#row([Dense · single],691,234,[691.4],[234.4],[2.95×])
#row([Short · miss],1417,553,[1,416.7],[553.3],[2.56×])
#row([Short · hit],1331,514,[1,330.9],[514.5],[2.59×])
#row([Dense · miss],1351,535,[1,351.3],[534.8],[2.53×])
#row([Dense · hit],1397,523,[1,397.1],[523.0],[2.67×])
#caption[All bars start at zero. A hit keeps the second row and a miss discards it. Each case used eight matched blocks of 16 calls with changing order. Gather won all eight blocks in each case. Median paired savings exceeded the larger observed range.]
#topic[Would sharing experts help?]
Of 15,389 observed pairs across eleven layers, *62.58% shared no expert*. All four timed natural pairs were disjoint. The 12-slot replay showed no clear advantage over two 6-slot replays on those four. Only a constructed pair sharing all six experts cleared the threshold for a pairing gain.

#caption[On the dense miss, two calls took 524.2 µs and one pair took 534.8 µs. When all six experts were forced to match, two calls took 515.3 µs and the pair took 429.6 µs.]

#note([NEXT TEST   /   ONE ROUTED LAYER],[Install the six-slot graph in the serial decoder at layer 1. Check complete outputs and time both windows with setup and teardown. A full bank costs 420 MiB per layer, so measure memory before expanding.])
#caption[One RTX 5070 Ti, native Linux, two synthetic three-page windows. Timing starts with gate outputs available and ends with the routed output. It excludes the rest of generation. No whole-page speedup has been measured.]
#paperline()
#v(3pt)
#tag[REPRODUCE] #h(9pt) #text(size:10.4pt)[#linkto("docs/coordination/WP-0105/plan.md")[Test design]   ·   #linkto("docs/research/WP-0105/findings.md")[Full findings]   ·   #linkto("docs/research/WP-0105/evidence/trial-7.json")[Raw clocks]   ·   #linkto("docs/research/WP-0105/recount.py")[Offline checks]]
