#set document(title:"Where can two rows share work?",author:"eLedgerCare Research",date:none)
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
  header: [#tag[eLedgerCare   /   SYSTEMS RESEARCH] #h(1fr) #tag(color:slate)[NATIVE LINUX   ·   WP-0104] #v(-1pt) #paperline()],
  footer: context [#paperline() #v(-1pt) #tag[DECODING    /    28 DEC 2026] #h(1fr) #tag(color:slate)[TWO-ROW DESIGN     #counter(page).display("1")  /  2]])

#let pin = "https://github.com/jackgumpe/eledgercare/blob/4bbb027fc8982f8c4296b4b486167b80f5523ff5/"
#let linkto(path, body) = link(pin + path, body)
#let section(title, subtitle) = [= #title
#intro[#subtitle]]

#section[Where can two rows share work?][The predictor tries a second token while checking the current one. Six branches could change the cost. The team proposes testing rival mechanisms on the same inputs before choosing a default.]

#let branch(no, name, textbody, color:pine) = {
  block(width:100%,above:3pt,below:9pt,{
    set par(leading:0.44em)
    grid(columns:(22pt,115pt,1fr),gutter:10pt,
      align(center,tag(no,color:color)),text(size:12.3pt, weight:"bold",fill:color,name),
      text(size:12pt,textbody))
  })
}
#let root(title)=block(width:100%,fill:fog,inset:(x:9pt,y:6pt),above:10pt,below:8pt,tag(title,color:ink))
#root[IF BOTH ROWS USE THE SAME WEIGHTS]
#branch([01],[Fixed networks],[Pair the dense and shared feed-forward layers. Compare against pairing only the input projections for attention. Both expose shared weights even when the rows choose different routed experts.])
#branch([02],[Routed experts],[Place calls to common experts side by side. Then batch just those inputs. If batching changes rounding, test one weight tile with independent accumulators.])
#root[IF DISPATCH OR DATA MOVEMENT IS EXPENSIVE]
#branch([03],[GPU scheduling],[Compare paired host returns with one twelve-slot GPU grid and two six-slot grids. Test disjoint routes. Give the same device improvements to serial decoding.])
#branch([04],[Attention history],[Convert the common keys and values once. Compare early and late attempts with a control that changes only the layout. Reject a speculative tail that affects the retained row.])
#root[IF THE GUESS OR THE DECISION COSTS TOO MUCH]
#branch([05],[When to guess],[Try a stronger suffix requirement. It can save failed attempts but also skip useful guesses. Cross this policy with a cheaper pair implementation.])
#branch([06],[When to commit],[Compute two guarded decisions privately. Publish in order only if continuation is legal. Charge the cost of discarded projections and first callback delay.])
#topic[Why an overlap count cannot choose the winner]
If two rows share two of six experts, batching could reduce twelve calls to ten. All twelve inputs still need evaluation. Grouping helps most if weight reads dominate. A fixed GPU grid could win with no overlap if CPU submission dominates.
#note([THE FIRST COMPARISON],[Use identical layer inputs for three tests. First test pairing the fixed feed-forward weights. Compare GPU scheduling on disjoint routes and adjacent calls versus batches on shared routes. Reserve history conversion for longer contexts with a revised observer. Reject any change in retained bytes.])
#caption[In the prior dense test, position reuse still trailed serial by 10.914 s on average. With 1,326 attempts and fixed work elsewhere, a tie needs 8.23 ms saved per pair. No new model or device timing is included here.]
#pagebreak()

#section[When should we try a guess?][A guess that is worthwhile on a cheap verifier can be wasteful on an expensive one. Replaying seven minimum match lengths exposed a reason to test policy and computation together.]
#tag[01   /   DENSE WINDOW   ·   SAVED SEQUENCE]
#tbl((1.2fr,1fr,0.73fr,0.9fr,1.3fr),
  [Match length], [Attempts], [Hits], [Discards], [New attempts],
  [2 IDs · original], [1,326], [981], [345], [0],
  [3 IDs], [1,146], [921], [225], [248],
  [#text(fill:pine,weight:"bold")[6 IDs]], [715], [654], [61], [132],
  [7 IDs], [675], [530], [145], [501])
#caption[Each hit advances two decisions, so a stricter rule changes future starts. At six, the new policy attempts 132 positions absent from the original guesses. Filtering the old log would miss them.]

#topic[Which rule wins under a constant cost per pair?]
Let $z$ be the extra cost of trying a pair as a fraction of one ordinary decoder round. Each hit saves one round. With zero fixed overhead, select the rule with the highest score, including serial at zero.
#boxeq[$ "score" = "hits" - z times "attempts" $]
#let lane(y,name,spans)={
  txt(0pt,y+6pt,tag(name))
  for (start,stop,label,clr) in spans {
    blockbar(69pt+start*432pt,y,(stop - start)*432pt-1pt,23pt,clr,label,sz:10pt)
  }
}
#block(width:100%,height:81pt,above:10pt,below:7pt,{
  let blue=rgb("376581")
  let sea=rgb("007766")
  lane(0pt,[Short],((0,3/29,[2],ink),(3/29,17/22,[3 IDs],blue),(17/22,1,[Serial],rust)))
  lane(28pt,[Dense],((0,1/3,[2 IDs],ink),(1/3,267/431,[3 IDs],blue),(267/431,654/715,[6 IDs],sea),(654/715,1,[A],rust)))
  for i in range(5){
    txt(51pt+108pt*i,56pt,block(width:36pt,align(center,tag([#(i*25)%],color:slate))))
  }
})
#caption[Extra pair cost as a share of an ordinary round. A means serial. At 80%, six wins on dense while short favors serial. At 50%, three wins on both. The colored bands describe hypothetical costs.]

#plain[Under constant costs fitted to the last four dense comparisons, no rule closes the gap alone. The six-ID rule still trails by at least 341 ms on the mean fit. Allowing costs to vary by suffix can reverse that answer. Actual timings are needed.]
#note([THE DECISIVE TEST],[Measure the original system, each change alone and both together. If the extra row gets cheaper, the best time to guess can shift. If two changes save 6 and 4 ms alone yet their combination costs 1 ms extra, their interaction consumed 11 ms.],warn:true)
#plain[#linkto("docs/research/WP-0104/README.md")[Architecture study] #h(10pt)·#h(10pt) #linkto("docs/research/WP-0104/selection.md")[Full replay and proof] #h(10pt)·#h(10pt) #linkto("docs/research/WP-0104/check.py")[Reproduce the checks]]
