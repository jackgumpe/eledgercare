#set document(title:"When a second separator saves the page",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0121] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    30 DEC 2026] #h(1fr) #tag(color:slate)[RETRY    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/6d34aa288f3454c234b375c09493c19d9909c1f6/"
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

#mark[01    /    SELECTED SYNTHETIC REGISTERS][TWELVE SCORED RUNS]
#section[Can a retry save a broken page?][Yes. Fable’s retry recovered both pages that B lost after a newline. A simpler spacing rule made the same final choices on all four inputs. Our existing reference A still kept the most orders.]
#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:13pt))[
 #tag(color:aqua)[ORDER OCCURRENCES RETAINED    /    SAME 84 PER METHOD]
 #v(9pt)
 #grid(columns:(1fr,1fr,1fr,1fr),gutter:9pt,
 ..(("78", "Original B", "Archived"), ("82", "Fable", "Retry once"), ("82", "Horizontal", "No newline"), ("84", "Reference A", "Restore space")).map(((n,lab,kind))=>[
 #text(size:27pt,weight:"bold",fill:aqua)[#n] \
 #text(size:12.5pt,fill:white)[#lab] \
 #tag(color:peach,size:8.0pt)[#kind]
 ]))
]
#topic[Which inputs changed?]
#tbl((1.95fr,0.8fr,0.78fr,1.08fr,0.6fr),
[Three-page input],[Old B],[Fable],[Horizontal],[A],
[Aligned text],[4 / 6],[6 / 6],[6 / 6],[6 / 6],
[Text shifted down],[4 / 6],[6 / 6],[6 / 6],[6 / 6],
[Earlier shifted case],[4 / 6],[4 / 6],[4 / 6],[6 / 6],
[Dense register],[66 / 66],[66 / 66],[66 / 66],[66 / 66])
#caption[A page must parse and preserve the printed text, order, duplicates and placement. Every failed page loses all its orders. The two wide layouts share two pages. The totals count appearances, including genuine duplicates. They are unsuitable for estimating accuracy on new documents.]
#topic[How the methods differ]
*Fable* gives B one more decision. If the next token would restart an unfinished block, it rolls back and tries the next certified separator. *Horizontal* rules out a newline immediately. It can discard a newline that would have worked.
#v(4pt)
*Reference A* permits one exception to the repetition ban for the original space. On the earlier shifted case, both other approaches stopped at an uncertain token and left a malformed opening in the output.
#note[DECISION][Keep A as the reference. Preserve the retry as a tested alternative. The next useful comparison would pair a successful newline with a case where A carries a real risk of copying text.]

#pagebreak()
#mark[02    /    MECHANISM][SAME DECISION    ·    DIFFERENT FOLLOW-UP]
#section[What changed after the comma?][A text box needs four numbers. After the first comma, the repeat guard banned the preferred space. B chose a legal newline. The model then tried to start another box before finishing this one.]

