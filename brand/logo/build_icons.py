#!/usr/bin/env python3
"""Build the three icon SVGs from the ChatGPT drafts.  Run from brand/logo/."""
import trace as T

SRC = "../source/"
JOBS = [
    # name, source, crop, mode, enclosed-air seeds (crop coords)
    ("mitten-book-icon", "mitten-logo-ai-v2-filled.png", (430, 100, 1110, 530), "book",
     [(305, 55), (372, 50), (340, 150)]),
    ("mitten-pair-mark", "mitten-icon-ai-flat.png", (150, 200, 1110, 1000), "flat",
     [(587, 113), (401, 133)]),
    ("mitten-lineart", "mitten-logo-ai-v1-lineart.png", (440, 110, 1100, 530), "line",
     [(369, 56), (285, 57), (328, 210)]),
]

if __name__ == "__main__":
    for name, src, crop, mode, holes in JOBS:
        for pal in ("deep",):
            w, h, layers = T.build(SRC + src, crop, mode, T.PALETTES[pal], holes)
            out = "svg/%s.svg" % name
            T.write_svg(out, w, h, layers, T.PALETTES[pal])
            print(out, w, h, [n for n, _ in layers])
