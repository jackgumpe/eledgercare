#set document(title: "What does a liquid neuron remember?", author:"eLedgerCare Research", date:none)
#let ink=rgb("102b3a")
#let muted=rgb("465f69")
#let green=rgb("006856")
#let mint=rgb("e1f4ec")
#let rust=rgb("943b17")
#let orange=rgb("fbecdc")
#let pale=rgb("eef3f4")
#let edge=rgb("c5d5d5")
#let repo="https://github.com/jackgumpe/eledgercare/blob/e69c35db10ea4bd6696dfb38db5e36a7432c30ba/docs/research/"
#let ref(path,body)=link(repo+path,body)
#let tag(t,c:green)=text(font:"DejaVu Sans Mono",weight:"bold",size:9pt,fill:c,t)
#let rule()=line(length:100%,stroke:.65pt+edge)
#set page(paper:"us-letter", margin:(left:46pt,right:46pt,top:55pt,bottom:49pt),
 header:[#tag[eLedgerCare  /  PAPER STUDY] #h(1fr) #tag(c:muted)[WP-0136   ·   31 DEC 2026] #v(-3pt) #rule()],
 footer:context [#rule() #v(-3pt) #tag[ORIGINAL PAPER AND SOURCE   /   NO EXPERIMENT RELEASE] #h(1fr) #tag(c:muted)[#counter(page).display("1")  /  5]])
#set text(font:"Libertinus Serif",size:13.4pt,lang:"en",fill:ink)
#set par(leading:.6em,spacing:.73em)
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
#let original(page,body)=link("https://arxiv.org/pdf/2006.04439v4#page="+str(page), body)
#let local(name,body)=ref("WP-0136/"+name+".md",body)
#let bar(f,color)=box(width:100%,height:10pt,fill:edge)[#box(width:f,height:10pt,fill:color)]
#title([01    THE QUESTION    /    SECTION 1],[What does a liquid neuron remember?],[A reading of Hasani and colleagues’ original paper and the two programs that accompany it.])
#note([RECOMMENDATION TO JACK],[
Keep the early attempt small. Begin with one neuron and three ways to compute it. All three give the same answer at zero. Their reactions to a tiny change in incoming memory distinguish these three rules.
])
#section[How one number changes]
Call a memory value $h$. It leaks toward zero at rate $lambda>0$. The input and memory together set a second rate $q>=0$ that pulls it toward a level $A$. Both rates have units of inverse time. In this scalar example,
$ (dif h)/(dif t) = -lambda h + q(A-h). $
Hold $q$ constant for a moment. Memory moves toward $q A / (lambda+q)$ with a characteristic time of $1/(lambda+q)$. One rate changes both quantities.
#v(9pt)
#block(width:100%,fill:pale,inset:13pt)[
 #tag[EXAMPLE    /    LEAK AND TARGET BOTH EQUAL ONE]
 #v(8pt)
 #grid(columns:(.55fr,1fr,1fr),gutter:13pt,
 [],[*Final level*],[*Time constant*],
 [$q=1$],[#bar(50%,green) #linebreak() 0.50],[#bar(50%,rust) #linebreak() 0.50],
 [$q=3$],[#bar(75%,green) #linebreak() 0.75],[#bar(25%,rust) #linebreak() 0.25])
]
#small[Both scales run from zero to one in their respective units. The bars are analytical values for a held rate. No network has been trained.]
#section[Why this might matter on paper]
A line reader might vary its response when a sample covers more of a printed stroke. A fixed grid already encodes distance through step count. We still need evidence that a real document path gives unequal sample widths over ink.
#small[#original(1)[Original paper, Eq. 1]  ·  #local("README")[Full study]  ·  #local("source")[Source identities]]

#pagebreak()
#title([02    THE ALGORITHM    /    SECTION 2],[What happens during one observation?],[The paper’s equation gives one numerical step. The TensorFlow experiment links six steps in sequence.])
#section[One observation, six updates]
The input supplies fixed signals throughout this interval. Each internal step uses the preceding memory to recompute the recurrent signals.
#v(10pt)
#block(width:100%,fill:pale,inset:13pt)[
 #tag[ONE INPUT ROW    /    SAME WEIGHTS AT ALL SIX STAGES]
 #v(10pt)
 #grid(columns:(1fr,auto,1fr,auto,1fr,auto,1fr,auto,1fr,auto,1fr,auto,1fr),gutter:4pt,
 ..range(13).map(j=>if calc.odd(j) {align(horizon)[→]} else {block(width:100%,inset:8pt,fill:if j==0 {muted} else {green})[#align(center)[#text(fill:white,weight:"bold")[#("h"+str(int(j/2)))]]]}))
 #small[h0 is the incoming memory. The next observed row receives h6.]
]
#section[Recovering the clock]
For one coordinate, $c$ weights the old state. The leak of strength $g$ pulls toward $V$. Each connection of strength $q_j$ pulls toward its own level $E_j$.
$ h^+ = (c h + g V + sum_j q_j E_j) / (c + g + sum_j q_j) $
The physical interpretation is $c=C/delta$ for capacitance $C$ and step duration $delta$. Only the ratio appears. Dividing an already adjusted coefficient by a sixth changes the result.
#tbl((1.9fr,1fr),[Hand check starting at 1],[Endpoint],
 [Overwrite from the same starting state on every pass],[1/5],
 [Chain six passes as the code does, with $c=1/2$],[$(1/5)^6$],
 [Use $C=1/2$ and $delta=1/6$, giving $c=3$],[$(3/5)^6$])
#small[Here $g=1$, $V=0$, and two connections of strength 1/2 pull toward opposite unit levels. Their drives cancel. Their contributions to decay add.]
#note([CONSEQUENCE],[
For a fixed interval, doubling the number of solver steps requires doubling $c$ to keep total time fixed. A new spatial cell must define its units before it can claim fidelity.
])
#small[#original(2)[Algorithm 1]  ·  #local("dynamics")[Derivation and hand check]  ·  #local("source")[Code comparison]]

