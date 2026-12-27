#set document(title:"Can another core prepare the repeat mask in time?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0098] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[SCHEDULING    /    27 DEC 2026] #h(1fr) #tag(color:slate)[LIVE DIAGNOSTIC     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/b499f4336b1a9d8275a5789d61c591db8987847f/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let costrow(label, x, value, c) = {
  grid(columns: (94pt, 1fr, 68pt), column-gutter: 9pt, align:horizon,
  text(size:11.7pt, weight:"bold")[#label],
  block(height: 13pt,width: 100%, fill:fog, inset:0pt,
    block(height: 13pt,width: x * 100%,fill:c)),
  align(right,text(size:11.7pt,weight:"bold")[#value]))
  v(5pt)
}
#mark[01   /   LIVE CAPABILITY][RTX 5070 Ti    ·    6 SYNTHETIC PAGES PER METHOD]
#section[The helper was ready in time][A separate CPU process prepared the repeat mask while the main thread ran the next OCR step. On every measured decision after prefill, the main thread found the reply waiting.]

#block(fill:deep,width:100%,inset:14pt,{
  set text(fill:white)
  grid(columns:(1fr,1fr,0.9fr),gutter:10pt,
     [#tag(color:aqua)[EARLY REPLIES READY] #linebreak() #text(size:21pt,weight:"bold")[3,088 / 3,088]],
     [#tag(color:peach)[LATE REPLIES READY] #linebreak() #text(size:21pt,weight:"bold")[0 / 3,088]],
     [#tag(color:aqua)[OUTPUTS MATCHED] #linebreak() #text(size:21pt,weight:"bold")[10 / 10]])
  v(6pt)
  text(size:11pt)[Early and late ran the same scan. The difference was when the main thread sent the work.]
})
#topic[Main-thread time spent on the repeat check]
#plain[Pages 4–6  ·  2,878 decisions after prefill  ·  total observed milliseconds]
#v(6pt)
#costrow([Late helper],1,[905.478 ms],rust)
#costrow([Inline scan], 566.737/905.478,[566.737 ms],slate)
#costrow([Early helper],197.709/905.478,[197.709 ms],pine)
#costrow([Rolling index],53.329/905.478,[53.329 ms],ink)
#v(4pt)
#plain[Pages 25–27  ·  210 decisions after prefill  ·  separate scale]
#v(6pt)
#costrow([Late helper],1,[31.357 ms],rust)
#costrow([Inline scan],7.475/31.357,[7.475 ms],slate)
#costrow([Early helper],12.496/31.357,[12.496 ms],pine)
#costrow([Rolling index],3.452/31.357,[3.452 ms],ink)

#caption[Each panel uses its own longest bar as the maximum. Bars include sending and collecting the helper’s answer. They exclude process startup, shutdown, final logging and the rest of OCR. The native reference had no separate repeat timer. #linkto("docs/research/WP-0098/findings.md")[Study and all controls.]]

#note[WHAT CHANGED][On dense pages the early helper used 369 ms less main-thread time than scanning inline. On short pages its handoff cost more than the scan. Updating a rolling index used the least main-thread time in both observations.]
#plain[CPU scheduling was unrestricted. Timestamps show when the helper completed and when the main thread asked. They cannot identify the physical cores or prove overlap with specific GPU kernels.]

#pagebreak()
#mark[02   /   INTERPRETATION][ONE REQUEST PER METHOD AND WINDOW]
#section[Did the page finish sooner?][The dense early-helper request finished 359 ms later than the inline request. That request took longer even though the main thread spent less time handling the repeat check.]

#tbl((2.1fr,1fr,1fr), [Complete request],[Pages 4–6],[Pages 25–27],
[Original repeat function],[114.313 s],[8.770 s],
[Late helper],[114.724 s],[8.802 s],
[Early helper],[113.881 s],[8.779 s],
[Inline scan],[113.523 s],[8.779 s],
[Rolling index],[113.538 s],[9.456 s])
#caption[Each duration includes rendering, graph setup, the model request, helper lifetime when used, parsing and synchronized output storage. The model was loaded. Rounding hides a 0.288 ms short-window difference. #linkto("docs/coordination/WP-0098/summary.json")[Full precision.]]

#topic[Where did the earlier start go?]
Let $I$, $C$ and $H$ be the inline, late-helper and early-helper request durations in milliseconds, each taken from the same block. Subtract the late helper’s extra cost from the time recovered by sending early. A positive result favors the early helper.
#boxeq[$ I-H=(C-H)-(C-I). $]
On pages 4–6 the two right-hand differences were 842.753 ms and 1,201.269 ms, leaving $-358.516$ ms. Sending early moved work to just after a synchronized choice. The inline scan may already have fit under pending device work. Ordinary variation and run order could also account for the difference. A single observation cannot discriminate these explanations.

#note[DECISION][Keep the accepted Linux reference. Use the rolling index as the host control in any future comparison. Next, give a two-position decoder one correct guess and one wrong page marker. Verify that the output and internal state recover before timing it.]
#caption[All 15,450 choices matched stock through stop. All observed ban sets were empty. Positive masks were tested on the CPU. Each reconstructed 48-page register used six live and 42 saved pages. #linkto("docs/research/WP-0098/evidence/return.json")[Return check] #h(5pt) · #h(5pt) #linkto("docs/research/WP-0097/amendment.md")[Next decoder experiment.]]
