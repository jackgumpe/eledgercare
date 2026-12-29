#set document(title:"Why the repetition guard broke three headers",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0114] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    29 DEC 2026] #h(1fr) #tag(color:slate)[GUARD STUDY    #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/21c88c1c76e70f28a9b0430590b75669e1b2fc81/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#mark[01   /   NATIVE DECODER][FOUR STOCK REPLAYS    ·    11,562 MATCHED TOKENS]
#section[Why three box headers broke][Stock preferred a space in all three damaged headers. A rule designed to prevent loops blocked that space after a legitimate repeated order.]

#block(width:100%,fill:deep,inset:14pt)[
  #tag(color:aqua)[PAGE 67    /    AFTER TWO COPIES OF ORDER 432]
  #v(9pt)
  #text(fill:white,size:13pt)[The next box began with #text(font:mono,fill:aqua,"text[56,") #h(4pt) Which token came next?]
  #v(9pt)
  #let bar(label, score, c) = grid(columns:(59pt,1fr,58pt),gutter:8pt,align:horizon,
    text(size:12pt,fill:white,label),
    rect(fill:rgb("29465c"),width:100%,height:16pt,inset:0pt)[#rect(fill:c,width:100%*score/55,height:16pt)],
    align(right,text(font:mono,size:10pt,fill:white,str(score))))
  #bar("Space",51.5,aqua)
  #v(5pt)
  #bar("Comma",15.1875,peach)
  #v(8pt)
  #text(fill:white,size:11.7pt)[The guard excluded the leading token. The comma moved from second place to first. Bars show model scores in logit units, with zero at the left.]
]
#v(6pt)
#block(width:100%,fill:apricot,inset:11pt)[
  #tag(color:rust)[OBSERVED OUTPUT   /   INVALID COORDINATES]
  #v(4pt)
  #text(font:mono,size:12pt)[text\[56,#text(fill:rust,weight:"bold")[,] 475, 616, 507\]#text("<FORK>")Order 433]
]

#topic[Three choices changed. One stayed the same.]
#tbl((.60fr,1fr,1fr,1fr,1fr,.96fr),
 [Page],[Blocked],[Score],[Emitted],[Score],[Gap],
 [4],[230],[22.875],[271],[40],[−17.125],
 [67],[Space],[51.5],[Comma],[15.1875],[+36.3125],
 [124],[Space],[49.5],[poly],[14.5625],[+34.9375],
 [184],[Space],[44.25],[poly],[19.375],[+24.875])
#caption[Gap equals the blocked score minus the emitted score. A positive gap means the guard removed the winning choice here. None of the winners tied. The page-count rule excluded only the stop token and left the preferred candidate unchanged.]

The valid comparison on page 4 matters. *Stock already wanted 271.* Blocking the previous coordinate, 230, had no effect. On pages 124 and 184 the token “poly” instead began an incomplete header.

#note[WHAT THIS ESTABLISHES][All four three-page windows matched the original records byte for byte. We measured the effect on the next choice. Whether restoring that space recovers each complete page remains open.]

#pagebreak()
#mark[02   /   MECHANISM][INDEXING STARTS AT ZERO WITHIN EACH WINDOW]
#section[One more token moved the boundary][The guard looks for an earlier copy of the last 34 token IDs. It then blocks the ID that followed that earlier copy. Matching can cross from order text into the syntax of the next box.]
#let seg(c,t) = rect(width:100%, height:28pt, fill:c,inset:0pt,align(center+horizon,text(fill:white,weight:"bold",size:11.5pt,t)))
#let parts(label,n,end) = block(width:100%)[
  #tag[#label] #h(1fr) #tag(color:slate)[#end]
  #v(5pt)
  #grid(columns:(2fr,n*1fr,(32 - n)*1fr), gutter: 0pt,seg(plum,"2"),seg(blue,str(n)+" payload IDs"),seg(pine,str(32 - n)+" header IDs"))
]
#parts("PAGE 4    /    ORDER 306",26,"BLOCKED   230")
#v(10pt)
#parts("PAGES 67, 124, 184",27,"BLOCKED   SPACE")
#caption[Each bar contains 34 IDs. Purple marks the closing bracket and field separator. With 26 payload IDs, six header IDs fit, including the space. With 27, only five fit. The shared suffix ends at the comma and the guard blocks the space that would follow.]

#topic[A worked case on page 67]
Write $x_j$ for the generated ID at position $j$ and $x_(a:b)$ for IDs from $a$ through $b - 1$. The earlier match is within the 1,024-token limit. ID 223 denotes a space.
#boxeq[$ x_(371:405) = x_(413:447) quad "and" quad x_405 = 223 $]
At position 447 the repetition guard set the score of ID 223 to negative infinity. The other 129,279 entries stayed byte-identical. The page-count rule separately removed the stop token.

#topic[Why increasing the rule length is inconclusive]
A 36-token rule finds no match on the saved output. But if the space were emitted, it would extend the shared run to 35 IDs. The longer rule would then block the old row coordinate at the next step. We have no scores for that changed history.

#note[SMALLEST FOLLOW-UP][Allow the space only at the three recorded decisions, restore the original guard immediately, and check all 12 pages for valid boxes, exact order counts and loops. Page 4 stays untouched. This experiment has not run.]
#caption[Read the #linkto("docs/research/WP-0114/findings.md")[full report], #linkto("docs/research/WP-0114/boundary.md")[independent token analysis] and #linkto("docs/coordination/WP-0114/summary.json")[score table]. #linebreak()
WP-0114    /    Stock only    /    21c88c1c76e7    /    No decoder or product changes.]
