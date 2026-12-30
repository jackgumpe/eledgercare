#set document(title:"Five choices for rule B",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0120] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[RULE B    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/46486bf40d13a3e22e2e0d20838cd0194807d1db/"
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

#mark[01    /    TEAM RECOMMENDATION][OFFLINE    ·    NINE DECISIONS]
#section[Five ways to change rule B][Test a small change to B. When the repetition guard bans a space in an unfinished box, allow horizontal spacing and valid numbers. Keep the ban. Compare with A, which restores that space.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:aqua)[THE SAME TOKEN ON THREE HISTORIES    /    ID 262    /    TWO SPACES]
 #v(10pt)
 #grid(columns:(1fr,1fr,1fr),gutter:12pt,
 ..(("44", "Aligned page", "Candidate"), ("12", "Moved page", "Candidate"), ("2", "66-order register", "Actually emitted")).map(((n,lab,kind))=>[
 #text(size:11pt,fill:white)[Rank ]#text(size:26pt,weight:"bold",fill:aqua)[#n] \
 #text(size:12pt,fill:white)[#lab] \
 #tag(color:peach,size:8pt)[#kind]
 ]))
 #v(6pt)
 #text(size:11.6pt,fill:white)[The earlier register retained every order. The wider pages have no recorded continuation after this token. Whether it saves either page remains open.]
]
#topic[Where to intervene]
#tbl((0.68fr,1.34fr,2.33fr),
[Priority],[Change],[Why it ranks here],
[1 · Test],[Horizontal spacing],[Reaches the same two-space token on both failures and preserves the earlier choice.],
[2 · Next],[Retry on restart],[Try B first. If it restarts, rewind one decision and try the next certified choice.],
[3 · Later],[Two branches],[Compare both continuations even when the first looks healthy. Extra work needs a reason.],
[Hold],[Veto the restart],[Blocking one new box still leaves a protected page marker ahead of the first digit.],
[Hold],[Require a digit],[On both failures a higher-ranked token has an unresolved byte prefix. Stop there.])
#v(5pt)
#plain[On an earlier moved layout, spacing alone still stops at rank 9, before two spaces at rank 37. B retained four of six orders there. A retained all six. A separate byte check can exclude the invalid token at rank 9, but the continuation remains untested.]
#note[SEPARATE FINDING    /    A SECOND READING][The archived outputs already contain the missing order text. Omitting a duplicated opening in a separate copy brings both inputs to six of six orders. The original outputs retain four of six. See page 3 for the distinction.]
#pagebreak()

#mark[02    /    WHY THE FIRST CHOICE MATTERS][B    ·    BOTH WIDER LAYOUTS]
#section[What the saved scores can settle][A restores one banned space. B looks for another legal choice. On both wide pages B chose a newline. Its next decision opened a second box while the first still needed a number.]
#block(width:100%, fill:fog, inset:12pt, radius:3pt)[
 #box(width:100%,height:110pt)[
  #txt(2pt,2pt,tag("196    /    AFTER COMMA",color:slate))
  #txt(246pt,2pt,tag("197    /    NEXT CHOICE",color:slate))
  #blockbar(2pt,23pt,187pt,26pt,rust,[Newline  ·  observed],sz:11.5pt)
  #blockbar(190pt,35pt,52pt,1pt,rust,[])
  #blockbar(245pt,23pt,229pt,26pt,rust,[New block  ·  page rejected],sz:11.5pt)
  #blockbar(2pt,61pt,187pt,26pt,pine,[Two spaces  ·  candidate],sz:11.5pt)
  #for x in range(194,241,step:10){blockbar(x*1pt,73pt,5pt,1.2pt,pine,[])}
  #blockbar(245pt,61pt,229pt,26pt,mint,[Unmeasured  ·  needs fresh run],fg:pine,sz:11.5pt)
  #txt(2pt,97pt,tag("The second row cannot borrow scores from the first.",color:slate))
 ]
]
#topic[The alternatives in score order]
#tbl((2.3fr,1fr,1fr),
[Rank after native guards],[Aligned],[Moved],
[196 · Newline],[21],[2],
[196 · Two spaces],[44],[12],
[196 · First unknown under the byte rule],[345],[156],
[197 · New block after newline],[1],[1],
[197 · Protected page marker],[3],[3],
[197 · First visible digit, below barrier],[22],[15])
#caption[Lower ranks have higher priority. At 196 the two-space token scored 2.25 and 4.0625 below the newline, respectively. At 197 the leading block and the page marker prevent a certified numeric intervention.]
#topic[Why even a legal digit can be wrong]
The first complete decimal fragment below both restart barriers was 1. A top beginning with 1 can become 1, 10–19 or 100–199. The moved order needs a grid top between 314 and 326. No further decimal digit can bridge that gap.
#boxeq[$y(t) = (1224 t) / 999$ #h(17pt) $abs(y(t)-392.4) <= 8$ #h(9pt) #plain[points]]
#caption[The printed reference only tests the result. The proposed selector never gets the correct location. A sharper check on incomplete characters can move the first unknown from rank 345 to 676 on the aligned page. Both searches still stop.]
#pagebreak()

#mark[03    /    A SECOND READING][ARCHIVED B    ·    ALIGNED EXCERPT]
#section[The missing text was already there][A new box interrupted an unfinished one. On both failures the two openings were identical. The team tested a separate copy that omits five token IDs from the second opening.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:peach)[ORIGINAL    /    THE REPEATED OPENING IS IN ORANGE]
 #v(7pt)
 #text(font:mono,fill:white,size:11.2pt)[\<BLOCK\>text\[55,] \
 #text(font:mono,fill:peach,size:11.2pt)[\<BLOCK\>text\[55,]#text(font:mono,fill:white,size:11.2pt)[#h(6pt)172, 606, 206\]\<FORK\>Order 703 …]
 #v(13pt)
 #tag(color:aqua)[SEPARATE COPY    /    THE NEWLINE AND ORDER TEXT STAY]
 #v(7pt)
 #text(font:mono,fill:white,size:11.2pt)[\<BLOCK\>text\[55,] \
 #text(font:mono,fill:white,size:11.2pt)[#h(6pt)172, 606, 206\]\<FORK\>Order 703 …]
]
#tbl((2fr,1.1fr,1.1fr),
[Per three-page input],[Original B],[Second reading],
[Orders retained],[4 \/ 6],[6 \/ 6],
[Pages accepted],[2 \/ 3],[3 \/ 3],
[Order 703 top · aligned],[Rejected],[210.739 pt],
[Order 703 top · moved],[Rejected],[389.622 pt])
#caption[Both original 384-ID sequences remain intact. Each 379-ID view passed strict parsing, ordered text, placement and repeat checks on both inputs. Constructed examples still allow a valid box with a wrong location or duplicated payload.]
#topic[The strongest case for retrying]
A blanket restriction could discard a newline that works on another document. Fable favors trying B first, then retrying only on a restart. On these two failures both approaches lead to the same two-space candidate. The simpler one avoids saving and rewinding decoder state.
#note[NEXT EXPERIMENT    /    FRESH HISTORIES][Compare A and horizontal B on both wide inputs, the 66-order register and the older moved layout. Test the byte check separately on that last input. If spacing alone loses as expected, only the combined version merits follow-up. It must run on all four before broader testing. A already kept every order.]
#plain[#linkto("docs/research/WP-0120/choices.md")[Team analysis]   ·   #linkto("docs/coordination/WP-0120/results.txt")[Score evidence]   ·   #linkto("docs/research/WP-0120/alternatives.md")[Reading rules]   ·   #linkto("docs/coordination/WP-0120/plan.md")[Protocol]]