#pagebreak()
#title([03    THE LEARNING SIGNAL    /    SECTIONS 3–4],[Three zeroes can hide three algorithms],[The forward answer alone cannot tell us whether feedback is connected correctly.])
#section[Construct the smallest decisive case]
Use $c=1/2$, $g=1$, $V=0$. A fixed sensory connection pulls toward $-1$ with strength 1/4. A recurrent connection pulls toward $+1$ with strength $q(h)=sigma(16h)/2$, where $sigma$ is the logistic function.
$ F(h,q) = (h/2 - 1/4 + q) / (1/2 + 1 + 1/4 + q) $
At $h=0$ the two drives cancel. Each of six updates returns zero. The derivative tells us how much of a tiny change in the entering state reaches the end.
#tbl((1.7fr,.54fr,.99fr),
 [What the learner sees],[Output],[Sensitivity],
 [A constant rate of 1/4],[0],[1 / 4096],
 [The entry rate, still dependent on the initial state],[0],[5461 / 4096],
 [A newly evaluated rate at every step],[0],[15625 / 4096])
#section[Check it by hand]
At zero, $q'=2$. The partial derivatives of $F$ with respect to $h$ and $q$ are 1/4 and 1/2. Let $d$ be the sensitivity to the initial state and start at $d=1$. Repeat one of three rules six times.
#v(6pt)
#grid(columns:(1fr,1fr,1fr),gutter:10pt,
 block(width:100%,fill:pale,inset:12pt)[#tag[CONSTANT] #linebreak() $d arrow.r d/4$],
 block(width:100%,fill:pale,inset:12pt)[#tag[ENTRY RATE] #linebreak() $d arrow.r d/4+1$],
 block(width:100%,fill:mint,inset:12pt)[#tag[REFRESHED] #linebreak() $d arrow.r 5d/4$])
#note([WHAT THIS PROVES],[
A state can stay between its target levels while sensitivity grows. This constructed example checks how the update depends on memory. Whether that helps with text remains open.
],warn:true)
#small[#local("README")[Full calculation, including the derivative across channels]  ·  #original(3)[Training and bounds]]

#pagebreak()
#title([04    EXPRESSIVITY    /    SECTION 5],[Does a longer path mean better reading?],[The authors study the distance traced by a changing hidden state after projecting it onto two principal components.])
#section[An example the output cannot see]
Suppose the first two components trace a circle. The reader decides between two labels using the third component. Keep that third component exactly the same and let the first two coordinates travel around the circle twice.
#v(8pt)
#block(width:100%,fill:pale,inset:14pt)[
 #grid(columns:(1fr,1fr),gutter:20pt,
 align(center)[#tag[ONE LAP]
 #v(7pt)
 #circle(radius:28pt,stroke:2.8pt+green)[#text(18pt,fill:green)[1×]]
 #v(5pt)
 Distance $2pi a$],
 align(center)[#tag[TWO LAPS]
 #v(7pt)
 #circle(radius:28pt,stroke:2.8pt+rust)[#text(18pt,fill:rust)[2×]]
 #v(5pt)
 Distance $4pi a$])
 #v(7pt)
 #align(center)[*The output score is identical at every instant.*]
]
#small[Radius $a$ is fixed. With balanced examples of both labels the two circular coordinates dominate. Eight equally spaced samples give about 1.85 times the chord length, even though the continuous distance doubles.]
#section[Where the proof needs another argument]
If a drive and a decay are individually large, their difference can still be zero. A lower bound on each magnitude does not give an additive lower bound on their difference. We could not justify the transition from supplementary equation S104 to S118. The general theorem remains open in this review.
#note([CHECK THE PROGRAM AS WELL],[
The bundled MATLAB helper uses a whole-vector condition. For the input $(2,0)$ it returns $(2,0)$, while componentwise hard tanh would give $(1,0)$. The supervised digit experiment uses a different, sigmoid-based cell.
],warn:true)
#small[#original(20)[Supplementary derivation]  ·  #local("geometry")[Counterexamples]  ·  #local("source")[MATLAB investigation]]

