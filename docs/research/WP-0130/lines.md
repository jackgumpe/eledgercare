# Can row projection isolate the ink for a line reader?

A full-page scan avoids dependence on earlier box predictions. Scanning
inside supplied boxes can separate neighboring columns, but it can also
clip words, miss lines, or count the same ink twice. Compare both scans
against independently isolated printed lines. The question here is which
pixels reach the reader. Recognition accuracy requires a separate test.

## One rule for both scans

[`detect(image, regions=None, mode="raw")`](lines130.py) takes a nonempty
Pillow L page of width W and height H in pixels. The origin is the top left.
Columns x increase to the right and rows y downward. A rectangle
R = (l, t, r, b) covers l ≤ x < r and t ≤ y < b. Require integer coordinates,
positive extent and containment in the page. Reject malformed input before
scanning. None means the single rectangle (0, 0, W, H). An empty list
requests no scans. For a supplied list concatenate results in list order,
including identical or overlapping rectangles. No global sort or deduplication.

For a grayscale value I(x,y), define the occupied columns of row y inside R by

    Sᵧ = {x | l ≤ x < r and I(x,y) < 128},    t ≤ y < b.

Crop first. A row is active if Sᵧ is nonempty. For every maximal consecutive
run of active rows [a,d), in ascending a, let U be the union of their Sᵧ.
Emit the page-pixel tuple

    (min U, a, 1 + max U, d).

The implementation translates crop-local extrema back by (l,t). In the
scan, an open run starts at the first active row since the last empty row.
Each subsequent active row extends that run. The first empty row closes it.
A final empty sentinel closes a run touching b. Induction over rows gives
each maximal run exactly once. Its top and bottom included rows contain
ink and both horizontal extrema are attained. Shrinking any edge therefore
loses ink. Every thresholded pixel inside R belongs to exactly one emitted
rectangle for that scan, since different runs are disjoint in y.
Thresholding never observes neighboring regions. Repeated scans of R repeat
that coverage.

For m regions with areas Aᵢ pixels and k outputs, a loaded page takes
O(m + Σᵢ Aᵢ + k) work. The cropped bands within each scan have disjoint rows.
Working storage beyond the page is O(m + k + maxᵢ Aᵢ) including the validated
list and output. The peak area term is zero for no scans. Overlap increases
work. These are operation and storage scales, with no measured time claim.

## Where the guarantee ends

Consider the five rows below, with # for black and . for white.

    ######
    ###..#
    #....#
    #..###
    ######

The whole page gives (0,0,6,5). Region (1,1,5,4) excludes the border,
revealing an empty middle row and producing (1,1,3,2) and (3,3,5,4).
Cropping the whole-page proposal after detection would miss this split.
Supplying the region twice yields four proposals in the same two pairs.

The rule isolates true single-column lines if each has nonempty contiguous
row support, successive supports have an empty separating row, and no other
ink intrudes. It covers the surviving pixels of a clipped line even if an
entire character was cut off. A disconnected dot and stem can look exactly
like two short lines. Bridging one empty row would silently merge the latter.
With no assured separation scale, raw is the only mode. A vertical rule can
connect two lines, and same-height columns merge even across a wide white
gutter. No layout, order beyond input sequence and y, or content guarantee
follows. Repeated text in different row runs stays distinct.

## Checks and next observation

[`lines130_test.py`](lines130_test.py) enumerates every binary 3 by 3
page and every positive integer subrectangle. Its independent oracle groups
sorted active row numbers by row minus zero-based rank. That difference
stays constant across consecutive rows and increases exactly at gaps.
Tests also cover all grayscale levels, blank pages, boundary ink, clipping,
merges, repeated inputs and invalid boxes.

For the chair's frozen comparison, retain every reference line on all 192
development pages. Count each fully isolated reference occurrence at most
once, requiring all its thresholded ink and no ink from another line.
Report misses, clipped and mixed proposals and unmatched extras separately,
including duplicate proposals. Blank or absent proposals earn no matches.
A single split, merge, omission or unmatched extra defeats exact one-to-one
isolation for that scan. Compare whole-page and supplied-box outcomes on
the same pages before attributing a loss to the reader. No register inputs
are used by this detector or these tests. The [assignment](../../coordination/WP-0130/assignment.md)
and reporting scope are pinned at `b18b198a9146cef05128daa92620e06dc8ae0669`.
