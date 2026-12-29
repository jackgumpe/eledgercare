#set document(title:"What changed the winner on page 186?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0116] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    29 DEC 2026] #h(1fr) #tag(color:slate)[PAGE 186    #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/ff6dc149d92d41b09eb07670eb2be5d77b31b68e/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#mark[01    /    SYNTHETIC REGISTER][WINDOW 62    ·    PAGES 184–186]
#section[Why the second comma appeared][At the broken header on page 186, the model ranked a space first. The repetition guard blocked it. The next choice, a comma, invalidated the box before order 702.]

#block(width:100%,fill:deep,inset:14pt)[
  #tag(color:aqua)[MODEL SCORES IN LOGITS    /    ZERO-BASED INDEX 1,995]
  #v(9pt)
  #let bar(label, score, c) = grid(columns:(62pt,1fr,58pt),gutter:8pt,align:horizon,
    text(size:12pt,fill:white,label),
    rect(fill:rgb("29465c"),width:100%,height:16pt,inset:0pt)[#rect(fill:c,width:100%*score/50,height:16pt)],
    align(right,text(font:mono,size:10pt,fill:white,str(score))))
  #bar("Space",45.25,aqua)
  #v(5pt)
  #bar("Comma",17.375,peach)
  #v(5pt)
  #bar("Newline",14.875,rgb("94b9de"))
  #v(9pt)
  #text(fill:white,size:11.3pt)[Only the space was blocked. Comma then led newline by 2.5 logit units. The page-count rule made no change. Both score comparisons use the same history.]
]
#block(width:100%,fill:apricot,inset:10pt)[
  #tag(color:rust)[OBSERVED OUTPUT    /    THE STRICT READER WITHHELD 22 ORDERS]
  #v(4pt)
  #text(font:mono,size:11.4pt)[text\[56,#text(fill:rust,weight:"bold")[,] 107, 624, 140\]#text("<FORK>")Order 702]
]
#topic[The earlier box was on a different page]
Order 701 appears at the end of page 185 and again at the start of page 186. After the first copy comes a footer. After the second comes order 702. Both boxes begin at the same horizontal coordinate, 56. That made the last 34 token IDs match exactly.

The guard searches the last 1,024 generated IDs across page breaks. The earlier sequence was followed by a space, so the guard excluded a space here. The one-time exception on page 184 was already outside that history.

#boxeq[$s_(223) - s_(14) = 45.25 - 17.375 = +27.875$]
#caption[Here $s_i$ is token $i$’s score before masking. Space (223) beats comma (14) whenever this gap is positive. A tie favors comma because its ID is smaller.]

#note[WHAT THE REPLAY ESTABLISHES][All 2,888 IDs and the full saved output matched the previous experiment. The replay identifies the cause of the second comma. It leaves the earlier result at 11 of 12 selected pages and 242 of 264 orders. A repaired continuation of page 186 has yet to be generated.]
#pagebreak()

#mark[02    /    DESIGN DISCUSSION][FOUR OPTIONS    ·    ONE PREFIX]
#section[Which token should come next?][The strict reader accepts a number with or without whitespace. A second comma makes completion impossible. That distinction gives the team a precise place to intervene.]

#tbl((1.07fr,1.7fr,1.65fr),
[Approach], [Proposed decision], [What could defeat it],
[*Restore space*], [Allow the preferred space once per matching context when the fallback would break a box header.], [A well-formed box can still introduce a fabricated order.],
[*Keep the ban*], [Skip the illegal comma. The best remaining legal choice at this point is newline.], [The model could treat newline as the end of the row.],
[*Check the box*], [Tentatively finish the header. Keep it only if it advances below the last row on this page.], [Real boxes can overlap. A rejected branch requires exact restoration of the decoder state.],
[*Watch the next token*], [Permit one repeat privately and check whether the model immediately leaves the copied sequence.], [A real duplicate may continue. A loop can also change one token and then resume.])

#topic[Space and newline lead to different checks]
A space would preserve the 34-token match for one more step. The guard would then block 964, the vertical position of the old footer. A newline would break the match and leave that number eligible. We can reconstruct these exclusions from the saved history. We do not know which number the model would choose.

#note[FIRST TEST    /    TEAM RECOMMENDATION][Test the syntax check on saved failures and controls. Preserve valid numbers and abstain on ambiguous tokens. If it passes, compare space and newline from the same history. All three contributors favor starting here.]

#topic[What would count as recovery?]
Across pages 184–186, require all three pages to parse, all 66 order occurrences and 138 printed lines to match, and normal termination without extra rows or loops. Record box movement and every abstention. The wider 192-page register would still need a separate test.

#v(7pt)
#tag[RESEARCH RECORDS] #h(7pt) #text(size:10.8pt)[#linkto("docs/research/WP-0116/findings.md")[Full findings] · #linkto("docs/coordination/WP-0116/summary.json")[Scores] · #linkto("docs/research/WP-0116/syntax.md")[Syntax] · #linkto("docs/research/WP-0116/alternative.md")[Newline] · #linkto("docs/research/WP-0116/spatial.md")[Layout] · #linkto("docs/research/WP-0116/adaptive.md")[Repetition]]
