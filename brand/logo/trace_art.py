#!/usr/bin/env python3
"""Vectorise the flat-colour ChatGPT cartoons (walking book, snowman, mitten, icon sheet, vignette, garland)
into layered SVG with palette-locked colours.

Same recipe as trace_ref.py (bilateral -> bicubic upscale -> classify -> inpaint outline AA -> gaussian -> potrace),
but the classes are decided per pixel by colour, so it works on any of these images without hand-tuned crops.

classes (bottom -> top):  cream, peach, tan, red/green, navym (mid-navy body), navy (outline / ink)
 * white background (and white holes, e.g. the mug handle) is *not* drawn -> transparent SVG
 * `recolor={'red':'pine'}` swaps a class's output colour on the vector side (ChatGPT never produced the green)
"""
import re
import sys
import numpy as np
import cv2
from PIL import Image
from scipy import ndimage as ndi
import trace as T

PAL = dict(navy="#15233E", navym="#26385E", red="#A13A2C", pine="#1F5240",
           cream="#FDF8EE", peach="#EBD5BF", tan="#D9B99C")


def _disk(r):
    r = max(1, int(round(r)))
    return cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))


def dil(m, r):
    return cv2.dilate(m.astype(np.uint8), _disk(r)).astype(bool)


def despeck(m, n):
    lab, k = ndi.label(m)
    if not k:
        return m
    sizes = ndi.sum(m, lab, range(1, k + 1))
    keep = np.zeros(k + 1, bool)
    keep[1:] = sizes >= n
    return keep[lab]


def classify(rgb, sc, two_navy=False):
    """sc = upscale factor * (image px / 1254) so size rules stay comparable between images"""
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    chroma = f.max(-1) - f.min(-1)

    red = ((r - g) > 55) & (r > 100) & (lum < 185)
    dark = (lum < 118) & ~red & ((r - g) < 55)
    if two_navy:                                     # mitten: very dark outline vs lighter blue body
        ink = dark & (lum < 30)
        body = dark & (lum >= 30)
        ink |= dark & ~body & (b - r < 18)
    else:
        ink = dark
        body = np.zeros_like(dark)
    solid = ink | body | red

    white = (~solid) & (lum > 195) & (chroma < 13)   # real white: background and enclosed holes (cream has chroma >= 15)
    # cream / peach / tan.  ChatGPT's 'cream' drifts between (253,246,233) and (250,231,211) and its 'peach' is
    # (249,219,190)..(234,196,164): classify by the *smoothed* position t on the cream->peach axis, so a region
    # gets one colour instead of a mottled mix.  AA pixels next to ink (bluish/grey) do not vote.
    warm = (~solid) & ~white
    c0 = np.array([253, 246, 233], np.float32)
    ax = np.array([235, 213, 191], np.float32) - c0
    t = ((f - c0) @ ax) / float(ax @ ax)
    valid = warm & ((r - b) > 15) & (lum > 180)
    wv = valid.astype(np.float32)
    sg = 2.2 * sc
    num = cv2.GaussianBlur(t * wv, (0, 0), sg)
    den = cv2.GaussianBlur(wv, (0, 0), sg)
    ts = np.where(den > 0.02, num / np.maximum(den, 1e-6), np.nan)
    ok = ~np.isnan(ts) & valid
    if ok.any():
        ii = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
        ts = ts[ii[0], ii[1]]
    else:
        ts = np.zeros_like(t)
    lab = np.zeros(r.shape, np.int8)                 # 0 white(bg) 1 cream 2 peach 3 tan 4 red 5 body 6 ink
    lab[warm & (ts <= 0.7)] = 1
    lab[warm & (ts > 0.7)] = 2
    lab[warm & (ts > 1.3)] = 3
    # one colour per enclosed region: if a region is mostly one of cream / peach / tan, make all of it that
    # (kills the leftover mottling where ChatGPT's colour drifts across the cream|peach threshold)
    wl, wn = ndi.label(lab >= 1)
    wl = np.where(warm, wl, 0)
    for i, sl in enumerate(ndi.find_objects(wl), 1):
        if sl is None:
            continue
        reg = wl[sl] == i
        vals = lab[sl][reg]
        cnt = np.bincount(vals, minlength=4)[1:4]
        if cnt.sum() < 50 * sc * sc:
            continue
        k = int(cnt.argmax()) + 1
        if cnt[k - 1] >= 0.6 * cnt.sum():
            lab[sl][reg] = k
    lab[red] = 4
    lab[body] = 5
    lab[ink] = 6
    lab[white] = 0

    # background = white connected to the border.  The AA fringe next to it (grey / pink pixels between ink and
    # white) is *unknown*, like the outline itself: it must not vote when labels are inpainted
    cc, n = ndi.label(white)
    border = set(np.unique(np.r_[cc[0], cc[-1], cc[:, 0], cc[:, -1]])) - {0}
    bg = np.isin(cc, list(border))
    fringe = dil(bg, 2.6 * sc) & ~white & ~ink
    unknown = ink | fringe
    clean = ~unknown
    idx = ndi.distance_transform_edt(~clean, return_distances=False, return_indices=True)
    lab_f = lab[idx[0], idx[1]]
    lab_f[clean] = lab[clean]
    on_edge = unknown & (lab_f == 0)
    masks = {}
    names = {1: "cream", 2: "peach", 3: "tan", 4: "red", 5: "navym"}
    for v, name in names.items():
        masks[name] = (lab_f == v) & ~on_edge
    masks["navy"] = ink
    near_out = dil(bg, 2.6 * sc) & ~ink
    for name in ("cream", "peach", "tan", "red", "navym"):
        masks[name] &= ~near_out
    masks["_bg"] = bg
    return masks


