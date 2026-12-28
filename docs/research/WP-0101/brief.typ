#set document(title:"Can the OCR decoder predict from its own text?",author:"eLedgerCare Research",date:none)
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
#let plain(body) = text(size: 10.5pt, fill: slate, body)
#let caption(body) = block(width: 100%, above: 5pt, below: 10pt, {
  set par(leading: 0.42em)
  plain(body)
})
#let topic(body) = block(above: 18pt, below: 9pt, text(size: 14pt, weight: "bold", fill: pine, body))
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
  table(columns: cols, stroke: none, inset: (x: 7pt, y: 8pt),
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0101] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[PREDICTIVE DECODING     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/912ab785db1065c8486a813d9343b809f692739f/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#mark[01    /    RECOVERY][UNLIMITED OCR 2     ·     TWO SYNTHETIC WINDOWS]
#section[Can the decoder reuse its own text?][On the dense window, the model accepted 981 guesses from its earlier output. That eliminated 981 decoding rounds, yet each layer still processed 345 extra positions.]

#topic[How one guess changes the next two choices]
The decoder looks for an earlier copy of the last two to eight token IDs among the most recent 1,024 it emitted. It picks the longest match, preferring the latest one, and proposes the ID that came next. Without a match it takes one ordinary step. We tried requiring one known follower or two before guessing. Both rules made identical guesses here.

#block(width: 100%, height: 77pt, above: 12pt, below: 3pt, {
  txt(0pt, 4pt, tag[CORRECT])
  blockbar(85pt, 0pt, 162pt, 21pt, pine, [Process the current ID])
  blockbar(250pt, 0pt, 162pt, 21pt, pine, [Keep the guessed row])
  txt(422pt, 4pt, plain[2 choices])
  txt(0pt, 31pt, tag(color:rust)[WRONG])
  blockbar(85pt, 27pt, 162pt, 21pt, pine, [Process the current ID])
  blockbar(250pt, 27pt, 162pt, 21pt, rust, [Discard the guessed row])
  txt(422pt, 31pt, plain[1 choice])
  txt(0pt, 58pt, tag(color:slate)[NO GUESS])
  blockbar(85pt, 54pt, 162pt, 21pt, slate, [Process the current ID])
  txt(422pt, 58pt, plain[1 choice])
})
#caption[Each colored box costs one position per layer. A correct guess lets the model reuse the second row to choose the following ID. The model still checks every choice in order.]

#tbl((1.24fr, 1fr, 0.85fr, 0.74fr, 0.95fr, 0.93fr, 0.9fr),
  [Window], [No guess], [Guesses], [Kept], [Dropped], [Rounds], [Rows],
  [Short], [100], [73], [37], [36], [173], [246],
  [Dense], [571], [1,326], [981], [345], [1,897], [3,223])
#caption[One request per row. Serial decoding used 210 and 2,878 rounds respectively, with one row per round in each of 12 layers. These counts exclude the 827-position prompt and include the stop decision.]
Start with $D$ serial steps. Each of the $H$ hits saves a round. Each of the $X$ discarded guesses adds a row.
#boxeq[$ "Rounds" = D - H quad quad "Rows per layer" = D + X $]

#topic[Could the decoder recover and guess again?]
On the dense window, 155 of the 158 guesses made immediately after a miss were correct. At choice 1,919 the model rejected a guess and chose a page break. One step later it accepted a fresh guess on the new page. The longest streak was 14 hits. At the end it chose to stop and discarded the pending guess.

#note[WHOLE-WINDOW CHECKS PASSED][Two serial runs and both prediction rules agreed on every output ID, every checked score and every retained hidden row. The cache, routing and page state agreed at 39 selected positions across the two windows. Full state between checkpoints remains unverified.]
#pagebreak()
#mark[02    /    REQUEST TIME][RTX 5070 Ti    ·    NATIVE LINUX    ·    BF16]
#section[Did fewer rounds save time?][Prediction was slower in five of six pairs. The median paired increase was 11.45% on the short window and 10.91% on the dense one, even with 74% of dense guesses correct.]
#tbl((1fr, 1.15fr, 1.05fr, 1.12fr, 1fr),
  [Window], [First run], [Serial (s)], [Predictive (s)], [Change],
  [Short], [Serial], [9.481], [10.676], [+12.61%],
  [Short], [Predictive], [11.426], [11.045], [−3.33%],
  [Short], [Predictive], [9.565], [11.115], [+16.21%],
  [Short], [Serial], [9.858], [10.871], [+10.28%],
  [Dense], [Serial], [119.969], [132.166], [+10.17%],
  [Dense], [Predictive], [120.317], [134.343], [+11.66%])
#caption[Wall time runs from image rendering through synchronized cleanup. Both arms keep the observers and guards. These runs omit the expensive tensor hashes. The six pairs reuse the same two windows, each with three synthetic pages. They cannot establish performance on new documents.]

#topic[How cheap must a two-row attempt become?]
Write $B$ for the number of guesses, $H$ for hits and $c$ for the cost of one serial step. The $B$ attempts replace $B+H$ serial steps. Assume costs are constant, each attempt takes time $q$ and all other costs stay fixed. To save time we need $B q < (B+H)c$.
#boxeq[$ q/c < 1 + H/B quad quad #text(fill: pine)[Short] thin 1.51 quad quad #text(fill: pine)[Dense] thin 1.74 $]
Two full serial steps would cost $2c$. This verifier shares some arithmetic, including normalization. Attention and expert operations still run once per physical row. A hit avoids a separate round but keeps both rows. On the dense window, the pair would have to save over 13% compared with two full steps, before paying for any additional overhead.

#note[NEXT EXPERIMENT   /   HOLD THE PREDICTIONS FIXED][The verifier reads the same device position back to the CPU 25 extra times per attempt. Reuse the position already checked on entry and keep the layer checks. Repeat the paired comparison. If time barely moves, focus on sharing attention or expert work. We counted 33,150 extra reads per dense request. How much time they cost remains open.]
#v(2pt)
#plain[#linkto("docs/research/WP-0101/findings.md")[Study and evidence] #h(15pt) #linkto("docs/coordination/WP-0101/summary.json")[Measurements] #h(15pt) #linkto("docs/coordination/WP-0101/plan.md")[Protocol] #h(1fr) WP-0101 · December 2026]
