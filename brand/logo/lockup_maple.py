#!/usr/bin/env python3
"""Lockups that re-use the layout of the 'Little Maple Paper Co.' reference logo with *our* name.
 v1 'faithful' : exactly the reference art (maple leaf stays) + our name set in Lora (closest to the reference serif)
 v2 'brand'    : same layout, but the maple leaf becomes a line-art mitten (on a string, like the leaf stem),
                 the small falling leaf becomes a heart, name in the brand wordmark (Fraunces Soft + heart-dot i)
Run from brand/logo/."""
import os
import re
import trace_logo as L
import wordmarks as W

LIGHT = dict(navy="#15233E", red="#A13A2C", peach="#EBD5BF", ink="#15233E")
DARK = dict(navy="#FDF8EE", red="#D9604C", peach="#2D4776", ink="#FDF8EE")

(CW, CH), MASKS, U, SIGMA = L.build()
LAYERS = dict(L.layers(MASKS, U, SIGMA))

HEART = "M50 88 C20 66 6 48 6 32 C6 18 16 8 28 8 C38 8 46 14 50 22 C54 14 62 8 72 8 C84 8 94 18 94 32 C94 48 80 66 50 88Z"


def mitten(pal):
    """line-art mitten, local box 100 x 130, stroke weight like the leaf outline"""
    import math
    s = pal["red"]
    hand = ("M21 101 C15 90 7 81 5 69 C3 58 8 49 16 50 C23 51 27 58 31 66 "
            "C28 46 33 22 52 12 C70 3 87 17 88 42 C89 64 83 86 79 101")
    thumb = '<path d="M16 50 C20 56 25 64 31 70" stroke-width="2.6"/>'
    cuff = '<rect x="16" y="101" width="68" height="25" rx="6"/>'
    ticks = "".join('<path d="M%d 105 V122"/>' % x for x in (29, 41, 53, 65, 77)[:4])
    flake = ""
    cx, cy, r = 60, 50, 12.5
    for k in range(3):
        a = math.radians(90 + 60 * k)
        dx, dy = r * math.cos(a), r * math.sin(a)
        flake += '<path d="M%.1f %.1f L%.1f %.1f"/>' % (cx - dx, cy - dy, cx + dx, cy + dy)
        for sg in (-1, 1):                              # tiny V ticks at the arm ends
            ex, ey = cx + sg * dx, cy + sg * dy
            for da in (-35, 35):
                aa = a + math.radians(da) + (math.pi if sg < 0 else 0)
                flake += '<path d="M%.1f %.1f L%.1f %.1f" stroke-width="2.4"/>' % (ex, ey, ex - 4.2 * math.cos(aa), ey - 4.2 * math.sin(aa))
    return ('<g fill="none" stroke="%s" stroke-width="3.6" stroke-linecap="round" stroke-linejoin="round">'
            '<path d="%s"/>%s%s%s%s</g>') % (s, hand, thumb, cuff, ticks, flake)


def art(pal, kind):
    """returns (svg-fragment, w, h) in crop pixel units"""
    parts = []
    if "peach" in LAYERS:
        parts.append('<path fill="%s" fill-rule="evenodd" d="%s"/>' % (pal["peach"], LAYERS["peach"]))
    if kind == "v1":
        for n in ("leaf", "stem", "leafsm"):
            if n in LAYERS:
                parts.append('<path fill="%s" fill-rule="evenodd" d="%s"/>' % (pal["red"], LAYERS[n]))
    else:
        if "stem" in LAYERS:                                   # the old leaf stem becomes the mitten string
            parts.append('<path fill="%s" fill-rule="evenodd" d="%s"/>' % (pal["red"], LAYERS["stem"]))
        # mitten: 100x130 box -> 1.22x, centred on the stem axis (crop x ~ 440), cuff just above the stem
        sc = 1.42
        parts.append('<g transform="translate(%.1f %.1f) scale(%.3f)">%s</g>' % (440 - 50 * sc + 3, 214 - 126 * sc, sc, mitten(pal)))
        parts.append('<g transform="translate(742 128) rotate(14 25 25) scale(.5)"><path fill="%s" d="%s"/></g>' % (pal["red"], HEART))
    parts.append('<path fill="%s" fill-rule="evenodd" d="%s"/>' % (pal["navy"], LAYERS["navy"]))
    return "".join(parts)


