#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b10.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b10
Title: 모래 물결·상형문자 석판·금화 산포·낙타 발자국 데칼 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: Flat walkable 3/4 RPG ground decals (warm sunlit top-left lighting, decal=True on all 10 items)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 128) -> None:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. de-w03-dec-rip (3x2 = 48x32, Class B, decal=True)
# Flat wind-sculpted golden desert sand ripples with soft warm shadows.
# ---------------------------------------------------------------------------
def make_dec_rip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    cr = R["cream"]
    yl = R["yellow"]

    # Organic wind-blown sand sheet base (no black border so decal blends naturally onto sand!)
    c.ellipse(24, 16, 20, 11, ch[5])
    c.ellipse(23, 15, 17, 9, ch[6])

    # 5 Sinuous wind-sculpted eolian sand ripple waves (sunlit crest + warm leeward trough shadow)
    for base_y, x0, x1 in ((7, 11, 35), (11, 7, 40), (15, 5, 42), (19, 7, 40), (23, 12, 36)):
        for x in range(x0, x1 + 1):
            wave = int(round(1.3 * math.sin((x + base_y * 1.5) * 0.24)))
            wy = base_y + wave
            c.px(x, wy - 1, cr[4])
            c.px(x, wy, cr[5] if (x + base_y) % 5 != 0 else yl[5])  # golden sunlit ripple crest
            c.px(x, wy + 1, ch[4])                                   # warm leeward shadow trough
            if x0 + 3 <= x <= x1 - 3:
                c.px(x, wy + 2, ch[5])

    return c


# ---------------------------------------------------------------------------
# 2. de-w03-dec-fpt (3x2 = 48x32, Class B, decal=True)
# Recessed caravan boot and padded camel footprints trailing across ochre sand.
# ---------------------------------------------------------------------------
def make_dec_fpt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    cr = R["cream"]
    so = R["soil"]

    # Subtle drifted sand trail bed from bottom-left to top-right
    for px_x, px_y, rx, ry in ((11, 21, 9, 6), (24, 16, 11, 7), (37, 11, 9, 6)):
        c.ellipse(px_x, px_y, rx, ry, ch[5])

    # Large cloven two-toed padded Camel footprints trailing diagonally (5 prints)
    camel_prints = [(7, 23), (15, 18), (23, 19), (31, 13), (39, 12)]
    for cx, cy in camel_prints:
        # Pushed-up sunlit southern/eastern sand rim
        c.ellipse(cx, cy + 1, 3.2, 2.2, cr[5])
        # Recessed darkened track hollow
        c.rect(cx - 2, cy - 1, cx + 2, cy + 1, ch[3])
        c.hline(cx - 2, cx + 2, cy - 1, so[2])  # northern inner lip shadow
        # Characteristic center cleft at front of camel pad
        c.px(cx + 1, cy - 1, ch[5])
        c.px(cx, cy, ch[4])

    # Accompanying smaller caravan leader boot prints alongside camel trail
    boot_prints = [(11, 25), (18, 23), (26, 14), (33, 17), (41, 8)]
    for bx, by in boot_prints:
        c.hline(bx - 1, bx + 1, by + 1, cr[4])
        c.hline(bx - 1, bx + 1, by, so[2])
        c.px(bx, by, ch[3])

    return c


