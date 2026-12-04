// Shared typography for Paper I and Paper II (Typst 0.14).
// Text face: Libertinus Serif. Mathematics: New Computer Modern Math.
// Both faces are bundled with the Typst compiler, so a build that ignores
// system fonts embeds exactly these fonts.

#let author-line = [Manuscript author: eLedgerCare research role _eld-owner-probe_, written by Claude Opus 5.5 (Anthropic), an AI system. No human authorship is claimed.]

// Theorem-like environments share one counter (figure kind "thm").
#let thm-env(sup, italic: true) = (title: none, body) => figure(
  kind: "thm",
  supplement: sup,
  numbering: "1",
  outlined: false,
  caption: if title == none { none } else { title },
  if italic { text(style: "italic", body) } else { body },
)
#let theorem = thm-env([Theorem])
#let proposition = thm-env([Proposition])
#let lemma = thm-env([Lemma])
#let corollary = thm-env([Corollary])
#let definition = thm-env([Definition], italic: false)
#let assumption = thm-env([Assumption], italic: false)
#let example = thm-env([Example], italic: false)
#let remark = thm-env([Remark], italic: false)
#let hypothesis = thm-env([Hypothesis], italic: false)

#let proof(body, name: [Proof]) = block(width: 100%, breakable: true, above: 0.7em, below: 1.1em)[
  #emph(name). #body #h(1fr) $square$
]

// Booktabs-style table.
#let booktab(columns: auto, align: auto, header: (), ..rows) = table(
  columns: columns,
  align: align,
  stroke: none,
  inset: (x: 5pt, y: 3.6pt),
  table.hline(stroke: 0.8pt),
  table.header(..header.map(h => strong(h))),
  table.hline(stroke: 0.45pt),
  ..rows,
  table.hline(stroke: 0.8pt),
)

#let status(kind) = {
  let c = if kind == "proved" { rgb("#1f4e79") } else if kind == "worked" { rgb("#385723") } else { rgb("#7f3f00") }
  text(fill: c, size: 9pt, smallcaps(kind))
}

#let paper(title: none, short: none, subtitle: none, date: none, edition: [Revised manuscript], byline: author-line, pdf-author: "eLedgerCare research role eld-owner-probe (Claude Opus 5.5, an AI system)", abstract: none, keywords: (), body) = {
  set document(
    title: title,
    author: pdf-author,
    keywords: keywords,
    date: none,
  )
  set page(
    paper: "us-letter",
    margin: (x: 1.3in, top: 1.15in, bottom: 1.15in),
    numbering: "1",
    number-align: center,
    header: context {
      if here().page() > 1 {
        set text(size: 8.5pt, fill: luma(80))
        smallcaps(short)
        h(1fr)
        edition
        v(-0.3em)
        line(length: 100%, stroke: 0.3pt + luma(150))
      }
    },
  )
  set text(font: "Libertinus Serif", size: 11pt, lang: "en", region: "US", number-type: "lining")
  set par(justify: true, leading: 0.6em, spacing: 0.95em, first-line-indent: (amount: 1.1em, all: false))
  show math.equation: set text(font: "New Computer Modern Math")
  set math.equation(numbering: "(1)", supplement: none)
  show raw: set text(font: "DejaVu Sans Mono", size: 0.86em)
  set heading(numbering: "1.1")
  show heading.where(level: 1): it => {
    set text(size: 12.5pt, weight: "bold")
    block(above: 1.6em, below: 0.9em, it)
  }
  show heading.where(level: 2): it => {
    set text(size: 11pt, weight: "bold", style: "italic")
    block(above: 1.25em, below: 0.7em, it)
  }
  show heading.where(level: 3): it => {
    set text(size: 11pt, weight: "regular", style: "italic")
    block(above: 1.1em, below: 0.6em, it)
  }
  show link: set text(fill: rgb("#1a3c7a"))
  show ref: set text(fill: rgb("#1a3c7a"))
  // Equation references print as "(n)".
  show ref: it => {
    let el = it.element
    if el != none and el.func() == math.equation {
      link(el.location(), numbering(el.numbering, ..counter(math.equation).at(el.location())))
    } else { it }
  }
  show figure.where(kind: "thm"): set block(breakable: true)
  show figure.where(kind: "thm"): it => {
    set align(left)
    set par(first-line-indent: 0pt)
    block(width: 100%, above: 1.05em, below: 1.05em)[
      #strong[#it.supplement #context it.counter.display(it.numbering)]#if it.caption != none [ (#it.caption.body)]. #it.body
    ]
  }
  show figure.where(kind: table): set figure.caption(position: top)
  show figure.caption: set text(size: 9.5pt)
  show figure.caption: set align(left)
  show figure.caption: set par(justify: true, first-line-indent: 0pt)
  show table.cell: set par(justify: false)

  // Title block.
  align(center)[
    #set par(justify: false, first-line-indent: 0pt)
    #v(0.2em)
    #text(size: 16pt, weight: "bold", title)
    #if subtitle != none [
      #v(0.15em)
      #text(size: 12pt, style: "italic", subtitle)
    ]
    #v(0.7em)
    #text(size: 10pt, byline)
    #v(0.2em)
    #text(size: 9.5pt, fill: luma(60), date)
  ]
  v(0.6em)
  block(inset: (x: 2.2em))[
    #set par(first-line-indent: 0pt, justify: true)
    #set text(size: 9.8pt)
    #strong[Abstract.] #abstract
    #if keywords.len() > 0 [
      #v(0.3em)
      #emph[Keywords:] #keywords.join("; ").
    ]
  ]
  v(0.5em)
  body
}
