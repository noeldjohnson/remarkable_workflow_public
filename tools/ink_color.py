#!/usr/bin/env python3
"""ink_color. Restore pen colors in an annotated PDF exported by rmapi.

    python ink_color.py annotated.pdf color.pdf

`rmapi geta` renders handwriting onto the PDF. It records each stroke's pen
color with rg, the fill color, and then draws the stroke with S, which paints
in the stroke color, so every stroke comes out black. This copies each rg in
the ink layer to an RG beside it. Nothing else changes.

The ink layer is the stream rmapi appends as the last entry of a page's
Contents. A page is touched only when that stream starts with q and holds
nothing but path and color operators, so the document's own text and figures
are never recolored.

Prints how many strokes were recolored and on which pages. Exits with status 2
when there was nothing to recolor.

Needs pikepdf.
"""
import sys

INK_OPS = {"q", "Q", "w", "rg", "RG", "g", "G", "m", "l", "c", "v", "y", "h", "S", "s",
           "f", "F", "f*", "B", "B*", "b", "b*", "n", "J", "j", "d", "M", "gs", "cm", "re"}


def recolor(src, dst):
    """Write a color copy of src to dst.

    Returns (strokes recolored, pages touched, strokes left black). Writes
    nothing when no stroke carries a color.
    """
    import pikepdf
    pdf = pikepdf.open(src)
    pages, strokes, black = [], 0, 0
    for n, page in enumerate(pdf.pages, 1):
        arr = page.obj.get("/Contents")
        if not isinstance(arr, pikepdf.Array) or len(arr) < 2:
            continue
        last = arr[len(arr) - 1]
        ops = pikepdf.parse_content_stream(last)
        if not ops or str(ops[0][1]) != "q" or any(str(o) not in INK_OPS for _, o in ops):
            continue
        # Each stroke is w, then rg when rmapi knows the pen color, then the
        # path and S. rmapi omits rg for a color it does not know. Resetting
        # the stroke color to black at each stroke keeps such a stroke black
        # and stops it from inheriting the color of the stroke before it.
        out, colored, drawn = [], 0, 0
        for operands, op in ops:
            if str(op) == "w":
                out.append(([0], pikepdf.Operator("G")))
            out.append((operands, op))
            if str(op) == "rg":
                out.append((operands, pikepdf.Operator("RG")))
                colored += 1
            elif str(op) == "S":
                drawn += 1
        if colored:
            last.write(pikepdf.unparse_content_stream(out))
            pages.append(n)
            strokes += colored
            black += drawn - colored
    if not strokes:
        return 0, [], 0
    pdf.save(dst)
    return strokes, pages, black


def report(strokes, pages, black):
    msg = "%d strokes recolored on pages %s" % (strokes, ", ".join(map(str, pages)))
    if black:
        msg += ". %d strokes in a pen color rmapi does not know stay black" % black
    return msg


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    s, p, b = recolor(sys.argv[1], sys.argv[2])
    if not s:
        print("NO COLOR. No ink layer with a pen color was found.")
        sys.exit(2)
    print("COLOR. " + report(s, p, b))
