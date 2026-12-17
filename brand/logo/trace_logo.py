#!/usr/bin/env python3
"""Trace the line-art part (open book, leaf, sparkles, dashed trail) of the 'Little Maple' reference logo
(../source/little-maple-ref.png) into palette-locked SVG layers, split so the maple leaf can be swapped.

layers (bottom -> top): peach (page shading) · leaf (big red leaf outline + veins) · stem (red, below the leaf) ·
                        leafsm (small solid red leaf) · navy (book, sparkles, dashed trail)
Coordinates stay in *source pixels* of the crop, so a hand-drawn replacement for the leaf can be placed with the same numbers."""
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi
import trace as T
from trace_art import dil, despeck

SRC = "../source/little-maple-ref.png"
CROP = (350, 176, 1192, 520)           # x0, y0, x1, y1 in the 1535x1024 reference
LEAF_BOX = (290, 20, 600, 215)         # (x0,y0,x1,y1) in *crop* coordinates: big leaf (above the stem cut)
LEAF_CUT_Y = 210                       # crop y: red below this is the stem that runs down into the book
SMALL_BOX = (720, 100, 810, 200)       # small solid leaf, crop coordinates
PAL = dict(navy="#15233E", red="#A13A2C", peach="#EBD5BF")


def build(U=4, sigma=1.5):
    rgb = np.array(Image.open(SRC).convert("RGB"))
    x0, y0, x1, y1 = CROP
    rgb = rgb[y0:y1, x0:x1]
    h, w = rgb.shape[:2]
    big = cv2.resize(rgb, (w * U, h * U), interpolation=cv2.INTER_CUBIC).astype(np.float32)
    r, g, b = big[..., 0], big[..., 1], big[..., 2]
    bgc = np.median(np.r_[rgb[:6].reshape(-1, 3), rgb[-6:].reshape(-1, 3)], axis=0)
    d = np.abs(big - bgc).sum(-1)

    # line colours: red where it is clearly warm-saturated, navy where dark/blue
    red_full = np.abs(np.array([161, 58, 44], np.float32) - bgc).sum()
    navy_full = np.abs(np.array([21, 35, 62], np.float32) - bgc).sum()
    redish = (r - g) > 48
    red = redish & (d > 0.5 * red_full)
    navy = (~redish) & (d > 0.5 * navy_full)
    # peach: faint warm fill (page shading); AA rings around lines are thin and removed by the opening
    peach = (~red) & (~navy) & (d > 36) & (d < 190) & ((r - b) > 14)
    k = max(3, int(round(2.2 * U)))
    peach = cv2.morphologyEx(peach.astype(np.uint8), cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(bool)
    peach = despeck(peach, 400 * U * U / 4)
    red = despeck(red, 14 * U * U)
    navy = despeck(navy, 14 * U * U)

    # split red into big leaf / stem / small leaf by position
    yy, xx = np.mgrid[0:red.shape[0], 0:red.shape[1]]
    def box(bx):
        return (xx >= bx[0] * U) & (xx < bx[2] * U) & (yy >= bx[1] * U) & (yy < bx[3] * U)
    small = red & box(SMALL_BOX)
    leaf = red & (yy < LEAF_CUT_Y * U) & ~small          # every red pixel above the cut that is not the small leaf
    stem = red & (yy >= LEAF_CUT_Y * U) & ~small
    return (w, h), dict(peach=peach, leaf=leaf, stem=stem, leafsm=small, navy=navy), U, sigma


def layers(masks, U, sigma, keep=None):
    old = T.UP
    T.UP = U
    out = []
    try:
        for name, gr in (("peach", 3), ("leaf", 0), ("stem", 0), ("leafsm", 0), ("navy", 0)):
            if keep and name not in keep:
                continue
            m = masks[name]
            if not m.any():
                continue
            mk = cv2.GaussianBlur(m.astype(np.float32), (0, 0), sigma * U / 2) > 0.5
            mk = dil(mk, gr * U / 3.0) if gr else mk
            out.append((name, T.to_path(mk, alphamax=1.15, opttol=0.8, turd=int(10 * U * U / 4))))
    finally:
        T.UP = old
    return out


if __name__ == "__main__":
    import sys
    (w, h), masks, U, sigma = build()
    ls = layers(masks, U, sigma)
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d">' % (w, h, w, h)]
    for n, dd in ls:
        out.append('<path id="%s" fill="%s" fill-rule="evenodd" d="%s"/>' % (n, PAL["peach" if n == "peach" else "navy" if n == "navy" else "red"], dd))
    out.append("</svg>")
    open("svg/little-maple-art-trace.svg", "w").write("\n".join(out))
    print(w, h, [(n, len(dd) // 1024) for n, dd in ls])
