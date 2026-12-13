#!/usr/bin/env python3
"""Wordmark options for "The Mitten Paper Co." – all outlined, pure SVG."""
import typeset as T

NAVY, RED, CREAM, PEACH = "#15233E", "#A13A2C", "#FDF8EE", "#E7CDB3"
FR = "FrauncesVAR-100-900-latin.woff2"

SPECS = {
    "A": dict(name="A · Fraunces Soft", file=FR, var={"wght": 700, "opsz": 72, "SOFT": 100, "WONK": 1},
              note="นุ่ม โค้งมน มีเสน่ห์ แต่ยังดูมีระดับ"),
    "B": dict(name="B · Fraunces Classic", file=FR, var={"wght": 640, "opsz": 144, "SOFT": 0, "WONK": 0},
              note="คมขึ้น หรูขึ้น ดูเป็นร้านเครื่องเขียนพรีเมียม"),
    "C": dict(name="C · Playfair Display", file="Playfair-700-latin.woff2", var={"wght": 700},
              note="เส้นหนาบางตัดกัน สไตล์นิตยสาร"),
    "D": dict(name="D · Cormorant Garamond", file="Cormorant-700-latin.woff2", var={"wght": 700},
              note="เรียวสง่า หรูมาก แต่บางเมื่อย่อเล็ก"),
    "E": dict(name="E · Lora", file="Lora-700-latin.woff2", var={"wght": 700},
              note="อุ่นแบบหนังสือ อ่านง่าย (ใกล้ตัวที่ ChatGPT วาด)"),
    "F": dict(name="F · Nunito lowercase", file="Nunito-800-latin.woff2", var={"wght": 800}, title="the mitten",
              note="กลมเป็นกันเอง แต่เสี่ยงดูเด็ก"),
}
LABEL = "Jost-500-latin.woff2"
TAG = "Jost-400-latin.woff2"


def wordmark(spec, heart=False, dark=False, width=380):
    ink = CREAM if dark else NAVY
    acc = PEACH if dark else RED
    hcol = "#E4725A" if dark else RED
    title = spec.get("title", "The Mitten")
    _, w100, _, _ = T.text(spec["file"], spec["var"], title, 100, 0, 0)
    size = 100 * width / w100
    d, w, ex, xh = T.text(spec["file"], spec["var"], title, size, 300, 118, anchor="middle",
                          skip_dot_at=5 if heart else None)
    parts = ['<path fill="%s" d="%s"/>' % (ink, d)]
    if heart and "dot" in ex:
        dt = ex["dot"]
        parts.append(T.heart(dt["cx"], dt["cy"] - dt["h"] * 0.05, max(dt["w"], dt["h"]) * 1.55, hcol))
    d2, w2, _, _ = T.text(LABEL, {"wght": 500}, "PAPER CO.", 29, 300, 183, tracking_em=0.5, anchor="middle")
    parts.append('<path fill="%s" d="%s"/>' % (acc, d2))
    ly = 183 - 29 * 0.36
    for sgn in (-1, 1):
        x1 = 300 + sgn * (w2 / 2 + 26)
        x2 = x1 + sgn * 84
        parts.append('<path d="M%.1f %.1fH%.1f" stroke="%s" stroke-width="2" stroke-linecap="round"/>' % (x1, ly, x2, acc))
    d3, w3, _, _ = T.text(TAG, {"wght": 400}, "PLAN A BETTER YOU", 16, 300, 232, tracking_em=0.38, anchor="middle")
    parts.append('<path fill="%s" d="%s"/>' % (ink, d3))
    for sgn in (-1, 1):
        parts.append('<circle cx="%.1f" cy="%.1f" r="2.6" fill="%s"/>' % (300 + sgn * (w3 / 2 + 22), 232 - 5.6, ink))
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 600 262" role="img" aria-label="The Mitten Paper Co. – Plan a better you">%s</svg>' % "".join(parts)


if __name__ == "__main__":
    import os
    os.makedirs("svg/wordmark", exist_ok=True)
    for k, sp in SPECS.items():
        open("svg/wordmark/option-%s.svg" % k, "w").write(wordmark(sp))
    open("svg/wordmark/option-A-heart.svg", "w").write(wordmark(SPECS["A"], heart=True))
    print("ok")