# ---------------------------------------------------------------------------
# 3. de-w03-dec-gly (3x2 = 48x32, Class B, decal=True)
# Partially uncovered weathered sandstone temple floor slab incised with ancient glyphs.
# ---------------------------------------------------------------------------
def make_dec_gly() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    tl = R["teal"]
    yl = R["yellow"]
    bk = R["brick"]

    # Flat sunken sandstone paving slab set in desert sand (x=5..42, y=5..26)
    c.chamfer_rect(5, 5, 42, 26, 2, st[2])
    c.chamfer_rect(6, 6, 41, 25, 1, cr[4])
    c.hline(7, 40, 6, cr[5])
    c.vline(6, 7, 24, cr[5])

    # Incised register border & column dividers on flat stone slab
    c.hline(8, 39, 8, ch[4])
    c.hline(8, 39, 22, ch[4])
    c.vline(19, 8, 22, ch[4])
    c.vline(30, 8, 22, ch[4])

    # Left panel: Incised golden & turquoise Ankh glyph
    c.ellipse(13, 12, 2.0, 1.8, yl[3])
    c.px(13, 12, cr[4])
    c.hline(11, 15, 15, tl[3])
    c.vline(13, 14, 19, yl[3])

    # Center panel: Winged Solar Disk & zigzag water hieroglyphs
    c.ellipse(24.5, 13, 2.2, 2.0, yl[4])
    c.px(22, 13, tl[3])
    c.px(27, 13, tl[3])
    for wx in range(21, 29, 2):
        c.px(wx, 18, tl[3])
        c.px(wx + 1, 19, tl[2])

    # Right panel: Pyramid & falcon reed glyphs
    c.poly([(32, 19), (35, 12), (38, 19)], bk[3])
    c.px(35, 13, yl[4])

    # Weathering fracture crack across slab
    c.line(28, 6, 25, 15, st[2])
    c.line(25, 15, 27, 24, st[2])

    # Encroaching windblown golden desert sand drifts partially covering top-right & bottom-left corners!
    c.poly([(3, 19), (12, 20), (19, 25), (16, 28), (4, 27)], ch[5])
    c.poly([(5, 21), (11, 22), (15, 26), (5, 26)], cr[4])
    c.poly([(31, 4), (44, 5), (44, 15), (36, 12)], ch[5])
    c.poly([(34, 5), (43, 6), (42, 12), (37, 10)], cr[4])

    return c


# ---------------------------------------------------------------------------
# 4. de-w03-dec-crk (3x2 = 48x32, Class B, decal=True)
# Sun-baked polygonal cracked dry desert clay lakebed surface.
# ---------------------------------------------------------------------------
def make_dec_crk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    er = R["earth"]
    so = R["soil"]
    ch = R["cha"]
    cr = R["cream"]

    # Sun-baked dry clay patch silhouette
    c.ellipse(24, 16, 20, 11, er[3])
    c.ellipse(24, 16, 17, 9, ch[5])

    # Polygonal turtle-shell desiccation mud-crack network (dark soil fissures + curled sunlit plate edges!)
    cracks = [
        (7, 14, 16, 11), (16, 11, 25, 13), (25, 13, 35, 10), (35, 10, 42, 14),
        (16, 11, 18, 6), (25, 13, 27, 6), (35, 10, 34, 6),
        (16, 11, 14, 19), (25, 13, 23, 20), (35, 10, 34, 19),
        (6, 19, 14, 19), (14, 19, 23, 20), (23, 20, 34, 19), (34, 19, 41, 21),
        (14, 19, 16, 25), (23, 20, 25, 26), (34, 19, 32, 25),
    ]
    for x0, y0, x1, y1 in cracks:
        c.line(x0, y0, x1, y1, so[1])
        # Sunlit curled clay rim 1px south/east of fissure
        c.line(x0, min(30, y0 + 1), x1, min(30, y1 + 1), cr[4])

    # Re-etch primary dark crack pixels so intersections stay sharp and continuous
    for x0, y0, x1, y1 in cracks:
        c.line(x0, y0, x1, y1, so[1])

    return c


# ---------------------------------------------------------------------------
# 5. de-w03-dec-bon (2x2 = 32x32, Class B, decal=True)
# Flat scatter of sun-bleached animal vertebrae and rib fragments in sand.
# ---------------------------------------------------------------------------
def make_dec_bon() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    kn = R["kinari"]
    st = R["stone"]
    ch = R["cha"]
    so = R["soil"]

    # Small pockets of drifted sand under scattered bone clusters
    c.ellipse(13, 14, 7, 4, ch[5])
    c.ellipse(21, 21, 6, 4, ch[5])

    # Articulated chain of 3 bleached vertebrae (top-left to center, x=7..18, y=9..16)
    for vx, vy in ((8, 11), (12, 12), (16, 14)):
        c.rect(vx, vy + 1, vx + 2, vy + 2, so[2])  # ground contact shadow
        c.rect(vx, vy, vx + 2, vy + 1, cr[5])
        c.px(vx + 1, vy - 1, cr[6])                # dorsal process nub
        c.px(vx, vy + 1, st[4])

    # Two curved broken rib fragments on lower-right & lower-left
    # Rib fragment 1 (x=16..25, y=18..24)
    c.line(17, 23, 21, 20, so[2])
    c.line(21, 20, 25, 22, so[2])
    c.line(17, 22, 21, 19, cr[5])
    c.line(21, 19, 25, 21, kn[5])
    c.px(20, 19, cr[6])

    # Rib fragment 2 (x=7..14, y=20..25)
    c.line(8, 21, 13, 24, so[2])
    c.line(8, 20, 13, 23, cr[5])
    c.px(9, 20, cr[6])

    # Small bleached jawbone shard top-right (x=21..26, y=8..12)
    c.hline(21, 25, 11, so[2])
    c.hline(21, 25, 10, cr[4])
    c.px(22, 9, cr[6])
    c.px(24, 9, cr[6])

    return c


