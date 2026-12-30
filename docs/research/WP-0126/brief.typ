#set document(title:"Can a line feed save an order?",author:"eLedgerCare Research",date:none)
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
#show heading.where(level: 1): set text(size: 25.6pt, weight: "bold", fill: ink)
#show heading.where(level: 1): set block(above: 15pt, below: 15pt)
#show link: set text(fill: pine)
#set page(paper: "us-letter", margin: (left: 54pt, right: 54pt, top: 59pt, bottom: 55pt),
  fill: white,
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0126] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[SPACING   #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/43426695815a8232cf23ccd8bb7859faad010517/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")
#let margin-plot(values, low, high) = block(width: 100%,height: 185pt, above: 9pt,below: 8pt, {
  let x(i) = 58pt + i * 133pt
  let y(d) = 149pt - (d - low) * 124pt / (high - low)
  let segment(x1,y1,x2,y2,pen) = place(top + left, dx: x1,dy:y1,line(start:(0pt,0pt),end:(x2 - x1,y2 - y1),stroke:pen))
  txt(0pt,0pt,tag(size:8.2pt)[LF LEAD IN LOGITS])
  txt(235pt,0pt,tag(size:8.2pt, color:rust)[• MEASURED])
  txt(327pt,0pt,tag(size:8.2pt, color:blue)[– – GRID ESTIMATE])
  txt(39pt,y(0.693147),rect(width:441pt,height:y(0) - y(0.693147),fill:mint))
  for t in range(low,high + 1) {
    let pen = if t == 0 {0.9pt + slate} else {0.46pt + hair}
    segment(39pt,y(t),480pt,y(t),pen)
    txt(5pt,y(t) - 5pt,box(width:24pt,align(right,tag(size:8pt,color:slate)[#t])))
  }
  let estimate = (0.6875,0.4375,0.1875,-0.0625)
  segment(x(0),y(estimate.at(0)),x(3),y(estimate.at(3)),(paint:blue,thickness:1.5pt,dash:"dashed"))
  for (i,v) in values.enumerate() {
    let xp = x(i)
    let baseline = 404 + 20*i
    txt(xp - 2.4pt,y(estimate.at(i)) - 2.4pt,rect(width:4.8pt,height:4.8pt,fill:blue))
    if v != none {
      txt(xp - 3.9pt,y(v) - 3.9pt,circle(radius:3.9pt,fill:rust,stroke:0.75pt + white))
    }
    txt(xp - 20pt,158pt,box(width:40pt,align(center,tag(color:slate)[#baseline])))
  }
  txt(135pt,175pt,tag(size:8.0pt,color:slate)[FIRST BASELINE OF ORDER 703 IN PDF POINTS])
})

= Can a line feed save an order?

#intro[Across four new placements, immediate horizontal spacing kept all 24 order occurrences. A prediction with a restart check tied it, using twice as many image prompts. The score by itself dropped three pages.]

#block(width:100%,fill:deep,radius:4pt,inset:(x:16pt,y:15pt))[
#grid(columns:(1fr,1fr,1fr),gutter:10pt,
 ..(("24 / 24","Immediate","4 image prompts",aqua),("18 / 24","Score alone","8 image prompts",peach),("24 / 24","Score + veto","8 image prompts",aqua)).map(((n,k,l,c))=>[
 #text(size:23pt,fill:c,weight:"bold")[#n] \
 #text(size:12.6pt,fill:white,weight:"bold")[#k] \
 #text(size:11pt,fill:white)[#l]
 ]))
]
#caption[Four synthetic three-page windows shared their first and last pages. Only the vertical position of the second order on the middle page changed. A page had to pass both text and box checks.]

#topic[Why the line feed lost all four comparisons]
For each new placement, a repeated sequence made the decoder block the usual single space inside a box coordinate. It preferred a line feed over two spaces. After the line feed, the next token opened a second block, leaving the first box unfinished.

#block(width:100%,fill:fog,inset:12pt,above:9pt,below:8pt)[
 #tag(color:rust)[LINE FEED   /   FAILED PAGE AT 444 POINTS] \
 #text(size:10.2pt,font:mono)[#raw("<BLOCK>text[214,") \
 #raw("<BLOCK>text[214, 350, 764, 385]<FORK>Order 703 …")]
 #v(7pt)
 #tag[TWO SPACES   /   ACCEPTED PAGE] \
 #text(size:10.2pt,font:mono)[#raw("<BLOCK>text[214,  349, 765, 384]<FORK>Order 703 …")]
]
#caption[The strict reader rejects the unfinished box even though the second box is correctly placed. Each failed page loses both order occurrences. The example uses the model’s coordinate grid.]

#topic[Why the score kept a losing choice]
At 444 points the line feed started 6.47 logits ahead. The model gave only 4.7% of its next-token probability to anything other than a block restart. That reduced the lead by about 3.06, leaving the line feed ahead by 3.41. The veto checked which token would actually come next and rejected the restart.

#note([RESEARCH DECISION],[Keep immediate spacing. A rule that rejects an immediate block restart made exactly the same selections as the full predictor. Neither recovered a page that immediate spacing lost.])
#pagebreak()
= Position was a poor guide

#intro[Two earlier examples suggested a narrow range where the model might be undecided. On all four new pages, the line feed held a larger lead than that estimate predicted.]

#margin-plot((4.1875,0.8125,6.46875,3.5), -1,7)
#caption[The lead is the original line feed score minus the two-space score. The green band runs from zero to ln 2. Above it, a continuous score cannot overturn the lead if both next tokens avoid a restart. Here every line feed restarted.]

#tbl((1.2fr,1.13fr,1.12fr,1.5fr,1.1fr),[Position],[Estimate],[Measured],[Score alone],[With veto],
 [404 pt],[+0.688],[+4.188],text(fill:rust)[Line feed],[Spaces],
 [424 pt],[+0.438],[+0.813],[Spaces],[Spaces],
 [444 pt],[+0.188],[+6.469],text(fill:rust)[Line feed],[Spaces],
 [464 pt],[−0.063],[+3.500],text(fill:rust)[Line feed],[Spaces])
#caption[At 444 points, the lead jumped by 5.656 logits from the previous position. The two earlier points helped choose the test cases, but linear interpolation failed to describe the new decisions.]

#topic[Two controls and the cost of prediction]
Moving the order sideways removed the choice. Replaying the historical case reproduced the reference exactly. Across all six windows the predictor used 12 prompts and 4,566 token forwards. Immediate spacing used 6 and 2,268. These counts exclude warm-up and reference runs.

#note([WHAT REMAINS OPEN],[No line feed recovered a page lost by immediate spacing. To distinguish the score from the veto, we still need a case where both paths continue without a restart and the selected path changes the page result.])
#v(8pt)
#tag[CHECK THE EVIDENCE] #h(1fr)
#text(size:10.6pt)[#linkto("docs/coordination/WP-0126/plan.md")[Plan]   ·   #linkto("docs/coordination/WP-0126/grid.txt")[Margins]   ·   #linkto("docs/coordination/WP-0126/claims.txt")[Grades and costs]   ·   #linkto("docs/research/WP-0126/evidence/")[Raw records]]
