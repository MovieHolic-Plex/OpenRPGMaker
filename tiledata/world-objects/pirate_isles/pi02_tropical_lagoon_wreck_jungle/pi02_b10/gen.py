#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b10.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b10
Title: 항해 천문대·지도제작실·등대 내부 기구 (10)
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
# 1. pi-w02-nav-tel (2x3 = 32x48, Class B)
# Gleaming long brass maritime observatory telescope mounted on a geared mahogany tripod.
# ---------------------------------------------------------------------------
def make_nav_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]

    # Three splayed mahogany tripod legs + brass spreader tray & ferrules (y=22..43)
    # Rear center leg
    c.line(15, 22, 16, 41, dw[3])
    c.line(16, 22, 17, 41, dw[2])
    c.px(16, 42, og[3])
    # Left front leg
    c.line(14, 22, 6, 43, cd[4])
    c.line(15, 22, 7, 43, wd[3])
    c.rect(6, 42, 7, 43, og[4])
    # Right front leg
    c.line(16, 22, 24, 43, wd[3])
    c.line(17, 22, 25, 43, dw[2])
    c.rect(24, 42, 25, 43, og[3])
    # Brass tripod spreader & accessory tray (y=32)
    c.hline(10, 21, 32, og[3])
    c.rect(14, 31, 17, 32, yl[4])

    # Geared brass equatorial yoke & altitude quadrant arc (x=12..19, y=14..22)
    c.rect(14, 19, 17, 22, og[3])
    c.ellipse_ring(15.5, 16.5, 3.5, 3.0, yl[3], 28)
    c.vline(15, 14, 20, og[4])
    c.px(12, 18, og[4])  # brass slow-motion adjustment knob

    # Long stepped gleaming brass refractor telescope tube angled up-right (x=4..27, y=5..21)
    c.poly([(6, 17), (25, 5), (27, 9), (8, 20)], og[3])
    c.line(6, 17, 25, 5, rt[6])   # sunlit upper brass edge
    c.line(7, 18, 25, 6, og[4])   # mid polished brass highlight
    c.line(8, 20, 27, 9, og[2])   # shaded lower brass belly
    # Brass tube draw-collars & flared dew-shield objective hood
    c.line(13, 13, 15, 16, yl[5])
    c.line(19, 9, 21, 12, yl[5])
    # Crystal objective lens at upper-right mouth (x=25..27, y=6..9)
    c.line(25, 6, 27, 8, gl[5])
    c.px(26, 7, gl[6])
    # Brass eyepiece & drawtube at lower-left (x=4..7, y=18..21)
    c.line(4, 19, 6, 18, yl[4])
    c.line(4, 20, 7, 19, og[3])

    # Parallel miniature brass finder-scope mounted atop main barrel (x=11..18, y=8..13)
    c.line(11, 12, 17, 8, yl[4])
    c.px(13, 12, og[2])
    c.px(16, 10, og[2])

    c.shadow_under(5, 9, 43, 44, R["kuro"][1])
    c.shadow_under(23, 26, 43, 44, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline polished brass & crystal lens specular glints!
    c.px_if_opaque(26, 6, wh[6])
    c.px_if_opaque(22, 7, wh[6])
    c.px_if_opaque(16, 11, rt[6])
    c.px_if_opaque(15, 16, rt[6])
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-nav-orr (2x2 = 32x32, Class B)
# Intricate brass clockwork planetary orrery on circular walnut table showing golden sun and orbiting spheres.
# ---------------------------------------------------------------------------
def make_nav_orr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    bl = R["blue"]
    wh = R["white"]

    # Turned walnut central pedestal & tripod claw feet (x=9..22, y=20..28)
    c.rect(14, 21, 17, 26, dw[3])
    c.vline(14, 21, 26, wd[4])
    c.poly([(14, 25), (9, 28), (12, 28), (15, 26)], wd[3])
    c.poly([(17, 25), (22, 28), (19, 28), (16, 26)], dw[2])
    c.rect(14, 26, 17, 28, wd[2])

    # Circular 3/4 walnut orrery table top & engraved brass zodiac rim (cx=15.5, cy=17)
    c.ellipse(15.5, 18, 10.5, 4.5, dw[2])
    c.ellipse(15.5, 17, 10.5, 4.5, og[3])
    c.ellipse(15.5, 17, 9.2, 3.6, wd[3])
    c.ellipse(15.0, 16.8, 7.5, 2.8, dw[3])

    # Concentric brass orbital track rings & clockwork central gear stack
    c.ellipse_ring(15.5, 16.5, 8.2, 3.0, yl[4], 48)
    c.ellipse_ring(15.5, 16.0, 5.2, 1.9, yl[3], 36)
    c.ellipse(15.5, 16.5, 2.8, 1.2, og[4])
    c.vline(15, 10, 16, og[4])
    c.vline(16, 10, 16, og[2])

    # Sweeping brass planet support arms
    c.line(15, 15, 8, 12, yl[4])
    c.line(16, 15, 24, 10, yl[3])
    c.line(16, 16, 22, 16, og[4])
    c.line(15, 14, 10, 7, yl[3])

    # Central blazing golden Sun sphere (cx=15.5, cy=8.5)
    c.ellipse(15.5, 8.5, 2.8, 2.8, og[4])
    c.ellipse(15.0, 8.0, 1.8, 1.8, rt[6])

    # Orbiting miniature planets: turquoise Earth+Moon, crimson Mars, amber Jupiter, blue Neptune
    c.ellipse(7.5, 11.5, 1.6, 1.6, tl[4])   # Earth
    c.px(5, 10, wh[5])                      # Tiny silver Moon
    c.rect(23, 9, 24, 10, rd[4])            # Mars
    c.ellipse(22, 15.5, 1.8, 1.6, og[4])    # Jupiter
    c.hline(21, 23, 15, cd[5])
    c.rect(9, 6, 10, 7, bl[4])              # Neptune

    c.shadow_under(9, 22, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline golden Sun core & planet specular gleams!
    c.px_if_opaque(15, 8, wh[6])
    c.px_if_opaque(16, 8, rt[6])
    c.px_if_opaque(7, 11, tl[5])
    c.px_if_opaque(22, 15, rt[6])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-nav-dsk (3x2 = 48x32, Class B)
# Slanted wooden cartographer drafting desk covered in inked island charts, brass compass, and rulers.
# ---------------------------------------------------------------------------
def make_nav_dsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    fl = R["foliage"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    nv = R["navy"]
    wh = R["white"]

    # Desk legs & lower chart-storage stretcher shelf (x=5..42, y=18..28)
    for lx in (6, 39):
        c.rect(lx, 18, lx + 2, 28, wd[3])
        c.vline(lx, 18, 28, cd[4])
    c.rect(9, 24, 38, 25, dw[2])
    # Rolled parchment map tubes resting on lower shelf
    for mx in (12, 18, 24):
        c.rect(mx, 22, mx + 4, 23, cr[4])
        c.px(mx, 22, cr[5])

    # Front twin mahogany drawers with brass pulls (x=6..41, y=17..21)
    c.rect(6, 17, 41, 21, wd[3])
    c.frame(7, 18, 22, 20, dw[2])
    c.frame(25, 18, 40, 20, dw[2])
    c.hline(13, 16, 19, og[4])
    c.hline(31, 34, 19, og[4])

    # Slanted 3/4 mahogany cartographer drafting tabletop (x=4..43, y=6..16)
    c.poly([(7, 6), (40, 6), (43, 16), (4, 16)], wd[4])
    c.hline(7, 40, 6, cd[5])
    c.hline(4, 43, 16, cd[5])

    # Unrolled cream parchment Caribbean island sea chart pinned on desk (x=11..34, y=8..15)
    c.poly([(12, 8), (33, 8), (34, 15), (10, 15)], cr[5])
    c.hline(12, 33, 8, cr[6])
    # Inked emerald islands, turquoise coastline & red X treasure mark on chart
    c.rect(15, 10, 18, 12, fl[4])
    c.px(19, 11, tl[4])
    c.rect(23, 11, 25, 13, fl[3])
    c.line(13, 13, 27, 9, cr[3])  # rhumb navigation line
    c.px(24, 12, rd[3])
    # Rolled scroll edge overhanging left of chart
    c.line(10, 8, 8, 14, cr[4])
    c.px(9, 11, rd[3])

    # Brass divider compass & straightedge ruler on right of chart
    c.line(29, 9, 27, 13, og[4])
    c.line(29, 9, 31, 13, og[3])
    c.px(29, 9, yl[5])
    c.hline(13, 22, 14, yl[4])

    # Dark glass inkwell & white feather quill at upper-right corner of desk (x=36..41, y=4..12)
    c.rect(36, 10, 38, 12, nv[1])
    c.hline(36, 38, 10, og[4])
    c.line(37, 10, 41, 4, wh[5])
    c.line(38, 9, 41, 5, cr[5])

    c.shadow_under(5, 42, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline brass compass & feather quill highlight
    c.px_if_opaque(29, 9, wh[6])
    c.px_if_opaque(40, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-nav-rck (2x3 = 32x48, Class B)
# Cubby-grid oak maritime chart cabinet stuffed with rolled parchment sea maps and wax-sealed tubes.
# ---------------------------------------------------------------------------
def make_nav_rck() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    rd = R["red"]
    og = R["orange"]
    ch = R["cha"]

    # 3/4 Cabinet top plane & cornice (x=5..26, y=7..11) + small brass globe & map tube on top
    c.poly([(5, 10), (23, 10), (26, 7), (8, 7)], cd[4])
    c.hline(5, 23, 10, cd[5])
    # Small brass-mounted turquoise globe on top-left (x=9..13, y=3..8)
    c.ellipse(11, 5.5, 2.2, 2.2, tl[3])
    c.px(10, 5, fl_col := R["foliage"][4])
    c.vline(11, 7, 9, og[4])
    c.hline(10, 12, 9, og[3])
    # Leather scroll case lying on top-right (x=16..23, y=6..8)
    c.poly([(16, 8), (22, 8), (23, 6), (17, 6)], ch[4])
    c.px(16, 7, og[4])

    # Main 3/4 oak cabinet body (front x=5..23, y=11..43; right side x=23..26, y=7..40)
    c.rect(5, 11, 23, 43, wd[3])
    c.poly([(23, 10), (26, 7), (26, 40), (23, 43)], dw[2])
    c.vline(5, 11, 43, cd[4])

    # 3x4 Pigeonhole cubby grid (x=7..21, y=12..34) stuffed with rolled sea charts & sealed tubes
    col_xs = [7, 12, 17]
    row_ys = [12, 18, 24, 30]
    tube_styles = [
        (cr[5], rd[3]), (tl[3], og[4]), (cr[4], cr[6]),
        (ch[5], og[4]), (cr[5], rd[4]), (cr[4], tl[4]),
        (cr[6], rd[3]), (tl[4], cr[5]), (ch[4], og[4]),
        (cr[5], cr[3]), (cr[4], rd[3]), (cr[5], fl_col),
    ]
    idx_s = 0
    for ry in row_ys:
        for cx0 in col_xs:
            c.rect(cx0, ry, cx0 + 3, ry + 4, dw[0])
            c_scroll, c_seal = tube_styles[idx_s]
            idx_s += 1
            # Rolled scroll end protruding toward viewer
            c.rect(cx0, ry + 1, cx0 + 2, ry + 3, c_scroll)
            c.px(cx0 + 1, ry + 2, dw[2])  # spiral scroll center
            c.px(cx0 + 2, ry + 3, c_seal)  # crimson wax seal or brass cap

    # Lower twin-panel chart base cupboard (x=7..21, y=36..42)
    c.rect(7, 36, 13, 42, wd[2])
    c.frame(7, 36, 13, 42, cd[4])
    c.rect(15, 36, 21, 42, wd[2])
    c.frame(15, 36, 21, 42, cd[4])
    c.px(12, 39, og[4])
    c.px(16, 39, og[4])

    c.shadow_under(5, 26, 43, 44, R["kuro"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-nav-frn (3x3 = 48x48, Class B)
# Grand multi-ringed brass-and-crystal lighthouse Fresnel lens beacon blazing brilliant golden light.
# ---------------------------------------------------------------------------
def make_nav_frn() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    gl = R["glass"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Heavy cast-iron & geared clockwork rotation pedestal (x=10..37, y=33..43)
    c.poly([(12, 35), (35, 35), (37, 39), (37, 43), (10, 43), (10, 39)], kr[2])
    c.rect(12, 36, 35, 42, st[2])
    c.vline(12, 36, 42, st[4])
    for rx_bolt in (15, 23, 32):
        c.rect(rx_bolt, 38, rx_bolt + 1, 40, kr[1])
    # Exposed toothed brass rotation gear ring & roller wheels (y=33..35)
    c.rect(11, 33, 36, 35, og[3])
    for gx in range(12, 36, 2):
        c.px(gx, 34, yl[5])

    # Barrel-shaped Fresnel crystal & brass-ribbed lantern drum (x=11..36, y=8..32)
    c.ellipse(23.5, 20.5, 13.0, 12.5, gl[4])
    c.ellipse(23.5, 20.5, 11.2, 11.0, cw[4])
    # Stepped horizontal catadioptric crystal prism rings (upper & lower tiers)
    for py in (10, 13, 28, 31):
        c.hline(14, 33, py, gl[5])
        c.hline(15, 32, py + 1, gl[3])

    # Concentric central bullseye Fresnel lens rings blazing golden light (cx=23.5, cy=20.5)
    c.ellipse(23.5, 20.5, 8.8, 8.2, yl[4])
    c.ellipse(23.5, 20.5, 6.8, 6.4, og[4])
    c.ellipse(23.5, 20.5, 4.8, 4.5, og[5])
    c.ellipse(23.5, 20.5, 2.8, 2.6, rt[6])

    # Curved brass structural meridian ribs framing the crystal panels
    for bx_off in (-11, -6, 6, 11):
        for y in range(9, 33):
            curve = int(round(bx_off * math.sin(math.pi * (y - 6) / 30.0)))
            c.px(24 + curve, y, og[4] if bx_off < 0 else og[2])
    c.hline(12, 35, 8, og[4])
    c.hline(12, 35, 32, og[3])

    # Vented brass dome cupola & lightning-ball finial atop lens (x=15..32, y=3..8)
    c.poly([(15, 8), (20, 5), (27, 5), (32, 8)], og[3])
    c.poly([(15, 8), (20, 5), (23, 5), (21, 8)], rt[5])
    c.rect(22, 3, 25, 4, yl[5])

    c.shadow_under(10, 37, 43, 44, kr[0])
    c.outline_silhouette(ink)

    # Post-outline blinding Fresnel lighthouse beacon core & prism refractions!
    c.ellipse(23.5, 20.5, 2.0, 2.0, wh[6])
    c.hline(18, 29, 20, wh[6])
    c.vline(23, 15, 26, wh[6])
    c.ellipse_ring(23.5, 20.5, 5.8, 5.4, rt[6], 36)
    for gx, gy in ((16, 11), (18, 10), (30, 11), (16, 29), (30, 29), (23, 3)):
        c.px_if_opaque(gx, gy, wh[6] if gx < 25 else gl[6])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-nav-clk (2x2 = 32x32, Class B, hang=true)
# Wall-mounted ornate brass nautical tide-and-moon-phase clock with turquoise ocean dial.
# ---------------------------------------------------------------------------
def make_nav_clk() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (wall-mounted hang=true: NO ground drop shadow)
    ink = R["ink"][0]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]
    nv = R["navy"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]

    # Four brass bulkhead mounting lugs & top nautical suspension ring
    for lx, ly in ((6, 7), (24, 7), (6, 24), (24, 24)):
        c.rect(lx, ly, lx + 1, ly + 1, og[3])
    c.frame(14, 3, 17, 5, yl[4])

    # Heavy riveted circular brass porthole bezel (cx=15.5, cy=16, r=10.5)
    c.ellipse(15.5, 16, 10.5, 10.5, og[2])
    c.ellipse(15.0, 15.5, 9.8, 9.8, og[4])
    c.ellipse(15.5, 16, 8.8, 8.8, yl[4])

    # Clock inner dial: ivory chapter ring (r=7.6)
    c.ellipse(15.5, 16, 7.6, 7.6, cr[5])

    # Upper crescent moon-phase aperture in deep midnight navy (x=11..20, y=10..15)
    c.ellipse(15.5, 13.5, 4.5, 3.0, nv[0])
    c.px(14, 12, rt[6])  # golden waxing moon
    c.px(13, 13, rt[6])
    c.px(14, 14, rt[6])
    c.px(18, 12, yl[5])  # tiny star

    # Lower turquoise ocean tide-level sector (x=11..20, y=16..21)
    c.poly([(11, 17), (20, 17), (19, 21), (12, 21)], tl[3])
    c.hline(12, 19, 18, tl[4])
    c.hline(13, 18, 19, gl[5])

    # Cardinal numeral ticks, dark clock hands & red high-tide hand
    for tx, ty in ((15, 9), (15, 22), (9, 16), (22, 16)):
        c.px(tx, ty, ink)
    c.line(15, 16, 12, 12, ink)   # hour hand
    c.line(15, 16, 20, 15, ink)   # minute hand
    c.line(16, 16, 17, 21, rd[3]) # crimson tide indicator needle

    c.outline_silhouette(ink)

    # Post-outline polished brass bezel & crystal glass glints
    c.px_if_opaque(15, 16, rt[6])
    c.px_if_opaque(10, 9, wh[6])
    c.px_if_opaque(11, 8, rt[6])
    c.px_if_opaque(14, 13, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-nav-bar (2x2 = 32x32, Class B, hang=true)
# Polished mahogany wall panel holding a brass marine barometer, thermometer, and wind dial.
# ---------------------------------------------------------------------------
def make_nav_bar() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (wall-mounted hang=true: NO ground drop shadow)
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    cr = R["cream"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]

    # Shaped beveled mahogany wall plaque (x=5..26, y=4..27)
    c.poly([(7, 4), (24, 4), (26, 6), (26, 25), (24, 27), (7, 27), (5, 25), (5, 6)], dw[2])
    c.rect(6, 5, 25, 26, wd[3])
    c.hline(7, 24, 5, cd[5])
    c.vline(6, 6, 25, cd[4])
    # Four brass corner mounting screws
    for sx, sy in ((7, 6), (24, 6), (7, 25), (24, 25)):
        c.px(sx, sy, og[4])

    # Left vertical brass scale plate + mercury glass tube & crimson spirit bulb (x=8..12, y=7..24)
    c.rect(8, 7, 12, 24, yl[3])
    c.vline(8, 7, 24, yl[4])
    c.vline(10, 8, 21, gl[4])
    c.vline(10, 13, 21, rd[3])  # red column
    c.rect(9, 22, 11, 23, rd[4])  # thermometer bulb
    for ty in range(9, 21, 3):
        c.px(11, ty, dw[2])

    # Upper-right circular brass aneroid storm barometer dial (cx=19.5, cy=11.5, r=4.2)
    c.ellipse(19.5, 11.5, 4.3, 4.3, og[4])
    c.ellipse(19.5, 11.5, 3.1, 3.1, cr[5])
    c.line(19, 12, 21, 10, ink)
    c.px(18, 10, rd[3])

    # Lower-right brass wind-rose compass dial (cx=19.5, cy=21.0, r=3.5)
    c.ellipse(19.5, 21.0, 3.6, 3.6, yl[4])
    c.ellipse(19.5, 21.0, 2.5, 2.5, tl[2])
    c.hline(18, 21, 21, tl[5])
    c.vline(19, 19, 23, tl[5])

    c.outline_silhouette(ink)

    # Post-outline glass mercury tube & brass dial specular glints
    c.px_if_opaque(10, 9, wh[6])
    c.px_if_opaque(10, 10, gl[6])
    c.px_if_opaque(17, 9, rt[6])
    c.px_if_opaque(19, 21, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-nav-mdl (3x2 = 48x32, Class B)
# Glass-and-mahogany display case showcasing a finely rigged miniature three-masted galleon model.
# ---------------------------------------------------------------------------
def make_nav_mdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    gl = R["glass"]
    nv = R["navy"]
    cr = R["cream"]
    rd = R["red"]
    wh = R["white"]

    # 3/4 Carved mahogany display plinth & brass nameplate (x=4..43, y=21..28)
    c.poly([(7, 21), (40, 21), (43, 24), (4, 24)], wd[4])
    c.rect(4, 24, 43, 27, dw[3])
    c.hline(4, 43, 24, cd[5])
    c.rect(5, 27, 8, 28, dw[2])
    c.rect(39, 27, 42, 28, dw[2])
    c.rect(20, 25, 27, 26, og[4])  # brass ship nameplate

    # 3/4 Glass vitrine backdrop & brass corner framework (x=5..42, y=4..23)
    c.poly([(8, 4), (39, 4), (42, 7), (5, 7)], gl[3])
    c.rect(5, 7, 42, 23, nv[0])
    c.rect(6, 8, 41, 22, gl[1])

    # Miniature 3-masted rigged pirate galleon model inside vitrine (x=9..38, y=8..21)
    # Brass cradle pedestals
    c.vline(19, 20, 22, og[4])
    c.vline(29, 20, 22, og[4])
    # Curved wooden galleon hull, high stern castle & bowsprit spar
    c.poly([(13, 17), (34, 17), (36, 15), (35, 20), (16, 20)], wd[4])
    c.hline(15, 34, 18, og[4])  # golden gunport strake
    c.line(9, 15, 14, 17, cd[5])  # bowsprit
    # Three rigged masts with billowed cream square sails & tiny crimson masthead pennants
    for mx, top_y in ((18, 10), (24, 8), (31, 10)):
        c.vline(mx, top_y, 17, wd[3])
        c.rect(mx - 2, top_y + 2, mx + 1, top_y + 5, cr[5])
        c.vline(mx - 2, top_y + 2, top_y + 5, cr[6])
        c.px(mx + 1, top_y, rd[4])  # red pennant
    # Fine rigging stay lines
    c.line(10, 15, 18, 10, gl[4])
    c.line(24, 8, 35, 15, gl[4])

    # Slender brass vitrine frame bars (front & 3/4 top edges)
    c.hline(8, 39, 4, yl[4])
    c.line(5, 7, 8, 4, yl[4])
    c.line(42, 7, 39, 4, og[3])
    c.frame(5, 7, 42, 23, og[3])
    c.hline(5, 42, 7, yl[5])

    c.shadow_under(5, 42, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline crisp diagonal glass vitrine reflections & brass corner gleams!
    c.line(8, 12, 12, 8, gl[6])
    c.line(35, 20, 39, 16, gl[5])
    c.px_if_opaque(10, 10, wh[6])
    c.px_if_opaque(6, 7, rt[6])
    c.px_if_opaque(21, 25, rt[6])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-nav-ast (2x2 = 32x32, Class B)
# Engraved gleaming brass mariner astrolabe and armillary rings mounted on a wooden plinth.
# ---------------------------------------------------------------------------
def make_nav_ast() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    tl = R["teal"]
    wh = R["white"]

    # Stepped 3/4 walnut observatory plinth (x=7..24, y=23..28)
    c.poly([(9, 23), (22, 23), (24, 25), (7, 25)], cd[4])
    c.rect(7, 25, 24, 28, dw[3])
    c.hline(7, 24, 25, wd[4])
    c.rect(11, 26, 20, 27, og[3])  # engraved brass plaque

    # Turned brass pedestal stem & cradle arc (x=13..18, y=19..24)
    c.rect(14, 20, 17, 23, og[3])
    c.vline(15, 20, 23, yl[5])

    # Interlocking brass armillary & mariner's astrolabe rings (cx=15.5, cy=12, r=7.5)
    # Top suspension thumb-ring
    c.frame(14, 3, 17, 4, yl[4])
    # Outer engraved brass meridian circle
    c.ellipse_ring(15.5, 12.0, 7.5, 7.5, og[3], 64)
    c.ellipse_ring(15.5, 12.0, 6.6, 6.6, yl[4], 56)
    # Horizontal 3/4 equatorial brass band & diagonal ecliptic ring
    c.ellipse_ring(15.5, 12.0, 6.8, 2.4, rt[5], 40)
    c.line(10, 16, 21, 8, yl[5])
    c.line(10, 17, 21, 9, og[3])
    # Vertical polar axis spindle & central turquoise celestial Earth sphere
    c.vline(15, 5, 19, og[4])
    c.ellipse(15.5, 12.0, 2.0, 2.0, tl[4])

    c.shadow_under(7, 24, 28, 29, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline polished brass & turquoise celestial core glints!
    c.px_if_opaque(15, 11, wh[6])
    c.px_if_opaque(16, 12, tl[5])
    c.px_if_opaque(11, 7, wh[6])
    c.px_if_opaque(12, 6, rt[6])
    c.px_if_opaque(20, 9, rt[6])
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-nav-bks (3x3 = 48x48, Class B)
# Tall dark-oak maritime library bookcase packed with leather-bound pilot logs, atlases, and brass lanterns.
# ---------------------------------------------------------------------------
def make_nav_bks() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    nv = R["navy"]
    tl = R["teal"]
    fl = R["foliage"]
    ch = R["cha"]
    cr = R["cream"]
    og = R["orange"]
    rt = R["rooftile"]
    yl = R["yellow"]
    wh = R["white"]

    # 3/4 Oak bookcase top plane & moulded cornice (x=5..42, y=6..11)
    c.poly([(5, 9), (39, 9), (42, 6), (8, 6)], wd[4])
    c.hline(5, 39, 9, cd[5])
    c.rect(5, 10, 39, 11, dw[3])
    # Curios atop bookcase: bleached nautilus/sea-skull shell on left + rolled chart + glowing brass lantern on right
    c.ellipse(12, 6.5, 2.8, 2.2, cr[5])
    c.px(12, 7, cd[3])
    c.rect(19, 6, 26, 8, cr[4])
    c.px(22, 7, rd[3])
    # Small brass navigator's lantern on right top (x=32..36, y=3..8)
    c.rect(32, 3, 36, 4, og[3])
    c.rect(32, 5, 36, 7, og[4])
    c.hline(32, 36, 8, dw[2])

    # Main 3/4 dark-oak bookcase body (front x=5..39, y=11..43; right side x=39..42, y=6..40)
    c.rect(5, 11, 39, 43, dw[3])
    c.poly([(39, 9), (42, 6), (42, 40), (39, 43)], dw[2])
    c.vline(5, 11, 43, wd[4])

    # Three recessed library shelf bays (left bay x=7..21, right bay x=23..37)
    shelf_rows = [(12, 18), (20, 26), (28, 34)]
    book_palettes = [
        [rd[3], nv[3], ch[4], tl[3], rd[2], cr[4], fl[3]],
        [nv[2], ch[5], rd[3], fl[2], tl[4], ch[3], nv[4]],
        [ch[4], tl[2], cr[4], rd[3], nv[3], ch[5], rd[4]],
    ]
    for r_idx, (sy0, sy1) in enumerate(shelf_rows):
        c.rect(7, sy0, 21, sy1, dw[0])
        c.rect(23, sy0, 37, sy1, dw[0])
        c.hline(7, 37, sy1 + 1, wd[4])  # oak shelf plank lip

        # Left bay books
        pal = book_palettes[r_idx]
        bx = 7
        b_idx = 0
        while bx <= 19:
            bw = 2 if (b_idx % 3 != 1) else 3
            bh = 5 if (b_idx % 2 == 0) else 6
            top = sy1 - bh + 1
            bcol = pal[b_idx % len(pal)]
            c.rect(bx, top, min(21, bx + bw - 1), sy1, bcol)
            c.hline(bx, min(21, bx + bw - 1), top + 1, yl[4])  # gilt spine band
            bx += bw
            b_idx += 1

        # Right bay books + nautical brass instrument nook on middle shelf
        if r_idx == 1:
            # Brass ship sextant & sea-monster jar in middle-right nook (x=24..29)
            c.poly([(24, 25), (27, 21), (29, 25)], og[4])
            c.px(27, 21, yl[5])
            bx = 31
        else:
            bx = 23
        while bx <= 35:
            bw = 2
            bh = 6 if (bx % 4 == 1) else 5
            top = sy1 - bh + 1
            bcol = pal[(b_idx + 2) % len(pal)]
            c.rect(bx, top, min(37, bx + bw - 1), sy1, bcol)
            c.px(bx, top + 2, og[4])
            bx += bw
            b_idx += 1

    # Lower wainscot base drawers & bracket feet (y=36..43)
    c.rect(7, 37, 21, 41, wd[2])
    c.frame(7, 37, 21, 41, wd[3])
    c.rect(23, 37, 37, 41, wd[2])
    c.frame(23, 37, 37, 41, wd[3])
    c.px(14, 39, og[4])
    c.px(30, 39, og[4])

    c.shadow_under(5, 42, 43, 44, R["kuro"][1])
    c.outline_silhouette(ink)

    # Post-outline warm glowing navigator's lantern flame & gilt glints!
    c.rect(33, 5, 35, 6, rt[6])
    c.px(34, 5, wh[6])
    c.px_if_opaque(27, 22, rt[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-nav-tel", 2, 3, "Class B", make_nav_tel),
    ("pi-w02-nav-orr", 2, 2, "Class B", make_nav_orr),
    ("pi-w02-nav-dsk", 3, 2, "Class B", make_nav_dsk),
    ("pi-w02-nav-rck", 2, 3, "Class B", make_nav_rck),
    ("pi-w02-nav-frn", 3, 3, "Class B", make_nav_frn),
    ("pi-w02-nav-clk", 2, 2, "Class B (hang)", make_nav_clk),
    ("pi-w02-nav-bar", 2, 2, "Class B (hang)", make_nav_bar),
    ("pi-w02-nav-mdl", 3, 2, "Class B", make_nav_mdl),
    ("pi-w02-nav-ast", 2, 2, "Class B", make_nav_ast),
    ("pi-w02-nav-bks", 3, 3, "Class B", make_nav_bks),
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
    cell_w, cell_h = 336, 440
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Pirate Isles Lagoon/Wreck/Jungle - Batch pi02_b10 Observatory, Cartography & Fresnel (4x QA | pirate-isles.json)",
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
        stage_zone_h = 324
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

    verify_against_catalog("pi02_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
