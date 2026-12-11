#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b09.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b09
Title: 정글 현수교·나무위 망루·폭포 바위·밧줄 사다리 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left lighting, hang/decal respected)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. pi-w02-jng-brg (4x2 = 64x32, Class B)
# Swaying jungle rope-and-bamboo plank bridge lashed with knotted vine handrails.
# ---------------------------------------------------------------------------
def make_jng_brg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    sw = R["straw"]
    md = R["midori"]
    fl = R["foliage"]
    gn = R["green"]

    # Rear bamboo-and-timber end posts (x=7..9 and x=54..56, y=4..16)
    for rx_p in (7, 54):
        c.rect(rx_p, 4, rx_p + 2, 16, wd[3])
        c.vline(rx_p, 4, 16, cd[5])
        c.hline(rx_p, rx_p + 2, 7, sw[4])

    # Rear knotted vine & hemp handrail + vertical rope hangers (x=9..54, y=6..14)
    for x in range(9, 55):
        t = (x - 31.5) / 22.5
        cy = int(round(10.0 - 3.2 * (t * t)))
        c.px(x, cy, sw[3] if x % 3 != 0 else fl[3])
        if x % 6 == 0:
            c.vline(x, cy + 1, 14, sw[2])

    # 3/4 Segmented bamboo & timber bridge deck slats (x=8..55, y=13..23)
    c.hline(8, 55, 14, sw[3])  # rear carrier rope
    c.hline(6, 57, 22, sw[2])  # front carrier rope
    for idx_b, px0 in enumerate(range(9, 54, 4)):
        is_bamboo = (idx_b % 2 == 0)
        base_c = md[4] if is_bamboo else cd[3]
        hi_c = md[6] if is_bamboo else cd[5]
        c.poly([(px0 + 1, 13), (px0 + 3, 13), (px0 + 2, 23), (px0, 23)], base_c)
        c.line(px0 + 1, 13, px0, 22, hi_c)
        if is_bamboo:
            c.hline(px0, px0 + 2, 18, md[2])  # bamboo node ring
        c.px(px0 + 1, 22, sw[4])  # rope lashing knot

    # Trailing jungle vines dangling underneath bridge deck
    for vx, vh in ((16, 4), (27, 5), (39, 4), (48, 3)):
        c.vline(vx, 23, 23 + vh, fl[3])
        c.px(vx + 1, 23 + vh - 1, gn[4])

    # Foreground lashed timber bollards (x=4..7 and x=56..59, y=9..27)
    for fx_p in (4, 56):
        c.rect(fx_p, 9, fx_p + 3, 27, wd[3])
        c.vline(fx_p, 9, 27, cd[5])
        c.rect(fx_p, 12, fx_p + 3, 14, sw[4])
        c.hline(fx_p, fx_p + 3, 25, fl[3])

    # Foreground braided hemp & leafy-vine handrail + vertical hangers (x=8..56)
    for x in range(8, 56):
        t = (x - 31.5) / 24.0
        cy = int(round(17.5 - 4.2 * (t * t)))
        c.px(x, cy, sw[5] if x % 2 == 0 else sw[3])
        if x % 5 == 0:
            c.px(x, cy + 1, gn[4])  # wrapped jungle vine leaf
        if x % 6 == 3:
            c.vline(x, cy + 1, 22, sw[4])

    c.shadow_under(4, 9, 27, 28, R["kuro"][1])
    c.shadow_under(55, 59, 27, 28, R["kuro"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-jng-twr (3x5 = 48x80, Class C)
# Stilted timber pirate jungle lookout watchtower with thatched shade roof, rope ladder, and spyglass.
# ---------------------------------------------------------------------------
def make_jng_twr() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    sw = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    rd = R["red"]
    fl = R["foliage"]
    gn = R["green"]
    gl = R["glass"]

    # Tall rear palm-timber stilt legs (x=11..13 and x=34..36, y=41..71)
    for rx_l in (11, 34):
        c.rect(rx_l, 41, rx_l + 2, 71, dw[3])
        for ry_ring in range(45, 70, 5):
            c.hline(rx_l, rx_l + 2, ry_ring, dw[1])

    # Diagonal timber X-bracing between stilts (y=44..69)
    c.line(10, 46, 37, 67, dw[3])
    c.line(10, 47, 37, 68, dw[2])
    c.line(37, 46, 10, 67, wd[3])
    c.line(37, 47, 10, 68, dw[2])
    c.hline(9, 38, 57, wd[3])

    # Tall foreground ringed palm-timber stilt legs (x=7..10 and x=37..40, y=42..75)
    for fx_l in (7, 37):
        c.rect(fx_l, 42, fx_l + 3, 75, wd[3])
        c.vline(fx_l, 42, 75, cd[5])
        for fy_ring in range(46, 74, 5):
            c.hline(fx_l, fx_l + 3, fy_ring, wd[2])
        c.rect(fx_l, 43, fx_l + 3, 45, sw[4])  # upper lashing collar
        # Jungle fern tufts around stilt feet
        c.ellipse(fx_l + 1.5, 74.5, 4.0, 2.0, fl[3])
        c.px(fx_l, 73, gn[4])
        c.px(fx_l + 3, 73, fl[5])

    # Swaying knotted hemp rope ladder with bamboo rungs hanging front-center (x=20..27, y=42..74)
    c.vline(20, 42, 74, sw[4])
    c.vline(27, 42, 74, sw[3])
    for ry_lad in range(45, 74, 5):
        c.hline(19, 28, ry_lad, cd[5])
        c.px(20, ry_lad, sw[5])
        c.px(27, ry_lad, sw[5])

    # Elevated 3/4 plank lookout deck platform (y=34..43)
    c.poly([(9, 34), (38, 34), (41, 41), (6, 41)], cd[4])
    for py_dk in (36, 39):
        c.hline(8, 39, py_dk, wd[3])
    c.rect(6, 41, 41, 43, wd[2])
    c.hline(6, 41, 41, cd[5])

    # Four corner canopy support poles rising from deck to roof (y=19..40)
    for rpx in (10, 35):
        c.vline(rpx, 19, 34, dw[3])
    for fpx in (7, 39):
        c.rect(fpx, 20, fpx + 1, 40, wd[4])
        c.vline(fpx, 20, 40, cd[5])

    # Lashed bamboo lookout handrail & mounted brass spyglass on left rail (y=27..40)
    c.hline(8, 39, 31, sw[4])
    c.hline(8, 39, 35, sw[3])
    for bpx in (14, 19, 28, 33):
        c.vline(bpx, 31, 40, cd[4])
    # Swivel-mounted brass pirate telescope pointing left-front (x=10..18, y=26..31)
    c.vline(14, 29, 32, wd[3])
    c.line(10, 27, 18, 29, og[4])
    c.line(10, 28, 18, 30, og[3])
    c.px(9, 27, gl[5])  # objective lens

    # Small fluttering crimson pirate lookout pennant on right pole (x=40..44, y=22..26)
    c.poly([(40, 22), (45, 24), (40, 26)], rd[3])
    c.px(41, 23, rd[4])

    # Hanging brass lookout signal lantern under left deck corner (x=12..15, y=44..49)
    c.vline(13, 43, 45, dw[2])
    c.rect(12, 45, 15, 48, og[4])

    # Conical layered dried-palm-thatch shade roof (x=3..44, y=4..21)
    c.poly([(23.5, 4), (44, 19), (3, 19)], sw[3])
    c.poly([(23.5, 4), (25, 19), (3, 19)], sw[4])
    c.poly([(23.5, 4), (17, 19), (6, 19)], yl[4])
    # Tiered thatch shingle courses & ragged scalloped frond eaves
    for ty in (9, 13, 17):
        span = int((ty - 4) * 1.35)
        for tx in range(max(4, 24 - span), min(44, 24 + span), 2):
            c.px(tx, ty, sw[2])
    for ex in range(3, 45):
        drop = 2 if (ex % 3 != 0) else 1
        for dy in range(1, drop + 1):
            c.px(ex, 19 + dy, sw[3] if ex < 24 else sw[2])
    # Lashed bamboo roof finial peak
    c.rect(22, 3, 25, 5, cd[5])

    c.shadow_under(6, 12, 75, 76, R["kuro"][1])
    c.shadow_under(36, 42, 75, 76, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline spyglass lens & lookout lantern glow
    c.px_if_opaque(9, 27, R["white"][6])
    c.rect(13, 46, 14, 47, rt[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-jng-trp (2x2 = 32x32, Class B, decal=true)
# Flat coiled hemp snare trap hidden beneath scattered jungle palm leaves and twigs.
# ---------------------------------------------------------------------------
def make_jng_trp() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (flat jungle ground snare decal=true)
    fl = R["foliage"]
    gn = R["green"]
    ms = R["moss"]
    wd = R["wood"]
    sw = R["straw"]
    cr = R["cream"]

    # Camouflaging scattered jungle palm leaflets & twigs laid flat on jungle soil
    leaf_clusters = [
        [(5, 15), (12, 8), (16, 11), (9, 18)],
        [(15, 7), (24, 9), (22, 14), (14, 12)],
        [(7, 20), (16, 18), (18, 25), (9, 26)],
        [(17, 17), (26, 19), (24, 25), (16, 23)],
    ]
    for idx_l, pts in enumerate(leaf_clusters):
        c.poly(pts, fl[1])
        inner = [(x + (1 if x < 16 else -1), y) for x, y in pts]
        c.poly(inner, gn[3] if idx_l % 2 == 0 else fl[4])
    # Leaf midribs & dry fallen jungle twigs
    c.line(7, 16, 14, 10, gn[4])
    c.line(18, 20, 24, 23, fl[5])
    c.line(6, 11, 12, 14, wd[3])
    c.line(19, 25, 26, 22, wd[2])
    c.px(11, 23, ms[4])
    c.px(20, 11, ms[4])

    # Coiled braided hemp snare noose peeking over & between camouflage leaves (cx=15.5, cy=16.5)
    c.ellipse_ring(15.5, 16.5, 6.8, 4.8, sw[1], 48)
    c.ellipse_ring(15.5, 16.5, 6.0, 4.2, sw[4], 48)
    for ang_deg in range(0, 360, 30):
        rad = math.radians(ang_deg)
        kx = int(round(15.5 + 6.0 * math.cos(rad)))
        ky = int(round(16.5 + 4.2 * math.sin(rad)))
        c.px(kx, ky, cr[4])
    # Partial leaf tip overlapping one arc of the snare so it reads as hidden/camouflaged
    c.poly([(10, 19), (14, 18), (13, 22)], gn[3])
    c.px(12, 19, gn[4])

    # Slipknot eyelet & taut trip-cord tied to driven anchor stake at top-right (x=21..27, y=6..16)
    c.rect(21, 15, 22, 17, sw[5])
    c.line(22, 15, 25, 9, sw[4])
    c.line(22, 16, 25, 10, sw[1])
    # Driven wooden anchor peg
    c.rect(25, 6, 27, 10, wd[2])
    c.vline(25, 6, 10, wd[5])
    c.hline(25, 27, 8, sw[4])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-jng-pnd (4x3 = 64x48, Class C)
# Moss-rimmed emerald jungle spring pool with crystal turquoise water, lily pads, and red blossom.
# ---------------------------------------------------------------------------
def make_jng_pnd() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    sn = R["stone"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    pk = R["pink"]
    rt = R["rooftile"]
    wh = R["white"]

    # Moss-and-stone 3/4 jungle spring pool outer rim (x=5..58, y=16..43)
    c.ellipse(32, 30, 26.5, 12.5, sn[2])
    c.ellipse(31.5, 29, 25.5, 11.5, ms[2])
    # Clustered mossy river boulders framing the basin shoreline
    boulders = [
        (10, 26, 4.5, 3.2), (49, 21, 5.5, 3.5), (54, 29, 4.5, 3.5),
        (12, 37, 5.5, 3.2), (25, 41, 6.5, 2.5), (41, 41, 6.0, 2.5), (51, 37, 5.0, 3.0),
    ]
    for bx, by, brx, bry in boulders:
        c.ellipse(bx, by, brx, bry, sn[2])
        c.ellipse(bx - 0.8, by - 0.8, brx - 1.0, bry - 0.8, ms[3])
        c.px(int(bx - 1), int(by - 1), gn[4])

    # Crystal turquoise spring water basin (cx=32, cy=30)
    c.ellipse(32, 30, 22.0, 9.2, tl[2])
    c.ellipse(32, 30, 19.5, 8.0, tl[3])
    c.ellipse(30, 29.5, 14.5, 5.8, tl[4])

    # Upper-left mossy cascade boulders & sparkling mini-waterfall feeding the pool (x=9..28, y=5..24)
    c.ellipse(18, 13, 9.5, 7.5, sn[2])
    c.ellipse(13, 15, 5.5, 4.5, sn[3])
    c.ellipse(23, 14, 5.5, 4.5, sn[1])
    # Lush moss & jungle fern fronds atop waterfall rocks
    c.ellipse(14, 9, 4.5, 3.0, ms[3])
    c.ellipse(22, 9, 4.0, 2.8, fl[3])
    c.line(11, 9, 7, 6, gn[4])
    c.line(12, 8, 10, 4, fl[5])
    c.line(24, 9, 27, 6, gn[4])
    # Pouring waterfall chute & foamy splash ring (x=16..21, y=9..25)
    c.rect(16, 10, 20, 24, gl[4])
    c.vline(17, 10, 24, gl[5])
    c.vline(19, 11, 24, tl[4])
    c.ellipse(18.5, 24.5, 4.8, 2.0, gl[5])
    c.ellipse_ring(18.5, 25, 6.8, 2.8, tl[5], 36)

    # Floating notched emerald lily pads & blooming crimson lotus flower
    pads = [(33, 26, 3.8, 2.0), (44, 30, 4.5, 2.3), (26, 34, 3.6, 1.9)]
    for px0, py0, prx, pry in pads:
        c.ellipse(px0, py0, prx, pry, fl[3])
        c.ellipse(px0 - 0.5, py0 - 0.3, prx - 0.8, pry - 0.5, gn[4])
        c.px(int(px0 + prx - 1), int(py0), tl[3])  # V-notch in lily pad
    # Vivid crimson-pink lotus blossom atop right lily pad (x=42..46, y=26..29)
    c.ellipse(44, 28, 2.3, 1.6, rd[3])
    c.px(43, 27, pk[4])
    c.px(45, 27, rd[4])
    c.px(44, 28, rt[6])

    c.shadow_under(9, 55, 43, 44, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline waterfall foam & crystal water highlights!
    c.vline(17, 11, 23, wh[6])
    c.hline(16, 21, 24, wh[6])
    c.px_if_opaque(19, 15, wh[6])
    c.px_if_opaque(29, 28, gl[6])
    c.px_if_opaque(37, 32, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-jng-vin (2x3 = 32x48, Class B, hang=true)
# Sturdy knotted jungle vine-and-bamboo climbing ladder hanging down a rocky cliff face.
# ---------------------------------------------------------------------------
def make_jng_vin() -> Canvas:
    c = Canvas(2, 3)  # 32x48 (cliff-wall hang=true: NO ground floor shadow)
    ink = R["ink"][0]
    sn = R["stone"]
    ms = R["moss"]
    wd = R["wood"]
    sw = R["straw"]
    md = R["midori"]
    fl = R["foliage"]
    gn = R["green"]

    # Upper cliff-edge stone & mossy root anchor bosses (x=6..11 and x=20..25, y=3..8)
    for ax in (7, 21):
        c.rect(ax - 1, 3, ax + 3, 7, sn[2])
        c.hline(ax - 1, ax + 3, 3, ms[4])
        c.rect(ax, 5, ax + 2, 8, sw[4])

    # Twin thick braided liana vine side-cords hanging vertically (x=8..9 and x=22..23, y=7..44)
    for vx in (8, 22):
        for y in range(7, 44):
            wobble = 1 if (y // 5) % 2 == 1 and y > 39 else 0
            c.px(vx + wobble, y, wd[4] if y % 2 == 0 else sw[3])
            c.px(vx + 1 + wobble, y, wd[2])

    # Six lashed horizontal segmented bamboo rungs (y=10, 16, 22, 28, 34, 40)
    for ry in (10, 16, 22, 28, 34, 40):
        c.rect(6, ry, 25, ry + 1, md[4])
        c.hline(6, ry, 25, md[6])
        c.vline(13, ry, ry + 1, md[2])  # bamboo joint segment
        c.vline(18, ry, ry + 1, md[2])
        # Criss-cross hemp & vine lashings at left & right joints
        for kx in (8, 22):
            c.rect(kx, ry - 1, kx + 1, ry + 1, sw[5])
            c.px(kx + 1, ry + 1, sw[3])

    # Sprouting emerald jungle vine leaves along climbing ropes
    for lx, ly, dx in ((7, 13, -1), (24, 19, 1), (7, 25, -1), (24, 31, 1), (7, 37, -1)):
        c.px(lx, ly, gn[4])
        c.px(lx + dx, ly, fl[4])
        c.px(lx + dx, ly + 1, fl[3])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-jng-cch (2x2 = 32x32, Class B)
# Moss-draped ironbound smuggler stash box tucked beside jungle ferns with rum flask and pistols.
# ---------------------------------------------------------------------------
def make_jng_cch() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    sn = R["stone"]
    fl = R["foliage"]
    gn = R["green"]
    ms = R["moss"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["steel"]
    og = R["orange"]
    sw = R["straw"]

    # Weathered jungle boulder & arching emerald fern fronds behind stash (x=3..18, y=4..22)
    c.ellipse(9, 16, 5.5, 5.5, sn[2])
    c.ellipse(8, 14, 4.0, 3.5, ms[3])
    # Serrated arching fern fronds
    c.line(8, 12, 4, 6, fl[4])
    c.line(9, 11, 10, 4, gn[4])
    c.line(10, 12, 16, 6, fl[5])
    for fx, fy in ((5, 8), (6, 6), (9, 6), (11, 5), (14, 7), (15, 5)):
        c.px(fx, fy, gn[5])

    # 3/4 Ironbound smuggler stash chest (x=7..23, y=13..27)
    # Slightly propped-open lid showing flintlock pistol inside!
    c.poly([(7, 15), (20, 15), (23, 12), (10, 12)], wd[4])
    c.hline(7, 20, 15, cd[5])
    # Creeping green moss blanket draped over left side of lid
    c.poly([(7, 15), (13, 15), (14, 12), (9, 12)], ms[3])
    c.px(9, 13, gn[4])
    c.px(11, 14, ms[5])

    # Propped lid gap containing a pirate flintlock pistol barrel & brass butt (y=16)
    c.hline(8, 20, 16, dw[0])
    c.hline(10, 15, 16, st[4])  # pistol barrel
    c.hline(16, 18, 16, og[4])  # brass grip cap

    # Lower chest box & iron straps (x=7..23, y=17..27)
    c.rect(7, 17, 20, 27, wd[3])
    c.poly([(20, 17), (23, 14), (23, 24), (20, 27)], dw[2])
    for sx in (8, 19):
        c.vline(sx, 17, 27, st[3])
    c.rect(13, 18, 15, 20, og[4])  # brass lock hasp

    # Wicker-wrapped green glass smuggler rum flask leaning at front-right (x=21..27, y=18..28)
    c.ellipse(24, 24.5, 3.0, 3.5, sw[3])
    c.hline(22, 26, 25, sw[4])
    c.rect(23, 20, 25, 22, fl[4])
    c.px(24, 18, og[4])  # cork stopper
    c.px(24, 19, fl[3])

    c.shadow_under(6, 27, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline glass flask & brass lock glints
    c.px_if_opaque(23, 21, fl[6])
    c.px_if_opaque(13, 18, R["rooftile"][6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-jng-sgn (2x3 = 32x48, Class B)
# Crossed bamboo pirate territory warning stake topped with a weathered skull and crimson bandana.
# ---------------------------------------------------------------------------
def make_jng_sgn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    md = R["midori"]
    sw = R["straw"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    rd = R["red"]
    tl = R["teal"]
    fl = R["foliage"]
    gn = R["green"]
    sn = R["stone"]

    # Base cluster of mossy stones & jungle fern shoots (x=7..24, y=38..44)
    c.ellipse(15.5, 42, 7.5, 2.5, fl[2])
    c.ellipse(11, 42, 3.0, 2.0, sn[2])
    c.ellipse(20, 42, 3.0, 2.0, sn[3])
    c.line(10, 41, 7, 37, gn[4])
    c.line(21, 41, 24, 37, fl[5])

    # Central vertical segmented bamboo stake (x=14..17, y=13..43)
    c.rect(14, 13, 17, 43, md[4])
    c.vline(14, 13, 43, md[6])
    c.vline(17, 13, 43, md[2])
    for jy in (19, 27, 35, 40):
        c.hline(14, 17, jy, sw[4])

    # Diagonal crossed bamboo warning spars behind skull (x=5..26, y=15..25)
    c.line(5, 16, 26, 23, sw[4])
    c.line(5, 17, 26, 24, md[3])
    c.line(26, 16, 5, 23, sw[5])
    c.line(26, 17, 5, 24, md[4])
    # Hemp cross-lashing in center
    c.rect(14, 18, 17, 21, sw[5])

    # Hanging feather & bone fetishes dangling from left & right spar tips
    for fx, fy_top in ((6, 18), (25, 18)):
        c.vline(fx, fy_top, fy_top + 4, sw[3])
        c.vline(fx, fy_top + 5, fy_top + 7, tl[4] if fx == 6 else rd[4])
        c.px(fx + (1 if fx == 6 else -1), fy_top + 6, cr[5])

    # Nailed wooden territory warning plaque with bold crimson X (x=10..21, y=26..32)
    c.rect(10, 26, 21, 32, wd[3])
    c.hline(10, 21, 26, cd[5])
    c.line(12, 27, 19, 31, rd[4])
    c.line(19, 27, 12, 31, rd[4])

    # Weathered pirate skull crowned with crimson bandana & fluttering knot tails (x=11..25, y=4..14)
    c.ellipse(15.5, 9.5, 4.2, 3.8, cr[5])
    c.rect(13, 12, 18, 14, cr[4])
    c.px(14, 13, cr[2])
    c.px(16, 13, cr[2])
    # Crimson pirate bandana cap & trailing knot tails on right
    c.poly([(11, 8), (15.5, 4), (20, 8)], rd[3])
    c.hline(11, 20, 8, rd[4])
    c.line(13, 6, 17, 5, rd[5])
    c.line(20, 8, 25, 10, rd[3])
    c.line(20, 9, 24, 12, rd[2])
    # Hollow dark eye sockets & nose
    c.rect(13, 9, 14, 10, ink)
    c.rect(17, 9, 18, 10, ink)
    c.px(15, 11, ink)

    c.shadow_under(8, 23, 44, 45, R["kuro"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-jng-fng (2x2 = 32x32, Class B)
# Cluster of luminous turquoise-capped tropical jungle mushrooms sprouting around a mossy root.
# ---------------------------------------------------------------------------
def make_jng_fng() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    ms = R["moss"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]
    wh = R["white"]

    # Gnarled mossy jungle root curving across base (x=4..27, y=21..28)
    c.poly([(4, 26), (9, 22), (22, 22), (27, 26), (25, 28), (6, 28)], dw[2])
    c.poly([(8, 22), (18, 22), (15, 25), (6, 26)], wd[3])
    c.ellipse(11, 25, 4.0, 1.8, ms[3])
    c.ellipse(21, 26, 3.8, 1.6, ms[4])

    def draw_mushroom(cx: int, cap_y: int, base_y: int, rx: float, ry: float) -> None:
        # Curved pale-teal mushroom stalk
        c.rect(cx - 1, cap_y + 1, cx + 1, base_y, cr[4])
        c.vline(cx + 1, cap_y + 1, base_y, tl[3])
        # Under-gill rim
        c.ellipse(cx, cap_y + 1.2, rx - 0.6, max(1.0, ry * 0.45), tl[1])
        # Luminous turquoise dome cap
        c.ellipse(cx, cap_y, rx, ry, tl[3])
        c.ellipse(cx - 0.8, cap_y - 0.5, rx * 0.72, ry * 0.72, fl[5])

    # Back-left medium mushroom
    draw_mushroom(9, 15, 24, 4.6, 2.8)
    # Back-right medium mushroom
    draw_mushroom(22, 16, 25, 4.2, 2.6)
    # Tall central sovereign mushroom
    draw_mushroom(15, 9, 24, 6.2, 3.8)
    # Two small foreground sprout mushrooms
    draw_mushroom(12, 21, 26, 2.8, 1.8)
    draw_mushroom(19, 22, 27, 2.5, 1.6)

    c.shadow_under(5, 26, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline bioluminescent glowing cap spots, rim highlights & floating spores!
    spots = [
        (13, 8, wh[6]), (16, 7, gl[6]), (18, 9, fl[6]), (12, 10, gl[6]),
        (8, 14, wh[6]), (10, 15, gl[6]),
        (21, 15, wh[6]), (23, 16, fl[6]),
        (12, 20, wh[6]), (19, 21, gl[6]),
    ]
    for sx, sy, scol in spots:
        c.px_if_opaque(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-jng-log (4x2 = 64x32, Class B)
# Fallen hollow mossy jungle tree trunk forming a natural footbridge with small bracket fungi.
# ---------------------------------------------------------------------------
def make_jng_log() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]
    og = R["orange"]
    rt = R["rooftile"]

    # Main 3/4 cylindrical fallen rainforest trunk spanning left-to-right (x=5..58, y=9..25)
    c.poly([(7, 10), (55, 11), (57, 23), (5, 24)], wd[3])
    # Sunlit flattened walkable upper trunk plane (y=10..15)
    c.poly([(7, 10), (55, 11), (55, 15), (7, 15)], wd[4])
    c.hline(8, 54, 11, cd[5])
    # Shaded lower cylindrical bark belly & longitudinal bark furrows
    c.poly([(6, 20), (56, 20), (57, 24), (5, 24)], dw[2])
    for by in (16, 19, 22):
        c.line(8, by, 52, by + (1 if by == 16 else 0), dw[3] if by < 20 else dw[1])

    # Flared gnarled root-flare stubs on left end (x=3..10, y=8..26)
    c.poly([(8, 10), (4, 8), (3, 11), (7, 15)], wd[4])
    c.poly([(7, 19), (3, 23), (5, 26), (10, 23)], dw[3])

    # Hollow dark-hearted trunk opening on right end (x=53..59, y=11..24)
    c.ellipse(56, 17.5, 3.2, 6.0, cd[4])
    c.ellipse(56.3, 17.8, 2.0, 4.2, dw[0])

    # Lush emerald moss cushions draped naturally across top & sides of log
    moss_patches = [
        (15, 12, 5.5, 2.5),
        (29, 11.5, 7.0, 2.6),
        (44, 12.5, 5.2, 2.4),
        (22, 23.5, 4.5, 1.8),
        (48, 23.5, 4.0, 1.8),
    ]
    for mx, my, mrx, mry in moss_patches:
        c.ellipse(mx, my, mrx, mry, fl[3])
        c.ellipse(mx - 0.8, my - 0.4, mrx - 1.2, mry - 0.6, gn[4])
        c.px(int(mx - 1), int(my - 1), ms[5])

    # Hanging vine tendril & golden-orange bracket/shelf fungi clusters along front bark
    c.vline(28, 14, 26, fl[3])
    c.px(29, 25, gn[4])
    for fx, fy in ((18, 17), (20, 19), (36, 18), (38, 16), (40, 19)):
        c.hline(fx, fx + 2, fy, rt[6])
        c.hline(fx, fx + 2, fy + 1, og[3])

    c.shadow_under(6, 57, 25, 27, R["kuro"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-jng-stp (3x2 = 48x32, Class B, decal=true)
# Flat trio of moss-edged weathered jungle river stepping stones.
# ---------------------------------------------------------------------------
def make_jng_stp() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat river/mud path stepping stones decal=true)
    sn = R["stone"]
    fs = R["flagstone"]
    ms = R["moss"]
    fl = R["foliage"]
    gn = R["green"]

    stones = [
        (11, 19, 6.8, 4.8),
        (24, 12, 7.2, 5.0),
        (37, 19, 6.6, 4.8),
    ]
    for cx, cy, rx, ry in stones:
        # Soft dark damp stone & mossy verge collar (no sharp black box)
        c.ellipse(cx, cy, rx, ry, sn[0])
        c.ellipse(cx, cy - 0.3, rx - 0.8, ry - 0.7, ms[2])
        # Flat weathered flagstone slab top
        c.ellipse(cx, cy - 0.5, rx - 1.8, ry - 1.5, fs[3])
        c.ellipse(cx - 0.8, cy - 1.0, rx - 3.0, ry - 2.3, fs[4])
        # Subtle chisel crack & creeping emerald moss tufts on stone rim
        c.line(int(cx - 2), int(cy - 1), int(cx + 1), int(cy), fs[2])
        c.px(int(cx - rx + 2), int(cy - 1), gn[4])
        c.px(int(cx - rx + 2), int(cy), fl[3])
        c.px(int(cx + rx - 2), int(cy + 1), ms[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-jng-brg", 4, 2, "Class B", make_jng_brg),
    ("pi-w02-jng-twr", 3, 5, "Class C", make_jng_twr),
    ("pi-w02-jng-trp", 2, 2, "Class B (decal)", make_jng_trp),
    ("pi-w02-jng-pnd", 4, 3, "Class C", make_jng_pnd),
    ("pi-w02-jng-vin", 2, 3, "Class B (hang)", make_jng_vin),
    ("pi-w02-jng-cch", 2, 2, "Class B", make_jng_cch),
    ("pi-w02-jng-sgn", 2, 3, "Class B", make_jng_sgn),
    ("pi-w02-jng-fng", 2, 2, "Class B", make_jng_fng),
    ("pi-w02-jng-log", 4, 2, "Class B", make_jng_log),
    ("pi-w02-jng-stp", 3, 2, "Class B (decal)", make_jng_stp),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 468
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Pirate Isles Lagoon/Wreck/Jungle - Batch pi02_b09 Jungle Bridges, Watchtower & Oasis (4x QA | pirate-isles.json)",
        fill=(235, 242, 250, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 34, 48, 255),
            outline=(65, 84, 106, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 332
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 50, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 62, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 88, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 88, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 120, 146, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 44, 60, 255), outline=(104, 130, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 245, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 204, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("pi02_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
