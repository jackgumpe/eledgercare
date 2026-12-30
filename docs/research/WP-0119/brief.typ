#set document(title:"Repeated coordinates and OCR recovery",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0119] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[BOX RECOVERY    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/dfccf3c96d8c57ef2cb1d0c416e0eb2f70538c35/"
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
#let debate(letters,body)=grid(columns:(62pt,1fr),gutter:6pt,align:(left+top,left+top),
  tag(letters,size:9.4pt),
  block(width:100%,{ set par(leading:0.42em); text(size:12.1pt,body) }))
#let cjk(textval)=text(font:"Noto Sans CJK SC",textval)
#let six=text(font:"DejaVu Sans", "۶")

#mark[01    /    THE RESULT][TWO LAYOUTS    ·    SIX REQUESTS]
#section[One space saved the second page][The model saw a legitimate repeat in a synthetic register. Restoring a single space kept all six orders in each layout. A second rule allowed a newline and lost two orders each time.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:aqua)[ORDERS RETAINED    /    SAME RESULT ON EACH THREE-PAGE LAYOUT]
 #v(10pt)
 #grid(columns:(1fr,1fr,1fr),gutter:12pt,
 ..(("4", "Native", peach), ("6", "A  ·  Restore space", aqua), ("4", "B  ·  Filter choices", peach)).map(((n,lab,c))=>[
 #text(size:29pt,weight:"bold",fill:c)[#n]#text(size:14pt,fill:white)[ \/ 6] \
 #text(size:12pt,fill:white)[#lab]
 ]))
 #v(7pt)
 #text(size:11.5pt,fill:white)[Only A kept both copies of order 701 and the following order 703. All six requests finished normally. The strict reader rejected four second pages.]
]
#topic[What the pair tests]
We widened the gap between orders so the model could draw a separate box around order 703. In one version, its top aligned with an earlier box. In the other, we moved that order down 180 points. The wording stayed the same. The first and last pages were identical across the two versions.
#tbl((1.2fr,1fr,1fr,1.7fr),
[Rule],[Lines],[Pages],[Page 2 outcome],
[Native],[12 \/ 18],[2 \/ 3],[Malformed box],
[A · Restore],[18 \/ 18],[3 \/ 3],[All boxes passed],
[B · Filter],[12 \/ 18],[2 \/ 3],[Unfinished box])
#caption[Counts are per three-page input. A rejected page earns no credit, even when its raw text contains the missing orders. Each rule ran once per input on native Linux.]
#topic[Why one missing space matters]
The next box began with #text(font:mono,size:11pt,"<BLOCK>text[55,"). The model wanted a space after the comma. The native repetition guard blocked it and let words or punctuation enter a numeric field. A restored the space at that one decision. B kept the ban and searched for another legal way to continue.
#note[DECISION    /    KEEP A AS THE EXPERIMENTAL BASELINE][A preserved the page even when the repetition guard suppressed the preferred coordinate. We can now measure the size of that displacement. These paired examples establish a mechanism. They do not estimate general accuracy or throughput.]
#pagebreak()

