#set document(title:"Eleven on a 192-page register",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0113] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[OCR TEST     /    29 DEC 2026] #h(1fr) #tag(color:slate)[LONG REGISTER    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/d6c36912b7a2b673dcb7a7c8cd646bc2f17ac0ca/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")

#mark[01    /    RESULT][192 PAGES    ·    64 WINDOWS    ·    ONE GPU]
#section[Six minutes saved, three pages rejected][Eleven kept its speed advantage on a register four times as long. Both engines produced identical raw output, including the same three errors.]

#block(width: 100%, fill: deep, inset: (x: 14pt, y: 15pt))[
  #grid(columns: (1.06fr, 1fr, 1fr), column-gutter: 6pt, ..(
    ("29.55%", "LESS TIME"), ("4.50 s", "PER PAGE"), ("24,565", "MATCHING IDS")
  ).map(z => [
    #text(size: 28pt, fill: white, weight: "bold", z.at(0)) #linebreak()
    #tag(z.at(1), color: aqua, size: 9pt)
  ]))
]
#caption[Raw capture on one loaded Linux RTX 5070 Ti. Page time is the whole-pass mean divided by 192. Each window still contains three pages. The weights and greedy decoder stayed fixed.]

#note([THE END-TO-END TEST FAILED], [Stock stopped at page 67 when the reader rejected a bounding box. The original run produced no complete document or speed comparison. A separate test saved every raw token and moved strict parsing outside both engines’ clocks.], warn: true)

#topic[Four complete raw passes, in execution order]
#let pass(name, secs, stamp, c) = grid(columns: (62pt, 1fr, 78pt), align: (left+horizon,left+horizon,right+horizon), gutter: 7pt,
  text(size: 11.8pt, weight: "bold", name),
  rect(height: 19pt, fill: fog, width: 100%, inset: 0pt)[#rect(height:19pt, fill:c, width: (secs/1300)*100%)],
  text(font:mono, size:10pt, stamp))
#pass("Stock 1",1226.836,"20m 26.8s",blue)
#v(5pt)
#pass("Eleven 1",843.359,"14m 03.4s",pine)
#v(5pt)
#pass("Eleven 2",884.919,"14m 44.9s",pine)
#v(5pt)
#pass("Stock 2",1226.446,"20m 26.4s",blue)
#caption[Bars start at zero. Eleven uses the existing Linux attention optimizations and the custom path through all eleven routed expert layers. Stock uses the original Unlimited OCR 2 runtime.]

#tbl((1.1fr, 1.2fr, 1fr, 1fr),
[Mean], [Register], [Seconds/page], [Pages/min],
[Stock], [20m 26.64s], [6.389], [9.39],
[Eleven], [14m 24.14s], [4.501], [13.33])

The two paired savings were *383.48 s* and *341.53 s*. Their mean of *362.50 s* exceeds the larger repeat spread of 41.56 s. Eleven delivered *1.419×* the raw throughput. Two pairs on one synthetic register give a local comparison.

#pagebreak()
#mark[02    /    OUTPUT QUALITY][444 ORDER OCCURRENCES    ·    429 DISTINCT CODES]
#section[What happened after a repeated order?][All 444 order occurrences survived in the raw text. Three damaged headers made 66 of those orders unusable under strict page scoring.]
#let pageRow(q) = grid(columns:(47pt, 1fr),column-gutter:7pt,align:horizon,
  tag(str(48*q+1)+"–"+str(48*(q+1)),color:slate,size:8pt),
  grid(columns:(1fr,)*48,gutter:1pt, ..range(48).map(i=>{
    let p=q*48+i+1
    let c=if (67,124,184).contains(p){rust} else if (2,23,42,62).contains(calc.floor((p - 1)/3)+1){pine} else {hair}
    rect(width:100%,height:11pt,fill:c)
  })))
#for q in range(4){ pageRow(q); v(3pt) }
#caption[Each tile represents one page. #text(fill:rust,weight:"bold")[Orange] marks the three rejects. #text(fill:pine,weight:"bold")[Green] marks the other dense pages. All 180 light pages in grey passed the strict reader.]

