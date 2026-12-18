#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Murim Wuxia batch mu03_b01.

World: murim_wuxia / Wave: mu03_cliff_pavilion_alchemy_tomb / Batch: mu03_b01
Title: 절벽 정자·구름다리·운해 산길 (10)
Palette: harness/object-gen-v2/palettes/murim-wuxia.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic East Asian wuxia RPG top-down (distinct top plane + front face, top-left directional light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "murim-wuxia.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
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

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA | None) -> None:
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
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                for x in range(xa, xb + 1):
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def outline_non_black(self, outline_col: RGBA) -> None:
        """Add 4-connected exterior outline where transparent neighbors touch opaque pixels."""
        h, w, _ = self.buf.shape
        mask = self.buf[:, :, 3] == 255
        for y in range(h):
            for x in range(w):
                if not mask[y, x]:
                    if (
                        (x > 0 and mask[y, x - 1])
                        or (x + 1 < w and mask[y, x + 1])
                        or (y > 0 and mask[y - 1, x])
                        or (y + 1 < h and mask[y + 1, x])
                    ):
                        self.buf[y, x] = outline_col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. mu-w03-clf-pav — 64x64px (4x4, Class A)
# 절벽 위 육각 정자 난간·석탁(소형) — Graceful open cliffside pavilion base with
# crimson columns and grey curved roof tiles.
# ---------------------------------------------------------------------------
def make_clf_pav() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kaw = R["kawara"]
    rft = R["rooftile"]
    stn = R["stone"]
    flg = R["flagstone"]
    brk = R["brick"]
    aka = R["aka"]
    red = R["red"]
    dwd = R["darkwood"]
    org = R["orange"]
    mid = R["midori"]
    tel = R["teal"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    mos = R["moss"]

    # Ground contact shadow beneath hexagonal stone plinth & front stairs
    c.poly([(7, 50), (20, 59), (43, 59), (56, 50), (52, 45), (11, 45)], kur[0])
    c.rect(22, 59, 41, 61, kur[0])
    c.hline(24, 39, 62, kur[1])

    # --- Hexagonal Chiseled Bluestone Plinth (3/4 perspective, y=35..58) ---
    # Top deck hexagon vertices:
    # Back-left (17, 36), Back-right (46, 36), Mid-left (6, 43), Mid-right (57, 43),
    # Front-left (18, 52), Front-right (45, 52)
    # Outer vertical stone base wall (drop 5px to y=48..57)
    c.poly([(6, 43), (18, 52), (45, 52), (57, 43), (57, 49), (45, 57), (18, 57), (6, 49)], stn[0])
    # Left angled vertical plinth face (x=7..18) - lit from top-left
    c.poly([(7, 44), (18, 52), (18, 56), (7, 48)], stn[4])
    c.line(7, 44, 18, 52, stn[6])
    # Front center vertical plinth face (x=18..45, y=52..56)
    c.rect(18, 52, 45, 56, stn[2])
    c.hline(18, 45, 52, stn[4])
    c.hline(19, 44, 55, stn[1])
    # Right angled vertical plinth face (x=45..56) - shaded
    c.poly([(45, 52), (56, 44), (56, 48), (45, 56)], kaw[2])
    c.line(45, 52, 56, 44, stn[3])
    # Subtle mossy joints on cliffside stone plinth corners
    for mx, my, mc in [(8, 48, mos[2]), (9, 48, mos[3]), (16, 55, mos[2]), (47, 55, mos[1]), (54, 48, mos[2])]:
        c.px(mx, my, mc)

    # Hexagonal 3/4 Flagstone Top Floor Deck
    c.poly([(17, 35), (46, 35), (57, 43), (45, 52), (18, 52), (6, 43)], stn[0])
    c.poly([(18, 36), (45, 36), (55, 43), (44, 51), (19, 51), (8, 43)], flg[4])
    # Top-left rim highlight & hexagonal paving joints
    c.line(8, 43, 18, 36, stn[6])
    c.line(18, 36, 45, 36, stn[5])
    c.line(8, 43, 19, 51, stn[6])
    for gy in (39, 43, 47):
        c.hline(12, 51, gy, flg[3])
    for gx in (20, 28, 35, 43):
        c.vline(gx, 37, 50, flg[3])
    # Re-clip outer deck rim cleanly
    c.poly([(19, 37), (44, 37), (53, 43), (43, 50), (20, 50), (10, 43)], None)
    c.poly([(19, 37), (44, 37), (53, 43), (43, 50), (20, 50), (10, 43)], flg[4])
    for gy in (40, 44, 48):
        for x in range(11, 53):
            if c.get_alpha(x, gy) == 255 and tuple(c.buf[gy, x]) == flg[4]:
                c.px(x, gy, flg[3])
    for gx in (21, 31, 42):
        for y in range(37, 51):
            if c.get_alpha(gx, y) == 255 and tuple(c.buf[y, gx]) in (flg[4], flg[3]):
                c.px(gx, y, flg[3])
    # Under-roof soft interior ambient shadow in back half of deck
    for y in range(37, 43):
        for x in range(14, 50):
            if tuple(c.buf[y, x]) == flg[4]:
                c.px(x, y, flg[2] if y < 40 else flg[3])

    # --- Front Two-Step Stone Entrance Stair (x=23..40, y=52..60) ---
    c.rect(22, 52, 41, 60, stn[0])
    # Cheek blocks (소맷돌) on left & right of steps
    c.rect(23, 52, 24, 59, stn[4])
    c.px(23, 52, stn[6])
    c.rect(39, 52, 40, 59, kaw[2])
    c.px(39, 52, stn[3])
    # Upper step tread (y=52..54) + riser (y=55)
    c.rect(25, 52, 38, 54, stn[5])
    c.hline(25, 36, 52, stn[6])
    c.hline(25, 38, 55, stn[2])
    # Lower step tread (y=56..58) + riser (y=59)
    c.rect(25, 56, 38, 58, stn[4])
    c.hline(25, 35, 56, stn[5])
    c.hline(25, 38, 59, kaw[1])

    # --- Back Balustrades & Back Crimson Columns (behind stone tea table) ---
    # Back balustrade rail between (17, 36) and (46, 36)
    c.rect(18, 31, 45, 36, dwd[0])
    c.hline(19, 44, 32, aka[4])
    c.hline(19, 44, 34, brk[2])
    for lx in range(21, 44, 4):
        c.px(lx, 33, flg[2])
        c.px(lx + 1, 33, flg[2])

    # Back-left (x=17..19) & Back-right (x=44..46) crimson columns
    for bx, lit in ((17, True), (44, False)):
        c.rect(bx, 24, bx + 2, 37, dwd[0])
        c.vline(bx + 1, 25, 35, brk[3] if lit else brk[2])
        c.rect(bx, 36, bx + 2, 37, stn[3])

    # --- Central Carved Bluestone Tea/Baduk Table & Two Drum Stools ---
    # Left stone drum stool (cx=22, cy=44)
    c.ellipse(22.5, 46.5, 3.2, 1.6, kur[1])
    c.rect(20, 42, 24, 46, kaw[0])
    c.rect(21, 43, 23, 45, kaw[3])
    c.px(21, 44, kaw[5])
    c.ellipse(22.0, 42.0, 2.6, 1.4, kaw[0])
    c.ellipse(22.0, 42.0, 1.8, 0.9, kaw[6])

    # Right stone drum stool (cx=41, cy=44)
    c.ellipse(41.5, 46.5, 3.2, 1.6, kur[1])
    c.rect(39, 42, 43, 46, kaw[0])
    c.rect(40, 43, 42, 45, kaw[2])
    c.px(40, 44, kaw[4])
    c.ellipse(41.0, 42.0, 2.6, 1.4, kaw[0])
    c.ellipse(41.0, 42.0, 1.8, 0.9, kaw[5])

    # Center round stone table pedestal & tabletop (cx=31.5, cy=42.5)
    c.ellipse(32.0, 47.0, 5.2, 2.2, kur[1])
    c.rect(29, 42, 34, 47, kaw[0])
    c.vline(30, 43, 46, kaw[4])
    c.vline(31, 43, 46, kaw[3])
    c.vline(32, 43, 46, kaw[2])
    c.vline(33, 43, 46, kaw[1])
    # 3/4 elliptical carved bluestone tabletop (y=38..43)
    c.ellipse(31.5, 41.0, 6.4, 3.2, kaw[0])
    c.ellipse(31.5, 40.5, 5.5, 2.4, kaw[5])
    c.ellipse(31.0, 40.2, 4.2, 1.6, kaw[6])
    c.px(28, 40, kaw[7])
    c.px(29, 39, kaw[7])
    # Tiny celadon jade teapot & two tea cups on stone table
    c.rect(30, 38, 32, 40, mid[1])
    c.px(31, 38, tel[5])
    c.px(31, 39, tel[4])
    c.px(29, 39, tel[4])  # spout
    c.px(34, 40, cwh[5])  # cup 1
    c.px(28, 41, cwh[5])  # cup 2

    # --- Mid-Outer Columns (x=7..10, x=53..56) & Angled Crimson Balustrades ---
    # Left-back & Right-back side balustrades
    c.line(9, 39, 17, 33, dwd[0])
    c.line(9, 40, 17, 34, aka[4])
    c.line(9, 41, 17, 35, brk[2])
    c.line(46, 33, 54, 39, dwd[0])
    c.line(46, 34, 54, 40, aka[3])
    c.line(46, 35, 54, 41, brk[1])

    # Mid-left (x=7..9, y=24..43) & Mid-right (x=54..56, y=24..43) crimson columns
    for mx0, lit in ((7, True), (54, False)):
        # Carved stone drum base
        c.rect(mx0 - 1, 41, mx0 + 3, 44, stn[0])
        c.hline(mx0, mx0 + 2, 42, stn[5] if lit else stn[3])
        c.hline(mx0, mx0 + 2, 43, stn[3] if lit else kaw[2])
        # Crimson shaft
        c.rect(mx0, 23, mx0 + 2, 41, dwd[0])
        c.vline(mx0 + 1, 24, 40, aka[4] if lit else brk[3])
        if lit:
            c.vline(mx0 + 1, 27, 40, red[3])

    # Front-left & Front-right Angled Crimson Balustrades + Built-in Beauty Bench (미인고 난간)
    # Left-front railing from (9, 42) down-right to (18, 49)
    for dy, col_l, col_r in [
        (0, dwd[0], dwd[0]),
        (1, aka[5], aka[4]),
        (2, red[3], brk[3]),
        (3, dwd[1], dwd[1]),
        (4, brk[3], brk[2]),
        (5, dwd[0], dwd[0]),
    ]:
        c.line(9, 39 + dy, 18, 46 + dy, col_l)
        c.line(45, 46 + dy, 54, 39 + dy, col_r)
    # Open lattice cutouts along front-angled railings
    for step in (2, 5, 8):
        c.px(9 + step, 41 + (step * 7) // 9, flg[3])
        c.px(54 - step, 41 + (step * 7) // 9, flg[2])

    # --- Prominent Foreground Crimson Columns (x=17..20 and x=43..46, y=26..52) ---
    for fx, lit in ((17, True), (43, False)):
        # Stone drum pedestal base (주초석)
        c.rect(fx - 1, 49, fx + 4, 52, stn[0])
        c.hline(fx, fx + 3, 50, stn[6] if lit else stn[4])
        c.hline(fx, fx + 3, 51, stn[3] if lit else kaw[2])
        # Crimson column shaft
        c.rect(fx, 26, fx + 3, 49, dwd[0])
        c.vline(fx + 1, 27, 48, aka[5] if lit else aka[4])
        c.vline(fx + 2, 27, 48, red[2] if lit else brk[2])
        # Top under-eave shadow & green/gold Dougong bracket capital
        c.hline(fx, fx + 3, 27, dwd[1])
        c.hline(fx - 1, fx + 4, 26, mid[2])
        c.px(fx + 1, 26, org[4])

    # --- Under-Eave Decorative Architrave Beam (평방/창방 단청, y=24..27) ---
    c.rect(17, 25, 46, 27, dwd[0])
    c.hline(18, 45, 25, mid[3])
    c.hline(18, 45, 26, brk[2])
    for dx in (22, 27, 31, 36, 41):
        c.px(dx, 25, org[4])

    # --- Graceful Hexagonal Curved Wuxia Grey-Blue Tile Roof (청기와 육각 지붕, y=2..27) ---
    # Main roof silhouette polygon with upturned flying eave horns (비첨)
    roof_pts = [
        (31.5, 5.0),   # apex under finial
        (23.0, 12.0),  # upper-left concave curve
        (11.0, 18.0),
        (1.0, 20.0),   # far-left upturned flying eave tip!
        (6.0, 23.5),
        (16.0, 26.5),  # front-left hip horn
        (31.5, 25.5),  # front eave arch center
        (47.0, 26.5),  # front-right hip horn
        (57.0, 23.5),
        (62.0, 20.0),  # far-right upturned flying eave tip!
        (52.0, 18.0),
        (40.0, 12.0),  # upper-right concave curve
    ]
    c.poly(roof_pts, kaw[0])

    # Fill 3 visible hexagonal roof facets with directional 3/4 lighting:
    # 1) Left-front slope (brightest top-left sun)
    left_facet = [(31.5, 6.0), (23.0, 12.5), (11.0, 18.5), (3.0, 20.5), (7.0, 23.0), (16.5, 25.5), (31.5, 6.0)]
    c.poly(left_facet, kaw[5])
    # 2) Center-front wide trapezoidal curved slope (medium-bright)
    center_facet = [(31.5, 6.0), (16.5, 25.5), (31.5, 24.5), (46.5, 25.5)]
    c.poly(center_facet, kaw[4])
    # 3) Right-front slope (cool blue-grey shadow)
    right_facet = [(31.5, 6.0), (46.5, 25.5), (56.0, 23.0), (60.0, 20.5), (52.0, 18.5), (40.0, 12.5)]
    c.poly(right_facet, kaw[2])

    # Furrowed curved tile ribs (기와 골) radiating down each facet
    # Center facet ribs
    for rib_x in (20, 24, 28, 32, 36, 40, 44):
        top_x = 31 + (rib_x - 32) // 4
        c.line(top_x, 8, rib_x, 24, kaw[2] if rib_x >= 32 else kaw[3])
        if rib_x < 34:
            c.line(top_x + 1, 8, rib_x + 1, 24, kaw[6])
    # Left facet ribs (bright sunlit tile ridges)
    for lx_end, ly_end in [(6, 21), (10, 23), (14, 24)]:
        c.line(29, 8, lx_end, ly_end, kaw[6])
        c.line(29, 9, lx_end + 1, ly_end, kaw[4])
    # Right facet ribs (shaded tile ridges)
    for rx_end, ry_end in [(57, 21), (53, 23), (49, 24)]:
        c.line(34, 8, rx_end, ry_end, kaw[1])
        c.line(33, 8, rx_end - 1, ry_end, kaw[3])

    # Horizontal curved roof-tile courses (수키와/암키와 단차)
    for hy in (11, 15, 19, 22):
        for x in range(4, 60):
            if c.get_alpha(x, hy) == 255 and tuple(c.buf[hy, x]) != kaw[0]:
                if x < 24 and (x + hy) % 3 == 0:
                    c.px(x, hy, kaw[7])
                elif x > 40 and (x + hy) % 3 == 0:
                    c.px(x, hy, kaw[1])

    # Raised Hip Ridges (추녀마루: 4 prominent sweeping ridges from apex to eave horns)
    # Far-left ridge
    c.line(30, 6, 2, 20, kaw[6])
    c.line(30, 7, 3, 21, kaw[3])
    c.px(1, 19, kaw[7])  # upturned left flying horn finial
    c.px(2, 19, kaw[6])
    # Front-left hip ridge
    c.line(31, 6, 16, 26, kaw[7])
    c.line(32, 7, 17, 26, kaw[3])
    c.px(15, 25, kaw[7])
    c.px(16, 25, cwh[5])
    # Front-right hip ridge
    c.line(32, 6, 47, 26, kaw[5])
    c.line(31, 7, 46, 26, kaw[1])
    c.px(48, 25, kaw[5])
    # Far-right ridge
    c.line(33, 6, 61, 20, kaw[4])
    c.line(33, 7, 60, 21, kaw[1])
    c.px(62, 19, kaw[5])
    c.px(61, 19, kaw[4])

    # Front Eave Drip-Tile Rim (막새기와, y=24..26)
    for x in range(17, 47):
        ey = 25 if (x < 23 or x > 40) else 24
        c.px(x, ey, kaw[6] if (x % 2 == 0 and x < 36) else kaw[3])
        c.px(x, ey + 1, kaw[0])
    c.line(3, 21, 16, 26, kaw[0])
    c.line(4, 21, 16, 25, kaw[6])
    c.line(47, 26, 60, 21, kaw[0])
    c.line(47, 25, 59, 21, kaw[3])

    # --- Ornate Bronze & Ceramic Gourd Roof Finial (절병/보주, x=29..34, y=1..7) ---
    c.rect(29, 5, 34, 7, kaw[0])
    c.hline(30, 33, 6, kaw[6])
    c.rect(30, 2, 33, 5, dwd[0])
    c.px(31, 2, org[5])
    c.px(32, 2, org[4])
    c.px(31, 3, org[5])
    c.px(32, 3, org[3])
    c.px(31, 4, org[4])
    c.px(32, 4, org[2])
    c.px(31, 1, kaw[0])
    c.px(32, 1, kaw[0])

    return c


# ---------------------------------------------------------------------------
# 2. mu-w03-clf-brdg — 64x32px (4x2, Class A)
# 쇠사슬·널빤지 절벽 흔들 구름다리 구간 — Dramatic iron-chain and weathered plank
# suspension bridge spanning a mountain gorge.
# ---------------------------------------------------------------------------
def make_clf_brdg() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stl = R["steel"]
    kur = R["kuro"]
    stn = R["stone"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    red = R["red"]

    def chain_curve(x0: int, y0: int, x1: int, y1: int, sag: float, bright: bool = True) -> None:
        """Draw forged heavy iron catenary chain with alternating link highlights."""
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            yc = int(round(y0 * (1 - t) + y1 * t + sag * 4.0 * t * (1.0 - t)))
            # Dark iron link casing
            c.px(x, yc - 1, kur[0])
            c.px(x, yc + 1, kur[0])
            if (x - x0) % 3 == 0:
                c.px(x, yc, cwh[4] if bright else stl[4])
            elif (x - x0) % 3 == 1:
                c.px(x, yc, stl[5] if bright else stl[3])
                c.px(x, yc - 1, stl[2] if bright else kur[1])
            else:
                c.px(x, yc, kur[2])

    # --- Left & Right Cliff-Edge Granite Anchor Blocks (x=0..6 and x=57..63, y=12..29) ---
    for ax0, is_l in ((0, True), (57, False)):
        c.rect(ax0, 13, ax0 + 6, 28, kaw[0])
        # 3/4 top chiseled stone face (y=14..21)
        c.rect(ax0 + 1, 14, ax0 + 5, 21, stn[5] if is_l else stn[4])
        c.hline(ax0 + 1, ax0 + 5, 14, stn[6] if is_l else stn[5])
        # Front chiseled granite anchor face (y=22..27)
        c.rect(ax0 + 1, 22, ax0 + 5, 27, kaw[3] if is_l else kaw[2])
        c.hline(ax0 + 1, ax0 + 5, 28, kur[0])
        # Forged iron anchor ring bolt
        rx = ax0 + 4 if is_l else ax0 + 2
        c.rect(rx - 1, 17, rx + 1, 19, kur[0])
        c.px(rx, 18, stl[5])

    # --- Back Suspension Stanchions (x=4..6, x=31..33, x=57..59, y=2..16) ---
    for sx in (4, 31, 57):
        c.rect(sx, 2, sx + 2, 16, kur[0])
        c.vline(sx + 1, 3, 15, stl[4])
        c.px(sx + 1, 2, cwh[4])  # iron finial ball

    # Back Guardrail Iron Chains (sagging gracefully behind deck) + vertical hanger rods
    chain_curve(6, 4, 31, 5, sag=3.2, bright=False)
    chain_curve(33, 5, 57, 4, sag=3.2, bright=False)
    for hx in (12, 19, 25, 38, 44, 51):
        # Vertical iron hanger chain dropping to back deck edge
        t = (hx - 6) / 25.0 if hx < 31 else (hx - 33) / 24.0
        y_top = int(round(4.5 + 3.2 * 4.0 * t * (1.0 - t)))
        for hy in range(y_top + 1, 15):
            c.px(hx, hy, stl[2] if hy % 2 == 0 else kur[0])

    # --- Two Heavy Under-Deck Load-Bearing Iron Chains (spanning x=0..63) ---
    chain_curve(0, 15, 63, 15, sag=2.2, bright=False)
    chain_curve(0, 23, 63, 23, sag=2.4, bright=True)

    # --- 10 Weathered Timber Bridge Planks (x=7..56, sagging slightly in middle of gorge!) ---
    plank_specs = [
        (7, 4, 0, False),
        (12, 4, 1, False),
        (17, 4, 1, True),   # weathered chipped corner plank
        (22, 4, 2, False),
        (27, 4, 2, False),
        (33, 4, 2, True),   # slight gap at center span for dramatic suspension feel!
        (38, 4, 2, False),
        (43, 4, 1, False),
        (48, 4, 1, True),
        (53, 3, 0, False),
    ]
    for px0, pw, dy_sag, chipped in plank_specs:
        py_top = 13 + dy_sag
        py_front = 21 + dy_sag
        py_bot = 23 + dy_sag
        px1 = px0 + pw - 1

        # Darkwood plank outline
        c.rect(px0 - 1, py_top - 1, px1 + 1, py_bot + 1, dwd[0])
        # 3/4 Top weathered cedar/hardwood surface
        for y in range(py_top, py_front):
            for x in range(px0, px1 + 1):
                if x == px0:
                    col = ced[5] if y < py_top + 3 else ced[4]
                elif x == px1:
                    col = wod[3]
                else:
                    col = flw[4] if (x + y) % 3 != 0 else ced[3]
                c.px(x, y, col)
        # Top edge highlight
        c.hline(px0, px1 - 1, py_top, ced[5])
        # Front vertical plank end-grain thickness (2px tall)
        c.rect(px0, py_front, px1, py_bot, wod[2])
        c.hline(px0, px1 - 1, py_front, flw[3])
        c.px(px0, py_front, flw[4])
        # Iron staple clamps pinning plank to front & back load chains
        c.px(px0 + 1, py_top + 1, stl[4])
        c.px(px0 + 1, py_front - 1, stl[5])
        if chipped:
            c.px(px1, py_top, dwd[0])
            c.px(px0, py_bot, dwd[1])

    # --- Foreground Suspension Stanchions & Drooping Heavy Safety Chains ---
    for sx in (4, 31, 57):
        c.rect(sx, 10, sx + 2, 28, kur[0])
        c.vline(sx + 1, 11, 27, stl[5])
        c.px(sx + 1, 10, cwh[5])
        c.px(sx + 2, 12, stl[3])
        c.px(sx + 2, 20, stl[3])

    # Fluttering crimson warning silk cloth tied to front-left stanchion
    c.px(6, 13, red[4])
    c.px(7, 14, red[3])
    c.px(8, 15, red[4])
    c.px(7, 15, red[2])
    c.px(8, 16, red[2])
    c.px(9, 16, red[1])

    # Foreground bold catenary safety chains (upper + lower safety chain)
    chain_curve(6, 12, 31, 13, sag=3.6, bright=True)
    chain_curve(33, 13, 57, 12, sag=3.6, bright=True)
    chain_curve(6, 19, 31, 20, sag=2.5, bright=True)
    chain_curve(33, 20, 57, 19, sag=2.5, bright=True)

    return c


# ---------------------------------------------------------------------------
# 3. mu-w03-clf-pine — 64x64px (4x4, Class B)
# 절벽 바위 틈 굽은 고목 해송(클러스터) — Wind-sculpted cliffside pine clinging to
# grey rock with rich layered needle clusters.
# CRITICAL: Tiered horizontal multi-lobed pine needle pads + gnarled branches/bark,
# NEVER a smooth oval or round blob.
# ---------------------------------------------------------------------------
def make_clf_pine() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    kaw = R["kawara"]
    stn = R["stone"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    kur = R["kuro"]

    # Ground contact shadow beneath cliff crag base
    c.poly([(5, 57), (16, 62), (38, 62), (44, 57), (38, 52), (9, 52)], kur[0])

    # --- Striated Grey-Blue Cliff Outcrop Base (lower-left/center x=4..43, y=40..61) ---
    c.poly([(5, 55), (8, 44), (17, 40), (30, 42), (40, 48), (42, 56), (35, 61), (13, 61)], kaw[0])
    # Left & top 3/4 rock shelf facets (lit)
    c.poly([(9, 45), (17, 41), (29, 43), (24, 48), (11, 49)], stn[5])
    c.line(9, 45, 17, 41, kaw[7])
    c.line(17, 41, 27, 43, stn[6])
    # Vertical fractured front rock faces
    c.poly([(7, 54), (9, 46), (23, 48), (22, 59), (13, 60)], kaw[4])
    c.poly([(23, 48), (30, 44), (39, 49), (40, 55), (34, 60), (22, 59)], kaw[2])
    # Diagonal rock cleavage cracks & strata lines
    c.line(13, 48, 11, 58, kaw[1])
    c.line(14, 48, 12, 58, kaw[5])
    c.line(23, 48, 21, 59, kaw[0])
    c.line(31, 47, 29, 58, kaw[1])
    c.line(32, 47, 30, 57, kaw[3])
    # Lush cliff moss tucked onto horizontal rock ledges
    for mx, my, mc in [
        (11, 44, mos[4]), (12, 44, mos[5]), (13, 45, mos[3]), (14, 45, mos[4]),
        (26, 44, mos[3]), (27, 44, mos[4]), (28, 45, mos[2]),
        (34, 48, mos[3]), (35, 48, mos[4]), (36, 49, mos[2]),
        (8, 54, mos[2]), (9, 55, mos[3]),
    ]:
        c.px(mx, my, mc)

    def draw_gnarled_branch(pts: list[tuple[int, int]], radii: list[int]) -> None:
        """Draw tapered, scaly-bark ancient pine trunk/limb along polyline."""
        for idx in range(len(pts) - 1):
            x0, y0 = pts[idx]
            x1, y1 = pts[idx + 1]
            r0, r1 = radii[idx], radii[idx + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                cx = int(round(x0 + (x1 - x0) * t))
                cy = int(round(y0 + (y1 - y0) * t))
                rad = max(1, int(round(r0 + (r1 - r0) * t)))
                for dy in range(-rad, rad + 1):
                    for dx in range(-rad, rad + 1):
                        if dx * dx + dy * dy <= rad * rad + 1:
                            px_x, px_y = cx + dx, cy + dy
                            if dx == -rad or dx == rad or dy == -rad or dy == rad:
                                c.px(px_x, px_y, dwd[0])
                            else:
                                # Top-left sunlit scaly reddish-brown pine bark
                                if dx + dy <= -1:
                                    bcol = flw[4] if (px_x + px_y * 2) % 3 != 0 else cha[4]
                                elif dx + dy <= 1:
                                    bcol = wod[3] if (px_x * 2 + px_y) % 3 != 0 else dwd[3]
                                else:
                                    bcol = dwd[1] if (px_x + px_y) % 2 == 0 else dwd[2]
                                c.px(px_x, px_y, bcol)

    def draw_pine_pad(cx: int, cy: int, lobes: list[tuple[int, int, float, float]]) -> None:
        """Draw a horizontal multi-lobed pine needle cloud pad with serrated needle tufts.

        Each lobe is (dx, dy, rx, ry) with rx > ry for flat horizontal Huangshan pine strata.
        """
        pad_pts: set[tuple[int, int]] = set()
        # 1) Union of flattened horizontal sub-lobes
        for ldx, ldy, lrx, lry in lobes:
            lcx = cx + ldx
            lcy = cy + ldy
            for y in range(int(lcy - lry - 2), int(lcy + lry + 3)):
                for x in range(int(lcx - lrx - 3), int(lcx + lrx + 4)):
                    nx = (x - lcx) / lrx
                    ny = (y - lcy) / lry
                    if nx * nx + ny * ny <= 1.0:
                        if 0 <= x < c.w and 0 <= y < c.h:
                            pad_pts.add((x, y))

        # 2) Add crisp radiating 1-2px pine-needle spikes around upper/side perimeter (break any smooth curve!)
        spike_pts: set[tuple[int, int]] = set()
        for (x, y) in list(pad_pts):
            # Left/right horizontal needle fringe
            if (x - 1, y) not in pad_pts and (y * 3 + x) % 2 == 0:
                if 0 <= x - 1 < c.w:
                    spike_pts.add((x - 1, y))
                if (y + cx) % 3 == 0 and 0 <= x - 2 < c.w:
                    spike_pts.add((x - 2, y))
            if (x + 1, y) not in pad_pts and (y * 5 + x) % 2 == 0:
                if 0 <= x + 1 < c.w:
                    spike_pts.add((x + 1, y))
                if (y + cy) % 3 == 0 and 0 <= x + 2 < c.w:
                    spike_pts.add((x + 2, y))
            # Upper pine needle fan spikes
            if (x, y - 1) not in pad_pts and (x * 3 + y) % 3 != 0:
                if 0 <= y - 1 < c.h:
                    spike_pts.add((x, y - 1))
        pad_pts |= spike_pts

        if not pad_pts:
            return
        min_y = min(p[1] for p in pad_pts)
        max_y = max(p[1] for p in pad_pts)
        min_x = min(p[0] for p in pad_pts)
        max_x = max(p[0] for p in pad_pts)
        span_y = max(1, max_y - min_y)
        span_x = max(1, max_x - min_x)

        # 3) Dark non-black pine-needle outline around pad silhouette
        for (x, y) in pad_pts:
            is_edge = (
                (x - 1, y) not in pad_pts
                or (x + 1, y) not in pad_pts
                or (x, y - 1) not in pad_pts
                or (x, y + 1) not in pad_pts
            )
            if is_edge:
                # Top-left rim gets dark-green outline, bottom-right gets deepest pine shadow outline
                if (y - min_y) < span_y * 0.45 and (x - min_x) < span_x * 0.65:
                    c.px(x, y, fol[1])
                else:
                    c.px(x, y, fol[0])
            else:
                # Interior layered pine needle clusters (dappled fan pattern, top-left lit, bottom shelf dark)
                rel_y = (y - min_y) / span_y
                rel_x = (x - min_x) / span_x
                needle_hash = ((x * 7 + y * 13) % 5)
                if rel_y > 0.72:
                    col = fol[1] if needle_hash != 0 else fol[2]
                elif rel_y > 0.48:
                    col = fol[2] if (rel_x > 0.6 or needle_hash < 2) else fol[3]
                elif rel_y > 0.25:
                    if rel_x < 0.55 and needle_hash in (0, 1):
                        col = fol[4]
                    elif needle_hash == 4:
                        col = grn[3]
                    else:
                        col = fol[3]
                else:
                    # Sunlit upper needle crown fans
                    if rel_x < 0.65 and needle_hash in (0, 1, 2):
                        col = fol[5] if needle_hash != 0 else mid[5]
                    else:
                        col = fol[4]
                c.px(x, y, col)

        # 4) Stamp V-shaped crisp sunlit pine-needle cluster fans across each sub-lobe crest
        for ldx, ldy, lrx, _lry in lobes:
            fcx = int(cx + ldx - 1)
            fcy = int(cy + ldy - 1)
            for ox, oy, hc in [
                (0, -1, fol[6]), (-1, -1, fol[5]), (1, -1, fol[5]),
                (-2, 0, mid[5]), (0, 0, fol[4]), (2, 0, fol[4]),
                (-1, 1, fol[2]), (1, 1, fol[1]),  # deep pocket shadow directly beneath needle tuft!
            ]:
                if (fcx + ox, fcy + oy) in pad_pts:
                    c.px(fcx + ox, fcy + oy, hc)
            if lrx >= 6.0 and (fcx + 3, fcy) in pad_pts:
                c.px(fcx + 3, fcy - 1, fol[5])
                c.px(fcx + 3, fcy + 1, fol[1])

    # --- Back Foliage Tier first (behind upper trunk) ---
    draw_pine_pad(14, 24, [(-5, 1, 5.5, 2.3), (1, -1, 6.5, 2.5), (7, 1, 5.0, 2.2)])

    # --- Clinging Pine Roots gripping cliff rock fissures ---
    draw_gnarled_branch([(19, 45), (14, 50), (11, 56)], [2, 1, 1])
    draw_gnarled_branch([(22, 45), (26, 50), (31, 54), (34, 58)], [2, 2, 1, 1])
    draw_gnarled_branch([(20, 46), (20, 53), (18, 58)], [2, 1, 1])

    # --- Main Windswept S-Curved Ancient Trunk & Exposed Boughs ---
    # Trunk rises from rock cleft (21, 45), bends left to (15, 34), sweeps boldly right to (28, 24) & (39, 20)
    draw_gnarled_branch(
        [(21, 45), (16, 38), (15, 32), (21, 25), (30, 22), (39, 19)],
        [4, 3, 3, 3, 2, 2],
    )
    # Upper crown bough fork reaching up-left to (22, 12)
    draw_gnarled_branch([(23, 24), (25, 17), (21, 12)], [2, 2, 1])
    # Dramatic cascading cliff-overhang limb (현애지) sweeping far right over the abyss!
    draw_gnarled_branch([(28, 23), (36, 28), (45, 31), (52, 36)], [2, 2, 2, 1])
    # Mid-right horizontal bough to upper-right pad
    draw_gnarled_branch([(35, 20), (44, 23), (50, 25)], [2, 1, 1])
    # Lower-left twisted side branch
    draw_gnarled_branch([(16, 35), (11, 35), (9, 42)], [2, 1, 1])
    # Pale bleached deadwood Jin spur (고사목 사리) jutting at trunk bend
    c.line(15, 30, 11, 27, dwd[0])
    c.line(15, 31, 12, 28, ced[5])
    c.px(11, 28, ced[6])

    # --- Layered Horizontal Multi-Lobed Pine Needle Pads (leaving gnarled trunk bends clearly exposed!) ---
    # Upper-left main crown tier
    draw_pine_pad(22, 10, [(-8, 1, 6.2, 2.5), (0, -1, 7.5, 2.8), (8, 1, 6.5, 2.4), (-3, 3, 5.5, 2.0)])
    # Upper-right wind-swept crown tier
    draw_pine_pad(41, 15, [(-6, 0, 5.8, 2.3), (1, -1, 6.8, 2.6), (8, 1, 5.5, 2.2)])
    # Mid-right shelf pad
    draw_pine_pad(49, 25, [(-6, 0, 5.8, 2.3), (1, -1, 6.5, 2.5), (7, 1, 5.2, 2.1)])
    # Front-left mid-lower pad (positioned left of main trunk S-bend so bark stays visible at x=16..32!)
    draw_pine_pad(11, 34, [(-4, 1, 4.8, 2.1), (2, 0, 5.5, 2.3)])
    # Far-right dramatic lower cliff-cascade pad (hanging below y=33 over empty cliff air!)
    draw_pine_pad(50, 37, [(-6, -1, 5.5, 2.2), (1, 0, 6.8, 2.6), (7, 2, 5.2, 2.2), (-2, 2, 5.0, 2.0)])
    # Small bonsai accent tuft near rock cleft on lower-left
    draw_pine_pad(9, 43, [(-2, 0, 3.8, 1.8), (3, 1, 3.5, 1.7)])

    return c


# ---------------------------------------------------------------------------
# 4. mu-w03-clf-rock — 48x64px (3x4, Class B)
# 칼로 벤 듯한 기암 절벽 바위 기둥 — Tall striated grey-blue mountain monolith
# streaked with moss and pine roots.
# ---------------------------------------------------------------------------
def make_clf_rock() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    kaw = R["kawara"]
    stn = R["stone"]
    til = R["tile"]
    mos = R["moss"]
    mid = R["midori"]
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    kur = R["kuro"]

    # Ground contact shadow
    c.poly([(4, 57), (14, 62), (38, 62), (44, 56), (39, 51), (8, 51)], kur[0])

    # --- Main Sword-Cleaved Central Monolith Spire (x=10..33, y=3..59) ---
    c.poly([(11, 57), (12, 11), (19, 3), (28, 6), (32, 16), (33, 58), (22, 60)], kaw[0])

    # 1) Chiseled 3/4 Sloped Apex Top Plane (y=4..13, bright sunlit top-left bevel)
    c.poly([(13, 11), (19, 4), (27, 7), (23, 13)], kaw[6])
    c.line(13, 11, 19, 4, kaw[7])
    c.line(19, 4, 26, 7, stn[6])
    c.poly([(23, 13), (27, 7), (31, 15), (27, 16)], kaw[4])

    # 2) Sunlit Left Vertical Blade Facet (x=12..22, y=12..58)
    c.poly([(13, 12), (22, 13), (21, 58), (12, 56)], kaw[5])
    # Vertical & steep diagonal strata striations on sunlit left facet
    for sx_top, sx_bot, scol in [(15, 14, kaw[6]), (16, 15, kaw[7]), (19, 18, kaw[3]), (20, 19, kaw[6])]:
        c.line(sx_top, 13, sx_bot, 56, scol)
    # Sharp horizontal/diagonal sword-cut rock step shelves along left pillar
    for sy in (21, 33, 45):
        c.line(13, sy, 21, sy + 2, kaw[1])
        c.line(13, sy + 1, 21, sy + 3, kaw[7])

    # 3) Deep Shaded Right Vertical Cleavage Facet of Main Spire (x=22..32, y=14..58)
    c.poly([(22, 13), (31, 16), (32, 57), (21, 58)], kaw[2])
    c.vline(22, 13, 58, kaw[3])  # crisp central vertical arête ridge!
    c.vline(21, 13, 57, kaw[6])
    for sy in (19, 28, 39):
        c.line(23, sy, 31, sy - 3, kaw[0])
        c.line(23, sy + 1, 31, sy - 2, til[2])

    # --- Secondary Right Stepped Cliff Pinnacle (x=27..42, y=18..58) ---
    c.poly([(27, 58), (28, 22), (34, 18), (41, 21), (42, 55), (35, 60)], kaw[0])
    # 3/4 Top Ledge of Right Pinnacle (y=19..24)
    c.poly([(29, 22), (34, 19), (40, 21), (35, 25)], kaw[5])
    c.line(29, 22, 34, 19, kaw[7])
    # Front-left lit face of right pinnacle (x=29..35)
    c.poly([(29, 23), (35, 25), (34, 59), (28, 57)], kaw[3])
    # Far-right shadow face (x=35..41)
    c.poly([(35, 25), (41, 22), (41, 54), (34, 59)], kaw[1])
    c.vline(35, 25, 58, kaw[4])
    c.line(36, 35, 41, 32, kaw[0])
    c.line(36, 46, 41, 43, kaw[0])

    # --- Foreground Lower-Left Angular Spur Boulder (x=5..19, y=37..59) ---
    c.poly([(5, 55), (6, 41), (12, 37), (19, 40), (19, 58), (11, 60)], kaw[0])
    # 3/4 Flat Top Shelf (y=38..43)
    c.poly([(7, 41), (12, 38), (18, 40), (13, 44)], stn[6])
    # Left lit face & right shaded face of spur
    c.poly([(7, 42), (13, 44), (12, 59), (6, 54)], kaw[4])
    c.poly([(13, 44), (18, 41), (18, 57), (12, 59)], kaw[2])
    c.vline(13, 44, 58, kaw[5])

    #Foreground small wedged talus rock at center-front base (x=19..30, y=50..61)
    c.poly([(19, 59), (20, 52), (25, 50), (30, 53), (29, 60)], kaw[0])
    c.poly([(21, 52), (25, 51), (29, 53), (25, 55)], stn[5])
    c.poly([(21, 53), (25, 55), (25, 59), (20, 58)], kaw[3])
    c.poly([(25, 55), (29, 54), (28, 59), (25, 59)], kaw[1])

    # --- Clinging Gnarled Pine Roots snaking down rock crevices ---
    # Root emerging from high crack at (22, 26) creeping down main fissure
    for rx, ry, rc in [
        (22, 25, dwd[1]), (22, 26, flw[3]), (23, 27, wod[3]), (23, 28, flw[4]),
        (22, 29, wod[2]), (21, 30, flw[3]), (21, 31, dwd[2]), (22, 32, wod[3]),
        (23, 33, dwd[1]), (24, 34, wod[2]), (24, 35, dwd[1]),
        # Lower thick root gripping over foreground spur & central crack
        (19, 39, dwd[1]), (18, 40, flw[4]), (18, 41, wod[3]), (19, 42, flw[3]),
        (19, 43, wod[2]), (20, 44, flw[3]), (20, 45, wod[2]), (20, 46, dwd[2]),
        (19, 47, wod[3]), (18, 48, dwd[1]), (17, 49, dwd[1]),
        (21, 45, wod[2]), (22, 46, dwd[2]), (23, 47, dwd[1]),
    ]:
        c.px(rx, ry, rc)

    # --- Vertical & Ledge Mountain Moss Streaks (이끼 줄기) ---
    moss_clusters = [
        # Apex & high ledges
        (18, 6, mos[4]), (19, 6, mos[5]), (20, 7, mos[3]), (21, 8, mos[2]),
        (14, 21, mos[3]), (15, 22, mos[4]), (16, 22, mos[3]), (16, 23, mos[2]),
        # Right pinnacle shelf & streaking down damp vertical seam
        (32, 20, mos[4]), (33, 20, mos[5]), (34, 21, mos[4]), (35, 21, mos[3]),
        (33, 22, mid[4]), (31, 24, mos[3]), (28, 26, mos[2]), (28, 27, mos[3]),
        (28, 28, mos[2]), (27, 29, mos[1]), (28, 30, mos[2]),
        # Lower-left spur shelf & base moss
        (10, 39, mos[4]), (11, 39, mos[5]), (12, 40, mid[4]), (13, 40, mos[3]),
        (9, 41, mos[3]), (10, 42, mos[2]),
        (23, 52, mos[4]), (24, 52, mos[3]), (36, 56, mos[2]), (37, 57, mos[3]),
    ]
    for mx, my, mc in moss_clusters:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 5. mu-w03-clf-rail — 48x32px (3x2, Class A)
# 산길 절벽 가장자리 쇠사슬 석주 난간 — Carved granite cliffside bollards linked
# by drooping heavy iron safety chains.
# ---------------------------------------------------------------------------
def make_clf_rail() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    kaw = R["kawara"]
    stl = R["steel"]
    kur = R["kuro"]
    cwh = R["coolwhite"]
    mos = R["moss"]

    # Ground contact shadow along cliff-edge curb
    c.rect(2, 28, 45, 29, kur[0])
    c.hline(4, 43, 30, kur[1])

    # --- Continuous Chiseled Granite Cliff-Curb Sill (x=2..45, y=23..28) ---
    c.rect(2, 23, 45, 28, kaw[0])
    # 3/4 Top flat sill ledge (y=24..25)
    c.hline(3, 44, 24, stn[5])
    c.hline(3, 44, 25, stn[4])
    # Front vertical curb face (y=26..27) with block seams & moss flecks
    c.hline(3, 44, 26, stn[3])
    c.hline(3, 44, 27, kaw[2])
    for jx in (15, 32):
        c.vline(jx, 24, 27, kaw[1])
        c.px(jx + 1, 24, stn[6])
    for mx, my, mc in [(14, 27, mos[3]), (15, 27, mos[2]), (31, 27, mos[2]), (33, 27, mos[3]), (43, 27, mos[2])]:
        c.px(mx, my, mc)

    def draw_bollard(bx: int) -> None:
        """Draw a carved 8px-wide 3/4 granite cliff bollard (x=bx..bx+7, y=4..26)."""
        # Plinth collar at base of bollard (x=bx-1..bx+8, y=22..26)
        c.rect(bx - 1, 22, bx + 8, 26, kaw[0])
        c.hline(bx, bx + 7, 23, stn[5])
        c.hline(bx, bx + 7, 24, stn[3])
        c.hline(bx, bx + 7, 25, kaw[2])

        # Vertical square granite shaft (x=bx..bx+7, y=10..22)
        c.rect(bx, 10, bx + 7, 22, kaw[0])
        # Left lit bevel + front chiseled face + right shadow bevel
        c.vline(bx + 1, 11, 21, stn[6])
        c.vline(bx + 2, 11, 21, stn[4])
        c.vline(bx + 3, 11, 21, stn[4])
        c.vline(bx + 4, 11, 21, stn[3])
        c.vline(bx + 5, 11, 21, kaw[3])
        c.vline(bx + 6, 11, 21, kaw[2])
        # Recessed carved vertical panel line in middle
        c.vline(bx + 3, 13, 19, kaw[2])
        c.vline(bx + 4, 13, 19, stn[5])

        # Neck moulding groove at y=10
        c.hline(bx + 1, bx + 6, 10, kaw[1])

        # Carved Lotus/Pyramidal Finial Cap (보주 두부, x=bx-1..bx+8, y=4..9)
        c.rect(bx - 1, 6, bx + 8, 9, kaw[0])
        c.hline(bx, bx + 7, 7, stn[6])
        c.hline(bx, bx + 7, 8, stn[4])
        c.px(bx + 7, 8, kaw[2])
        # Top cap crown (y=4..6)
        c.rect(bx + 1, 4, bx + 6, 6, kaw[0])
        c.hline(bx + 2, bx + 5, 5, stn[6])
        c.px(bx + 2, 5, cwh[5])
        c.hline(bx + 2, bx + 5, 6, stn[5])

        # Heavy Forged Iron Side Rings at y=13 and y=19
        for ry in (13, 19):
            c.px(bx, ry, kur[0])
            c.px(bx + 1, ry, stl[5])
            c.px(bx + 7, ry, kur[0])
            c.px(bx + 6, ry, stl[3])

    # Three Granite Bollards: Left (x=3..10), Center (x=20..27), Right (x=37..44)
    for bx0 in (3, 20, 37):
        draw_bollard(bx0)

    # --- Double-Tier Heavy Drooping Forged Iron Safety Chains Between Bollards ---
    def draw_heavy_span(x0: int, x1: int, y_anchor: int, sag: float) -> None:
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            t = (x - x0) / span
            yc = int(round(y_anchor + sag * 4.0 * t * (1.0 - t)))
            # Soft shadow on sill below chain
            c.px(x, 24, stn[3])
            #Thick 3px chain link cross-section with specular metallic link pattern
            c.px(x, yc - 1, kur[0])
            c.px(x, yc + 1, kur[0])
            phase = (x - x0) % 3
            if phase == 0:
                c.px(x, yc, cwh[4])
                c.px(x, yc - 1, stl[3])
            elif phase == 1:
                c.px(x, yc, stl[5])
            else:
                c.px(x, yc, kur[2])

    # Span 1 (x=11..19) and Span 2 (x=28..36)
    for sx0, sx1 in ((11, 19), (28, 36)):
        draw_heavy_span(sx0, sx1, y_anchor=13, sag=3.2)
        draw_heavy_span(sx0, sx1, y_anchor=19, sag=2.4)

    return c


# ---------------------------------------------------------------------------
# 6. mu-w03-clf-shrn — 32x48px (2x3, Class A)
# 산신 모신 작은 돌 감실 사당·향 — Mossy carved stone mountain-spirit wayside
# shrine with red ribbon and incense.
# ---------------------------------------------------------------------------
def make_clf_shrn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    stn = R["stone"]
    kaw = R["kawara"]
    ink = R["ink"]
    mos = R["moss"]
    mid = R["midori"]
    red = R["red"]
    aka = R["aka"]
    org = R["orange"]
    cwh = R["coolwhite"]
    whi = R["white"]
    kur = R["kuro"]
    dwd = R["darkwood"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 13.5, 2.8, kur[0])
    c.hline(5, 26, 46, kur[1])

    # --- Lower Mossy Granite Plinth Pedestal (x=3..28, y=33..44) ---
    c.rect(3, 34, 28, 44, kaw[0])
    c.px(3, 34, None)
    c.px(28, 34, None)
    # 3/4 Top Offering Table Ledge (y=34..37)
    c.rect(4, 34, 27, 37, stn[5])
    c.hline(5, 25, 34, stn[6])
    c.vline(4, 35, 37, stn[6])
    # Front Carved Pedestal Apron (y=38..43) with recessed lotus panel
    c.rect(4, 38, 27, 43, stn[3])
    c.vline(4, 38, 43, stn[4])
    c.vline(27, 38, 43, kaw[2])
    c.rect(7, 39, 24, 42, kaw[2])
    c.hline(8, 23, 40, stn[4])
    c.hline(4, 27, 43, kaw[1])
    # Mossy tufts creeping up base corners
    for mx, my, mc in [
        (4, 42, mos[3]), (5, 42, mos[4]), (5, 43, mos[2]), (6, 43, mos[3]),
        (25, 43, mos[2]), (26, 42, mos[3]), (27, 42, mos[2]), (26, 37, mos[3]),
    ]:
        c.px(mx, my, mc)

    # --- Carved Stone Shrine Alcove Body (감실 몸체, x=6..25, y=16..35) ---
    c.rect(6, 16, 25, 35, kaw[0])
    # Left Stone Pillar (x=7..9) & Right Stone Pillar (x=22..24)
    c.rect(7, 17, 9, 34, stn[5])
    c.vline(7, 17, 34, stn[6])
    c.vline(9, 17, 34, stn[3])
    c.rect(22, 17, 24, 34, stn[3])
    c.vline(24, 17, 34, kaw[2])

    # Deep Arched Inner Sanctuary Niche (x=10..21, y=18..34)
    c.rect(10, 18, 21, 34, ink[0])
    c.px(10, 18, stn[3])
    c.px(21, 18, kaw[2])
    c.hline(11, 20, 18, kaw[1])
    # Miniature Carved Stone Mountain-Spirit Deity Figure inside Niche (산신 석상, x=13..18, y=21..32)
    c.ellipse(15.5, 22.5, 2.2, 2.0, stn[4])  # head + halo rim
    c.px(15, 20, org[4])  # faint warm gold spirit mark above head
    c.px(16, 20, org[3])
    c.px(15, 22, stn[6])
    c.rect(13, 25, 18, 32, stn[3])  # seated robes
    c.vline(14, 25, 31, stn[5])
    c.vline(15, 25, 31, stn[4])
    c.vline(17, 26, 31, kaw[2])
    c.hline(12, 19, 32, stn[4])  # lotus seat

    # --- Heavy Carved Stone Gable-Hip Roof (석조 사당 지붕, x=1..30, y=4..18) ---
    roof_pts = [
        (15.5, 5.0),
        (9.0, 10.0),
        (1.0, 14.5),   # upturned left stone eave
        (4.0, 17.5),
        (27.0, 17.5),
        (30.0, 14.5),  # upturned right stone eave
        (22.0, 10.0),
    ]
    c.poly(roof_pts, kaw[0])
    # Left sunlit stone roof slope
    c.poly([(15.5, 6.0), (9.5, 10.5), (3.0, 14.5), (5.0, 16.5), (15.5, 16.5)], kaw[5])
    # Right shaded stone roof slope
    c.poly([(15.5, 6.0), (15.5, 16.5), (26.0, 16.5), (28.0, 14.5), (21.5, 10.5)], kaw[3])
    # Carved stone tile ribs & hip ridges
    for rx in (7, 10, 13):
        c.line(15, 7, rx, 16, kaw[6])
    for rx in (18, 21, 24):
        c.line(16, 7, rx, 16, kaw[2])
    c.line(15, 6, 2, 14, kaw[7])
    c.line(16, 6, 29, 14, kaw[4])
    c.hline(5, 15, 16, kaw[6])
    c.hline(16, 26, 16, kaw[4])

    # Carved Stone Jewel Finial (보주, x=14..17, y=3..6)
    c.rect(14, 3, 17, 6, kaw[0])
    c.px(15, 4, stn[6])
    c.px(16, 4, stn[4])
    c.px(15, 5, stn[5])
    c.px(16, 5, stn[3])

    # Lush Mountain Moss Patch blanketing right & upper roof slope
    for mx, my, mc in [
        (18, 9, mos[4]), (19, 9, mos[5]), (20, 10, mos[4]), (21, 10, mos[3]),
        (19, 11, mid[4]), (20, 11, mos[3]), (22, 11, mos[4]), (23, 12, mos[3]),
        (24, 12, mos[2]), (7, 13, mos[4]), (8, 13, mos[5]), (8, 14, mos[3]),
    ]:
        c.px(mx, my, mc)

    # --- Sacred Crimson Silk Ribbon Garland & Tied Fluttering Tails (홍포 매듭, y=17..28) ---
    # Draped red cloth swags under eave lintel
    c.hline(6, 25, 17, red[0])
    c.hline(7, 24, 18, red[3])
    c.px(8, 18, red[4])
    c.px(9, 18, red[4])
    c.px(15, 19, red[3])
    c.px(16, 19, red[2])
    # Knot bow & twin fluttering crimson tails on left pillar (x=4..7, y=18..28)
    c.rect(5, 18, 7, 20, red[1])
    c.px(6, 18, red[4])
    c.px(6, 19, org[4])  # auspicious gold thread knot center
    for tx, ty, tc in [
        (5, 21, red[4]), (6, 21, red[2]),
        (4, 22, red[4]), (5, 22, red[3]),
        (4, 23, red[3]), (6, 23, red[2]),
        (3, 24, red[4]), (4, 24, red[2]), (6, 24, red[3]),
        (3, 25, red[3]), (6, 25, red[1]),
        (2, 26, red[2]), (3, 26, red[1]),
    ]:
        c.px(tx, ty, tc)

    # --- Foreground Stone/Bronze Incense Censer, Glowing Sticks & Offerings (y=24..36) ---
    # Small offering fruit (tangerine) on left & porcelain wine cup on right
    c.rect(9, 33, 11, 35, dwd[0])
    c.px(10, 34, org[5])
    c.px(10, 33, mid[4])
    c.rect(20, 33, 22, 35, kaw[1])
    c.px(21, 34, whi[6])

    # Bronze/stone censer bowl at center-front (x=13..18, y=32..36)
    c.rect(13, 32, 18, 36, dwd[0])
    c.hline(14, 17, 33, org[4])
    c.hline(14, 17, 34, aka[4])
    c.hline(14, 17, 35, aka[2])
    # Two upright incense sticks + glowing ember tips (y=29..32)
    c.vline(15, 30, 32, aka[5])
    c.vline(16, 31, 32, aka[4])
    c.px(15, 29, org[5])  # bright glowing incense ember 1
    c.px(16, 30, red[4])  # glowing ember 2
    # Crisp 1px binary-alpha wisps of curling pale incense smoke
    for sx, sy, sc in [(15, 27, cwh[4]), (14, 26, cwh[5]), (15, 24, whi[6]), (16, 23, cwh[4])]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 7. mu-w03-clf-sign — 32x48px (2x3, Class A)
# 절벽 협곡 나무 이정표·붉은 매듭 — Weathered mountain trail signpost tied with
# fluttering crimson prayer ribbons.
# ---------------------------------------------------------------------------
def make_clf_sign() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    stn = R["stone"]
    kaw = R["kawara"]
    mos = R["moss"]
    soi = R["soil"]
    red = R["red"]
    org = R["orange"]
    kur = R["kuro"]

    # Ground contact shadow
    c.ellipse(15.5, 44.0, 11.5, 2.5, kur[0])
    c.hline(6, 24, 46, kur[1])

    # --- Rocky Cairn Base Bracing the Post (돌무더기 받침, x=5..26, y=35..45) ---
    c.ellipse(15.5, 42.5, 10.5, 3.0, soi[0])
    c.ellipse(15.5, 42.0, 9.5, 2.2, soi[2])

    # Back cairn stones
    c.ellipse(11.0, 38.5, 4.2, 2.8, kaw[0])
    c.ellipse(11.0, 38.2, 3.2, 1.9, stn[4])
    c.px(10, 37, stn[6])
    c.ellipse(20.5, 39.0, 4.0, 2.6, kaw[0])
    c.ellipse(20.5, 38.7, 3.0, 1.8, kaw[3])

    # --- Main Vertical Weathered Cedar Timber Post (x=13..18, y=6..42) ---
    c.rect(13, 6, 18, 42, dwd[0])
    for y in range(7, 42):
        c.px(14, y, ced[5] if y % 7 != 0 else ced[4])  # top-left sunlit weathered edge
        c.px(15, y, flw[4] if (y % 5) != 0 else wod[3])
        c.px(16, y, flw[3] if (y % 4) != 0 else wod[2])
        c.px(17, y, wod[2])

    # Foreground wedged cairn stones & moss tufts overlapping post base (y=38..45)
    # Left-front boulder
    c.poly([(6, 43), (7, 39), (11, 38), (15, 41), (14, 44), (8, 44)], kaw[0])
    c.poly([(8, 40), (11, 39), (14, 41), (11, 42)], stn[5])
    c.hline(9, 11, 39, stn[6])
    c.poly([(8, 41), (14, 42), (13, 43), (7, 43)], kaw[3])
    # Right-front boulder
    c.poly([(14, 44), (15, 40), (20, 39), (24, 41), (24, 44), (17, 45)], kaw[0])
    c.poly([(16, 40), (20, 40), (22, 41), (18, 42)], stn[4])
    c.poly([(16, 42), (23, 42), (23, 43), (16, 44)], kaw[2])
    # Moss tufts on cairn
    for mx, my, mc in [(8, 39, mos[4]), (9, 40, mos[3]), (19, 39, mos[3]), (20, 40, mos[4]), (14, 43, mos[2])]:
        c.px(mx, my, mc)

    # --- Small Pitched Wooden Weather-Hood Cap at Post Apex (x=9..22, y=3..9) ---
    c.poly([(15.5, 3.0), (9.0, 7.5), (10.0, 9.0), (21.0, 9.0), (22.0, 7.5)], dwd[0])
    c.poly([(15.5, 4.0), (10.0, 7.5), (15.5, 7.5)], ced[5])
    c.poly([(15.5, 4.0), (15.5, 7.5), (21.0, 7.5)], flw[3])
    c.line(15, 4, 10, 7, ced[6])
    c.hline(11, 20, 8, wod[1])  # under-hood shadow on post

    # --- Upper Directional Board Pointing RIGHT (x=11..29, y=11..17) ---
    c.poly([(11, 11), (26, 11), (29, 14), (26, 17), (11, 17)], dwd[0])
    # 3/4 Top plank edge (y=12)
    c.hline(12, 26, 12, ced[6])
    c.px(27, 13, ced[5])
    # Plank front face (y=13..16)
    c.rect(12, 13, 26, 16, flw[4])
    c.px(27, 14, flw[4])
    c.px(28, 14, flw[3])
    c.px(27, 15, flw[3])
    c.hline(12, 25, 16, flw[2])
    # Wood peg tenon + brushed dark calligraphy marks ("운해/절벽")
    c.px(15, 14, cha[6])
    for cx_m, cy_m in [(18, 13), (18, 14), (19, 14), (21, 13), (21, 15), (22, 14), (24, 13), (24, 14), (24, 15)]:
        c.px(cx_m, cy_m, dwd[1])

    # --- Lower Directional Board Pointing LEFT (x=2..20, y=19..25) ---
    c.poly([(5, 19), (20, 19), (20, 25), (5, 25), (2, 22)], dwd[0])
    # 3/4 Top plank edge (y=20)
    c.hline(5, 19, 20, ced[5])
    c.px(4, 21, ced[6])
    # Plank front face (y=21..24)
    c.rect(5, 21, 19, 24, ced[3])
    c.px(4, 22, ced[4])
    c.px(3, 22, ced[4])
    c.px(4, 23, ced[3])
    c.hline(5, 19, 24, wod[2])
    c.px(16, 22, cha[5])
    for cx_m, cy_m in [(7, 21), (7, 22), (8, 22), (10, 21), (10, 23), (11, 22), (13, 21), (13, 22)]:
        c.px(cx_m, cy_m, dwd[1])

    # --- Auspicious Wuxia Crimson Silk Knot & Wind-Fluttering Prayer Ribbons ---
    # 1) Small crimson prayer ribbon tied near tip of upper-right board (x=23..28, y=16..23)
    c.rect(23, 16, 24, 18, red[1])
    c.px(23, 16, red[4])
    for rx, ry, rc in [
        (24, 18, red[3]), (25, 19, red[4]), (26, 20, red[3]),
        (27, 21, red[4]), (28, 21, red[2]),
        (23, 19, red[2]), (24, 20, red[1]), (25, 21, red[2]),
    ]:
        c.px(rx, ry, rc)

    # 2) Ornamental Chinese Diamond Knot (붉은 동심결 매듭) wrapped around post at y=26..30
    c.rect(12, 26, 19, 30, red[0])
    c.rect(13, 27, 18, 29, red[3])
    c.px(14, 27, red[4])
    c.px(15, 27, red[5])
    c.px(15, 28, org[5])  # gold brocade center bead
    c.px(16, 28, org[4])
    # Twin long crimson silk ribbons streaming right in the cliff wind (x=17..29, y=28..37)
    ribbon_pixels = [
        # Upper streaming tail
        (19, 28, red[4]), (20, 28, red[3]), (21, 29, red[4]), (22, 29, red[4]),
        (23, 30, red[3]), (24, 30, red[4]), (25, 29, red[4]), (26, 29, red[3]),
        (27, 30, red[2]), (28, 30, red[1]),
        (19, 29, red[1]), (21, 30, red[1]), (24, 31, red[1]),
        # Lower streaming tail
        (18, 30, red[3]), (19, 31, red[4]), (20, 32, red[3]), (21, 33, red[4]),
        (22, 33, red[3]), (23, 34, red[4]), (24, 35, red[3]), (25, 35, red[2]),
        (26, 36, red[1]),
        (18, 31, red[1]), (20, 33, red[1]), (22, 34, red[1]),
    ]
    for rx, ry, rc in ribbon_pixels:
        c.px(rx, ry, rc)

    return c


# ---------------------------------------------------------------------------
# 8. mu-w03-clf-camp — 48x32px (3x2, Class A)
# 강호 협객 산길 야영 천막·모닥불 — Compact canvas traveler lean-to beside a
# stone-ringed campfire and iron kettle.
# ---------------------------------------------------------------------------
def make_clf_camp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    ced = R["cedar"]
    cha = R["cha"]
    kin = R["kinari"]
    crm = R["cream"]
    strw = R["straw"]
    stn = R["stone"]
    kaw = R["kawara"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    org = R["orange"]
    aka = R["aka"]
    whi = R["white"]
    cwh = R["coolwhite"]
    mid = R["midori"]
    soi = R["soil"]

    # Ground contact shadow under lean-to tent & stone campfire ring
    c.poly([(3, 25), (10, 29), (28, 29), (29, 23), (24, 18), (5, 19)], kur[0])
    c.ellipse(37.5, 26.0, 8.2, 4.2, kur[0])

    # ===================================================================
    # LEFT: Compact Wanderer's Canvas Lean-To Shelter (x=1..29, y=4..29)
    # ===================================================================
    # Sheltered Ground Straw Mat / Bedroll inside Lean-To (x=6..26, y=17..28)
    c.poly([(6, 24), (11, 28), (27, 25), (23, 18), (9, 19)], dwd[0])
    c.poly([(7, 24), (11, 27), (26, 24), (22, 19), (10, 20)], dwd[2])
    # Rolled woven straw sleeping mat inside shelter (x=9..22, y=21..26)
    c.poly([(9, 24), (12, 26), (22, 24), (19, 21)], cha[2])
    c.line(10, 24, 20, 22, cha[5])
    c.line(11, 25, 21, 23, cha[4])
    # Rolled pillow end on left
    c.ellipse(11.0, 24.0, 2.0, 1.5, red[2])
    c.px(11, 23, red[4])

    # Wanderer's Scabbarded Jian Sword resting ready beside bedroll (x=13..25, y=23..27)
    c.line(13, 26, 24, 23, dwd[0])
    c.line(14, 25, 23, 23, mid[3])  # jade-green lacquered scabbard
    c.px(23, 23, org[5])            # brass crossguard facing fire
    c.px(24, 22, cha[6])            # wrapped sword hilt
    c.px(25, 22, org[4])            # brass pommel
    c.px(25, 23, red[3])            # crimson sword-knot tassel
    c.px(25, 24, red[2])

    # Back-Right & Front-Left Sloped Canvas Roof Sheet (3/4 lean-to pitched back-left!)
    # Ridge runs from front-left pole apex (8, 8) up-right to back-right pole apex (24, 5)
    # Back ground hem runs from (3, 21) to (19, 17)
    canvas_pts = [(8, 8), (24, 5), (26, 15), (19, 18), (6, 24), (3, 20)]
    c.poly(canvas_pts, dwd[0])
    # Upper-left sunlit oiled hemp canvas roof plane
    roof_inner = [(8, 9), (23, 6), (18, 17), (4, 20)]
    c.poly(roof_inner, kin[4])
    # Top-left bright ridge highlight & woven canvas panel seams
    c.line(8, 9, 23, 6, crm[6])
    c.line(8, 10, 23, 7, kin[5])
    c.line(4, 20, 8, 9, kin[5])
    # Stitched rib seams running down the canvas slope
    for off in (5, 10):
        c.line(8 + off, 9 - off // 5, 4 + off, 20 - off // 5, kin[2])
        c.line(9 + off, 9 - off // 5, 5 + off, 20 - off // 5, kin[5])
    # Patched traveler's repair square on canvas roof
    c.rect(11, 12, 14, 14, cha[6])
    c.hline(11, 14, 14, cha[4])

    # Side triangular canvas wind-flap on right-back (catching warm golden bounce light from campfire!)
    c.poly([(23, 6), (25, 15), (19, 17)], kin[2])
    c.line(24, 11, 25, 15, cha[6])  # warm firelight glow on right tent edge!
    c.line(23, 14, 20, 17, aka[6])

    # Dark shaded underside of front ridge overhang (y=9..12..23)
    c.line(8, 10, 23, 7, dwd[1])
    # Wait: keep top ridge bright at y=9..6, put dark under-eave shadow just below front-facing ridge edge!
    # Front opening forms an A-arch from left ground (6, 24) up to front-left apex (8, 9) and across to right pole (24, 6 -> 26, 24)
    c.line(8, 9, 23, 6, crm[6])
    c.line(9, 10, 23, 7, dwd[1])

    # Wooden Support Poles & Taut Guy-Rope Stakes
    # Front-left upright timber pole (x=7..8, y=7..27)
    c.vline(7, 7, 27, dwd[0])
    c.vline(8, 7, 27, flw[4])
    c.vline(9, 8, 27, dwd[0])
    c.px(8, 7, ced[6])
    # Front-right timber pole facing fire (x=23..25, y=5..24, warm firelit side!)
    c.vline(23, 5, 24, dwd[0])
    c.vline(24, 5, 24, cha[6])
    c.vline(25, 6, 24, dwd[0])
    c.px(24, 5, cha[7])
    # Guy-rope & wooden peg on far left (x=1..3, y=21..25)
    c.line(7, 10, 2, 23, strw[3])
    c.vline(2, 22, 25, dwd[0])
    c.px(2, 22, ced[5])

    # ===================================================================
    # RIGHT: Stone-Ringed Campfire & Tripod Iron Kettle (x=29..46, y=7..30)
    # ===================================================================
    # Warm ash/charcoal firepit bed (cx=37.5, cy=24.5)
    c.ellipse(37.5, 24.5, 6.5, 3.2, soi[0])
    c.ellipse(37.5, 24.5, 5.0, 2.2, aka[1])

    # Back semicircle of fire-ring stones (y=20..24)
    back_stones = [(32, 22), (35, 21), (39, 21), (42, 22)]
    for sx, sy in back_stones:
        c.rect(sx - 1, sy - 1, sx + 2, sy + 2, kaw[0])
        c.hline(sx, sx + 1, sy, stn[4])
        c.hline(sx, sx + 1, sy + 1, aka[5])  # inner face glowing with firelight!

    # Crossed Charred Firewood Logs & Glowing Embers (x=34..41, y=22..26)
    c.line(33, 25, 41, 22, dwd[0])
    c.line(34, 22, 41, 25, dwd[0])
    c.line(34, 24, 40, 23, org[3])
    c.px(37, 24, org[5])
    c.px(38, 24, whi[6])

    # Lively Pixel Campfire Flames licking beneath Kettle (x=35..40, y=16..24)
    flame_px = [
        (36, 23, org[5]), (37, 23, whi[6]), (38, 23, org[5]), (39, 23, red[3]),
        (35, 22, red[3]), (36, 22, org[5]), (37, 22, whi[6]), (38, 22, org[5]), (39, 22, org[4]), (40, 22, red[2]),
        (35, 21, red[2]), (36, 21, org[4]), (37, 21, org[5]), (38, 21, org[5]), (39, 21, red[3]),
        (36, 20, red[3]), (37, 20, org[5]), (38, 20, org[4]), (39, 20, red[2]),
        (37, 19, org[4]), (38, 19, red[3]),
        (36, 18, org[5]),  # rising spark!
    ]
    for fx, fy, fc in flame_px:
        c.px(fx, fy, fc)

    # Front semicircle of fire-ring stones (overlapping base of flames for crisp 3/4 depth!)
    front_stones = [(31, 25), (34, 27), (38, 27), (42, 26), (44, 24)]
    for sx, sy in front_stones:
        c.rect(sx - 1, sy - 1, sx + 2, sy + 2, kaw[0])
        c.px(sx, sy, org[4] if sy <= 26 else stn[5])  # top-inner firelit rim
        c.px(sx + 1, sy, stn[4])
        c.hline(sx, sx + 1, sy + 1, kaw[2])

    # Tripod Timber/Iron Frame Suspending Cast-Iron Tea Kettle over Fire (x=30..45, y=6..28)
    # Back tripod leg
    c.line(38, 7, 39, 20, dwd[1])
    # Left & Right tripod legs
    c.line(37, 7, 30, 27, dwd[0])
    c.line(37, 8, 31, 27, flw[3])
    c.line(38, 7, 45, 27, dwd[0])
    c.line(38, 8, 44, 27, wod[2])
    # Top lashing & iron hook chain (x=37..38, y=6..11)
    c.rect(36, 6, 39, 8, red[1])
    c.px(37, 7, red[3])
    c.vline(37, 8, 11, stl[4])

    # Suspended Cast-Iron Kettle (무쇠 탕관/주전자, x=34..41, y=10..17)
    # Arched iron bail handle (y=10..12)
    c.hline(36, 39, 10, kur[0])
    c.px(35, 11, kur[0])
    c.px(40, 11, kur[0])
    # Squat kettle body (x=35..40, y=12..16)
    c.rect(35, 12, 40, 16, kur[0])
    c.hline(36, 39, 12, stl[5])  # lid rim + knob
    c.px(37, 11, cwh[4])
    c.rect(36, 13, 39, 15, kur[2])
    c.px(36, 13, stl[5])         # top-left metallic sheen
    c.px(36, 14, stl[4])
    # Kettle spout on left (x=33..34, y=13..14) + wisp of steam
    c.px(34, 14, kur[0])
    c.px(33, 13, stl[4])
    c.px(32, 11, whi[6])         # white steam puff
    c.px(33, 9, whi[5])
    # Warm orange firelight reflection on underside of iron kettle!
    c.hline(36, 39, 16, org[3])
    c.px(37, 16, org[4])

    return c


# ---------------------------------------------------------------------------
# 9. mu-w03-clf-wtr — 32x32px (2x2, Class B)
# 바위 틈 맑은 약수터 대나무 수통 — Clear mountain spring spilling through a
# bamboo pipe into a mossy stone pool.
# ---------------------------------------------------------------------------
def make_clf_wtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kaw = R["kawara"]
    stn = R["stone"]
    mos = R["moss"]
    mid = R["midori"]
    lwn = R["lawn"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    whi = R["white"]
    cha = R["cha"]
    dwd = R["darkwood"]
    red = R["red"]
    kur = R["kuro"]

    # Ground contact shadow beneath mossy stone basin & rock outcrop
    c.ellipse(16.0, 27.5, 13.5, 3.2, kur[0])

    # --- Back-Left Striated Cliff Rock Cleft & Lush Moss Cushion (x=2..26, y=2..19) ---
    c.poly([(3, 18), (4, 8), (10, 3), (20, 4), (25, 9), (26, 17), (14, 19)], kaw[0])
    # 3/4 Top rock ledges (lit)
    c.poly([(5, 8), (10, 4), (19, 5), (16, 10), (7, 11)], stn[5])
    c.line(5, 8, 10, 4, kaw[7])
    # Front rock strata faces + dark spring cleft at (11..15, 9..14)
    c.poly([(4, 17), (5, 9), (15, 10), (14, 18)], kaw[4])
    c.poly([(15, 10), (20, 6), (24, 10), (25, 16), (15, 18)], kaw[2])
    c.rect(10, 9, 14, 14, kaw[0])  # deep dark spring rock crevice

    # Rich green mountain moss pads blanketing upper rock shelves
    moss_pts = [
        (8, 4, mos[4]), (9, 4, mos[5]), (10, 5, lwn[4]), (11, 5, mos[4]), (12, 5, mos[3]),
        (6, 7, mos[4]), (7, 7, mos[5]), (8, 8, mid[5]), (9, 8, mos[3]),
        (18, 5, mos[3]), (19, 6, mos[4]), (20, 6, mos[5]), (21, 7, mos[3]), (22, 8, mos[2]),
        (5, 12, mos[3]), (6, 13, mos[4]), (22, 13, mos[2]), (23, 14, mos[3]),
    ]
    for mx, my, mc in moss_pts:
        c.px(mx, my, mc)

    # --- Carved/Natural Mossy Stone Catch-Basin Pool (x=5..29, y=15..29) ---
    c.ellipse(17.5, 22.5, 11.5, 6.5, kaw[0])
    # Back inner stone basin rim (y=16..20)
    c.ellipse(17.5, 21.5, 10.2, 5.2, stn[4])
    # Crystal-clear turquoise mountain spring water surface (cx=17.5, cy=22.0, rx=8.2, ry=3.6)
    c.ellipse(17.5, 22.0, 8.2, 3.6, gls[2])
    c.ellipse(17.5, 22.2, 7.2, 3.0, gls[4])
    c.ellipse(17.0, 22.3, 5.5, 2.2, tel[4])
    # Submerged dark back-rim shadow under rock overhang
    c.hline(12, 22, 19, gls[1])
    c.hline(11, 23, 20, gls[3])

    # Thick Foreground Carved Stone Rim of Basin (y=23..28) with mossy patches
    for y in range(23, 29):
        for x in range(6, 29):
            dx = (x - 17.5) / 11.2
            dy = (y - 22.5) / 6.3
            r2 = dx * dx + dy * dy
            in_water = ((x - 17.5) / 8.0) ** 2 + ((y - 21.8) / 3.4) ** 2 <= 1.0
            if not in_water and r2 <= 1.0:
                if r2 >= 0.82:
                    c.px(x, y, kaw[0])
                elif y <= 25:
                    c.px(x, y, stn[5] if x < 18 else stn[4])
                else:
                    c.px(x, y, kaw[3] if x < 19 else kaw[2])
    # Moss patches hugging front stone basin rim
    for mx, my, mc in [
        (24, 24, mos[4]), (25, 24, mos[5]), (26, 25, mos[3]), (25, 26, mos[2]),
        (13, 26, mos[3]), (14, 26, mos[4]), (15, 27, mos[2]),
    ]:
        c.px(mx, my, mc)

    # --- Segmented Green Bamboo Spring Spout Pipe (대나무 약수 홈통, x=11..20, y=10..15) ---
    c.line(11, 10, 19, 13, dwd[0])
    c.line(11, 13, 19, 16, dwd[0])
    c.line(11, 11, 19, 14, mid[6])  # bright sunlit upper bamboo culm
    c.line(11, 12, 19, 15, lwn[3])  # rich green lower bamboo cylinder
    # Bamboo node ring at x=15
    c.vline(15, 11, 14, cha[6])
    # Open hollow bamboo spout tip at (19..20, 14..15)
    c.px(20, 14, dwd[0])
    c.px(19, 14, gls[6])

    # --- Sparkling Arching Water Stream & Concentric Pool Ripples ---
    # Falling water stream from bamboo tip (19, 15) into pool center (19, 22)
    for wy in range(15, 23):
        wx = 19 if wy < 17 else 20
        c.px(wx - 1, wy, gls[4])
        c.px(wx, wy, whi[6] if wy % 2 == 0 else gls[6])
    # Splash foam & concentric ripple rings on pool surface around (19.5, 22.5)
    c.px(19, 22, whi[6])
    c.px(20, 22, whi[6])
    c.px(18, 22, cwh[5])
    c.px(21, 22, cwh[5])
    # Outer ripple highlights
    for rx, ry, rc in [
        (16, 21, gls[6]), (17, 21, gls[6]), (22, 21, gls[5]),
        (15, 22, gls[6]), (23, 23, gls[6]),
        (17, 24, cwh[5]), (18, 24, gls[6]), (21, 24, gls[6]),
    ]:
        c.px(rx, ry, rc)

    # --- Traveler's Corded Bamboo Water Canteen Resting at Front-Left Rim (대나무 수통, x=3..9, y=20..29) ---
    c.rect(3, 21, 9, 29, dwd[0])
    c.px(3, 21, None)
    c.px(9, 21, None)
    # Cylindrical green-gold seasoned bamboo body
    for y in range(22, 28):
        c.px(4, y, mid[5])
        c.px(5, y, mid[6])
        c.px(6, y, mid[4])
        c.px(7, y, mid[3])
        c.px(8, y, mid[2])
    # Rattan carrying band & crimson cord knot across middle (y=25)
    c.hline(4, 8, 25, cha[5])
    c.px(4, 25, cha[6])
    c.px(8, 25, red[3])
    c.px(9, 26, red[4])
    # Wooden stopper cork at top (x=5..7, y=19..21)
    c.rect(5, 19, 7, 21, dwd[0])
    c.px(6, 20, cha[6])
    c.px(6, 19, cha[7])

    return c


# ---------------------------------------------------------------------------
# 10. mu-w03-clf-step — 48x32px (3x2, Class C, decal)
# 절벽 깎아 만든 가파른 석조 계단(바닥) — Walkable carved grey mountain cliff
# stone steps edged with mossy tufts.
# ---------------------------------------------------------------------------
def make_clf_step() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    flg = R["flagstone"]
    kaw = R["kawara"]
    mos = R["moss"]
    mid = R["midori"]

    # Flat walkable Class C decal (no floating drop shadow; ragged rock cheek borders blend into cliff ground)
    # --- Left & Right Hewn Cliff-Bedrock Cheek Borders (x=2..9 and x=38..45, y=0..31) ---
    for y in range(0, 32):
        # Natural jagged outer rock silhouette (±1-2px per course)
        jag_l = 2 + ((y * 5 + 3) % 3)
        jag_r = 45 - ((y * 7 + 1) % 3)
        # Left rock border (x=jag_l..9)
        c.px(jag_l, y, kaw[0])
        for x in range(jag_l + 1, 9):
            if x <= jag_l + 2:
                col = stn[5] if (y % 8) < 5 else kaw[4]
            elif x <= 7:
                col = stn[4] if (x + y) % 4 != 0 else stn[3]
            else:
                col = kaw[2]
            c.px(x, y, col)
        c.px(9, y, kaw[0])  # crisp inner cheek seam

        # Right rock border (x=38..jag_r)
        c.px(38, y, kaw[0])
        for x in range(39, jag_r):
            if x <= 40:
                col = stn[5] if (y % 8) < 5 else stn[4]
            elif x <= 42:
                col = kaw[3]
            else:
                col = kaw[2]
            c.px(x, y, col)
        c.px(jag_r, y, kaw[0])

    # Horizontal chiseled step cuts across the flanking rock cheek-walls every 8px
    for cy in (7, 15, 23, 31):
        c.hline(3, 8, cy, kaw[1])
        c.hline(39, 44, cy, kaw[1])
        if cy + 1 < 32:
            c.hline(4, 8, cy + 1, stn[6])
            c.hline(39, 42, cy + 1, stn[5])

    # --- Four Steep Carved Granite Treads & Risers (x=10..37, 4 steps x 8px = 32px) ---
    block_joints = [
        (19, 30),
        (15, 25, 33),
        (21, 31),
        (16, 27),
    ]
    for step_idx in range(4):
        y0 = step_idx * 8
        y_tread_end = y0 + 4   # 5px flat 3/4 walkable top tread (y0..y0+4)
        y_riser_top = y0 + 5   # 2px front vertical stone riser (y0+5..y0+6)
        y_crease = y0 + 7      # 1px dark step-base crease (y0+7)

        # 1) 3/4 Top Walkable Stone Tread
        for y in range(y0, y_tread_end + 1):
            for x in range(10, 38):
                # Subtle worn lighter footpath down the center (x=17..30)
                center_wear = 17 <= x <= 30
                if y == y0:
                    # Front/back nose bevel: y0 is back of tread (tucked under upper riser), y_tread_end is front nosing!
                    col = flg[3] if step_idx > 0 else stn[5]
                elif y == y_tread_end:
                    # Sunlit chiseled front step nosing!
                    col = stn[6] if (center_wear or x < 28) else stn[5]
                else:
                    if center_wear:
                        col = stn[5] if (x + y * 3) % 5 != 0 else flg[4]
                    else:
                        col = flg[4] if (x * 3 + y) % 4 != 0 else flg[3]
                c.px(x, y, col)

        # Left-edge cast shadow from left cheek rock wall onto tread
        for y in range(y0, y_tread_end + 1):
            c.px(10, y, flg[2])

        # 2) Front Vertical Chiseled Riser Face (y_riser_top..y_riser_top+1)
        for x in range(10, 38):
            c.px(x, y_riser_top, kaw[3] if x < 28 else kaw[2])
            c.px(x, y_riser_top + 1, kaw[2] if x < 24 else kaw[1])

        # 3) Deep Step-Base Contact Crease Line
        c.hline(9, 38, y_crease, kaw[0])

        # 4) Vertical Masonry Block Joints + Chisel Nicks
        for jx in block_joints[step_idx]:
            c.vline(jx, y0, y_tread_end - 1, flg[2])
            c.vline(jx, y_riser_top, y_riser_top + 1, kaw[1])
            c.px(jx + 1, y_tread_end, stn[6])

    # Hairline weathered cliff-stone cracks on Steps 2 & 4
    c.px(23, 10, flg[2])
    c.px(24, 11, flg[2])
    c.px(20, 26, flg[2])
    c.px(19, 27, flg[2])

    # --- Mossy Tufts Tucked into Step Corners & Rock Edges (central tread kept clean & walkable) ---
    moss_tufts = [
        # Step 1 corners
        (10, 4, mos[3]), (11, 4, mos[4]), (10, 5, mos[2]),
        (36, 3, mos[4]), (37, 3, mos[3]), (37, 4, mid[4]), (39, 4, mos[4]), (40, 5, mos[3]),
        # Step 2 corners
        (7, 11, mos[4]), (8, 12, mos[5]), (10, 12, mos[4]), (11, 12, mos[3]), (12, 13, mos[2]),
        (35, 12, mos[3]), (36, 12, mos[4]), (37, 11, mos[3]),
        # Step 3 corners
        (10, 19, mos[4]), (11, 20, mid[4]), (10, 20, mos[3]),
        (35, 20, mos[4]), (36, 19, mos[5]), (37, 20, mos[3]), (39, 19, mos[4]), (40, 20, mos[2]),
        # Step 4 corners
        (6, 26, mos[3]), (7, 27, mos[4]), (10, 28, mos[4]), (11, 28, mos[3]), (12, 28, mos[2]),
        (36, 28, mos[3]), (37, 27, mos[4]), (37, 28, mos[2]),
    ]
    for mx, my, mc in moss_tufts:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mu-w03-clf-pav", 4, 4, "Class A", make_clf_pav),
    ("mu-w03-clf-brdg", 4, 2, "Class A", make_clf_brdg),
    ("mu-w03-clf-pine", 4, 4, "Class B", make_clf_pine),
    ("mu-w03-clf-rock", 3, 4, "Class B", make_clf_rock),
    ("mu-w03-clf-rail", 3, 2, "Class A", make_clf_rail),
    ("mu-w03-clf-shrn", 2, 3, "Class A", make_clf_shrn),
    ("mu-w03-clf-sign", 2, 3, "Class A", make_clf_sign),
    ("mu-w03-clf-camp", 3, 2, "Class A", make_clf_camp),
    ("mu-w03-clf-wtr", 2, 2, "Class B", make_clf_wtr),
    ("mu-w03-clf-step", 3, 2, "Class C (decal)", make_clf_step),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 320, 336
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Murim Wuxia mu03_cliff_pavilion_alchemy_tomb - Batch mu03_b01 Cliff Pavilion, Bridge & Mountain Trail (4x QA + 1x | murim-wuxia.json)",
        fill=(232, 238, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(30, 34, 46, 255), outline=(66, 74, 94, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 60, 76, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 80, 102, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 80, 102, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(94, 104, 130, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(42, 46, 60, 255), outline=(96, 106, 132, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mu-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(162, 174, 198, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
