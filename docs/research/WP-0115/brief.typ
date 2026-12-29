#set document(title:"Three pages recovered and a later page failed",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0115] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    29 DEC 2026] #h(1fr) #tag(color:slate)[RECOVERY TEST    #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/a23e137d42f59a78448e4d2a8f3dce91f044383a/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#mark[01   /   RECOVERY TEST][FOUR WINDOWS    ·    12 SYNTHETIC PAGES]
#section[Three pages recovered. One failed later.][The decoder chose a space each time we allowed it. All three damaged pages became readable. Two pages after the last change, a different header broke.]

#block(width:100%,fill:deep,inset:14pt)[
 #tag(color:aqua)[ORDERS ACCEPTED BY THE UNCHANGED READER   /   264 EXPECTED]
 #v(9pt)
 #let bar(label, n) = grid(columns:(70pt,1fr,32pt),gutter:9pt,align:horizon,
   text(size:11.8pt,fill:white,label),
   rect(fill:rgb("334e61"),width:100%,height:17pt,inset:0pt)[#rect(fill:if n==198 {rgb("95bdda")} else {aqua},width:100%*n/264,height:17pt)],
   align(right,text(font:mono,size:10pt,fill:white,str(n))))
 #bar("Stock",198)
 #v(5pt)
 #bar("Experiment",242)
 #v(8pt)
 #text(fill:white,size:11.5pt)[Pages 67, 124 and 184 restored 66 orders. Page 186 cost 22. #text(fill:aqua,weight:"bold")[Net gain +44.]]
]
#v(7pt)
We revisited four three-page windows from the 192-page synthetic register. Each had a legitimate repeated order followed by a box header. In three windows a rule meant to prevent loops had blocked the model’s preferred space in that header.

#topic[What changed at each decision?]
Each registered prefix and every pre-guard score matched Stock. For a single call we made space eligible without forcing a token. At the next decision the native rule again excluded a previous coordinate. The decoder already preferred the new one.

#tbl((.62fr,1.25fr,1.18fr,1.02fr,.9fr),
 [Page],[Old → new],[Excluded top],[New top],[Gap],
 [67],[comma → space],[434],[475],[+19.0],
 [124],[poly → space],[638],[679],[+21.25],
 [184],[poly → space],[842],[883],[+28.1875])
#caption[Box tops use a 0–999 grid. Each gap is the new coordinate’s score minus the excluded coordinate’s score in logit units. The untouched control on pages 4–6 matched all 2,881 token IDs and every byte of the saved record.]

#topic[Text survived even where the page failed]
All 288 raw field texts matched the printed groups in both runs. The strict reader requires a valid box for every field. The new output delivered 506 of 552 printed lines, preserved 15 of 16 duplicate occurrences and added no extra orders. No tested loop pattern appeared.

#note(warn:true)[DECISION   /   FULL RECOVERY FAILED][The rule required 12 accepted pages and all 264 orders. We reached 11 pages. This targeted test measures recovery on selected cases. It gives no speed result or full-register accuracy estimate.]

#pagebreak()
#mark[02   /   WHY PAGE 186 FAILED][A MATCH CAN CROSS A PAGE BREAK]
#section[When 34 tokens line up][The guard looks back 1,024 generated tokens. When the last 34 match an earlier sequence, it blocks the token that followed that sequence.]

#let strip(label,n,tail,choice,c) = block(width:100%,above:5pt,below:7pt)[
 #tag(color:c)[#label]
 #v(4pt)
 #grid(columns:(1fr,132pt),gutter:10pt,align:horizon,
    grid(columns:(1fr,)*34,gutter:1.1pt,..range(34).map(i=>rect(width:100%,height:14pt,fill:if i < 2 or i >= n + 2 {blue} else {pine}))),
    text(size:11.2pt,fill:c,weight:"bold",choice))
 #v(3pt)
 #text(size:11.4pt)[#n order tokens plus #(34-n) markup tokens. The match ends with #text(font:mono,size:10pt,tail)]
]
#strip("PAGE 69    /    ORDER 466",26,"[57,·","Blocked 964 → chose 107",pine)
#strip("PAGE 186    /    ORDER 701",27,"[56,","Blocked space → comma",rust)
#caption[Green denotes the order text and blue the markup. The dot marks a final space. A single extra token in the second order shifts the exclusion from a coordinate to a separator.]

Order 701 ends the list on page 185 and starts the next one. The footer after the first copy began at horizontal position 58 in Stock. It shifted to 56, matching the box after the second copy. That match excluded a space before order 702.

#block(width:100%,fill:apricot,inset:10pt)[
 #tag(color:rust)[PAGE 186   /   REJECTED HEADER]
 #v(4pt)
 #text(font:mono,size:11.4pt)[text\[56,#text(fill:rust,weight:"bold")[,] 107, 624, 140\]#text("<FORK>")Order 702]
]

#topic[The missing score comparison]
The runs share the first 71 tokens on page 186, but their earlier pages differ. We know the space was blocked, but the new scores at position 1,995 were never captured. Let $s_i$ be the pre-guard score for token $i$. With greedy decoding, space (223) must outrank comma (14) to replace it.

#boxeq[$s_(223) > s_(14) quad arrow.l.r.double quad "restoring space changes the winner"$]
#caption[The comma wins ties because its ID is smaller. A comma score of 4 beats a space score of 3 but loses to 9. Either pair would produce the same observed comma while space was blocked. Replay only pages 184–186 with the same exception on 184, match the complete history and measure these scores before changing any more decisions.]

#note[ALSO TRACK LAYOUT][On five later pages accepted in both runs, 116 of 120 boxes moved. The median largest edge shift was 1.225 PDF points. One title changed level. Neither observation establishes clipping.]

#tag[RECORDS    /    ] #text(size:10.7pt)[#linkto("docs/research/WP-0115/findings.md")[Findings]   ·   #linkto("docs/coordination/WP-0115/plan.md")[Protocol]   ·   #linkto("docs/research/WP-0115/causality.md")[Counterexample]   ·   #linkto("docs/research/WP-0115/layout.md")[Geometry]]