#mark[02    /    THE COORDINATE][RULE A    ·    ALIGNED PAGE]
#section[The top coordinate shifted by 1.225 pt][At token position 196 the last 34 token IDs matched an earlier sequence. The guard banned the space that followed it. Restoring the space shifted the same match one position forward.]
#boxeq[$196 - 70 = 197 - 71 = 126$ #h(13pt) #plain[positions apart]]
The gap stayed inside the 990-step limit. At position 197 the guard now barred the earlier top, 172. On the aligned page, 172 led with a score of 35.0. The model emitted 171, which scored 33.5.
#topic[Where those values fall on the page]
The reader maps a grid coordinate $t$ to $y(t) = 1224 t \/ 999$ points from the top. The nominal top is 212.4 points. A difference of up to 8 points is allowed in either direction.
#block(width:100%, fill:fog, inset:12pt, radius:3pt)[
 #box(width:100%,height:103pt)[
  #txt(8pt,0pt,tag("TOP EDGE  /  ACCEPTABLE RANGE IN POINTS",color:slate))
  #blockbar(20pt,48pt,440pt,10pt,rgb("a6d9cd"),[])
  #blockbar(239pt,30pt,2pt,30pt,deep,[])
  #txt(246pt,21pt,tag("212.4   reference",color:deep))
  #blockbar(159.6pt,33pt,2pt,26pt,rust,[])
  #txt(63pt,21pt,tag("171   returned",color:rust))
  #blockbar(193.3pt,47pt,2pt,32pt,blue,[])
  #txt(145pt,83pt,tag("172   preferred",color:blue))
  #txt(6pt,65pt,tag("204.4",color:slate))
  #txt(432pt,65pt,tag("220.4",color:slate))
 ]
]
#tbl((1.55fr,1fr,1fr,1fr),
[Aligned page],[Grid],[Top in pt],[Error in pt],
[Preferred],[172],[210.739],[−1.661],
[Returned],[171],[209.514],[−2.886])
#caption[Both tops fit the band. A completed the box with 171 and passed all four edge checks. The alternative path remains untested beyond this position.]
#note[CONTROL    /    MOVE THE ORDER DOWN 180 POINTS][On the moved page, 172 already trailed the leaders. The guard left the winning choice unchanged. The model emitted 319, placing the top at 390.847 points against a reference of 392.4. Copying 172 would have missed by 181.661 points.]
#v(4pt)
#plain[Simply permitting 172 would shift the match again. On that hypothetical path, the guard would block a comma next. We can compute the ban from recorded IDs, but we do not know which symbol the model would then prefer.]
#pagebreak()

#mark[03    /    THE RESTART][RULE B    ·    BOTH LAYOUTS]
#section[A legal newline can leave a box open][B respects the ban on spaces and searches for a legal alternative. A newline can separate coordinates. The next choice determines whether the model finishes the field.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:aqua)[ALIGNED PAGE    /    EXCERPT AFTER THE NEWLINE]
 #v(10pt)
 #text(font:mono,fill:peach,size:11.5pt)[\<BLOCK\>text\[55,] \
 #text(font:mono,fill:white,size:11.5pt)[\<BLOCK\>text\[55, 172, 606, 206\]\<FORK\>Order 703 …]
 #v(8pt)
 #text(size:11.7pt,fill:white)[The second line contains 172, A’s preferred top. The first line still needs a number. Opening a new block leaves a fragment that invalidates the whole page.]
]
#tbl((1.3fr,1.5fr,1.6fr,1.4fr),
[Layout],[Newline rank],[Newline score],[Restart score],
[Aligned],[21],[11.5],[16.75],
[Moved],[2],[17.0],[16.5])
#caption[Ranks count all unbanned choices. The newline was the first certified survivor at position 196. At 197, a fresh block won on both paths with no repetition ban. Scores at different positions refer to different decisions.]
#topic[Why a byte fix alone would fall short]
On an earlier input B stopped at an ambiguous byte. With a verified complete character before it, hexadecimal 82 cannot start a UTF-8 character. Passing over that token would expose a newline. The same byte can be valid inside a character, so the boundary matters.
#v(3pt)
#plain[Independent CPU checks found zero disagreements in 1,362,428 calls. The byte study stayed offline. Neither new failure involved a byte abstention.]
#topic[Two places to check for a digit]
The independent reviewer pointed out that the reader allows a digit immediately after the comma. At 196 the space ban still applies. By 197 it has expired. Intervening after the newline would change a decision the repetition guard left alone.
#note[NEXT TEST    /    REPLAY THE TWO SAVED DECISIONS][Check for a viable digit at the original conflict first. Test the recorded post-newline choice separately. Never join those two paths. Abstain on an uncertain higher choice and retain valid A controls. A viable digit would still need a fresh test through the end of the page.]
#plain[#linkto("docs/coordination/WP-0119/plan.md")[Protocol]   ·   #linkto("docs/coordination/WP-0119/review-points.txt")[Six histories]   ·   #linkto("docs/coordination/WP-0119/shift.txt")[Coordinate check]   ·   #linkto("docs/research/WP-0119/bytes.md")[Byte study]]
