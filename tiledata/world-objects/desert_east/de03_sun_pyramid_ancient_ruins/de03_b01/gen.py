#!/usr/bin/env python3
"""1-Pass pixel-art generator for DE03 batch de03_b01.

Slug: de03_sun_pyramid_ancient_ruins / Batch: de03_b01
Title: 상형문자 사암 오벨리스크·스핑크스·아누비스·태양신 석상 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        """1px outer contour on transparent neighbors within bounding box."""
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


def draw_sandstone_plinth(
    c: Canvas, x0: int, y0: int, x1: int, y1: int, top_h: int = 5
) -> None:
    """True 3/4 stepped sandstone pedestal block with sunlit top plane and front ashlar face."""
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    # Top plane (y0 .. y0 + top_h - 1)
    c.rect(x0, y0, x1, y0 + top_h - 1, cr[4])
    c.hline(x0, x1 - 1, y0, cr[5])
    c.vline(x0, y0, y0 + top_h - 1, cr[5])
    c.hline(x0, x1, y0 + top_h - 1, cr[6])  # crisp 1px front lip
    # Eave/cornice 1px shadow + front vertical elevation
    fy0 = y0 + top_h
    if fy0 <= y1:
        c.hline(x0, x1, fy0, cd[2])
    if fy0 + 1 <= y1:
        for y in range(fy0 + 1, y1 + 1):
            for x in range(x0, x1 + 1):
                if x <= x0 + 1:
                    col = cr[4]
                elif x >= x1 - 1:
                    col = cd[2]
                else:
                    col = cr[3] if y < y1 - 1 else cd[3]
                c.px(x, y, col)
        # Mortar joint ticks
        mid_y = (fy0 + 1 + y1) // 2
        if fy0 + 2 <= mid_y <= y1 - 1:
            c.hline(x0 + 1, x1 - 1, mid_y, cd[2])
            for jx in range(x0 + 6, x1 - 3, 8):
                c.vline(jx, fy0 + 1, mid_y, cd[2])
                if jx + 4 < x1 - 1:
                    c.vline(jx + 4, mid_y, y1, cd[2])
        c.hline(x0, x1, y1, ch[2])


# ---------------------------------------------------------------------------
# 1. de-w03-egy-obe (2x5 = 32x80, Class A)
# Tall tapering warm-sandstone ancient obelisk carved with hieroglyphs and gleaming gold apex.
# ---------------------------------------------------------------------------
def make_egy_obe() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    ink = R["ink"]

    # Lower wider plinth (x=4..27, y=64..75, 5px top plane)
    draw_sandstone_plinth(c, 4, 64, 27, 75, top_h=5)
    # Upper stepped collar plinth (x=7..24, y=56..66, 4px top plane)
    draw_sandstone_plinth(c, 7, 56, 24, 66, top_h=4)

    # Tall monolithic sandstone obelisk shaft (y=16..58) gently tapering from x=9..22 to x=10..21
    for y in range(16, 59):
        inward = 1 if y < 34 else 0
        lx = 9 + inward
        rx = 22 - inward
        for x in range(lx, rx + 1):
            if x == lx:
                col = cr[5]
            elif x == lx + 1:
                col = cr[4]
            elif x >= rx - 1:
                col = cd[3] if x == rx - 1 else cd[2]
            else:
                col = cr[3] if ((y // 9) % 2 == 0) else cd[5]
            c.px(x, y, col)
        # Subtle stone course seams & weathered chips
        if y in (26, 38, 49):
            c.hline(lx + 1, rx - 1, y, cd[3])
            c.hline(lx + 1, rx - 2, y + 1, cr[4])

    # Molded golden-and-turquoise collar band below pyramidion (y=15..17)
    c.rect(10, 15, 21, 17, yl[2])
    c.hline(10, 20, 15, yl[4])
    c.hline(11, 20, 16, tl[3])

    # Gleaming gold pyramidion apex (y=3..14) with 2 facets (left sunlit, right shaded)
    for y in range(3, 15):
        t = (y - 3) / 11.0
        hw = int(round(0.6 + t * 5.4))
        lx = 15 - hw
        rx = 16 + hw
        for x in range(lx, rx + 1):
            if x <= 15:
                col = yl[5] if (x == lx or y < 7) else yl[4]
            elif x == 16:
                col = yl[3]
            else:
                col = og[3] if x < rx else yl[1]
            c.px(x, y, col)
    # Specular glint at pyramidion tip
    c.px(15, 3, cr[6])
    c.px(15, 4, yl[5])

    # Windblown sand drift at bottom-left & bottom-right corners of plinth
    c.poly([(3, 75), (9, 72), (12, 76), (3, 76)], cd[5])
    c.hline(4, 9, 74, cr[4])
    c.poly([(21, 76), (25, 73), (28, 75), (28, 76)], cd[4])

    # Dark warm sandstone/bronze silhouette outline
    c.outline_silhouette(ch[1], 2, 2, 29, 77)
    c.shadow_under(6, 28, 77, 78, ink[0])

    # Crisp glowing gold & turquoise hieroglyphs drawn AFTER outlining
    # Cartouche border frame on shaft
    c.frame(13, 20, 18, 53, cd[2])
    # Top solar disk + wings glyph (y=22..25)
    c.rect(15, 22, 16, 23, yl[5])
    c.px(14, 23, tl[4])
    c.px(17, 23, tl[4])
    # Ankh glyph (y=27..32)
    c.hline(15, 16, 27, yl[5])
    c.px(14, 28, yl[4])
    c.px(17, 28, yl[4])
    c.hline(14, 17, 29, yl[5])
    c.vline(15, 29, 32, yl[4])
    c.vline(16, 29, 32, og[4])
    # Eye of Horus / Turquoise wave glyphs (y=35..39)
    c.hline(14, 17, 35, tl[5])
    c.px(15, 36, yl[5])
    c.px(16, 37, tl[4])
    c.hline(14, 17, 39, bl[4])
    # Scarab / Gold seal glyphs (y=42..46)
    c.rect(15, 42, 16, 44, tl[4])
    c.px(14, 43, yl[5])
    c.px(17, 43, yl[5])
    c.hline(14, 17, 47, yl[4])
    # Lower reed & sun glyphs (y=49..51)
    c.vline(14, 49, 51, tl[5])
    c.vline(17, 49, 51, tl[4])
    c.rect(15, 50, 16, 51, yl[5])
    # Pedestal front cartouche highlight
    c.hline(12, 19, 71, yl[4])
    c.hline(14, 17, 72, tl[4])
    return c


# ---------------------------------------------------------------------------
# 2. de-w03-egy-sph (4x3 = 64x48, Class A)
# Weathered majestic sandstone sphinx statue wearing striped nemes headdress amid sand drifts.
# ---------------------------------------------------------------------------
def make_egy_sph() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    bl = R["blue"]
    tl = R["teal"]
    ink = R["ink"]

    # Sandstone temple plinth base (x=5..58, y=31..43) half-buried in golden sand drifts
    draw_sandstone_plinth(c, 5, 31, 58, 42, top_h=5)

    # Recumbent lion body stretching across plinth (x=9..43, y=17..35)
    # 3/4 broad flat sunlit lion back top plane (y=17..23)
    c.chamfer_rect(10, 17, 41, 24, 3, cr[4])
    c.chamfer_rect(11, 17, 39, 22, 2, cr[5])
    # Lion front/side flank elevation (y=24..34) with rib & haunch sculpting
    c.chamfer_rect(9, 23, 42, 34, 3, cd[5])
    c.rect(11, 25, 38, 33, cr[3])
    # Muscular rear haunch curve (left, x=9..21, y=22..34)
    c.ellipse(15.5, 27.5, 6.5, 6.0, cd[5])
    c.ellipse(15.0, 26.5, 5.2, 4.8, cr[4])
    c.hline(12, 18, 22, cr[5])
    # Curled stone lion tail wrapping up over rear haunch
    c.line(9, 32, 8, 26, cd[3])
    c.line(8, 26, 12, 23, cr[4])
    c.px(13, 23, cr[5])
    # Rib shadow grooves on flank
    for rx in (23, 26, 29):
        c.vline(rx, 25, 30, cd[3])
        c.vline(rx + 1, 25, 30, cr[4])

    # Two parallel outstretched lion forepaws extending rightward (3/4 depth offset!)
    # Rear (upper-right) forepaw (x=42..56, y=25..31)
    c.chamfer_rect(42, 25, 56, 31, 1, cd[4])
    c.rect(42, 25, 55, 28, cr[4])  # 4px top plane of rear paw
    c.hline(43, 54, 25, cr[5])
    for cx_claw in (53, 55):
        c.vline(cx_claw, 28, 31, cd[2])
    # Front (lower-right) forepaw (x=39..56, y=31..38)
    c.chamfer_rect(39, 31, 56, 38, 1, cd[3])
    c.rect(39, 31, 55, 34, cr[5])  # 4px sunlit top plane of front paw
    c.hline(40, 54, 34, cr[6])
    c.rect(40, 35, 55, 37, cr[3])
    for cx_claw in (51, 53, 55):
        c.vline(cx_claw, 35, 38, cd[2])

    # Broad lion chest & carved ceremonial pectoral apron between shoulders (x=34..47, y=19..33)
    c.chamfer_rect(34, 19, 47, 32, 2, cr[4])
    c.rect(37, 22, 46, 31, cd[4])
    # Striped turquoise/gold pectoral collar bands on chest
    c.hline(36, 46, 21, yl[4])
    c.hline(37, 46, 22, tl[3])
    c.hline(38, 46, 23, yl[3])

    # Colossal Pharaoh head in 3/4 front-right view wearing striped Nemes headdress (x=31..51, y=4..22)
    # Wide Nemes headdress wings & 5px rounded top crown (y=4..9)
    c.poly([(35, 4), (47, 4), (51, 11), (49, 21), (32, 21), (30, 11)], bl[2])
    # 3/4 sunlit top plane of Nemes crown (y=4..8)
    c.poly([(36, 4), (46, 4), (49, 8), (33, 8)], cr[5])
    # Alternating lapis-blue and weathered gold horizontal stripes across Nemes wings & lappets
    for ny in range(5, 21):
        stripe_col = yl[4] if (ny % 3 != 0) else bl[3]
        shade_col = yl[3] if (ny % 3 != 0) else bl[2]
        for nx in range(31, 51):
            if c.get_alpha(nx, ny) == 255:
                if ny <= 8 and 35 <= nx <= 47:
                    c.px(nx, ny, yl[5] if (ny % 2 == 0) else bl[4])
                else:
                    c.px(nx, ny, stripe_col if nx < 43 else shade_col)

    # Sculpted sandstone Pharaoh face (x=37..47, y=9..19) facing 3/4 right-front
    c.chamfer_rect(37, 9, 47, 19, 2, cr[4])
    c.rect(38, 10, 44, 18, cr[5])
    c.vline(46, 10, 18, cd[4])
    # Golden brow band across forehead
    c.hline(37, 47, 9, yl[4])
    # Eyes (kohl-lined Egyptian eyes)
    c.hline(39, 41, 12, ch[2])
    c.hline(44, 46, 12, ch[2])
    c.px(40, 12, cr[6])
    # Classic weathered/eroded sphinx nose bridge + serene lips
    c.rect(42, 13, 43, 15, cd[3])
    c.hline(40, 45, 17, cd[4])
    c.hline(41, 44, 16, cr[6])
    # Ceremonial plaited stone beard resting on chest (x=41..44, y=19..24)
    c.rect(41, 19, 44, 24, cd[3])
    for by in range(19, 25, 2):
        c.hline(41, 43, by, yl[3])

    # Weathered cracks on lion flank & plinth
    c.line(20, 19, 22, 24, cd[2])
    c.line(31, 26, 33, 31, cd[2])

    # Drifted golden desert sand dunes partially burying rear plinth, left flank & front base
    c.poly([(3, 43), (8, 34), (17, 32), (26, 38), (30, 44), (3, 44)], cd[5])
    c.poly([(4, 43), (9, 36), (16, 34), (23, 39), (25, 43)], cr[4])
    c.hline(8, 16, 35, cr[5])
    # Sand drift across front-right paw base
    c.poly([(36, 44), (44, 40), (55, 39), (60, 43), (60, 44)], cd[5])
    c.hline(44, 54, 41, cr[4])
    # Scatter sand grains/pebbles
    c.px(32, 43, sw[4])
    c.px(34, 42, cd[4])

    c.outline_silhouette(ch[1], 2, 2, 61, 45)
    c.shadow_under(6, 59, 45, 46, ink[0])

    # Golden Uraeus cobra on Nemes brow + glowing collar accents AFTER outlining
    c.vline(42, 6, 9, yl[5])
    c.px(41, 7, yl[4])
    c.px(43, 7, yl[4])
    c.px(42, 5, R["red"][4])
    c.hline(38, 45, 22, tl[4])
    return c


# ---------------------------------------------------------------------------
# 3. de-w03-egy-anu (3x4 = 48x64, Class A)
# Sleek dark-basalt and gold-collared ancient jackal guardian statue holding ankh staff.
# ---------------------------------------------------------------------------
def make_egy_anu() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kr = R["kuro"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    nv = R["navy"]
    rd = R["red"]
    ink = R["ink"]

    # Stepped sandstone & dark-basalt pedestal (x=7..40, y=48..60, 5px top plane)
    draw_sandstone_plinth(c, 7, 48, 40, 60, top_h=5)
    c.rect(10, 54, 37, 58, kr[2])
    c.frame(10, 54, 37, 58, yl[3])

    # Cubic dark-basalt throne seat behind Anubis (x=12..35, y=31..50)
    c.rect(12, 31, 35, 35, kr[4])  # 5px 3/4 throne seat/arm top plane
    c.hline(12, 34, 31, kr[5])
    c.rect(12, 36, 35, 49, kr[2])
    c.frame(13, 37, 34, 48, yl[2])
    # Turquoise & gold throne side emblem
    c.rect(14, 39, 16, 45, tl[3])
    c.rect(31, 39, 33, 45, tl[2])

    # Seated Anubis lower body: 6px horizontal 3/4 lap/thighs top plane (y=34..39)
    # Pleated golden-white royal shendyt kilt across lap
    c.chamfer_rect(15, 33, 32, 39, 1, cr[4])
    c.hline(16, 31, 34, cr[5])
    for kx in range(17, 31, 2):
        c.vline(kx, 34, 38, yl[4])
    # Golden belt & central ceremonial apron hanging between knees
    c.hline(16, 31, 33, yl[4])
    c.rect(22, 38, 25, 47, yl[3])
    c.vline(23, 38, 46, tl[4])
    c.vline(24, 38, 46, rd[3])

    # Sleek dark-basalt lower legs & jackal paws resting on plinth top (y=39..51)
    for lx0, lx1, lit in ((16, 20, True), (27, 31, False)):
        c.rect(lx0, 39, lx1, 49, kr[3] if lit else kr[2])
        c.vline(lx0 + 1, 39, 48, kr[5] if lit else kr[4])
        # Golden ankle cuffs
        c.hline(lx0, lx1, 47, yl[4])
        # Basalt feet on plinth top (3px top paw surface)
        c.rect(lx0 - 1, 48, lx1 + 1, 51, kr[4] if lit else kr[3])
        c.hline(lx0, lx1, 48, kr[5])

    # Athletic dark-basalt torso & broad 3/4 shoulders (x=13..34, y=19..33)
    c.chamfer_rect(13, 19, 34, 32, 2, kr[2])
    c.hline(15, 32, 19, kr[5])  # 3/4 top shoulder plane highlight
    c.hline(14, 33, 20, kr[4])
    c.rect(17, 22, 30, 32, kr[3])
    c.vline(19, 23, 31, kr[4])

    # Wide gleaming gold, turquoise & carnelian Usekh pectoral collar (y=20..25)
    c.ellipse(23.5, 22.0, 8.5, 3.8, yl[4])
    c.ellipse(23.5, 22.0, 7.0, 2.8, tl[4])
    c.ellipse(23.5, 21.5, 5.2, 1.9, rd[3])
    c.ellipse(23.5, 21.0, 3.5, 1.2, yl[5])

    # Basalt arms: left arm resting on left knee, right arm raised holding Ankh staff
    # Left arm (x=12..16, y=22..36)
    c.rect(12, 22, 15, 34, kr[3])
    c.vline(13, 22, 33, kr[5])
    c.hline(12, 15, 25, yl[4])  # gold armband
    c.hline(12, 15, 32, yl[4])  # gold wrist cuff
    c.rect(14, 34, 17, 36, kr[4])
    # Right arm (x=32..37, y=22..33) gripping golden staff
    c.rect(32, 22, 35, 31, kr[2])
    c.vline(33, 23, 30, kr[4])
    c.hline(32, 35, 25, yl[3])
    c.rect(34, 28, 38, 30, kr[3])

    # Striated lapis-navy & gold headdress wig lappets framing shoulders (y=12..24)
    for wx0, wx1 in ((16, 19), (28, 31)):
        c.rect(wx0, 13, wx1, 24, nv[2])
        for wy in range(14, 24, 2):
            c.hline(wx0, wx1, wy, yl[4])

    # Iconic sleek dark-basalt Jackal head & tall pointed ears (y=2..19)
    # Tall pointed jackal ears (x=17..20 and x=27..30, y=2..11)
    c.poly([(17, 11), (18, 2), (21, 10)], kr[3])
    c.vline(19, 4, 10, yl[3])  # golden inner ear hollow
    c.poly([(26, 10), (29, 2), (30, 11)], kr[2])
    c.vline(28, 4, 10, yl[2])
    # Cranium & tapered forward-projecting jackal muzzle in 3/4 view
    c.chamfer_rect(18, 9, 29, 17, 2, kr[2])
    c.rect(19, 9, 28, 12, kr[5])  # 3/4 top skull plane
    # Projecting jackal snout bridge (x=21..26, y=13..19)
    c.rect(21, 13, 26, 19, kr[3])
    c.rect(22, 13, 25, 18, kr[5])  # sunlit top snout bridge
    c.hline(22, 25, 19, kr[1])

    # Tall gleaming Golden Ankh Staff held upright on right (x=36..41, y=10..50)
    c.vline(38, 18, 50, yl[4])
    c.vline(39, 18, 50, og[3])
    # Radiant Ankh loop & crossbar top (y=10..19)
    c.ellipse_ring(38.5, 13.0, 2.5, 3.0, yl[5])
    c.ellipse_ring(38.5, 13.0, 1.6, 2.0, og[4])
    c.hline(35, 42, 17, yl[5])
    c.hline(35, 42, 18, og[3])

    c.outline_silhouette(kr[0], 5, 1, 44, 61)
    c.shadow_under(8, 41, 61, 62, ink[0])

    # Glowing golden eyes, turquoise collar gems & plinth glyphs AFTER outlining
    c.hline(19, 20, 12, yl[5])
    c.hline(27, 28, 12, yl[4])
    c.px(23, 18, yl[4])
    c.px(38, 10, cr[6])
    # Pedestal front hieroglyphs
    for gx in range(13, 35, 4):
        c.px(gx, 56, yl[5])
        c.px(gx + 1, 56, tl[4])
        c.px(gx, 57, tl[5])
    return c


# ---------------------------------------------------------------------------
# 4. de-w03-egy-hor (3x4 = 48x64, Class A)
# Monumental carved sandstone falcon-headed deity statue crowned with gleaming golden sun disk.
# ---------------------------------------------------------------------------
def make_egy_hor() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    kr = R["kuro"]
    ink = R["ink"]

    # Grand stepped sandstone temple pedestal (x=7..40, y=47..60, 6px top plane)
    draw_sandstone_plinth(c, 7, 47, 40, 60, top_h=6)
    # Dorsal stone back-pillar behind striding statue (classic Egyptian colossus!)
    c.rect(19, 14, 28, 49, cd[3])

    # Striding sandstone legs (left leg stepped forward to y=51, right leg back at y=49)
    # Right (rear) leg (x=25..30, y=38..49)
    c.rect(25, 38, 30, 48, cd[4])
    c.vline(26, 38, 47, cr[4])
    c.hline(25, 30, 46, yl[3])
    c.rect(25, 47, 31, 49, cr[4])
    # Left (forward-striding) leg (x=16..22, y=38..51)
    c.rect(17, 38, 22, 50, cr[4])
    c.vline(18, 38, 49, cr[5])
    c.vline(22, 39, 49, cd[4])
    c.hline(17, 22, 48, yl[4])  # golden greave cuff
    c.rect(16, 49, 22, 51, cr[5])

    # Royal pleated sandstone & gold-trimmed Shendyt kilt (x=16..31, y=30..39)
    c.chamfer_rect(16, 30, 31, 39, 1, cr[5])
    for kx in range(17, 31, 2):
        c.vline(kx, 32, 38, cd[4])
    c.hline(16, 31, 30, yl[4])
    c.hline(16, 31, 31, tl[4])
    # Central royal uraeus sash
    c.rect(22, 31, 25, 40, yl[4])
    c.vline(23, 32, 39, rd[3])
    c.vline(24, 32, 39, tl[4])

    # Monumental carved sandstone torso & broad 5px 3/4 shoulders (x=12..35, y=19..30)
    c.chamfer_rect(12, 19, 35, 30, 2, cr[4])
    c.rect(13, 19, 34, 22, cr[5])  # sunlit 3/4 top shoulder plane
    c.hline(14, 32, 19, cr[6])
    c.vline(34, 21, 29, cd[3])

    # Painted polychrome Winged Sun pectoral collar (teal, lapis, crimson, gold)
    c.ellipse(23.5, 22.5, 8.5, 3.5, tl[4])
    c.ellipse(23.5, 22.0, 6.8, 2.5, yl[4])
    c.ellipse(23.5, 21.5, 4.5, 1.5, rd[3])

    # Arms: left arm down holding golden Khopesh sickle-sword, right arm across chest with flail
    # Left arm (x=11..15, y=21..35)
    c.rect(11, 21, 15, 34, cr[4])
    c.vline(12, 21, 33, cr[5])
    c.hline(11, 15, 24, yl[4])
    c.hline(11, 15, 32, yl[4])
    # Golden Khopesh curved blade held at left side (x=8..13, y=33..45)
    c.vline(12, 33, 38, yl[3])
    c.line(12, 38, 9, 41, yl[5])
    c.line(9, 41, 11, 45, yl[4])
    c.line(13, 38, 10, 41, og[3])
    # Right arm bent across chest holding golden royal Flail (x=26..36, y=21..31)
    c.rect(32, 21, 36, 30, cd[4])
    c.hline(32, 36, 24, yl[3])
    c.rect(26, 27, 34, 30, cr[4])
    # Golden Flail resting over right shoulder
    c.line(25, 27, 31, 20, yl[5])
    c.vline(31, 21, 25, tl[4])
    c.vline(33, 21, 25, yl[4])

    # Striped turquoise-and-gold tripartite headdress wig (x=15..32, y=11..23)
    c.chamfer_rect(15, 11, 32, 22, 2, tl[2])
    for wy in range(12, 23, 2):
        c.hline(15, 19, wy, tl[4])
        c.hline(28, 32, wy, tl[3])
        c.hline(15, 19, wy + 1, yl[3])
        c.hline(28, 32, wy + 1, yl[2])

    # Sculpted sandstone Falcon head (x=18..29, y=11..20)
    c.chamfer_rect(18, 11, 29, 19, 2, cr[4])
    c.rect(19, 11, 28, 13, cr[5])
    # Iconic Horus falcon dark cheek markings + hooked golden-obsidian beak
    c.vline(20, 14, 17, kr[1])
    c.vline(27, 14, 17, kr[1])
    c.px(20, 14, cr[6])
    c.px(27, 14, cr[5])
    # Hooked falcon beak projecting forward at center (x=22..25, y=14..18)
    c.rect(22, 14, 25, 17, yl[4])
    c.hline(22, 24, 14, yl[5])
    c.rect(23, 17, 24, 18, kr[1])

    # Gleaming Golden Solar Disk crown encircled by Uraeus cobra (cx=23.5, cy=6.5, r=4.5)
    c.ellipse(23.5, 6.5, 5.0, 4.5, og[3])
    c.ellipse(23.2, 6.2, 4.2, 3.8, yl[4])
    c.ellipse(22.5, 5.5, 2.5, 2.2, yl[5])
    c.px(22, 4, cr[6])
    # Golden cobra hood wrapping base of sun disk
    c.hline(20, 27, 10, yl[5])
    c.vline(23, 7, 10, rd[4])

    c.outline_silhouette(ch[1], 5, 1, 42, 61)
    c.shadow_under(8, 41, 61, 62, ink[0])

    # Winged solar relief highlights on pedestal front AFTER outlining
    c.rect(22, 55, 25, 57, yl[5])
    c.hline(14, 21, 56, tl[4])
    c.hline(26, 33, 56, tl[4])
    c.hline(16, 21, 57, yl[4])
    c.hline(26, 31, 57, yl[4])
    return c


# ---------------------------------------------------------------------------
# 5. de-w03-egy-cat (2x3 = 32x48, Class A)
# Graceful dark-obsidian seated temple cat statue wearing turquoise and gold collar.
# ---------------------------------------------------------------------------
def make_egy_cat() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Carved sandstone & lapis-banded temple plinth (x=5..26, y=33..44, 5px top plane)
    draw_sandstone_plinth(c, 5, 33, 26, 44, top_h=5)
    c.rect(8, 39, 23, 42, bl[2])
    c.frame(8, 39, 23, 42, yl[3])

    # Graceful seated black-obsidian cat (Bastet) body (x=9..22, y=18..35)
    # Rounded haunches on left & right
    c.ellipse(15.5, 28.5, 6.2, 6.5, kr[2])
    c.ellipse(14.8, 27.5, 4.8, 5.2, kr[3])
    # Slender upright feline chest & forelegs together in center (x=12..19, y=20..36)
    c.rect(12, 20, 19, 35, kr[3])
    c.vline(13, 22, 35, kr[5])  # sleek obsidian specular highlight
    c.vline(15, 25, 35, kr[1])  # central division between front legs
    c.vline(17, 23, 35, kr[4])
    # Neat cat paws resting on plinth 3/4 top surface (y=34..36)
    c.rect(11, 34, 15, 36, kr[4])
    c.rect(16, 34, 20, 36, kr[3])
    c.hline(12, 14, 34, kr[5])
    c.hline(17, 19, 34, kr[4])

    # Curled obsidian cat tail wrapping smoothly around right side onto plinth top
    c.poly([(21, 31), (25, 32), (25, 35), (19, 36), (19, 34), (23, 33)], kr[2])
    c.hline(21, 24, 33, kr[4])

    # Ornate turquoise & gold Aegis pectoral collar around neck/chest (y=17..22)
    c.ellipse(15.5, 19.5, 5.5, 2.8, yl[4])
    c.ellipse(15.5, 19.5, 4.2, 2.0, tl[4])
    c.hline(12, 19, 18, yl[5])
    # Tiny golden scarab pendant hanging at chest center
    c.rect(15, 21, 16, 23, yl[5])
    c.px(15, 22, rd[4])

    # Poised obsidian feline head (x=10..21, y=9..17) with 3/4 rounded top skull
    c.ellipse(15.5, 13.0, 5.2, 4.4, kr[2])
    c.ellipse(15.0, 11.8, 4.0, 2.8, kr[4])
    c.hline(13, 17, 9, kr[5])  # 3/4 top head specular
    # Tall alert pointed cat ears (x=10..13 and x=18..21, y=3..10)
    c.poly([(10, 10), (11, 3), (14, 9)], kr[3])
    c.vline(11, 5, 9, kr[5])
    c.vline(12, 5, 9, yl[2])
    c.poly([(17, 9), (20, 3), (21, 10)], kr[2])
    c.vline(19, 5, 9, yl[2])

    c.outline_silhouette(kr[0], 4, 2, 27, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Gleaming golden hoop earrings, luminous turquoise almond eyes & glyphs AFTER outlining
    # Left & right gold hoop earrings pierced through lower ear lobes
    c.rect(8, 8, 9, 10, yl[5])
    c.px(9, 9, kr[0])
    c.rect(22, 8, 23, 10, yl[4])
    c.px(22, 9, kr[0])
    # Almond eyes + golden brow scarab
    c.hline(12, 13, 13, tl[5])
    c.hline(18, 19, 13, tl[4])
    c.px(15, 11, yl[5])
    c.px(16, 11, yl[4])
    c.hline(15, 16, 15, yl[3])
    # Plinth gold/teal glyphs
    c.hline(11, 20, 40, yl[4])
    c.px(13, 41, tl[5])
    c.px(18, 41, tl[5])
    return c


# ---------------------------------------------------------------------------
# 6. de-w03-egy-pha (3x4 = 48x64, Class A)
# Weathered monumental seated pharaoh sandstone colossus with carved hieroglyph plinth.
# (Twin seated pharaoh colossi monument — 쌍둥이 파라오 좌상 기념비)
# ---------------------------------------------------------------------------
def make_egy_pha() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    sw = R["straw"]
    yl = R["yellow"]
    tl = R["teal"]
    rd = R["red"]
    ink = R["ink"]

    # Grand shared stepped sandstone plinth (x=4..43, y=47..60, 5px top plane)
    draw_sandstone_plinth(c, 4, 47, 43, 60, top_h=5)

    # Shared monumental temple pylon back-slab behind twin seated colossi (x=6..41, y=6..48)
    c.rect(6, 6, 41, 11, cr[5])  # 6px 3/4 flat top slab plane
    c.hline(6, 40, 6, cr[6])
    c.hline(6, 41, 11, cr[6])
    c.hline(6, 41, 12, cd[2])  # cavetto cornice shadow
    c.rect(6, 13, 41, 48, cd[4])
    # Central vertical hieroglyph pillar between the twin colossi (x=22..25, y=14..48)
    c.rect(22, 14, 25, 48, cd[3])

    # Helper to sculpt one seated Pharaoh colossus at center cx_p
    for idx, cx_p in enumerate((14, 33)):
        weathered = idx == 1
        # Throne block sides
        c.rect(cx_p - 6, 31, cx_p + 6, 48, cd[3])
        # Broad 3/4 horizontal lap / thighs top plane (y=32..36, 5px deep!)
        c.rect(cx_p - 5, 32, cx_p + 5, 36, cr[4] if weathered else cr[5])
        c.hline(cx_p - 5, cx_p + 5, 32, cr[5] if weathered else cr[6])
        c.hline(cx_p - 5, cx_p + 5, 36, cr[6] if not weathered else cr[4])
        # Hands resting flat on knees
        c.rect(cx_p - 4, 33, cx_p - 2, 35, cr[5])
        c.rect(cx_p + 2, 33, cx_p + 4, 35, cr[4])
        # Vertical lower legs & massive stone feet on plinth top (y=37..50)
        c.rect(cx_p - 5, 37, cx_p - 1, 49, cr[3])
        c.vline(cx_p - 4, 37, 48, cr[5])
        c.rect(cx_p + 1, 37, cx_p + 5, 49, cd[5])
        c.vline(cx_p + 2, 37, 48, cr[4])
        # Feet projecting forward on plinth top
        c.rect(cx_p - 5, 48, cx_p - 1, 50, cr[5])
        c.rect(cx_p + 1, 48, cx_p + 5, 50, cr[4])

        # Broad carved sandstone chest & shoulders (y=21..32)
        c.chamfer_rect(cx_p - 6, 21, cx_p + 6, 31, 1, cr[4])
        c.hline(cx_p - 5, cx_p + 5, 21, cr[5])
        if weathered:
            # Eroded right shoulder crack on twin #2
            c.poly([(cx_p + 3, 20), (cx_p + 6, 20), (cx_p + 6, 25)], cd[3])
            c.line(cx_p + 1, 23, cx_p + 4, 28, cd[2])
        # Faded polychrome gold/teal collar & crossed arms with crook/flail
        c.hline(cx_p - 4, cx_p + 4, 23, yl[3])
        c.hline(cx_p - 3, cx_p + 3, 24, tl[3])
        c.line(cx_p - 3, 29, cx_p + 2, 24, yl[4])
        c.line(cx_p + 3, 29, cx_p - 2, 24, cr[5])

        # Striped Nemes headdress + Pharaoh head (y=10..21)
        c.poly(
            [
                (cx_p - 4, 10),
                (cx_p + 4, 10),
                (cx_p + 6, 15),
                (cx_p + 5, 22),
                (cx_p - 5, 22),
                (cx_p - 6, 15),
            ],
            cd[4],
        )
        c.hline(cx_p - 3, cx_p + 3, 10, cr[5])  # 3/4 crown top
        for ny in range(12, 22, 2):
            c.hline(cx_p - 5, cx_p + 5, ny, cr[4])
        # Sculpted face & ceremonial beard
        c.rect(cx_p - 3, 13, cx_p + 3, 19, cr[4])
        c.vline(cx_p - 2, 13, 18, cr[5])
        c.px(cx_p - 2, 15, ch[2])
        c.px(cx_p + 2, 15, ch[2])
        c.vline(cx_p, 15, 17, cd[4])
        c.rect(cx_p - 1, 19, cx_p + 1, 23, cd[3])

    # Windblown desert sand drifted at bottom-right of plinth
    c.poly([(31, 60), (38, 55), (44, 58), (44, 60)], cd[5])
    c.hline(36, 41, 57, cr[4])

    c.outline_silhouette(ch[1], 2, 4, 45, 61)
    c.shadow_under(5, 44, 61, 62, ink[0])

    # Crisp hieroglyph highlights on central stele & plinth frieze AFTER outlining
    for gy in range(16, 46, 4):
        c.px(23, gy, yl[4])
        c.px(24, gy + 1, tl[4])
    c.px(14, 11, yl[5])
    c.px(33, 11, yl[4])
    for gx in range(9, 36, 5):
        c.rect(gx, 55, gx + 1, 56, yl[4] if (gx % 2 == 1) else tl[4])
        c.px(gx + 2, 56, rd[3])
    return c


# ---------------------------------------------------------------------------
# 7. de-w03-egy-scr (3x2 = 48x32, Class B)
# Sculpted giant turquoise-and-gold sacred scarab beetle resting atop carved sandstone pedestal.
# ---------------------------------------------------------------------------
def make_egy_scr() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    gl = R["glass"]
    rd = R["red"]
    ink = R["ink"]

    # Wide carved sandstone monument pedestal (x=5..42, y=15..28, 7px 3/4 top deck)
    draw_sandstone_plinth(c, 5, 15, 42, 28, top_h=7)
    # Recessed lapis & gold inlay band on pedestal front face (y=24..26)
    c.rect(9, 24, 38, 26, bl[2])
    c.hline(9, 38, 24, yl[3])

    # Contact shadow of giant scarab on sandstone deck
    c.ellipse(24.0, 18.5, 13.0, 4.2, cd[3])

    # Six segmented golden beetle legs gripping the pedestal top
    for side in (-1, 1):
        # Forelegs reaching toward solar orb
        c.thick_line(23 + side * 6, 10, 23 + side * 11, 6, 1, yl[3])
        c.px(23 + side * 12, 6, yl[5])
        # Midlegs splayed wide
        c.thick_line(23 + side * 8, 13, 23 + side * 14, 14, 1, yl[4] if side < 0 else og[3])
        c.line(23 + side * 14, 14, 23 + side * 15, 17, yl[3])
        # Hindlegs bracing rear
        c.thick_line(23 + side * 7, 17, 23 + side * 12, 20, 1, yl[3] if side < 0 else og[2])

    # Glowing Golden Solar Orb held at front of scarab (cx=23.5, cy=5.5)
    c.ellipse(23.5, 5.5, 4.2, 3.2, og[4])
    c.ellipse(23.2, 5.2, 3.2, 2.4, yl[4])
    c.ellipse(22.6, 4.8, 1.8, 1.4, yl[5])

    # Sculpted turquoise-and-lapis Scarab Carapace in 3/4 view (cx=23.5, cy=13.5, rx=9.5, ry=6.0)
    c.ellipse(23.5, 14.2, 9.8, 5.8, yl[2])  # golden rim setting
    c.ellipse(23.5, 13.5, 9.2, 5.5, yl[4])  # gleaming gold bezel
    # Left & right wing cases (elytra) in rich turquoise & lapis lazuli gradient
    for y in range(8, 20):
        for x in range(15, 33):
            dx = (x - 23.5) / 8.2
            dy = (y - 13.5) / 4.8
            if dx * dx + dy * dy <= 1.0:
                if y <= 10:
                    # Pronotum / thorax shield in deep royal lapis blue
                    col = bl[4] if x < 23 else bl[3]
                    if y == 9 and 19 <= x <= 24:
                        col = bl[5]
                else:
                    # Domed turquoise faience wing cases (sunlit top-left, deep teal bottom-right)
                    if x < 21 and y < 15:
                        col = tl[5] if (x + y < 33) else tl[4]
                    elif x < 25 and y < 17:
                        col = tl[3]
                    else:
                        col = tl[2] if y < 17 else tl[1]
                c.px(x, y, col)

    # Golden transverse thorax band & central elytra suture ridge
    c.hline(16, 31, 11, yl[4])
    c.vline(23, 11, 18, yl[5])
    c.vline(24, 11, 18, og[3])
    # Golden clypeus head crest behind solar orb
    c.rect(21, 7, 26, 9, yl[4])
    c.hline(21, 25, 7, yl[5])

    c.outline_silhouette(ch[1], 3, 1, 44, 29)
    c.shadow_under(6, 43, 29, 30, ink[0])

    # Specular gem & glyph highlights AFTER outlining
    c.hline(18, 20, 12, gl[6])
    c.px(18, 13, gl[6])
    c.px(22, 4, cr[6])
    # Pedestal front solar glyphs
    c.rect(23, 25, 24, 26, yl[5])
    for gx in (13, 18, 29, 34):
        c.px(gx, 25, tl[5])
        c.px(gx + 1, 25, yl[4])
    return c


# ---------------------------------------------------------------------------
# 8. de-w03-egy-stl (2x3 = 32x48, Class A)
# Rounded-top weathered dark granite stele densely incised with crisp ancient glyphs.
# ---------------------------------------------------------------------------
def make_egy_stl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    kr = R["kuro"]
    ib = R["ibushi"]
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"]

    # Stepped warm-sandstone socket base (x=4..27, y=34..44, 5px 3/4 top plane)
    draw_sandstone_plinth(c, 4, 34, 27, 44, top_h=5)

    # Thick dark-granodiorite Rosetta Stele (x=7..24, y=4..37)
    # 3/4 top thickness arch bevel (y=4..8, shifted 2px up-back to show slab depth!)
    c.ellipse(15.5, 11.0, 8.8, 7.0, ib[5])
    c.rect(7, 11, 24, 36, ib[4])
    # Front polished dark-granite face (y=7..37)
    c.ellipse(15.5, 13.5, 8.2, 6.5, kr[2])
    c.rect(7, 13, 24, 37, kr[2])
    # Left lit edge bevel & right dark edge bevel
    c.vline(7, 12, 36, ib[5])
    c.vline(8, 12, 36, kr[4])
    c.vline(24, 13, 36, kr[1])

    # Authentic diagonal Rosetta weathered fracture across upper-right corner (x=19..24, y=4..12)
    c.poly([(19, 4), (25, 4), (25, 12)], (0, 0, 0, 0))
    # Exposed lighter rough-fractured granite bevel along break
    c.line(18, 5, 24, 12, ib[5])
    c.line(18, 6, 24, 13, ib[4])
    c.line(18, 7, 23, 13, kr[3])

    # Small sand drift against bottom-left of stele socket
    c.poly([(4, 44), (9, 41), (13, 44)], cd[5])
    c.hline(6, 10, 43, cr[4])

    c.outline_silhouette(kr[0], 2, 3, 29, 45)
    c.shadow_under(5, 28, 45, 46, ink[0])

    # Crisp 3-script Rosetta registers & lunette winged sun incised AFTER outlining
    # Lunette top: golden solar orb + left turquoise wing (right wing chipped off by fracture!)
    c.rect(15, 10, 16, 11, yl[5])
    c.hline(10, 14, 10, tl[4])
    c.hline(11, 14, 11, yl[4])
    c.hline(17, 20, 11, yl[3])

    # Register 1 (y=14..21): Sacred Egyptian Hieroglyphs (turquoise & gold pixel pictograms)
    c.hline(9, 22, 13, ib[3])
    for ry in (15, 17, 19, 21):
        for rx in range(9, 23, 2):
            if (rx + ry) % 4 == 0:
                c.px(rx, ry, yl[4])
            elif (rx * 3 + ry) % 5 != 0:
                c.px(rx, ry, tl[4] if rx < 18 else tl[3])

    # Register 2 (y=23..29): Demotic cursive script lines
    c.hline(9, 22, 22, ib[3])
    for ry in (24, 26, 28):
        for rx in range(9, 23):
            if (rx * 5 + ry) % 4 != 0:
                c.px(rx, ry, ib[6] if rx < 16 else ib[5])

    # Register 3 (y=31..35): Chiseled Greek inscription lines
    c.hline(9, 22, 30, ib[3])
    for ry in (32, 34):
        for rx in range(9, 23):
            if (rx + ry) % 3 != 0:
                c.px(rx, ry, cr[4] if rx < 17 else ib[5])
    return c


# ---------------------------------------------------------------------------
# 9. de-w03-egy-cob (2x3 = 32x48, Class A)
# Carved sandstone temple pier topped with rearing golden uraeus cobra sculpture.
# ---------------------------------------------------------------------------
def make_egy_cob() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Lower stepped pier plinth (x=5..26, y=38..44, 3px step)
    draw_sandstone_plinth(c, 5, 38, 26, 44, top_h=3)
    # Sandstone temple pier shaft (x=8..23, y=26..40)
    c.rect(8, 26, 23, 40, cr[3])
    c.vline(8, 26, 40, cr[5])
    c.vline(9, 26, 40, cr[4])
    c.vline(22, 26, 40, cd[4])
    c.vline(23, 26, 40, cd[3])
    c.frame(11, 28, 20, 38, cd[3])

    # Flared lotus-cornice pier capital with 5px 3/4 top deck (x=6..25, y=21..26)
    c.rect(6, 21, 25, 24, cr[5])
    c.hline(6, 25, 24, cr[6])
    c.hline(7, 24, 25, tl[3])
    c.hline(8, 23, 26, yl[3])

    # Outspread feathered golden & turquoise wings flanking rearing cobra (y=9..21)
    # Left wing (x=3..11, y=9..20)
    c.poly([(11, 14), (3, 9), (4, 15), (7, 20), (11, 19)], yl[4])
    c.line(4, 10, 10, 14, yl[5])
    c.line(5, 13, 10, 16, tl[4])
    c.line(6, 16, 10, 18, bl[3])
    # Right wing (x=20..28, y=9..20)
    c.poly([(20, 14), (28, 9), (27, 15), (24, 20), (20, 19)], og[4])
    c.line(21, 14, 27, 10, yl[4])
    c.line(21, 16, 26, 13, tl[3])
    c.line(21, 18, 25, 16, bl[2])

    # Heavy coiled golden serpent tail resting on 3/4 capital top (x=10..21, y=19..23)
    c.ellipse(15.5, 21.5, 5.5, 2.2, og[3])
    c.ellipse(15.5, 20.8, 4.8, 1.8, yl[4])
    c.hline(12, 18, 20, yl[5])

    # Flared Uraeus Cobra Hood (x=11..20, y=8..19)
    c.ellipse(15.5, 13.5, 4.6, 5.5, yl[4])
    c.ellipse(15.2, 13.5, 3.4, 4.5, tl[3])
    # Central ventral golden spine scales + crimson/gold chevron hood markings
    c.rect(15, 9, 16, 19, yl[5])
    for hy in (11, 14, 17):
        c.px(13, hy, rd[3])
        c.px(18, hy, rd[3])
        c.px(13, hy + 1, yl[4])
        c.px(18, hy + 1, yl[4])

    # Cobra head projecting forward (x=13..18, y=6..9) + glowing Solar Disk crown (y=2..5)
    c.rect(13, 6, 18, 9, yl[4])
    c.hline(14, 17, 6, yl[5])
    c.ellipse(15.5, 4.0, 2.2, 2.0, og[4])
    c.ellipse(15.3, 3.8, 1.5, 1.4, yl[5])

    c.outline_silhouette(ch[1], 1, 1, 30, 45)
    c.shadow_under(6, 27, 45, 46, ink[0])

    # Glowing eyes, sun glint & pier hieroglyphs AFTER outlining
    c.px(15, 3, cr[6])
    c.px(13, 7, rd[4])
    c.px(18, 7, rd[4])
    # Ankh & sun relief inside pier panel
    c.hline(14, 17, 30, yl[5])
    c.vline(15, 30, 35, yl[4])
    c.vline(16, 30, 35, tl[4])
    c.hline(13, 18, 32, tl[5])
    return c


# ---------------------------------------------------------------------------
# 10. de-w03-egy-sun (4x4 = 64x64, Class A)
# Weathered ancient temple pylons framing a carved winged golden solar disk lintel.
# ---------------------------------------------------------------------------
def make_egy_sun() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    cr = R["cream"]
    cd = R["cedar"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    bl = R["blue"]
    rd = R["red"]
    ink = R["ink"]

    # Left & Right stepped pylon plinth bases (open portal walkthrough x=22..41 in center!)
    draw_sandstone_plinth(c, 5, 51, 22, 60, top_h=4)
    draw_sandstone_plinth(c, 41, 51, 58, 60, top_h=4)

    # Vertical sandstone pylon piers (left x=7..20, right x=43..56, y=23..53)
    for px0, px1 in ((7, 20), (43, 56)):
        for y in range(23, 54):
            for x in range(px0, px1 + 1):
                if x <= px0 + 1:
                    col = cr[5] if x == px0 else cr[4]
                elif x >= px1 - 1:
                    col = cd[2] if x == px1 else cd[3]
                else:
                    col = cr[3] if ((y // 8) % 2 == 0) else cd[5]
                c.px(x, y, col)
        # Ashlar block horizontal joints
        for jy in (29, 37, 45):
            c.hline(px0 + 1, px1 - 1, jy, cd[3])
            c.hline(px0 + 1, px1 - 2, jy + 1, cr[4])
        # Recessed vertical glyph cartouche channel
        c.frame(px0 + 3, 26, px1 - 3, 50, cd[3])
        c.rect(px0 + 4, 27, px1 - 4, 49, cd[4])

    # Monumental Solar Arch Lintel Entablature spanning both piers (x=4..59, y=5..24)
    # 6px 3/4 flat sandstone roof slab top plane (y=5..10)
    c.rect(4, 5, 59, 10, cr[4])
    c.hline(4, 58, 5, cr[5])
    c.vline(4, 5, 10, cr[5])
    # Stone roof slab joints & subtle sand pockets on top plane
    for sx in (16, 31, 47):
        c.vline(sx, 5, 10, cd[4])
    c.hline(19, 27, 8, cd[5])
    c.hline(4, 59, 10, cr[6])  # crisp 1px top-front cornice lip
    # Cavetto cornice shadow & torus molding (y=11..13)
    c.hline(4, 59, 11, cd[2])
    c.rect(5, 12, 58, 13, yl[3])
    c.hline(5, 57, 12, yl[4])

    # Front lintel frieze face (x=6..57, y=14..23) + lower soffit shadow over portal
    c.rect(6, 14, 57, 23, cr[3])
    c.hline(6, 57, 23, ch[2])
    c.hline(21, 42, 24, ch[1])  # portal arch soffit depth

    # Weathered cracks & missing corner chip on upper-right lintel
    c.line(48, 6, 50, 10, cd[2])
    c.line(50, 14, 52, 19, cd[2])
    c.line(10, 15, 12, 20, cd[3])

    # Carved Winged Golden Solar Disk spanning lintel frieze (x=10..53, y=15..22)
    # Sweeping layered falcon wings (gold upper tier, turquoise mid tier, lapis lower tier)
    for side in (-1, 1):
        for d in range(5, 22):
            wx = 31 + side * d if side < 0 else 32 + side * d
            c.px(wx, 16, yl[5] if side < 0 else yl[4])
            c.px(wx, 17, yl[4] if side < 0 else og[4])
            if d < 20:
                c.px(wx, 18, tl[4] if (d % 2 == 0) else tl[5])
            if d < 17:
                c.px(wx, 19, bl[4] if (d % 2 == 1) else tl[3])
            if d < 13:
                c.px(wx, 20, yl[3])
    # Twin golden uraeus cobras flanking central solar disk (x=25..26 and x=37..38)
    c.vline(26, 16, 21, yl[5])
    c.px(25, 20, rd[4])
    c.vline(37, 16, 21, yl[4])
    c.px(38, 20, rd[4])
    # Radiant central Golden Solar Disk (cx=31.5, cy=18.5, r=3.6)
    c.ellipse(31.5, 18.5, 3.8, 3.4, og[4])
    c.ellipse(31.3, 18.3, 2.8, 2.5, yl[4])
    c.ellipse(31.0, 18.0, 1.6, 1.5, yl[5])

    # Windblown desert sand drifts at outer pier bases
    c.poly([(4, 60), (9, 56), (14, 60)], cd[5])
    c.hline(6, 10, 58, cr[4])
    c.poly([(50, 60), (55, 56), (59, 59), (59, 60)], cd[4])

    c.outline_silhouette(ch[1], 2, 3, 61, 61)
    # Cast ground shadows strictly under left & right piers (leaving open portal clean!)
    c.shadow_under(6, 23, 61, 62, ink[0])
    c.shadow_under(42, 59, 61, 62, ink[0])

    # Radiant solar glint & glowing turquoise/gold/crimson pier hieroglyphs AFTER outlining
    c.px(31, 17, cr[6])
    for px_mid in (13, 49):
        # Sun & ankh
        c.rect(px_mid, 28, px_mid + 1, 29, yl[5])
        c.hline(px_mid - 1, px_mid + 2, 32, yl[4])
        c.vline(px_mid, 31, 35, yl[5])
        # Turquoise eye & waves
        c.hline(px_mid - 1, px_mid + 2, 38, tl[5])
        c.px(px_mid, 39, rd[4])
        c.hline(px_mid - 1, px_mid + 2, 42, bl[4])
        # Scarab seal
        c.rect(px_mid, 45, px_mid + 1, 47, tl[4])
        c.px(px_mid - 1, 46, yl[5])
        c.px(px_mid + 2, 46, yl[5])
    return c


# ---------------------------------------------------------------------------
# Batch registry, strict validation, and 4x QA preview sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("de-w03-egy-obe", 2, 5, "Class A", make_egy_obe),
    ("de-w03-egy-sph", 4, 3, "Class A", make_egy_sph),
    ("de-w03-egy-anu", 3, 4, "Class A", make_egy_anu),
    ("de-w03-egy-hor", 3, 4, "Class A", make_egy_hor),
    ("de-w03-egy-cat", 2, 3, "Class A", make_egy_cat),
    ("de-w03-egy-pha", 3, 4, "Class A", make_egy_pha),
    ("de-w03-egy-scr", 3, 2, "Class B", make_egy_scr),
    ("de-w03-egy-stl", 2, 3, "Class A", make_egy_stl),
    ("de-w03-egy-cob", 2, 3, "Class A", make_egy_cob),
    ("de-w03-egy-sun", 4, 4, "Class A", make_egy_sun),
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
    cell_w, cell_h = 360, 436
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "DE03 Sun Pyramid & Ancient Ruins - Batch de03_b01 Monuments & Statues (4x QA | fable-city.json)",
        fill=(246, 236, 212, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 30, 38, 255),
            outline=(86, 72, 76, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 324
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (54, 46, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(64, 55, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 74, 86, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 74, 86, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 104, 108, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 41, 50, 255), outline=(128, 110, 114, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("de-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 238, 224, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(188, 172, 164, 255))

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

    verify_against_catalog("de03_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