FR = W.FR
V1 = dict(file=FR, var={"wght": 520, "opsz": 96, "SOFT": 20, "WONK": 0})      # lighter, closest to the reference serif
V2 = W.SPECS["A"]                                                           # brand wordmark (Fraunces Soft, wght 700)


def wm(spec, heart, dark, width=380, tagline=True):
    """same pieces as wordmarks.wordmark(), but spaced like the reference (PAPER CO. and tagline sit closer)"""
    import typeset as T
    ink = W.CREAM if dark else W.NAVY
    acc = W.PEACH if dark else W.RED
    hcol = "#E4725A" if dark else W.RED
    _, w100, _, _ = T.text(spec["file"], spec["var"], "The Mitten", 100, 0, 0)
    size = 100 * width / w100
    d, w, ex, xh = T.text(spec["file"], spec["var"], "The Mitten", size, 300, 118, anchor="middle", skip_dot_at=5 if heart else None)
    parts = ['<path fill="%s" d="%s"/>' % (ink, d)]
    if heart and "dot" in ex:
        dt = ex["dot"]
        parts.append(T.heart(dt["cx"], dt["cy"] - dt["h"] * 0.05, max(dt["w"], dt["h"]) * 1.55, hcol))
    LY, TY = 160, 196
    d2, w2, _, _ = T.text(W.LABEL, {"wght": 500}, "PAPER CO.", 24, 300, LY, tracking_em=0.42, anchor="middle")
    parts.append('<path fill="%s" d="%s"/>' % (acc, d2))
    for sgn in (-1, 1):
        x1 = 300 + sgn * (w2 / 2 + 22)
        parts.append('<path d="M%.1f %.1fH%.1f" stroke="%s" stroke-width="1.8" stroke-linecap="round"/>' % (x1, LY - 24 * 0.36, x1 + sgn * 70, acc))
    if tagline:
        d3, w3, _, _ = T.text(W.TAG, {"wght": 400}, "PLAN A BETTER YOU", 14.5, 300, TY, tracking_em=0.36, anchor="middle")
        parts.append('<path fill="%s" d="%s"/>' % (ink, d3))
        for sgn in (-1, 1):
            parts.append('<circle cx="%.1f" cy="%.1f" r="2.3" fill="%s"/>' % (300 + sgn * (w3 / 2 + 20), TY - 5, ink))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 262">%s</svg>' % "".join(parts)


def compose(kind, dark=False, bg=None, tagline=True):
    pal = DARK if dark else LIGHT
    s = 330 / 801.0                        # art content is 801 px wide in the reference
    ax, ay = 320 - 420.5 * s, 30 - 18 * s
    art_svg = '<svg x="%.1f" y="%.1f" width="%.1f" height="%.1f" viewBox="0 0 %d %d">%s</svg>' % (ax, ay, CW * s, CH * s, CW, CH, art(pal, kind))
    word = wm(V1, False, dark, tagline=tagline) if kind == "v1" else wm(V2, True, dark, tagline=tagline)
    word = re.sub(r'^<svg [^>]*?viewBox="0 0 600 262"[^>]*>', '<svg x="20" y="%.1f" width="600" height="262" viewBox="0 0 600 262">' % WORD_Y, word)
    H = WORD_Y + (196 + 22 if tagline else 160 + 16)
    back = '<rect width="640" height="%.0f" fill="%s"/>' % (H, bg) if bg else ""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 %.0f" role="img" aria-label="The Mitten Paper Co. – Plan a better you">%s%s%s</svg>'
            % (H, back, art_svg, word))


WORD_Y = 110

if __name__ == "__main__":
    os.makedirs("svg/logo", exist_ok=True)
    out = {
        "logo-ref-v1-faithful": compose("v1"),
        "logo-ref-v2-brand": compose("v2"),
        "logo-ref-v2-brand-reversed": compose("v2", True, "#15233E"),
        # chosen master logo (v1: the reference with the maple leaf kept) -> primary names
        "logo-primary": compose("v1"),
        "logo-primary-reversed": compose("v1", True, "#15233E"),
        "logo-primary-notag": compose("v1", tagline=False),
        "logo-primary-reversed-notag": compose("v1", True, "#15233E", tagline=False),
        "logo-primary-reversed-notag-clear": compose("v1", True, None, tagline=False),
    }
    for k, v in out.items():
        open("svg/logo/%s.svg" % k, "w").write(v)
        print(k, len(v) // 1024, "KB")