# ---------------------------------------------------------------------------
# 6. de-w03-dec-pot (2x2 = 32x32, Class B, decal=True)
# Flat scatter of broken terracotta and turquoise glazed pottery sherds.
# ---------------------------------------------------------------------------
def make_dec_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bk = R["brick"]
    ak = R["aka"]
    tl = R["teal"]
    yl = R["yellow"]
    ch = R["cha"]
    so = R["soil"]

    # Sherd 1: Large curved terracotta amphora rim sherd with painted dark band (x=6..15, y=7..14)
    c.poly([(6, 12), (10, 8), (15, 10), (13, 14), (8, 14)], so[2])
    c.poly([(6, 11), (10, 7), (15, 9), (13, 13), (8, 13)], bk[4])
    c.line(7, 10, 14, 9, ak[6])    # sunlit curved lip
    c.line(8, 12, 13, 11, bk[1])   # ancient painted stripe

    # Sherd 2: Vivid turquoise faience-glazed sherd with gold hieroglyph stripe (x=17..26, y=10..17)
    c.poly([(17, 14), (21, 11), (26, 13), (24, 17), (18, 17)], so[2])
    c.poly([(17, 13), (21, 10), (26, 12), (24, 16), (18, 16)], tl[3])
    c.line(19, 12, 24, 12, tl[5])
    c.hline(19, 23, 14, yl[4])

    # Sherd 3: Broken terracotta base sherd bottom-left (x=8..15, y=18..24)
    c.poly([(8, 22), (11, 19), (15, 21), (13, 24), (9, 24)], so[2])
    c.poly([(8, 21), (11, 18), (15, 20), (13, 23), (9, 23)], ak[4])
    c.px(11, 19, ak[6])

    # Sherd 4: Small turquoise glazed triangle sherd bottom-right (x=19..24, y=20..25)
    c.poly([(19, 23), (22, 20), (24, 23), (21, 24)], tl[4])
    c.hline(19, 23, 24, so[2])
    c.px(21, 21, R["glass"][6])

    # Fine ochre sand grains around sherds
    for sx, sy in ((15, 16), (12, 16), (25, 19), (7, 16)):
        c.px(sx, sy, ch[5])

    return c


