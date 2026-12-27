#set document(title:"Can the decoder undo a guessed page change?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0100] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    27 DEC 2026] #h(1fr) #tag(color:slate)[LIVE DIAGNOSTIC     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/935fc9720006195bfca5187288dc1856ed82798a/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#mark[01   /   EXPERIMENT][UNLIMITED OCR 2    ·    LINUX    ·    RTX 5070 Ti]
#section[Can the decoder undo a page change?][All seven tests passed. A wrong guess moved the tentative state to the next page. After rejection, the page, output and every sampled layer state matched the serial decoder.]

#block(fill:deep,width:100%,inset:14pt,{
  set text(fill:white)
  grid(columns:(1fr,1fr,1fr),gutter:10pt,
     [#tag(color:aqua)[PAIRED CASES PASSED] #linebreak() #text(size:21pt,weight:"bold")[7 of 7]],
     [#tag(color:aqua)[SERIAL CONTROLS] #linebreak() #text(size:21pt,weight:"bold")[2 of 2]],
     [#tag(color:peach)[TEST MATERIAL] #linebreak() #text(size:21pt,weight:"bold")[3 pages]])
  v(5pt)
  text(size:11pt)[After stock warm-up. Every request used the same synthetic pages 25–27.]
})
#topic[The same cache length can point at different pages]
#plain[One draft at the block boundary. Coordinates give response page and within-page offset.]
#block(width:100%,height:124pt,above:10pt,below:2pt,{
  blockbar(0pt,30pt,118pt,60pt,ink,[After input 69 \
    896 positions \
    page 1 · offset 342],sz:10.8pt)
  txt(121pt,10pt,text(fill:rust,size:16pt)[↗])
  txt(121pt,87pt,text(fill:pine,size:16pt)[↘])
  blockbar(142pt,0pt,166pt,51pt,apricot,[Guessed PAGE \
    897 positions \
    page 2 · offset 274],fg:rust,sz:10.8pt)
  blockbar(142pt,69pt,166pt,51pt,mint,[Verified ID 201 \
    897 positions \
    page 1 · offset 343],fg:pine,sz:10.8pt)
  txt(316pt,12pt,text(fill:rust,size:16pt)[×])
  txt(316pt,82pt,text(fill:pine,size:16pt)[→])
  blockbar(339pt,0pt,165pt,51pt,white,[Discard this branch \
    Keep the first 896 positions.],fg:rust,sz:10.8pt)
  blockbar(339pt,69pt,165pt,51pt,deep,[Real PAGE \
    898 positions \
    page 2 · offset 274],sz:10.8pt)
})
#caption[The wrong and correct branches both contain 897 positions. The wrong branch selects image blocks 8–17. The correct branch still selects 0–8. The true page marker follows one step later.]


#topic[What counted as a match?]
The two branches differed in *all 12 layers* on key/value history, router keys, page coordinates and summary tables. After rejection, all recorded retained fields agreed with serial decoding. The other tests put a page marker in either position, changed the routing width, enabled stopping on page three, and stopped on either row.

Each request emitted the same 210 IDs and stopped once. We compared scores before and after the guards at *every decision* and recorded ten checkpoints inside each layer. The internal comparison covers these checkpoints only.

#note(warn:true)[THE FIRST CONTROL FAILED][The first worker skipped the usual initial request. Six box coordinates differed by one unit each, although all nine text blocks matched. We stopped before any paired work. A new worker reproduced the reference after the usual warm-up and fixtures. The two workers already differed in their initial score digests, before any cached decoding. The cause remains open.]

#pagebreak()

#mark[02   /   DECISION RULE][ONE SUPPLIED GUESS PER TRIAL]
#section[When is a second row usable?][Two positions can share some work before the next ID is known. Only the model’s own decision can make the second position valid.]

Let $C$ contain the cache and page state. Let $u$ be the last emitted ID, still waiting to enter the model. For one input, $F$ returns a hidden row and its resulting state. The native output head and guards, together called $G$, choose the next ID from that row and the emitted prefix $x$.
#boxeq[
  $ (h_1,C_1) = F(C,u) quad (h_2,C_2) = F(C_1,d) quad a = G(x,h_1) $
]
Here $d$ is a supplied guess. If $a=d$ and generation can continue, substituting $a$ for $d$ gives the serial second input. Then $C_2$ can be used, and $G$ sees the extended prefix. If $a$ differs, keep $C_1$ and consume the real $a$ next. If $a$ ends generation, stop at $C_1$.

#topic[Why the test cannot establish a speedup]
The two rows share embedding, normalization and residual arithmetic. Each attention and expert call still processes one row. The model also projects and selects one vocabulary row at a time. A discarded guess spends another row of attention and expert work.

#tbl((1fr, 1.15fr, 1.1fr),
 [One request], [Cached inputs per layer], [Visits over 12 layers],
 [Serial or hit], [210], [2,520],
 [Rejected guess], [211], [2,532],
 [Stop on first row], [211], [2,532])
#caption[Each count excludes the 827-position prompt. A layer visit is one cached attention position. A visit count cannot tell us how long an operation took.]
#topic[How much work changed?]
For the nine requests after warm-up, the five useful guesses replaced five separate trips through the model body. The two discarded rows added 24 layer visits. All 1,899 vocabulary decisions still ran. Because we supplied the guesses, the five hits tell us nothing about prediction accuracy.

#note[THE NEXT TEST][Find an earlier match for the last two to eight emitted IDs. Try copying its next ID, then compare a rule that requires two known followers before it guesses. Count misses, abstentions and cleanup. Check recovery throughout an entire window.]
#v(3pt)
#plain[#linkto("docs/research/WP-0100/primed/findings.md")[Results and evidence] #h(12pt) #linkto("docs/research/WP-0100/findings.md")[Initial mismatch] #h(12pt) #linkto("docs/coordination/WP-0100/plan.md")[Protocol] #h(1fr) WP-0100 · December 2026]
