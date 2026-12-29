#set document(title:"What could come after Eleven?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0112] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    29 DEC 2026] #h(1fr) #tag(color:slate)[ARCHITECTURE     #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/6ca3c01d7d50405d3406e67fad326ce52c8fa16d/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#mark[01    /    THE EXACT DECODER][DISCUSSION    ·    29 DEC 2026]
#section[Who gets the second row?][A second row could advance another real window or check a predicted token. Even perfect guesses can make the document finish later.]
#let portrait(a, b, title, subtitle, warn:false) = block(width:100%,inset:11pt, fill:fog, radius:3pt)[
  #tag(title,color:if warn {rust} else {pine})
  #v(2pt)
  #let lane(lab, n, tint) = grid(columns:(56pt,1fr),align:horizon,
    text(size:10pt,fill:slate,lab),
    grid(columns: (1fr,)*8, gutter:2pt, ..range(8).map(i => rect(width:100%,height:11pt, radius:1pt,stroke:none,fill:if i < n {tint} else {white}))))
  #lane([Real pairs],a,ink)
  #v(-4pt)
  #lane([Two hits],b,if warn {rust} else {pine})
  #v(2pt)
  #plain(subtitle)
]
#grid(columns:(1fr,1fr),gutter:10pt,
  portrait(8,6,[8 AND 3 DECISIONS],[Eight rounds become six. Both hits shorten a long tail.]),
  portrait(5,7,[5 AND 5 DECISIONS],[Five rounds become seven. The other window loses two turns.],warn:true))
#caption[One square is one round. Equal costs, no setup or recovery. These are constructed examples.]
Suppose two independent windows require $A$ and $B$ decisions. If $m$ rounds are devoted to predicting in the first, with $h$ hits advancing it an extra step, it has $A-m-h$ ordinary steps left. Both windows can advance together until the shorter one stops.
#boxeq[$ R_"real" = max(A, B) quad quad R_"guess" = m + max(A-m-h, B) $]
#topic[What the 48-page archive told us]
On the saved output, pairing adjacent three-page windows would use 1,716 paired rounds and 2,673 single rounds. Of eight window pairs, just one triggered the proposed prediction rule. Its longest matching suffix had three different followers. The rule abstained. The decoder author withdrew this trigger.
#note[OPUS CHALLENGED THE PAIRING RULE][Fixed pairs need 4,389 rounds either way. Refill a free slot immediately in document order and the count falls to *3,131 rounds*. Only 157 rounds run with a single window. This omits prefill stalls, output buffering and recovery.]
#topic[The size of the opportunity is still open]
Only the routed expert calls would share a launch. If an earlier isolated layer’s gap of 79.36 microseconds transferred to every pair and every layer, fixed pairs would save 1.50 seconds before overhead. Eleven’s two passes differed by 1.60 seconds. Neither this comparison nor the round count predicts a speedup.
#caption[#linkto("docs/research/WP-0112/decoding.md")[Decoder proposal]   /   #linkto("docs/research/WP-0112/check.py")[Replay arithmetic]   /   Baseline from #linkto("docs/research/WP-0111/findings.md")[Eleven], 231.715 s per loaded 48-page register, two passes on one RTX 5070 Ti. No new timings.]
#pagebreak()
#mark[02    /    MEMORY AND SCHEDULING][WHAT COULD MAKE PAIRING WORK?]
#section[Share the launch or the weights?][One launch could serve two real rows even if their experts differ. We asked how often they could use the very same weights.]
#tbl((2.1fr,1fr,0.77fr),[Two saved route histories],[Second uses],[Share],
[Pair from the start],[3,421],[1.68%],
[Best pairing in order with perfect foresight],[10,543],[5.17%],
[Allow crossings and reuse of partners],[10,996],[5.40%])
#caption[The denominator is 203,808 expert uses across two qualification histories. These percentages cannot predict seconds saved.]
For each token pair, count common experts in the same layer. Find the largest sum by considering three choices at each step. Skip the last token on either side or pair the two. Any other way of using both last tokens crosses the order.

*Neon challenged the denominator.* One window has 210 steps and the other 2,878. Even identical routes cap sharing at 6.80% of all uses. Of the short window’s slots, 24.68% match in lockstep and 76.07% under ordered hindsight. Unequal lengths hide overlap.
#topic[How the proposals interact]
*Make room.* Eleven kept 4,620 MiB of duplicate expert weights. Its allocator had 464 MiB left under the study limit. A fresh load could store each weight once and give the ordinary code a view of it. The more elaborate page-sharing design needs individually mappable backing. Alignment alone proves too little.

