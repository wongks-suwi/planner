#!/usr/bin/env python3
"""Trace the 'book + mitten' reference icon (dark outline, red cover, cream pages, tan lines, navy ribbon)
into layered SVG.  Outline pixels are 'inpainted' with the neighbouring fill so every fill runs *under*
the outline (no gaps), then the outline is drawn on top."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import trace as T

PAL = dict(navy="#15233E", red="#A13A2C", paper="#FDF8EE", peach="#EBD5BF", tan="#D9B99C")


def classify(rgb):
    f = rgb.astype(np.float32)
    r, g, b = f[..., 0], f[..., 1], f[..., 2]
    lum = 0.3 * r + 0.59 * g + 0.11 * b
    paper_rgb = np.array([250, 246, 240], np.float32)
    d = np.sqrt(((f - paper_rgb) ** 2).sum(-1))

    red = ((r - g) > 55) & (r > 100) & (lum < 175)
    ink = (lum < 132) & ~red & ((r - g) < 55)          # brown outline + navy ribbon -> brand navy
    ink = ndi.binary_opening(ink, structure=np.ones((2, 2))) | (ink & ndi.binary_dilation(ndi.binary_erosion(ink)))
    fill = ~ink

    # labels for fills: 0 paper, 1 peach(big soft areas), 2 tan(thin lines), 3 red
    lab = np.zeros(r.shape, np.int8)
    warm = (d > 38) & fill & ~red
    big = ndi.binary_opening(warm, structure=np.ones((6, 6)))
    big = ndi.binary_dilation(big, iterations=2) & warm
    lab[big] = 1
    lab[warm & ~big] = 2
    lab[red & fill] = 3
    # outline pixels take the label of the nearest fill pixel (so fills sit under the outline)
    idx = ndi.distance_transform_edt(~fill, return_distances=False, return_indices=True)
    lab_f = lab[idx[0], idx[1]]
    lab_f[fill] = lab[fill]

    # background = paper-labelled area connected to the border *when ink is a wall*
    paper = (lab == 0) & fill
    cc, k = ndi.label(paper)
    border = set(np.unique(np.r_[cc[0], cc[-1], cc[:, 0], cc[:, -1]])) - {0}
    bg = np.isin(cc, list(border))
    bg_ext = ndi.binary_dilation(bg, iterations=6)            # let the nearest-fill logic hand the outline to the outside
    outside = ndi.binary_dilation(bg, iterations=1) | (ink & (idx_to_bg(bg, ink, idx)))
    masks = {}
    for name, v in (("paper", 0), ("peach", 1), ("tan", 2), ("red", 3)):
        m = (lab_f == v) & ~bg & ~idx_bg_mask(bg, idx, ink)
        masks[name] = m
    masks["navy"] = ink
    near_out = ndi.binary_dilation(bg, iterations=7)
    for k in ("peach", "tan"):
        masks[k] = masks[k] & ~near_out
    return masks


def idx_to_bg(bg, ink, idx):
    return bg[idx[0], idx[1]] & ink


def idx_bg_mask(bg, idx, ink):
    """outline pixels whose nearest fill pixel is background"""
    return ink & bg[idx[0], idx[1]]


def despeck(m, n):
    lab, k = ndi.label(m)
    if not k:
        return m
    sizes = ndi.sum(m, lab, range(1, k + 1))
    keep = np.zeros(k + 1, bool)
    keep[1:] = sizes >= n
    return keep[lab]


def build(src, crop, pal=PAL, sigma=4.0):
    rgb = np.array(Image.open(src).convert("RGB"))
    x0, y0, x1, y1 = crop
    rgb = rgb[y0:y1, x0:x1]
    import cv2
    rgb = cv2.bilateralFilter(rgb, 5, 35, 5)
    h, w = rgb.shape[:2]
    m = classify(rgb)
    m["navy"] = despeck(m["navy"], 20)
    m["tan"] = despeck(m["tan"], 20)
    m["peach"] = despeck(m["peach"], 60)
    m["red"] = despeck(m["red"], 60)
    order = [("paper", 5), ("peach", 3), ("red", 3), ("tan", 1), ("navy", 0)]
    layers = []
    for name, gr in order:
        big = T.grow(T.smooth_up(m[name], sigma), gr)
        layers.append((name, T.to_path(big, alphamax=1.15, opttol=1.2, turd=25)))
    return w, h, layers


if __name__ == "__main__":
    w, h, layers = build("../source/mitten-book-ai-ref.jpg", (349, 279, 688, 546))
    T.write_svg("svg/mitten-book-ref.svg", w, h, layers, PAL, title="The Mitten Paper Co. icon")
    print(w, h, [n for n, _ in layers])