# ---------------------------------------------------------------------------
# 7. de-w03-dec-sun (4x4 = 64x64, Class B, decal=True)
# Flat glowing golden-and-turquoise solar hieroglyphic ritual circle on sandstone.
# ---------------------------------------------------------------------------
def make_dec_sun() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    yl = R["yellow"]
    or_ = R["orange"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    cx, cy = 31.5, 31.5

    # Circular weathered sandstone floor mosaic medallion flush with desert sand
    c.ellipse(cx, cy + 1, 27.5, 27.5, st[2])
    c.ellipse(cx, cy, 27.0, 27.0, cr[3])
    c.ellipse(cx, cy, 25.0, 25.0, cr[4])

    # Subtle stone paving slab joint cross-lines & weathered cracks
    c.hline(6, 57, 31, ch[4])
    c.vline(31, 6, 57, ch[4])
    c.line(14, 14, 49, 49, ch[4])

    # Outer concentric lapis, turquoise & gleaming gold ritual rings (r=24, 22, 17, 15)
    c.ellipse_ring(cx, cy, 24.5, 24.5, yl[3], 180)
    c.ellipse_ring(cx, cy, 23.2, 23.2, bl[2], 180)
    c.ellipse_ring(cx, cy, 17.5, 17.5, yl[4], 160)
    c.ellipse_ring(cx, cy, 16.2, 16.2, tl[3], 160)

    # 16 Glowing turquoise & gold hieroglyph ticks around the outer zodiac ring (r=20.3)
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        gx = int(round(cx + 20.3 * math.cos(ang)))
        gy = int(round(cy + 20.3 * math.sin(ang)))
        col = tl[4] if i % 2 == 0 else yl[4]
        c.rect(gx - 1, gy - 1, gx, gy, col)
        if i % 4 == 0:
            c.px(gx, gy, gl[6])

    # 8 Radiant Golden Solar Rays inside inner sanctum ring (r=7..15)
    for i in range(8):
        ang = 2.0 * math.pi * i / 8.0
        x1 = int(round(cx + 6.5 * math.cos(ang)))
        y1 = int(round(cy + 6.5 * math.sin(ang)))
        x2 = int(round(cx + 14.5 * math.cos(ang)))
        y2 = int(round(cy + 14.5 * math.sin(ang)))
        c.line(x1, y1, x2, y2, yl[4] if i % 2 == 0 else or_[4])
        c.px(x2, y2, yl[5])

    # Central Sacred Winged Solar Disk & Luminous Eye of Ra (r=6)
    c.hline(20, 43, 31, tl[4])
    c.hline(22, 41, 32, yl[4])
    c.ellipse(cx, cy, 5.5, 5.5, yl[4])
    c.ellipse(cx, cy, 3.8, 3.8, yl[5])
    c.ellipse(cx, cy, 2.0, 2.0, tl[4])
    c.px(31, 31, gl[6])
    c.px(32, 31, gl[6])

    # Drifting golden sand softly dusting two outer rim edges so it integrates into desert floor
    c.ellipse(11, 50, 7, 4, ch[5])
    c.ellipse(10, 51, 5, 2.5, cr[4])
    c.ellipse(52, 13, 6, 3.5, ch[5])

    return c


# ---------------------------------------------------------------------------
# 8. de-w03-dec-pbl (2x2 = 32x32, Class B, decal=True)
# Natural flat scatter of ochre desert gravel and wind-polished red pebbles.
# ---------------------------------------------------------------------------
def make_dec_pbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bk = R["brick"]
    ak = R["aka"]
    ch = R["cha"]
    cr = R["cream"]
    so = R["soil"]

    # 7 Wind-polished desert red jasper & ochre sandstone pebbles with 1px contact shadow + highlight
    pebbles = [
        (9, 10, 2.4, 1.7, bk[4], ak[6]),
        (21, 8, 2.0, 1.5, ch[4], cr[5]),
        (15, 15, 2.8, 1.9, ak[4], ak[6]),
        (24, 17, 2.2, 1.6, bk[3], bk[5]),
        (8, 21, 2.5, 1.7, ch[5], cr[5]),
        (18, 23, 2.2, 1.5, ak[5], ak[7]),
        (12, 25, 1.6, 1.2, bk[4], ak[6]),
    ]
    for px_x, px_y, rx, ry, body, hi in pebbles:
        c.ellipse(px_x, px_y + 1, rx, ry, so[2])
        c.ellipse(px_x, px_y, rx, ry, body)
        c.px(int(px_x - 1), int(px_y - 1), hi)

    # Sparse coarse gravel specks
    for gx, gy, col in ((13, 9, ch[4]), (19, 13, bk[3]), (11, 18, ch[5]), (23, 22, ch[4]), (26, 12, ak[5])):
        c.px(gx, gy, col)

    return c


# ---------------------------------------------------------------------------
# 9. de-w03-dec-scr (2x2 = 32x32, Class B, decal=True)
# Weathered curled papyrus scroll fragment half-dusted with golden sand.
# ---------------------------------------------------------------------------
def make_dec_scr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cr = R["cream"]
    ch = R["cha"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    so = R["soil"]
    ink2 = R["ink"][1]

    # Soft shadow under curled papyrus sheet
    c.poly([(7, 10), (24, 8), (26, 23), (8, 25)], so[2])

    # Torn unrolled papyrus sheet lying slightly askew (x=6..25, y=7..23)
    c.poly([(6, 9), (23, 7), (25, 21), (20, 23), (15, 21), (8, 24)], cr[4])
    c.poly([(7, 10), (22, 8), (24, 20), (9, 22)], cr[5])

    # Curled cylindrical scroll roll along top-left & right edges!
    c.line(6, 9, 23, 7, cr[6])
    c.line(6, 10, 23, 8, ch[5])
    c.vline(24, 8, 20, cr[6])
    c.vline(25, 9, 20, ch[4])

    # Ancient hieroglyph ink columns, red rubric marks & turquoise solar vignette on papyrus
    c.ellipse(12, 13, 1.8, 1.8, tl[3])
    c.px(12, 13, yl[4])
    for ly in (11, 13, 15, 17, 19):
        c.hline(16, 21, ly, rd[3] if ly == 11 else ink2)
    c.hline(9, 14, 17, ink2)
    c.hline(10, 13, 19, rd[3])

    # Windblown golden sand drift partially burying bottom-right corner of scroll!
    c.poly([(16, 19), (26, 17), (27, 25), (13, 25)], ch[5])
    c.poly([(18, 20), (25, 19), (25, 24), (16, 24)], ch[6])
    c.hline(19, 24, 21, cr[4])

    return c


# ---------------------------------------------------------------------------
# 10. de-w03-dec-oas (3x2 = 48x32, Class B, decal=True)
# Shallow shimmering blue desert spring puddle edged with damp darker sand.
# ---------------------------------------------------------------------------
def make_dec_oas() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ch = R["cha"]
    so = R["soil"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    fl = R["foliage"]

    # Outer damp darkened desert sand margin
    c.ellipse(24, 16, 19, 10, ch[4])
    c.ellipse(25, 17, 16, 8.5, so[3])
    c.ellipse(23, 16, 15, 8.0, so[2])

    # Shallow turquoise-and-azure desert spring puddle
    c.ellipse(23, 16, 13, 6.5, tl[2])
    c.ellipse(23, 16.5, 11, 5.2, bl[3])
    c.ellipse(22, 17, 8.5, 3.8, bl[4])
    # Northern inner wet mud bank 1px depth rim
    c.hline(15, 31, 10, so[1])

    # Crisp sunlit horizontal water shimmer ripples!
    c.hline(16, 22, 14, gl[6])
    c.hline(24, 29, 16, gl[5])
    c.hline(18, 24, 18, bl[5])
    c.px(14, 16, tl[5])

    # Tiny desert oasis reed/grass tufts sprouting on damp north-left bank (low profile for decal)
    for gx, gy in ((11, 11), (13, 10), (34, 12)):
        c.px(gx, gy, fl[3])
        c.px(gx, gy - 1, fl[5])
        c.px(gx + 1, gy, fl[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-dec-rip", 3, 2, "Class B (decal)", make_dec_rip),
    ("de-w03-dec-fpt", 3, 2, "Class B (decal)", make_dec_fpt),
    ("de-w03-dec-gly", 3, 2, "Class B (decal)", make_dec_gly),
    ("de-w03-dec-crk", 3, 2, "Class B (decal)", make_dec_crk),
    ("de-w03-dec-bon", 2, 2, "Class B (decal)", make_dec_bon),
    ("de-w03-dec-pot", 2, 2, "Class B (decal)", make_dec_pot),
    ("de-w03-dec-sun", 4, 4, "Class B (decal)", make_dec_sun),
    ("de-w03-dec-pbl", 2, 2, "Class B (decal)", make_dec_pbl),
    ("de-w03-dec-scr", 2, 2, "Class B (decal)", make_dec_scr),
    ("de-w03-dec-oas", 3, 2, "Class B (decal)", make_dec_oas),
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
    cell_w, cell_h = 360, 372
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b10 Sand Ripples, Tracks & Glyph Decals (4x QA | fable-city.json)",
        fill=(244, 234, 214, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(38, 31, 38, 255),
            outline=(86, 72, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 268
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(66, 56, 66, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(86, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(86, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(118, 102, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 48, 255), outline=(124, 108, 112, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 170, 162, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("de03_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