*Move validation earlier.* Copy the original six signed expert IDs per row to the CPU while safe GPU work proceeds. In the scheduling example, issuing one shared group early moves the valid join from 22 to 19 ticks. Issuing all three gains nothing further and nearly doubles the failure drain from 10 to 19 ticks.

*Keep each row independent.* Two real windows may both choose the same six distinct experts. A joint uniqueness check would reject them. A check after clamping would hide an invalid ID of 64 by changing it to 63.
#note[THE FIRST OBJECTION IS MEMORY][If two complete contexts cannot coexist, there is no paired launch to price. Test a single weight owner against the same serial engine before crediting a scheduling change. Charge cleanup and recovery on both rows.]
#caption[#linkto("docs/research/WP-0112/storage.md")[Storage]    /    #linkto("docs/research/WP-0112/overlap.md")[CPU and GPU overlap]    /    #linkto("docs/research/WP-0112/README.md")[Full argument and source links]]
#pagebreak()
#mark[03    /    A DIFFERENT PAGE READER][EXPLORATORY    ·    NEW QUALITY TEST]
#section[The route both scans missed][A page reader could ask whether every allowed route through the image gives the same label. Two agreeing scans can miss a dissenting path.]
#let scan(title, centers, value, col) = block(width:100%,fill:fog,inset:8pt,radius:3pt)[
  #align(center)[#tag(title,color:col,size:8pt)]
  #align(center,block(width:104pt,height:41pt,{
    let pos = i => ((i - calc.floor(i / 3)*3)*46pt + 6pt,calc.floor(i/3)*29pt + 6pt)
    for (i,j) in ((0,1),(0,3),(1,2),(1,4),(2,5),(3,4),(4,5)) {
      let live = centers.contains(i) and centers.contains(j)
      place(top+left,line(start:pos(i),end:pos(j),stroke:if live {2.7pt+col} else {0.8pt+hair}))
    }
    for i in range(6) {
      let (x,y) = pos(i)
      place(top+left,dx:x - 4pt,dy:y - 4pt,circle(radius:4pt, fill:if centers.contains(i){col}else{hair}))
    }
  }))
  #align(center)[#text(weight:"bold",fill:col)[#value]]
]
#grid(columns:(1fr,1fr,1fr),gutter:9pt,
 scan([RIGHT RIGHT DOWN],(0,1,2,5),[Margin +1],pine),
 scan([RIGHT DOWN RIGHT],(0,1,4,5),[Margin −1],rust),
 scan([DOWN RIGHT RIGHT],(0,3,4,5),[Margin +1],pine))
#caption[Start at zero. Each edge halves the value. Add 1 on the right drop, 2 on the lower left horizontal step and −2 on the middle drop. All other additions are zero. The terminal sign decides the vote.]
For fixed image features let each edge $e$ from patch $u$ to $v$ update the state by $h_v=a_e h_u+b_e$. The scalar $a_e$ is nonnegative. Let $w$ be the difference between the proposed class weights and a rival’s weights. Track the smallest projection reaching each patch.
#boxeq[$ L_0=w^top h_0 quad quad L_v=min_(e=(u,v)) (a_e L_u + w^top b_e) $]
Multiplication by a nonnegative scalar keeps scores in order. Each incoming edge therefore needs only the smallest previous score. If every rival loses even at the minimum after adding the bias difference, every allowed path agrees. Each feature must share that edge’s scalar. Numerical use would require conservative rounding bounds. Agreement can still be wrong.
#topic[What if there really are two oil filters?]
Fable showed why two identical texts cannot distinguish two real items from one read twice. Require one owner per connected ink component. That counts items only if each matches a real line. A ruled line joining two rows can make a merged reading pass.
An initial use could be to propose lines for the existing decoder to verify. A standalone reader would need a separate test of occurrence count, order and text accuracy, including every case where it declined to answer.
#note[BEFORE ANY NEW ARCHITECTURE TEST][Consider 192 synthetic pages in 64 three-page windows, with several dense stretches and genuine duplicates. Check exact outputs, long tails, memory and cleanup. This tests sustained processing at unchanged context length.]
#caption[Chair’s proposal from Jack’s liquid time-constant draft   /   #linkto("docs/research/WP-0112/README.md")[Proof and limits]   /   #linkto("docs/agent-reports/eld-fixture-fable/WP-0112/004_2026-12-29_research_eld-fixture-fable.md")[Fable’s example]]