#block(width:100%,fill:deep,radius:3pt,inset:(x:15pt,y:12pt))[
 #tag(color:aqua)[ONE FORK    /    ZERO-BASED POSITION 196]
 #v(5pt)
 #text(size:12pt,font:mono,fill:white,"<BLOCK>text[55,") #h(1fr) #tag(color:peach)[TOP COORDINATE DUE]
 #v(12pt)
 #grid(columns:(91pt,1fr,1fr),gutter:8pt,row-gutter:6pt,
 [#tag(color:aqua)[TRY]], [#tag(color:aqua)[SEPARATOR]], [#tag(color:aqua)[NEXT DECISION]],
 [#text(fill:white)[First]], [#text(fill:white)[Newline]], [#text(fill:peach)[Restart → cancel]],
 [#text(fill:white)[Retry]], [#text(fill:white)[Two spaces]], [#text(fill:aqua)[172 or 319 → keep]])
]
#caption[Each separator is one token. The model supplied each number. No coordinate came from the answer key.]
#topic[Did the box follow the printed order?]
#tbl((1.29fr,1.05fr,1.08fr,1.08fr), [Position], [Print target], [Fable top], [Error],
 [Aligned], [212.4 pt], [210.7 pt], [−1.7 pt],
 [Shifted], [392.4 pt], [390.8 pt], [−1.6 pt],
 [Change], [+180.0 pt], [+180.1 pt], [+0.1 pt])
#caption[The reference uses the printed baseline minus 80% of the font height. On a page 1,224 points high, normalized coordinate $t$ gives $y(t) = 1224 t / 999$ points from the top. Both absolute errors are under eight points.]
#block(width:100%,height:62pt,above:11pt,below:3pt)[
  #txt(0pt,1pt,tag[POSITION FROM TOP OF PAGE    /    PT])
  #txt(0pt,19pt,plain[Aligned])
  #txt(0pt,38pt,plain[Shifted])
  #for (y, v, color) in ((24pt, 210.7, pine),(43pt,390.8,blue)){
     place(top+left,dx:70pt,dy:y,line(length:346pt,stroke:1pt+hair))
     place(top+left,dx:70pt,dy:y,line(length:v/450*346pt,stroke:3pt+color))
     place(top+left,dx:70pt+v/450*346pt - 4pt,dy:y - 4pt,circle(radius:4pt,fill:color))
     txt(428pt,y - 5pt,tag(str(v)+" pt",color:color))
  }
]
#topic[Why check both layouts?]
Copying 172 would have put the shifted top about 182 points too high. Both pages would still have contained a valid number. Moving the same order makes a formatting success distinguishable from a placement success.
#note[THE DECISION WAS CONDITIONAL][The newline ranked 21st and second on the two inputs. The replacement ranked 44th and 12th. Every higher candidate except the rejected newline failed the original field or guard checks. An unresolved choice still stopped the search.]

#pagebreak()
#mark[03    /    INTERPRETATION][WORK    ·    LIMITS    ·    NEXT TEST]
#section[Equal outputs, different work][On these four inputs, Fable and horizontal spacing produced identical token sequences and raw text. A differed on all four. Some differences moved box edges slightly without costing an order.]
#topic[Why the retry cost more]
This prototype withheld output and rebuilt the prefix from the original page images. Each discarded run spent one image and prompt pass, then 197 token steps through the newline. The next decision exposed the restart. The block marker itself never left the provisional call.
#boxeq[$ 2 times (196 + 1) = 394 quad "discarded token steps" $]
#caption[Both approaches retained 4,029 generated tokens across the four windows. Rebuilding added about 9.8% more token steps and two discarded prompt passes. A cache that can restore the exact state might reduce that cost. The experiment measured work. It does not establish a speed ratio.]
#topic[Where the approaches can disagree]
#tbl((1.5fr,1fr,1fr),
[What follows the newline], [Fable], [Horizontal],
[A restart, spaces work], [Retries spaces], [Picks spaces],
[A correct number], [Keeps newline], [Rejects newline],
[A mistake two steps later], [Watch has ended], [Different history])
#caption[The first row happened twice. The others illustrate limits. A constructed control confirmed that keeping a useful newline can matter. We have yet to observe that advantage live.]
#note(warn:true)[SEPARATE THE NEXT QUESTIONS][One experiment could test whether a more precise byte check clears the earlier uncertainty. Another could reread an already generated duplicate opening. That changes interpretation alone and belongs on a separate scorecard. Neither approach has been applied to the results here.]
#topic[Evidence and reproduction]
#plain[One native Linux worker, four previously seen three-page inputs, three live policies and an archived B comparison. Frozen weights, repeat and page guards, and strict reader. No product adoption. \
#linkto("docs/coordination/WP-0121/plan.md")[Protocol]    ·    #linkto("docs/coordination/WP-0121/results.txt")[Counts and identities]    ·    #linkto("docs/research/WP-0121/findings.md")[Analysis]    ·    #linkto("docs/research/WP-0121/cross121.py")[Decision reconstruction]]