#topic[Four genuine repeats, four blocked continuations]
The guard prevents a 35-token sequence from recurring within 1,024 generated tokens. After a match on the previous 34 IDs, it rules out the ID that followed those IDs earlier. The matching suffix can straddle a line of text and the next box.
#tbl((0.60fr,0.77fr,1.06fr,1.00fr,1.33fr),
[Page], [Repeat], [Blocked], [Emitted], [Next box],
[4], [306], [230], [271], [Valid],
[67], [432], [Space], [Comma], [Double comma],
[124], [553], [Space], [poly], [Extra header],
[184], [677], [Space], [poly], [Extra header])
#block(width:100%,fill:apricot,inset:12pt)[
  #tag(color:rust)[PAGE 67   /   ORDER 433]
  #v(4pt)
  #text(font:mono,size:12pt)[text\[56,#text(fill:rust,weight:"bold")[,] 475, 616, 507\]#text("<FORK>")Order 433]
  #v(5pt)
  The earlier occurrence used a space after the first comma. The repetition guard blocked that space. The second comma made the box invalid.
]
#v(3pt)
*Two different scores.* All 189 usable pages matched after whitespace folding. Counting each rejected page as empty leaves 378 of 444 orders and charges 1,571 of 9,680 words as missing. The words following all field markers matched the source, even on the failed pages. That check says nothing about box validity.

#caption[Four of the fifteen repeated codes occurred twice on the same page. All eleven cross-page or cross-window pairs survived strict scoring. A repeated order alone does not imply a failure.]
#pagebreak()
#mark[03    /    DURATION AND NEXT QUESTION][MEASURED RUNTIME    ·    INFERENCE LIMITS]
#section[The advantage held in the final quarter][Eleven took 29.44% less time over the last 48 pages. The four dense groups accounted for 47% of all emitted tokens.]
#tbl((1.12fr, 1fr, 1fr, 1fr, 1.12fr),
[Pages], [Token IDs], [Stock], [Eleven], [Time saved],
[1–48], [6,130], [306.80 s], [212.99 s], [30.58%],
[49–96], [6,135], [305.77 s], [216.13 s], [29.32%],
[97–144], [6,143], [304.52 s], [214.93 s], [29.42%],
[145–192], [6,157], [304.66 s], [214.97 s], [29.44%])
#caption[Each quarter sums sixteen three-page windows and excludes time between them. Whole passes on page 1 include setup, fresh rendering, generation, checks, graph disposal and the raw join.]
#topic[What the faster path costs]
Peak sampled process memory rose from *7,482 to 12,186 MiB*. The PyTorch reserve peaked at 11,824 MiB, within the 12 GiB limit. Allocated memory returned to its starting level after both Eleven passes. The worker exited and the device lock was released.

#topic[Why the next question concerns the guard]
Let $x_j$ be the token ID at position $j$, counting from zero within a window. The notation $x_(a:b)$ includes $a$ and stops just before $b$. On page 67, two histories ending immediately after the first comma agree exactly.

#boxeq[$ x_(371:405) = x_(413:447) quad "and" quad x_405 = 223 quad ("space") $]

The 34 IDs match, so the guard forbids ID 223 at position 447. The emitted ID was 14, a comma. Replaying the original rule confirms the exclusion. The unmasked token scores were never saved.

#note[SMALLEST NEXT CHECK][Compare the token scores immediately before masking at the four recorded prefixes. A leading space would support a direct effect. A different leading token would point to another cause. Keep page 4 as the valid comparison.]

#caption[Evidence and methods   ·   #linkto("docs/research/WP-0113/findings.md")[Full report]   ·   #linkto("docs/coordination/WP-0113/mechanism.json")[Guard trace]   ·   #linkto("docs/research/WP-0113/register.pdf")[Synthetic register] #linebreak()
WP-0113   /   Findings revision d6c36912b7a2   /   No model or product changes.]
