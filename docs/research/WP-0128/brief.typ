#set document(title: "An OCR model for one 16 GB card", author: "eLedgerCare Research", date: none)
#let ink=rgb("112d39")
#let pine=rgb("006650")
#let aqua=rgb("86edbf")
#let mint=rgb("e2f4eb")
#let fog=rgb("edf2f3")
#let linecolor=rgb("c0d3ce")
#let steel=rgb("455e68")
#let tan=rgb("fcebdc")
#let rust=rgb("934217")
#let blue=rgb("2b5686")
#let sky=rgb("b6d6fb")
#let mono="DejaVu Sans Mono"
#let tag(body, color:pine, size:8.8pt)=text(font:mono,fill:color,weight:"bold",size:size,body)
#let rule()=line(length:100%,stroke:.6pt+linecolor)
#let src="https://github.com/jackgumpe/eledgercare/blob/4c91662cfe65b71df7cbd165562b14cadbd64b1b/docs/research/"
#let ref(path,body)=link(src+path,body)
#set page(paper:"us-letter",margin:(left:48pt,right:48pt,top:57pt,bottom:53pt),
 header:[#tag[eLedgerCare    /    MODEL RESEARCH] #h(1fr) #tag(color:steel)[30 DEC 2026    ·    WP-0128] #v(-3pt) #rule()],
 footer:context [#rule() #v(-3pt) #tag[OCR   /   ONE 16 GB CARD] #h(1fr) #tag(color:steel)[RESEARCH BRIEF    #counter(page).display("1")  /  5]])
#set text(font:"Libertinus Serif",size:13.3pt,fill:ink,lang:"en")
#set par(leading:.58em,spacing:.79em)
#show link: set text(fill:pine)
#show heading.where(level:1):set text(size:27pt,weight:"bold",fill:ink)
#show heading.where(level:1):set block(above:8pt,below:10pt)
#let head(num,title,sub)=[
 #tag(num)
 = #title
 #block(above:0pt,below:12pt,text(fill:steel,size:14.9pt,sub))
]
#let section(body)=block(above:18pt,below:8pt,text(size:15pt,fill:pine,weight:"bold",body))
#let fine(body)=block(above:7pt,below:8pt,text(size:11.6pt,fill:steel,body))
#let note(title,body,warn:false)=block(width:100%,above:13pt,below:10pt,inset:(x:14pt,y:12pt),
 fill:if warn {tan} else {mint},stroke:(left:2.5pt+if warn {rust} else {pine}),{
 set par(leading:.44em,spacing:6pt)
 tag(title,color:if warn {rust} else {pine})
 parbreak()
 text(size:12.7pt,body)
})
#let tbl(cols,..cells)=block(width:100%,above:8pt,below:10pt,{
 set text(size:12.1pt)
 set par(leading:.36em)
 table(columns:cols,stroke:none,inset:(x:8pt,y:7.5pt),
 fill:(_,r)=>if r==0 {ink} else if calc.odd(r){fog} else {white},
 ..cells.pos().enumerate().map(((i,c))=>if i < cols.len() {text(fill:white,weight:"bold",c)} else {c}))
})
#let rowbar(name,pct,lf,rt)=grid(columns:(103pt,1fr),gutter:6pt,align:horizon,
 text(size:11.5pt,weight:"bold",name),
 grid(columns:(pct,1fr),gutter:1pt,
 block(width:100%,height:30pt,fill:pine,align(center+horizon,text(weight:"bold",size:11pt,fill:white,lf))),
 block(width:100%,height:30pt,fill:sky,align(center+horizon,text(weight:"bold",size:11pt,fill:ink,rt)))))
#let stat(n,caption)=block(width:100%,fill:ink,inset:(x:13pt,y:15pt),{
 set par(spacing:4pt,leading:.36em)
 text(size:23pt,fill:aqua,weight:"bold",n)
 parbreak()
 text(size:12.0pt,fill:white,caption)
})
#head([01   /   THE DECISION],[An OCR model for one 16 GB card],[Predict where each line belongs, then read many lines together. Keep the current reader with immediate horizontal spacing as the benchmark.])
#grid(columns:(1fr,1fr,1fr),gutter:4pt,
 stat[444][Order occurrences on 192 synthetic pages],
 stat[66][Orders lost to three malformed pages],
 stat[0][Word edits inside the original text fields])
#section[Why change the way geometry is predicted?]
The previous reader generated text and box coordinates in one stream. A repeated phrase could make a needed space illegal in a later header. Three pages became unusable even though the words inside their fields survived. The immediate rule targets that specific failure.

