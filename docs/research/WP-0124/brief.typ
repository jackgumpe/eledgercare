#set document(title:"Did waiting save a page?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0124] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[RESTARTS   #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/7e93eb7c6e84410457a6d91350b2dcea79089526/"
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

#mark[01    /    THE RESULT][FOUR FRESH CHALLENGE WINDOWS]
#section[Did waiting save a page?][No. Both new rules recovered the same four missing order occurrences. Only one of them had to read the start of each window twice.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:14pt),above:12pt,below:12pt)[
 #tag(color:aqua)[ORDER OCCURRENCES IN THE RIGHT PLACE]
 #v(10pt)
 #grid(columns:(1fr,1fr,1fr),gutter:12pt,
 ..(("20 / 24","A   Reference","Two pages lost"),("24 / 24","G   Wait for a restart","Four replays"),("24 / 24","I   Act immediately","No replays")).map(((n,k,l))=>[
 #text(size:22pt,fill:aqua,weight:"bold")[#n] \
 #text(size:11.8pt,fill:white)[#k] \
 #tag(color:peach,size:8pt)[#l]
 ]))
]
Each synthetic window contains three pages and six orders. The middle page repeats a passage from the first. At the next coordinate the repetition guard blocks the preferred space. A newline is legal there. The risk is that the model then starts another box before finishing this one.
#topic[Where the reference lost four orders]
#tbl((1.55fr,0.85fr,0.85fr,0.85fr,1.3fr),[Layout],[A],[G],[I],[G discarded],
[Near],[4 / 6],[6 / 6],[6 / 6],[197 steps],
[Far],[6 / 6],[6 / 6],[6 / 6],[197 steps],
[Inset near],[4 / 6],[6 / 6],[6 / 6],[197 steps],
[Inset far],[6 / 6],[6 / 6],[6 / 6],[197 steps])
#caption[The strict reader rejected the two unfinished middle pages. Each cost both order credits, even though the words appeared later. Failed pages stayed in the denominator.]
#note[THE EXTRA WORK][The watch discarded four image prompt passes and 788 token forwards on these four windows. Both rules returned 1,512 token IDs. This measures work performed. It does not establish a difference in elapsed time.]
#topic[Two controls, scored separately]
All three rules passed both controls. Shifting one order to the right removed the repeat conflict. On the earlier known-good window, each rule matched its historical comparison. The watch discarded another 197 steps there.
#caption[The four challenges and the shifted control reuse nine distinct page images. The observed counts apply to these placements only.]
#pagebreak()
#mark[02    /    THE MECHANISM][THE FIRST COMMA IN ORDER 703]
#section[One prefix, two paths][At the same 196-token prefix, the two rules saw identical scores and masks. They differed in when they acted on the first eligible newline.]
#grid(columns:(1fr,1fr),gutter:12pt,
 flex([G    /    CHECK THE NEXT TOKEN],[Try a newline. A new block starts before the number. Withhold the attempt, read the prefix again and choose two spaces.],bg:apricot,color:rust),
 flex([I    /    CHOOSE NOW],[Find the first certified horizontal choice at that same opportunity. Emit two spaces once. The model supplies the number.],bg:mint))
#topic[The same final box on the near layout]
#block(width:100%,fill:deep,radius:3pt,inset:(x:14pt,y:12pt))[
 #tag(color:peach)[REFERENCE    /    STARTS A SECOND BOX]
 #v(4pt)
 #text(font:mono,fill:white,size:10.5pt)[`<BLOCK>text[85,` \
 `<BLOCK>text[85, 196, 638, 231]<FORK>Order 703 …`]
 #v(10pt)
 #tag(color:aqua)[BOTH NEW RULES    /    ONE COMPLETE BOX]
 #v(4pt)
 #text(font:mono,fill:white,size:10.5pt)[`<BLOCK>text[85,  196, 638, 231]<FORK>Order 703 …`]
]
#topic[Check the location as well as the words]
The grid runs from 0 to 999. Multiply the grid top by $1224/999$ to obtain points from the page top. The printed top is the first baseline less 0.8 times the 17-point font size. Each top must be within eight points of its target.
#tbl((1.1fr,1fr,1fr,1fr,1fr),[Layout],[Grid top],[Target (pt)],[Read (pt)],[Error (pt)],
[Near],[196],[242.400],[240.144],[−2.256],
[Far],[409],[502.400],[501.117],[−1.283],
[Inset near],[245],[302.400],[300.180],[−2.220],
[Inset far],[474],[582.400],[580.757],[−1.643])
#caption[Every edge and text match passed under both new rules. Copying the near top to the far row would miss by more than 262 points.]
#note[WHY THE DECODER REACHED RANK 106][On the far layout, 103 higher-ranked choices could not start a number. The other two were a newline and a double newline. The first certified horizontal choice was two spaces.]
#pagebreak()
#mark[03    /    THE ALTERNATIVES][CPU CHECKS AND CONSTRUCTED CASES]
#section[Could a useful newline be saved?][The reader accepts a newline followed by a correctly placed number. None of the five eligible newlines in this run continued that way. We tested where four alternatives could fail.]
#topic[What the first decision can tell us]
#tbl((1.03fr,2.2fr),[Alternative],[Evidence and limitation],
[Trust a native newline],[Both near failures began with a newline chosen by the model itself. Leaving it alone repeats those losses under matching continuation.],
[Trust a large score lead],[On far, the newline had about 295 times the probability of two spaces at unit temperature. A block restart followed. The rest of that cancelled path is unknown.])
#topic[What looking one step ahead could change]
#tbl((1.03fr,2.2fr),[Alternative],[Conditional prediction],
[Save the prefix and try the newline first],[With exact isolation, one alarm costs 199 model calls through the following score versus 396 for a full retry. State isolation and its cost remain untested.],
[Try spaces first and fall back on a restart],[On all five opportunities, spaces led to a number. This would match immediate selection here. It could save a useful newline if spaces instead triggered a restart.])
#note(warn:true)[ONE STEP CAN STILL MISS A BAD BOX][In a constructed case both choices yield the same top coordinate, 410. One later yields bottom 440 and passes. The other yields 499, missing the target by about 72 points. The next token alone cannot reveal that error.]
#topic[Which test should come next?]
Keep immediate spacing and A as references. Look for a real eligible newline that finishes a correct page, then compare both complete paths on the same images. Record any page lost to either rule, even if the totals tie.
#caption[The #linkto("docs/coordination/WP-0124/plan.md")[test plan], #linkto("docs/coordination/WP-0124/claims.txt")[paired decisions] and #linkto("docs/coordination/WP-0124/results.json")[full grades] preserve the evidence. All documents were synthetic. No production change or new run follows from this study.]
