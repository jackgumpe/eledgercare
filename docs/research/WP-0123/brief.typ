#set document(title:"Can the decoder recover a lost coordinate?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0123] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[RESTARTS   #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/e4587bd12ac5cdee6617027983084abf62a92e94/"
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

#mark[01    /    THE QUESTION][FOUR KNOWN LAYOUTS    ·    NATIVE LINUX]
#section[Can the decoder recover a lost coordinate?][A repetition guard blocked a space after the first comma in a text box. On the near layouts the model chose a newline. A block marker followed before the model supplied a number.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:14pt),above:14pt,below:12pt)[
 #tag(color:aqua)[WHAT THE ORIGINAL RETRY MISSED    /    NEAR PAGE]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr),gutter:10pt,
 ..(("223","Preferred space","Banned by repetition"),("201","One newline","Accepted as valid"),("128828","New block","Unfinished box")).map(((n,k,l))=>[
 #text(size:12pt,fill:white)[ID ]#text(size:20pt,fill:aqua)[#n] \
 #text(size:12pt,fill:white)[#k] \
 #tag(color:peach,size:8pt)[#l]
 ]))
]
The test page has two orders. We moved the second order between a near and a far position, then repeated both placements 60 points farther right. The wording stayed the same.
#topic[Two decisions to test separately]
Fable’s original rule watches a separator it inserts. We extended that watch to a newline the model chooses on its own in this specific field. At a restart, we compared the next legal token with the first option that kept the spacing horizontal.
#tbl((0.57fr,1.33fr,1.42fr,1fr),[Rule],[Watch],[On restart],[Cases],
[A],[None],[No retry],[All],
[F],[Edited whitespace],[Next survivor],[All],
[T],[F + native newline],[Next survivor],[Near],
[R],[Edited whitespace],[Horizontal],[Far],
[G],[F + native newline],[Horizontal],[Near])
#caption[A can restore a suppressed space if the native alternative is impossible. An ordinary newline is viable at the comma, so A leaves it alone. Horizontal retries keep the repetition ban.]
#note[HOW TO READ THE COMPARISONS][Compare T with F on near pages to test the watch. Compare R with F on far pages to test the retry. Compare G with T to isolate the retry after the new watch fires. A serves as the unchanged reference.]
#pagebreak()
#mark[02    /    THE MECHANISM][ORDER 703    ·    MIDDLE PAGE]
#section[What counts as a different choice?][Two different tokens can still create the same kind of break. Token 271 spells two line feeds. Token 262 spells two spaces. Both admit a number after them. The model has to produce it.]
#topic[Candidates reached from the same scores]
#tbl((1.50fr,1.2fr,1.25fr,1fr),[Placement],[One newline],[Two newlines],[Two spaces],
[Near],[1],[10],[17],
[Inset near],[1],[9],[19],
[Far],[10],[24],[44],
[Inset far],[8],[23],[50])
#caption[These are ranks after the two guards. Smaller ranks mean a higher preference. The inset moves the order 60 points to the right. Equal scores on the inset far example were resolved by lower ID.]
#topic[Check placement against the printed page]
The printed baseline is $b$ points from the page top. Text is set at 17 points. The model emits a grid coordinate $t$ from 0 to 999 on this 1,224-point page. The upper edge must be within eight points of its target.
#boxeq[$ y_"target" = b - 0.8 times 17 quad quad y_"model" = (1224 t)/999 $]
The near pages used a baseline of 276 points and the model chose 212. On the far pages the baseline moved to 576 points and the model chose 458. A copied far value on a near page would miss by almost 299 points, even with perfect text.
#tbl((1fr,1fr,1fr,1.12fr),[Placement],[Target (pt)],[Read (pt)],[Error (pt)],
[Both near],[262.400],[259.748],[−2.652],
[Both far],[562.400],[561.153],[−1.247])
#note[WHY THE FOLLOWING TOKEN MATTERS][The first newline led to a new block. Two newlines led to “Order” before the top coordinate. Two spaces led to a number in the correct position. The reader required the whole page to pass before crediting either order.]
#pagebreak()
#mark[03    /    THE OUTCOME][PAIRED RESULTS    ·    ORDER OCCURRENCES]
#section[What recovered the page?][Every comparison kept the same repetition and page guards. On the near layouts, catching a restart helped only when the retry also changed the kind of separator.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:14pt),above:14pt,below:12pt)[
 #tag(color:aqua)[NEAR LAYOUTS   /   TWO THREE-PAGE WINDOWS]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr),gutter:10pt,
 ..(("8 / 12","Original retry","Missed the restart"),("8 / 12","Watch alone","Two newlines"),("12 / 12","Both changes","Two spaces")).map(((n,k,l))=>[
 #text(size:22pt,fill:aqua,weight:"bold")[#n] \
 #text(size:12pt,fill:white)[#k] \
 #tag(color:peach,size:8pt)[#l]
 ]))
]
#topic[How the alternatives compared]
#tbl((1.8fr,1fr,1fr,1.24fr),[Method],[Near],[Far],[Extra steps¹],
[A · Reference],[8 / 12],[12 / 12],[0 / 0],
[F · Original retry],[8 / 12],[8 / 12],[0 / 394],
[T · Extended watch],[8 / 12],[—],[394 / —],
[R · Horizontal retry],[—],[12 / 12],[— / 394],
[G · Both changes],[12 / 12],[—],[394 / —])
#caption[¹ Discarded token steps in near / far order. Each pair of retries cost 394 discarded steps and two extra prompt passes. A dash means the method was outside that comparison. A failed page loses both orders.]
On the far placements, immediate horizontal spacing in the earlier study produced the same final tokens as R without the retry. Waiting would help if a useful newline survived on a page that immediate spacing lost.
#topic[What is still open?]
These are known synthetic failures on shared pages. Separate near and far comparisons cannot establish how one rule will behave on an unfamiliar document. We did not measure a speed change.
#note(warn:true)[NEXT TEST][Test one combined rule on new layouts and on clean controls where a newline should survive. Count every original pass it loses. Compare it with immediate horizontal selection at exactly the same eligible positions.]
#plain[#linkto("docs/coordination/WP-0123/plan.md")[Comparison plan]    ·    #linkto("docs/research/WP-0123/findings.md")[Full findings]    ·    #linkto("docs/coordination/WP-0123/claims.txt")[Matched decisions]    ·    #linkto("docs/research/WP-0122/challenge.pdf")[Test pages]]
