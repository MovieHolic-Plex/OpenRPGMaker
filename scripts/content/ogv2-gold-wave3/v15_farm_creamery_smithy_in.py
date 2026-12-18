#!/usr/bin/env python3
"""
Worker V15 — farm-valley 3/4 Creamery, Barn Vet/Tack & Smithy/Carpentry Interiors (11 Gold Standard Sprites)
Locked palette: harness/object-gen-v2/palettes/farm-valley.json (pv=0, av=0, #000000=0)

Reference anchors matched:
  - tiledata/farm-valley/ogv2-w12/pieces/fm-in-barn-stall-partition.png (timber joinery, iron hardware, crisp 3/4 depth)
  - tiledata/farm-valley/ogv2-w12/pieces/fm-prop-milk-churn-cart.png (gleaming dairy steel/coolwhite cylinders, butter & cream tones)
  - tiledata/farm-valley/ogv2-f180/pieces/fm-f18-in-farm-tool-wall.png (wall_mounted hanging plaque & cast wall shadow)

Sprites authored (16px grid, ZERO text/letters, emerald-green vet cross green[4] ONLY — NEVER red):
  1.  fm-f18-in-stainless-milk-vat   (3x2 = 48x32 px, low_furniture)  — 유제품 살균 우유 탱크
  2.  fm-f18-in-cheese-aging-shelf   (3x3 = 48x48 px, tall_furniture) — 치즈 휠 숙성 나무 선반
  3.  fm-f18-in-butter-packing-table (3x2 = 48x32 px, low_furniture)  — 수제 버터 성형 작업대
  4.  fm-f18-in-saddle-tack-rack     (2x2 = 32x32 px, low_furniture)  — 가죽 안장·고삐 거치대
  5.  fm-f18-in-vet-exam-table       (3x2 = 48x32 px, low_furniture)  — 가축 진료 검사대 (emerald cross green[4], ZERO red)
  6.  fm-f18-in-incubator-brooder    (2x2 = 32x32 px, low_furniture)  — 병아리 온열 부화기
  7.  fm-f18-in-coal-bellows-forge   (3x3 = 48x48 px, tall_furniture) — 시골 대장간 풀무 화덕
  8.  fm-f18-in-anvil-stump-quench   (2x2 = 32x32 px, low_furniture)  — 모루 나무토막·담금질 물통
  9.  fm-f18-in-plowshare-rack       (3x2 = 48x32 px, low_furniture)  — 쟁기날·낫 수리 선반
  10. fm-f18-in-carpentry-sawbench   (3x2 = 48x32 px, low_furniture)  — 목공 대패·톱 작업대
  11. fm-f18-in-horseshoe-wall-board (2x2 = 32x32 px, wall_mounted)   — 편자·연장 벽걸이 판 (hang=True)
"""

from __future__ import annotations

import argparse
import json
import math
import shutil
import sys
import tempfile
from pathlib import Path
from typing import Callable, Dict, List, Optional, Sequence, Tuple

from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))
from objectgen_v2.palette import load_palette as load_allowed_rgb, verify_sprite  # noqa: E402

RGBA = Tuple[int, int, int, int]
Palette = Dict[str, List[RGBA]]

DEFAULT_PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
DEFAULT_OUT_DIR = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/pieces"
DEFAULT_META_PATH = REPO_ROOT / "tiledata/farm-valley/ogv2-f180/meta_v15.json"


# =============================================================================
# Locked Palette Loader & Crisp 1x Binary-Alpha Pixel Canvas
# =============================================================================


def load_ramps(path: Path) -> Palette:
    raw = json.loads(path.read_text(encoding="utf-8"))
    pal: Palette = {}
    for ramp_name, hex_list in raw["ramps"].items():
        cols: List[RGBA] = []
        for hx in hex_list:
            h = hx.strip().lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            if rgb == (0, 0, 0):
                raise ValueError(f"Pure black #000000 forbidden in {ramp_name}")
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        pal[ramp_name] = cols
    return pal


def hnoise(x: int, y: int, seed: int = 0) -> int:
    """Deterministic spatial hash in 0..255 for wood grain, stone, and metal brushed texture."""
    n = (x * 73856093) ^ (y * 19349663) ^ (seed * 83492791)
    n = ((n >> 13) ^ n) * 1274126177
    return ((n >> 16) ^ n) & 0xFF


