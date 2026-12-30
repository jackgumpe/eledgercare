#set document(title:"Can one byte change the page?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0122] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[BYTE TEST   #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/b635259c22dd1171a5f303bae095df00c20e5fa1/"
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

#mark[01    /    THE EARLIER SHIFTED PAGE][FIVE MATCHED THREE-PAGE RUNS]
#section[Can one byte change the page?][B searches for the first valid way to continue a coordinate. A byte check let it try a newline, and the model started a new box too soon. With that check in place, either of two rules recovered the page.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:14pt,y:13pt),above:14pt,below:12pt)[
 #tag(color:aqua)[THE SAME PREFIX    /    OPEN RECTANGLE FOR ORDER 703]
 #v(10pt)
 #grid(columns:(1fr,1fr,1fr),gutter:12pt,
 ..(("4 / 6","Original B","Unknown fragment"),("4 / 6","Byte check alone","Premature restart"),("6 / 6","Either combination","Recovered box")).map(((n,k,l))=>[
 #text(size:25pt,weight:"bold",fill:aqua)[#n] \
 #text(size:12pt,fill:white)[#k] \
 #tag(color:peach,size:8pt)[#l]
 ]))
]
#topic[What the model chose after the comma]
#tbl((1.32fr,1.14fr,0.97fr,0.8fr),[Method],[Separator or token],[Top value],[Pages],
[Original B],[Space, then “(”],[Invalid],[2 / 3],
[Bytes alone],[Newline],[Restart],[2 / 3],
[Bytes + Fable],[Retry, two spaces],[279],[3 / 3],
[Bytes + horizontal],[Two spaces],[279],[3 / 3],
[Reference A],[One space],[278],[3 / 3])
#caption[The official reader gives a failed page no credit. Two order occurrences were lost whenever the middle page failed. A restores a space suppressed by the repeat guard. The other methods preserve the ban.]
#topic[Did the repaired order land in the right place?]
The reader maps a top value $t$ on a 0–999 scale to a position $y$ in points from the top of this page.
#boxeq[$ y(t) = (1224 t)/999 quad quad y(279) approx 341.838 quad quad y(278) approx 340.613 $]
The printed top was 342.4 points from the top of the page. All three passed the eight-point tolerance and retained all 18 printed lines.
#note[THE DISTINCTION][Fable waited for the restart and replayed the prefix. The horizontal rule skipped the newline immediately. Both reached the same two-space token at rank 37. The model supplied the number that followed it.]

#pagebreak()
#mark[02    /    THE BYTE TEST][AT THE FIRST COMMA    ·    AFTER 196 TOKENS]
#section[Why was it safe to keep looking?][The repetition guard blocked the preferred space in an open text box. Eight alternatives could not start its next coordinate. At rank nine B encountered a token it could not decode.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:14pt,y:13pt),above:14pt,below:12pt)[
 #tag(color:aqua)[TWO DIFFERENT STATES OF THE UTF-8 DECODER]
 #v(11pt)
 #grid(columns:(1fr,1fr),gutter:14pt,
 [#text(size:16pt,font:mono,fill:white)[2C 82] \
 #tag(color:peach)[IMPOSSIBLE] \
 #text(size:11.5pt,fill:white)[The comma ends a character. A lone continuation byte cannot start the next one.]],
 [#text(size:16pt,font:mono,fill:white)[E2 82] \
 #tag(color:aqua)[STILL POSSIBLE] \
 #text(size:11.5pt,fill:white)[A later AC would complete a valid character. Uncertainty must still stop the search.]])
]
#caption[Hexadecimal byte values. Only the left example reflects the failed candidate here. The right example tests why discarding every incomplete token would be unsafe.]
#topic[What the tokenizer audit found]
#tbl((1.35fr,0.78fr,1.78fr),[At a closed boundary],[Tokens],[What happens],
[Complete],[126,527],[Apply the text rule],
[Incomplete],[1,095],[Stop if still unresolved],
[Irreparable],[375],[Skip only at a certified conflict])
#caption[All 127,997 ordinary vocabulary entries agreed with an independent incremental UTF-8 decoder. None of the irreparable entries contained a closing bracket. This result depends on the pinned tokenizer.]
#topic[From an exclusion to a recovery]
At the conflict, token 227 ranked ninth. Its byte was 82. Token 14 immediately before the conflict spelled a comma, so the decoder could prove the ninth choice impossible and move to the newline at rank ten.

For an unresolved fragment, the deciding question is whether any possible continuation could make it valid. The rule stops at a fragment that might still be completed. It also stops at a protected token or an uncertain boundary.
#note[WHAT THE LIVE RUN ADDS][The newline exposed a restart. The byte check alone preserved only four of six orders. Trying another separator tests a different step in the chain. Neither operation supplies a coordinate or changes the reader.]

#pagebreak()
#mark[03    /    THE NEW LAYOUTS][FOUR WINDOWS    ·    EACH METHOD]
#section[When a second try goes wrong][On the far layout Fable’s retry rejected one newline, then chose a token containing two newlines. The model began writing “Order” where the top coordinate belonged.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt),above:14pt,below:12pt)[
 #tag(color:aqua)[SAME PREFIX AND SCORES    /    DIFFERENT CHOICES]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr),gutter:13pt,
 ..(("10","One newline","New box → retry"),("24","Two newlines","Text → invalid"),("44","Two spaces","458 → valid")).map(((n,k,l))=>[
 #text(size:12pt,fill:white)[Rank ]#text(size:20pt,fill:aqua)[#n] \
 #text(size:12pt,fill:white)[#k] \
 #tag(color:peach,size:8pt)[#l]
 ]))
]
#caption[The horizontal rule rejected both line breaks. The model placed the box within 1.3 points of the target. A also passed this page.]
#topic[Orders retained on the new layouts]
#tbl((1.7fr,1fr,1.1fr,0.9fr),
[Position],[Retry],[Horizontal],[A],
[Near],[4 / 6],[4 / 6],[4 / 6],
[Far],[4 / 6],[6 / 6],[6 / 6],
[Inset near],[4 / 6],[4 / 6],[4 / 6],
[Inset far],[4 / 6],[6 / 6],[6 / 6],
[Total],[16 / 24],[20 / 24],[20 / 24])
#caption[The layouts reuse some page images and order text. These counts include repeated orders on a small challenge set. They do not measure accuracy on unseen documents or establish which method is faster.]
#topic[Did it ever pay to keep a newline?]
Only two of the four windows triggered a newline substitution. Both attempts were cancelled. Neither established a benefit. The retry cost two extra prompt passes and 394 discarded token steps across the four windows.
#note(warn:true)[WHY BOTH NEAR PAGES FAILED][The model already preferred a newline after the guard removed a space. All three rules let it through. The next token restarted the box. Test when to intervene here, separately from what to try after a failed newline.]
#plain[#linkto("docs/coordination/WP-0122/plan.md")[Frozen comparison]   ·   #linkto("docs/research/WP-0122/findings.md")[Research findings]   ·   #linkto("docs/coordination/WP-0122/claims.txt")[First newline checks]   ·   #linkto("docs/research/WP-0122/challenge.pdf")[Challenge pages]]
