#!/usr/bin/env python3
"""Trace the 'book + mitten' reference icon (dark outline, red cover, cream pages, tan lines, navy ribbon)
into layered SVG.

Two ideas keep the result clean:
 * upscale the *photo* first (bicubic) and classify at that size, so edges follow the sub-pixel iso-contour
   instead of a 1-pixel staircase (a staircase makes potrace emit thousands of tiny curve segments);
 * outline pixels are 'inpainted' with the neighbouring fill, so every fill runs *under* the outline."""
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi
import trace as T

CROP_L = (165, 230, 892, 800)          # icon in mitten-book-ai-ref-large.jpg
PAL = dict(navy="#15233E", red="#A13A2C", paper="#FDF8EE", peach="#EBD5BF", tan="#D9B99C")


def _disk(r):
    r = max(1, int(r))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dil(m, r):
    return cv2.dilate(m.astype(np.uint8), _disk(r)).astype(bool)


def classify(rgb, sc):
    """sc = pixels per original-source pixel (all sizes below are expressed in source pixels * sc)"""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    d = np.sqrt(((f - np.array([250, 246, 240], np.float32)) ** 2).sum(-1))

    red = ((r - g) > 55) & (r > 100) & (lum < 175)
    ink = (lum < 132) & ~red & ((r - g) < 55)            # brown outline + navy ribbon -> brand navy
    fill = ~ink

    lab = np.zeros(r.shape, np.int8)                       # 0 paper, 1 peach (big soft), 2 tan (thin lines), 3 red
    warm = (d > 38) & fill & ~red
    k = max(3, int(round(6 * sc)))
    big = cv2.morphologyEx(warm.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k, k), np.uint8)).astype(bool)
    big = dil(big, 2 * sc) & warm
    thin = warm & ~big
    k2 = max(3, int(round(3.2 * sc)))          # real text lines are ~6 source px thick; AA hairlines beside the outline are 1-2
    thin = cv2.morphologyEx(thin.astype(np.uint8), cv2.MORPH_OPEN, np.ones((k2, k2), np.uint8)).astype(bool)
    lab[big] = 1
    lab[thin] = 2
    # a 'tan' blob that is not a long thin line is just darker shading -> peach
    tl, tn = ndi.label(lab == 2)
    for i, sl in enumerate(ndi.find_objects(tl), 1):
        hh, ww = sl[0].stop - sl[0].start, sl[1].stop - sl[1].start
        if max(hh, ww) < 4 * min(hh, ww):
            lab[tl == i] = 1
    lab[red & fill] = 3
    idx = ndi.distance_transform_edt(~fill, return_distances=False, return_indices=True)
    lab_f = lab[idx[0], idx[1]]
    lab_f[fill] = lab[fill]

    paper = (lab == 0) & fill
    cc, n = ndi.label(paper)
    border = set(np.unique(np.r_[cc[0], cc[-1], cc[:, 0], cc[:, -1]])) - {0}
    bg = np.isin(cc, list(border))
    on_bg_edge = ink & bg[idx[0], idx[1]]                  # outline pixels whose nearest fill is background
    masks = {}
    for name, v in (("paper", 0), ("peach", 1), ("tan", 2), ("red", 3)):
        masks[name] = (lab_f == v) & ~bg & ~on_bg_edge
    near_out = dil(bg, 3 * sc)               # AA fringe right outside the outline: never peach/tan
    for kk in ("peach", "tan"):
        masks["paper"] |= masks[kk] & near_out & ~bg
        masks[kk] &= ~near_out
    masks["navy"] = ink
    return masks


def despeck(m, n):
    lab, k = ndi.label(m)
    if not k:
        return m
    sizes = ndi.sum(m, lab, range(1, k + 1))
    keep = np.zeros(k + 1, bool)
    keep[1:] = sizes >= n
    return keep[lab]


def build(src, crop, pal=PAL, scale=2.05, U=3, sigma=2.2):
    """scale: resolution of this source relative to the first 340px reference (for size-based rules)"""
    rgb = np.array(Image.open(src).convert("RGB"))
    x0, y0, x1, y1 = crop
    rgb = cv2.bilateralFilter(rgb[y0:y1, x0:x1], 7, 35, 7)
    h, w = rgb.shape[:2]
    big = cv2.resize(rgb, (w * U, h * U), interpolation=cv2.INTER_CUBIC)
    sc = scale * U
    m = classify(big, sc)
    a2 = sc * sc
    for k, n in (("navy", 20), ("tan", 20), ("peach", 60), ("red", 60)):
        m[k] = despeck(m[k], int(n * a2))
    old_up = T.UP
    T.UP = U                                                # masks are already at U x ; coordinates divide by U
    try:
        order = [("paper", 5), ("peach", 3), ("red", 3), ("tan", 1), ("navy", 0)]
        layers = []
        for name, gr in order:
            mk = cv2.GaussianBlur(m[name].astype(np.float32), (0, 0), sigma) > 0.5
            mk = dil(mk, gr * U / 4.0) if gr else mk
            layers.append((name, T.to_path(mk, alphamax=1.2, opttol=1.0, turd=int(25 * U * U / 4))))
    finally:
        T.UP = old_up
    return w, h, layers


if __name__ == "__main__":
    w, h, layers = build("../source/mitten-book-ai-ref-large.jpg", CROP_L)
    T.write_svg("svg/mitten-book-ref.svg", w, h, layers, PAL, title="The Mitten Paper Co. icon")
    import re
    s = open("svg/mitten-book-ref.svg").read()
    print(w, h, len(s) // 1024, "KB", [(m.group(1), m.group(2).count("C")) for m in re.finditer(r'id="(\w+)".*?d="([^"]*)"', s) if False] or "")
    for m in re.finditer(r'<path id="(\w+)"[^>]*? d="([^"]*)"', s):
        print(" ", m.group(1), m.group(2).count("C"), "curves")
