#set document(title: "What would a liquid network add to OCR?", author:"eLedgerCare Research", date:none)
#let ink=rgb("102b3a")
#let muted=rgb("465f69")
#let green=rgb("006856")
#let mint=rgb("e1f4ec")
#let rust=rgb("943b17")
#let orange=rgb("fbecdc")
#let pale=rgb("eef3f4")
#let edge=rgb("c5d5d5")
#let repo="https://github.com/jackgumpe/eledgercare/blob/a1fbc8d2e8b76fcbf299c78ee6cd875f152648b8/docs/research/"
#let ref(path,body)=link(repo+path,body)
#let tag(t,c:green)=text(font:"DejaVu Sans Mono",weight:"bold",size:9pt,fill:c,t)
#let rule()=line(length:100%,stroke:.65pt+edge)
#set page(paper:"us-letter", margin:(left:46pt,right:46pt,top:55pt,bottom:49pt),
 header:[#tag[eLedgerCare  /  RESEARCH COUNCIL] #h(1fr) #tag(c:muted)[WP-0135   ·   31 DEC 2026] #v(-3pt) #rule()],
 footer:context [#rule() #v(-3pt) #tag[DISCUSSION ONLY   /   NO EXPERIMENT RELEASE] #h(1fr) #tag(c:muted)[#counter(page).display("1")  /  4]])
#set text(font:"Libertinus Serif",size:13.8pt,lang:"en",fill:ink)
#set par(leading:.64em,spacing:.73em)
#show link: set text(fill:green)
#show heading.where(level:1):set text(size:27pt,fill:ink)
#show heading.where(level:1):set block(above:7pt,below:10pt)
#let title(k,t,sub)=[
 #tag(k)
 = #t
 #block(above:2pt,below:12pt,text(fill:muted,size:14.4pt,sub))
]
#let small(t)=block(above:8pt,below:9pt,text(size:12pt,fill:muted,t))
#let section(t)=block(above:18pt,below:8pt,text(weight:"bold",fill:green,size:16pt,t))
#let note(k,body,warn:false)=block(width:100%,above:13pt,below:10pt,inset:(x:13pt,y:11pt),
 fill:if warn {orange} else {mint},stroke:(left:2.4pt+if warn {rust} else {green}),{
  set par(leading:.5em,spacing:6pt)
  tag(k,c:if warn {rust} else {green})
  parbreak()
  text(size:13.4pt,body)
})
#let tbl(cols,..cells)=block(width:100%,above:8pt,below:10pt,{
 set text(size:12.8pt)
 set par(leading:.44em)
 table(columns:cols,stroke:none,inset:(x:8pt,y:9pt),
 fill:(_,r)=>if r==0 {ink} else if calc.odd(r){pale} else {white},
 ..cells.pos().enumerate().map(((i,c))=>if i < cols.len() {text(fill:white,weight:"bold",c)} else {c}))
})
#title([01    THE MANDATE],[What would a liquid network add to OCR?],[A proposal for learning something useful before committing to a new reader.])
#note([JACK’S INTENT  /  COORDINATOR’S FORMULATION],[
Give liquid neural networks an early, fair attempt. If the approach hits a limit, preserve a result that explains where it failed, what we ruled out and what evidence would justify returning.
])
#section[The question worth testing]
A model reading a line carries a memory of what it has seen. If one observation spans more of the line than another, should the model recalculate how quickly that memory changes while crossing the wider observation?
#v(4pt)
#grid(columns:(1fr,1fr),gutter:18pt,
 block(fill:pale,inset:11pt)[#tag[UNIFORM SAMPLING]
 #v(4pt)
 #grid(columns:(1fr,1fr,1fr,1fr,1fr,1fr),gutter:1.5pt,..range(6).map(i=>block(width:100%,height:21pt,fill:green)))
 #small[Six equal intervals. A fixed stride already encodes distance by counting steps.]],
 block(fill:pale,inset:11pt)[#tag[IRREGULAR SAMPLING]
 #v(4pt)
 #grid(columns:(.5fr,.75fr,1fr,1.5fr,1.5fr,.75fr),gutter:1.5pt,..range(6).map(i=>block(width:100%,height:21pt,fill:if i==3 or i==4 {rust} else {green})))
 #small[The same span and six intervals. Now a step count alone loses the widths.]]
)
#small[Conceptual diagram. Equal-width and unequal-width views must both preserve every source pixel’s support. A wider printed gap is a separate change.]
#section[Why we need a fair rival]
An ordinary gate can use width too. Give it the same input, the same context and the same number of updates. A gain against a rival denied the widths would leave a simpler explanation open.
#section[Why the old failure matters]
In the retired reader, the number survived on all 384 Noto Serif reference cases while `Order` became `Orde`. That shows where to look for damage. It cannot tell us that memory caused the missing letter.
#small[#ref("WP-0135/README.md")[Full research mandate]  ·  #ref("WP-0134/findings.md")[Retirement evidence]  ·  #ref("WP-0128/README.md")[Earlier alternatives]]

#pagebreak()
#title([02    THE EVIDENCE],[Read the claim before borrowing it],[Keep the original experiment, the mathematics and the proposed OCR adaptation separate.])
#section[Two papers ask different questions]
#tbl((1fr,1.07fr,1.07fr),
 [Paper],[What it measured],[What remains open],
 [#link("https://arxiv.org/pdf/2006.04439v4")[Liquid Time-constant Networks]  ·  Table 3],
 [One digit, 28 steps. LTC averaged 97.57% and LSTM 98.41%.],
 [A full line needs spelling, order and assignment of each ID.],
 [#link("https://research-explorer.ista.ac.at/download/12147/12355/2022_NatureMachineIntelligence_Hasani.pdf")[Closed-form continuous-time neural networks]  ·  Table 4],
 [Irregular digit events. Standard CfC averaged 95.42%, the mixed-memory variant 98.09%.],
 [Different event construction and memory prevent a direct comparison across tables.])
#section[One piece of the mathematics]
Let $h$ denote one memory value, $A$ its driving target, $lambda > 0$ the leak and $q >= 0$ a learned rate. Our tentative adaptation uses distance $s$ in local line heights. Rates are per line height.
$ (dif h)/(dif s) = -lambda h + q(h)(A-h) $
With $q$ held fixed, memory approaches $q A / (lambda + q)$ over a characteristic distance $1/(lambda + q)$. Changing the rate also changes the equilibrium. Recomputing $q$ as $h$ moves is the feature under debate.
#note([WHY NUMERICAL CONTROLS MATTER],[
Start at 1 with unit leak and zero drive. Over one unit of travel, one fused step gives 0.5. Four shorter fused steps give 0.4096. A threshold of 0.45 changes the decision even though feedback is absent. The exact decay gives about 0.3679 under either subdivision.
],warn:true)
#section[What the example changes]
First check the published numerical rule. Then isolate feedback with an update that is exact while the rate stays fixed. Even a successful four-step calculation can be implemented as a discrete recurrence.
#small[#ref("WP-0135/evidence.md")[Claim and source ledger]  ·  #ref("WP-0135/dynamics.md")[Mathematical challenge]  ·  #ref("WP-0135/README.md")[Worked feedback example]]

