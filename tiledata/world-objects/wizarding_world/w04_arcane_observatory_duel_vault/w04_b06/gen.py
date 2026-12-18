#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W04 batch w04_b06.

Slug: w04_arcane_observatory_duel_vault / Batch: w04_b06
Title: 마법 빗자루 경기장·관람대·골대·장비함 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, warm top-left light)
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
if str(REPO_ROOT / "harness" / "object-gen-v2") not in sys.path:
    sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def ellipse_band(
        self,
        cx: float,
        cy: float,
        rx_out: float,
        ry_out: float,
        rx_in: float,
        ry_in: float,
        col: RGBA,
    ) -> None:
        x_min = max(0, int(cx - rx_out - 1))
        x_max = min(self.w - 1, int(cx + rx_out + 1))
        y_min = max(0, int(cy - ry_out - 1))
        y_max = min(self.h - 1, int(cy + ry_out + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx_o = (x - cx) / max(rx_out, 0.1)
                dy_o = (y - cy) / max(ry_out, 0.1)
                if dx_o * dx_o + dy_o * dy_o <= 1.0:
                    if rx_in <= 0.0 or ry_in <= 0.0:
                        self.px(x, y, col)
                    else:
                        dx_i = (x - cx) / rx_in
                        dy_i = (y - cy) / ry_in
                        if dx_i * dx_i + dy_i * dy_i >= 1.0:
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
                self.px_if_empty(x, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        snap = self.buf[:, :, 3].copy()
        for y in range(self.h):
            for x in range(self.w):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w04-brm-hop (3x5 = 48x80, Class C)
# Tall gleaming brass-ringed aerial broom-sport goal hoop tower mounted on carved stone base.
# ---------------------------------------------------------------------------
def make_brm_hop() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    stn = R["stone"]
    con = R["concrete"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    stl = R["steel"]

    # Stepped carved octagonal stone plinth base (x=9..38, y=61..76)
    c.poly([(11, 61), (36, 61), (39, 65), (8, 65)], stn[5])
    c.hline(11, 36, 61, stn[6])
    c.hline(8, 39, 65, stn[3])
    c.rect(8, 66, 39, 75, stn[3])
    c.rect(7, 73, 40, 76, stn[2])
    c.hline(7, 40, 73, stn[4])
    # Stone masonry block lines & sunlit left bevel
    c.vline(9, 66, 72, stn[5])
    c.vline(38, 66, 72, stn[1])
    for vx in (16, 24, 31):
        c.vline(vx, 66, 72, stn[2])
    c.hline(9, 38, 69, stn[2])

    # Crimson & gold house heraldic banner draped down plinth front
    c.rect(20, 63, 27, 73, rd[2])
    c.rect(21, 64, 26, 72, rd[3])
    c.frame(20, 63, 27, 73, yl[3])
    c.px(23, 68, yl[4])
    c.px(24, 68, yl[5])

    # Brass collar sockets anchored into plinth top plane
    for px0 in (13, 23, 33):
        c.rect(px0 - 1, 59, px0 + 2, 63, og[2])
        c.hline(px0 - 1, px0 + 2, 59, yl[4])

    # Ornate wrought-iron & brass cross-brace filigree uniting the 3 shafts (y=36..45)
    c.hline(14, 34, 41, stl[2])
    c.hline(14, 34, 42, yl[3])
    c.line(14, 45, 23, 37, yl[2])
    c.line(34, 45, 24, 37, yl[2])
    c.ellipse(23.5, 41.5, 3.0, 2.5, yl[3])
    c.px(23, 41, rd[3])

    # Three tall gleaming brass goal shafts (left x=13..14, center x=23..24, right x=33..34)
    shaft_specs = [
        (13, 31, 60),  # Left medium hoop shaft
        (23, 20, 60),  # Center tallest hoop shaft
        (33, 26, 60),  # Right medium-tall hoop shaft
    ]
    for sx, y_top, y_bot in shaft_specs:
        c.vline(sx, y_top, y_bot, yl[4])
        c.vline(sx + 1, y_top, y_bot, og[2])
        for ry in range(y_top + 5, y_bot - 2, 7):
            c.hline(sx - 1, sx + 2, ry, yl[3])
            c.px(sx - 1, ry, yl[5])

    # Helper to draw a 3/4 gleaming golden vertical goal hoop ring
    def draw_goal_hoop(cx: float, cy: float, rx: float, ry: float) -> None:
        # Outer dark bronze rim, bright gold core, sunlit top-left arc
        c.ellipse_band(cx, cy, rx, ry, rx - 2.6, ry - 2.6, og[2])
        c.ellipse_band(cx - 0.3, cy - 0.3, rx - 0.4, ry - 0.4, rx - 2.2, ry - 2.2, yl[3])
        for y in range(int(cy - ry), int(cy + 1)):
            for x in range(int(cx - rx), int(cx + 2)):
                if c.get_alpha(x, y) == 255:
                    c.px(x, y, yl[4])
        # Collar cup under ring
        c.rect(int(cx) - 1, int(cy + ry), int(cx) + 2, int(cy + ry) + 2, yl[3])

    draw_goal_hoop(13.5, 23.0, 6.8, 7.8)
    draw_goal_hoop(33.5, 18.0, 6.8, 7.8)
    draw_goal_hoop(23.5, 11.5, 7.2, 8.2)

    c.shadow_under(8, 41, 77, 78, con[0])
    c.outline_silhouette(ink)

    # Post-outline gleaming gold specular highlights on the 3 rings
    for gx, gy in ((9, 18), (10, 17), (19, 6), (20, 5), (29, 13), (30, 12), (23, 59)):
        c.px_if_opaque(gx, gy, R["white"][6])
    for gx, gy in ((11, 17), (21, 5), (31, 12)):
        c.px_if_opaque(gx, gy, yl[5])
    return c


# ---------------------------------------------------------------------------
# 2. wz-w04-brm-rck (3x2 = 48x32, Class B)
# Polished oak stadium equipment rack holding five sleek birch-twig flying racing brooms.
# ---------------------------------------------------------------------------
def make_brm_rck() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["straw"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]

    # 3/4 Oak lower base tray (top plane y=22..25, front lip y=26..28)
    c.poly([(6, 22), (41, 22), (43, 25), (4, 25)], cd[3])
    c.hline(6, 41, 22, cd[5])
    c.rect(4, 26, 43, 28, wd[3])
    c.hline(4, 43, 26, wd[4])
    c.hline(4, 43, 28, dw[1])

    # Side A-frame upright posts & upper notched oak crossbar (y=10..26)
    for px0 in (5, 40):
        c.rect(px0, 11, px0 + 2, 26, wd[3])
        c.vline(px0, 11, 26, cd[5])
    c.rect(5, 12, 42, 14, wd[4])
    c.hline(5, 42, 12, cd[5])
    c.hline(5, 42, 14, dw[2])

    # Five sleek flying racing brooms racked vertically at slight 3/4 lean
    brooms = [
        (11, fw, yl, rd[3]),      # 1: Polished mahogany Fire-series
        (17, dw, yl, R["teal"][4]),  # 2: Ebony Night-series
        (24, cd, yl, yl[4]),      # 3: Golden Ash Nimbus-series (center flagship)
        (30, wd, og, R["green"][3]), # 4: Walnut Emerald racer
        (36, fw, yl, R["blue"][4]),  # 5: Chestnut Comet racer
    ]
    for bx, shaft_r, metal_r, ribbon_c in brooms:
        # Curved sleek handle tip rising above rack (y=3..17)
        c.px(bx - 1, 3, shaft_r[5])
        c.vline(bx, 4, 16, shaft_r[4])
        c.vline(bx + 1, 5, 16, shaft_r[2])
        c.px(bx, 8, ribbon_c)
        c.px(bx, 12, metal_r[4])  # Brass rack clasp
        # Brass footrest stirrups sticking out at y=15..16
        c.px(bx - 1, 16, metal_r[3])
        c.px(bx + 2, 16, metal_r[2])
        # Sleek bound birch-twig tail brush (y=17..25)
        c.hline(bx - 1, bx + 2, 17, metal_r[4])  # Gold binding band
        c.poly([(bx - 1, 18), (bx + 2, 18), (bx + 3, 23), (bx - 2, 23)], st[2])
        c.vline(bx - 1, 18, 24, st[4])
        c.vline(bx, 18, 25, cd[3])
        c.vline(bx + 1, 18, 25, wd[2])
        c.hline(bx - 1, bx + 2, 21, metal_r[3])  # Lower tail band

    c.shadow_under(4, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    for bx in (11, 17, 24, 30, 36):
        c.px_if_opaque(bx, 17, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. wz-w04-brm-chs (2x2 = 32x32, Class B)
# Open leather-strapped broom-sport equipment chest containing red balls, iron bludgers, and golden orb.
# ---------------------------------------------------------------------------
def make_brm_chs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    mp = R["maple"]
    stl = R["steel"]
    yl = R["yellow"]
    wh = R["white"]

    # Raised open lid at rear (x=4..27, y=4..12) lined with deep crimson velvet
    c.rect(4, 4, 27, 12, wd[3])
    c.hline(4, 27, 4, cd[5])
    c.rect(6, 6, 25, 11, mp[1])
    c.rect(7, 6, 24, 10, rd[2])
    # Brass corner brackets & straps on open lid
    for sx in (5, 11, 20, 26):
        c.vline(sx, 4, 12, yl[3])

    # 3/4 Open chest box interior rim (y=12..19) & padded compartments
    c.poly([(4, 12), (27, 12), (29, 19), (2, 19)], cd[4])
    c.poly([(6, 13), (25, 13), (27, 18), (4, 18)], dw[1])
    # Wooden compartment dividers
    c.line(12, 13, 11, 18, cd[3])
    c.line(20, 13, 21, 18, cd[3])

    # Left compartment: Red leather Quaffle ball (cx=8, cy=15)
    c.ellipse(8.0, 15.2, 3.0, 2.5, rd[3])
    c.px(7, 14, rd[5])
    c.px(9, 16, mp[1])

    # Right & lower-center chained Iron Bludgers (dark steel spheres strapped down)
    c.ellipse(23.5, 15.5, 2.8, 2.3, stl[2])
    c.px(22, 14, stl[5])
    c.hline(21, 26, 15, cd[2])  # Leather restraint strap

    # Center compartment: Gleaming winged Golden Snitch orb nestled/hovering!
    c.line(12, 12, 15, 14, wh[5])  # Left silver-white feather wing
    c.line(19, 12, 16, 14, wh[4])  # Right feather wing
    c.px(11, 11, wh[6])
    c.px(20, 11, wh[5])
    c.rect(15, 14, 16, 15, yl[4])

    # Front chest facade with brass straps, lock plate & leather handles (y=20..28)
    c.rect(3, 20, 28, 28, wd[3])
    c.hline(3, 28, 20, cd[5])
    c.hline(3, 28, 28, dw[1])
    for sx in (5, 10, 21, 26):
        c.vline(sx, 20, 28, yl[3])
        c.px(sx, 20, yl[4])
    # Central ornate brass lock escutcheon
    c.rect(14, 21, 17, 25, yl[3])
    c.px(15, 23, dw[0])

    c.shadow_under(3, 29, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline Golden Snitch & brass lock gleams
    c.px_if_opaque(15, 14, wh[6])
    c.px_if_opaque(16, 14, yl[5])
    c.px_if_opaque(14, 21, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. wz-w04-brm-scb (4x3 = 64x48, Class C)
# Timber-and-brass wizard stadium scoreboard tower displaying glowing house scores and banners.
# ---------------------------------------------------------------------------
def make_brm_scb() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stn = R["stone"]
    kuro = R["kuro"]
    yl = R["yellow"]
    rd = R["red"]
    gn = R["green"]
    bl = R["blue"]
    wh = R["white"]

    # Twin carved stone & timber tower piers at bottom (y=33..44)
    for px0 in (7, 47):
        c.rect(px0, 33, px0 + 9, 44, stn[3])
        c.hline(px0 - 1, px0 + 10, 33, stn[5])
        c.hline(px0 - 1, px0 + 10, 43, stn[2])
        c.vline(px0, 34, 42, stn[5])
        c.vline(px0 + 9, 34, 42, stn[1])
    # Lower timber crossbeam & brass gear mechanism under board
    c.rect(17, 35, 46, 38, wd[2])
    c.hline(17, 46, 35, cd[4])
    for gx in (23, 31, 39):
        c.ellipse(gx, 37, 2.2, 2.2, yl[3])
        c.px(gx, 37, dw[1])

    # Main 3/4 Mahogany & Brass Scoreboard Frame (x=5..58, y=10..32)
    c.rect(5, 10, 58, 32, wd[3])
    c.frame(5, 10, 58, 32, yl[3])
    c.hline(6, 57, 11, cd[5])
    c.rect(8, 13, 55, 30, kuro[1])

    # 4 House Score Columns (Crimson, Emerald, Sapphire, Gold)
    cols_spec = [
        (9, rd, [1, 1, 0]),    # House 1: Crimson/Gold (150)
        (21, gn, [0, 1, 1]),   # House 2: Emerald/Silver (090)
        (33, bl, [1, 0, 1]),   # House 3: Sapphire/Bronze (120)
        (45, yl, [0, 1, 0]),   # House 4: Gold/Charcoal (070)
    ]
    for cx0, hramp, digits in cols_spec:
        # Colored house crest header tile (y=14..18)
        c.rect(cx0, 14, cx0 + 9, 18, hramp[2])
        c.hline(cx0, cx0 + 9, 14, hramp[4])
        c.rect(cx0 + 3, 15, cx0 + 6, 17, yl[4] if hramp is not yl else dw[1])
        # Brass flip-digit score plaques (y=20..28)
        c.rect(cx0, 20, cx0 + 9, 28, kuro[0])
        c.frame(cx0, 20, cx0 + 9, 28, yl[2])
        # Crisp glowing pixel digits inside plaque
        for di, flag in enumerate(digits):
            dx = cx0 + 1 + di * 3
            c.vline(dx, 22, 26, yl[4])
            if flag:
                c.px(dx + 1, 22, yl[5])
                c.px(dx + 1, 24, yl[4])
                c.px(dx + 1, 26, yl[4])
            else:
                c.vline(dx + 1, 22, 26, yl[3])
        # Small hanging house pennant beneath scoreboard frame (y=33..40)
        c.poly([(cx0 + 2, 33), (cx0 + 7, 33), (cx0 + 4.5, 40)], hramp[3])
        c.hline(cx0 + 2, cx0 + 7, 33, yl[4])

    # 3/4 Sloped slate-and-brass gabled canopy roof over scoreboard (y=4..10)
    c.poly([(8, 4), (55, 4), (60, 10), (3, 10)], R["kawara"][3])
    c.hline(8, 55, 4, yl[4])
    c.hline(3, 60, 10, yl[3])
    for rx in range(10, 56, 6):
        c.line(rx, 5, rx - 1, 9, R["kawara"][5])
    # Rooftop brass clock/crest medallion + mini house flags
    c.ellipse(31.5, 5.5, 3.5, 2.5, yl[3])
    c.ellipse(31.5, 5.5, 2.0, 1.5, wh[5])
    for fx, fc in ((10, rd[4]), (53, gn[4])):
        c.vline(fx, 1, 4, yl[4])
        c.hline(fx + 1, fx + 3, 2, fc)

    c.shadow_under(6, 18, 44, 45, stn[1])
    c.shadow_under(46, 58, 44, 45, stn[1])
    c.outline_silhouette(ink)

    # Post-outline glowing score digits & brass dial highlights
    for gx in (11, 14, 26, 35, 40, 50):
        c.px_if_opaque(gx, 22, wh[6])
    c.px_if_opaque(31, 5, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. wz-w04-brm-tnt (4x3 = 64x48, Class C)
# Pointed crimson-and-gold striped medieval-style wizard team pavilion tent with wooden bench.
# ---------------------------------------------------------------------------
def make_brm_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    rd = R["red"]
    yl = R["yellow"]
    cr = R["cream"]
    mp = R["maple"]

    # Dark pavilion interior backdrop (x=10..53, y=20..41)
    c.rect(10, 20, 53, 41, dw[0])
    c.rect(12, 22, 51, 38, mp[0])

    # Interior props: sturdy wooden team bench (x=18..45, y=31..39) + broom & water bucket
    c.poly([(19, 31), (44, 31), (45, 34), (18, 34)], cd[4])
    c.rect(18, 35, 45, 36, wd[3])
    c.rect(20, 37, 22, 41, wd[2])
    c.rect(41, 37, 43, 41, wd[2])
    # Folded white towel & brass water goblet on bench
    c.rect(24, 31, 28, 33, cr[5])
    c.rect(37, 30, 38, 32, yl[4])

    # Striped side canvas walls & swept-back front entrance curtains (y=20..43)
    for side, x0, x1 in (("L", 6, 17), ("R", 46, 57)):
        for x in range(x0, x1 + 1):
            s_idx = ((x - 6) // 3) % 2
            ramp = rd if s_idx == 0 else cr
            shade = 4 if side == "L" else 3
            # Taper inward as curtain ties back at y=30
            y_end = 43
            if side == "L" and x > 13:
                y_end = 22 + (17 - x) * 4
            elif side == "R" and x < 50:
                y_end = 22 + (x - 46) * 4
            c.vline(x, 20, min(43, y_end), ramp[shade])
        # Gold cord tie-back wrapping each front curtain
        tx = 12 if side == "L" else 51
        c.hline(tx - 3, tx + 2, 31, yl[4])
        c.px(tx, 32, yl[5])

    # Timber tent corner poles
    for px0 in (6, 56):
        c.vline(px0, 19, 43, cd[4])
        c.vline(px0 + 1, 19, 43, wd[2])

    # Twin-peaked 3/4 medieval pavilion roof (peaks at x=20 and x=43, ridge between them at y=6, eaves y=18)
    for y in range(5, 19):
        t = (y - 5) / 13.0
        xl = int(round(18 - 14 * t))
        xr = int(round(45 + 14 * t))
        for x in range(xl, xr + 1):
            cx_row = 0.5 * (xl + xr)
            half_w = max(1.0, 0.5 * (xr - xl))
            norm = (x - cx_row) / half_w
            s_idx = int(math.floor((norm + 1.0) * 6.0)) % 3
            ramp = rd if s_idx == 0 else (yl if s_idx == 1 else cr)
            shade = 5 if (t < 0.35 and norm < 0.2) else (4 if norm < 0.35 else 2)
            c.px(x, y, ramp[min(len(ramp) - 1, shade)])

    # Scalloped crimson-and-gold dagged medieval valance along eave (y=19..22)
    c.hline(4, 59, 18, yl[4])
    for x in range(4, 60):
        blk = (x - 4) // 4
        mod = (x - 4) % 4
        ramp = rd if blk % 2 == 0 else yl
        drop = 3 if mod in (1, 2) else 1
        for dy in range(1, drop + 1):
            c.px(x, 18 + dy, ramp[3 if dy < drop else 4])

    # Twin golden spire finials & fluttering crimson pennants atop roof peaks
    for px_peak in (19, 44):
        c.vline(px_peak, 1, 5, yl[4])
        c.hline(px_peak + 1, px_peak + 4, 2, rd[4])
        c.hline(px_peak + 1, px_peak + 3, 3, yl[4])

    c.shadow_under(5, 58, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(19, 1, R["white"][6])
    c.px_if_opaque(44, 1, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 6. wz-w04-brm-bnr (2x4 = 32x64, Class C)
# Tall striped tournament pennant pole fluttering vibrant emerald-and-gold house streamers.
# ---------------------------------------------------------------------------
def make_brm_bnr() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    stn = R["stone"]
    gn = R["green"]
    tl = R["teal"]
    yl = R["yellow"]
    wh = R["white"]
    wd = R["wood"]

    # Carved stepped stone pedestal & brass pole socket (x=4..14, y=50..60)
    c.poly([(6, 50), (12, 50), (14, 53), (4, 53)], stn[5])
    c.rect(4, 54, 14, 59, stn[3])
    c.hline(3, 15, 59, stn[2])
    c.hline(3, 15, 60, stn[1])
    c.vline(5, 54, 58, stn[5])
    c.rect(8, 47, 10, 51, yl[3])

    # Tall barber-striped green-and-cream tournament pole (x=8..10, y=5..47)
    for y in range(5, 48):
        stripe = ((y // 3) % 2 == 0)
        c_left = gn[4] if stripe else wh[5]
        c_mid = gn[3] if stripe else wh[4]
        c_rgt = gn[1] if stripe else wh[2]
        c.px(8, y, c_left)
        c.px(9, y, c_mid)
        c.px(10, y, c_rgt)

    # Golden winged finial orb at pole summit (y=2..5)
    c.ellipse(9.0, 4.0, 2.0, 1.8, yl[4])
    c.px(7, 3, yl[5])
    c.px(11, 3, yl[3])
    c.px(9, 2, wh[6])

    # Brass crossbar bracket holding main emerald-and-gold house banner (y=9..41)
    c.hline(11, 25, 8, yl[4])
    c.px(26, 8, yl[5])

    # Main billowing vertical heraldic banner with twin swallowtails & wind wave
    for y in range(9, 39):
        wave = int(round(1.5 * math.sin((y - 9) * 0.35)))
        x0 = 12 + max(0, wave)
        x1 = 24 + wave
        # Swallowtail V-cut at bottom (y >= 33)
        for x in range(x0, x1 + 1):
            mid = (x0 + x1) // 2
            if y >= 33 and abs(x - mid) <= (y - 32):
                continue
            is_border = (x == x0 or x == x1 or y == 9)
            if is_border:
                col = yl[4] if x < mid else yl[3]
            else:
                shade = 4 if (x - x0 < 5 and wave >= 0) else (3 if x <= mid + 2 else 2)
                col = gn[shade]
            c.px(x, y, col)

    # Silver-and-gold serpent/star crest embroidered in center of emerald banner
    c.line(17, 16, 20, 18, wh[5])
    c.line(20, 18, 16, 21, wh[5])
    c.line(16, 21, 20, 24, wh[4])
    c.px(18, 14, yl[5])
    c.px(18, 27, yl[4])

    # Fluttering secondary golden ribbon streamer near top (x=11..28, y=42..46)
    for dx in range(15):
        sy = 41 + int(round(1.4 * math.sin(dx * 0.5)))
        c.px(11 + dx, sy, yl[4])
        c.px(11 + dx, sy + 1, gn[3])

    c.shadow_under(4, 16, 61, 62, stn[1])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 3, wh[6])
    c.px_if_opaque(18, 14, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. wz-w04-brm-wrp (3x2 = 48x32, Class B)
# Wooden broom-maintenance bench cluttered with twig shears, polish tins, and leather straps.
# ---------------------------------------------------------------------------
def make_brm_wrp() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    fw = R["floorwood"]
    st = R["straw"]
    stl = R["steel"]
    yl = R["yellow"]
    rd = R["red"]

    # Lower wooden tool shelf & spare twig bundle (x=6..41, y=24..27)
    c.rect(6, 24, 41, 26, wd[2])
    c.hline(6, 41, 24, cd[3])
    c.rect(10, 22, 20, 24, st[3])  # Spare birch-twig bundle
    c.vline(14, 22, 24, rd[3])
    c.rect(28, 22, 34, 24, R["cream"][4])  # Folded polishing cloth

    # Workbench front apron with two tool drawers & 4 stout legs (y=19..29)
    c.rect(4, 19, 43, 22, wd[3])
    for dx0 in (9, 25):
        c.rect(dx0, 20, dx0 + 12, 21, wd[4])
        c.px(dx0 + 6, 20, yl[4])  # Brass drawer pull
    for lx in (4, 41):
        c.rect(lx, 19, lx + 2, 29, wd[3])
        c.vline(lx, 19, 29, cd[4])

    # 3/4 Plank Workbench Top Plane (x=3..44, y=11..18)
    c.poly([(5, 11), (42, 11), (44, 18), (3, 18)], cd[4])
    c.hline(5, 42, 11, cd[5])
    c.hline(4, 43, 15, wd[3])  # Plank seam
    c.hline(3, 44, 18, cd[5])

    # Twin brass V-vises clamped on bench holding a racing broom horizontally (y=7..14)
    for vx in (14, 28):
        c.rect(vx, 10, vx + 1, 13, yl[3])
    # Sleek mahogany broom handle (x=7..29, y=9..10) + bound birch tail on right (x=30..41, y=7..12)
    c.hline(7, 29, 9, fw[4])
    c.hline(7, 29, 10, fw[2])
    c.px(6, 10, fw[5])
    c.vline(30, 8, 11, yl[4])
    c.poly([(31, 8), (40, 7), (41, 12), (31, 11)], st[3])
    c.hline(32, 40, 8, st[5])
    c.hline(32, 40, 11, cd[2])

    # Clutter on bench front plane:
    # 1) Round brass handle-polish wax tin + lid (x=7..11, y=14..17)
    c.ellipse(9.0, 15.5, 2.5, 1.6, yl[3])
    c.ellipse(9.0, 15.0, 1.8, 1.0, R["cream"][5])
    # 2) Steel twig-trimming shears (x=18..24, y=14..17)
    c.line(18, 16, 23, 14, stl[5])
    c.line(18, 14, 23, 16, stl[4])
    c.px(18, 16, rd[3])
    c.px(18, 14, rd[3])
    # 3) Coiled brown leather grip strap (x=33..38, y=14..17)
    c.ellipse(35.5, 15.5, 2.5, 1.5, wd[2])
    c.px(35, 15, cd[4])

    c.shadow_under(4, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    c.px_if_opaque(9, 14, yl[5])
    c.px_if_opaque(21, 15, R["white"][6])
    c.px_if_opaque(30, 8, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. wz-w04-brm-hrn (2x3 = 32x48, Class B)
# Tall timber commentator lectern fitted with a giant brass acoustic megaphone horn.
# ---------------------------------------------------------------------------
def make_brm_hrn() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    yl = R["yellow"]
    og = R["orange"]
    rd = R["red"]
    cr = R["cream"]

    # Carved mahogany commentator podium pedestal (x=6..23, y=22..44)
    c.rect(5, 41, 24, 44, wd[2])
    c.hline(5, 24, 41, cd[4])
    c.rect(7, 25, 22, 40, wd[3])
    c.vline(7, 25, 40, cd[4])
    c.vline(22, 25, 40, dw[2])

    # Crimson & gold stadium crest banner draped on front of lectern
    c.rect(10, 26, 19, 37, rd[2])
    c.rect(11, 27, 18, 36, rd[3])
    c.frame(10, 26, 19, 37, yl[3])
    c.px(14, 31, yl[5])
    c.px(15, 31, yl[4])
    for tx in range(10, 20, 2):
        c.px(tx, 38, yl[4])

    # Slanted 3/4 lectern reading top + parchment commentary notes (x=5..24, y=20..25)
    c.poly([(7, 20), (22, 20), (24, 24), (5, 24)], cd[4])
    c.hline(5, 24, 24, cd[5])
    c.poly([(11, 21), (19, 21), (20, 23), (10, 23)], cr[5])
    c.hline(12, 17, 22, dw[2])

    # Brass swivel yoke & mouthpiece stem rising from lectern (x=11..15, y=15..20)
    c.rect(11, 16, 13, 20, yl[3])
    c.px(9, 15, og[3])  # Speaking mouthpiece cup on left

    # Giant flaring brass acoustic megaphone horn aimed upper-right/forward (x=9..27, y=4..17)
    c.poly([(10, 14), (22, 5), (26, 15), (11, 16)], og[3])
    c.poly([(10, 14), (22, 5), (24, 10), (10, 15)], yl[3])
    c.line(11, 13, 22, 6, yl[4])
    c.line(12, 13, 21, 7, yl[5])
    # Acoustic reinforcing brass ribs around cone
    c.line(15, 10, 16, 15, og[2])
    c.line(19, 8, 21, 15, og[2])

    # Wide elliptical horn bell mouth opening on right (cx=24, cy=10, rx=3.2, ry=5.5)
    c.ellipse(24.0, 10.2, 3.2, 5.4, yl[4])
    c.ellipse(24.3, 10.4, 2.0, 3.8, og[1])
    c.ellipse(24.6, 10.5, 1.2, 2.4, dw[0])

    c.shadow_under(5, 25, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline gleaming brass horn highlights
    c.px_if_opaque(22, 5, R["white"][6])
    c.px_if_opaque(18, 9, R["white"][6])
    c.px_if_opaque(23, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. wz-w04-brm-bnc (3x2 = 48x32, Class B)
# Sturdy dark-oak locker bench lined with leather goalkeeper gloves and flying goggles.
# ---------------------------------------------------------------------------
def make_brm_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    stl = R["steel"]
    yl = R["yellow"]
    rd = R["red"]
    gls = R["glass"]

    # Lower boot/gear slat shelf & stowed leather shin-guards underneath (y=24..27)
    c.rect(7, 25, 40, 26, dw[2])
    c.hline(7, 40, 25, wd[3])
    # Leather shin guards & rolled strap under bench
    c.rect(13, 23, 17, 25, wd[4])
    c.rect(30, 23, 35, 25, rd[2])

    # Low stadium backrest rail + wrought-iron brackets (x=5..42, y=8..14)
    for bx in (8, 23, 39):
        c.rect(bx, 10, bx + 1, 15, stl[2])
    c.rect(5, 8, 42, 11, wd[3])
    c.hline(5, 42, 8, cd[5])
    c.hline(5, 42, 11, dw[2])

    # 3/4 Dark-oak plank bench seat (top plane y=14..20, front lip y=21..22, legs y=22..28)
    c.poly([(5, 14), (42, 14), (44, 20), (3, 20)], wd[4])
    c.hline(5, 42, 14, cd[5])
    c.hline(4, 43, 17, dw[2])  # Plank split seam
    c.hline(3, 44, 20, cd[4])
    c.rect(3, 21, 44, 22, wd[2])
    for lx in (5, 22, 40):
        c.rect(lx, 22, lx + 2, 28, dw[3])
        c.vline(lx, 22, 28, wd[4])
        c.px(lx + 1, 22, yl[3])  # Brass bolt

    # Props resting on bench seat:
    # 1) Folded crimson-and-gold team cape/jersey on left (x=7..15, y=13..19)
    c.poly([(8, 13), (15, 13), (16, 18), (7, 18)], rd[3])
    c.hline(8, 15, 14, rd[4])
    c.hline(7, 16, 17, yl[4])

    # 2) Brass-rimmed cyan-glass flying goggles in middle (x=19..27, y=15..18)
    c.hline(19, 27, 16, dw[1])  # Headband strap
    c.rect(20, 15, 22, 17, yl[3])
    c.rect(24, 15, 26, 17, yl[3])
    c.px(21, 16, gls[5])
    c.px(25, 16, gls[5])

    # 3) Pair of padded brown leather goalkeeper gloves on right (x=31..40, y=14..18)
    c.rect(31, 15, 34, 18, cd[3])
    c.hline(31, 34, 15, cd[5])
    c.rect(36, 14, 39, 17, cd[3])
    c.hline(36, 39, 14, cd[5])

    c.shadow_under(4, 44, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # Cyan lens glints on flying goggles
    c.px_if_opaque(21, 15, gls[6])
    c.px_if_opaque(25, 15, gls[6])
    return c


# ---------------------------------------------------------------------------
# 10. wz-w04-brm-mrk (4x3 = 64x48, Class C, decal=True)
# Flat painted crisp white circular center-field start ring on lush stadium turf.
# ---------------------------------------------------------------------------
def make_brm_mrk() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    # Flat walkable floor decal: ZERO vertical walls, ZERO drop shadow, ZERO dark ink outline!
    lwn = R["lawn"]
    mos = R["moss"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]

    cx, cy = 31.5, 23.5
    rx_o, ry_o = 26.5, 18.5

    # Soft mown turf apron halo hugging the chalk ring (low-contrast Beodeul turf tones)
    c.ellipse_band(cx, cy, rx_o + 2.2, ry_o + 1.8, rx_o - 3.8, ry_o - 3.2, lwn[2])
    c.ellipse_band(cx, cy, rx_o + 1.2, ry_o + 1.0, rx_o - 2.8, ry_o - 2.4, lwn[3])
    # Center turf medallion patch under kickoff spot
    c.ellipse(cx, cy, 8.5, 6.0, lwn[2])
    c.ellipse(cx, cy, 7.0, 4.8, lwn[3])
    for ty in range(int(cy - 4), int(cy + 5), 2):
        c.hline(int(cx - 5), int(cx + 5), ty, mos[3])

    # Horizontal stadium halfway chalk line segments crossing through ring
    c.rect(1, 22, 62, 25, lwn[2])
    c.hline(2, 61, 23, cw[4])
    c.hline(2, 61, 24, wh[5])

    # Crisp 3/4 foreshortened painted white chalk outer center ring
    c.ellipse_band(cx, cy, rx_o, ry_o, rx_o - 2.4, ry_o - 1.9, cw[3])
    c.ellipse_band(cx, cy, rx_o - 0.4, ry_o - 0.3, rx_o - 1.9, ry_o - 1.5, wh[5])

    # Four cardinal chalk tick spurs & subtle golden release circle in center
    c.rect(30, 4, 33, 7, wh[5])
    c.rect(30, 40, 33, 43, cw[4])
    c.ellipse_band(cx, cy, 5.2, 3.8, 3.4, 2.3, wh[5])
    c.ellipse(cx, cy, 2.0, 1.5, yl[4])
    c.px(31, 23, wh[6])

    # Organic grass blade overlaps breaking up chalk edge softly (2-3px tufts, zero pepper noise)
    for gx, gy in ((14, 9), (48, 9), (12, 37), (50, 37), (6, 23), (57, 24)):
        c.hline(gx, gx + 1, gy, lwn[4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w04-brm-hop", 3, 5, "Class C", make_brm_hop),
    ("wz-w04-brm-rck", 3, 2, "Class B", make_brm_rck),
    ("wz-w04-brm-chs", 2, 2, "Class B", make_brm_chs),
    ("wz-w04-brm-scb", 4, 3, "Class C", make_brm_scb),
    ("wz-w04-brm-tnt", 4, 3, "Class C", make_brm_tnt),
    ("wz-w04-brm-bnr", 2, 4, "Class C", make_brm_bnr),
    ("wz-w04-brm-wrp", 3, 2, "Class B", make_brm_wrp),
    ("wz-w04-brm-hrn", 2, 3, "Class B", make_brm_hrn),
    ("wz-w04-brm-bnc", 3, 2, "Class B", make_brm_bnc),
    ("wz-w04-brm-mrk", 4, 3, "Class C", make_brm_mrk),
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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 464
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 19, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W04 Wizarding World - Batch w04_b06 Broom Stadium, Hoops & Gear (4x QA | fable-city.json)",
        fill=(244, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 29, 38, 255),
            outline=(86, 70, 78, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 336
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 44, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 53, 64, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 70, 84, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 70, 84, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 98, 106, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 40, 50, 255), outline=(122, 102, 110, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 168, 160, 255))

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

    verify_against_catalog("w04_b06", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
