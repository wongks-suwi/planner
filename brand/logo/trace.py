#!/usr/bin/env python3
"""Turn a flat-colour AI logo/icon (PNG) into a clean layered SVG.

Why not a plain auto-tracer: ChatGPT output has JPEG-ish noise, speckle
"texture", and a near-white paper colour that is almost the same as the
background.  So we (1) classify every pixel into a handful of brand colour
classes, (2) throw away noise, (3) upscale the class masks smoothly,
(4) trace each class with potrace, (5) stack the layers with a tiny overlap so
no hairline seams show.  Colours are re-mapped to the palette you pass in, so a
recolour is one argument, not a redraw.

usage:
  python3 trace.py <src.png> <out.svg> --crop x0,y0,x1,y1 --mode book|flat|line
                   [--palette deep|brand|ai]
"""
import argparse, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cv2
import potrace

PALETTES = {
    # "deep" = what the owner asked for after seeing the AI drafts: darker navy, darker red
    "deep":  dict(navy="#15233E", red="#A13A2C", paper="#FDF8EE", peach="#E7CDB3"),
    # original Little-Maple brand colours sampled from the first logo
    "brand": dict(navy="#1F3049", red="#B4573F", paper="#FDF9EF", peach="#F1DFCA"),
    # what ChatGPT actually drew (for comparison only)
    "ai":    dict(navy="#2A3D58", red="#BB6546", paper="#FCF7EB", peach="#E1CAB5"),
}

UP = 4  # upscale factor for smooth masks


def classify(rgb, mode, holes=(), bgwhite=False):
    """return dict of boolean masks: navy, red, peach, paper_inside (bg removed)."""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    # distance from the local paper colour
    paper = np.array([252, 246, 233], np.float32)
    d = np.sqrt(((f - paper) ** 2).sum(-1))

    lum = 0.3 * r + 0.59 * g + 0.11 * b
    navy = (d > 110) & (((r - b) < 22) | ((lum < 115) & ((r - g) < 45)))   # dark brown cuff stripes count as navy
    red = (d > 80) & ((r - b) >= 22) & ((r - g) > 35) & ~navy
    if mode == "book":
        red = (d > 62) & ((r - b) >= 22) & ((r - g) > 28) & ~navy
    if mode == "line":
        # thin lines: be generous, anti-aliasing eats thin strokes
        navy = (d > 85) & ((r - b) < 22)
        red = (d > 65) & ((r - b) >= 22) & ((r - g) > 30) & ~navy
    if mode == "book":
        # AA pixels where navy meets the peach page-edge look "red"; drop red that sits on that seam
        pe0 = (d > 30) & (d < 100) & ((r - b) > 25) & (r > g) & (g > b)
        pe0 = ndi.binary_opening(pe0, structure=np.ones((7, 7)))
        seam = ndi.binary_dilation(pe0, iterations=5) & ndi.binary_dilation(navy, iterations=3)
        red &= ~seam
    ink = navy | red

    # peach: only large, soft blobs (book page edge) – never the AA fringe of lines
    peachish = (d > 30) & (d < 100) & ((r - b) > 25) & (r > g) & (g > b) & ~ink
    peach = ndi.binary_opening(peachish, structure=np.ones((5, 5)))
    peach = ndi.binary_dilation(peach, iterations=1) & peachish
    if mode == "flat":
        peach[:] = False

    # clean tiny specks in every class
    def despeck(m, n):
        lab, k = ndi.label(m)
        if k == 0:
            return m
        sizes = ndi.sum(m, lab, range(1, k + 1))
        keep = np.zeros(k + 1, bool)
        keep[1:] = sizes >= n
        return keep[lab]

    navy = despeck(navy, 60 if mode == "book" else 25)
    red = despeck(red, 12 if mode == "line" else (90 if mode == "book" else 25))
    peach = despeck(peach, 120)

    # paper = everything else; the part touching the border is background (transparent)
    paper = ~(navy | red | peach)
    if bgwhite:
        # cream shapes that touch a pure-white background (no outline): white = bg by its blue channel
        white = b > 244
        white = ndi.binary_closing(white, iterations=1) | white
        paper &= ~white
    # bg flood: paper-class pixels connected to the border
    lab, k = ndi.label(paper)
    if bgwhite:
        border = set()
    else:
      border = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
    bg = np.isin(lab, list(border))
    # enclosed 'air' (inside the string loop etc.) that is really background
    for (hx, hy) in holes:
        if lab[hy, hx] > 0:
            bg |= (lab == lab[hy, hx])
    inside = paper & ~bg

    # specks of paper inside ink (the "texture" flecks on the red mitten) -> ink
    lab2, k2 = ndi.label(inside)
    if k2:
        sizes = ndi.sum(inside, lab2, range(1, k2 + 1))
        small = np.zeros(k2 + 1, bool)
        small[1:] = sizes < (30 if mode != "line" else 8)
        specks = small[lab2]
        # whose colour owns the surroundings?
        ring = ndi.binary_dilation(specks, iterations=3) & ~specks
        n_n = ndi.binary_dilation(navy, iterations=0) & ring
        r_n = red & ring
        # assign specks to red when red surrounds more, else navy
        lab3, k3 = ndi.label(specks)
        for i in range(1, k3 + 1):
            m = lab3 == i
            rr = ndi.binary_dilation(m, iterations=3) & ~m
            if (red & rr).sum() >= (navy & rr).sum():
                red |= m
            else:
                navy |= m
        inside &= ~specks
    return dict(navy=navy, red=red, peach=peach, paper=inside)