def build(src, crop=None, scale=None, U=3, sigma=2.0, two_navy=False, pad=6, max_side=1500):
    rgb = np.array(Image.open(src).convert("RGB"))
    if crop is None:                                    # content bbox: everything that is not near-white
        f = rgb.astype(np.int16)
        solid = (f.min(-1) < 240) | ((f.max(-1) - f.min(-1)) > 14)
        ys, xs = np.where(solid)
        crop = (max(0, xs.min() - pad), max(0, ys.min() - pad), min(rgb.shape[1], xs.max() + pad), min(rgb.shape[0], ys.max() + pad))
    x0, y0, x1, y1 = crop
    rgb = cv2.bilateralFilter(rgb[y0:y1, x0:x1], 7, 28, 7)
    h, w = rgb.shape[:2]
    # work resolution: stay near ~1500 px on the long side (potrace is slow on huge bitmaps)
    U = max(1.0, min(float(U), max_side / max(h, w)))
    big = cv2.resize(rgb, (int(w * U), int(h * U)), interpolation=cv2.INTER_CUBIC)
    sc = (scale or 1.0) * U
    m = classify(big, sc, two_navy)
    a2 = sc * sc
    for k, n in (("navy", 18), ("navym", 60), ("tan", 18), ("peach", 40), ("red", 40), ("cream", 40)):
        m[k] = despeck(m[k], int(n * a2))
    old_up = T.UP
    T.UP = U
    try:
        order = [("cream", 3), ("peach", 3), ("navym", 2), ("red", 3), ("tan", 1), ("navy", 0)]
        layers = []
        clip = dil(m["_bg"], 2.6 * sc)            # fills (grown to hide seams) must stay *under* the outline, never outside it
        for name, gr in order:
            if not m[name].any():
                continue
            mk = cv2.GaussianBlur(m[name].astype(np.float32), (0, 0), sigma) > 0.5
            mk = dil(mk, gr * U / 3.0) if gr else mk
            if name != "navy":
                mk &= ~clip
            layers.append((name, T.to_path(mk, alphamax=1.2, opttol=1.0, turd=int(20 * U * U))))
    finally:
        T.UP = old_up
    return w, h, layers


def write(path, w, h, layers, recolor=None, title="The Mitten Paper Co. illustration"):
    recolor = recolor or {}
    out = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">'
           % (w, h, w, h, title), "<title>%s</title>" % title]
    for name, d in layers:
        to = recolor.get(name, name)
        if to is None:                      # layer dropped (e.g. cream body on a navy page)
            continue
        out.append('<path id="%s" fill="%s" fill-rule="evenodd" d="%s"/>' % (name, PAL[to], d))
    out.append("</svg>")
    s = "\n".join(out)
    open(path, "w").write(s)
    return len(s)


# -- job list ---------------------------------------------------------------------------------------------------------
UP = "/root/.claude/uploads/923500b2-c154-549c-8954-95aae497cb00/"
JOBS = {
    "walking-book": dict(src="4313c4f7-image.png", two_navy=False,
                         variants={"": {}, "-pine": {"red": "pine"}, "-pine-rev": {"red": "pine", "navy": "cream"}}),
    "snowman": dict(src="5098069d-image.png", two_navy=False,
                    variants={"": {}, "-pine": {"red": "pine"}, "-pine-rev": {"red": "pine", "navy": "cream", "cream": None}}),
    "mitten-navy": dict(src="eacd8132-image.png", two_navy=True, variants={"": {}}),
    "icons-sheet": dict(src="3a4f1ef0-image.png", two_navy=False, variants={"": {}}, max_side=2800),
    "vignette": dict(src="5629e473-image.png", two_navy=False, variants={"": {}}),
    "garland": dict(src="a4a7992e-image.png", two_navy=False, max_side=3200,
                    variants={"": {"cream": None}, "-pine": {"cream": None, "navy": "pine"}, "-rev": {"cream": None, "navy": "cream"}}),
}

if __name__ == "__main__":
    import os
    os.makedirs("svg/art", exist_ok=True)
    only = sys.argv[1:] or list(JOBS)
    for key in only:
        j = JOBS[key]
        w, h, layers = build(UP + j["src"], two_navy=j["two_navy"], max_side=j.get("max_side", 1500))
        for suf, rc in j["variants"].items():
            n = write("svg/art/%s%s.svg" % (key, suf), w, h, layers, rc, title="The Mitten Paper Co. - " + key)
            print("%-24s %5d x %-5d %4d KB  layers=%s" % (key + suf, w, h, n // 1024, [l for l, _ in layers]))
