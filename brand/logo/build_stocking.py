#!/usr/bin/env python3
"""Stocking / fireplace logo concepts: ChatGPT's flat drawings (traced) + geometric 'twists' added in code.
Run from brand/logo/.   Twists are plain circles/rects/lines so they stay crisp at any size."""
import numpy as np
from scipy import ndimage as ndi
import trace as T

P = dict(navy="#15233E", red="#A13A2C", cream="#FDF8EE", peach="#E7CDB3", knit="#2D4268")
SRC = "../source/"


def comps(mask, min_area=0):
    lab, k = ndi.label(mask)
    out = []
    for i in range(1, k + 1):
        m = lab == i
        a = int(m.sum())
        if a >= min_area:
            ys, xs = np.nonzero(m)
            out.append(dict(area=a, mask=m, cx=xs.mean(), cy=ys.mean()))
    out.sort(key=lambda c: -c["area"])
    return out


def path_of(mask, grow=0, sigma=1.6):
    return T.to_path(T.grow(T.smooth_up(mask, sigma), grow))


def svg(w, h, parts, title):
    s = ['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="%s">' % (w, h, w, h, title)]
    s += parts
    s.append("</svg>")
    return "\n".join(s)


def P_(name, color, mask, grow):
    return '<path id="%s" fill="%s" fill-rule="evenodd" d="%s"/>' % (name, color, path_of(mask, grow))


# ---------------------------------------------------------------- stocking
def stocking(variant):
    w, h, _, cls = T.build(SRC + "stocking-ai-a-solid.png", (330, 250, 940, 1010), "flat", T.PALETTES["deep"], (), True, True)
    navy, red = cls["navy"].copy(), cls["red"]
    pc = comps(cls["paper"], 1000)           # cuff (biggest), pencil band, heart
    cuff = pc[0]["mask"]
    others = [c for c in pc[1:]]
    heart = [c for c in others if c["cy"] > 350][0]
    band = [c for c in others if c["cy"] < 350][0]
    parts = []
    parts.append(P_("cuff", P["peach"], cuff, 4))                      # peach fur trim: stays visible on cream paper
    parts.append(P_("pencil-wood", P["peach"], band["mask"], 4))   # the wood: peach, so it shows on cream paper
    if variant != "todo":
        parts.append(P_("heart", P["cream"], heart["mask"], 4))
    else:
        navy |= ndi.binary_dilation(heart["mask"], iterations=5)       # no heart in the checklist version
    parts.append(P_("red", P["red"], red, 2))
    parts.append(P_("navy", P["navy"], navy, 0))

    body = [c for c in comps(navy, 20000)][0]["mask"]
    if variant == "calendar":
        # knit stitches = a 7-column day grid; the heart is "today"
        inner = ndi.binary_erosion(body, iterations=20)
        pitch = 47
        dots = []
        for j in range(0, 14):
            for i in range(-3, 14):
                x, y = 196 + i * pitch, 398 + j * pitch
                if not (0 <= x < w and 0 <= y < h):
                    continue
                if not inner[int(y), int(x)]:
                    continue
                if (x - heart["cx"]) ** 2 + (y - heart["cy"]) ** 2 < 64 ** 2:
                    continue
                dots.append('<circle cx="%d" cy="%d" r="7.5"/>' % (x, y))
        parts.append('<g id="stitch-grid" fill="%s">%s</g>' % (P["knit"], "".join(dots)))
    if variant == "todo":
        g = ['<g id="todo" fill="none" stroke="%s" stroke-linecap="round" stroke-linejoin="round">' % P["cream"]]
        rows = [(418, 175, True), (464, 135, False), (510, 155, False)]
        for (y, ln, done) in rows:
            x0 = 232
            if done:
                g.append('<rect x="%d" y="%d" width="30" height="30" rx="8" fill="%s" stroke="none"/>' % (x0, y - 15, P["cream"]))
                g.append('<path d="M%d %d l7 8 l13 -15" stroke="%s" stroke-width="6"/>' % (x0 + 6, y, P["navy"]))
            else:
                g.append('<rect x="%d" y="%d" width="30" height="30" rx="8" stroke-width="5"/>' % (x0, y - 15))
            g.append('<path d="M%d %d H%d" stroke-width="9"/>' % (x0 + 48, y, x0 + 48 + ln))
        g.append("</g>")
        parts.append("".join(g))
    return svg(w, h, parts, "stocking " + variant)


# --------------------------------------------------------------- fireplace
def hearth():
    w, h, _, cls = T.build(SRC + "fireplace-ai-solid.png", (220, 350, 1030, 940), "flat", T.PALETTES["deep"], (), True, True)
    navy, red = cls["navy"], cls["red"]
    pc = comps(cls["paper"], 3000)           # stocking cuff + fireplace opening
    parts = [P_("paper%d" % i, P["cream"], c["mask"], 4) for i, c in enumerate(pc)]
    parts.append(P_("red", P["red"], red, 2))
    parts.append(P_("navy", P["navy"], navy, 0))
    # binder holes along the mantel: the fireplace is also a planner
    holes = "".join('<circle cx="%d" cy="92" r="11"/>' % x for x in range(300, 760, 56))
    parts.append('<g id="binder-holes" fill="%s">%s</g>' % (P["cream"], holes))
    return svg(w, h, parts, "planner hearth")


if __name__ == "__main__":
    out = {"calendar-stocking": stocking("calendar"), "todo-stocking": stocking("todo"), "planner-hearth": hearth()}
    for k, v in out.items():
        open("svg/concepts/%s.svg" % k, "w").write(v)
        print("svg/concepts/%s.svg" % k, len(v) // 1024, "KB")
