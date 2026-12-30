#set document(title:"When a repeated order breaks an OCR box",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0118] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[BOX RECOVERY    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/d36df0bc6a594a9efed2f44aa3ed4cd4967a4148/"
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

#mark[01    /    THE DECISION][NINE REQUESTS    ·    THREE INPUTS]
#section[Both rules recovered all 66 orders][Unlimited OCR 2 returned the text, but a single malformed box caused the reader to reject page 184. Two different choices at the same comma recovered all three pages.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:aqua)[ORIGINAL WINDOW    /    PAGES 184–186    /    ORDERS RETAINED]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr),gutter:12pt,
 ..(("44", "Native", peach), ("66", "A  ·  Restore", aqua), ("66", "B  ·  Filter", aqua)).map(((n,lab,c))=>[
 #text(size:29pt,weight:"bold",fill:c)[#n]#text(size:14pt,fill:white)[ \/ 66] \
 #text(size:12pt,fill:white)[#lab]
 ]))
 #v(6pt)
 #text(size:11.5pt,fill:white)[Both treatments recovered 138 of 138 printed lines, including both copies of orders 677 and 701. Native retained 92 lines.]
]
#v(4pt)
The decoder’s repetition guard can mistake a legitimate duplicate order for a loop. When it blocks the space after a comma, the replacement can make the whole box unreadable. We tested two rules on the original pages and on two new synthetic layouts.

*Give A the next test.* A restores a space when blocking it would break a verified box header. B preserves the ban and looks for the highest-ranked legal alternative. On a fresh page where an order moved, A placed it correctly. B encountered an uncertain token and kept the malformed output.
#topic[How many pages passed every check?]
#tbl((1.6fr,.8fr,.85fr,.8fr,2.1fr),
 [Input],[Native],[A],[B],[Deciding observation],
 [Original],[2 / 3],[*3 / 3*],[*3 / 3*],[Different paths, same text],
 [Aligned],[2 / 3],[2 / 3],[2 / 3],[Two orders in one box],
 [Moved],[2 / 3],[*3 / 3*],[2 / 3],[B stopped at rank nine],
)
#caption[Every request stopped normally. A pass required ordered literal text, actual repeat counts and registered boxes. No extra order or tested loop appeared. The two short inputs share two page images. The dense trial checked left, top and bottom. The paired layouts checked all four edges. These counts describe fixed cases.]
#note[THE REMAINING RISK][On all three occasions when A restored a space, the number it blocked next was already losing. We still need to see what happens when that number is the correct one and the model prefers it.]
#pagebreak()

#mark[02    /    THE MECHANISM][ORIGINAL WINDOW    ·    INDEPENDENT HISTORIES]
#section[One space, two different futures][At the first conflict all three requests had identical histories and scores. The leading token was a space. Blocking it left the word “poly” where the top coordinate should begin.]

#tbl((1.5fr,1.6fr,2.45fr),
[After the comma],[Page 184 · step 864],[Page 186 · step 1995],
[Native],[“poly” · invalid],[Different history],
[*A* · one space],[Restore ID 223],[Restore ID 223 again],
[*B* · two spaces],[Select ID 262],[No matching ban],
)
#caption[Steps count generated IDs from zero. Both rules emitted 2,887 IDs. They differed in 57 positions. Equal order counts do not mean identical markup.]
#topic[What the guard recognized]
The guard compares the last 34 token IDs with earlier sequences. When they occur again within its 1,024-ID window, the previous continuation gets barred. A perfect match is required. Compare the contexts before the earlier footer and the later order.
#block(width:100%,fill:fog,inset:(x:13pt,y:12pt),radius:3pt)[
  #let strip(label,n,c)=grid(columns:(90pt,1fr,52pt),gutter:6pt,align:horizon,
    tag(label,color:c),
    grid(columns:(1fr,)*34,gutter:1.4pt,
      ..range(34).map(i=>rect(width:100%,height:15pt,radius:1pt,fill:if i==32 and n==33 {rust} else {c}))),
    align(right,tag(str(n)+" / 34",color:c)))
  #strip("A   MATCH",34,pine)
  #v(7pt)
  #strip("B   NO MATCH",33,blue)
  #v(8pt)
  #plain[On B’s path the earlier left coordinate was 57 and the new one was 56. That one different ID, shown in orange, prevented the ban. A had 56 in both places.]
]
#topic[A changed one decision on the earlier failed path]
A matched the earlier failed replay through 1,995 tokens and the full score vector at the next step. The space scored 45.25. Blocking it left a second comma at 17.375. Restoring it let the model choose 107 as the next top.
#boxeq[$"distance" = 1995 - 1909 = 1996 - 1910 = 86$]
#caption[After restoration both contexts shifted by one, so the guard barred the old footer top, 964. It scored only 8.8125. The preferred 107 scored 42.5 and would have won anyway.]
#v(3pt)
#plain[One further difference matters for downstream use. B changed the heading level on page 185 from 1 to 2. The title words were correct. These pages have no reference level to settle which tag is preferable.]
#pagebreak()

