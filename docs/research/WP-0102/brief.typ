#set document(title:"Where should the OCR decoder stop waiting?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0102] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[SYNCHRONIZATION     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/2750bca20bc5854e74b9ded1ee2c46ba5e18f842/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#mark[01    /    DESIGN CHOICES][UNLIMITED OCR 2    ·    OFFLINE STUDY]
#section[Where should the decoder stop waiting?][Start by checking whether the CPU can safely reuse a position it already knows. On one dense three-page request, that could remove 33,150 repeated reads of position values from the GPU.]

#topic[Seven synchronization designs]
#tbl((1.33fr,0.84fr,2.73fr),
 [Approach], [Difficulty], [Opportunity and risk],
 [Reuse the position], [Low], [Keep the original entry check. Reuse the number across twelve layers only if it cannot change.],
 [Start lookup early], [Low], [Search the emitted IDs before checking the next input. Little work may be available to hide.],
 [Collect checks], [Medium], [Save the values on the device and verify once. Any intermediate failure must stay contained.],
 [Pair expert counts], [Medium], [Bring two routing lists back together. Mixing up the lists can send a row to the wrong expert.],
 [Replay fixed work], [Med–high], [Use one CPU launch for a fixed GPU sequence. Include capture, copies and cleanup.],
 [Route on the GPU], [High], [Choose and run the experts on the device. Preserve the numerical order of their outputs.],
 [Read two choices], [Very high], [Compute both answers privately. One wrong guess can waste a full vocabulary projection.])
#caption[Difficulty reflects implementation and proof burden. None has a measured GPU gain in this study.]

#topic[What changed our priorities?]
In six CPU replays, the dense window’s 1,897 searches took a median of 73 ms in total. Prediction had lost 13.112 seconds per request. Even perfect overlap would recover just 0.56% of that gap at the replay cost.

Fable recommends adding reads to serial decoding to estimate their cost first. The three other investigators favor testing removal directly, once safe. I favor removal because a wait can affect the two schedules differently.

#note[SAFETY CHECK   /   BEFORE A LIVE COMPARISON][A temporary change to the position can leave the cache length correct. In our CPU examples, a cached number missed all 25 injected changes. Independent copies caught all 25. Reuse requires showing that the real path cannot make the offending write.]
#pagebreak()
#mark[02    /    A WORKED MODEL][ILLUSTRATION   ·   NO NEW DEVICE RUN]
#section[Where does the wait go?][Two identical 510 µs waits can yield very different savings. Removing a read helps most when it lets the CPU prepare the next launch while the GPU is still busy.]

#topic[One queue, two possible schedules]
Suppose the GPU has $w$ microseconds of work left. The read itself takes an additional $r$. The CPU needs $a$ to prepare the next launch, then the GPU takes $g$ to run it. If the CPU can safely reuse the value, it can start preparing immediately.
#boxeq[$ T_"read" = w + r + a + g quad quad T_"reuse" = max(w,a) + g $]

#let stripe(title, y, w, c, label, value) = {
  txt(0pt,y + 2pt,tag(title, color: slate, size:8.6pt))
  blockbar(96pt,y,w,18pt,c,label,sz:9.4pt)
  txt(414pt, y + 1pt,plain(value))
}
#block(width:100%, height:86pt,above:13pt,below:6pt,{
 stripe([WITH READ], 0pt,302pt,ink,[Both cases], [1,510 µs])
 stripe([CASE A], 31pt,200pt,pine,[Substantial overlap], [1,000 µs])
 stripe([CASE B], 62pt,298pt,rust,[Wait moves to the next dependency], [1,490 µs])
})
#caption[Both examples use $w=500$ and $r=10$ µs. In A, $a=500$ and $g=500$ µs. In B, $a=10$ and $g=990$ µs. The CPU can start preparing 510 µs earlier in both cases. The request saves 510 µs in A and just 20 µs in B.]

#topic[What would close the measured gap?]
The previous dense test lost 13.112 seconds per request on average. Its 1,326 attempts made 25 extra position reads each. If changing just those reads closed the entire gap, the required net saving per read would be
#boxeq[$ (13112 "ms") / (1326 times 25) approx 0.396 " ms" = 396 " µs" $]
The short window needs 463 µs per read. These are targets calculated from complete paired requests. Actual time saved per read remains unknown.

#note[THE DECISIVE COMPARISON][Hold the guesses fixed and verify all retained results. Compare the revised verifier to both the old verifier and serial decoding. Time through final cleanup and count every rejection. A faster verifier can still lose to serial.]
#plain[#linkto("docs/research/WP-0102/README.md")[Design comparison] #h(15pt) #linkto("docs/research/WP-0102/check.py")[Offline checks] #h(15pt) #linkto("docs/research/WP-0101/findings.md")[Measured baseline] #h(1fr) WP-0102 · December 2026]
