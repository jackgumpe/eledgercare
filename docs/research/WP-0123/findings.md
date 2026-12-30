# When does a restart watch recover a coordinate?

The [earlier study](../WP-0122/findings.md) exposed two ways to lose the middle page. A newline could be chosen by the model or inserted by the decoder rule. Both paths led to an unfinished coordinate. Was the failure in when the rule intervened, in what it selected on retry, or both?

## What changed at the first comma

All four windows are deliberate repeats from WP-0122. Each has three pages and six printed order occurrences. Order 703 on the second page follows a repeated passage. At generated position $j=196$ (after 196 IDs), the old 35-gram guard suppressed space 223. The [schedule and contrast rules](../../coordination/WP-0123/plan.md) separate the question of *when* to watch from *what* to try after a confirmed block restart.

The unchanged reference A may restore a suppressed space for an impossible replacement. Fable’s original retry F watches the first edited whitespace. T extends F to watch a narrowly defined newline that the model selects by itself. R changes F’s retry to horizontal spacing. G combines both changes. None changes the next-token alarm. A selected newline is initially allowed, including when the watch is active.

Take the first near window. The next decimal would be the top of a rectangle. The raw outputs diverge as follows. The invocations started separately from the same images. Line breaks inside the unfinished header are shown as LF.

| Rule | Fragment after the comma | Reader result |
| --- | --- | --- |
| F | LF followed by a new block marker | Field left open |
| T | Two line feeds, then the word “Order” | Number missing |
| G | Two spaces, then 212, 605, 247 and the closing bracket | Complete and registered |

The emitted ID 128828 in the older record suggested a restart. It could not establish whether the guards had forced it. The fresh recording shows a free, unbanned block marker with no mandatory force. The [watch condition](watch.md) held. T and G both cancelled before emitting that marker. Their initial scores and IDs agree through the fork and the alert. The agreement ends on replay, where the [alternative search](select.md) admits token 271 at rank ten for T and token 262 at rank seventeen for G.

The double line feed is a different token, yet it preserves the line break. The model then emitted ID 14073, “Order”. This is a concrete false negative for any assumption that an absent restart marker guarantees a valid coordinate. The existing alarm only tests for that marker. With two spaces the model supplied the number. No rule supplied it on the model’s behalf.

## Two near windows

Each method faced the same six pages with 12 order occurrences and 36 printed lines. On both placements the original and shifted left positions produced an unforced next block. A and F both left that native choice alone. T detected both restarts and repaired neither page. The combined rule G recovered both, including the one that moved 60 points to the right.

| Near rule | Orders | Pages | Lines | Complete windows | Discarded steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, reference | 8/12 | 4/6 | 24/36 | 0/2 | 0 |
| F, original retry | 8/12 | 4/6 | 24/36 | 0/2 | 0 |
| T, add native watch | 8/12 | 4/6 | 24/36 | 0/2 | 394 |
| G, add watch and horizontal retry | 12/12 | 6/6 | 36/36 | 2/2 | 394 |

The T versus F contrast isolates detection. It changed the malformed output on both windows without improving the grades. G versus T holds that new watch fixed. Only the alternate token changes at the fork. On inset near the two line feeds were ranked ninth and the two spaces nineteenth. The latter produced the same grid top of 212 as on near. G versus A is a descriptive comparison. It changes multiple decisions.

## Two far windows

The [historical Fable rule](../../coordination/WP-0121/plan.md) already armed on far. A native watch is unnecessary for this first edit. At the same restart the ordinary second survivor (two line feeds) and the horizontal survivor (two spaces) gave different next tokens and different pages. The two line feeds ranked 24th and 23rd. The two spaces ranked 44th and 50th.

| Far rule | Orders | Pages | Lines | Complete windows | Discarded steps |
| --- | ---: | ---: | ---: | ---: | ---: |
| A, reference | 12/12 | 6/6 | 36/36 | 2/2 | 0 |
| F, original retry | 8/12 | 4/6 | 24/36 | 0/2 | 394 |
| R, horizontal retry | 12/12 | 6/6 | 36/36 | 2/2 | 394 |

The R versus F contrast isolates the retry. R tied A for page credit. The prior immediate horizontal rule H gave identical final IDs and text to R on both far windows and incurred no retry. H is an archived comparison. This series does not measure speed.

For both families, order credit depends on the strict reader and [registration test](../WP-0118/layout.md). A malformed page receives no credit even when its text survives elsewhere. Page height is 1,224 points. Grid top $t$ projects to $1224t/999$ points and the printed reference is $b-0.8(17)$ for first baseline $b$. The near top of 212 projects to 259.748 against 262.4. The far top of 458 projects to 561.153 against 562.4. All four recovered boxes met the eight-point tolerance and full registration. Copying the far value to a near page would miss by about 299 points.

## Strength and limits of the comparison

The [pair check](../../coordination/WP-0123/claims.txt) compared initial prefix IDs, raw scores, intermediate masks, issued scores and page guard evidence through the alarm. The [independent computation](../../coordination/WP-0123/cross.txt) reconstructed the observed ranks, scores and masks separately from the live selector. The four F and four A outputs matched their respective archives byte for byte. Three equal-score choices on inset far resolved to the lower ID. The [archived margins](../../coordination/WP-0123/gaps.txt) and actual return agree. This is evidence on this run and hardware only.

Eight first attempts were withheld. Each consumed one prompt pass and 197 discarded token forwards. The guard detected the same kind of restart on both native and substituted newlines. There were no second alarms. Restoration after a second alarm has only constructed CPU evidence. The [full grades](../../coordination/WP-0123/results.json) and [attempt records](evidence/) preserve failed pages, cancellations and final decisions. The method never commits provisional text to the reader.

These four windows share pages and were selected precisely because the earlier methods failed. The matrix tested G only on near and R only on far. A pooled 24/24 for a single rule would misstate the experiment. Nothing here measures the cost of a discarded pass in seconds, accuracy on new documents, the value of retaining a good newline, or the safety of intervening before a restart.

## Smallest useful next comparison

Freeze one combined rule for every input. Compare it with immediate horizontal selection on exactly the same eligible histories and retain A. Use fresh near and far placements plus negative controls, including a legitimate newline followed by a coordinate and a protected page transition. Match scores at the decision, count passes lost as well as pages saved, record extra work and score every window even without an intervention. A previously passing page lost by the combined rule defeats a no-regression claim. A confirmed good newline surviving only with the watch would justify its extra work on that case. Equal final outputs with fewer discarded passes favor testing the simpler choice for time. If no good newline is encountered, the advantage of waiting remains unknown.
