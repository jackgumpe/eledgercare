#set document(title:"Triton arithmetic and direct transfers",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0107] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[KERNEL DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/214f4b613b405db976d5465715a705ad9a50464f/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#let blue=rgb("24588b")
#let plum=rgb("703c66")
#let hazel=rgb("8c4917")
#let pale=rgb("eff3f3")

#section[The same inputs, two different sums][Both paths passed every address control on 12 selected experts. The recovered addition orders predicted both BF16 words at all 384 sampled discrepancies on inputs from two synthetic windows.]
#topic[Where did the one go?]
#text(size:11.6pt)[Put $+2^26$ at column 0, $−2^26$ at column 32 and $1$ at column 33. Every other term is zero. The measured answer changes with the first pair of terms added.]
#let half(title, term1, term2, term3, answer, total, color) = block(width:100%,height:113pt,fill:fog,inset:8pt,{
  tag(title,color:color)
  let mid = if total==1 {pine} else {rust}
  block(width:100%,height:78pt,above:3pt,{
    blockbar(0pt,0pt,65pt,20pt,white,term1,fg:ink,sz:12pt)
    blockbar(81pt,0pt,65pt,20pt,white,term2,fg:ink,sz:12pt)
    blockbar(162pt,0pt,65pt,20pt,white,term3,fg:ink,sz:12pt)
    let ln(x,y,a,b)=place(top+left,dx:x*1pt,dy:y*1pt,line(end:(a*1pt,b*1pt),stroke:0.8pt+color))
    ln(32,20,0,6)
    ln(113,20,0,6)
    ln(32,26,81,0)
    ln(73,26,0,6)
    ln(194,20,0,38)
    ln(73,52,0,6)
    ln(73,58,121,0)
    ln(133,58,0,6)
    blockbar(40pt,32pt,66pt,20pt,color,answer,fg:white,sz:11pt)
    blockbar(100pt,64pt,66pt,20pt,mid,[Result #total],fg:white,sz:11pt)
  })
})
#grid(columns:(1fr,1fr),gutter:14pt,
  half([NATIVE SINGLETON],[$+2^26$],[$−2^26$],[$+1$],[$0$],1,blue),
  half([TRITON GRID],[$−2^26$],[$+1$],[$+2^26$],[$−2^26$],0,plum))
#caption[The native reduction cancels the large terms first. On the grid, adding one to the negative large term rounds back to the same FP32 number. The two large terms then cancel.]
#topic[The recovered orders]
#text(size:11.6pt)[An input of width $K$ is divided into stripes. Stripe $s$ of $m$ adds columns $s, s+m, s+2m, …$ in order up to $K-1$. Each addition rounds to FP32. The final value is stored in BF16.]
#tbl((95pt,1fr),[Path],[Order supported by device tests],
 [Native],[Accumulate 32 stripes. Join opposite halves at successive distances 16, 8, 4, 2 and 1.],
 [Triton grid],[Accumulate 128 stripes. Add adjacent groups of eight from left to right. Join the 16 totals at distances 8, 4, 2 and 1.])
#caption[For each path and each width (896 and 1,280), all 4,096 unseen triples agreed. The native path matched the proposed Far32 order. The grid fell outside the original eleven models. The new model matched every internal group in the inferred grid tree at both widths.]
#topic[What changed at the down projection?]
#text(size:11.7pt)[Across 2,070 rounds from two synthetic windows, changing only the down calculation gave a different result in 1,516 rounds. Changing only its input mattered in 1,009. Both tests found a difference on 753 rounds. This separates the two mechanisms and explains why fixing one stage alone may leave errors.]
#note([EVIDENCE AND LIMITS],[The original error at expert 4, slot 2, output 71 was predicted exactly. Native returned 0xbd31 and the grid 0xbd30. The evidence supports a behavioral model. The actual compiled instructions and a replacement kernel remain unverified.])
#pagebreak()
#section[Two faster ways to supply the weights][Keep the native dot products. Change how Triton selects and moves the weights. Packed copy was fastest. Direct copy removed a 420 MiB duplicate bank in the isolated memory test.]
#topic[Median microseconds per routed round]
#tbl((1.5fr,0.85fr,0.95fr,1fr,1fr),
 [Changing inputs],[Rounds],[Gather],[Packed],[Direct],
 [Short · one row],[100],[245.564],[*202.231*],[216.500],
 [Dense · one row],[571],[251.295],[*206.633*],[221.709],
 [Short · pair],[73],[527.166],[*363.061*],[397.398],
 [Dense · pair],[1,326],[527.655],[*357.175*],[394.420])
#caption[All three methods matched seven stages on 2,070 natural and 16 forced rounds. Both hybrids beat gather on every one of eight timed passes in each population. Their median paired gains exceeded the larger within-method range. One repeated example alone could not resolve packed versus direct.]
#topic[Two rows together also helped]
#text(size:11.8pt)[On dense pairs, two separate packed calls took 439.11 µs and one joint call took 357.18 µs. Direct went from 470.26 to 394.42 µs. Both gains also held on the short window. Pairing remained inconclusive for gather. Whether a proposed second row will be useful is a separate decision.]
#topic[Memory above the same starting allocation]
#let bar(label,fill,width,num)=grid(columns:(80pt,1fr,78pt),align:(left+horizon,left+horizon,right+horizon),gutter:6pt,
 text(size:11.5pt,weight:"bold",label),rect(fill:fill,width:width,height:14pt),text(size:11.3pt,num))
#block(fill:fog,width:100%,inset:10pt,above:5pt,below:4pt,{
  bar([Gather],slate,100%,[478.445 MiB])
  v(5pt)
  bar([Packed],pine,100%,[478.444 MiB])
  v(5pt)
  bar([Direct],plum,12.22%,[58.444 MiB])
})
#caption[Incremental peak Torch allocation, including both graph widths. Direct reads the original tensors with 24 fixed copy launches. Packed uses three launches against a second bank. Clocks were taken with the bank resident for all methods. The separate memory test omitted it for direct.]
#note([RECOMMENDATION],[Keep packed as the speed reference and direct as the lower-memory option. Test an explicit native-order reduction on one projection before any broader integration. These are isolated layer timings on two synthetic three-page windows, with no whole-decoder speedup established.],warn:true)
#tag[READ MORE] #h(10pt) #text(size:10.7pt)[#linkto("docs/research/WP-0107/findings.md")[Full report]   ·   #linkto("docs/coordination/WP-0107/plan.md")[Design]   ·   #linkto("docs/coordination/WP-0107/summary.json")[Measurements]   ·   #linkto("docs/research/WP-0107/recount107.py")[Reproduce]]
