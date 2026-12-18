#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b07.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b07
Title: 고대 지하 묘실 화로·벽화 석판·봉인 석문·보석 열쇠단 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm sunlit/mystic top-left light)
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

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

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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
# 1. de-w03-chm-brz (2x3 = 32x48, Class A)
# Weathered bronze tripod crypt brazier burning bright mystical cyan-emerald desert flame.
# ---------------------------------------------------------------------------
def make_chm_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    yl = R["yellow"]
    md = R["midori"]
    tl = R["teal"]
    gl = R["glass"]
    st = R["stone"]
    wd = R["wood"]

    # Stone plinth & cyan flame reflection on tomb floor
    c.ellipse(16, 43, 10, 3, st[1])
    c.ellipse(16, 42, 7, 2, tl[1])

    # Three weathered verdigris-bronze tripod legs with lion-paw feet (y=28..43)
    c.line(16, 28, 16, 41, md[2])
    c.thick_line(11, 28, 7, 42, 1, yl[2])
    c.line(11, 28, 7, 42, md[4])  # verdigris patina highlight
    c.thick_line(21, 28, 24, 42, 1, yl[1])
    c.line(20, 28, 23, 42, yl[2])
    # Lion paw feet in bronze
    c.rect(5, 42, 8, 43, yl[3])
    c.rect(23, 42, 26, 43, yl[2])
    # Cross-ring brace
    c.hline(9, 22, 35, yl[2])
    c.px(15, 35, yl[4])

    # Wide 3/4 bronze lotus brazier bowl (x=6..25, y=20..29)
    c.ellipse(16, 25, 9, 4, wd[2])
    c.ellipse(16, 24, 9.5, 4, yl[2])
    # Carved lotus petals around bowl front
    for px_x in (9, 13, 16, 19, 22):
        c.vline(px_x, 24, 27, md[4] if px_x % 2 == 0 else yl[3])
    # Visible 3/4 open bowl top rim & glowing emerald-cyan ember bed
    c.ellipse(16, 21, 9.5, 3.2, yl[4])
    c.ellipse(16, 21, 7.5, 2.2, tl[1])
    c.ellipse(16, 21, 6.0, 1.5, tl[3])

    # Mystical spectral cyan-emerald crypt flames leaping upward (y=4..21)
    c.poly([(9, 21), (11, 13), (13, 16), (16, 5), (19, 14), (21, 11), (23, 21)], tl[2])
    c.poly([(11, 21), (13, 14), (16, 7), (18, 15), (20, 13), (21, 21)], tl[3])
    c.poly([(12, 21), (14, 15), (16, 9), (18, 16), (19, 21)], tl[4])
    c.poly([(14, 21), (16, 12), (18, 21)], tl[5])
    c.vline(16, 15, 20, gl[6])

    c.outline_silhouette(ink)
    # Floating spirit sparks & bright cyan core glints AFTER outline
    c.px(16, 16, gl[6])
    c.px(15, 18, gl[6])
    c.px(12, 8, tl[5])
    c.px(20, 7, gl[5])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-chm-mrl (4x3 = 64x48, Class A, hang=True)
