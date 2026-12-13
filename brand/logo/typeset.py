#!/usr/bin/env python3
"""Outline real fonts into SVG paths (HarfBuzz shaping => proper kerning), so the wordmark ships as pure
vector with no font dependency, and we can customise single glyphs (e.g. replace the dot of the i)."""
import io
import uharfbuzz as hb
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.recordingPen import RecordingPen
from fontTools.pens.boundsPen import BoundsPen

FONTDIR = "../../capability-test/fonts/"
_cache = {}


def load(name, variations=None):
    key = (name, tuple(sorted((variations or {}).items())))
    if key in _cache:
        return _cache[key]
    tt = TTFont(FONTDIR + name)
    tt.flavor = None
    buf = io.BytesIO()
    tt.save(buf)
    face = hb.Face(hb.Blob(buf.getvalue()))
    font = hb.Font(face)
    if variations:
        font.set_variations(variations)
    upem = face.upem
    os2 = tt["OS/2"]
    _cache[key] = (font, upem, getattr(os2, "sxHeight", 0) or 0.5 * upem)
    return _cache[key]


def shape(font, text, tracking_em=0.0, upem=1000, features=None):
    b = hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font, b, features or {"kern": True, "liga": True})
    out, x = [], 0.0
    n = len(b.glyph_infos)
    for i, (inf, pos) in enumerate(zip(b.glyph_infos, b.glyph_positions)):
        out.append(dict(gid=inf.codepoint, cluster=inf.cluster, x=x + pos.x_offset, y=pos.y_offset, adv=pos.x_advance))
        x += pos.x_advance + (tracking_em * upem if i < n - 1 else 0)
    return out, x


def glyph_contours(font, gid):
    pen = RecordingPen()
    font.draw_glyph_with_pen(gid, pen)
    contours, cur = [], []
    for op, args in pen.value:
        cur.append((op, args))
        if op in ("closePath", "endPath"):
            contours.append(cur)
            cur = []
    return contours


def _replay(contour, pen):
    for op, args in contour:
        getattr(pen, op)(*args)


def contour_bounds(contour):
    bp = BoundsPen(None)
    _replay(contour, bp)
    return bp.bounds


def text(fontfile, variations, s, size, x, y, tracking_em=0.0, anchor="start", skip_dot_at=None, features=None):
    """returns (svg path d, width_px, extras). If skip_dot_at is a character index, the dot contour of that
    glyph is omitted and its centre/size returned in extras['dot'] so a custom shape can replace it."""
    font, upem, xh = load(fontfile, variations)
    glyphs, width_u = shape(font, s, tracking_em, upem, features)
    k = size / upem
    w = width_u * k
    x0 = x - (w / 2 if anchor == "middle" else (w if anchor == "end" else 0))
    pen = SVGPathPen(None, ntos=lambda v: ("%.1f" % v).rstrip("0").rstrip("."))
    extras = {}
    for g in glyphs:
        tp = TransformPen(pen, (k, 0, 0, -k, x0 + g["x"] * k, y - g["y"] * k))
        cons = glyph_contours(font, g["gid"])
        if skip_dot_at is not None and g["cluster"] == skip_dot_at:
            bs = [contour_bounds(c) for c in cons]
            dot = max(range(len(cons)), key=lambda i: bs[i][1])        # contour sitting highest = the dot
            xmin, ymin, xmax, ymax = bs[dot]
            extras["dot"] = dict(cx=x0 + (g["x"] + (xmin + xmax) / 2) * k, cy=y - ((ymin + ymax) / 2) * k,
                                 w=(xmax - xmin) * k, h=(ymax - ymin) * k)
            cons = [c for i, c in enumerate(cons) if i != dot]
        for c in cons:
            _replay(c, tp)
    return pen.getCommands(), w, extras, xh * k


HEART = ("M0 .86C-.14 .74-1 .16-1 -.4C-1 -.8-.7 -.97-.48 -.97C-.26 -.97-.08 -.84 0 -.62"
         "C.08 -.84 .26 -.97 .48 -.97C.7 -.97 1 -.8 1 -.4C1 .16 .14 .74 0 .86Z")


def heart(cx, cy, w, color):
    s = w / 2
    return '<path fill="%s" transform="translate(%.1f %.1f) scale(%.2f)" d="%s"/>' % (color, cx, cy, s, HEART)
