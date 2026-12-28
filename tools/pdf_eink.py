#!/usr/bin/env python3
"""pdf_eink. Darken the type in a PDF for an e-ink screen.

    python pdf_eink.py in.pdf out.pdf [--thicken 0.2]

Thin type has low contrast on e-ink. This draws every glyph filled and outlined
with a line of the given width in points, which thickens the type, math and
tables included. 0.2 reads well for a journal article set in 11 or 12 point
type. Pass --thicken 0 to copy the file unchanged.

Pages, margins, and pagination are never touched. A scanned PDF is unchanged,
since its pages are images.

Needs pikepdf.
"""
import sys


def darken(src, out, thicken=0.2):
    """Write a darkened copy of src to out. Returns the number of pages."""
    import pikepdf
    pdf = pikepdf.open(src)
    if thicken:
        # Text render mode 2 fills and strokes each glyph. The line width sets
        # how much weight the stroke adds.
        prefix = ("2 Tr %.3f w\n" % thicken).encode()
        for page in pdf.pages:
            page.contents_add(pikepdf.Stream(pdf, prefix), prepend=True)
    pdf.save(out)
    return len(pdf.pages)


if __name__ == "__main__":
    args = sys.argv[1:]
    thicken = 0.2
    if "--thicken" in args:
        i = args.index("--thicken")
        thicken = float(args[i + 1])
        del args[i:i + 2]
    if len(args) != 2:
        sys.exit(__doc__)
    n = darken(args[0], args[1], thicken)
    print("WROTE %s. %d pages. Stroke %.2f pt." % (args[1], n, thicken))
