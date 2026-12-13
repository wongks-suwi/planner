#!/usr/bin/env python3
"""The Mitten Paper Co. – logo lockups (icon + outlined wordmark).  Run from brand/logo/."""
import os, re
import trace_ref as R
import wordmarks as W

LIGHT = dict(navy="#15233E", red="#A13A2C", paper="#FDF8EE", peach="#EBD5BF", tan="#D9B99C")
# reversed for navy backgrounds: outline turns cream, pages become a lifted navy
DARK = dict(navy="#FDF8EE", red="#C0493B", paper="#1D3157", peach="#2D4776", tan="#C9B396")

_w, _h, LAYERS = R.build("../source/mitten-book-ai-ref.jpg", (349, 279, 688, 546))
ICON_W, ICON_H = _w, _h


def icon_svg(pal, x=0, y=0, width=None):
    width = width or ICON_W
    height = width * ICON_H / ICON_W
    paths = "".join('<path fill="%s" fill-rule="evenodd" d="%s"/>' % (pal[n], d) for n, d in LAYERS)
    return '<svg x="%.1f" y="%.1f" width="%.1f" height="%.1f" viewBox="0 0 %d %d">%s</svg>' % (x, y, width, height, ICON_W, ICON_H, paths), height


def nest(svg, x, y, w):
    h = w * 262 / 600
    return re.sub(r'^<svg [^>]*?viewBox="0 0 600 262"[^>]*>', '<svg x="%.1f" y="%.1f" width="%.1f" height="%.1f" viewBox="0 0 600 262">' % (x, y, w, h), svg), h


def wm(dark):
    return W.wordmark(W.SPECS["A"], heart=True, dark=dark)


def stacked(dark=False, bg=None):
    pal = DARK if dark else LIGHT
    ic, ih = icon_svg(pal, 155, 30, 330)
    w, wh = nest(wm(dark), 20, 30 + ih + 4, 600)
    H = 30 + ih + 4 + wh + 20
    back = '<rect width="640" height="%.0f" fill="%s"/>' % (H, bg) if bg else ""
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 %.0f" role="img" aria-label="The Mitten Paper Co. – Plan a better you">%s%s%s</svg>' % (H, back, ic, w)


def horizontal(dark=False, bg=None):
    pal = DARK if dark else LIGHT
    ic, ih = icon_svg(pal, 20, 24, 250)
    w, wh = nest(wm(dark), 270, 24 + ih / 2 - 262 * 520 / 600 / 2, 520)
    H = 24 + ih + 24
    back = '<rect width="810" height="%.0f" fill="%s"/>' % (H, bg) if bg else ""
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 810 %.0f" role="img" aria-label="The Mitten Paper Co.">%s%s%s</svg>' % (H, back, ic, w)


def badge(dark=True):
    """round avatar: icon only"""
    pal = DARK if dark else LIGHT
    bgc = "#15233E" if dark else "#FDF8EE"
    ring = "#E7CDB3" if dark else "#15233E"
    iw = 196
    ic, ih = icon_svg(pal, 150 - iw / 2, 150 - iw * ICON_H / ICON_W / 2, iw)
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300" role="img" aria-label="The Mitten Paper Co. icon">'
            '<circle cx="150" cy="150" r="146" fill="%s"/><circle cx="150" cy="150" r="134" fill="none" stroke="%s" stroke-width="2.5"/>%s</svg>') % (bgc, ring, ic)


if __name__ == "__main__":
    os.makedirs("svg/logo", exist_ok=True)
    out = {
        "logo-stacked": stacked(False), "logo-stacked-reversed": stacked(True, "#15233E"),
        "logo-horizontal": horizontal(False), "logo-horizontal-reversed": horizontal(True, "#15233E"),
        "icon-badge-navy": badge(True), "icon-badge-cream": badge(False),
    }
    for k, v in out.items():
        open("svg/logo/%s.svg" % k, "w").write(v)
        print(k, len(v) // 1024, "KB")