# Wide ancient tomb wall relief painted in ochre, turquoise, and gold showing the solar barque.
# ---------------------------------------------------------------------------
def make_chm_mrl() -> Canvas:
    c = Canvas(4, 3)  # 64x48, wall-mounted relief (hang=True, no floor puddle)
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    bk = R["brick"]
    rd = R["red"]
    st = R["stone"]

    # 3/4 Carved limestone wall tablet with 3px visible top cornice ledge (y=4..43, x=3..60)
    c.rect(3, 4, 60, 7, cr[5])   # visible top wall-slab plane
    c.hline(3, 60, 4, cr[6])
    c.rect(3, 8, 60, 43, cr[3])  # main ochre-limestone relief face
    c.rect(5, 10, 58, 41, cr[4])
    # Shaded right & bottom carved stone thickness bevel
    c.vline(60, 5, 43, st[2])
    c.hline(3, 60, 43, st[2])

    # Egyptian polychrome block border along top & bottom of mural (y=9..11 and y=39..41)
    for bx in range(5, 57, 4):
        col = tl[3] if (bx // 4) % 3 == 0 else (rd[3] if (bx // 4) % 3 == 1 else yl[3])
        c.hline(bx, min(58, bx + 2), 9, col)
        c.hline(bx, min(58, bx + 2), 41, col)
    c.hline(5, 58, 11, ch[4])
    c.hline(5, 58, 39, ch[4])

    # Zigzag turquoise Nile / underworld waters across lower register (y=34..38)
    c.rect(6, 34, 57, 38, tl[1])
    for wx in range(6, 56, 4):
        c.px(wx, 35, tl[4])
        c.px(wx + 1, 34, tl[5])
        c.px(wx + 2, 35, tl[4])
        c.px(wx + 3, 36, tl[3])
        c.px(wx + 1, 37, bl[4])

    # Golden Solar Barque sailing across center (x=14..49, y=22..34)
    # Curved golden hull with high lotus-flower prow (left) & stern (right)
    c.hline(20, 43, 32, yl[3])
    c.hline(18, 45, 31, yl[4])
    c.hline(21, 42, 33, yl[2])
    # Prow & stern curving up to sacred lotus heads
    c.line(18, 31, 14, 24, yl[4])
    c.line(19, 31, 15, 24, yl[3])
    c.rect(13, 22, 16, 24, tl[4])
    c.px(14, 22, yl[5])
    c.line(45, 31, 49, 24, yl[3])
    c.line(44, 31, 48, 24, yl[4])
    c.rect(47, 22, 50, 24, tl[4])
    c.px(49, 22, yl[5])
    # Steering oars dipping into water
    c.line(43, 30, 48, 37, bk[3])
    c.line(41, 30, 46, 37, bk[4])

    # Radiant Winged Solar Disk & Falcon Sun God shrine at center of barque (x=24..39, y=14..30)
    c.ellipse(31.5, 19, 4.5, 4.5, yl[4])
    c.ellipse(31.5, 19, 2.5, 2.5, yl[5])
    c.px(31, 18, rd[4])  # solar core jewel
    # Outstretched turquoise & gold falcon wings flanking sun disk
    c.poly([(19, 17), (26, 17), (26, 20), (21, 20)], tl[3])
    c.hline(19, 26, 17, yl[4])
    c.poly([(37, 17), (44, 17), (42, 20), (37, 20)], tl[3])
    c.hline(37, 44, 17, yl[4])
    # Shrine canopy & painted deities aboard barque
    c.frame(28, 24, 35, 30, yl[3])
    c.vline(31, 25, 30, bk[4])  # sun deity figure in terracotta ochre
    c.px(31, 25, tl[4])         # falcon headdress
    # Two attendant figures fore & aft
    c.vline(23, 26, 30, bk[4])
    c.px(23, 25, R["kuro"][2])  # Anubis attendant
    c.vline(39, 26, 30, bk[4])
    c.px(39, 25, yl[4])

    # Flanking vertical columns of incised hieroglyphs (left x=7..11, right x=52..56)
    c.vline(12, 13, 33, ch[4])
    c.vline(51, 13, 33, ch[4])
    for gy in (14, 18, 22, 26, 30):
        c.hline(8, 10, gy, tl[3] if gy % 4 == 2 else rd[3])
        c.px(9, gy + 1, ch[3])
        c.hline(53, 55, gy, yl[3] if gy % 4 == 2 else tl[3])
        c.px(54, gy + 1, ch[3])

    # Ancient plaster weathering crack across right upper corner
    c.line(46, 8, 44, 14, st[2])
    c.line(44, 14, 46, 18, st[3])

    c.outline_silhouette(ink)
    c.px(31, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-chm-dor (4x4 = 64x64, Class A)
# Massive dark-granite inner tomb chamber doors bound with gleaming golden glyph seals.
# ---------------------------------------------------------------------------
def make_chm_dor() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    ink = R["ink"][0]
    kr = R["kuro"]
    pv = R["pavement"]
    st = R["stone"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]

    # Stepped dark-granite threshold slab at bottom (y=54..60)
    c.chamfer_rect(4, 55, 59, 60, 2, pv[1])
    c.hline(6, 57, 55, pv[4])
    c.hline(5, 58, 56, pv[3])

    # Monumental sloping trapezoid pylon outer frame (x=6..57, y=12..55)
    c.poly([(10, 12), (53, 12), (57, 55), (6, 55)], kr[3])
    c.poly([(11, 13), (52, 13), (55, 54), (8, 54)], pv[2])
    # Sunlit left outer bevel
    c.line(10, 12, 6, 55, pv[4])

    # 3/4 Cavetto top cornice & visible flat granite top plane (y=4..12)
    c.poly([(7, 4), (56, 4), (54, 8), (9, 8)], pv[4])   # visible top surface!
    c.hline(7, 56, 4, pv[5])
    c.rect(8, 8, 55, 12, kr[2])
    c.hline(8, 55, 12, yl[3])  # gilded torus molding bar

    # Winged Golden Solar Disk lintel carving (y=14..20)
    c.rect(13, 14, 50, 20, kr[1])
    c.hline(15, 48, 16, yl[3])
    c.hline(18, 45, 18, tl[3])
    c.ellipse(31.5, 17, 3.5, 2.5, yl[4])
    c.px(31, 16, rd[4])
    c.px(32, 16, yl[5])

    # Flanking carved granite jambs (x=10..17 and x=46..53, y=22..54) with golden/turquoise glyphs
    for gy in range(24, 52, 6):
        c.rect(12, gy, 15, gy + 3, tl[3] if (gy // 6) % 2 == 0 else yl[3])
        c.rect(48, gy, 51, gy + 3, yl[3] if (gy // 6) % 2 == 0 else tl[3])

    # Deep recessed twin dark-granite vault doors (x=18..45, y=22..54)
    c.rect(18, 22, 45, 54, kr[0])
    c.rect(19, 23, 30, 53, kr[2])  # left door leaf
    c.rect(33, 23, 44, 53, kr[1])  # right door leaf
    c.hline(18, 45, 22, ink)       # deep lintel overhang shadow
    # Recessed gold-framed granite panels on both leaves
    c.frame(21, 25, 28, 35, yl[2])
    c.frame(35, 25, 42, 35, yl[2])
    c.frame(21, 41, 28, 51, yl[2])
    c.frame(35, 41, 42, 51, yl[2])

    # Gleaming Golden Pharaoh Cartouche & Scarab Lock Bar sealing the center seam (x=24..39, y=33..43)
    c.rect(23, 37, 40, 39, yl[3])  # horizontal golden locking bar across both doors
    c.hline(23, 40, 37, yl[5])
    # Central royal seal medallion
    c.chamfer_rect(27, 33, 36, 43, 2, yl[4])
    c.chamfer_rect(28, 34, 35, 42, 2, bl[2])
    # Glowing turquoise & gold scarab emblem in center of seal
    c.ellipse(31.5, 38, 2.2, 2.8, tl[4])
    c.px(31, 35, yl[5])
    c.px(32, 35, yl[5])

    c.outline_silhouette(ink)
    c.px(31, 37, tl[5])
    c.px(32, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-chm-cnd (1x3 = 16x48, Class A)
# Slender sandstone-and-bronze tomb lamp stand flickering with warm oil flame.
# ---------------------------------------------------------------------------
def make_chm_cnd() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    or_ = R["orange"]
    tl = R["teal"]

    # Stepped square sandstone base plinth (x=3..12, y=39..45)
    c.rect(3, 42, 12, 45, ch[4])
    c.hline(3, 12, 42, cr[5])
    c.rect(5, 39, 10, 41, cr[4])
    c.hline(5, 10, 39, cr[5])

    # Slender fluted sandstone shaft (x=6..9, y=20..38)
    c.rect(6, 20, 9, 38, cr[3])
    c.vline(6, 20, 38, cr[5])
    c.vline(9, 20, 38, ch[4])
    # Turquoise band rings
    c.hline(6, 9, 28, tl[3])
    c.hline(6, 9, 35, tl[3])

    # Coiled gilded bronze Uraeus cobra capital supporting the lamp bowl (y=15..22)
    c.rect(5, 17, 10, 20, yl[3])
    c.px(4, 18, yl[4])   # cobra hood flare left
    c.px(11, 18, yl[2])  # cobra hood flare right
    c.hline(6, 9, 22, yl[3])

    # Shallow 3/4 bronze lotus oil bowl (x=3..12, y=12..16)
    c.poly([(3, 13), (12, 13), (10, 16), (5, 16)], yl[3])
    c.hline(3, 12, 12, yl[4])
    c.hline(5, 10, 13, or_[2])  # warm oil pool

    # Flickering warm golden-orange oil flame (x=6..9, y=4..12)
    c.poly([(6, 12), (7, 6), (8, 4), (10, 9), (9, 12)], or_[3])
    c.poly([(7, 12), (8, 6), (9, 10), (8, 12)], yl[4])
    c.vline(8, 8, 11, yl[5])

    c.outline_silhouette(ink)
    c.px(8, 9, cr[6])
    c.px(7, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-chm-alt (3x2 = 48x32, Class B)
# Dark obsidian-inlaid tomb ritual altar topped with glowing golden scarab and urns.
# ---------------------------------------------------------------------------
def make_chm_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kr = R["kuro"]
    nv = R["navy"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    cr = R["cream"]

    # Stepped dark-obsidian base plinth (x=4..43, y=23..28)
    c.chamfer_rect(4, 24, 43, 28, 2, kr[1])
    c.hline(6, 41, 24, kr[4])

    # Main 3/4 obsidian altar block: broad top plane (y=8..15) + carved front face (y=16..24)
    c.poly([(8, 8), (39, 8), (42, 15), (5, 15)], kr[2])
    c.hline(8, 39, 8, kr[5])  # glossy obsidian bevel reflection
    c.frame(9, 9, 38, 14, yl[3])  # inlaid gold top border
    c.rect(10, 10, 37, 13, nv[1])

    # Altar front elevation with golden winged curse emblem & crimson runes
    c.rect(6, 16, 41, 24, kr[0])
    c.hline(6, 41, 16, yl[4])  # gilded cornice strip
    # Glowing golden winged eye/curse glyph on front panel
    c.hline(16, 31, 19, yl[3])
    c.hline(18, 29, 20, tl[3])
    c.rect(22, 18, 25, 21, yl[4])
    c.px(23, 19, rd[4])
    # Flanking vertical gold pillars
    c.vline(10, 17, 23, yl[2])
    c.vline(37, 17, 23, yl[2])

    # Ritual relics atop altar:
    # Central glowing golden-and-turquoise Scarab idol on small gold Cushion (x=20..27, y=5..13)
    c.ellipse(23.5, 10, 4, 2.5, yl[3])
    c.ellipse(23.5, 9, 3, 2.5, yl[4])
    c.ellipse(23.5, 9, 1.8, 1.8, tl[4])
    c.px(23, 6, yl[5])
    c.px(24, 6, yl[5])
    # Left & right small alabaster-and-gold ritual chalices/urns
    c.rect(12, 7, 15, 12, cr[5])
    c.hline(12, 15, 9, yl[4])
    c.px(13, 6, yl[4])
    c.rect(32, 7, 35, 12, cr[4])
    c.hline(32, 35, 9, yl[4])
    c.px(33, 6, yl[4])

    c.outline_silhouette(ink)
    c.px(23, 8, tl[5])
    c.px(24, 9, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-chm-scr (2x2 = 32x32, Class B)
# Carved limestone reliquary coffer cradling ancient gold-capped papyrus scrolls.
# ---------------------------------------------------------------------------
def make_chm_scr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    wd = R["wood"]

    c.ellipse(16, 27, 12, 3, st[1])

    # Back-shifted limestone lid behind open coffer (x=7..25, y=5..9)
    c.poly([(8, 5), (24, 5), (25, 8), (7, 8)], cr[4])
    c.hline(8, 24, 5, cr[6])
    c.hline(7, 25, 8, yl[3])

    # Open 3/4 coffer interior basin (x=6..25, y=9..16)
    c.poly([(7, 9), (24, 9), (26, 15), (5, 15)], wd[1])
    c.hline(7, 24, 9, yl[4])

    # Nested ancient gold-capped papyrus scrolls resting diagonally/horizontally inside!
    for sy, sx0, sx1 in ((10, 9, 22), (12, 8, 21), (14, 10, 23)):
        c.hline(sx0 + 1, sx1 - 1, sy, cr[5])
        c.hline(sx0 + 1, sx1 - 1, sy + 1, ch[6])
        # Gleaming gold scroll end-caps
        c.rect(sx0, sy, sx0 + 1, sy + 1, yl[4])
        c.rect(sx1 - 1, sy, sx1, sy + 1, yl[3])
    # Royal crimson ribbon & golden wax seal on front scroll
    c.vline(16, 12, 16, rd[3])
    c.px(16, 14, yl[5])

    # Carved limestone coffer front elevation with gilded corners & turquoise lotus (y=16..26)
    c.rect(5, 16, 26, 26, cr[3])
    c.hline(5, 26, 16, yl[4])
    # Gilded corner pilasters & feet
    c.rect(5, 16, 7, 27, yl[3])
    c.rect(24, 16, 26, 27, yl[2])
    c.vline(6, 17, 26, yl[4])
    # Carved turquoise & gold winged lotus plaque on front
    c.rect(10, 19, 21, 23, ch[4])
    c.hline(11, 20, 20, tl[3])
    c.rect(14, 19, 17, 22, yl[4])
    c.px(15, 20, tl[5])

    c.outline_silhouette(ink)
    c.px(16, 14, yl[5])
    c.px(9, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-chm-pil (2x4 = 32x64, Class A)
# Square carved sandstone burial-chamber pillar bearing deep blue-and-gold reliefs.
# ---------------------------------------------------------------------------
def make_chm_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    rd = R["red"]
    st = R["stone"]

    # Stepped sandstone plinth base with fine golden tomb sand drift (y=52..60)
    c.poly([(6, 52), (24, 52), (27, 56), (4, 56)], cr[4])
    c.rect(4, 56, 23, 60, cr[3])
    c.rect(24, 55, 27, 59, ch[3])  # shaded right side of plinth
    c.hline(4, 23, 56, cr[5])
    # Small drift of tomb sand at front-left foot
    c.ellipse(9, 59, 5, 1.8, ch[6])

    # Tall 3/4 square sandstone shaft: broad front face (x=7..21) + shaded right side face (x=22..25)
    c.rect(7, 16, 21, 53, cr[3])
    c.rect(8, 17, 20, 52, cr[4])
    c.vline(7, 16, 53, cr[5])  # sunlit left edge
    c.poly([(22, 16), (25, 13), (25, 51), (22, 53)], ch[4])  # right 3/4 depth plane!
    c.vline(25, 13, 51, ch[2])

    # Deeply carved lapis-blue & gold sunken relief panel on front face (x=9..19, y=19..50)
    c.rect(9, 19, 19, 50, bl[1])
    c.frame(9, 19, 19, 50, yl[3])
    # Top emblem: Golden Solar Disk + Crescent
    c.ellipse(14, 23, 2.5, 2.5, yl[4])
    c.px(14, 23, rd[4])
    # Middle relief: Golden Falcon Horus / Jackal Anubis deity holding Ankh (y=28..42)
    c.rect(13, 30, 15, 39, yl[4])  # gilded torso/kilt
    c.hline(12, 16, 31, tl[4])     # turquoise broad collar
    c.px(13, 28, yl[4])            # jackal ear 1
    c.px(15, 28, yl[4])            # jackal ear 2
    c.hline(13, 16, 29, yl[5])     # jackal snout
    c.vline(11, 32, 41, yl[3])     # golden staff
    c.px(17, 34, tl[4])            # turquoise ankh held in right hand
    c.vline(17, 35, 37, yl[4])
    # Lower horizontal hieroglyph register bands (y=44..48)
    c.hline(11, 17, 44, tl[4])
    c.hline(11, 17, 46, yl[4])
    c.hline(12, 16, 48, rd[4])

    # 3/4 Square abacus capital & visible flat top plane (y=4..16)
    c.poly([(5, 8), (22, 8), (26, 4), (9, 4)], cr[5])  # visible top plane!
    c.hline(9, 26, 4, cr[6])
    c.rect(5, 9, 22, 15, cr[4])
    c.poly([(23, 9), (26, 5), (26, 12), (23, 15)], ch[3])
    # Polychrome lotus band around capital neck
    c.hline(6, 21, 11, tl[3])
    c.hline(6, 21, 13, yl[4])
    c.hline(6, 21, 15, st[2])

    c.outline_silhouette(ink)
    c.px(14, 22, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-chm-grt (2x2 = 32x32, Class B, decal=True)
# Ancient carved stone floor grate partially filled with trickling golden sand.
# ---------------------------------------------------------------------------
def make_chm_grt() -> Canvas:
    c = Canvas(2, 2)  # 32x32, flat walkable floor decal!
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    kr = R["kuro"]
    yl = R["yellow"]
    tl = R["teal"]

    # Flush square carved sandstone floor frame (x=3..28, y=3..28)
    c.chamfer_rect(3, 3, 28, 28, 2, st[2])
    c.chamfer_rect(4, 4, 27, 27, 1, cr[3])
    c.hline(5, 26, 4, cr[5])
    c.vline(4, 5, 26, cr[4])
    # Small corner turquoise glyph inlays on stone curb
    for gx, gy in ((6, 6), (25, 6), (6, 25)):
        c.px(gx, gy, tl[3])

    # Deep dark subterranean grate pit interior (x=7..24, y=7..24)
    c.rect(7, 7, 24, 24, kr[0])
    # Inner north/west stone lip thickness (2px visible depth on top & left of pit!)
    c.hline(7, 24, 7, st[2])
    c.hline(7, 24, 8, st[1])
    c.vline(7, 7, 24, st[2])

    # Heavy weathered bronze/stone grate bars crossing pit (3 vertical, 2 horizontal)
    for bx in (11, 15, 19):
        c.rect(bx, 7, bx + 1, 24, st[3])
        c.vline(bx, 7, 24, cr[3])
    for by in (12, 18):
        c.rect(7, by, 24, by + 1, st[3])
        c.hline(7, 24, by, cr[4])

    # Golden desert sand drifting across bottom-right corner & trickling into grate slots!
    c.poly([(16, 15), (27, 13), (28, 26), (13, 28), (14, 21)], ch[5])
    c.poly([(18, 17), (26, 15), (27, 25), (16, 27)], cr[4])
    c.poly([(20, 19), (25, 18), (25, 24), (19, 25)], cr[5])
    # Trickling sand grains spilling inside adjacent dark holes
    c.px(17, 15, yl[4])
    c.px(14, 16, ch[6])
    c.px(13, 20, cr[4])
    c.px(17, 21, yl[4])

    return c


# ---------------------------------------------------------------------------
# 9. de-w03-chm-urn (2x2 = 32x32, Class B)
# Cluster of dusty pointed-base antique clay tomb jars tied with dry linen.
# ---------------------------------------------------------------------------
def make_chm_urn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    bk = R["brick"]
    ak = R["aka"]
    ch = R["cha"]
    kn = R["kinari"]
    wh = R["white"]
    tl = R["teal"]
    so = R["soil"]

    # Sand/stone ring base holding pointed-bottom Egyptian amphorae
    c.ellipse(16, 26, 12, 3.5, so[2])
    c.ellipse(15, 26, 9, 2.5, ch[4])

    # Back-left tall terracotta tomb amphora with linen stopper & cord (x=6..16, y=5..25)
    c.ellipse(11, 16, 5, 7, bk[3])
    c.ellipse(10, 15, 3.5, 5.5, bk[4])
    c.px(9, 13, bk[5])
    # Decorative teal & dark-brown painted shoulder bands
    c.hline(7, 15, 13, tl[2])
    c.hline(7, 15, 14, bk[1])
    # Amphora handles
    c.vline(6, 10, 13, bk[3])
    c.vline(16, 10, 13, bk[2])
    # Dry linen cloth cap tied over jar mouth (y=5..9)
    c.rect(9, 6, 13, 9, kn[4])
    c.hline(9, 13, 6, kn[5])
    c.hline(8, 14, 8, ch[3])  # twine tie

    # Right medium clay jar with clay seal (x=17..26, y=11..26)
    c.ellipse(21.5, 19, 4.5, 6, ak[3])
    c.ellipse(20.5, 18, 3, 4.5, ak[5])
    c.hline(18, 25, 17, bk[2])
    c.rect(19, 11, 24, 13, kn[3])
    c.hline(19, 24, 11, kn[4])

    # Front-center small pointed tomb jar leaning forward (x=11..19, y=17..27)
    c.ellipse(15, 22, 4, 4.5, ch[4])
    c.ellipse(14, 21, 2.5, 3, ch[6])
    c.rect(13, 17, 17, 18, kn[4])
    c.hline(12, 18, 22, tl[3])

    c.outline_silhouette(ink)
    # Dusty pale cobweb strands bridging between the jars (drawn cleanly over silhouette/interior)
    c.line(14, 8, 19, 12, wh[3])
    c.line(15, 10, 18, 12, wh[2])
    c.px(16, 10, wh[4])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-chm-eye (3x2 = 48x32, Class B, hang=True)
# Carved sandstone wall medallion inlaid with luminous turquoise Eye of Horus.
# ---------------------------------------------------------------------------
def make_chm_eye() -> Canvas:
    c = Canvas(3, 2)  # 48x32, wall-mounted medallion (hang=True)
    ink = R["ink"][0]
    cr = R["cream"]
    ch = R["cha"]
    st = R["stone"]
    yl = R["yellow"]
    tl = R["teal"]
    gl = R["glass"]
    bl = R["blue"]

    # Octagonal carved sandstone wall medallion with 3px 3/4 top ledge (x=5..42, y=4..27)
    c.chamfer_rect(5, 4, 42, 27, 5, st[2])   # outer bevel shadow
    c.chamfer_rect(5, 4, 41, 9, 4, cr[5])    # sunlit 3/4 top thickness ledge
    c.chamfer_rect(6, 7, 41, 26, 4, cr[3])   # carved sandstone face
    c.chamfer_rect(8, 8, 39, 24, 3, cr[4])
    # Gold & lapis inner border ring
    c.hline(11, 36, 8, yl[3])
    c.hline(11, 36, 24, yl[2])
    c.vline(8, 11, 21, yl[3])
    c.vline(39, 11, 21, yl[2])

    # Iconic Wedjat Eye of Horus inlaid in gold, lapis blue, and glowing turquoise!
    # Curved lapis-and-gold eyebrow (y=10..12)
    c.hline(15, 32, 10, bl[2])
    c.hline(12, 15, 11, bl[2])
    c.hline(32, 35, 11, bl[2])
    c.hline(16, 31, 11, yl[4])

    # Almond eye contour + cosmetic tail extending right (y=13..18)
    c.poly([(14, 16), (19, 13), (28, 13), (33, 16), (28, 18), (19, 18)], yl[3])
    c.poly([(16, 16), (20, 14), (27, 14), (31, 16), (27, 17), (20, 17)], cr[6])
    # Extended kohl cosmetic line to the right
    c.hline(33, 37, 16, bl[2])
    c.px(37, 15, yl[4])

    # Luminous turquoise-cyan iris & dark lapis pupil (centered at x=23.5, y=15.5)
    c.ellipse(23.5, 15.5, 3.0, 2.2, tl[3])
    c.ellipse(23.5, 15.5, 2.0, 1.6, tl[4])
    c.rect(23, 15, 24, 16, bl[0])

    # Iconic Falcon cheek vertical drop & curled spiral flourish below eye (y=18..23)
    c.vline(23, 18, 22, yl[4])
    c.vline(24, 18, 22, tl[4])
    # Spiral curl sweeping right & curling up
    c.line(25, 18, 30, 22, bl[2])
    c.hline(30, 33, 22, tl[4])
    c.px(33, 21, tl[5])
    c.px(32, 20, yl[4])

    c.outline_silhouette(ink)
    # Radiant turquoise-cyan glint inside Eye of Horus AFTER outline
    c.px(22, 15, gl[6])
    c.px(25, 16, tl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-chm-brz", 2, 3, "Class A", make_chm_brz),
    ("de-w03-chm-mrl", 4, 3, "Class A (hang)", make_chm_mrl),
    ("de-w03-chm-dor", 4, 4, "Class A", make_chm_dor),
    ("de-w03-chm-cnd", 1, 3, "Class A", make_chm_cnd),
    ("de-w03-chm-alt", 3, 2, "Class B", make_chm_alt),
    ("de-w03-chm-scr", 2, 2, "Class B", make_chm_scr),
    ("de-w03-chm-pil", 2, 4, "Class A", make_chm_pil),
    ("de-w03-chm-grt", 2, 2, "Class B (decal)", make_chm_grt),
    ("de-w03-chm-urn", 2, 2, "Class B", make_chm_urn),
    ("de-w03-chm-eye", 3, 2, "Class B (hang)", make_chm_eye),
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
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b07 Underground Tomb Chambers (4x QA | fable-city.json)",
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

    verify_against_catalog("de03_b07", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