#mark[03    /    THE CHALLENGE][MATCHED WINDOWS    ·    ORDER 703]
#section[The box that never opened][Moving just one order down 180 points exposed a second failure mode. On the aligned page the model combined two orders. No syntax rule saw a separate header to repair.]
#let pair(label,a,b,c)=block(width:100%,fill:fog,radius:3pt,inset:11pt)[
  #tag[#label]
  #v(7pt)
  #box(width:100%,height:122pt)[
    #txt(0pt,0pt,tag("PRINTED",color:slate))
    #txt(111pt,0pt,tag("RETURNED",color:slate))
    #let band(x,start,stop,color,label)=blockbar(x,17pt+(start - 100)*0.35pt,98pt,(stop - start)*0.35pt,color,label,sz:8.7pt)
    #band(0pt,112.4,149.4,blue,[701])
    #band(0pt,a,a+37,blue,[703])
    #if b==none {
      band(111pt,111.495,203.387,rust,[701 + 703])
    } else {
      band(111pt,111.495,153.153,pine,[701])
      band(111pt,b,383.495,pine,[703])
    }
  ]
  #text(size:11pt,fill:slate)[#c]
]
#grid(columns:(1fr,1fr),gutter:12pt,
  pair("ALIGNED    /    ALL RULES",162.4,none,[All six orders were readable. One pair shared a box, so the page failed.]),
  pair("MOVED    /    A",342.4,340.613,[Order 703 began at 340.613 points. The target top was 342.4 points.]))
#caption[Vertical position and height are drawn to the same scale. Widths are schematic. Both windows had 18 printed lines and six order occurrences.]
#topic[B stopped at an uncertain byte]
On the moved page, a new ban left a parenthesis in the header. B ruled out eight candidates. Rank nine decoded to an uncertain fragment. B abstained, and the strict reader withheld two orders. A restored the space and recovered all six.
#v(4pt)
Afterward, the tokenizer showed that the ninth candidate was byte #text(font:mono,size:10.5pt)[0x82]. It can continue a UTF-8 character but cannot begin one after this comma. Rank ten was a newline. Its continuation remains untested.
#v(4pt)
A’s next choice was 278 on a 0–999 grid. The page is 1,224 points high, so the error relative to the expected top was
#boxeq[$278 times 1224/999 - 342.4 approx -1.787 " points."$]
#note[NEXT TEST    /    KEEP THE TWO ORDERS SEPARATE][Increase the gap in both layouts. Verify separate headers and a genuine repeated coordinate in native output before comparing A and B again.]
#v(2pt)
#plain[#linkto("docs/coordination/WP-0118/plan.md")[Protocol]    ·    #linkto("docs/coordination/WP-0118/review-points.txt")[All nine histories]    ·    #linkto("docs/coordination/WP-0118/boxes.tsv")[Every box]    ·    #linkto("docs/coordination/WP-0118/boundary.txt")[Byte check]    ·    Synthetic pages only]