#pagebreak()
#title([03    THE DEBATE],[What the team would compare],[Changing where we sample can change the visual evidence. We need to separate that effect from how a reader uses distance.])
#section[First check that the problem exists]
Map each sample back to the source. Count a region only once. Distinguish distances on the page from distances in the camera image. Determine whether uneven widths actually occur over ink without consulting answer labels. If the intended pipeline is uniform, record that limit. A fabricated warp can test sensitivity but cannot establish a deployment need.
#section[What changed after cross-examination]
#tbl((1fr,1.7fr),
 [Challenge],[Revision],
 [#ref("WP-0135/geometry.md")[Geometry] · moving the sample changes what it sees.],
 [Lock the visual features and change only the distances. Separately sample the actual pixels again. Keep the two results distinct.],
 [#ref("WP-0135/dynamics.md")[Dynamics] · a conventional gate can mimic one update.],
 [Compare an entry-held rate, a refreshed rate and an equally deep discrete gate. Give all three the same widths.],
 [#ref("WP-0135/controls.md")[Controls] · nine fits could answer the wrong question.],
 [Require an observable sampling opportunity and one successful visual check before any recurrent comparison.])
#section[What would count as progress?]
Preserve exact source-linked IDs on uniform views. Improve them specifically on irregular views against both rivals. Count every failure, including omissions. Record character errors separately so a spelling improvement remains visible even if field extraction fails.
#note([A TEST THAT CAN CATCH A FALSE SUCCESS],[
Print `Order 805`, `Orde 805` and `Order 8054`. Only the first is a valid field. The mixed reader using automatic tight crops returned 13 extra IDs on 1,920 negatives, all on four-digit examples. A reader that confidently completes a damaged label can make the document less trustworthy.
],warn:true)
#small[#ref("WP-0135/protocol.md")[Proposed sample sizes, controls, decision thresholds and falsifiers]]

#pagebreak()
#title([04    THE STOPPING RULE],[Make a negative result worth keeping],[Proposed early ceiling, subject to a separate design review and execution decision. No fit has been started.])
#tbl((.86fr,1.34fr,1.35fr),
 [Maximum spend],[Future question],[Record at the stop],
 [*0 fits*],[Do the published equations, hand values and actual sampling map agree with our assumptions?],[First numerical discrepancy, missing distance signal or inadequate evidence.],
 [*1 fit*],[Can a shared visual control see the relevant letters and distinguish deceptive negatives?],[Which visual distinction was lost, or whether too few mistakes remain to measure a gain.],
 [*4 fits total*],[After qualification, does refreshing the rate help more than the two controls?],[Paired outcomes, false completions, solver sensitivity and actual cost. Stop even on a win.])
#section[What an early result could buy]
The proposed ceiling is one visual fit plus three matched context fits, with at most 2,000 updates and 60 minutes per fit. A failed attempt consumes a slot. One seed on two held-out families supports at most a decision to seek independent confirmation.
#section[What to leave for a future investigator]
Keep the question, exact paper and source versions, assumptions, equations, data and feature identities, split ownership, failed examples, predictions, timings and independent criticism. Name the smallest new observation that could reverse the decision.
#note([THE NEXT DECISION],[
Prepare a paper-to-equation comparison and map the intervals in the intended document path. A small fixed-coefficient liquid probe can then check the mechanism without a training run. Preserve the Baidu baseline and the retirement of the previous reader.
])
#small[The workstation target is one 16 GB card for complete inference, with a separate 12 GiB allocator ceiling. Neither is a measured result for this proposal.]
#small[#ref("WP-0135/protocol.md")[Complete study proposal]  ·  #ref("WP-0135/README.md")[Research decision and team positions]]