class PixelCanvas:
    """Integer-grid RGBA canvas guaranteeing strict binary alpha (0 or 255)."""

    def __init__(self, width: int, height: int) -> None:
        if width <= 0 or height <= 0 or width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def put_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = col

    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[x, y] = col

    def stroke_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if 0 <= y < self.h:
            lo, hi = (x0, x1) if x0 <= x1 else (x1, x0)
            for x in range(max(0, lo), min(self.w, hi + 1)):
                self.px[x, y] = col

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if 0 <= x < self.w:
            lo, hi = (y0, y1) if y0 <= y1 else (y1, y0)
            for y in range(max(0, lo), min(self.h, hi + 1)):
                self.px[x, y] = col

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.put(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px[x, y] = col


def draw_ground_shadow(c: PixelCanvas, x0: int, x1: int, y0: int, y1: int, pal: Palette) -> None:
    """Crisp binary-alpha rounded ground contact shadow matching farm-valley reference furniture."""
    pav = pal["pavement"]
    ink = pal["ink"]
    for y in range(y0, y1 + 1):
        inset = 2 if y in (y0, y1) else (1 if y == y1 - 1 else 0)
        for x in range(x0 + inset, x1 - inset + 1):
            is_rim = y == y1 or x in (x0 + inset, x1 - inset)
            c.put(x, y, pav[1] if is_rim else ink[1])


def draw_cheese_wheel(
    c: PixelCanvas,
    cx: int,
    top_y: int,
    rx: int,
    ry: int,
    h_side: int,
    top_light: RGBA,
    top_mid: RGBA,
    side_hi: RGBA,
    side_mid: RGBA,
    side_sh: RGBA,
    outline: RGBA,
    cut_wedge: bool = False,
    paste_light: Optional[RGBA] = None,
    paste_mid: Optional[RGBA] = None,
) -> None:
    """Draw a crisp 3/4 cylindrical cheese wheel with optional cut wedge showing interior paste."""
    # Outer silhouette + side drum
    for y in range(top_y - ry - 1, top_y + ry + h_side + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            # Top ellipse test
            dx = (x - cx) / max(1.0, float(rx))
            dy_top = (y - top_y) / max(1.0, float(ry))
            dy_bot = (y - (top_y + h_side)) / max(1.0, float(ry))
            in_top = (dx * dx + dy_top * dy_top) <= 1.05
            in_bot = (dx * dx + dy_bot * dy_bot) <= 1.05
            in_mid = (abs(x - cx) <= rx) and (top_y <= y <= top_y + h_side)
            if in_top or in_bot or in_mid:
                # Check if outline
                dx_in = (x - cx) / max(0.5, float(rx - 0.9))
                dy_top_in = (y - top_y) / max(0.5, float(ry - 0.85))
                dy_bot_in = (y - (top_y + h_side)) / max(0.5, float(ry - 0.85))
                inner_top = (dx_in * dx_in + dy_top_in * dy_top_in) <= 1.0
                inner_bot = (dx_in * dx_in + dy_bot_in * dy_bot_in) <= 1.0
                inner_mid = (abs(x - cx) <= rx - 1) and (top_y <= y <= top_y + h_side)
                if not (inner_top or inner_bot or inner_mid):
                    c.put(x, y, outline)
                elif inner_top:
                    col = top_light if (x - cx + (y - top_y) * 2) < 0 else top_mid
                    c.put(x, y, col)
                else:
                    # Cylindrical front shading
                    rel = (x - cx) / max(1.0, float(rx))
                    if rel < -0.35:
                        col = side_mid
                    elif rel < 0.05:
                        col = side_hi
                    elif rel < 0.55:
                        col = side_mid
                    else:
                        col = side_sh
                    # Crisp rim between top face and front rind
                    if abs(dy_top - 1.0) < 0.38 and y >= top_y:
                        col = top_light if rel < 0.15 else side_hi
                    c.put(x, y, col)

    if cut_wedge and paste_light is not None and paste_mid is not None:
        # Cut a clean 3/4 wedge on the front-right showing pale creamy interior
        for y in range(top_y, top_y + h_side + 1):
            c.put(cx + 1, y, paste_light)
            c.put(cx + 2, y, paste_mid)
            if cx + 3 <= cx + rx - 1:
                c.put(cx + 3, y, paste_mid)
        c.put(cx, top_y, outline)
        c.put(cx + 2, top_y + 1, side_mid)  # tiny cheese eye!


# =============================================================================
# 1. fm-f18-in-stainless-milk-vat (3x2 = 48x32 px, low_furniture)
# =============================================================================


def build_stainless_milk_vat(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    crm = pal["cream"]
    yel = pal["yellow"]
    cha = pal["cha"]
    blu = pal["blue"]
    org = pal["orange"]
    tl = pal["teal"]

    # Ground shadow under main vat + milk catch pail
    draw_ground_shadow(c, 5, 45, 28, 30, pal)

    # Four sturdy flanged stainless legs (back pair + front pair)
    for lx in (9, 34):
        c.fill_rect(lx, 24, lx + 3, 29, ink[0])
        c.fill_rect(lx + 1, 25, lx + 2, 28, stl[3])
        c.put(lx + 1, 26, cw[4])
        c.hline(lx, lx + 3, 29, stl[1])
    for lx in (14, 29):
        c.fill_rect(lx, 25, lx + 2, 27, stl[1])

    # Cylindrical vat geometry: center x=22, rx=16 (x=6..38), top ellipse cy=9, ry=5, bottom ellipse cy=23, ry=4
    cx = 22
    rx = 16
    top_cy = 9
    top_ry = 5
    bot_cy = 23
    bot_ry = 4

    # Draw main outer silhouette & cylindrical stainless body
    for y in range(top_cy - top_ry - 1, bot_cy + bot_ry + 2):
        for x in range(cx - rx - 1, cx + rx + 2):
            dx = (x - cx) / float(rx)
            dy_t = (y - top_cy) / float(top_ry)
            dy_b = (y - bot_cy) / float(bot_ry)
            in_t = dx * dx + dy_t * dy_t <= 1.04
            in_b = dx * dx + dy_b * dy_b <= 1.04
            in_m = abs(x - cx) <= rx and top_cy <= y <= bot_cy
            if not (in_t or in_b or in_m):
                continue

            dx_i = (x - cx) / float(rx - 1.0)
            dy_ti = (y - top_cy) / float(top_ry - 0.95)
            dy_bi = (y - bot_cy) / float(bot_ry - 0.95)
            in_ti = dx_i * dx_i + dy_ti * dy_ti <= 1.0
            in_bi = dx_i * dx_i + dy_bi * dy_bi <= 1.0
            in_mi = abs(x - cx) <= rx - 1 and top_cy <= y <= bot_cy
            if not (in_ti or in_bi or in_mi):
                c.put(x, y, ink[0])
                continue

            if in_ti:
                # Top 3/4 interior & half-hinged cover!
                if x < cx - 1:
                    # Hinged brushed stainless lid on left half
                    shade = cw[4] if (x + y) % 5 != 0 else cw[5]
                    if y <= top_cy - 3:
                        shade = cw[3]
                    elif y >= top_cy + 2:
                        shade = wh[6]
                    c.put(x, y, shade)
                elif x in (cx - 1, cx):
                    # Center bridge seam
                    c.put(x, y, stl[2])
                else:
                    # Open inspection half showing swirling warm pasteurized milk!
                    dx_m = (x - cx) / float(rx - 2.5)
                    dy_m = (y - (top_cy + 0.8)) / float(top_ry - 1.5)
                    if dx_m * dx_m + dy_m * dy_m <= 1.0 and y >= top_cy - 2:
                        swirl = ((x - cx) + (y - top_cy) * 2) % 5
                        if swirl in (0, 1):
                            c.put(x, y, wh[6])
                        elif swirl == 2:
                            c.put(x, y, crm[6])
                        elif swirl == 3:
                            c.put(x, y, yel[5])
                        else:
                            c.put(x, y, crm[5])
                    else:
                        # Inner stainless tank wall above milk surface
                        c.put(x, y, stl[3] if y < top_cy else cw[3])
            else:
                # Front curved stainless steel jacket with crisp vertical specular bands
                rel = x - cx  # -15..+15
                if rel <= -13:
                    col = stl[2]
                elif rel <= -10:
                    col = cw[2]
                elif rel <= -6:
                    col = wh[6] if rel in (-8, -7) else cw[5]
                elif rel <= -2:
                    col = cw[4]
                elif rel <= 4:
                    col = cw[3] if (x + y) % 7 != 0 else stl[5]
                elif rel <= 9:
                    col = stl[4]
                elif rel <= 11:
                    # Secondary rim reflection on right curve
                    col = cw[4]
                elif rel <= 13:
                    col = stl[3]
                else:
                    col = stl[1]

                # Bottom curve bevel darkening
                if dy_b > 0.72 and y > bot_cy:
                    col = stl[1] if rel > 3 else stl[2]
                c.put(x, y, col)

    # Crisp elliptical front-top stainless rim lip (separating top plane from drum wall)
    for x in range(cx - rx + 1, cx + rx):
        dx = (x - cx) / float(rx - 0.5)
        ry_off = int(round(math.sqrt(max(0.0, 1.0 - dx * dx)) * top_ry))
        rim_y = top_cy + ry_off
        c.put(x, rim_y, ink[0])
        if rim_y - 1 >= top_cy:
            c.put(x, rim_y - 1, wh[6] if x < cx + 4 else cw[4])

    # Mid-body sanitary jacket seam band with rivets
    for x in range(cx - rx + 1, cx + rx):
        dx = (x - cx) / float(rx)
        curve_y = 18 + int(round(math.sqrt(max(0.0, 1.0 - dx * dx)) * 2.2))
        c.put(x, curve_y, stl[2] if x > cx + 6 else stl[3])
        if (x - cx) % 5 == 0 and abs(x - cx) <= 13:
            c.put(x, curve_y - 1, wh[6] if x < cx else cw[4])

    # Left lid handle
    c.hline(11, 15, 8, ink[0])
    c.hline(12, 14, 7, wh[6])
    c.put(11, 9, stl[2])
    c.put(15, 9, stl[2])

    # Agitator paddle shaft & blades stirring inside the milk (right half x=25..33, y=7..11)
    c.vline(27, 6, 11, stl[1])
    c.vline(28, 6, 11, cw[5])
    # Submerged stainless paddle blades + milk ripple
    c.hline(24, 31, 10, stl[4])
    c.hline(25, 30, 9, cw[5])
    c.put(24, 11, wh[6])
    c.put(31, 11, wh[6])

    # Overhead agitator motor & gearbox bridge across center (x=19..28, y=1..10)
    c.fill_rect(19, 5, 29, 8, ink[0])
    c.fill_rect(20, 6, 28, 7, cw[4])
    c.hline(20, 27, 6, wh[6])
    # Vertical cylindrical drive motor on top of bridge (x=21..26, y=1..6)
    c.fill_rect(21, 1, 26, 6, ink[0])
    c.fill_rect(22, 2, 25, 5, tl[2])
    c.vline(22, 2, 5, tl[4])
    c.vline(23, 2, 5, cw[4])
    c.hline(22, 25, 2, cw[5])

    # Circular analog temperature dial gauge on front-right jacket (cx=27, cy=17, r=3.5)
    c.fill_rect(24, 14, 30, 20, ink[0])
    c.put(24, 14, cw[3])
    c.put(30, 14, stl[3])
    c.put(24, 20, stl[3])
    c.put(30, 20, stl[2])
    # Brass bezel & crisp white dial face
    c.stroke_rect(25, 15, 29, 19, cha[5])
    c.fill_rect(26, 16, 28, 18, wh[6])
    c.put(26, 16, blu[4])   # cool zone tick
    c.put(28, 16, org[3])   # pasteurization warm zone tick (amber/orange, NOT red)
    c.put(27, 17, ink[0])   # pivot
    c.put(28, 17, ink[0])   # needle pointing to pasteurization temp

    # Brass/copper sanitary butterfly valve & spout on lower-right + stainless milk pail
    c.fill_rect(36, 21, 41, 24, ink[0])
    c.hline(37, 40, 22, cha[6])
    c.hline(37, 40, 23, cha[4])
    # Valve T-lever (teal/brass sanitary grip)
    c.vline(39, 19, 21, ink[0])
    c.hline(38, 40, 19, tl[4])
    c.put(39, 20, cha[6])
    # Spout nozzle + white stream of milk into small catch pail (x=39..45, y=24..29)
    c.put(41, 24, stl[4])
    c.vline(42, 24, 26, wh[6])
    c.fill_rect(39, 25, 45, 29, ink[0])
    c.hline(40, 44, 25, wh[6])  # fresh milk brim in pail
    for py in range(26, 29):
        c.put(40, py, cw[3])
        c.put(41, py, wh[6])
        c.put(42, py, cw[4])
        c.put(43, py, stl[4])
        c.put(44, py, stl[2])

    return c


# =============================================================================
# 2. fm-f18-in-cheese-aging-shelf (3x3 = 48x48 px, tall_furniture)
# =============================================================================


def build_cheese_aging_shelf(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    org = pal["orange"]
    wh = pal["white"]
    crm = pal["cream"]
    mid = pal["midori"]
    gls = pal["glass"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 44, 45, 47, pal)

    # Recessed dark cellar rack interior backing (x=5..42, y=6..43) so golden wheels pop
    c.fill_rect(4, 5, 43, 44, dw[0])
    for y in range(6, 43):
        for x in range(6, 42):
            # Subtle vertical slatted back-board depth
            if x % 6 == 0:
                c.put(x, y, dw[0])
            else:
                c.put(x, y, dw[2] if (hnoise(x, y, 17) & 3) == 0 else dw[1])

    # Top 3/4 cedar plank crown (x=3..44, y=3..8) — shows horizontal top plane clearly!
    c.fill_rect(3, 3, 44, 8, dw[0])
    for y in range(4, 7):
        for x in range(4, 43):
            grain = hnoise(x // 3, y, 21) % 3
            col = ced[6] if y == 4 else (ced[5] if grain != 0 else ced[4])
            c.put(x, y, col)
    # Front thickness fascia of top shelf
    c.hline(4, 43, 7, flw[3])
    c.hline(4, 43, 8, dw[0])

    # Small top-of-rack creamery items (brine jar + wooden rind brush + mini goat cheeses)
    # Glass brine jar on top-left (x=7..12, y=0..5)
    c.fill_rect(7, 1, 12, 5, ink[0])
    c.hline(8, 11, 0, cha[5])
    c.hline(8, 11, 1, cha[6])
    c.fill_rect(8, 2, 11, 4, gls[5])
    c.put(8, 2, wh[6])
    c.put(9, 3, yel[4])
    c.put(10, 3, yel[5])
    # Two small herb-dusted chèvre rounds on a slate/wood board (x=16..27, y=2..5)
    c.hline(15, 28, 5, wd[2])
    for gx in (18, 24):
        c.fill_rect(gx - 2, 2, gx + 2, 4, ink[0])
        c.hline(gx - 1, gx + 1, 2, wh[6])
        c.hline(gx - 1, gx + 1, 3, crm[5])
        c.put(gx, 2, mid[5])  # rosemary/herb fleck
    # Wooden cheese-turning brush on top-right (x=32..40, y=3..5)
    c.fill_rect(32, 3, 40, 5, dw[0])
    c.hline(33, 39, 3, cha[6])
    c.hline(33, 39, 4, yel[4])

    # Shelf Y positions (3 aging tiers below top crown):
    # Tier 1 shelf at y=18..20, Tier 2 shelf at y=30..32, Tier 3 bottom deck at y=41..43
    shelf_ys = [18, 30, 41]

    # --- TIER 1 CHEESES (y=10..18): Golden Waxed Gouda (one cut!) + Bloomy White Brie ---
    # Left: Large golden-yellow Gouda wheel with cut wedge (cx=13, top_y=12, rx=5, ry=2, h=5)
    draw_cheese_wheel(
        c, 13, 12, 5, 2, 5,
        top_light=yel[5], top_mid=cha[7],
        side_hi=cha[7], side_mid=cha[6], side_sh=yel[2],
        outline=dw[0],
        cut_wedge=True, paste_light=wh[6], paste_mid=yel[5],
    )
    # Center: Double-stacked golden waxed Gouda wheels (cx=25)
    draw_cheese_wheel(
        c, 25, 14, 5, 2, 3,
        top_light=cha[7], top_mid=cha[6],
        side_hi=cha[6], side_mid=cha[5], side_sh=cha[3],
        outline=dw[0],
    )
    draw_cheese_wheel(
        c, 25, 10, 4, 2, 3,
        top_light=yel[5], top_mid=yel[4],
        side_hi=yel[5], side_mid=yel[3], side_sh=yel[2],
        outline=dw[0],
    )
    # Right: Soft white bloomy-rind Brie stack (cx=36)
    draw_cheese_wheel(
        c, 36, 14, 4, 2, 3,
        top_light=wh[6], top_mid=crm[5],
        side_hi=wh[6], side_mid=crm[4], side_sh=crm[2],
        outline=ink[0],
    )
    draw_cheese_wheel(
        c, 36, 11, 3, 1, 2,
        top_light=wh[6], top_mid=wh[5],
        side_hi=wh[6], side_mid=crm[5], side_sh=crm[3],
        outline=ink[0],
    )

    # --- TIER 2 CHEESES (y=22..30): Aged Amber Cheddar, Herb Tomme & Waxed Edam ---
    # Left: Deep amber-orange clothbound Cheddar drum (cx=12, top_y=23, rx=5, ry=2, h=6)
    draw_cheese_wheel(
        c, 12, 23, 5, 2, 6,
        top_light=aka[7], top_mid=aka[6],
        side_hi=aka[6], side_mid=aka[5], side_sh=aka[3],
        outline=dw[0],
    )
    # Center: Sage-herb crusted Alpine Tomme wheel (cx=24, top_y=24, rx=5, ry=2, h=5)
    draw_cheese_wheel(
        c, 24, 24, 5, 2, 5,
        top_light=mid[7], top_mid=mid[6],
        side_hi=mid[6], side_mid=mid[5], side_sh=mid[3],
        outline=dw[0],
        cut_wedge=True, paste_light=wh[6], paste_mid=yel[5],
    )
    # Right: Two plump round golden-orange Edam/Mimolette balls (cx=34 and cx=39)
    draw_cheese_wheel(
        c, 35, 24, 4, 2, 5,
        top_light=org[5], top_mid=org[4],
        side_hi=aka[6], side_mid=aka[5], side_sh=org[2],
        outline=dw[0],
    )

    # --- TIER 3 CHEESES (y=33..41): Heavy Cellar Parmesan / Gruyère Drums ---
    # Left-center: Wide heavy Gruyère wheel bound with twine (cx=15, top_y=34, rx=6, ry=2, h=6)
    draw_cheese_wheel(
        c, 15, 34, 6, 2, 6,
        top_light=yel[5], top_mid=yel[4],
        side_hi=cha[7], side_mid=cha[5], side_sh=cha[3],
        outline=dw[0],
    )
    c.hline(10, 20, 38, crm[5])  # aging twine band
    # Right-center: Wide oiled-rind aged Parmigiano drum (cx=32, top_y=34, rx=6, ry=2, h=6)
    draw_cheese_wheel(
        c, 32, 34, 6, 2, 6,
        top_light=cha[7], top_mid=cha[6],
        side_hi=cha[6], side_mid=cha[4], side_sh=wd[2],
        outline=dw[0],
    )
    c.hline(27, 37, 38, yel[4])

    # Draw the 3 slatted cedar shelf planes OVER wheel bottoms so wheels sit solidly inside
    for sy in shelf_ys:
        c.hline(4, 43, sy, ced[6])      # crisp 3/4 top edge of cedar slat
        c.hline(4, 43, sy + 1, flw[3])  # front slat face
        c.hline(4, 43, sy + 2, dw[0])   # underside shadow line
        # Slat notches across shelf edge
        for sx in range(9, 41, 6):
            c.put(sx, sy, ced[4])
            c.put(sx, sy + 1, wd[2])

    # Front vertical cedar upright posts (left x=3..6, right x=41..44) + iron bracket studs
    for px0 in (3, 41):
        c.fill_rect(px0, 3, px0 + 3, 46, dw[0])
        for y in range(4, 46):
            c.put(px0 + 1, y, ced[5] if (y % 7) != 0 else ced[6])
            c.put(px0 + 2, y, flw[3] if (y % 5) != 0 else flw[2])
        # Peg/joinery dowels at each shelf intersection
        for sy in [6] + shelf_ys:
            c.put(px0 + 1, sy + 1, cha[7])
            c.put(px0 + 2, sy + 1, wd[1])

    # Middle thin vertical divider brace on front-back frame (x=20 for structural realism, behind shelves)
    for sy_top, sy_bot in ((9, 17), (21, 29), (33, 40)):
        for y in range(sy_top, sy_bot + 1):
            if c.get(20, y) in (dw[0], dw[1], dw[2]):
                c.put(20, y, wd[3])

    return c


# =============================================================================
# 3. fm-f18-in-butter-packing-table (3x2 = 48x32 px, low_furniture)
# =============================================================================


def build_butter_packing_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    yel = pal["yellow"]
    wh = pal["white"]
    crm = pal["cream"]
    gls = pal["glass"]
    blu = pal["blue"]
    tl = pal["teal"]
    stl = pal["steel"]

    # Ground shadow
    draw_ground_shadow(c, 3, 44, 28, 30, pal)

    # Back table legs & lower slatted storage shelf (y=20..28)
    for lx in (7, 38):
        c.fill_rect(lx, 20, lx + 2, 27, dw[1])
    # Lower shelf plane (x=6..41, y=23..26)
    c.fill_rect(6, 23, 41, 26, dw[0])
    c.hline(7, 40, 24, ced[4])
    c.hline(7, 40, 25, flw[2])

    # Items tucked on lower shelf: folded white cheesecloth stack (left) & spare oak molds + crock (right)
    c.fill_rect(10, 20, 18, 24, ink[0])
    c.hline(11, 17, 21, wh[6])
    c.hline(11, 17, 22, crm[5])
    c.hline(11, 17, 23, wh[5])
    # Blue-striped stoneware butter crock on lower shelf (x=22..28, y=19..24)
    c.fill_rect(22, 20, 28, 24, ink[0])
    c.fill_rect(23, 21, 27, 23, crm[5])
    c.hline(23, 27, 22, blu[3])
    c.put(24, 21, wh[6])
    # Spare wooden mold box (x=31..37, y=20..24)
    c.fill_rect(31, 20, 37, 24, dw[0])
    c.fill_rect(32, 21, 36, 23, cha[5])
    c.hline(32, 36, 21, cha[6])

    # Front turned maple legs (left x=4..7, right x=40..43, y=18..29)
    for lx in (4, 40):
        c.fill_rect(lx, 18, lx + 3, 29, dw[0])
        for y in range(19, 29):
            c.put(lx + 1, y, ced[6] if y in (20, 24) else ced[5])
            c.put(lx + 2, y, flw[3] if y != 22 else flw[2])

    # Thick maple butcher-block 3/4 tabletop (x=2..45, top y=7..16, front end-grain block edge y=17..20)
    c.fill_rect(2, 7, 45, 20, dw[0])
    # Top horizontal butcher-block surface (y=8..16)
    for y in range(8, 17):
        for x in range(3, 45):
            # Parquet maple butcher-block strips
            strip = ((x // 4) + (y // 2)) % 3
            if y == 8:
                col = ced[6]
            elif strip == 0:
                col = ced[6]
            elif strip == 1:
                col = ced[5]
            else:
                col = cha[7] if (x + y) % 2 == 0 else ced[4]
            c.put(x, y, col)
    # Crisp front highlight rim + thick end-grain butcher block fascia (y=17..19)
    c.hline(3, 44, 16, wh[5])
    for x in range(3, 45):
        end_block = (x // 3) % 3
        c.put(x, 17, cha[6] if end_block == 0 else (ced[4] if end_block == 1 else flw[3]))
        c.put(x, 18, flw[3] if end_block != 2 else flw[2])
        c.put(x, 19, wd[2])

    # --- TABLETOP PROPS (3/4 perspective) ---
    # 1) Left (x=5..17, y=8..15): Crisp white parchment sheet + 2 golden butter bricks + ribbed wood paddle
    c.fill_rect(5, 9, 17, 15, crm[3])
    c.fill_rect(6, 9, 16, 14, wh[6])
    c.put(5, 14, wh[5])
    c.put(17, 10, wh[5])
    # Back golden butter block (x=7..12, y=7..11)
    c.fill_rect(7, 7, 12, 11, dw[0])
    c.hline(8, 11, 8, yel[5])
    c.hline(8, 11, 9, cha[7])
    c.hline(8, 11, 10, cha[6])
    c.put(9, 8, wh[6])
    # Front stamped golden butter block (x=9..15, y=10..14)
    c.fill_rect(9, 10, 15, 14, dw[0])
    c.hline(10, 14, 11, yel[5])
    c.put(12, 11, cha[6])  # stamped relief motif on butter top
    c.hline(10, 14, 12, cha[7])
    c.hline(10, 14, 13, cha[5])
    # Wooden butter paddle next to parchment (x=15..18, y=12..15)
    c.line(15, 13, 18, 15, dw[0])
    c.line(15, 12, 18, 14, cha[5])

    # 2) Center (x=19..30, y=5..14): Carved oak butter press mold with plunger + unmolded butter loaf
    c.fill_rect(19, 7, 27, 14, dw[0])
    c.hline(20, 26, 8, cha[6])   # top rim of wooden mold
    c.hline(20, 26, 9, wd[3])    # hollow/butter inside mold
    c.hline(21, 25, 9, yel[5])   # butter peeking in mold
    for my in range(10, 14):
        c.put(20, my, cha[5])
        c.put(21, my, cha[6])
        c.put(22, my, flw[3])
        c.put(23, my, wd[2])     # dovetail/clasp seam
        c.put(24, my, cha[5])
        c.put(25, my, flw[3])
        c.put(26, my, wd[2])
    # Wooden T-plunger handle rising from center of mold (x=22..24, y=4..8)
    c.vline(23, 5, 8, dw[0])
    c.vline(22, 5, 7, cha[5])
    c.hline(21, 25, 4, dw[0])
    c.hline(21, 25, 5, cha[6])
    # Butter scoring knife in front-center (x=21..29, y=14..15)
    c.hline(22, 26, 15, stl[5])
    c.hline(27, 29, 15, wd[2])

    # 3) Right (x=31..43, y=2..14): Wire carrier holding 3 fresh glass milk & cream bottles
    bottle_specs = [
        (33, 3, blu[4]),   # Whole milk (blue foil cap)
        (37, 2, tl[4]),    # Sweet cream (teal foil cap)
        (40, 4, yel[4]),   # Golden buttermilk (gold foil cap)
    ]
    for bx, by, cap_col in bottle_specs:
        # Bottle neck & cap
        c.fill_rect(bx - 1, by, bx + 2, by + 2, ink[0])
        c.hline(bx, bx + 1, by, cap_col)
        c.hline(bx, bx + 1, by + 1, gls[6])
        # Bottle body filled with rich white milk
        c.fill_rect(bx - 2, by + 2, bx + 3, by + 9, ink[0])
        c.hline(bx - 1, bx + 2, by + 3, gls[5])
        for jy in range(by + 4, by + 9):
            c.put(bx - 1, jy, wh[6])
            c.put(bx, jy, wh[6] if jy < by + 7 else crm[6])
            c.put(bx + 1, jy, crm[5])
            c.put(bx + 2, jy, gls[4])
    # Galvanized wire milk-bottle basket rim around bottle bases (x=31..43, y=10..14)
    c.stroke_rect(31, 10, 43, 14, stl[2])
    c.hline(32, 42, 10, stl[5])
    c.hline(32, 42, 13, stl[4])
    for wx in (35, 39):
        c.vline(wx, 10, 14, stl[3])

    return c


# =============================================================================
# 4. fm-f18-in-saddle-tack-rack (2x2 = 32x32 px, low_furniture)
# =============================================================================


def build_saddle_tack_rack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    crm = pal["cream"]
    tl = pal["teal"]
    stl = pal["steel"]
    strw = pal["straw"]

    # Ground shadow
    draw_ground_shadow(c, 3, 28, 28, 30, pal)

    # Back A-frame legs (drawn first for true 3/4 depth)
    c.line(8, 8, 5, 27, dw[1])
    c.line(9, 8, 6, 27, wd[2])
    c.line(23, 8, 26, 27, dw[1])
    c.line(22, 8, 25, 27, wd[2])

    # Lower slatted grooming shelf between A-legs (x=6..25, y=22..25)
    c.fill_rect(6, 22, 25, 25, dw[0])
    c.hline(7, 24, 23, ced[5])
    c.hline(7, 24, 24, flw[3])

    # Grooming brush & curry comb on lower shelf (x=10..23, y=20..24)
    # Oval wooden dandy brush (x=10..16, y=20..23)
    c.fill_rect(10, 20, 16, 23, dw[0])
    c.hline(11, 15, 20, cha[6])
    c.hline(11, 15, 21, cha[5])
    c.hline(11, 15, 22, strw[4])  # stiff natural bristles
    # Brass/steel hoof pick & curry comb (x=18..23, y=21..23)
    c.fill_rect(18, 21, 23, 23, ink[0])
    c.hline(19, 21, 22, yel[4])
    c.put(22, 22, stl[5])

    # Front A-frame timber legs (left & right)
    for dy in range(0, 21):
        lx = 8 - (dy * 4) // 20
        rx = 23 + (dy * 4) // 20
        y = 9 + dy
        # Left front leg
        c.put(lx - 1, y, dw[0])
        c.put(lx, y, ced[5])
        c.put(lx + 1, y, flw[3])
        c.put(lx + 2, y, dw[0])
        # Right front leg
        c.put(rx - 2, y, dw[0])
        c.put(rx - 1, y, ced[5])
        c.put(rx, y, flw[2])
        c.put(rx + 1, y, dw[0])

    # Horizontal timber ridge bar (x=6..25, y=7..10)
    c.fill_rect(6, 7, 25, 10, dw[0])
    c.hline(7, 24, 8, ced[6])
    c.hline(7, 24, 9, flw[3])

    # Woven cream-and-teal wool saddle blanket draped under saddle (x=9..23, y=7..18)
    c.fill_rect(9, 13, 23, 18, dw[0])
    for y in range(14, 18):
        for x in range(10, 23):
            if y == 16:
                c.put(x, y, tl[3])
            else:
                c.put(x, y, crm[6] if (x + y) % 2 == 0 else crm[4])

    # Hand-tooled chestnut leather riding saddle over the ridge (x=8..23, y=3..17)
    # Saddle skirt & fender flap
    c.fill_rect(9, 6, 22, 15, dw[0])
    for y in range(7, 15):
        for x in range(10, 22):
            if y == 7:
                # Deeply contoured dark seat hollow in center
                col = cha[3] if 13 <= x <= 18 else aka[6]
            elif y <= 9:
                col = aka[5] if x < 16 else aka[4]
            else:
                # Stitched leather flap hanging down front
                if x in (10, 21) or y == 14:
                    # Pale contrast saddle stitching dots!
                    col = cha[7] if (x + y) % 2 == 0 else aka[3]
                else:
                    col = aka[5] if x < 15 else (aka[4] if x < 19 else aka[2])
            c.put(x, y, col)

    # Raised Western saddle horn & pommel swell on left (x=9..13, y=3..8)
    c.fill_rect(9, 4, 13, 8, dw[0])
    c.fill_rect(10, 3, 12, 5, dw[0])
    c.put(11, 4, aka[7])  # saddle horn cap
    c.hline(10, 12, 5, aka[6])
    c.hline(10, 12, 6, aka[5])
    c.put(12, 7, cha[3])

    # Raised curved cantle lip on right (x=19..23, y=4..8)
    c.fill_rect(19, 4, 23, 8, dw[0])
    c.hline(20, 22, 5, aka[6])
    c.hline(20, 22, 6, aka[4])
    c.put(19, 6, cha[2])

    # Brass concho rosette on saddle skirt
    c.put(12, 11, yel[5])
    c.put(19, 11, yel[4])

    # Leather stirrup strap & gleaming steel stirrup iron dangling at center (x=14..18, y=13..21)
    c.vline(15, 12, 18, dw[0])
    c.vline(16, 12, 18, aka[3])
    # Steel stirrup loop
    c.fill_rect(14, 18, 18, 21, ink[0])
    c.put(15, 19, stl[6])
    c.put(17, 19, stl[4])
    c.hline(15, 17, 20, stl[5])

    # Hanging leather bridle, browband & steel snaffle bit on left timber peg (x=3..8, y=8..21)
    c.fill_rect(4, 8, 7, 10, dw[0])
    c.put(5, 9, yel[5])  # brass tack peg
    # Looped dark leather reins & headstall straps
    for by in range(10, 20):
        c.put(4, by, dw[0])
        c.put(5, by, wd[2] if by % 2 == 0 else cha[3])
        c.put(7, by, dw[0])
        if by >= 12:
            c.put(6, by, dw[1])
    c.hline(4, 7, 20, dw[0])
    # Steel snaffle bit rings gleaming at y=16..18
    c.fill_rect(3, 15, 5, 17, stl[5])
    c.put(4, 16, dw[0])
    c.fill_rect(6, 15, 8, 17, stl[4])
    c.put(7, 16, dw[0])

    return c


# =============================================================================
# 5. fm-f18-in-vet-exam-table (3x2 = 48x32 px, low_furniture)
#    STRICT: Medical cross MUST be emerald green (green[4]), ZERO red anywhere!
# =============================================================================


def build_vet_exam_table(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    crm = pal["cream"]
    tl = pal["teal"]
    grn = pal["green"]     # green[4] = #68bc74 emerald cross!
    mid = pal["midori"]
    blu = pal["blue"]
    yel = pal["yellow"]
    gls = pal["glass"]

    # Ground contact shadow
    draw_ground_shadow(c, 4, 43, 28, 30, pal)

    # Stainless leveling feet & recessed hospital kick-plate (x=6..41, y=26..29)
    c.fill_rect(6, 26, 41, 28, ink[0])
    c.hline(7, 40, 27, stl[2])
    for fx in (7, 22, 39):
        c.fill_rect(fx, 27, fx + 2, 29, ink[0])
        c.put(fx + 1, 28, cw[4])

    # Mint-cream enameled veterinary base cabinet (x=5..42, y=16..26)
    c.fill_rect(5, 16, 42, 26, ink[0])
    for y in range(17, 26):
        for x in range(6, 42):
            col = mid[7] if y <= 18 else (tl[5] if x < 34 else mid[6])
            c.put(x, y, col)

    # Left bank: two sanitary supply drawers (x=7..17, y=18..25)
    c.stroke_rect(7, 18, 17, 21, tl[2])
    c.hline(8, 16, 19, wh[6])
    c.hline(11, 13, 19, stl[3])  # drawer pull 1
    c.stroke_rect(7, 22, 17, 25, tl[2])
    c.hline(8, 16, 23, wh[5])
    c.hline(11, 13, 23, stl[3])  # drawer pull 2

    # Center: Crisp white porcelain badge with EMERALD GREEN CROSS (green[4], ZERO red!)
    # Badge frame x=19..28, y=17..25 -> 8x7 white inner field, crisp 6x6 2px-arm Greek cross!
    c.fill_rect(19, 17, 28, 25, tl[2])
    c.fill_rect(20, 18, 27, 24, wh[6])
    c.hline(20, 27, 24, cw[5])
    # Emerald cross (green[4] = #68bc74, subtle bottom shadow green[3] = #3c9858)
    emerald = grn[4]
    emerald_sh = grn[3]
    # Vertical bar (x=23..24, y=19..23 -> 2x5) + Horizontal bar (x=21..26, y=20..22? -> 2px tall y=20..21 on 6px field!)
    # Let's make inner white 8x8 (y=18..25, frame y=17..26) so 2x6 + 6x2 is 100% symmetrical!
    c.fill_rect(19, 17, 28, 26, tl[2])
    c.fill_rect(20, 18, 27, 25, wh[6])
    c.fill_rect(23, 19, 24, 24, emerald)  # 2x6 vertical bar
    c.fill_rect(21, 21, 26, 22, emerald)  # 6x2 horizontal bar
    c.hline(23, 24, 24, emerald_sh)
    c.put(26, 22, emerald_sh)

    # Right bank: cabinet door (x=30..40, y=18..25) with vertical stainless handle
    c.stroke_rect(30, 18, 40, 25, tl[2])
    c.fill_rect(31, 19, 39, 24, wh[5])
    c.hline(31, 39, 19, wh[6])
    c.vline(32, 20, 23, stl[2])
    c.put(32, 20, cw[5])

    # Gleaming 3/4 stainless-steel exam tabletop with raised sanitary anti-drip rim (x=3..44, y=6..16)
    c.fill_rect(3, 6, 44, 16, ink[0])
    for y in range(7, 15):
        for x in range(4, 44):
            # Brushed diagonal stainless sheen across top plane
            diag = (x + y * 2) % 11
            if y == 7 or x == 4:
                col = wh[6]  # raised sanitary lip highlight
            elif diag in (0, 1):
                col = wh[6]
            elif diag in (2, 3, 4):
                col = cw[5]
            elif diag in (5, 6, 7):
                col = cw[4]
            else:
                col = cw[3]
            c.put(x, y, col)
    # Front stainless tabletop fascia & bullnose rim (y=14..16)
    c.hline(4, 43, 14, wh[6])
    c.hline(4, 43, 15, stl[4])
    c.hline(4, 43, 16, ink[0])

    # --- TABLETOP VET INSTRUMENTS (ZERO red!) ---
    # 1) Soft non-slip mint/teal cushioned exam mat on left half (x=6..23, y=8..13)
    c.fill_rect(6, 8, 23, 13, tl[1])
    for y in range(9, 13):
        for x in range(7, 23):
            c.put(x, y, tl[4] if (x + y) % 4 != 0 else tl[3])
    c.hline(7, 22, 9, tl[5])

    # 2) Coiled stethoscope resting on the exam mat (x=10..20, y=8..12)
    # Dark navy/ink acoustic tubing loop
    c.hline(11, 16, 9, ink[0])
    c.put(10, 10, ink[0])
    c.put(17, 10, ink[0])
    c.hline(11, 15, 11, ink[0])
    # Silver binaural earpieces (x=11..13, y=8) & round stainless chestpiece diaphragm (x=18..20, y=10..12)
    c.put(11, 8, wh[6])
    c.put(13, 8, cw[5])
    c.fill_rect(18, 10, 20, 12, ink[0])
    c.put(19, 11, wh[6])
    c.put(18, 10, cw[5])

    # 3) Right side (x=27..41): Stainless instrument tray + gauze bandage rolls + green-label antiseptic bottle
    # Stainless tray (x=27..37, y=9..13)
    c.fill_rect(27, 9, 37, 13, stl[2])
    c.fill_rect(28, 10, 36, 12, cw[5])
    # Two clean white rolled gauze bandages (x=28..33, y=8..12)
    for bx in (28, 32):
        c.fill_rect(bx, 8, bx + 3, 11, stl[2])
        c.hline(bx + 1, bx + 2, 8, wh[6])
        c.put(bx + 1, 9, crm[4])  # spiral core of gauze roll
        c.hline(bx + 1, bx + 2, 10, wh[5])
    # Stainless forceps/thermometer glinting in tray (x=35..36, y=9..12)
    c.vline(35, 9, 12, stl[2])
    c.put(35, 9, wh[6])
    c.put(36, 11, yel[4])

    # Amber/blue-glass antiseptic bottle with emerald-green cap at back-right (x=38..42, y=4..12)
    c.fill_rect(38, 5, 42, 12, ink[0])
    c.hline(39, 41, 4, ink[0])
    c.hline(39, 41, 5, grn[4])   # emerald cap
    c.fill_rect(39, 6, 41, 11, gls[4])
    c.put(39, 7, wh[6])          # glass highlight
    c.fill_rect(39, 8, 41, 10, wh[6])  # clean white label
    c.put(40, 9, grn[4])         # tiny emerald dot on label

    return c


# =============================================================================
# 6. fm-f18-in-incubator-brooder (2x2 = 32x32 px, low_furniture)
# =============================================================================


def build_incubator_brooder(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    org = pal["orange"]
    crm = pal["cream"]
    wh = pal["white"]
    gls = pal["glass"]
    mid = pal["midori"]
    grn = pal["green"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 28, 28, 30, pal)

    # Short sturdy turned cedar legs (y=24..29)
    for lx in (4, 24):
        c.fill_rect(lx, 24, lx + 3, 29, dw[0])
        c.vline(lx + 1, 25, 28, ced[5])
        c.vline(lx + 2, 25, 28, flw[3])
    for lx in (8, 21):
        c.fill_rect(lx, 25, lx + 2, 27, dw[1])

    # Main insulated cedar brooder box body (x=3..28, y=4..25)
    c.fill_rect(3, 4, 28, 25, dw[0])

    # Lower wooden control apron (y=18..24, x=4..27)
    for y in range(18, 25):
        for x in range(4, 28):
            col = ced[5] if y == 18 else (flw[3] if x < 22 else flw[2])
            c.put(x, y, col)
    c.hline(4, 27, 17, dw[0])

    # Front apron details: brass hygrometer/temp dial (left), vent louvers (center), warm indicator & knob (right)
    # Brass round dial (x=6..10, y=19..23)
    c.fill_rect(6, 19, 10, 23, dw[0])
    c.fill_rect(7, 20, 9, 22, wh[6])
    c.put(7, 20, cha[6])
    c.put(8, 21, ink[0])
    c.put(9, 20, grn[4])  # safe humidity zone tick
    # Brass ventilation slots (x=12..19, y=20..23)
    for vy in (20, 22):
        c.hline(12, 19, vy, dw[1])
        c.hline(12, 19, vy + 1, ced[6])
    # Warm amber pilot jewel + brass thermostat knob (x=21..26, y=20..23)
    c.put(22, 21, yel[5])
    c.put(22, 22, org[4])
    c.fill_rect(24, 20, 26, 22, dw[0])
    c.put(25, 21, cha[7])

    # Upper 3/4 bevel-framed glass viewing hood (x=3..28, y=4..17)
    # Outer cedar lid frame
    c.hline(4, 27, 5, ced[6])
    c.hline(4, 27, 16, ced[5])
    c.vline(4, 5, 16, ced[5])
    c.vline(27, 5, 16, flw[3])
    # Brass lid hinges at back & tiny lift handle at front-center
    c.hline(8, 9, 4, cha[6])
    c.hline(22, 23, 4, cha[6])
    c.hline(15, 16, 17, cha[7])

    # Warm amber-lit brooder interior chamber visible through glass (x=5..26, y=6..15)
    for y in range(6, 16):
        for x in range(5, 27):
            # Radial warm heat-lamp glow centered near (16, 7)
            dist = math.hypot((x - 16.0) * 0.75, (y - 7.0) * 1.15)
            if dist < 3.2:
                col = yel[5]
            elif dist < 6.0:
                col = aka[7]
            elif dist < 9.0:
                col = org[4]
            else:
                col = org[2]
            c.put(x, y, col)

    # Overhead warm amber heating bulb / ceramic emitter under top glass (x=14..17, y=6..8)
    c.hline(14, 17, 6, cha[4])
    c.hline(15, 16, 7, wh[6])
    c.put(14, 7, yel[5])
    c.put(17, 7, yel[5])

    # Golden straw & wire egg-turning bed at bottom of chamber (y=13..15)
    for x in range(5, 27):
        c.put(x, 14, yel[3] if x % 2 == 0 else cha[5])
        c.put(x, 15, org[1] if x % 3 != 0 else cha[3])

    # Plump 3D oval eggs nestled inside warm chamber with crisp warm-brown contour so each egg pops!
    egg_specs = [
        # Back row (x, y, hi, mid, speckle)
        (7, 9, wh[6], crm[5], None),
        (12, 8, cha[7], cha[5], wd[2]),
        (17, 8, mid[7], gls[6], None),
        (22, 9, yel[5], cha[6], None),
        # Front row
        (9, 11, crm[6], yel[4], None),
        (15, 11, wh[6], crm[5], None),
        (20, 11, cha[7], cha[5], wd[2]),
    ]
    for ex, ey, hi_c, sh_c, spk_c in egg_specs:
        # Crisp warm dark contour around egg
        c.fill_rect(ex, ey, ex + 3, ey + 3, wd[1])
        c.put(ex, ey, org[2])
        c.put(ex + 3, ey, org[2])
        # Plump 3D lit egg shell inside
        c.put(ex + 1, ey, hi_c)
        c.put(ex + 2, ey, sh_c)
        c.put(ex + 1, ey + 1, hi_c)
        c.put(ex + 2, ey + 1, hi_c if spk_c is None else spk_c)
        c.put(ex + 1, ey + 2, sh_c)
        c.put(ex + 2, ey + 2, sh_c)

    # Crisp diagonal glass windowpane specular streaks (top-left & right) so glass reads unmistakably!
    c.line(6, 8, 8, 6, wh[6])
    c.line(23, 14, 25, 12, gls[6])
    c.hline(5, 26, 6, gls[6])  # top inner glass bevel

    return c


# =============================================================================
# 7. fm-f18-in-coal-bellows-forge (3x3 = 48x48 px, tall_furniture)
# =============================================================================


def build_coal_bellows_forge(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 48)
    ink = pal["ink"]
    stn = pal["stone"]
    flg = pal["flagstone"]
    ibu = pal["ibushi"]
    kur = pal["kuro"]
    stl = pal["steel"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    cha = pal["cha"]
    aka = pal["aka"]
    org = pal["orange"]
    yel = pal["yellow"]
    mpl = pal["maple"]
    wh = pal["white"]

    # Ground contact shadow under stone forge + bellows frame
    draw_ground_shadow(c, 2, 45, 44, 46, pal)

    # =========================================================================
    # A. Heavy Fieldstone & Granite Hearth Base (x=3..32, y=23..45)
    # =========================================================================
    c.fill_rect(3, 23, 32, 45, ink[0])
    # Ashlar fieldstone courses on front wall (y=31..44)
    for y in range(31, 45):
        row = (y - 31) // 4
        mortar_y = ((y - 31) % 4) == 0
        for x in range(4, 32):
            offset = 4 if (row % 2) == 1 else 0
            mortar_x = ((x + offset) % 7) == 0
            if mortar_y or mortar_x:
                col = stn[1]
            else:
                n = hnoise(x // 2, row, 55) % 4
                col = stn[4] if n == 0 else (stn[3] if n in (1, 2) else flg[2])
                if (y - 31) % 4 == 1:
                    col = stn[5] if x < 24 else stn[4]
                if x >= 28:
                    col = stn[2]
            c.put(x, y, col)

    # Arched coal/ash storage vault under forge hearth (x=11..23, y=35..44)
    for y in range(35, 45):
        for x in range(11, 24):
            dx = (x - 17.0) / 6.2
            dy = (y - 39.0) / 4.5
            if y >= 39 or (dx * dx + dy * dy <= 1.0):
                if y == 35 or x in (11, 23) or (y < 39 and dx * dx + dy * dy > 0.72):
                    c.put(x, y, stn[2])  # stone arch voussoirs
                else:
                    c.put(x, y, kur[0] if y < 42 else kur[1])
    # Heap of reserve black coal lumps inside vault + warm stray ember
    for cx_coal, cy_coal in ((14, 43), (16, 42), (18, 43), (20, 42), (15, 44), (19, 44)):
        c.fill_rect(cx_coal, cy_coal, cx_coal + 1, cy_coal + 1, kur[2])
        c.put(cx_coal, cy_coal, stl[2])
    c.put(17, 43, aka[5])

    # =========================================================================
    # B. Soot-Stained Stone Fireback + 3/4 Recessed Firepan & Blazing Coal Bed
    # =========================================================================
    # Soot-darkened masonry chimney breast / fireback connecting hearth to iron hood (x=5..30, y=19..23)
    c.fill_rect(5, 19, 30, 23, ink[0])
    for y in range(20, 23):
        for x in range(6, 30):
            if x in (6, 7, 28, 29):
                c.put(x, y, stn[2] if x < 10 else stn[1])  # side stone cheek pillars
            else:
                c.put(x, y, kur[0] if (x + y) % 3 != 0 else kur[1])

    # Thick stone coping rim around firebed (top plane visible!)
    c.fill_rect(2, 22, 33, 31, ink[0])
    for y in range(23, 30):
        for x in range(3, 33):
            c.put(x, y, stn[5] if y <= 24 else (stn[4] if x < 26 else stn[3]))
    c.hline(3, 32, 30, stn[2])
    c.hline(3, 32, 31, ink[0])

    # Deep coal fire-basin (x=6..29, y=22..28)
    for y in range(22, 29):
        for x in range(6, 30):
            dist = math.hypot((x - 18.0) * 0.68, (y - 25.2) * 1.35)
            jitter = (hnoise(x, y, 91) % 10) * 0.12
            d = dist + jitter
            if d < 2.2:
                col = wh[6] if (x + y) % 2 == 0 else yel[5]
            elif d < 4.0:
                col = yel[5] if (x * 3 + y) % 3 != 0 else aka[7]
            elif d < 6.2:
                col = aka[6] if (x + y) % 2 == 0 else org[4]
            elif d < 8.2:
                col = mpl[5] if (x + y) % 3 != 0 else aka[4]
            else:
                # Outer dark anthracite coal chunks around fire heart
                col = kur[1] if (x + y) % 2 == 0 else kur[2]
            c.put(x, y, col)

    # Leaping flame tongues & rising sparks against dark soot fireback (y=20..22)
    flame_cols = [
        (14, 21, mpl[5]), (15, 20, aka[6]), (16, 20, yel[5]), (17, 20, wh[6]),
        (18, 20, yel[5]), (19, 20, aka[7]), (20, 20, aka[6]), (21, 21, mpl[5]),
        (16, 21, wh[6]), (17, 21, wh[6]), (18, 21, yel[5]), (19, 21, yel[5]),
        (12, 22, mpl[4]), (23, 21, org[4]), (24, 22, mpl[4]),
    ]
    for fx, fy, fcol in flame_cols:
        c.put(fx, fy, fcol)

    # Glowing hot iron bar nestled in the coals (x=16..27, y=25..26)
    c.hline(17, 22, 25, wh[6])
    c.hline(23, 26, 25, aka[6])
    c.hline(27, 30, 25, stl[3])

    # =========================================================================
    # C. Riveted Dark-Iron Chimney Hood & Flue (x=4..31, y=1..20)
    # =========================================================================
    # Top cylindrical/square flue stack (x=12..23, y=1..7) with 3/4 open top rim
    c.fill_rect(12, 1, 23, 7, ink[0])
    c.hline(13, 22, 1, ibu[4])
    c.hline(14, 21, 2, kur[0])   # dark flue opening
    c.hline(13, 22, 3, ibu[5])   # front rim of flue collar
    for y in range(4, 8):
        for x in range(13, 23):
            rel = x - 13
            col = ibu[4] if rel in (1, 2) else (ibu[3] if rel < 6 else (ibu[2] if rel < 8 else ibu[1]))
            c.put(x, y, col)

    # Tapered trapezoidal iron hood canopy (y=7..19, widening from x=11..24 to x=4..31)
    for y in range(7, 20):
        t = (y - 7) / 12.0
        lx = int(round(11 - t * 7))
        rx = int(round(24 + t * 7))
        c.put(lx, y, ink[0])
        c.put(rx, y, ink[0])
        for x in range(lx + 1, rx):
            pos = (x - lx) / max(1.0, float(rx - lx))
            if y == 7:
                col = ibu[5]
            elif pos < 0.16:
                col = ibu[3]
            elif pos < 0.34:
                col = ibu[5] if y < 15 else ibu[4]
            elif pos < 0.68:
                col = ibu[3] if (x + y) % 5 != 0 else ibu[2]
            elif pos < 0.86:
                col = ibu[2]
            else:
                col = ibu[1]
            # Vertical riveted seam ribs at 1/3 and 2/3 width
            if abs(pos - 0.34) < 0.04 or abs(pos - 0.68) < 0.04:
                col = kur[2] if y % 3 != 0 else cw_or_steel(pal, pos < 0.5)
            c.put(x, y, col)

    # Riveted bottom apron band of forge hood (x=4..31, y=17..20) + warm orange fire reflection underneath!
    c.fill_rect(4, 17, 31, 20, ink[0])
    for x in range(5, 31):
        c.put(x, 18, ibu[4] if x < 18 else ibu[2])
        # Rivet studs every 4px, warm firelight reflection on lower edge y=19
        if x % 4 == 1:
            c.put(x, 18, stl[6] if x < 20 else stl[4])
        c.put(x, 19, aka[5] if 11 <= x <= 24 else ibu[1])

    # =========================================================================
    # D. Leather Accordion Bellows & Timber Stand on Right (x=30..45, y=18..44)
    # =========================================================================
    # Timber support posts under bellows (x=35..37 and x=42..44, y=31..44)
    for lx in (35, 42):
        c.fill_rect(lx, 31, lx + 2, 44, dw[0])
        c.vline(lx + 1, 32, 43, flw_col(pal, 3))
    c.hline(35, 44, 39, wd[3])

    # Iron tuyere blast pipe feeding from bellows nose into forge side (x=29..34, y=25..28)
    c.fill_rect(29, 25, 34, 28, ink[0])
    c.hline(30, 33, 26, stl[5])
    c.hline(30, 33, 27, stl[2])

    # Accordion bellows body (x=33..45, y=20..33): top carved oak paddle + pleated leather + bottom oak board
    # Pleated dark leather chamber (y=23..32)
    for y in range(23, 33):
        pleat = (y - 23) % 3
        lx = 33 + max(0, (27 - y) // 2)
        rx = 45 - (1 if pleat == 1 else 0)
        c.put(lx, y, dw[0])
        c.put(rx, y, dw[0])
        for x in range(lx + 1, rx):
            if pleat == 0:
                col = wd[4] if x < 40 else wd[3]
            elif pleat == 1:
                col = dw[1]  # deep accordion fold crease
            else:
                col = wd[2]
            c.put(x, y, col)

    # Sloped top oak bellows paddle board (3/4 plane visible, x=33..45, y=19..24)
    for x in range(33, 46):
        ty = 23 - (x - 33) // 3
        c.fill_rect(x, ty, x, ty + 3, dw[0])
        c.put(x, ty + 1, ced[5] if x < 41 else ced[4])
        c.put(x, ty + 2, cha[5])
        # Brass tack studs along leather seam
        if x % 3 == 1 and x <= 44:
            c.put(x, ty + 3, yel[4])

    # Overhead iron & ash pump lever handle for operating the bellows (x=34..45, y=13..19)
    c.vline(39, 15, 20, ink[0])
    c.vline(40, 15, 20, stl[4])
    c.line(33, 13, 44, 16, dw[0])
    c.line(33, 14, 44, 17, cha[6])
    c.fill_rect(43, 16, 45, 18, aka[5])  # turned wooden grip knob

    # =========================================================================
    # E. Forged Blacksmith Tongs & Poker on Front Hearth Rail (x=6..28, y=31..35)
    # =========================================================================
    # Iron tool rail across front of stone forge
    c.hline(6, 28, 32, ink[0])
    c.hline(7, 27, 33, stl[3])
    c.put(7, 32, stl[5])
    c.put(27, 32, stl[5])
    # Crossed/resting blacksmith tongs on front ledge (x=8..22, y=29..31)
    c.line(8, 30, 19, 29, stl[5])
    c.line(8, 31, 19, 30, ink[0])
    c.put(14, 30, wh[6])  # tong pivot rivet
    c.put(20, 29, stl[6])
    c.put(20, 30, stl[4])

    return c


def cw_or_steel(pal: Palette, bright: bool) -> RGBA:
    return pal["steel"][5] if bright else pal["steel"][3]


def flw_col(pal: Palette, idx: int) -> RGBA:
    return pal["floorwood"][idx]


# =============================================================================
# 8. fm-f18-in-anvil-stump-quench (2x2 = 32x32 px, low_furniture)
# =============================================================================


def build_anvil_stump_quench(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    gls = pal["glass"]
    til = pal["tile"]

    # Ground contact shadow under both oak stump & quench barrel
    draw_ground_shadow(c, 2, 29, 28, 30, pal)

    # =========================================================================
    # A. Heavy Bark-Textured Oak Tree Stump Base (x=4..18, y=16..29)
    # =========================================================================
    c.fill_rect(4, 17, 18, 28, dw[0])
    # Splayed root flare at bottom (x=3..19, y=26..29)
    c.fill_rect(3, 26, 19, 28, dw[0])
    c.put(4, 27, wd[3])
    c.put(18, 27, wd[1])

    # 3/4 cut end-grain sapwood top rim of stump (x=5..17, y=16..19)
    c.fill_rect(5, 16, 17, 19, dw[0])
    for x in range(5, 18):
        c.put(x, 17, ced[6] if x % 3 != 0 else cha[6])
        c.put(x, 18, ced[5] if x < 13 else ced[4])

    # Furrowed vertical oak bark cylinder (y=19..28, x=5..17)
    for y in range(19, 28):
        for x in range(5, 18):
            bark = hnoise(x, y // 2, 73) % 4
            if x <= 6:
                col = wd[3] if bark != 0 else wd[2]
            elif x <= 10:
                col = wd[5] if bark == 0 else wd[4]
            elif x <= 14:
                col = wd[3] if bark != 1 else wd[2]
            else:
                col = dw[2] if bark != 0 else wd[1]
            c.put(x, y, col)

    # Forged iron hold-down band & staples securing anvil foot to stump
    c.hline(5, 17, 21, stl[2])
    c.hline(6, 14, 20, stl[4])
    c.vline(11, 18, 22, stl[5])

    # =========================================================================
    # B. London-Pattern Horned Steel Anvil + Hammer & Glowing Horseshoe (x=1..20, y=6..18)
    # =========================================================================
    # Splayed anvil foot sitting on stump top (x=6..16, y=15..18)
    c.fill_rect(6, 15, 16, 17, ink[0])
    c.hline(7, 15, 16, stl[4])
    c.hline(7, 15, 17, stl[2])
    c.put(8, 16, cw[4])

    # Concave forged waist (x=8..14, y=12..15)
    c.fill_rect(8, 12, 14, 15, ink[0])
    for y in range(12, 15):
        c.put(9, y, stl[3])
        c.put(10, y, stl[5])
        c.put(11, y, stl[4])
        c.put(12, y, stl[2])
        c.put(13, y, stl[1])

    # Tapered round bick/horn pointing left (x=1..7, y=8..13)
    c.hline(2, 7, 9, ink[0])
    c.put(1, 10, ink[0])
    c.hline(2, 7, 10, cw[5])
    c.hline(3, 7, 11, stl[4])
    c.hline(5, 7, 12, stl[2])
    c.hline(2, 4, 11, ink[0])
    c.hline(5, 7, 13, ink[0])

    # Flat polished 3/4 top face + right heel with hardy hole (x=6..20, y=7..12)
    c.fill_rect(6, 7, 20, 12, ink[0])
    # Bright 3/4 top working plane (y=8..9, x=7..19)
    c.hline(7, 19, 8, wh[6])
    c.hline(7, 19, 9, cw[4])
    c.put(17, 8, ink[0])  # square hardy hole on heel!
    c.put(15, 8, stl[2])  # pritchel hole
    # Front vertical steel cheek of anvil face (y=10..11)
    for x in range(7, 20):
        c.put(x, 10, stl[5] if x < 14 else stl[3])
        c.put(x, 11, stl[2] if x < 15 else ink[0])

    # Glowing orange-hot horseshoe workpiece on anvil face (x=8..12, y=7..9)
    c.hline(9, 11, 7, yel[5])
    c.put(8, 8, aka[6])
    c.put(11, 8, aka[7])
    c.put(9, 9, aka[5])

    # Blacksmith cross-peen hammer resting across right side of anvil (x=12..18, y=4..8)
    # Ash wood handle angled up-right + heavy steel hammerhead
    c.line(15, 7, 19, 4, dw[0])
    c.line(15, 6, 18, 4, cha[6])
    c.fill_rect(12, 5, 15, 8, ink[0])
    c.hline(13, 14, 6, wh[6])
    c.hline(13, 14, 7, stl[4])

    # =========================================================================
    # C. Coopered Oak Quench Water Barrel with Rising Steam (x=19..30, y=6..29)
    # =========================================================================
    # Barrel body (x=19..29, y=13..28)
    c.fill_rect(19, 14, 29, 28, dw[0])
    c.fill_rect(20, 13, 28, 15, dw[0])
    # Stave shading
    for y in range(16, 28):
        for x in range(20, 29):
            if x in (22, 25, 27):
                col = wd[2]  # stave seam
            elif x < 23:
                col = cha[5]
            elif x < 26:
                col = wd[4]
            else:
                col = wd[2]
            c.put(x, y, col)

    # Two riveted steel barrel hoops (y=18..19 and y=24..25)
    for hy in (18, 24):
        c.hline(19, 29, hy, ink[0])
        for x in range(20, 29):
            c.put(x, hy, stl[5] if x in (21, 22) else (stl[4] if x < 26 else stl[2]))
        c.put(23, hy, wh[6])  # rivet glint

    # Open 3/4 elliptical barrel rim & cool blue quench water surface (x=20..28, y=13..16)
    c.hline(21, 27, 13, ced[5])
    c.fill_rect(21, 14, 27, 15, gls[3])
    c.hline(22, 25, 14, gls[5])
    c.put(23, 14, wh[6])  # water ripple highlight
    c.hline(21, 27, 16, ced[4])
    c.put(24, 15, til[5])

    # Delicate rising wisps of white quench steam above water (y=6..12)
    steam_px = [
        (23, 12, cw[5]), (22, 11, wh[6]), (23, 10, cw[4]), (24, 9, wh[6]), (23, 8, cw[3]),
        (26, 12, cw[4]), (27, 11, wh[5]), (26, 9, cw[4]), (25, 7, cw[5]),
    ]
    for sx, sy, scol in steam_px:
        c.put(sx, sy, scol)

    return c


# =============================================================================
# 9. fm-f18-in-plowshare-rack (3x2 = 48x32 px, low_furniture)
# =============================================================================


def build_plowshare_rack(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    stn = pal["stone"]

    # Ground contact shadow
    draw_ground_shadow(c, 3, 44, 28, 30, pal)

    # Back timber posts & lower plank deck (3/4 depth)
    for bx in (7, 24, 40):
        c.fill_rect(bx, 5, bx + 2, 26, dw[1])

    # Heavy planked base platform (x=4..43, y=22..27)
    c.fill_rect(4, 22, 43, 27, dw[0])
    for y in range(23, 26):
        for x in range(5, 43):
            plank = (x // 6) % 2
            c.put(x, y, ced[5] if y == 23 else (flw[4] if plank == 0 else flw[3]))
    c.hline(5, 42, 26, wd[2])

    # Upper notched crossbar & middle tool rail (x=4..43, y=6..9 and y=15..17)
    c.fill_rect(4, 6, 43, 9, dw[0])
    c.hline(5, 42, 7, ced[6])
    c.hline(5, 42, 8, flw[3])

    c.fill_rect(4, 15, 43, 17, dw[0])
    c.hline(5, 42, 16, ced[4])

    # =========================================================================
    # A. Left Bay (x=7..21): Two Forged-Steel Curved Plowshares / Moldboards
    # =========================================================================
    for idx, px0 in enumerate((7, 14)):
        # Swept triangular curved steel moldboard & shin cutting edge (y=12..24)
        for dy in range(0, 12):
            y = 13 + dy
            w_row = 3 + (dy * 4) // 11
            x_start = px0 + (11 - dy) // 4
            c.put(x_start - 1, y, ink[0])
            c.put(x_start + w_row, y, ink[0])
            for dx in range(w_row):
                x = x_start + dx
                if dx == 0:
                    # Honed bright cutting shin bevel!
                    col = wh[6] if dy < 8 else cw[5]
                elif dx == 1:
                    col = cw[4] if idx == 0 else stl[5]
                elif dx < w_row - 1:
                    col = stl[4] if (dx + dy) % 3 != 0 else stl[3]
                else:
                    col = stl[2]
                c.put(x, y, col)
        c.hline(px0, px0 + 6, 25, ink[0])
        c.hline(px0 + 2, px0 + 5, 12, ink[0])
        # Counter-sunk square plow bolts on frog plate
        c.put(px0 + 3, 18, ink[0])
        c.put(px0 + 4, 21, ink[0])
        # Short timber hitch beam stub at top of plowshare
        c.vline(px0 + 4, 9, 13, cha[5])
        c.vline(px0 + 5, 9, 13, dw[0])

    # =========================================================================
    # B. Center Bay (x=22..35): Two Long Harvest Scythes & Two Crescent Sickles
    # =========================================================================
    # Two curved ash scythe snaths standing in rack (x=24 and x=30, y=3..25)
    for sx, blade_dir in ((24, 1), (31, -1)):
        # Curved wooden snath pole + side nib handles
        for y in range(4, 25):
            off = 1 if 10 <= y <= 18 else 0
            c.put(sx + off - 1, y, dw[0])
            c.put(sx + off, y, cha[6] if y % 4 != 0 else ced[6])
            c.put(sx + off + 1, y, dw[0])
        # Side nib grip
        c.hline(sx + 1, sx + 3, 13, cha[7])
        c.hline(sx + 1, sx + 3, 14, dw[0])

    # Sweeping honed steel scythe blades at top (curving right from x=24..33, y=2..6, and x=25..34, y=9..12)
    # Top scythe blade (x=24..34, y=2..6)
    for bx in range(24, 35):
        by = 2 + ((bx - 24) * (bx - 24)) // 28
        c.put(bx, by, ink[0])
        c.put(bx, by + 1, stl[4] if bx < 31 else stl[5])
        c.put(bx, by + 2, wh[6] if bx < 32 else cw[5])  # razor edge
        c.put(bx, by + 3, ink[0])

    # Two hand reaping sickles hanging on middle rail pegs (x=26..30 and x=32..36, y=15..23)
    for kx in (27, 33):
        # Turned red-brown hardwood handle at top
        c.fill_rect(kx, 15, kx + 2, 18, dw[0])
        c.vline(kx + 1, 15, 17, aka[5])
        # Crescent steel sickle blade curving below
        c.put(kx + 1, 18, stl[5])
        c.put(kx + 2, 19, wh[6])
        c.put(kx + 3, 20, cw[5])
        c.put(kx + 3, 21, stl[4])
        c.put(kx + 2, 22, wh[6])
        c.put(kx + 1, 22, cw[5])
        c.put(kx, 21, stl[5])
        # Crisp dark silhouette around crescent
        c.put(kx + 3, 19, ink[0])
        c.put(kx + 4, 20, ink[0])
        c.put(kx + 4, 21, ink[0])
        c.put(kx + 2, 23, ink[0])
        c.put(kx + 1, 23, ink[0])

    # =========================================================================
    # C. Right Bay (x=36..42): Whetstone Cradle, Honing Stone & Copper Oil Can
    # =========================================================================
    # Two-grit rectangular sharpening whetstone in oak water block (x=36..41, y=19..24)
    c.fill_rect(36, 20, 41, 24, dw[0])
    c.hline(37, 40, 20, stn[6])  # fine grit top face
    c.hline(37, 40, 21, stn[4])  # coarse grit band
    c.hline(37, 40, 22, cha[5])  # oak cradle base
    c.hline(37, 40, 23, wd[3])

    # Conical copper/brass bench oil can on upper rail shelf (x=37..41, y=10..15)
    c.vline(39, 9, 11, cha[6])   # long needle spout
    c.put(38, 10, ink[0])
    c.put(40, 10, ink[0])
    c.fill_rect(37, 11, 41, 15, dw[0])
    c.hline(38, 40, 12, yel[5])
    c.hline(38, 40, 13, cha[6])
    c.hline(38, 40, 14, cha[4])

    # Front timber end uprights with forged iron corner gussets (left x=4..6, right x=41..43)
    for ux in (4, 41):
        c.fill_rect(ux, 5, ux + 2, 29, dw[0])
        for y in range(6, 29):
            c.put(ux + 1, y, ced[5] if y % 5 != 0 else ced[6])
        # Forged iron bracket plates at joints
        for jy in (7, 16, 24):
            c.hline(ux, ux + 2, jy, stl[2])
            c.put(ux + 1, jy, stl[5])

    return c


# =============================================================================
# 10. fm-f18-in-carpentry-sawbench (3x2 = 48x32 px, low_furniture)
# =============================================================================


def build_carpentry_sawbench(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(48, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    flw = pal["floorwood"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]

    # Ground shadow
    draw_ground_shadow(c, 3, 44, 28, 30, pal)

    # Back trestle legs & lower plank shelf (y=19..27)
    for lx in (8, 38):
        c.fill_rect(lx, 19, lx + 2, 27, dw[1])
    c.fill_rect(7, 23, 40, 26, dw[0])
    c.hline(8, 39, 24, ced[4])
    c.hline(8, 39, 25, flw[2])

    # Seasoned oak & pine lumber boards stacked on lower trestle shelf (x=12..35, y=20..24)
    c.fill_rect(12, 21, 34, 24, dw[0])
    c.hline(13, 33, 21, cha[7])
    c.hline(13, 33, 22, ced[5])
    c.hline(15, 35, 23, cha[5])

    # Front heavy mortised workbench legs (left x=5..8, right x=39..42, y=18..29)
    for lx in (5, 39):
        c.fill_rect(lx, 18, lx + 3, 29, dw[0])
        for y in range(19, 29):
            c.put(lx + 1, y, ced[5] if y != 23 else cha[7])
            c.put(lx + 2, y, flw[3])

    # Heavy laminated beech/maple joiner's benchtop (x=3..44, top y=7..16, thick front apron y=16..19)
    c.fill_rect(3, 7, 44, 19, dw[0])
    for y in range(8, 16):
        for x in range(4, 44):
            if y in (8, 9) and 6 <= x <= 41:
                # Recessed back tool-well trough along north edge!
                col = flw[2] if y == 8 else flw[3]
            else:
                plank = (y - 10) % 2
                grain = hnoise(x // 4, y, 37) % 3
                col = ced[6] if (plank == 0 and grain != 0) else (cha[7] if grain == 1 else ced[5])
            c.put(x, y, col)

    # Bench dog holes along front slab row (y=14)
    for dx in (14, 21, 28, 35):
        c.put(dx, 14, dw[1])
        c.put(dx + 1, 14, wd[2])

    # Thick laminated front apron & vise jaw mount (y=16..18)
    c.hline(4, 43, 16, cha[7])
    c.hline(4, 43, 17, flw[4])
    c.hline(4, 43, 18, wd[2])

    # =========================================================================
    # A. Front-Left Carpenter's Face Vise + Clamped Workpiece (x=6..16, y=14..23)
    # =========================================================================
    # Clamped vertical/angled planing board held in vise jaws (x=8..14, y=12..16)
    c.fill_rect(8, 12, 14, 16, dw[0])
    c.hline(9, 13, 12, wh[5])
    c.hline(9, 13, 13, yel[5])
    # Heavy hardwood front vise jaw Cheek (x=6..15, y=16..20)
    c.fill_rect(6, 16, 15, 20, dw[0])
    c.hline(7, 14, 17, cha[6])
    c.hline(7, 14, 18, cha[5])
    c.hline(7, 14, 19, wd[3])
    # Steel guide rods + central screw hub & turned wooden T-bar handle (x=8..13, y=19..23)
    c.put(8, 18, stl[5])
    c.put(13, 18, stl[5])
    c.fill_rect(10, 19, 11, 21, stl[4])
    c.hline(8, 13, 21, dw[0])
    c.hline(8, 13, 22, cha[7])
    c.put(8, 22, aka[5])
    c.put(13, 22, aka[5])

    # =========================================================================
    # B. Benchtop Tools: Smoothing Plane + Wood Shavings, Backsaw & Mallet
    # =========================================================================
    # 1) Cast-iron & rosewood smoothing hand plane (x=16..24, y=9..14) facing left
    c.fill_rect(16, 11, 24, 14, ink[0])
    c.hline(17, 23, 12, stl[5])   # machined cast-iron cheek
    c.hline(17, 23, 13, stl[3])
    # Angled steel plane iron + brass lever cap + rosewood knob & rear tote
    c.put(17, 11, aka[4])         # front rosewood knob
    c.put(19, 10, wh[6])          # honed plane iron top
    c.put(19, 11, yel[5])         # brass cap screw
    c.put(20, 11, stl[4])
    c.fill_rect(22, 9, 23, 11, dw[0])
    c.put(22, 10, aka[4])         # rear rosewood tote

    # Curly golden-cream wood shavings spiraling out of plane mouth & on floor!
    table_shavings = [
        (13, 11, yel[5]), (14, 10, wh[6]), (15, 11, cha[7]),
        (12, 10, yel[4]), (15, 14, yel[5]), (16, 15, cha[7]),
    ]
    for sx, sy, scol in table_shavings:
        c.put(sx, sy, scol)

    floor_shavings = [
        (10, 28, yel[5]), (11, 29, cha[7]), (12, 28, yel[4]),
        (15, 29, yel[5]), (16, 28, wh[5]), (18, 29, cha[6]),
        (25, 29, yel[5]), (26, 28, cha[7]),
    ]
    for sx, sy, scol in floor_shavings:
        c.put(sx, sy, scol)

    # 2) Brass-spined tenon backsaw resting diagonally (x=25..35, y=9..14)
    # Steel blade + brass spine on top + toothed bottom edge
    for bx in range(25, 33):
        c.put(bx, 10, cha[6] if bx % 2 == 0 else yel[5])  # brass spine!
        c.put(bx, 11, wh[6] if bx < 29 else cw[5])        # bright steel blade
        c.put(bx, 12, stl[4] if bx % 2 == 0 else ink[0])  # fine saw teeth!
    c.hline(25, 32, 9, ink[0])
    c.put(24, 10, ink[0])
    c.put(24, 11, ink[0])
    # Carved closed wooden saw tote handle at right end (x=32..35, y=9..13)
    c.fill_rect(32, 9, 35, 13, dw[0])
    c.put(33, 10, aka[5])
    c.put(34, 10, aka[4])
    c.put(33, 11, ced[6])  # finger hole cut-through showing benchtop!
    c.put(34, 11, aka[5])
    c.put(33, 12, aka[4])

    # 3) Heavy beechwood joiner's mallet on right (x=36..42, y=9..15)
    # Angled mallet head (x=37..42, y=9..13) + ash handle (x=35..38, y=12..15)
    c.line(35, 15, 38, 12, dw[0])
    c.line(35, 14, 38, 11, ced[6])
    c.fill_rect(37, 9, 42, 13, dw[0])
    c.hline(38, 41, 10, cha[7])
    c.hline(38, 41, 11, cha[5])
    c.hline(38, 41, 12, flw[3])
    c.put(39, 9, ced[6])  # through-tenon wedge top

    return c


# =============================================================================
# 11. fm-f18-in-horseshoe-wall-board (2x2 = 32x32 px, wall_mounted, hang=True)
# =============================================================================


def build_horseshoe_wall_board(pal: Palette) -> PixelCanvas:
    c = PixelCanvas(32, 32)
    ink = pal["ink"]
    dw = pal["darkwood"]
    wd = pal["wood"]
    ced = pal["cedar"]
    cha = pal["cha"]
    aka = pal["aka"]
    yel = pal["yellow"]
    stl = pal["steel"]
    cw = pal["coolwhite"]
    wh = pal["white"]
    kur = pal["kuro"]

    # Wall-mounted drop shadow on right & bottom (matching fm-f18-in-farm-tool-wall.png)
    c.fill_rect(4, 28, 29, 29, ink[0])
    c.fill_rect(28, 5, 29, 29, ink[0])

    # Two forged iron hanging brackets/eyelets at top (x=7..9 and x=22..24, y=1..3)
    for hx in (7, 22):
        c.fill_rect(hx, 1, hx + 2, 3, ink[0])
        c.put(hx + 1, 2, stl[5])

    # Outer charred-oak beveled plaque frame (x=2..28, y=3..28)
    c.fill_rect(2, 3, 28, 28, dw[0])
    # Warm rubbed bronze/amber chamfered oak outer molding
    c.hline(3, 27, 4, cha[5])
    c.vline(3, 4, 27, cha[4])
    c.hline(3, 27, 27, wd[2])
    c.vline(27, 4, 27, wd[1])
    # Inner dark scorched molding groove
    c.stroke_rect(4, 5, 26, 26, dw[1])

    # Charred oak (yakisugi / sugi-ban) vertical plank backing (x=5..25, y=6..25)
    for y in range(6, 26):
        for x in range(5, 26):
            if x in (11, 19):
                col = dw[0]  # vertical plank V-groove
            else:
                grain = hnoise(x, y // 2, 109) % 5
                if grain == 0:
                    col = wd[2]   # warm scorched oak grain highlight
                elif grain in (1, 2):
                    col = kur[2]  # silvered charcoal sheen
                else:
                    col = kur[1]  # deep charred oak
            c.put(x, y, col)

    # Four iron corner rivets on the plaque border
    for rx, ry in ((4, 5), (26, 5), (4, 26), (26, 26)):
        c.put(rx, ry, stl[5])

    # =========================================================================
    # A. Left: Two Lucky U-Shaped Iron Horseshoes (heels UP to hold good luck!)
    # =========================================================================
    # 1) Large gleaming forged steel draft horseshoe on upper-left (x=6..13, y=7..16)
    # Brass mounting peg at bottom toe + two side nails
    c.put(9, 16, yel[5])
    # U-shape arms & curved toe
    for hy in range(8, 15):
        # Left arm (x=6..8)
        c.put(6, hy, ink[0])
        c.put(7, hy, wh[6] if hy < 11 else cw[5])
        c.put(8, hy, ink[0] if hy % 2 == 0 else stl[3])  # fuller groove & nail holes!
        # Right arm (x=11..13)
        c.put(11, hy, ink[0] if hy % 2 == 0 else stl[3])
        c.put(12, hy, stl[5] if hy < 11 else stl[4])
        c.put(13, hy, ink[0])
    # Heel calks at top (y=7)
    c.hline(6, 8, 7, wh[6])
    c.hline(11, 13, 7, cw[4])
    c.hline(6, 8, 6, ink[0])
    c.hline(11, 13, 6, ink[0])
    # Rounded bottom toe arch (y=14..16)
    c.hline(7, 12, 14, cw[5])
    c.hline(8, 11, 15, stl[4])
    c.hline(7, 12, 16, ink[0])
    c.put(9, 15, wh[6])

    # 2) Smaller burnished bronze/warm-iron pony horseshoe below-left (x=7..13, y=18..24)
    for hy in range(19, 23):
        c.put(7, hy, ink[0])
        c.put(8, hy, yel[5] if hy == 19 else cha[6])
        c.put(9, hy, ink[0])
        c.put(11, hy, ink[0])
        c.put(12, hy, cha[5])
        c.put(13, hy, ink[0])
    c.hline(8, 12, 23, cha[6])
    c.hline(8, 12, 24, ink[0])
    c.put(8, 18, yel[5])
    c.put(12, 18, cha[6])
    c.put(10, 22, yel[4])  # brass peg

    # =========================================================================
    # B. Center: Forged Hoof Pincers / Blacksmith Nippers (x=14..20, y=7..24)
    # =========================================================================
    # Brass wall peg at y=12
    c.put(17, 12, yel[5])
    # Curved rounded nipper jaws at top (x=15..19, y=7..11)
    c.fill_rect(15, 7, 19, 11, ink[0])
    c.put(16, 8, wh[6])
    c.put(18, 8, cw[4])
    c.put(15, 9, cw[5])
    c.put(19, 9, stl[4])
    c.put(16, 10, stl[5])
    c.put(18, 10, stl[4])
    # Pivot boss with bright steel rivet (y=11)
    c.hline(16, 18, 11, wh[6])
    # Long tapered twin iron rein handles hanging down (y=12..24)
    for hy in range(12, 24):
        spread = 1 if hy < 16 else 2
        c.put(17 - spread - 1, hy, ink[0])
        c.put(17 - spread, hy, cw[4] if hy < 18 else stl[4])
        c.put(17 + spread, hy, stl[3] if hy < 18 else stl[2])
        c.put(17 + spread + 1, hy, ink[0])
    c.put(15, 24, ink[0])
    c.put(19, 24, ink[0])

    # =========================================================================
    # C. Right: Coarse Farrier's Steel Rasp / File with Wood Handle (x=21..25, y=7..24)
    # =========================================================================
    # Turned cherry/ash handle at top hanging on peg (x=22..24, y=7..12)
    c.put(23, 6, stl[5])  # hanging ring
    c.fill_rect(22, 7, 24, 12, ink[0])
    for hy in range(8, 11):
        c.put(22, hy, aka[6])
        c.put(23, hy, aka[5])
    c.hline(22, 23, 11, yel[5])  # brass ferrule collar
    # Wide flat cross-hatched steel rasp blade (x=21..25, y=12..24)
    c.fill_rect(21, 12, 25, 24, ink[0])
    for hy in range(13, 24):
        for hx in range(22, 25):
            # Crisp cross-cut rasp teeth texture!
            tooth = (hx + hy) % 2 == 0
            if hx == 22:
                col = wh[6] if tooth else stl[4]
            elif hx == 23:
                col = cw[5] if tooth else stl[3]
            else:
                col = stl[4] if tooth else stl[2]
            c.put(hx, hy, col)

    return c


# =============================================================================
# Sprite Spec Registry & CLI Runner
# =============================================================================


SpriteBuilder = Callable[[Palette], PixelCanvas]

SPRITE_SPECS: List[Tuple[str, Tuple[int, int], SpriteBuilder, Dict[str, object]]] = [
    (
        "fm-f18-in-stainless-milk-vat",
        (48, 32),
        build_stainless_milk_vat,
        {
            "id": "fm-f18-in-stainless-milk-vat",
            "name": "유제품 살균 우유 탱크",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "creamery",
                "dairy",
                "milk-vat",
                "pasteurizer",
                "stainless",
                "low-furniture",
            ],
            "description": "상단 구동 모터와 교반 패들이 달린 반개방형 원통 스테인리스 살균 탱크로, 따뜻한 우유 소용돌이와 온도 다이얼, 황동 배출 밸브 및 우유 양동이를 갖춘 3/4 유제품 우유 탱크.",
        },
    ),
    (
        "fm-f18-in-cheese-aging-shelf",
        (48, 48),
        build_cheese_aging_shelf,
        {
            "id": "fm-f18-in-cheese-aging-shelf",
            "name": "치즈 휠 숙성 나무 선반",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "creamery",
                "dairy",
                "cheese-wheel",
                "gouda",
                "cheddar",
                "brie",
                "tall-furniture",
            ],
            "description": "삼나무 3단 살대 선반 위에 웨지가 잘린 황금 밀랍 고다, 숙성 체다, 백곰팡이 브리, 허브 톰과 대형 그뤼에르 치즈 휠이 풍성하게 적재된 3/4 치즈 숙성 선반.",
        },
    ),
    (
        "fm-f18-in-butter-packing-table",
        (48, 32),
        build_butter_packing_table,
        {
            "id": "fm-f18-in-butter-packing-table",
            "name": "수제 버터 성형 작업대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "creamery",
                "dairy",
                "butter",
                "butcher-block",
                "milk-bottles",
                "low-furniture",
            ],
            "description": "청결한 단풍나무 엔드그레인 작업대 위에 유산지와 황금 버터 블록, 참나무 버터 성형 몰드·패들, 철사 바구니에 담긴 유리 우유병 3개가 정갈히 놓인 3/4 수제 버터 작업대.",
        },
    ),
    (
        "fm-f18-in-saddle-tack-rack",
        (32, 32),
        build_saddle_tack_rack,
        {
            "id": "fm-f18-in-saddle-tack-rack",
            "name": "가죽 안장·고삐 거치대",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "barn",
                "stable",
                "saddle",
                "tack-rack",
                "bridle",
                "low-furniture",
            ],
            "description": "튼튼한 A자형 참나무 거치대 위에 스티치 장식의 밤색 가죽 승마 안장과 등자, 재갈 달린 가죽 고삐, 하단 털손질 브러시와 발굽 정리 도구를 갖춘 3/4 안장 거치대.",
        },
    ),
    (
        "fm-f18-in-vet-exam-table",
        (48, 32),
        build_vet_exam_table,
        {
            "id": "fm-f18-in-vet-exam-table",
            "name": "가축 진료 검사대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "barn",
                "veterinary",
                "exam-table",
                "emerald-cross",
                "stethoscope",
                "low-furniture",
            ],
            "description": "에메랄드 그린 십자 배지(green[4])가 부착된 민트 에나멜 수납 하부장과 청결한 스테인리스 상판, 청록 매트 위 청진기·거즈 붕대 트레이·소독약 병을 갖춘 3/4 가축 진료 검사대.",
        },
    ),
    (
        "fm-f18-in-incubator-brooder",
        (32, 32),
        build_incubator_brooder,
        {
            "id": "fm-f18-in-incubator-brooder",
            "name": "병아리 온열 부화기",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "coop",
                "barn",
                "incubator",
                "brooder",
                "eggs",
                "low-furniture",
            ],
            "description": "따스한 호박빛 보온 램프가 비치는 유리 상판 삼나무 부화기 안에 크림색·점박이·청계 유정란들이 짚 베드 위에 포근히 안치되고 황동 온습도계를 갖춘 3/4 병아리 온열 부화기.",
        },
    ),
    (
        "fm-f18-in-coal-bellows-forge",
        (48, 48),
        build_coal_bellows_forge,
        {
            "id": "fm-f18-in-coal-bellows-forge",
            "name": "시골 대장간 풀무 화덕",
            "type": "tall_furniture",
            "w": 3,
            "h": 3,
            "tags": [
                "farm-valley",
                "indoor",
                "smithy",
                "forge",
                "bellows",
                "hearth",
                "blacksmith",
                "tall-furniture",
            ],
            "description": "리벳 철제 연통 후드와 자연석 화덕 위에 주황·백열 석탄 불꽃이 타오르고 우측 가죽 주름 풀무와 단조 집게·석탄 보관 아치가 어우러진 3/4 시골 대장간 풀무 화덕.",
        },
    ),
    (
        "fm-f18-in-anvil-stump-quench",
        (32, 32),
        build_anvil_stump_quench,
        {
            "id": "fm-f18-in-anvil-stump-quench",
            "name": "모루 나무토막·담금질 물통",
            "type": "low_furniture",
            "w": 2,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "smithy",
                "anvil",
                "quench-barrel",
                "hammer",
                "blacksmith",
                "low-furniture",
            ],
            "description": "굵은 참나무 그루터기에 단단히 고정된 뿔 달린 강철 모루와 달궈진 말편자·대장간 망치, 옆에서 하얀 수증기가 피어오르는 참나무 담금질 물통으로 구성된 3/4 모루 세트.",
        },
    ),
    (
        "fm-f18-in-plowshare-rack",
        (48, 32),
        build_plowshare_rack,
        {
            "id": "fm-f18-in-plowshare-rack",
            "name": "쟁기날·낫 수리 선반",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "smithy",
                "plowshare",
                "scythe",
                "sickle",
                "whetstone",
                "low-furniture",
            ],
            "description": "묵직한 참나무 거치 선반에 연마된 강철 보습(쟁기날) 한 쌍과 큰 낫·손낫, 숫돌 물받이와 구리 기름병이 정돈되어 거치된 3/4 쟁기날·낫 수리 선반.",
        },
    ),
    (
        "fm-f18-in-carpentry-sawbench",
        (48, 32),
        build_carpentry_sawbench,
        {
            "id": "fm-f18-in-carpentry-sawbench",
            "name": "목공 대패·톱 작업대",
            "type": "low_furniture",
            "w": 3,
            "h": 2,
            "tags": [
                "farm-valley",
                "indoor",
                "carpentry",
                "workbench",
                "hand-plane",
                "backsaw",
                "mallet",
                "low-furniture",
            ],
            "description": "전면 목공 바이스가 달린 너도밤나무 작업대 위에 곱슬거리는 대패밥과 서양 대패, 황동 등대톱, 나무 망치가 놓이고 하단 선반에 목재가 적재된 3/4 목공 작업대.",
        },
    ),
    (
        "fm-f18-in-horseshoe-wall-board",
        (32, 32),
        build_horseshoe_wall_board,
        {
            "id": "fm-f18-in-horseshoe-wall-board",
            "name": "편자·연장 벽걸이 판",
            "type": "wall_mounted",
            "w": 2,
            "h": 2,
            "hang": True,
            "tags": [
                "farm-valley",
                "indoor",
                "smithy",
                "wall-mounted",
                "hanging",
                "horseshoe",
                "pincers",
                "rasp",
            ],
            "description": "불에 그을린 탄화 참나무 벽걸이 명판 위에 행운을 부르는 U자형 철제·황동 말편자 두 개와 발굽 집게(pincers), 교차 눈금 줄(rasp)이 걸린 벽걸이 수납판.",
        },
    ),
]


def assert_zero_red_on_vet_table(canvas: PixelCanvas, pal: Palette) -> None:
    """Guarantee that fm-f18-in-vet-exam-table contains ZERO red/crimson/pink/brick pixels."""
    forbidden_ramps = ("red", "brick", "rooftile", "maple", "pink", "aka")
    forbidden_rgbs = {
        (col[0], col[1], col[2])
        for rname in forbidden_ramps
        for col in pal[rname]
    }
    emerald_rgb = pal["green"][4][:3]
    emerald_count = 0
    for y in range(canvas.h):
        for x in range(canvas.w):
            r, g, b, a = canvas.get(x, y)
            if a == 0:
                continue
            if (r, g, b) in forbidden_rgbs or (r > g + 18 and r > b + 18):
                raise RuntimeError(
                    f"Forbidden red-family pixel {(r, g, b)} at ({x}, {y}) on vet exam table"
                )
            if (r, g, b) == emerald_rgb:
                emerald_count += 1
    if emerald_count < 12:
        raise RuntimeError(f"Expected visible green[4] emerald cross, found {emerald_count} px")


def main(argv: Optional[Sequence[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Generate V15 farm-valley creamery, vet/tack & smithy/carpentry interiors (11 Gold Standard sprites)."
    )
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_OUT_DIR)
    parser.add_argument("--meta-out", type=Path, default=DEFAULT_META_PATH)
    args = parser.parse_args(argv)

    pal = load_ramps(args.palette)
    allowed_rgb = load_allowed_rgb(args.palette)

    args.out_dir.mkdir(parents=True, exist_ok=True)
    args.meta_out.parent.mkdir(parents=True, exist_ok=True)

    meta_entries: List[Dict[str, object]] = []

    with tempfile.TemporaryDirectory(prefix="ogv2_v15_farm_creamery_smithy_in_") as tmp_dir:
        stage_dir = Path(tmp_dir)
        staged: List[Tuple[str, Path, object]] = []

        for sprite_id, expected_dim, builder_fn, meta_dict in SPRITE_SPECS:
            canvas = builder_fn(pal)
            if (canvas.w, canvas.h) != expected_dim:
                raise RuntimeError(
                    f"{sprite_id}: expected {expected_dim}, got {(canvas.w, canvas.h)}"
                )
            if sprite_id == "fm-f18-in-vet-exam-table":
                assert_zero_red_on_vet_table(canvas, pal)

            stage_png = stage_dir / f"{sprite_id}.png"
            canvas.img.save(stage_png, format="PNG")

            report = verify_sprite(
                stage_png,
                allowed_rgb,
                forbid_pure_black=True,
            )
            if not report.ok:
                raise RuntimeError(f"{sprite_id} failed verify_sprite: {report.errors}")
            if (
                report.palette_violations != 0
                or report.alpha_violations != 0
                or report.pure_black_pixels != 0
            ):
                raise RuntimeError(
                    f"{sprite_id}: pv={report.palette_violations} "
                    f"av={report.alpha_violations} pb={report.pure_black_pixels}"
                )
            staged.append((sprite_id, stage_png, report))
            meta_entries.append(dict(meta_dict))

        for sprite_id, stage_png, _ in staged:
            dest_png = args.out_dir / f"{sprite_id}.png"
            shutil.copy2(stage_png, dest_png)
            final_rep = verify_sprite(dest_png, allowed_rgb, forbid_pure_black=True)
            if not final_rep.ok:
                raise RuntimeError(f"{sprite_id} post-copy verify failed: {final_rep.errors}")
            fill_pct = 100.0 * final_rep.opaque_pixels / (final_rep.width * final_rep.height)
            print(
                f"[OK] {sprite_id}.png ({final_rep.width}x{final_rep.height}) "
                f"opaque={final_rep.opaque_pixels} ({fill_pct:.1f}%) "
                f"colors={final_rep.unique_colors} "
                f"pv={final_rep.palette_violations} av={final_rep.alpha_violations} "
                f"pb={final_rep.pure_black_pixels} sha256={final_rep.pixel_sha256[:16]}"
            )

    args.meta_out.write_text(
        json.dumps(meta_entries, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    print(f"[OK] Wrote metadata ({len(meta_entries)} entries) -> {args.meta_out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