A different model could learn numeric coordinates directly. A serializer would write the punctuation. That shifts effort toward locating every occurrence and attaching it to the right row.
#section[How many decisions are outside the text?]
#grid(columns:(103pt,1fr,1fr),gutter:6pt,[],tag[OUTSIDE FIELDS],tag(color:blue)[INSIDE FIELDS])
#v(2pt)
#rowbar([All 64 windows],53.76%,[13,206   ·   53.8%],[11,359   ·   46.2%])
#v(3pt)
#rowbar([4 dense],37.93%,[4,386   ·   37.9%],[7,176   ·   62.1%])
#v(3pt)
#rowbar([60 ordinary],67.83%,[8,820   ·   67.8%],[4,183   ·   32.2%])
#fine[One historical Stock pass before the spacing change. Page and block markers, geometry, headers and opening tags count outside. Field whitespace stays inside. These are issued tokens. Their share of runtime is unknown.]
#note([WHAT THE COUNT CHANGES])[The 12 dense pages took 45% of the earlier accelerated pass. Most of their tokens were inside text fields. That makes parallel recognition a second, distinct opportunity alongside geometry.]
#fine[See the #ref("WP-0113/findings.md")[original failure and timings], #ref("WP-0128/budget128.py")[reproducible counts] and #ref("WP-0128/README.md")[full comparison of 21 changes].]
#pagebreak()
#head([02   /   THE CHALLENGER],[Read the right line, exactly once],[Numeric boxes eliminate stray commas. A box can still point to the wrong row. Measure both transcription and ownership.])
#let stage(n,title,description)=block(width:100%,height:104pt,fill:fog,inset:10pt,{
 set par(spacing:5pt,leading:.34em)
 tag(n)
 parbreak()
 text(weight:"bold",size:13.5pt,title)
 parbreak()
 text(size:12.1pt,description)
})
#grid(columns:(1fr,1fr,1fr),gutter:5pt,
 stage[01   /   PAGE][Detect regions][Predict oriented lines and cells. Preserve their source locations.],
 stage[02   /   STRIPS][Read in batches][Read pixels at line scale and predict all character positions together.],
 stage[03   /   RELATIONS][Assign each value][Connect lines to rows and fields. Flag ambiguous orders for review.])
#section[One extra step can determine whether a line is possible]
Connectionist temporal classification (CTC) collapses adjacent equal predictions, then removes blanks. A repeated character needs an intervening blank. Order 344 on page 5 gives a real boundary case.
#block(width:100%,fill:ink,inset:13pt,{
 set text(font:mono,size:10.9pt,fill:white)
 set par(spacing:8pt)
 let pair(x)=text(fill:aqua,weight:"bold",x)
 [Order 3#pair[44] included a box of ye#pair[ll]ow bo#pair[tt]les for the local shop.]
 parbreak()
 tag(color:aqua,size:9.2pt)[62 CHARACTERS   +   3 REQUIRED BLANKS   =   65 STEPS]
})
At 64 steps the reader cannot emit this line. At 128 steps it can represent all 1,116 known lines with the right alphabet. A run of 65 equal characters would need 129 steps. Always record overflows.
#section[Which component needs work?]
#tbl((145pt,1fr),[Controlled comparison],[What a loss reveals],
 [Reference line crops],[Errors here implicate recognition or alignment. Compare CTC with a small autoregressive reader.],
 [Detected line crops],[Keep reference order and the same reader. Missing or clipped content reveals localization problems.],
 [Predicted reading order],[Hold detections fixed. A new mismatch points to ownership, precedence or serialization.])
#note([A MISSING ROW CAN LOOK PERFECT])[Two cells both say “44”. Reading one correctly and missing the other gives perfect accuracy on the single detected cell and only 50% true coverage. Count every reference occurrence.]
#fine[Related work includes #link("https://arxiv.org/abs/2509.22186")[MinerU2.5] for layout and crops, #link("https://arxiv.org/abs/2411.15858")[SVTRv2] for visual CTC and our #ref("WP-0128/spatial.md")[spatial study].]
#pagebreak()
#head([03   /   THE LIQUID NETWORK QUESTION],[Can a reader learn physical spacing?],[There is no natural clock on a printed page. For a line sampled at unequal intervals, the distance between samples might tell a reader how much context to keep.])
#section[Give both rivals the same geometry]
Measure distance along the baseline in local text heights. Doubling the resolution doubles both pixel lengths, so the ratio stays the same. Keep real blank space, ignore padding and reset the state on every line.
#block(width:100%,inset:(x:14pt,y:11pt),fill:fog,{
 set par(spacing:6pt)
 tag[ILLUSTRATION    /    STATE RETAINED ACROSS A BLANK]
 parbreak()
 let val(t,w,n)=grid(columns:(104pt,1fr,45pt),gutter:10pt,align:horizon,
 text(size:11.6pt,t),block(width:100%,fill:white,block(fill:pine,width:w,height:14pt)),text(weight:"bold",size:11.6pt,n))
 val([No gap],100%,[100%])
 parbreak()
 val([1 line height],77.88%,[77.9%])
 parbreak()
 val([4 line heights],36.79%,[36.8%])
 parbreak()
 text(size:11pt,fill:steel)[Illustrative exponential decay with rate 0.25 per line height. These percentages describe a hidden state. They do not measure recognition accuracy.]
})
#section[Make a liquid cell beat a simpler explanation]
#tbl((145pt,1fr),[Candidate],[Question to settle],
 [Discrete gate],[Does giving the network sample widths explain the gain? A conventional recurrent unit can use those widths.],
 [Exponential update],[Does a distance-dependent decay help? With a fixed driving signal, this is an exact discrete gate.],
 [Liquid feedback],[Does updating the gate as its own state evolves improve the reading enough to justify repeated solver steps?],
 [Closed-form cell],[Can a learned direct update capture the gain at lower cost? Check what happens when an interval is split.])
