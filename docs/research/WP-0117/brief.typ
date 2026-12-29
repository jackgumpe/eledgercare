#set document(title:"When the repetition guard breaks a box",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0117] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    29 DEC 2026] #h(1fr) #tag(color:slate)[SYNTAX    #counter(page).display("1")  /  3]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/5775ae98cf9caadab42d164516660c9c68ffcf9f/"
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

#mark[01    /    THE MOTION][THREE ADVOCATES    ·    SIX CHALLENGES]
#section[Should the space get a second chance?][The OCR model tried to put a space after a comma. The repetition guard blocked it, a second comma appeared, and the strict reader rejected all 22 orders on page 186. Three advocates disputed what to do next.]

#block(width:100%,fill:deep,inset:(x:14pt,y:12pt))[
  #tag(color:aqua)[RECORDED DECISION    /    PAGE 186    /    ORDER 702]
  #v(7pt)
  #text(size:14.3pt,font:mono,fill:white)[text\[56,#text(fill:peach,weight:"bold")[,] 107, 624, 140\]]
  #v(6pt)
  #text(size:11.8pt,fill:white)[Space scored 45.25. The same 34 tokens appeared on page 185 with a space right after them. That match blocked space here. Comma won at 17.375. The next survivor was newline at 14.875.]
]
The numbers describe the box around the text. After the first comma, the reader accepts whitespace before the top coordinate. It cannot accept another comma before any digits. That leaves a choice between legal continuations.
#topic[The three opening positions]
#tbl((1.0fr,2.1fr,1.25fr),
[Position],[Proposed move],[What it protects],
[*A · Restore*],[When the replacement breaks a verified box, restore the winning space once per matching context.],[The model’s preferred separator.],
[*B · Filter*],[Keep every ban. Skip impossible choices until a whole token can legally continue the header.],[The existing repetition safeguard.],
[*C · Advance*],[Keep the bans and require a valid alternative to consume at least one digit of the next number.],[Progress beyond optional whitespace.])
#caption[All three preserve valid native choices. Each must check the whole token, respect page and stop rules, and abstain if eligibility or the remaining budget is uncertain.]

#topic[The closing vote was 2–1]
The restoration advocate and the numeric advocate ranked A first. The filtering advocate held out for B. All three ranked C last after the challenges and the archived score comparison.
#note[MODERATOR’S RULING][Compare A and B from the first conflict on page 184. A gets priority if only one can run, given three earlier local successes. B cannot reach the recorded history on page 186 under its own rules. A comparison there alone would favor A’s path. No new generation ran.]
#pagebreak()

#mark[02    /    CROSS-EXAMINATION][CONSTRUCTED CASES    ·    NO NEW GENERATION]
#section[The same ban can help or hurt][The strongest objection to restoration came independently from both rivals. The very next token it blocks can be precisely the number the printed page requires.]

#topic[Round 1   ·   Is the earlier number wrong?]
#debate[B → A][Two aligned pages need top coordinate 107 again. Restoring space extends the match and blocks the only affordable spelling of 107. A legal 108 remains. A’s budget check passes even though the row has moved.]
#v(8pt)
#debate[C → A][If 107 is already the best legal number, why insert a space that prevents the model from choosing it next?]
#v(9pt)
#flex[A CONCEDES][The next ban is predictable. The correct coordinate is unknown. A limit of one exception per context cannot save the first bad decision.]

#topic[Round 2   ·   Does keeping every ban suffice?]
#debate[A → B][Reverse the example. Suppose the previous top is 964, a footer. Newline makes 964 available again. A box at 964–981 can parse and still run backwards into the next row at 149. Space would block 964.]
#v(8pt)
#debate[C → B][Let the next token be comma after either separator or number. After newline the second comma still breaks the header. After 107 the comma closes the field. B has spent its one intervention.]
#v(9pt)
#flex[B CONCEDES][Obeying the current guard says little about the next history. A legal whitespace token can leave the parser waiting for exactly the same number.]

#topic[Round 3   ·   What counts as a number?]
#debate[A → C][A box at the top edge can start at zero. The original positive-only rule would exclude the correct value.]
#v(8pt)
#debate[B → C][One token contains a space, 107 and its closing comma. The original rule rejects that complete field and could choose 9. No digits appended to 9 can produce 107.]
#v(9pt)
#flex[C AMENDS THE RULE][Accept zero, fused punctuation and every decimal digit the reader accepts. The change alters all four leading candidates. C drops its own proposal to third place.]
#pagebreak()

#mark[03    /    EVIDENCE AND DECISION][FOUR ARCHIVED FAILURES]
#section[How far down the scores must we go?][No number began in the first 128 surviving choices at any of the four failures. A search limited to two choices would also miss legal whitespace on pages 67 and 124.]

#tbl((0.52fr,0.75fr,1.32fr,1.1fr,1.1fr),
[Page], [A], [B · rank], [C initial · rank], [C revised · rank],
[67], [Space], [Newline · 10], [1 · 120,727], [#six · 42,768],
[124], [Space], [Two spaces · 6], [1 · 105,608], [#six · 23,358],
[184], [Space], [Two spaces · 2], [885 · 122,083], [#six · 37,877],
[186], [Space], [Newline · 2], [107 · 17,444], [#cjk("１０") · 6,002])
#caption[Rank 1 is the highest finite score after both guards. Space won before the ban. Each row describes one recorded decision. Page 186 already includes an earlier exception on page 184.]

#topic[A number can begin in more than one script]
C’s revised rule finds a Persian six (#six) on the first three pages and fullwidth ten (#cjk("１０")) on page 186. Appending a 7 to that ten could still produce 107. Its eventual value is unknown. The narrower rule picks 885 on page 184, which cannot become 883, the number previously observed after a space. This rules out identical output there. The correct box is still unknown.

#grid(columns:(1fr,1fr),gutter:11pt,
  flex([SPACE AT INDEX 1,995],[The next guard blocks the earlier footer top 964. It might also block a correct value in an aligned layout.]),
  flex([NEWLINE AT INDEX 1,995],[The next guard blocks nothing. The model could resume correctly, copy the footer or break the header again.],bg:apricot,color:rust))

#topic[The deciding test]
Opus challenged the original plan. On page 184, A would emit one space and B would emit two. The recorded history contains one. Only a local question about A’s path can be answered by starting at index 1,995.

After offline checks, start both rules and the native control on page 184. Let each follow its own choices through page 186. Include separate challenges where repeating the old top is correct and where it is wrong.

#note[WHAT WOULD COUNT AS RECOVERY][Require three readable pages, 138 printed lines, all 66 order occurrences in order and valid boxes, with a normal stop and no loops or extra rows. Count failed pages and abstentions. A valid box at the wrong location fails a challenge with known coordinates.]

#tag[SOURCES] #h(7pt) #text(size:10.8pt)[#linkto("docs/research/WP-0117/findings.md")[Moderator’s report] · #linkto("docs/research/WP-0117/rescue.md")[A] · #linkto("docs/research/WP-0117/survivor.md")[B] · #linkto("docs/research/WP-0117/progress.md")[C] · #linkto("docs/coordination/WP-0117/exhibits.txt")[Score evidence] · #linkto("docs/research/WP-0116/findings.md")[Prior replay]]