#pagebreak()
#title([05    EVIDENCE AND DECISION    /    SECTIONS 6–8],[What would justify an OCR attempt?],[The reported ranking changes across tasks. A one-neuron check can settle the first implementation question before training.])
#tbl((1.32fr,.79fr,.79fr,1.3fr),
 [Task],[LTC],[LSTM],[Decision unit],
 [Gestures],[69.55%],[64.57%],[One time point],
 [Sequential MNIST],[97.57%],[98.41%],[One digit image])
#small[#original(6)[Table 3] reports means over five runs. Each task has its own inputs, labels and statistical dependencies. These numbers are published results. We have not reproduced them.]
#section[Two limits on the comparison]
In the gesture script, windows shifted by 16 frames can share half of a 32-frame sample. For a future OCR test, keep all related crops and resampled versions of a page in the same split.

The digit script reads 28 rows and predicts one label. In a full 200-epoch run, only epochs 1 through 199 can win. Validation chooses the winner, though test scores are visible. We lack the records needed to know the historical effect.
#section[What a first attempt should establish]
#tbl((1fr,2.5fr),
 [Stage],[Evidence required],
 [One neuron],[The source result $(1/5)^6$ and all three derivatives on page 3 agree with a numerical reference.],
 [One image path],[A real sampling map gives unequal widths over ink. Measure camera distortion separately.],
 [One future pilot],[Compare against two rivals with the same evidence. Count exact IDs at the right source, every omission and every false return.])
#note([CURRENT DECISION],[
Start with one neuron. A second check with two moving states can catch reversed connections and updates applied in the wrong order. Keep the Baidu baseline intact. The 16 GB target remains untested.
])
#small[#local("controls")[Digit experiment audit]  ·  #ref("WP-0135/protocol.md")[Conditional OCR proposal]  ·  #local("README")[Complete paper study]]
