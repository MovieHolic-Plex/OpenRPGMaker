#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b05.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b05
Title: 정글 원주민·고대 섬 신전 토템·석상·제단·화로 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with jagged/serrated jungle vine tufts
(zero smooth oval blobs), hang=True wall mask, decal=True sun-calendar slab, and
post-outline turquoise flame & solid-gold specular highlights.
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "pi02_b05"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to pirate-isles.json RGBA tuples."""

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
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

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


def draw_jagged_vine_clump(c: Canvas, cx: int, cy: int, rx: int, ry: int, hang_len: int = 0, seed: int = 1) -> None:
    """Serrated multi-lobed emerald jungle moss/vine tuft + hanging tendrils (NEVER an oval!)."""
    gn = R["green"]
    fl = R["foliage"]
    for y in range(cy - ry - 1, cy + ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            jag = 0.34 * math.sin(ang * 5.0 + seed) + 0.22 * math.cos(ang * 9.0 + seed * 2)
            if math.hypot(dx, dy) <= 0.86 + jag:
                if dx + dy < -0.28:
                    c.px(x, y, gn[4] if (x + y) % 3 != 0 else gn[5])
                elif dx + dy < 0.25:
                    c.px(x, y, gn[3] if (x * 3 + y) % 2 == 0 else fl[3])
                else:
                    c.px(x, y, fl[1])
    if hang_len > 0:
        for strand_dx, slen in ((-rx // 2, hang_len), (rx // 2, max(2, hang_len - 2))):
            sx = cx + strand_dx
            for dy in range(1, slen + 1):
                wx = sx + ((dy + seed) % 2)
                c.px(wx, cy + ry + dy, fl[2] if dy > slen // 2 else gn[3])
                if dy % 3 == 1:
                    c.px(wx - 1, cy + ry + dy, gn[4])


# ---------------------------------------------------------------------------
# 1. pi-w02-tki-tot (2x4 = 32x64, Class C)
# Tall carved dark-wood island tiki totem pole painted with turquoise, crimson, and gold spirit masks.
# ---------------------------------------------------------------------------
def make_tki_tot() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    tl = R["teal"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["stone"]
    ink = R["ink"][0]

    # Carved volcanic-stone plinth ring at base (x=7..24, y=54..59)
    c.rect(7, 55, 24, 59, st[2])
    c.hline(7, 24, 55, st[4])
    c.rect(7, 56, 13, 59, st[3])

    # Main carved dark-teak cylindrical totem column (x=9..22, y=8..55)
    for y in range(8, 55):
        for x in range(9, 23):
            if x < 13:
                col = fw[3]
            elif x < 18:
                col = wd[3]
            else:
                col = dw[2]
            c.px(x, y, col)

    # Tier divider collars & top carved 3/4 oval cap
    c.ellipse(15.5, 8, 6.5, 2.2, cd[4])
    for hy in (23, 39):
        c.hline(8, 23, hy, dw[0])
        c.hline(8, 23, hy + 1, yl[4])

    # --- TIER 1 (TOP, y=9..22): Golden Sun-Hawk Tiki Spirit + Outspread Carved Wings! ---
    # Carved painted feathered wings jutting out left (x=2..8) & right (x=23..29)
    c.poly([(9, 11), (2, 8), (3, 14), (9, 17)], rd[3])
    c.hline(3, 8, 9, yl[4])
    c.hline(4, 8, 12, tl[4])
    c.poly([(22, 11), (29, 8), (28, 14), (22, 17)], rd[2])
    c.hline(23, 28, 9, yl[3])
    c.hline(23, 27, 12, tl[3])
    # Top face: golden brow, fierce slanted turquoise eyes, hooked beak & grin
    c.hline(10, 21, 10, yl[4])
    c.rect(11, 12, 13, 13, tl[5])
    c.rect(18, 12, 20, 13, tl[4])
    c.poly([(15, 13), (17, 17), (14, 17)], og[4])  # Hooked hawk beak
    c.rect(11, 19, 20, 21, dw[0])
    for tx in (12, 14, 17, 19):
        c.vline(tx, 19, 20, cr[5])

    # --- TIER 2 (MIDDLE, y=25..38): Turquoise Lagoon-God Tiki Mask ---
    c.rect(10, 26, 21, 37, tl[2])
    c.rect(10, 26, 15, 37, tl[3])
    # Raised golden brow chevrons & wide round glowing eyes
    c.line(10, 27, 15, 29, yl[4])
    c.line(21, 27, 16, 29, yl[3])
    c.rect(11, 29, 13, 31, yl[5])
    c.px(12, 30, dw[0])
    c.rect(18, 29, 20, 31, yl[4])
    c.px(19, 30, dw[0])
    # Broad flared tiki nose & grimacing fanged mouth
    c.rect(14, 30, 17, 33, fw[4])
    c.rect(11, 34, 20, 37, dw[0])
    c.hline(11, 20, 34, rd[3])
    for tx in (12, 15, 16, 19):
        c.px(tx, 35, cr[6])
        c.px(tx, 36, cr[4])

    # --- TIER 3 (BOTTOM, y=41..54): Crimson War-Boar Guardian Mask ---
    c.rect(10, 41, 21, 53, rd[2])
    c.rect(10, 41, 15, 53, rd[3])
    c.hline(11, 14, 43, yl[5])
    c.hline(17, 20, 43, yl[4])
    c.rect(14, 45, 17, 47, cd[4])
    # Curving cream boar tusks jutting out at sides of lower jaw!
    c.rect(11, 49, 20, 52, dw[0])
    c.line(10, 51, 8, 48, cr[6])
    c.line(21, 51, 23, 48, cr[5])
    for tx in (13, 15, 18):
        c.px(tx, 50, cr[5])

    c.shadow_under(7, 24, 60, 61, st[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-tki-st (3x4 = 48x64, Class C)
# Monumental weathered volcanic-stone island head monolith draped with emerald jungle vines and moss.
# ---------------------------------------------------------------------------
def make_tki_st() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    pv = R["pavement"]
    kr = R["kuro"]
    ms = R["moss"]
    ink = R["ink"][0]

    # Sunken mossy temple earth & stone rubble apron at base (x=7..41, y=51..59)
    c.poly([(7, 55), (15, 51), (34, 51), (41, 55), (38, 59), (10, 59)], pv[2])

    # Monumental 3/4 Moai / Island Head Monolith (slightly angled toward front-right, x=10..38, y=8..56)
    # Main angular basalt head block
    c.poly([(12, 11), (32, 10), (36, 17), (35, 55), (11, 56), (10, 18)], pv[3])
    # 3/4 Flat weathered top crown plateau (y=8..14)
    c.poly([(14, 8), (31, 8), (35, 13), (12, 14)], st[4])
    c.hline(15, 29, 9, st[5])

    # Sunlit left cheek & temple plane (x=10..18, y=14..54)
    c.poly([(10, 15), (16, 14), (16, 55), (11, 55)], st[4])
    # Elongated carved stone ears on left (x=8..11, y=22..37) & right (x=35..38, y=22..37)
    c.rect(8, 22, 10, 37, st[4])
    c.vline(9, 24, 35, pv[2])
    c.rect(35, 23, 37, 37, pv[2])
    c.vline(36, 25, 35, kr[1])

    # Heavy overhanging angular stone Brow Ridge (x=13..35, y=17..21)
    c.poly([(13, 17), (35, 17), (34, 21), (13, 21)], st[4])
    c.hline(14, 33, 17, st[5])
    # Deep cavernous shadowed eye sockets beneath brow!
    c.rect(15, 21, 21, 25, kr[1])
    c.rect(26, 21, 32, 25, kr[1])
    c.hline(16, 20, 22, kr[0])
    c.hline(27, 31, 22, kr[0])

    # Long chiseled trapezoidal Monolith Nose projecting down center-right (x=21..27, y=21..39)
    c.poly([(22, 21), (25, 21), (27, 38), (20, 38)], st[4])
    c.vline(22, 21, 38, st[5])
    c.hline(21, 26, 39, kr[1])  # Flared nostril shadow

    # Stern chiseled downturning stone lips & jutting chin (x=16..32, y=43..51)
    c.hline(17, 31, 43, st[4])
    c.hline(16, 32, 44, kr[0])
    c.hline(17, 31, 45, pv[2])
    c.hline(16, 32, 51, pv[1])

    # Ancient weathered stone cracks & moss patches
    c.line(29, 13, 27, 19, kr[1])
    c.line(15, 34, 18, 40, pv[1])
    for mx, my in ((13, 52), (18, 54), (29, 53), (34, 51)):
        c.rect(mx, my, mx + 2, my + 1, ms[3])

    # Jagged/serrated emerald jungle vine clusters draped over left crown & right shoulder (ZERO smooth ovals!)
    draw_jagged_vine_clump(c, 16, 11, 6, 4, hang_len=11, seed=3)
    draw_jagged_vine_clump(c, 33, 14, 5, 3, hang_len=9, seed=7)
    draw_jagged_vine_clump(c, 11, 53, 5, 3, hang_len=0, seed=11)
    draw_jagged_vine_clump(c, 36, 53, 5, 3, hang_len=0, seed=13)

    c.shadow_under(9, 39, 59, 60, kr[0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-tki-alt (3x2 = 48x32, Class B)
# Moss-covered carved sandstone island temple altar set with golden offering bowl and glowing emerald idol.
# ---------------------------------------------------------------------------
def make_tki_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    st = R["straw"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    gn = R["green"]
    fl = R["foliage"]
    kr = R["kuro"]
    ink = R["ink"][0]

    # Stepped lower sandstone altar plinth (x=5..42, y=22..27)
    c.poly([(7, 22), (40, 22), (42, 27), (5, 27)], st[2])
    c.hline(7, 40, 22, cr[4])
    for bx in (15, 24, 33):
        c.vline(bx, 23, 27, st[1])

    # Main carved altar block: 3/4 flat top plane (y=10..15) + carved front relief slab (y=16..22)
    c.poly([(9, 10), (38, 10), (40, 15), (7, 15)], cr[3])
    c.hline(9, 38, 10, cr[5])
    c.rect(8, 16, 39, 22, st[3])
    c.hline(8, 39, 16, ch[3])
    # Carved sun-spiral & serpent frieze along front face of altar!
    c.rect(11, 17, 36, 21, st[2])
    for sx in (14, 23, 32):
        c.rect(sx, 18, sx + 2, 20, yl[3])
        c.px(sx + 1, 19, ch[2])

    # Jagged emerald jungle moss tufts clinging to left & right corners of altar!
    draw_jagged_vine_clump(c, 9, 14, 4, 2, hang_len=5, seed=2)
    draw_jagged_vine_clump(c, 39, 24, 4, 2, hang_len=0, seed=6)

    # Offerings arranged atop 3/4 altar slab:
    # 1) Golden sacrificial chalice / offering bowl on left-center (x=14..20, y=6..13)
    c.rect(16, 11, 18, 13, rt[4])
    c.hline(15, 19, 13, yl[4])
    c.poly([(14, 7), (20, 7), (19, 10), (15, 10)], og[4])
    c.hline(15, 19, 7, R["red"][3])  # Ruby wine / fire inside golden chalice

    # 2) Glossy black obsidian ritual dagger in center (x=22..27, y=12..14)
    c.line(22, 13, 26, 12, kr[1])
    c.px(24, 12, R["glass"][5])
    c.px(21, 13, yl[4])  # Gold hilt

    # 3) Glowing Emerald Jade Spirit Idol on right of altar (x=29..34, y=4..13)
    c.rect(29, 6, 34, 13, fl[3])
    c.rect(30, 4, 33, 6, gn[3])
    c.vline(29, 6, 13, gn[4])

    c.shadow_under(5, 42, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming gold chalice & glowing emerald jade idol eyes/aura!
    c.px(15, 8, yl[5])
    c.px(16, 8, R["white"][6])
    c.px(30, 5, gn[5])
    c.px(32, 5, gn[5])
    c.px(31, 8, fl[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-tki-brz (2x2 = 32x32, Class B)
# Carved volcanic-stone jungle temple fire bowl burning bright mystical turquoise flames.
# ---------------------------------------------------------------------------
def make_tki_brz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kr = R["kuro"]
    pv = R["pavement"]
    st = R["stone"]
    tl = R["teal"]
    gl = R["glass"]
    ms = R["moss"]
    ink = R["ink"][0]

    # Carved stepped basalt pedestal & 3 stone claw feet (x=7..24, y=21..28)
    c.rect(10, 21, 21, 25, kr[2])
    c.poly([(7, 25), (10, 22), (12, 27), (8, 28)], st[3])
    c.poly([(24, 25), (21, 22), (19, 27), (23, 28)], pv[1])
    c.rect(14, 24, 17, 28, pv[2])
    # Moss flecks on lower stone feet
    c.px(9, 26, ms[3])
    c.px(22, 26, ms[2])

    # Wide carved volcanic-stone fire bowl with tiki fang reliefs around exterior (x=5..26, y=13..21)
    c.poly([(5, 14), (26, 14), (23, 21), (8, 21)], pv[2])
    c.poly([(5, 14), (15, 14), (14, 21), (8, 21)], st[3])
    # Carved geometric tiki zig-zag teeth around bowl belly
    for tx in range(8, 24, 3):
        c.px(tx, 17, st[5] if tx < 16 else st[4])
        c.px(tx + 1, 18, kr[1])
    # 3/4 Open stone bowl rim (cx=15.5, cy=14)
    c.ellipse(15.5, 14, 10.5, 3.0, st[4])
    c.ellipse(15.5, 14, 8.5, 2.0, tl[1])

    # Mystical Turquoise Spirit Flame silhouette rising from brazier (x=9..22, y=3..14)
    c.poly([(9, 14), (8, 9), (12, 5), (16, 2), (20, 6), (23, 10), (21, 14)], tl[2])
    c.poly([(11, 14), (11, 9), (16, 4), (20, 9), (20, 14)], tl[4])

    c.shadow_under(7, 24, 28, 29, kr[0])
    c.outline_silhouette(ink)

    # Post-outline luminous turquoise-cyan & white spirit fire core + floating wisps!
    c.poly([(12, 14), (13, 9), (16, 5), (18, 9), (19, 14)], tl[5])
    c.poly([(14, 14), (15, 9), (16, 7), (17, 10), (17, 14)], gl[6])
    c.vline(16, 10, 13, R["white"][6])
    c.px(11, 4, tl[5])
    c.px(21, 5, gl[6])
    c.px(16, 2, tl[5])
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-tki-arc (4x4 = 64x64, Class C)
# Crumbling ancient jungle stone temple gateway arch engraved with sun glyphs and dangling roots.
# ---------------------------------------------------------------------------
def make_tki_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    yl = R["yellow"]
    og = R["orange"]
    wd = R["wood"]
    ink = R["ink"][0]

    # Left & Right stepped ancient temple stone pillars (x=7..21 and x=42..56, y=20..58)
    for px0, lit_col, mid_col, shd_col in ((8, st[4], st[3], pv[2]), (43, st[3], pv[2], pv[1])):
        # Stepped stone plinth base (y=52..58)
        c.rect(px0 - 2, 53, px0 + 14, 58, mid_col)
        c.hline(px0 - 2, px0 + 14, 53, lit_col)
        # Main coursed stone pillar shaft (y=21..52)
        c.rect(px0, 21, px0 + 12, 52, mid_col)
        c.rect(px0, 21, px0 + 4, 52, lit_col)
        c.vline(px0 + 12, 21, 52, shd_col)
        # Mortar courses & carved spiral serpent glyphs on pillar face
        for cy in range(26, 52, 6):
            c.hline(px0, px0 + 12, cy, pv[1])
            c.rect(px0 + 4, cy - 4, px0 + 8, cy - 2, shd_col)
            c.px(px0 + 5, cy - 3, yl[3])

    # Massive cantilevered ancient stone lintel entablature across top (x=4..59, y=7..23)
    # 3/4 Flat weathered top roof slab (y=7..12) — chipped missing stone notch on right!
    c.poly([(7, 7), (52, 7), (55, 9), (59, 12), (4, 12)], st[4])
    c.hline(8, 51, 8, st[5])
    # Stepped front frieze face of lintel (y=13..22)
    c.rect(5, 13, 58, 20, st[3])
    c.hline(5, 58, 13, pv[1])
    c.rect(7, 21, 56, 22, pv[2])
    # Corbelled stone brackets at inner upper corners of doorway (y=23..26)
    c.poly([(20, 23), (25, 23), (20, 28)], pv[1])
    c.poly([(43, 23), (38, 23), (43, 28)], pv[1])

    # Engraved Golden Sun- & Twin-Serpent Medallion in center of lintel frieze (cx=31.5, cy=16.5)
    c.rect(25, 14, 38, 19, pv[1])
    c.ellipse(31.5, 16.5, 3.2, 2.5, yl[4])
    c.px(31, 16, yl[5])
    c.px(32, 16, og[4])
    # Flanking carved serpent heads facing sun medallion
    for sx, dir_x in ((22, -1), (41, 1)):
        c.hline(sx - 2, sx + 2, 16, yl[3])
        c.px(sx + dir_x * 2, 15, cr[4])

    # Crumbling chipped stone notch on top-right of lintel
    c.rect(51, 7, 54, 8, None)

    # Dangling woody jungle aerial roots hanging inside the open archway ceiling! (y=23..35)
    for rx, rlen in ((26, 9), (29, 6), (37, 11), (40, 7)):
        for dy in range(rlen):
            c.px(rx + (dy % 2), 23 + dy, wd[3] if dy < rlen - 2 else wd[4])

    # Jagged/serrated emerald jungle vine & moss clumps overgrowing lintel & pillar bases!
    draw_jagged_vine_clump(c, 13, 11, 7, 4, hang_len=12, seed=4)
    draw_jagged_vine_clump(c, 48, 12, 6, 4, hang_len=10, seed=8)
    draw_jagged_vine_clump(c, 9, 55, 5, 3, hang_len=0, seed=12)
    draw_jagged_vine_clump(c, 55, 55, 5, 3, hang_len=0, seed=15)

    c.shadow_under(6, 22, 59, 60, R["kuro"][0])
    c.shadow_under(41, 57, 59, 60, R["kuro"][0])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-tki-drm (2x2 = 32x32, Class B)
# Pair of carved ceremonial hollowed-log island drums with stretched hide heads and wooden beaters.
# ---------------------------------------------------------------------------
def make_tki_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cr = R["cream"]
    st = R["straw"]
    rd = R["red"]
    tl = R["teal"]
    yl = R["yellow"]
    ink = R["ink"][0]

    def draw_island_drum(cx: int, y_top: int, y_bot: int, rx: int, paint_r: list[RGBA]) -> None:
        # Carved hollowed-log drum body with slotted foot cutouts at bottom
        for y in range(y_top + 2, y_bot + 1):
            t = (y - y_top) / max(1, y_bot - y_top)
            w_row = rx - (1 if t > 0.78 else 0)
            for x in range(cx - w_row, cx + w_row + 1):
                if y >= y_bot - 2 and abs(x - cx) in (0, 1):
                    continue  # Carved hollow acoustic slot at base
                lit = x < cx
                if y_top + 6 <= y <= y_top + 10:
                    # Painted tribal zig-zag band around drum waist
                    zig = ((x + y) % 3 == 0)
                    col = yl[4] if zig else (paint_r[4] if lit else paint_r[2])
                else:
                    col = fw[3] if lit else wd[2]
                c.px(x, y, col)
        # Stretched rawhide drumhead (3/4 oval top) + crisscrossed rope tension lacings!
        c.ellipse(cx, y_top + 2, rx + 0.4, 2.8, st[3])
        c.ellipse(cx, y_top + 1.5, rx - 0.6, 2.0, cr[5])
        c.hline(cx - rx + 2, cx + rx - 2, y_top + 1, cr[6])
        for lx in range(cx - rx + 1, cx + rx, 3):
            c.line(lx, y_top + 4, lx + 1, y_top + 7, st[4])

    # Taller rear-left crimson-painted ceremonial log drum (cx=11, y=5..26, rx=6)
    draw_island_drum(11, 5, 26, 6, rd)
    # Shorter wider foreground-right turquoise-painted ceremonial log drum (cx=21, y=11..28, rx=6)
    draw_island_drum(21, 11, 28, 6, tl)

    # Pair of wooden drum beaters with wrapped rawhide heads resting across the drums!
    c.line(7, 8, 16, 5, cd[5])
    c.rect(15, 4, 16, 5, cr[6])
    c.line(17, 15, 27, 11, cd[5])
    c.rect(17, 14, 18, 15, rd[4])

    c.shadow_under(5, 27, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-tki-msk (2x2 = 32x32, Class B, hang=True)
# Ornate painted wooden island spirit mask crowned with bright macaw feathers and cowrie shells.
# ---------------------------------------------------------------------------
def make_tki_msk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    cr = R["cream"]
    st = R["straw"]
    ink = R["ink"][0]

    # Wall-hanging hemp loop at top center (hang=True: NO floor shadow!)
    c.px(15, 2, st[4])
    c.px(16, 2, st[4])

    # Radiant fan headdress of jagged Scarlet, Gold, and Turquoise Macaw Feathers! (y=3..14, x=4..27)
    feathers = [
        (-11, -3, bl[4], tl[4]),
        (-9, -6, rd[4], og[4]),
        (-6, -8, og[4], yl[5]),
        (-3, -9, tl[4], tl[5]),
        (0, -10, rd[4], yl[5]),
        (3, -9, tl[4], tl[5]),
        (6, -8, og[4], yl[4]),
        (9, -6, rd[3], og[4]),
        (11, -3, bl[3], tl[3]),
    ]
    for dx, dy, tip_c, base_c in feathers:
        steps = max(abs(dx), abs(dy))
        for s in range(2, steps + 1):
            t = s / steps
            px = int(round(15.5 + dx * t))
            py = int(round(13 + dy * t))
            col = tip_c if t > 0.55 else base_c
            c.px(px, py, col)
            if 0.3 < t < 0.85:
                c.px(px + (1 if dx < 0 else -1), py, col)

    # Carved wooden shield-shaped Spirit Mask face (x=9..22, y=10..27)
    c.poly([(10, 11), (21, 11), (23, 18), (19, 27), (12, 27), (8, 18)], wd[3])
    c.poly([(10, 11), (16, 11), (15, 26), (12, 26), (9, 18)], fw[3])

    # Bold turquoise & crimson war-paint stripes across cheeks & forehead
    c.hline(11, 20, 12, tl[4])
    c.line(9, 19, 13, 21, rd[4])
    c.line(22, 19, 18, 21, rd[3])

    # Slanted fierce spirit eyes + carved wooden nose ridge
    c.poly([(10, 15), (14, 16), (13, 18), (10, 17)], yl[5])
    c.px(12, 16, dw[0])
    c.poly([(21, 15), (17, 16), (18, 18), (21, 17)], yl[4])
    c.px(19, 16, dw[0])
    c.rect(15, 15, 16, 20, cd_col := R["cedar"][4])

    # Grinning dark mouth set with pale cowrie-shell teeth
    c.rect(12, 22, 19, 25, dw[0])
    for tx in (13, 15, 16, 18):
        c.px(tx, 23, cr[6])
        c.px(tx, 24, cr[4])

    # Dangling cowrie shells & raffia fringe along lower chin & cheeks!
    for cx_s, cy_s in ((7, 19), (8, 23), (11, 28), (15, 29), (20, 28), (23, 23), (24, 19)):
        c.rect(cx_s, cy_s, cx_s + 1, cy_s + 1, cr[5])
        c.px(cx_s, cy_s, cr[6])

    c.outline_silhouette(ink)
    # Post-outline glowing golden spirit eyes
    c.px(11, 16, R["white"][6])
    c.px(20, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-tki-plt (2x3 = 32x48, Class B)
# Fractured fluted sandstone jungle ruin column wrapped in flowering vines and golden moss.
# ---------------------------------------------------------------------------
def make_tki_plt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    st = R["straw"]
    ch = R["cha"]
    rd = R["red"]
    pk = R["pink"]
    yl = R["yellow"]
    ms = R["moss"]
    ink = R["ink"][0]

    # Stepped square sandstone pedestal plinth at base (x=5..23, y=36..43)
    c.rect(5, 39, 23, 43, st[2])
    c.hline(5, 23, 39, cr[4])
    c.rect(7, 36, 21, 38, st[3])
    c.hline(7, 21, 36, cr[5])

    # Fallen broken fluted drum fragment lying on ground at front-right (x=19..28, y=37..44)
    c.poly([(20, 39), (26, 37), (28, 41), (22, 44), (19, 42)], st[3])
    c.line(20, 39, 26, 37, cr[5])
    c.line(21, 41, 27, 39, st[1])

    # Vertical fluted sandstone column shaft broken diagonally at top! (x=8..20, y=10..35)
    for y in range(11, 36):
        # Diagonal fracture line across top (y=11 on left sloping down to y=17 on right)
        fracture_y = 11 + int((20 - 8) * 0.0)
        for x in range(8, 21):
            top_break = 10 + int((x - 8) * 0.55) + ((x * 3) % 2)
            if y < top_break:
                continue
            if y <= top_break + 2:
                # Exposed pale fractured 3/4 cross-section core at broken top!
                c.px(x, y, cr[5] if x < 15 else cr[3])
                continue
            flute = (x - 8) % 3 == 0
            if flute:
                col = st[2] if x < 15 else ch[2]
            elif x < 13:
                col = cr[5]
            elif x < 17:
                col = cr[3]
            else:
                col = st[2]
            c.px(x, y, col)

    # Golden-green moss patches along horizontal drum seam (y=24)
    c.hline(8, 20, 24, ch[2])
    c.hline(9, 14, 23, ms[4])
    c.hline(15, 19, 25, yl[3])

    # Spiraling serrated emerald jungle vine wrapping the column + vivid red/pink jungle blossoms!
    draw_jagged_vine_clump(c, 11, 16, 4, 3, hang_len=4, seed=2)
    draw_jagged_vine_clump(c, 17, 27, 5, 3, hang_len=5, seed=5)
    draw_jagged_vine_clump(c, 7, 40, 4, 2, hang_len=0, seed=9)
    # Spiraling woody vine stem connecting upper & lower leaf clumps
    c.line(11, 18, 17, 26, R["foliage"][2])
    c.line(17, 28, 10, 36, R["foliage"][2])
    # Tiny tropical crimson-and-gold vine flowers
    for fx, fy in ((10, 15), (18, 26), (15, 29)):
        c.rect(fx, fy, fx + 1, fy + 1, rd[4])
        c.px(fx, fy, pk[5])
        c.px(fx + 1, fy, yl[5])

    c.shadow_under(5, 28, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-tki-idl (2x2 = 32x32, Class B)
# Stepped mossy jungle pedestal displaying a gleaming solid-gold sun-monkey treasure idol.
# ---------------------------------------------------------------------------
def make_tki_idl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    pv = R["pavement"]
    rt = R["rooftile"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    ink = R["ink"][0]

    # Stepped mossy temple stone pedestal (x=6..25, y=19..28)
    c.rect(6, 24, 25, 28, pv[2])
    c.hline(6, 25, 24, st[4])
    c.poly([(8, 19), (23, 19), (24, 23), (7, 23)], st[3])
    c.hline(8, 23, 19, st[5])
    # Jagged emerald moss tufts on pedestal corners
    draw_jagged_vine_clump(c, 7, 26, 3, 2, hang_len=0, seed=3)
    draw_jagged_vine_clump(c, 24, 25, 3, 2, hang_len=0, seed=8)

    # Gleaming Solid-Gold Sun-Monkey Treasure Idol crouching atop pedestal! (x=9..23, y=3..19)
    # Golden curled monkey tail sweeping out to the right (x=20..25, y=12..18)
    c.line(19, 18, 24, 15, rt[4])
    c.vline(24, 12, 15, og[4])
    c.px(23, 12, yl[5])

    # Crouched golden monkey legs & torso (x=11..20, y=11..19)
    c.rect(11, 15, 20, 19, rt[4])
    c.rect(12, 11, 19, 16, og[4])
    c.rect(12, 11, 15, 16, yl[4])  # Sunlit left chest
    c.px(15, 14, rd[3])  # Crimson ruby navel/chest gem!

    # Raised golden monkey arms holding a radiant Golden Sun-Disc Crest overhead!
    c.line(11, 13, 10, 7, yl[4])
    c.line(20, 13, 21, 7, og[3])

    # Sculpted golden monkey head with round ears & wide grin (x=11..20, y=7..12)
    c.rect(10, 9, 11, 10, yl[4])   # Left monkey ear
    c.rect(20, 9, 21, 10, rt[4])   # Right monkey ear
    c.rect(12, 8, 19, 12, og[4])
    c.hline(13, 18, 11, yl[4])

    # Radiant Golden Sun-Halo / Disc held above head (cx=15.5, cy=5, r=3)
    c.ellipse(15.5, 5, 3.2, 2.6, og[4])
    c.ellipse(15.5, 5, 2.0, 1.6, yl[5])

    c.shadow_under(6, 25, 28, 29, R["kuro"][0])
    c.outline_silhouette(ink)

    # Post-outline brilliant solid-gold gleams & glowing ruby idol eyes!
    c.px(14, 9, rd[4])
    c.px(17, 9, rd[4])
    c.px(15, 4, R["white"][6])
    c.px(16, 5, yl[5])
    c.px(13, 12, R["white"][6])
    c.px(12, 16, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-tki-glp (3x3 = 48x48, Class B, decal=True)
# Flat carved mossy-stone ancient island sun-calendar circular floor relief slab.
# ---------------------------------------------------------------------------
def make_tki_glp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    pv = R["pavement"]
    cr = R["cream"]
    yl = R["yellow"]
    ms = R["moss"]
    fl = R["foliage"]
    ink = R["ink"][0]

    cx, cy = 23.5, 24.0
    rx, ry = 20.0, 17.5  # Foreshortened 3/4 circular stone floor medallion

    # Fill weathered stone calendar disk with chipped perimeter notches (decal=True)
    for y in range(4, 44):
        for x in range(2, 46):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            ang = math.atan2(dy, dx)
            chip = -0.08 if (1.1 < ang < 1.5 or -2.3 < ang < -1.9) else 0.02 * math.sin(ang * 12.0)
            d = math.hypot(dx, dy)
            if d > 1.0 + chip:
                continue
            # Outer stone rim bevel
            if d > 0.92 + chip:
                c.px(x, y, ink if dy > 0.1 else pv[1])
            elif d > 0.84:
                c.px(x, y, st[4] if (dx + dy < 0) else st[2])
            # Engraved outer calendar glyph ring (0.60 .. 0.84)
            elif abs(d - 0.82) < 0.04 or abs(d - 0.58) < 0.04:
                c.px(x, y, pv[0])
            elif 0.58 <= d <= 0.82:
                # 12 radial calendar segment grooves + relief glyph dots
                seg = int(((ang + math.pi) / (2.0 * math.pi)) * 12.0)
                seg_pos = (((ang + math.pi) / (2.0 * math.pi)) * 12.0) % 1.0
                if seg_pos < 0.10:
                    c.px(x, y, pv[1])
                elif 0.67 < d < 0.74 and 0.4 < seg_pos < 0.65:
                    c.px(x, y, yl[3] if seg % 2 == 0 else cr[4])
                else:
                    c.px(x, y, st[3] if (dx + dy < 0.1) else pv[2])
            # Middle 8-point Sun-Ray ring (0.34 .. 0.58)
            elif 0.34 < d < 0.58:
                ray_wave = abs(math.sin(ang * 4.0))
                in_ray = d < 0.36 + 0.20 * ray_wave
                if in_ray:
                    c.px(x, y, yl[3] if (dx + dy < 0) else st[4])
                else:
                    c.px(x, y, pv[1])
            # Central carved Sun-God Face medallion (d <= 0.34)
            else:
                if abs(d - 0.33) < 0.05:
                    c.px(x, y, pv[0])
                else:
                    c.px(x, y, cr[3] if (dx + dy < 0.1) else st[3])

    # Chiseled central Sun-God eyes, nose, and open ritual mouth (x=19..28, y=20..28)
    c.rect(20, 21, 21, 22, pv[0])
    c.rect(26, 21, 27, 22, pv[0])
    c.vline(23, 22, 24, st[5])
    c.vline(24, 22, 24, pv[1])
    c.rect(21, 26, 26, 27, pv[0])
    c.px(23, 27, yl[3])  # Carved sun-tongue glyph

    # Ancient diagonal fracture crack across floor slab
    c.line(12, 12, 20, 19, pv[0])
    c.line(28, 29, 36, 36, pv[0])

    # Irregular emerald moss & tiny creeping jungle weeds growing along slab cracks & perimeter!
    for mx, my in ((13, 13), (14, 14), (34, 35), (35, 36), (9, 28), (10, 29), (37, 15), (38, 16)):
        c.px(mx, my, fl[3])
        c.px(mx + 1, my, ms[4])
    draw_jagged_vine_clump(c, 11, 35, 3, 2, hang_len=0, seed=5)
    draw_jagged_vine_clump(c, 37, 13, 3, 2, hang_len=0, seed=10)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-tki-tot", 2, 4, "Class C", make_tki_tot),
    ("pi-w02-tki-st", 3, 4, "Class C", make_tki_st),
    ("pi-w02-tki-alt", 3, 2, "Class B", make_tki_alt),
    ("pi-w02-tki-brz", 2, 2, "Class B", make_tki_brz),
    ("pi-w02-tki-arc", 4, 4, "Class C", make_tki_arc),
    ("pi-w02-tki-drm", 2, 2, "Class B", make_tki_drm),
    ("pi-w02-tki-msk", 2, 2, "Class B (hang)", make_tki_msk),
    ("pi-w02-tki-plt", 2, 3, "Class B", make_tki_plt),
    ("pi-w02-tki-idl", 2, 2, "Class B", make_tki_idl),
    ("pi-w02-tki-glp", 3, 3, "Class B (decal)", make_tki_glp),
]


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
    cols, rows = 5, 2
    cell_w, cell_h = 360, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Tropical Lagoon, Wreck & Jungle - Batch pi02_b05 Tiki Totems, Temple Ruins & Idols (4x QA | pirate-isles.json)",
        fill=(235, 244, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 48, 255),
            outline=(64, 92, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 304
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 66, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 96, 114, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 96, 114, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 134, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 46, 58, 255), outline=(104, 144, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 245, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 192, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