def smooth_up(mask, sigma):
    """upscale boolean mask UPx with soft edges, then threshold -> smooth outline"""
    h, w = mask.shape
    big = cv2.resize(mask.astype(np.float32), (w * UP, h * UP), interpolation=cv2.INTER_CUBIC)
    big = cv2.GaussianBlur(big, (0, 0), sigma)
    return big > 0.5


def grow(mask, px):
    if px <= 0:
        return mask
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * px + 1, 2 * px + 1))
    return cv2.dilate(mask.astype(np.uint8), k).astype(bool)


def to_path(mask, alphamax=1.1, opttol=0.6, turd=6):
    bm = potrace.Bitmap(~mask)
    plist = bm.trace(turdsize=turd, turnpolicy=potrace.POTRACE_TURNPOLICY_MINORITY,
                     alphamax=alphamax, opticurve=True, opttolerance=opttol)
    d = []
    f = lambda p: "%.1f %.1f" % (p.x / UP, p.y / UP)
    for curve in plist:
        d.append("M" + f(curve.start_point))
        for seg in curve.segments:
            if seg.is_corner:
                d.append("L" + f(seg.c) + " L" + f(seg.end_point))
            else:
                d.append("C" + f(seg.c1) + " " + f(seg.c2) + " " + f(seg.end_point))
        d.append("Z")
    return " ".join(d)


def build(src, crop, mode, palette, holes=(), bgwhite=False, return_cls=False):
    im = Image.open(src).convert("RGB")
    x0, y0, x1, y1 = crop
    rgb = np.array(im)[y0:y1, x0:x1]
    h, w = rgb.shape[:2]
    cls = classify(rgb, mode, holes, bgwhite)
    sig = 1.6 if mode != "line" else 1.2
    layers = []
    # bottom -> top ; small overlaps hide seams
    order = [("paper", 4), ("peach", 2), ("red", 2), ("navy", 0)]
    if mode == "line":
        order = [("red", 0), ("navy", 0)]   # pure line art: no fills, fully transparent inside
    for name, gr in order:
        m = cls[name]
        if not m.any():
            continue
        big = smooth_up(m, sig)
        big = grow(big, gr)
        layers.append((name, to_path(big)))
    if return_cls:
        return w, h, layers, cls
    return w, h, layers


def write_svg(path, w, h, layers, pal, title="The Mitten Paper Co. mitten icon"):
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">' % (w, h, w, h, title)]
    out.append("<title>%s</title>" % title)
    for name, d in layers:
        out.append('<path id="%s" fill="%s" fill-rule="evenodd" d="%s"/>' % (name, pal[name], d))
    out.append("</svg>")
    open(path, "w").write("\n".join(out))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("src"); ap.add_argument("out")
    ap.add_argument("--crop", required=True)
    ap.add_argument("--mode", default="book", choices=["book", "flat", "line"])
    ap.add_argument("--holes", default="", help="x,y;x,y seeds (crop coords) of enclosed areas that are really background")
    ap.add_argument("--palette", default="deep", choices=list(PALETTES))
    a = ap.parse_args()
    crop = tuple(int(v) for v in a.crop.split(","))
    holes = [tuple(int(v) for v in t.split(',')) for t in a.holes.split(';') if t]
    w, h, layers = build(a.src, crop, a.mode, PALETTES[a.palette], holes)
    write_svg(a.out, w, h, layers, PALETTES[a.palette])
    print("wrote", a.out, w, h, [n for n, _ in layers])
