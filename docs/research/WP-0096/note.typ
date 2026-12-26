#set document(title:"Joint CPU–GPU scheduling for Linux OCR · First capability test",author:"eLedgerCare Research",date:none)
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
  fill: white,
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[LINUX OCR    ·    WP-0096] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[JOINT SCHEDULING    /    26 DEC 2026] #h(1fr) #tag(color:slate)[RESEARCH NOTE     #counter(page).display("1")  /  3]])
#mark[DESIGN 10   /   FIRST CAPABILITY TEST][01    HOST WORK]
= A CPU task that can start earlier
#intro[The CPU can work out which tokens to suppress as soon as it knows the committed history. Applying that decision still requires the next set of scores from the GPU.]

In the current Linux decoder, the issuer submits the score operation and then searches for repeated 35-token sequences. The search uses only the last 1,024 committed tokens. We split the search from the score write and tested the handoff to a separate CPU process with saved token histories.

#block(width:100%,height:117pt,above:13pt,below:4pt,{
  let arrow(x,y) = txt(x,y,text(size:15pt,fill:slate)[→])
  txt(0pt,0pt,tag(color:slate)[PROPOSED DEPENDENCIES   /   NO TIME SCALE])
  bar(0pt,45pt,95pt,36pt,ink,[Committed ID],sz:11pt)
  arrow(98pt,52pt)
  bar(117pt,24pt,161pt,31pt,pine,[CPU finds banned tokens],sz:10.8pt)
  bar(117pt,70pt,161pt,31pt,ink,[GPU computes scores],sz:10.8pt)
  for x in (111pt,284pt) {
    place(top + left,dx:x,dy:39pt,line(end:(0pt,47pt),stroke:1pt+slate))
  }
  arrow(284pt,52pt)
  bar(303pt,45pt,81pt,36pt,rust,[Apply mask],sz:11pt)
  arrow(386pt,52pt)
  bar(403pt,45pt,100pt,36pt,ink,[Guard & choose],sz:11pt)
})
#caption[Each CPU reply carries a request number and prefix length. Only a matching reply can be joined. Device operations keep their original stream order. The offline test exercised the CPU branch and the matching check.]

#topic[What happened on the 48-page register]
The replay used sixteen saved three-page requests from the first measured router-replay document in WP-0092. Every call started with a new history. The test compared the suppression set before every choice, including one final stop decision per request.

#tbl((1.18fr,0.91fr,1fr,1.1fr),
  [Population],[Decisions],[Nonempty masks],[Set mismatches],
  [Saved document],[6,121],[0],[0],
  [Eight constructed cases],[3,398],[2,879],[0])
#caption[Comparison unit is the set of suppressed token IDs at one decision. Constructed histories exercise single and multiple IDs, duplicate handling, expiry at the window edge and reset.]

#note[WHY AN EMPTY RESULT MATTERS][The saved inputs required 2,575,090 candidate comparisons without a single suppression. An always-empty answer would have passed the document. The constructed cases would have exposed it 2,879 times. Equality of the mask plans leaves the live token outputs and performance untested.]
#pagebreak()

#mark[DESIGN 10   /   FIRST CAPABILITY TEST][02    SEALED GRAPHS]
= The scheduler changed its decision
#intro[The joint policy found the earliest legal finish on all 15 feasible graphs and correctly rejected four more. It saw the costs and dependencies. An independent investigator held back the answers.]

#tbl((1.34fr,0.7fr,0.7fr,0.88fr,0.88fr),
  [Rule],[Optimal],[Slower],[No plan],[Rejected],
  [Joint scheduling],[15],[0],[0],[4],
  [Downstream rank],[12],[1],[6],[0],
  [Fixed name order],[9],[2],[8],[0])
#caption[Each row covers all 19 graphs. “No plan” means the rule stopped without a schedule. Only the joint search made explicit infeasibility decisions. Four cases in each simpler rule’s no-plan count were infeasible.]

#topic[One decision that ranking missed]
An issuer can release the GPU first or release a CPU helper first. The helper dispatch takes 5 ticks, its work 8 ticks, and the GPU dispatch 2 ticks. The final join and output take 3 ticks together. Vary only GPU duration $g$. A tick is 0.5 ms of constructed time.
#boxeq[$ T_"GPU first" = 3 + max(2+g,15) quad T_"helper first" = 3 + max(7+g,13) $]
#tbl((1fr,1fr,1fr,1.05fr),
  [GPU duration],[GPU first],[Helper first],[Joint choice],
  [5 ticks],[18],[16],[Helper],
  [8 ticks],[18],[18],[Either works],
  [9 ticks],[18],[19],[GPU],
  [12 ticks],[18],[22],[GPU])
#caption[For 9 ticks, ranking picks the helper because its downstream path is longer. The GPU then starts at tick 7 and finishes at 16. Issuing the GPU first lets both branches finish by 15. This is the only strict loss among the ranking rule’s completed schedules.]

#note[PLACEMENT AND WAITING][A higher transfer delay reversed the best helper from J to H. In another case, starting a helper immediately would hold too much memory. Waiting until tick 8 let it reuse space. The two simpler rules found no plan there. These are results on tiny known-cost graphs. Live throughput remains open.]
#pagebreak()

#mark[DESIGN 10   /   FIRST CAPABILITY TEST][03    WHAT TO TEST NEXT]
= What would make the helper pay?
#intro[Starting the CPU scan earlier can help only if it finishes late enough to delay the next operation. The current issuer may already hide its work behind GPU execution.]

Measure milliseconds from the point that releases both branches. Let $i$ be the issuer’s time through score submission, $g$ the remaining GPU work through the scores, and $h$ the current CPU scan time. Let $d$ be helper start latency, $h'$ helper service time and $r$ extra exposed cost of the join. Assume unchanged issuer and GPU service.
#boxeq[$ T_"current" = i + max(g,h) quad quad T_"helper" = max(i+g,d+h')+r $]

The current scan can run after submission. The proposed helper starts after its own launch delay. Both schedules have to wait for the later branch. Setting $d=r=0$ and $h'=h$, the potential saving reduces to
#boxeq[$ T_"current" - T_"helper" = min(i, max(0,h-g)). $]
#caption[If $h <= g$ the current scan is already hidden. If $g < h < i+g$, only $h-g$ can be recovered. When $h >= i+g$, even perfect overlap saves at most $i$. All quantities here remain unmeasured.]

#topic[Illustrative timing, with a 5 ms issuer and a 3 ms scan]
#tbl((1fr,1fr,1fr,1.15fr),
  [GPU tail],[Current join],[Ideal helper],[Saving before costs],
  [1 ms],[8 ms],[6 ms],[2 ms],
  [4 ms],[9 ms],[9 ms],[0 ms])

#note[THE NEXT DISCRIMINATING TEST][Compare pages 4–6 with pages 25–27. Capture issuer readiness, helper reply, score availability and join delay with low disturbance. Check repeat decisions, page guards, every token, stop reason and final bytes. Compare untraced request time before drawing any conclusion about speed.]

#caption[Pages 4–6 account for 2,326,005 of 2,575,090 candidate comparisons (90.33%). Pages 25–27 account for 15,576. Both span three pages. The 149-fold difference is a count of comparisons. The share of elapsed time is unknown. A later document claim needs complete joined documents and a simpler control.]
