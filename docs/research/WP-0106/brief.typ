#set document(title:"The competing Triton kernels",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0106] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[KERNEL DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/f921551d5ee5f71c00b9856482312e300f4aa25a/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")
#let hazel=rgb("8c4917")
#let pale=rgb("eff3f3")
#let branch(i,hdr,body,c) = block(width:100%,height:100pt,fill:pale,inset:8pt,stroke:(top:2pt+c),{
  set par(leading:0.48em,spacing:7pt)
  text(size:11pt,weight:"bold",fill:c,hdr)
  parbreak()
  text(size:10.7pt,body)
})
#section[Where did the Triton grid diverge?][Two mechanisms reproduce the same observed discrepancy. A different summation order loses a small term. Reading a neighboring zero loses it too. Start with tests that tell these apart.]

#block(width:100%, height:55pt, above:3pt, below:0pt, {
  blockbar(0pt,0pt,504pt,30pt,ink,[Preserve every checked BF16 word in the first routed layer],sz:12.8pt)
  place(top+left,dx:252pt,dy:30pt,line(end:(0pt,12pt),stroke:1pt+slate))
  place(top+left,dx:60pt,dy:42pt,line(length:384pt,stroke:1pt+slate))
  for i in range(4) {place(top+left,dx:(60+128*i)*1pt,dy:42pt,line(end:(0pt,13pt),stroke:1pt+slate))}
})
#grid(columns:(1fr,1fr,1fr,1fr),gutter:8pt,
  branch(1,[01  Find the fault],[Trace the operands. #linebreak() Cross the inputs to down. #linebreak() Check conversion separately.],pine),
  branch(2,[02  Keep native],[Copy packed data. #linebreak() Read the original tensors directly. #linebreak() Replace only one projection.],blue),
  branch(3,[03  Rebuild sums],[Match the reduction tree. #linebreak() Round an exact sum. #linebreak() Certify a result or fall back.],plum),
  branch(4,[04  Assign work],[Use separate slots. #linebreak() Share a weight tile. #linebreak() Retain weights. #linebreak() Join gate and up.],hazel))
#caption[These paths can intersect. For example, use an explicit sum for one verified projection and native arithmetic for the others. Keep the original device gather as the comparator.]

#topic[The failure occurs at both projection sizes]
#tbl((2.6fr,0.86fr,0.86fr,0.86fr),
  [First observed difference],[Short],[Dense],[Total],
  [Gate or up projection],[127],[1,534],[1,661],
  [Down, with all earlier stages equal],[31],[259],[290],
  [No difference across seven stages],[15],[104],[119],
  [*All real rounds*],[*173*],[*1,897*],[*2,070*])
#caption[The previous GPU run recorded one or two rows per round. The count excludes forced inputs and repeated split replays. All 2,070 rounds matched under the gather schedule.]

A broader test asks only whether the product entering down was identical. It was identical in *471* rounds, yet down differed in *331*. This includes the 290 above and 41 where an earlier error disappeared before down. Test down separately at input width 896, alongside gate and up at width 1,280.

#note([STRONGEST HYBRID RIVAL],[Triton could read the original weights and keep the native dot products. This could avoid a 420 MiB duplicate bank at the cost of 24 fixed copy launches. Test it against both packed copies and the proven gather.])
#caption[Scope · Evidence from two synthetic three-page windows on one RTX 5070 Ti. The previous grid was excluded from timing. The 2.53–2.97× gain measured there applies to the routed segment using gather, with no measured gain for complete generation.]
#pagebreak()
#section[Which sum matches the reference?][Eleven mathematical models predict different outcomes on twelve probes. These are CPU predictions. The native GPU order and the failed grid’s actual order are still unknown.]

#let compact(cols,..rows)={
 set text(size:10.6pt)
 let n=cols.len()
 table(columns:cols,stroke:none,inset:(x:6pt,y:4.6pt),fill:(_,y)=>if y==0{ink}else if calc.odd(y){fog}else{white},
 ..rows.pos().enumerate().map(((i,v))=>if i < n {text(fill:white,weight:"bold",v)}else if calc.rem(i,n) > 1 {text(font:mono,size:9.3pt,v)}else{v}))
}
#compact((63pt,1fr,56pt,49pt,54pt),
[Model],[Arithmetic order],[1–5],[6–8],[9–12],
[L],[Forward fold],[00010],[110],[0010],
[Rev],[Reverse fold],[11101],[001],[1101],
[Tree],[Adjacent balanced tree],[11111],[101],[0101],
[C16],[16-term chunks, fold group totals],[11110],[100],[0110],
[C32],[32-term chunks, fold group totals],[11111],[100],[0111],
[S16],[16 stripes, adjacent merge],[10010],[010],[0000],
[S32],[32 stripes, adjacent merge],[10010],[011],[0100],
[Far32],[32 stripes, half-to-half merge],[00000],[011],[0000],
[S64],[64 stripes, adjacent merge],[11011],[000],[0101],
[S128],[128 stripes, adjacent merge],[11011],[001],[0111],
[Exact],[Exact sum, one BF16 rounding],[11111],[111],[1111])
#caption[For probes 1–5 the digits 0 and 1 denote BF16 words 0xbd30 and 0xbd31. For probes 6–12 they denote positive zero and one. Any other word leaves the result unresolved.]

#topic[One test that distinguishes two plausible orders]
#boxeq[$t_0=2^26 quad t_1=-2^26 quad t_128=1 quad t_k=0 "  elsewhere"$]
#text(size:11.8pt)[Probe 6 uses exactly representable products. A forward FP32 fold cancels the large values first and returns one. With 128 stripes the unit meets the first large term and rounds away. The stripe totals then cancel to zero.]

#topic[What the next experiment needs]
#text(size:11.8pt)[Sweep every input column with exact address tags. Test BF16 rounding separately. The sums $1+2^(-8)$ and $1+2^(-7)+2^(-8)$ should give 0x3f80 and 0x3f82 under nearest-even conversion. Truncation gives 0x3f81 for the second.

Rotate the twelve probes so every output sees every probe. Read each output separately. Test shifts past column 255 and across the midpoint at 448 or 640. The subset 1, 5, 6, 8 and 9 separates these eleven models. Using all twelve detects a single flipped digit.]
#note([DECISION RULE],[Reject an order on any disagreement. An exact match earns new shifted tests and the seven-stage audit. If none fit, keep native arithmetic and investigate the missing mechanism. No new GPU run or integration has occurred.],warn:true)
#tag[READ MORE] #h(10pt) #text(size:10.7pt)[#linkto("docs/research/WP-0106/README.md")[Full study]   ·   #linkto("docs/research/WP-0106/isolation.md")[Operand tests]   ·   #linkto("docs/research/WP-0106/reduction.md")[Sum models]   ·   #linkto("docs/research/WP-0106/check.py")[CPU checks]]