#note([RULE FOR KEEPING THE SOLVER])[Look for fewer character errors on unevenly sampled versions of the same lines across three matched training seeds, with no regression on uniform lines. Require a gain over one-step feedback. Otherwise retain the simpler reader.]
#fine[The original #link("https://arxiv.org/abs/2006.04439")[liquid time-constant] and #link("https://www.nature.com/articles/s42256-022-00556-7")[closed-form] papers motivate the mechanisms. The #ref("WP-0128/state.md")[state study] derives the comparison and tests its failure cases. No liquid OCR performance has been measured here.]
#pagebreak()
#head([04   /   THE RESOURCE TARGET],[Plan for the whole 16 GB workstation],[Measure one complete reader at a time. Reserve space for the runtime, graphics use, temporary buffers and the largest supported input.])
#grid(columns:(1fr,1fr,1fr),gutter:4pt,
 stat[16,303 MiB][Reported by the local RTX 5070 Ti],
 stat[11,824 MiB][Peak PyTorch reserve with Eleven],
 stat[464 MiB][Eleven margin under the 12 GiB cap])
#section[Why a small replacement is attractive]
Stock peaked at 7,120 MiB reserved, leaving 5,168 MiB for other allocations under the cap. That makes a detector beside Stock worth comparing. Eleven’s higher peak includes 4,620 MiB of expert copies. A separate 250-million-parameter BF16 network would need about 477 MiB of weights alone. If everything had to coexist without reuse, that would exceed Eleven’s margin.
#section[The cost of parameters alone]
#tbl((110pt,107pt,108pt,1fr),[Parameters],[BF16 weights],[Full training¹],[Purpose],
 [100 million],[0.19 GiB],[1.49 GiB],[First small reader],
 [300 million],[0.56 GiB],[4.47 GiB],[Larger rival],
 [900 million],[1.68 GiB],[13.41 GiB],[Compact VLM scale],
 [1.2 billion],[2.24 GiB],[17.88 GiB],[Larger reference])
#fine[¹ Example with weights, gradients, FP32 master weights and two FP32 optimizer moments. Add activations and workspace to both columns. VLM means vision-language model. The table makes no fit or training claim.]
#section[Do the image arithmetic before buying a bigger model]
For a 2048 by 1536 image at stride four, a global attention layer sees 196,608 positions. Materializing eight full BF16 score matrices would take *576 GiB*. Efficient kernels can avoid storing that array. Prefer local features and a bounded set of coarse region queries for this screen.
#note([WHAT MUST ACTUALLY FIT],warn:true)[Check peak allocator reserve and whole-device usage separately during load, dense pages, fallback and teardown. Do not hide a memory failure by lowering resolution, dropping lines or moving work to the CPU.]
#fine[See the #ref("WP-0113/findings.md")[workstation measurements] and the #ref("WP-0128/README.md")[memory derivation]. Open explore.html locally to change planning assumptions.]
#pagebreak()
#head([05   /   THE RESEARCH DECISION],[Which change earns the next test?],[A new OCR architecture changes the learned path from pixels to text. A claim of scientific novelty needs stronger evidence. Neither requires liquid networks.])
#section[Twenty-one routes, grouped by the failures they address]
#tbl((113pt,1fr),[When to use it],[Architectural alternatives],
 [Small or distorted marks],[Multiscale regions, adaptive resolution, character affinity maps, joint set prediction, learned rectification or multi-directional scans.],
 [Slow or unreliable text],[Visual CTC, autoregressive line reading, a monotone transducer, parallel refinement, diffusion, selective state space, liquid cells, direct page transcription or a byte/character head.],
 [Wrong associations],[Reading-order and table graphs, joint grounded extraction, cross-page memory or a learned verifier.],
 [Memory pressure],[A distilled dense student versus routed specialists, or smaller key/value attention state.])
#section[What counts as a new OCR model?]
The current horizontal spacing rule changes decoding. Eleven changes execution. Both use the same underlying checkpoint. Fine-tuning yields a derived checkpoint. Training a new region-and-line reader changes how pixels become text and source locations. Document every reused weight and method.
#section[Proposed decision rule]
Reproduce the incumbent on the same inputs. Require all 444 orders on their pages including 30 repeated appearances, no added wrong boxes or extra IDs, and no worse text or coverage. Compare complete elapsed time in both run orders. Count rejected documents, fallback and transfer time.
#note([FIRST INVESTMENT])[Start with a small line reader on reference strips. Repeat with predicted strips and then predicted order. Keep unseen document families sealed. Test the liquid cell only if unequal spacing still explains errors.]
#fine[This is a design recommendation. No new reader was trained or timed. The #ref("WP-0128/README.md")[research report] links the primary papers, explicit failure conditions, earlier results and executable checks.]
