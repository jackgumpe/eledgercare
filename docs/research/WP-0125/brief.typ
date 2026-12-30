#set document(title:"Does prediction improve horizontal spacing?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0125] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[SPACING   #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/65494a6206c26db90e62c87de17acdd73d8b77a1/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")


#let flex(title, body, bg: fog, color: pine) = block(width:100%,fill:bg,radius:3pt,inset:(x:11pt,y:10pt),{
  set par(leading:0.45em, spacing:6pt)
  tag(title,color:color)
  parbreak()
  text(size:12.0pt,body)
})

#mark[01    /    DECISION][FOUR FRESH CHALLENGES   +   TWO CONTROLS]
#section[Did predicting one step help?][Keep immediate spacing. The predictor matched it only after we ruled out a block restart. Even then it read every window twice.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:14pt),above:12pt,below:12pt)[
 #tag(color:aqua)[CORRECTLY PLACED ORDERS   /   FRESH CHALLENGES]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr),gutter:10pt,
 ..(("24 / 24","Immediate","4 prompt passes",aqua),("22 / 24","Score alone","8 prompt passes",peach),("24 / 24","Score + veto","8 prompt passes",aqua)).map(((n,k,l,c))=>[
 #text(size:23pt,fill:c,weight:"bold")[#n] \
 #text(size:12.6pt,fill:white,weight:"bold")[#k] \
 #text(size:11pt,fill:white)[#l]
 ])))
]
#caption[Each three-page window contained six order occurrences. One failed page lost two orders. The original reference also scored 24/24. Both prediction rules used the same paired model runs.]
#topic[How often could prediction change the answer?]
#tbl((1.03fr,1.6fr,0.94fr,1.08fr),[Window],[Observed choice],[Score],[With veto],
 [Near],[No repeat],[Keep],[Keep],
 [Far],[No repeat],[Keep],[Keep],
 [Inset near],[Both chose spaces],[Keep],[Keep],
 [Inset far],[Line feed or spaces],text(fill:rust,weight:"bold")[Line feed],text(fill:pine,weight:"bold")[Spaces],
 [Offset¹],[No repeat],[Keep],[Keep],
 [Historical¹],[Line feed or spaces],[Spaces],[Spaces])
#caption[“Keep” means the immediate decision stands. ¹ Each control scored 6/6 under immediate spacing and both predictors. Only one fresh window actually had two distinct candidates.]
#topic[Why did the first two layouts skip the choice?]
Cedar and Maple had the same printed left edge in the first two windows. The model read 41 on one page and 40 on the next. Just one different token broke the exact 34-token match required to trigger the guard.
#note[WHY KEEP THE BASELINE?][The veto chose the immediate output on all six windows. Even a selector that knew the final grades could not rescue another page from these two paths.]
#pagebreak()
#mark[02    /    FAILURE ANALYSIS][INSET FAR   /   MAPLE   /   ORDER 703]
#section[One box opened twice][The score preferred a line feed. The very next token started a second block before the first coordinate box was complete.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:14pt,y:12pt),above:9pt,below:12pt)[
 #tag(color:peach)[SCORE ALONE    /    REJECTED PAGE]
 #v(5pt)
 #text(font:mono,fill:white,size:10.5pt)[`<BLOCK>text[214,` \
 `<BLOCK>text[214, 170, 764, 205]<FORK>Order 703 …`]
 #v(11pt)
 #tag(color:aqua)[IMMEDIATE OR VETO    /    REGISTERED PAGE]
 #v(5pt)
 #text(font:mono,fill:white,size:10.5pt)[`<BLOCK>text[214,  170, 765, 205]<FORK>Order 703 …`]
]
#topic[Why the score preferred the losing choice]
The score combines the model’s initial preference with the chance of avoiding a restart one step later. A positive difference favors the line feed.
#boxeq[$underbrace(2.9375,"initial lead") - underbrace(2.2857,"restart penalty") = underbrace(+0.6518,"line feed wins")$]
The model gave a restart about 90% of the next-token probability. That was its top choice. The remaining 10% still left the line feed ahead in the combined score. The veto checked which token the decoder would actually emit.
#topic[Change just one thing in the saved text]
#tbl((3.2fr,1fr),[Diagnostic on both failed line-feed pages],[Reader],
 [Replace the line feed with spaces, keep both openings],text(fill:rust,weight:"bold")[Fails],
 [Remove the second opening, keep the line feed],text(fill:pine,weight:"bold")[Passes],
 [Remove the incomplete first opening],text(fill:pine,weight:"bold")[Passes])
#note[HOW THE PAGE WAS CHECKED][The printed top of the order was 210.4 points. Grid value 170 projects to 208.29 points on this page, within the eight-point tolerance. The reader also checked the other three edges and the full ordered text.]
#caption[The printed words and box locations passed after either deletion. We credited only untouched outputs. The edits describe these strings and cannot predict a new model run.]
#pagebreak()
#mark[03    /    ENGINEERING][PREDICTIVE SELECTION   /   WP-0125]
#section[What would change the decision?][Find a page where the line feed leads to a correctly placed order and immediate spacing fails. Both observed line feeds did the opposite.]
#topic[The cost of keeping both paths]
#let bar(label,n,total,col) = block(width:100%,above:10pt,below:9pt)[
 #grid(columns:(139pt,1fr,52pt),align:(left+horizon,left+horizon,right+horizon),gutter:7pt,
 text(weight:"bold",size:11.4pt)[#label],
 box(width:100%,height:17pt,fill:fog)[#rect(width:(n/total)*100%,height:17pt,fill:col,stroke:none)],
 tag(str(n),color:ink,size:10pt))
]
#tag[GENERATED-TOKEN FORWARDS   /   ALL SIX WINDOWS]
#bar("Immediate · measured",2269,4550,pine)
#bar("Early stop · projected",2663,4550,blue)
#bar("Both paths · measured",4550,4550,rust)
#caption[Prompt passes were 6, 8 and 12 respectively. The early-stop estimate assumes deterministic replay. These are counts of decoder work. No latency was measured.]
#topic[Why the cheaper prediction still costs more]
If both paths agree through the first decision, one run can suffice. When a line feed immediately restarts the block, the guarded selector keeps the horizontal path. The first run can stop early. The two observed restarts would still add two prompts and 394 token forwards over immediate spacing.
#topic[Would a stronger penalty solve it?]
A weight of 1.3 instead of 1 moves this particular choice back to spaces. A different distribution can still defeat the score. A restart with 40% can beat many smaller alternatives even when their combined mass is 60%. The score measures total mass, while the decoder emits one winner.
#note[THE LIMIT OF A ONE-STEP CHECK][A plausible first number can still lead to a wrong bottom edge. A useful follow-up needs an actual passing newline, a failed immediate page and no losses on the controls.]
#v(5pt)
#plain[The challenge windows share pages. Results apply to these synthetic layouts and this pinned model. The predictive code remains research only.]
#v(7pt)
#tag[REPRODUCE] #h(8pt) #text(size:11pt)[#linkto("docs/coordination/WP-0125/plan.md")[Plan]   ·   #linkto("docs/coordination/WP-0125/claims.txt")[Counts]   ·   #linkto("docs/coordination/WP-0125/causal.txt")[Reader checks]   ·   #linkto("docs/research/WP-0125/predict.md")[Equations]]
