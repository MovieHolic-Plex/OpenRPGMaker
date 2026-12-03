#!/usr/bin/env python3
"""OGv2 Gold Standard Wave-12 (G02) — Farm Valley Signature Buildings A.

Handcrafted 3/4 RPG pixel-art generator strictly locked to `palettes/farm-valley.json`
with zero pure-black pixels, zero uniform ink[0] outlines, material-specific ramp[0]
contours, staggered shingle/standing-seam roofs (32-41% height), interior lit windows,
2px overhanging eaves shadows, and 2-tone opaque ground contact shadows.

Generates ONLY these 4 signature buildings:
  1. fm-bld-farmhouse-cottage.png (7x7 = 112x112px)
  2. fm-bld-red-gambrel-barn.png  (8x8 = 128x128px)
  3. fm-bld-stone-grain-silo.png  (3x8 =  48x128px)
  4. fm-bld-dutch-windmill.png    (6x9 =  96x144px)
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
DEFAULT_STAGE_DIR = ROOT / "tiledata" / "farm-valley" / "ogv2-w12" / "_stage_g02"

Color = tuple[int, int, int, int]
TRANSPARENT: Color = (0, 0, 0, 0)


def _load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255) for h in hexes
        ]
    return ramps


R = _load_ramps(PALETTE_PATH)


def C(ramp: str, idx: int) -> Color:
    arr = R[ramp]
    if idx < 0:
        return arr[0]
    if idx >= len(arr):
        return arr[-1]
    return arr[idx]


def _hnoise(x: int, y: int, seed: int = 0) -> int:
    v = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFF


class Canvas:
    """Pixel-exact RGBA canvas with ramp-aware shading helpers."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[Color]] = [
            [TRANSPARENT for _ in range(w)] for _ in range(h)
        ]
        self._color_to_ramp: dict[Color, tuple[str, int]] = {}
        for rname, cols in R.items():
            for i, col in enumerate(cols):
                if col not in self._color_to_ramp:
                    self._color_to_ramp[col] = (rname, i)

    def p(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def p_under(self, x: int, y: int, c: Color) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> Color:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return TRANSPARENT

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        ya = max(0, min(y0, y1))
        yb = min(self.h - 1, max(y0, y1))
        xa = max(0, min(x0, x1))
        xb = min(self.w - 1, max(x0, x1))
        for y in range(ya, yb + 1):
            row = self.px[y]
            for x in range(xa, xb + 1):
                row[x] = c

    def hline(self, x0: int, x1: int, y: int, c: Color) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: Color) -> None:
        self.rect(x, y0, x, y1, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: Color) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def darken(self, x: int, y: int, steps: int = 1, floor_idx: int = 0) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, max(floor_idx, idx - steps))

    def brighten(self, x: int, y: int, steps: int = 1) -> None:
        if not (0 <= x < self.w and 0 <= y < self.h):
            return
        cur = self.px[y][x]
        if cur[3] == 0:
            return
        info = self._color_to_ramp.get(cur)
        if info is not None:
            rname, idx = info
            self.px[y][x] = C(rname, idx + steps)

    def darken_rect(
        self, x0: int, y0: int, x1: int, y1: int, steps: int = 1, floor_idx: int = 0
    ) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.darken(x, y, steps=steps, floor_idx=floor_idx)

    def ground_shadow_ellipse(
        self, cx: float, cy: float, rx: float, ry: float
    ) -> None:
        """2-tone opaque ground contact shadow (only fills transparent pixels)."""
        inner = C("pavement", 0)
        outer = C("pavement", 1)
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        for y in range(y0, y1 + 1):
            dy = (y - cy) / max(0.5, ry)
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.5, rx)
                d2 = dx * dx + dy * dy
                if d2 <= 0.74:
                    self.p_under(x, y, inner)
                elif d2 <= 1.0:
                    self.p_under(x, y, outer)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        im = Image.new("RGBA", (self.w, self.h))
        im.putdata([c for row in self.px for c in row])
        im.save(path, format="PNG")


# ==============================================================================
# Shared Architectural Micro-Components
# ==============================================================================
def draw_flowerbox(
    cv: Canvas, x0: int, y0: int, x1: int, seed: int = 1
) -> None:
    """3/4 cedar flowerbox with brackets, cascading leaves, and multi-color blooms."""
    # Cast shadow onto wall underneath
    cv.darken_rect(x0 + 1, y0 + 6, x1 + 1, y0 + 7, steps=2, floor_idx=1)
    # Corbel brackets under trough
    for bx in (x0 + 3, (x0 + x1) // 2, x1 - 3):
        cv.vline(bx, y0 + 5, y0 + 7, C("wood", 1))
        cv.p(bx + 1, y0 + 5, C("wood", 3))

    # Cedar trough box (y0+2 .. y0+5)
    cv.hline(x0, x1, y0 + 2, C("wood", 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 2, C("cedar", 5))
    cv.hline(x0 + 1, x1 - 1, y0 + 3, C("cedar", 4))
    cv.hline(x0 + 1, x1 - 1, y0 + 4, C("wood", 3))
    cv.hline(x0, x1, y0 + 5, C("wood", 0))
    cv.vline(x0, y0 + 2, y0 + 5, C("wood", 0))
    cv.vline(x1, y0 + 2, y0 + 5, C("wood", 0))
    # Vertical plank seams on flowerbox
    for sx in range(x0 + 4, x1 - 2, 4):
        cv.vline(sx, y0 + 3, y0 + 4, C("wood", 2))

    # Lush multi-lobed foliage crown (y0-2 .. y0+2)
    for x in range(x0 - 1, x1 + 2):
        n = _hnoise(x, y0, seed)
        top_dy = -2 if (x - x0) % 3 == 1 else -1
        for y in range(y0 + top_dy, y0 + 3):
            if (x == x0 - 1 or x == x1 + 1) and y < y0:
                continue
            tone = 5 if y == y0 + top_dy and (x + n) % 3 == 0 else (
                4 if y <= y0 else (3 if y == y0 + 1 else 2)
            )
            if x > (x0 + x1) // 2 + 3:
                tone = max(1, tone - 1)
            cv.p(x, y, C("foliage", tone))
        # Cascading leaf tendrils over the lip
        if n % 4 == 0 and x0 < x < x1:
            cv.p(x, y0 + 3, C("foliage", 3))
            if n % 8 == 0:
                cv.p(x, y0 + 4, C("foliage", 2))

    # Bright geranium & daisy blossoms clustered naturally
    bloom_palettes = [
        (C("red", 4), C("red", 5), C("red", 2)),
        (C("pink", 4), C("pink", 5), C("pink", 2)),
        (C("yellow", 4), C("yellow", 5), C("orange", 3)),
    ]
    idx = 0
    for bx in range(x0 + 1, x1 - 1, 4):
        mid_c, hi_c, sh_c = bloom_palettes[(idx + seed) % len(bloom_palettes)]
        by = y0 - 1 if idx % 2 == 0 else y0
        cv.p(bx, by, hi_c)
        cv.p(bx + 1, by, mid_c)
        cv.p(bx, by + 1, mid_c)
        cv.p(bx + 1, by + 1, sh_c)
        idx += 1


def draw_lit_paned_window(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    frame_ramp: str = "wood",
    curtain_ramp: str = "orange",
    has_shutters: bool = True,
    shutter_ramp: str = "midori",
    seed: int = 0,
) -> None:
    """Paned cottage/mill window with curtains, glowing lamp, sill & optional shutters."""
    # Optional louvered wooden shutters flanking window
    if has_shutters:
        sw = 5
        for side, sx0 in enumerate((x0 - sw, x1 + 1)):
            sx1 = sx0 + sw - 1
            # Shutter drop shadow
            cv.darken_rect(sx0 + 1, y0 + 2, sx1 + 1, y1 + 1, steps=2, floor_idx=1)
            # Shutter body
            for y in range(y0 + 1, y1):
                for x in range(sx0, sx1 + 1):
                    if x in (sx0, sx1) or y in (y0 + 1, y1 - 1):
                        cv.p(x, y, C(shutter_ramp, 0))
                    else:
                        slat = 4 if (y - y0) % 2 == 0 else 2
                        if side == 1:
                            slat = max(1, slat - 1)
                        if x == sx0 + 1 and (y - y0) % 2 == 0:
                            slat = min(5, slat + 1)
                        cv.p(x, y, C(shutter_ramp, slat))
            # Iron hinge straps & S-holdback
            for hy in (y0 + 3, y1 - 4):
                hx = sx1 if side == 0 else sx0
                cv.p(hx, hy, C("steel", 1))
            cv.p(sx0 + 2, y1 - 3, C("steel", 1))

    # Outer window casing
    cv.rect(x0, y0, x1, y1, C(frame_ramp, 0))
    cv.hline(x0 + 1, x1 - 1, y0 + 1, C(frame_ramp, 5))
    cv.vline(x0 + 1, y0 + 1, y1 - 1, C(frame_ramp, 4))
    cv.vline(x1 - 1, y0 + 1, y1 - 1, C(frame_ramp, 2))
    cv.hline(x0 + 1, x1 - 1, y1 - 1, C(frame_ramp, 3))

    # Interior glass bounds
    gx0, gy0, gx1, gy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    gw = gx1 - gx0 + 1
    gh = gy1 - gy0 + 1
    lamp_x = gx0 + gw // 2
    lamp_y = gy0 + gh // 2 + 1

    # Warm glowing interior room + radial lamp falloff
    for y in range(gy0, gy1 + 1):
        for x in range(gx0, gx1 + 1):
            dist = math.hypot((x - lamp_x) * 0.9, (y - lamp_y) * 1.1)
            if dist <= 1.8:
                col = C("yellow", 5)
            elif dist <= 3.6:
                col = C("yellow", 4)
            elif dist <= 5.8:
                col = C("orange", 4)
            elif y < gy0 + gh // 2:
                col = C("orange", 3)
            else:
                col = C("orange", 2)
            cv.p(x, y, col)

    # Tiny lamp shade & base silhouette inside room
    if gw >= 8 and gh >= 9:
        cv.hline(lamp_x - 1, lamp_x + 1, lamp_y - 1, C("cream", 6))
        cv.p(lamp_x, lamp_y - 2, C("yellow", 5))
        cv.vline(lamp_x, lamp_y + 1, min(gy1, lamp_y + 2), C("wood", 3))
        # Tiny potted herb on interior sill (right side)
        if gx1 - 2 > lamp_x + 1:
            cv.p(gx1 - 2, gy1, C("brick", 3))
            cv.p(gx1 - 2, gy1 - 1, C("foliage", 4))

    # Draped side curtains tied back on left & right edges of glass
    if gw >= 9:
        for dy in range(gh):
            y = gy0 + dy
            cw = 3 if dy < 2 else (2 if dy < gh - 3 else 1)
            for dx in range(cw):
                # Left curtain
                c_idx = 5 if dx == cw - 1 else 4
                cv.p(gx0 + dx, y, C(curtain_ramp, min(len(R[curtain_ramp]) - 1, c_idx)))
                # Right curtain
                r_idx = 4 if dx == cw - 1 else 3
                cv.p(gx1 - dx, y, C(curtain_ramp, min(len(R[curtain_ramp]) - 1, r_idx)))
            # Tie-back sash near lower third
            if dy == (gh * 2) // 3:
                cv.p(gx0, y, C("cream", 6))
                cv.p(gx1, y, C("cream", 5))

    # Crisp diagonal glass reflection glint in upper-left pane
    cv.p(gx0 + 1, gy0 + 1, C("cream", 6))
    if gw >= 8:
        cv.p(gx0 + 2, gy0 + 2, C("yellow", 5))

    # Wooden muntin crossbars (2x2 or 2x3 panes)
    mx = (gx0 + gx1) // 2
    cv.vline(mx, gy0, gy1, C(frame_ramp, 2))
    if gh >= 11:
        my1 = gy0 + gh // 3
        my2 = gy0 + (2 * gh) // 3
        cv.hline(gx0, gx1, my1, C(frame_ramp, 2))
        cv.hline(gx0, gx1, my2, C(frame_ramp, 2))
        cv.p(mx, my1, C(frame_ramp, 3))
        cv.p(mx, my2, C(frame_ramp, 3))
    elif gh >= 6:
        my = (gy0 + gy1) // 2
        cv.hline(gx0, gx1, my, C(frame_ramp, 2))
        cv.p(mx, my, C(frame_ramp, 3))

    # Projecting window sill at bottom (y1 .. y1+1)
    cv.hline(x0 - 1, x1 + 1, y1, C(frame_ramp, 5))
    cv.hline(x0 - 1, x1 + 1, y1 + 1, C(frame_ramp, 1))
    cv.p(x0 - 1, y1, C(frame_ramp, 0))
    cv.p(x1 + 1, y1, C(frame_ramp, 0))


# ==============================================================================
# 1. fm-bld-farmhouse-cottage.png (7x7 = 112x112px)
# ==============================================================================
def build_farmhouse_cottage() -> Canvas:
    """Cozy 7x7 pitched terracotta-shingle cottage with brick chimney, attic dormer,
    cream stone-and-half-timber facade, shuttered flowerbox windows, timber porch
    awning, paneled oak front door & welcome stone step centered at bottom row h-1.
    """
    cv = Canvas(112, 112)

    # ------------------------------------------------------------------
    # A. Ground Contact Shadow (2-tone opaque, bottom row y=103..111)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(55.5, 104.5, 51.0, 5.2)
    cv.ground_shadow_ellipse(55.5, 108.0, 22.0, 3.6)

    # ------------------------------------------------------------------
    # B. Cream Limewash & Half-Timber Facade + Fieldstone Plinth (y=51..104)
    # ------------------------------------------------------------------
    wx0, wx1 = 7, 104
    wy0, wy1 = 51, 103

    # Warm cream limewash plaster fill with subtle trowel grain & 3/4 right shade
    for y in range(wy0, 90):
        for x in range(wx0 + 3, wx1 - 2):
            n = _hnoise(x, y, 17)
            base_idx = 5 if x < 48 else (4 if x < 82 else 3)
            if (x + y * 3) % 13 == 0 and n < 110:
                base_idx = max(2, base_idx - 1)
            elif n > 225 and x < 72:
                base_idx = min(6, base_idx + 1)
            col = C("cream", base_idx) if n % 5 != 0 else C("kinari", min(5, base_idx))
            cv.p(x, y, col)

    # Half-timber oak structural frame (corner posts, studs, girt beam, braces)
    def draw_timber_v(tx0: int, tx1: int, ty0: int, ty1: int, right_side: bool = False) -> None:
        for y in range(ty0, ty1 + 1):
            n = _hnoise(tx0, y, 31)
            for x in range(tx0, tx1 + 1):
                if x == tx0:
                    c = C("wood", 0) if tx0 == wx0 else C("wood", 1)
                elif x == tx1:
                    c = C("wood", 0) if tx1 == wx1 else C("darkwood", 2)
                elif x == tx0 + 1:
                    c = C("wood", 4 if not right_side else 3)
                else:
                    c = C("wood", 3 if n < 160 else 2)
                cv.p(x, y, c)

    # Horizontal mid-wall timber girt (y=80..82) & sill plate (y=88..89)
    for y, idx in ((80, 1), (81, 4), (82, 2), (88, 1), (89, 3)):
        for x in range(wx0 + 1, wx1):
            tone = max(1, idx - 1) if x > 80 and idx > 1 else idx
            cv.p(x, y, C("wood", tone))

    # Diagonal half-timber corner braces (authentic European/country cottage joinery)
    for step in range(11):
        # Upper-left corner brace
        cv.p(11 + step, 64 - step, C("wood", 1))
        cv.p(11 + step, 65 - step, C("wood", 4))
        cv.p(11 + step, 66 - step, C("wood", 2))
        # Upper-right corner brace
        cv.p(100 - step, 64 - step, C("wood", 1))
        cv.p(100 - step, 65 - step, C("wood", 3))
        cv.p(100 - step, 66 - step, C("wood", 2))
        # Lower bay braces
        if step < 7:
            cv.p(11 + step, 82 + step, C("wood", 3))
            cv.p(11 + step, 83 + step, C("wood", 1))
            cv.p(100 - step, 82 + step, C("wood", 2))
            cv.p(100 - step, 83 + step, C("wood", 1))

    # Vertical oak corner posts & flanking porch studs
    draw_timber_v(wx0, wx0 + 3, wy0, 89, right_side=False)
    draw_timber_v(35, 37, wy0, 89, right_side=False)
    draw_timber_v(74, 76, wy0, 89, right_side=True)
    draw_timber_v(wx1 - 3, wx1, wy0, 89, right_side=True)

    # Coursed Fieldstone Plinth Base (x=6..105, y=90..104)
    cv.hline(6, 105, 90, C("stone", 0))
    cv.hline(7, 104, 91, C("stone", 5))
    stone_courses = [(92, 95, 0), (96, 99, 5), (100, 103, 2)]
    for cy0, cy1, x_off in stone_courses:
        x = 7
        while x <= 104:
            sw = 7 + (_hnoise(x, cy0, 43) % 4)
            sx1 = min(104, x + sw - 1)
            shade_bias = 0 if x < 52 else (-1 if x > 82 else 0)
            use_flag = (_hnoise(x, cy0, 91) % 4 == 0)
            ramp = "flagstone" if use_flag else "stone"
            max_i = len(R[ramp]) - 1
            for sy in range(cy0, cy1 + 1):
                for sx in range(x, sx1 + 1):
                    if sy == cy1 or sx == sx1:
                        col = C("stone", max(1, 2 + shade_bias))
                    elif sy == cy0 and sx < sx1 - 1:
                        col = C(ramp, min(max_i, 5 + shade_bias))
                    elif sx == x:
                        col = C(ramp, min(max_i, 4 + shade_bias))
                    else:
                        v = 4 if _hnoise(sx, sy, 55) < 150 else 3
                        col = C(ramp, max(1, min(max_i, v + shade_bias)))
                    cv.p(sx, sy, col)
            x = sx1 + 1
    # Stone plinth outer material contours (stone[0], never ink[0])
    cv.vline(6, 90, 104, C("stone", 0))
    cv.vline(105, 90, 104, C("stone", 0))
    cv.hline(6, 105, 104, C("stone", 0))
    # Subtle damp moss tufts along stone base
    for mx in (12, 13, 30, 31, 79, 80, 98):
        cv.p(mx, 103, C("moss", 2))
        if mx % 2 == 0:
            cv.p(mx, 102, C("moss", 3))

    # 2px Overhanging Main Eaves Shadow Band across facade (y=52..54)
    cv.darken_rect(wx0 + 1, 52, wx1 - 1, 53, steps=2, floor_idx=1)
    cv.darken_rect(wx0 + 1, 54, wx1 - 1, 54, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # C. Left & Right Shuttered Lit Windows + Flowerboxes
    # ------------------------------------------------------------------
    draw_lit_paned_window(
        cv, 17, 58, 29, 75,
        frame_ramp="wood", curtain_ramp="orange",
        has_shutters=True, shutter_ramp="midori", seed=1,
    )
    draw_flowerbox(cv, 15, 77, 31, seed=11)

    draw_lit_paned_window(
        cv, 82, 58, 94, 75,
        frame_ramp="wood", curtain_ramp="pink",
        has_shutters=True, shutter_ramp="midori", seed=2,
    )
    draw_flowerbox(cv, 80, 77, 96, seed=23)

    # ------------------------------------------------------------------
    # D. Pitched Terracotta / Warm-Shingle Main Gable Roof (y=11..51, 37% height!)
    # ------------------------------------------------------------------
    roof_top = 12
    roof_bot = 50
    for y in range(roof_top, roof_bot + 1):
        t = (y - roof_top) / (roof_bot - roof_top)
        half_span = int(round(46 + t * 6.0))  # 92px at ridge -> 104px at eaves
        rx0 = 55 - half_span
        rx1 = 56 + half_span

        # Carved wooden bargeboards along left & right gable rakes
        cv.p(rx0, y, C("rooftile", 0))
        cv.p(rx0 + 1, y, C("wood", 5))
        cv.p(rx0 + 2, y, C("wood", 3))
        cv.p(rx1, y, C("rooftile", 0))
        cv.p(rx1 - 1, y, C("wood", 2))
        cv.p(rx1 - 2, y, C("wood", 1))

        # Staggered terracotta/clay shingles (4px course height, 6px shingle width)
        ry = y - (roof_top + 3)
        if ry < 0:
            continue
        course = ry // 4
        in_row = ry % 4
        stagger = (course % 2) * 3
        for x in range(rx0 + 3, rx1 - 2):
            sx = x + stagger
            tile_col = sx // 6
            in_tile = sx % 6
            n = _hnoise(tile_col, course, 71)
            # Pick warm terracotta family per shingle for rich hand-fired variation
            ramp = "rooftile" if n % 3 != 0 else ("brick" if n % 2 == 0 else "aka")
            max_i = len(R[ramp]) - 1
            # Left-top sunlit -> right-side subtle shade
            light_bias = 1 if (x < 46 and course < 5 and n > 150) else (
                -1 if x > 84 else 0
            )
            if in_row == 0:
                idx = 1 if in_tile == 0 else 2
            elif in_row == 1:
                idx = 1 if in_tile == 0 else min(max_i, 5 + light_bias)
            elif in_row == 2:
                idx = 2 if in_tile == 0 else max(2, min(max_i, 4 + light_bias))
            else:
                # Scalloped bottom lip of shingle
                if in_tile in (0, 5):
                    idx = 1
                else:
                    idx = max(2, min(max_i, 3 + light_bias))
            cv.p(x, y, C(ramp, idx))

    # Terracotta barrel ridge beam (y=11..14) with ornamental finial endcaps
    rx0_top, rx1_top = 9, 102
    cv.hline(rx0_top + 1, rx1_top - 1, 11, C("rooftile", 0))
    for x in range(rx0_top + 2, rx1_top - 1):
        seg = (x - rx0_top) % 5
        if seg == 0:
            cv.p(x, 12, C("rooftile", 3))
            cv.p(x, 13, C("rooftile", 2))
            cv.p(x, 14, C("rooftile", 1))
        else:
            cv.p(x, 12, C("rooftile", 6 if seg in (1, 2) else 5))
            cv.p(x, 13, C("rooftile", 4))
            cv.p(x, 14, C("rooftile", 1))
    # Ridge endcap finials (like jp-bldg-c-teishoku)
    for fx in (rx0_top, rx1_top - 2):
        cv.rect(fx, 10, fx + 2, 14, C("rooftile", 0))
        cv.p(fx + 1, 10, C("rooftile", 5))
        cv.p(fx + 1, 11, C("rooftile", 6))
        cv.hline(fx + 1, fx + 1, 12, C("rooftile", 4))
        cv.p(fx + 1, 13, C("rooftile", 2))

    # Eaves fascia trim & exposed rafter tails (y=50..51)
    cv.hline(3, 108, 49, C("rooftile", 0))
    cv.hline(4, 107, 50, C("cream", 5))
    cv.hline(4, 107, 51, C("wood", 2))
    cv.p(3, 50, C("wood", 0))
    cv.p(108, 50, C("wood", 0))
    for rx in range(8, 105, 6):
        cv.p(rx, 51, C("wood", 4))
        cv.p(rx + 1, 51, C("wood", 1))

    # Organic moss tufts on terracotta shingles
    for mx, my in ((18, 44), (19, 45), (21, 46), (73, 45), (74, 46), (76, 44)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 4))
        cv.p(mx, my + 1, C("foliage", 2))

    # ------------------------------------------------------------------
    # E. Brick Chimney + Cast Shadow onto Roof (x=79..93, y=2..30)
    # ------------------------------------------------------------------
    # Diagonal chimney shadow cast down-right onto roof shingles
    for sy in range(14, 34):
        dx_sh = (sy - 14) // 2
        cv.darken_rect(92, sy, min(103, 95 + dx_sh), sy, steps=2, floor_idx=1)
    cv.darken_rect(80, 29, 93, 31, steps=2, floor_idx=1)

    # Twin terracotta chimney pots (y=2..5)
    for px in (82, 88):
        cv.rect(px, 2, px + 3, 5, C("brick", 0))
        cv.hline(px + 1, px + 2, 2, C("brick", 1))  # dark flue opening
        cv.p(px + 1, 3, C("brick", 5))
        cv.p(px + 2, 3, C("brick", 3))
        cv.p(px + 1, 4, C("brick", 4))
        cv.p(px + 2, 4, C("brick", 2))

    # Corbeled limestone chimney cap (x=78..94, y=5..8)
    cv.rect(78, 5, 94, 8, C("stone", 0))
    cv.hline(79, 93, 6, C("stone", 6))
    cv.hline(79, 93, 7, C("stone", 4))
    cv.p(93, 6, C("stone", 3))
    cv.p(93, 7, C("stone", 2))

    # Coursed red brick chimney shaft (x=80..92, y=9..28)
    cv.vline(80, 9, 28, C("brick", 0))
    cv.vline(92, 9, 28, C("brick", 0))
    for y in range(9, 29):
        row_idx = (y - 9) // 3
        in_c = (y - 9) % 3
        stag = (row_idx % 2) * 3
        for x in range(81, 92):
            if in_c == 2:
                cv.p(x, y, C("cream", 2 if x < 89 else 1))
            elif (x + stag) % 5 == 0:
                cv.p(x, y, C("cream", 2))
            else:
                b_tone = 5 if x < 85 else (4 if x < 89 else 2)
                if _hnoise(x, y, 61) > 190:
                    b_tone = max(2, b_tone - 1)
                cv.p(x, y, C("brick", b_tone))
    # Lead flashing step along chimney base
    cv.hline(79, 93, 28, C("steel", 3))
    cv.hline(80, 92, 29, C("steel", 1))

    # ------------------------------------------------------------------
    # F. Attic Gable Dormer Window (x=37..74, y=16..47)
    # ------------------------------------------------------------------
    # Cast shadow from dormer onto right roof slope
    for dy in range(18, 46):
        span = min(7, (dy - 16) // 3 + 2)
        cv.darken_rect(68, dy, 68 + span, dy, steps=2, floor_idx=1)

    # Dormer front wall (cream plaster + oak studs, x=43..68, y=26..46)
    for y in range(26, 47):
        half = min(13, max(1, y - 16))
        lx = max(43, 55 - half)
        rx = min(68, 56 + half)
        for x in range(lx, rx + 1):
            if x in (43, 44, 67, 68) and y >= 29:
                cv.p(x, y, C("wood", 0 if x in (43, 68) else (4 if x == 44 else 2)))
            else:
                cv.p(x, y, C("cream", 5 if x < 56 else 4))
    cv.hline(43, 68, 46, C("wood", 1))

    # Dormer pitched gable roof & crisp bargeboards (peak at x=55..56, y=16)
    for step in range(18):
        y = 16 + step
        lx = 55 - step
        rx = 56 + step
        if y <= 33:
            # Side roof shingle wing visible outside bargeboards
            if step >= 4:
                for sx in range(lx - 2, lx):
                    cv.p(sx, y, C("rooftile", 4 if (sx + y) % 2 == 0 else 5))
                cv.p(lx - 3, y, C("rooftile", 0))
                for sx in range(rx + 1, rx + 3):
                    cv.p(sx, y, C("rooftile", 2 if (sx + y) % 2 == 0 else 3))
                cv.p(rx + 3, y, C("rooftile", 0))
            # Crisp cream/wood bargeboard rake
            cv.p(lx, y, C("wood", 0))
            cv.p(lx + 1, y, C("cream", 6))
            cv.p(lx + 2, y, C("cream", 4))
            cv.p(lx + 3, y, C("wood", 1))
            cv.p(rx, y, C("wood", 0))
            cv.p(rx - 1, y, C("cream", 5))
            cv.p(rx - 2, y, C("cream", 3))
            cv.p(rx - 3, y, C("wood", 1))

    # Dormer 4-pane lit casement window (x=49..62, y=28..42)
    draw_lit_paned_window(
        cv, 49, 28, 62, 42,
        frame_ramp="wood", curtain_ramp="cream",
        has_shutters=False, seed=7,
    )

    # ------------------------------------------------------------------
    # G. Timber Porch Awning, Paneled Oak Door & Welcome Steps (x=34..77, y=45..110)
    # ------------------------------------------------------------------
    # Pitched cedar-shingle porch awning (y=45..59)
    for y in range(45, 59):
        t = (y - 45) / 13.0
        px0 = int(round(37 - t * 3))
        px1 = int(round(74 + t * 3))
        cv.p(px0, y, C("wood", 0))
        cv.p(px1, y, C("wood", 0))
        ry = y - 45
        course = ry // 3
        in_r = ry % 3
        stag = (course % 2) * 3
        for x in range(px0 + 1, px1):
            in_t = (x + stag) % 5
            if ry == 0:
                cv.p(x, y, C("cedar", 6 if x < 60 else 5))
            elif in_r == 0 or in_t == 0:
                cv.p(x, y, C("wood", 2))
            else:
                tone = 5 if (in_r == 1 and x < 58) else (4 if x < 64 else 3)
                cv.p(x, y, C("cedar", tone))
    # Porch fascia & underside shadow (y=59..62)
    cv.hline(34, 77, 59, C("cream", 6))
    cv.hline(34, 77, 60, C("wood", 3))
    cv.hline(35, 76, 61, C("wood", 0))
    cv.darken_rect(36, 62, 75, 63, steps=2, floor_idx=1)

    # Porch back wall clapboard detail & warm brass lantern
    for y in range(62, 98):
        if y % 3 == 0:
            for x in range(38, 74):
                cv.p(x, y, C("cream", 3))

    # Turned cream/oak porch posts (x=36..38 and x=73..75, y=61..98)
    for px0, right_p in ((36, False), (73, True)):
        for y in range(61, 99):
            cv.p(px0, y, C("wood", 1))
            cv.p(px0 + 1, y, C("cream", 6 if not right_p else 5))
            cv.p(px0 + 2, y, C("cream", 4 if not right_p else 3))
            if y in (63, 83, 97):
                cv.hline(px0, px0 + 2, y, C("wood", 3))

    # Porch wooden railings flanking the doorway (x=39..45 and x=66..72, y=84..98)
    for rx0, rx1 in ((39, 45), (66, 72)):
        cv.hline(rx0, rx1, 84, C("wood", 1))
        cv.hline(rx0, rx1, 85, C("cream", 6))
        cv.hline(rx0, rx1, 96, C("cream", 4))
        for bx in range(rx0 + 1, rx1, 2):
            cv.vline(bx, 86, 95, C("cream", 5))
            cv.vline(bx + 1, 86, 95, C("wood", 2))

    # Warm glowing brass porch lantern on left wall (x=40..44, y=65..72)
    for gy in range(63, 75):
        for gx in range(39, 47):
            if math.hypot(gx - 42, gy - 69) <= 4.2:
                cv.brighten(gx, gy, steps=1)
    cv.hline(41, 43, 65, C("steel", 1))
    cv.hline(40, 44, 66, C("steel", 2))
    cv.rect(41, 67, 43, 70, C("yellow", 5))
    cv.p(43, 69, C("orange", 4))
    cv.vline(40, 67, 70, C("steel", 1))
    cv.vline(44, 67, 70, C("steel", 1))
    cv.hline(41, 43, 71, C("steel", 1))
    cv.p(42, 72, C("steel", 0))

    # Paneled Oak Front Door Centered at x=47..64, y=64..98 (dx=3, with porch steps to y=110)
    cv.rect(46, 64, 65, 98, C("wood", 0))
    cv.hline(47, 64, 65, C("cream", 6))
    cv.vline(47, 65, 98, C("cream", 5))
    cv.vline(64, 65, 98, C("cream", 4))
    # Oak door leaf (x=48..63, y=66..98)
    cv.rect(48, 66, 63, 98, C("wood", 1))
    cv.rect(49, 67, 62, 97, C("wood", 4))
    cv.vline(49, 67, 97, C("wood", 5))
    cv.vline(62, 67, 97, C("wood", 2))
    # Upper arched warm-lit glass fanlight inside oak door (x=51..60, y=69..76)
    cv.rect(51, 70, 60, 76, C("wood", 1))
    cv.hline(52, 59, 69, C("wood", 1))
    for y in range(70, 76):
        for x in range(52, 60):
            cv.p(x, y, C("yellow", 5 if y < 73 else 4))
    cv.vline(55, 70, 75, C("wood", 2))
    cv.hline(52, 59, 73, C("wood", 2))
    # Lush evergreen berry welcome wreath on door (centered at 55..56, 75..81)
    for wy in range(74, 82):
        for wx in range(52, 60):
            d = math.hypot(wx - 55.5, wy - 77.5)
            if 1.4 <= d <= 3.6:
                cv.p(wx, wy, C("foliage", 5 if wy < 77 else (4 if wx < 56 else 2)))
    cv.p(55, 74, C("red", 4))
    cv.p(56, 74, C("red", 5))
    cv.p(53, 78, C("red", 4))
    cv.p(58, 77, C("red", 4))
    # Lower carved recessed oak panels (x=51..54 and x=57..60, y=84..95)
    for px0, px1 in ((51, 54), (57, 60)):
        cv.rect(px0, 84, px1, 95, C("wood", 2))
        cv.vline(px1, 85, 95, C("wood", 5))
        cv.hline(px0 + 1, px1, 95, C("wood", 5))
        cv.rect(px0 + 1, 85, px1 - 1, 94, C("wood", 3))
    # Gleaming brass doorknob & keyhole plate
    cv.p(61, 83, C("yellow", 5))
    cv.p(61, 84, C("yellow", 3))

    # Timber Porch Deck (x=35..76, y=99..102) & 2-Step Welcome Stone Stairs (y=103..109)
    cv.rect(35, 99, 76, 102, C("wood", 0))
    for x in range(36, 76):
        plank_c = C("floorwood", 4 if (x % 4) != 0 else 2)
        cv.p(x, 100, C("floorwood", 5 if (x % 4) != 0 else 3))
        cv.p(x, 101, plank_c)
    # Two wide flagstone welcome steps centered at bottom row h-1 (x=42..69, y=103..109)
    for step_i, (sx0, sx1, sy0) in enumerate(((43, 68, 103), (41, 70, 106))):
        cv.rect(sx0, sy0, sx1, sy0 + 3, C("stone", 0))
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 1, C("stone", 6 if step_i == 0 else 5))
        cv.hline(sx0 + 1, sx1 - 1, sy0 + 2, C("stone", 4 if step_i == 0 else 3))
        for jx in range(sx0 + 7, sx1 - 3, 8):
            cv.vline(jx, sy0 + 1, sy0 + 2, C("stone", 2))

    # Potted boxwood shrubs flanking porch steps (x=36..41 and x=70..75, y=97..106)
    for bx in (36, 70):
        # Terracotta pot
        cv.rect(bx + 1, 101, bx + 4, 106, C("brick", 0))
        cv.hline(bx, bx + 5, 101, C("brick", 5))
        cv.rect(bx + 2, 102, bx + 3, 105, C("brick", 4))
        cv.p(bx + 3, 103, C("brick", 2))
        # Clustered shrub crown
        for sy in range(96, 101):
            for sx in range(bx, bx + 6):
                if (sy == 96 and sx in (bx, bx + 5)):
                    continue
                t_idx = 5 if (sy <= 97 and sx < bx + 4) else (4 if sy < 99 else 2)
                cv.p(sx, sy, C("foliage", t_idx))
        cv.p(bx + 2, 97, C("yellow", 5))
        cv.p(bx + 4, 98, C("pink", 4))

    # ------------------------------------------------------------------
    # H. Cozy Side-Yard Props: Stacked Firewood (Left) & Herb Pots + Can (Right)
    # ------------------------------------------------------------------
    # Stacked split firewood logs at left base (x=11..27, y=95..104)
    log_centers = [(14, 102), (18, 102), (22, 102), (25, 102), (16, 99), (20, 99), (23, 99), (18, 96), (21, 96)]
    for lx, ly in log_centers:
        cv.rect(lx - 2, ly - 1, lx + 2, ly + 1, C("wood", 0))
        cv.p(lx - 1, ly - 1, C("wood", 4))
        cv.p(lx, ly - 1, C("cream", 5))
        cv.p(lx + 1, ly - 1, C("cream", 4))
        cv.p(lx - 1, ly, C("cream", 5))
        cv.p(lx, ly, C("cedar", 3))
        cv.p(lx + 1, ly, C("cream", 4))

    # Galvanized watering can & terracotta herb pot at right base (x=83..99, y=95..104)
    # Herb pot (x=84..89, y=96..104)
    cv.rect(84, 99, 89, 104, C("brick", 0))
    cv.hline(84, 89, 99, C("brick", 5))
    cv.rect(85, 100, 88, 103, C("brick", 4))
    for hx in range(84, 90):
        cv.p(hx, 97, C("foliage", 4 if hx % 2 == 0 else 5))
        cv.p(hx, 98, C("foliage", 3))
    cv.p(86, 96, C("foliage", 5))
    # Galvanized watering can (x=92..99, y=97..104)
    cv.rect(93, 99, 98, 104, C("steel", 0))
    cv.rect(94, 100, 97, 103, C("steel", 4))
    cv.vline(94, 100, 103, C("coolwhite", 4))
    cv.hline(94, 97, 98, C("steel", 2))
    cv.p(98, 100, C("steel", 2))  # handle
    cv.p(99, 101, C("steel", 2))
    cv.p(92, 101, C("steel", 3))  # spout
    cv.p(91, 99, C("steel", 4))
    cv.p(90, 98, C("yellow", 4))  # brass rose nozzle

    return cv


# ==============================================================================
# 2. fm-bld-red-gambrel-barn.png (8x8 = 128x128px)
# ==============================================================================
def build_red_gambrel_barn() -> Canvas:
    """Iconic 8x8 two-slope Dutch gambrel barn with slate shingles (`kawara`/`ibushi`),
    rooftop cupola + weathervane, crimson board-and-batten siding (`red`/`maple`)
    with crisp white trim, open hayloft showing golden straw bales, and wide X-braced
    double barn doors centered at bottom row h-1 (dx=3..4, x=48..79).
    """
    cv = Canvas(128, 128)

    # ------------------------------------------------------------------
    # A. 2-Tone Opaque Ground Contact Shadow (y=119..127)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(63.5, 122.0, 59.5, 4.8)

    # ------------------------------------------------------------------
    # B. Gambrel Profile Helper Functions
    # ------------------------------------------------------------------
    def outer_roof_half(y: int) -> int:
        # Upper shallow slope y=16..36 (46 -> 54), lower steep mansard y=36..64 (54 -> 61)
        if y <= 36:
            return int(round(46 + (y - 16) * (8.0 / 20.0)))
        return int(round(54 + (y - 36) * (7.0 / 28.0)))

    def inner_gable_half(y: int) -> int:
        # Forward Dutch gable arch: peak y=24 -> knuckle y=39 (half=33) -> eaves y=64 (half=55)
        if y < 24:
            return 0
        if y <= 39:
            return int(round(1 + (y - 24) * (32.0 / 15.0)))
        return int(round(33 + (y - 39) * (22.0 / 25.0)))

    # ------------------------------------------------------------------
    # C. Crimson Vertical Board-and-Batten Siding + Fieldstone Plinth (y=25..123)
    # ------------------------------------------------------------------
    bx0, bx1 = 9, 118
    for y in range(25, 114):
        if y < 64:
            gh = inner_gable_half(y)
            lx = max(bx0, 63 - gh)
            rx = min(bx1, 64 + gh)
        else:
            lx, rx = bx0, bx1
        for x in range(lx, rx + 1):
            # Vertical board-and-batten every 4px:
            # mod 0 = raised batten highlight, mod 1 = batten right micro-shadow, mod 2..3 = wide plank
            mod = (x - 9) % 4
            n = _hnoise(x // 4, y // 6, 37)
            right_shade = -1 if x > 92 else 0
            top_sun = 1 if (y < 52 and x < 64 and n > 140) else 0
            if mod == 0:
                idx = max(2, min(5, 4 + right_shade + top_sun))
                col = C("red", idx)
            elif mod == 1:
                col = C("maple", 1 if x > 88 else 2)
            else:
                base = 3 if n < 175 else 2
                idx = max(1, min(4, base + right_shade + top_sun))
                col = C("red", idx) if idx >= 3 else C("maple", idx + 1)
            # Subtle woodgrain knot every ~29px
            if mod == 2 and _hnoise(x, y, 83) == 7:
                col = C("maple", 1)
            cv.p(x, y, col)

    # Crisp White Corner Pilaster Trim Boards (x=8..11 and x=116..119, y=64..113)
    for y in range(64, 114):
        cv.p(8, y, C("white", 0))
        cv.p(9, y, C("white", 6))
        cv.p(10, y, C("white", 5))
        cv.p(11, y, C("white", 2))
        cv.p(12, y, C("maple", 1))

        cv.p(115, y, C("maple", 1))
        cv.p(116, y, C("white", 2))
        cv.p(117, y, C("white", 5))
        cv.p(118, y, C("white", 4))
        cv.p(119, y, C("white", 0))

    # Coursed Fieldstone Foundation Plinth (x=7..120, y=114..123)
    cv.hline(7, 120, 114, C("stone", 0))
    cv.hline(8, 119, 115, C("stone", 5))
    for cy0, cy1, off in ((116, 119, 0), (120, 122, 4)):
        x = 8
        while x <= 119:
            sw = 7 + (_hnoise(x, cy0, 19) % 4)
            sx1 = min(119, x + sw - 1)
            bias = -1 if x > 92 else 0
            for sy in range(cy0, cy1 + 1):
                for sx in range(x, sx1 + 1):
                    if sy == cy1 or sx == sx1:
                        c = C("stone", max(1, 2 + bias))
                    elif sy == cy0:
                        c = C("stone", max(2, 5 + bias))
                    else:
                        c = C("stone", max(2, (4 if _hnoise(sx, sy, 29) < 150 else 3) + bias))
                    cv.p(sx, sy, c)
            x = sx1 + 1
    cv.vline(7, 114, 123, C("stone", 0))
    cv.vline(120, 114, 123, C("stone", 0))
    cv.hline(7, 120, 123, C("stone", 0))

    # ------------------------------------------------------------------
    # D. Two-Slope Dutch Gambrel Slate Roof (y=15..65, 40% height!)
    # ------------------------------------------------------------------
    for y in range(16, 65):
        oh = outer_roof_half(y)
        rx0 = 63 - oh
        rx1 = 64 + oh
        gh = inner_gable_half(y) if y >= 24 else -1

        course = (y - 16) // 3
        in_row = (y - 16) % 3
        stagger = (course % 2) * 3
        upper_slope = y <= 35

        for x in range(rx0, rx1 + 1):
            # Skip interior already occupied by the forward crimson gable + white bargeboard
            if gh >= 0 and (63 - gh + 3) <= x <= (64 + gh - 3):
                continue
            if x in (rx0, rx1):
                cv.p(x, y, C("kawara", 0))
                continue

            sx = x + stagger
            tile_id = sx // 6
            in_tile = sx % 6
            n = _hnoise(tile_id, course, 103)
            use_ibushi = (n % 4 == 0)
            ramp = "ibushi" if use_ibushi else "kawara"

            # Upper shallow slope catches bright sky light; lower mansard is steeper & richer
            base = 5 if upper_slope else 3
            if x < 54:
                base += 1
            elif x > 86:
                base -= 1
            if n > 210 and upper_slope:
                base += 1

            if y == 36:
                # Crisp gambrel knuckle break highlight line!
                col = C("kawara", 6 if x < 84 else 5)
            elif in_row == 0 or in_tile == 0:
                col = C(ramp, max(1, base - 2))
            elif in_row == 1:
                col = C(ramp, max(2, min(7, base + (1 if in_tile in (1, 2) else 0))))
            else:
                col = C(ramp, max(1, min(6, base - (1 if in_tile == 5 else 0))))
            cv.p(x, y, col)

    # Galvanized/Slate Ridge Roll across y=15..17 (x=17..110)
    cv.hline(17, 110, 15, C("kawara", 0))
    for x in range(18, 110):
        cv.p(x, 16, C("kawara", 7 if (x % 6) != 0 else 4))
        cv.p(x, 17, C("kawara", 5 if (x % 6) != 0 else 2))
    cv.p(17, 16, C("kawara", 0))
    cv.p(110, 16, C("kawara", 0))

    # Subtle moss tufts near lower gambrel eaves
    for mx, my in ((9, 58), (10, 59), (14, 52), (115, 57), (116, 58)):
        cv.p(mx, my, C("moss", 3))
        cv.p(mx + 1, my, C("moss", 2))

    # Crisp White Painted Dutch Gambrel Bargeboards + 2px Cast Shadow onto Red Siding
    for y in range(24, 65):
        gh = inner_gable_half(y)
        lx = 63 - gh
        rx = 64 + gh
        for dx_t, w_idx in ((0, 0), (1, 6), (2, 5), (3, 3)):
            cv.p(lx + dx_t, y, C("white", w_idx))
            cv.p(rx - dx_t, y, C("white", max(0, w_idx - (1 if w_idx >= 5 else 0))))
        # 2px overhanging gable rake shadow cast directly onto crimson siding
        for sy in range(y + 1, min(67, y + 3)):
            cv.darken(lx + 4, sy, steps=2, floor_idx=0)
            cv.darken(lx + 5, sy, steps=1, floor_idx=1)
            cv.darken(rx - 4, sy, steps=2, floor_idx=0)
            cv.darken(rx - 5, sy, steps=1, floor_idx=1)

    # Outer eaves white soffit return at y=64..65 (x=2..10 and x=117..125)
    cv.hline(2, 10, 64, C("white", 5))
    cv.hline(2, 10, 65, C("white", 1))
    cv.hline(117, 125, 64, C("white", 4))
    cv.hline(117, 125, 65, C("white", 1))
    cv.p(2, 64, C("white", 0))
    cv.p(125, 64, C("white", 0))

    # ------------------------------------------------------------------
    # E. Rooftop Cupola Ventilator + Golden Rooster Weathervane (x=53..74, y=1..20)
    # ------------------------------------------------------------------
    # Cupola shadow cast down-right onto upper slate roof
    cv.darken_rect(66, 17, 79, 21, steps=2, floor_idx=1)

    # Cupola louvered white base (x=56..71, y=12..16)
    cv.rect(56, 12, 71, 16, C("white", 0))
    cv.rect(57, 13, 70, 15, C("white", 5))
    for lx in (59, 60, 61, 66, 67, 68):
        cv.p(lx, 13, C("steel", 2))
        cv.p(lx, 15, C("steel", 2))
    cv.vline(63, 13, 15, C("white", 6))
    cv.vline(64, 13, 15, C("white", 3))

    # Flared pyramid slate cupola roof (y=8..12, x=53..74)
    for step in range(5):
        y = 8 + step
        cx0 = 58 - step
        cx1 = 69 + step
        cv.p(cx0, y, C("kawara", 0))
        cv.p(cx1, y, C("kawara", 0))
        for x in range(cx0 + 1, cx1):
            cv.p(x, y, C("kawara", 6 if x < 64 else 4))
    cv.hline(53, 74, 12, C("kawara", 1))

    # Wrought-iron weathervane mast & golden rooster/arrow (y=1..7)
    cv.vline(63, 2, 7, C("steel", 1))
    cv.hline(60, 66, 6, C("steel", 2))  # N-S crossbar
    # Golden weathervane arrow + rooster silhouette
    cv.hline(59, 67, 4, C("yellow", 4))
    cv.p(58, 4, C("yellow", 5))  # arrow tip pointing left
    cv.p(59, 3, C("yellow", 5))
    cv.p(63, 2, C("yellow", 5))  # rooster body
    cv.p(64, 2, C("yellow", 4))
    cv.p(62, 1, C("red", 4))     # red comb!
    cv.p(65, 2, C("yellow", 3))  # tail feather
    cv.p(66, 1, C("yellow", 5))
    cv.p(66, 3, C("yellow", 4))

    # ------------------------------------------------------------------
    # F. Hayloft Hoist Beam + Open Upper Hayloft with Golden Straw Bales (y=29..70)
    # ------------------------------------------------------------------
    # Projecting timber hoist beam + iron pulley block under gable peak (x=61..66, y=28..39)
    cv.rect(61, 28, 66, 32, C("wood", 0))
    cv.rect(62, 29, 65, 31, C("wood", 4))
    cv.p(62, 29, C("wood", 5))
    cv.vline(63, 33, 36, C("steel", 2))
    cv.rect(62, 35, 65, 37, C("steel", 1))
    cv.p(63, 36, C("steel", 5))
    cv.vline(64, 38, 42, C("straw", 4))  # hoist rope

    # Open Hayloft Frame (x=47..80, y=42..69)
    cv.darken_rect(48, 70, 81, 71, steps=2, floor_idx=0)
    cv.rect(47, 42, 80, 69, C("white", 0))
    cv.rect(48, 43, 79, 68, C("white", 6))
    cv.rect(50, 45, 77, 66, C("darkwood", 0))
    # Deep loft rafters visible at top of dark opening
    for rx in range(52, 76, 5):
        cv.vline(rx, 45, 49, C("darkwood", 2))
    cv.hline(50, 77, 49, C("darkwood", 1))

    # 3 Stacked 3/4 Golden Straw Bales inside the open loft!
    def draw_hay_bale(hx0: int, hy0: int, hw: int, hh: int) -> None:
        hx1, hy1 = hx0 + hw - 1, hy0 + hh - 1
        cv.rect(hx0, hy0, hx1, hy1, C("straw", 0))
        # 3/4 top face (2px)
        cv.hline(hx0 + 1, hx1 - 1, hy0 + 1, C("straw", 5))
        cv.hline(hx0 + 1, hx1 - 1, hy0 + 2, C("straw", 4))
        # Front textured straw face
        for sy in range(hy0 + 3, hy1):
            for sx in range(hx0 + 1, hx1):
                n = _hnoise(sx, sy, 47)
                idx = 4 if (sx < hx0 + hw - 3 and n < 150) else (3 if sx < hx1 - 2 else 2)
                cv.p(sx, sy, C("straw", idx))
        # Twin baling twine bands
        for tx in (hx0 + 3, hx1 - 3):
            cv.vline(tx, hy0 + 1, hy1 - 1, C("wood", 3))

    draw_hay_bale(51, 57, 13, 10)
    draw_hay_bale(64, 57, 13, 10)
    draw_hay_bale(57, 49, 13, 9)
    # Loose golden straw wisps spilling cheerfully over the white loft sill!
    for sx, sy in ((54, 67), (55, 68), (58, 67), (66, 67), (67, 68), (68, 69), (71, 67)):
        cv.p(sx, sy, C("straw", 5 if sy == 67 else 4))

    # Open Hinged Hayloft Doors flanking the opening (x=36..46 and x=81..91, y=43..68)
    for side, (dx0, dx1) in enumerate(((36, 46), (81, 91))):
        cv.darken_rect(dx0 + 1, 69, dx1 + 1, 70, steps=2, floor_idx=0)
        cv.rect(dx0, 43, dx1, 68, C("white", 0))
        cv.rect(dx0 + 1, 44, dx1 - 1, 67, C("white", 5 if side == 0 else 4))
        cv.rect(dx0 + 2, 46, dx1 - 2, 65, C("red", 3 if side == 0 else 2))
        # Mini white X-buck on each loft shutter
        for step in range(9):
            cv.p(dx0 + 2 + (step * 6) // 8, 47 + step * 2, C("white", 5))
            cv.p(dx1 - 2 - (step * 6) // 8, 47 + step * 2, C("white", 5))
        # Iron strap hinges
        for hy in (47, 64):
            hx = dx1 if side == 0 else dx0
            cv.hline(hx - 1, hx + 1, hy, C("steel", 1))

    # ------------------------------------------------------------------
    # G. Side 6-Pane Stable Windows (x=17..32 and x=95..110, y=77..98)
    # ------------------------------------------------------------------
    draw_lit_paned_window(
        cv, 17, 77, 32, 97,
        frame_ramp="white", curtain_ramp="straw",
        has_shutters=False, seed=31,
    )
    draw_lit_paned_window(
        cv, 95, 77, 110, 97,
        frame_ramp="white", curtain_ramp="straw",
        has_shutters=False, seed=32,
    )

    # ------------------------------------------------------------------
    # H. Wide X-Braced Double Barn Doors Centered at Bottom (dx=3..4, x=41..86, y=74..124)
    # ------------------------------------------------------------------
    # Heavy wrought-iron sliding barn door track rail (x=36..91, y=72..74)
    cv.rect(36, 72, 91, 74, C("steel", 0))
    cv.hline(37, 90, 73, C("steel", 4))
    cv.darken_rect(37, 75, 91, 75, steps=2, floor_idx=0)
    # 4 steel roller trolley hangers
    for hx in (45, 58, 69, 82):
        cv.rect(hx - 1, 70, hx + 1, 75, C("steel", 1))
        cv.p(hx, 71, C("steel", 5))
        cv.p(hx, 74, C("steel", 3))

    # Gooseneck brass barn lamp above center seam (x=62..65, y=69..73)
    cv.hline(62, 65, 70, C("steel", 1))
    cv.hline(63, 64, 71, C("yellow", 5))
    cv.p(63, 72, C("orange", 4))

    # Outer white barn doorway portal frame (x=41..86, y=75..122)
    cv.rect(41, 75, 86, 122, C("white", 0))
    cv.rect(42, 76, 85, 121, C("white", 6))

    # Left Leaf (x=43..63) & Right Leaf (x=64..84), extending into bottom row h-1!
    for leaf, (lx0, lx1) in enumerate(((43, 63), (64, 84))):
        w_hi = C("white", 6 if leaf == 0 else 5)
        w_mid = C("white", 4 if leaf == 0 else 3)
        # Outer white stiles & rails of leaf
        cv.rect(lx0, 76, lx1, 121, C("white", 1))
        cv.rect(lx0 + 1, 77, lx1 - 1, 120, w_hi)
        # Upper & lower recessed crimson vertical tongue-and-groove panels
        for py0, py1 in ((80, 97), (101, 117)):
            for py in range(py0, py1 + 1):
                for px in range(lx0 + 3, lx1 - 2):
                    plank = (px - lx0) % 3
                    if plank == 0:
                        cv.p(px, py, C("maple", 1))
                    else:
                        cv.p(px, py, C("red", 3 if (leaf == 0 and plank == 1) else 2))
            # Crisp 3px-thick White Diagonal X-Braces across each panel!
            pw = (lx1 - 3) - (lx0 + 3)
            ph = py1 - py0
            for sy in range(ph + 1):
                diag_a = lx0 + 3 + round(sy * pw / ph)
                diag_b = lx1 - 3 - round(sy * pw / ph)
                y = py0 + sy
                for dx_b in (-1, 0, 1):
                    for bx in (diag_a + dx_b, diag_b + dx_b):
                        if lx0 + 3 <= bx <= lx1 - 3:
                            cv.p(bx, y, w_hi if dx_b <= 0 else w_mid)
                # 1px shadow under X-brace
                for bx in (diag_a + 2, diag_b + 2):
                    if lx0 + 3 <= bx <= lx1 - 3 and y + 1 <= py1:
                        cv.darken(bx, y + 1, steps=1, floor_idx=1)

        # Horizontal white lock rail (y=98..100)
        cv.hline(lx0 + 1, lx1 - 1, 98, w_hi)
        cv.hline(lx0 + 1, lx1 - 1, 99, w_hi)
        cv.hline(lx0 + 1, lx1 - 1, 100, w_mid)

    # Central door seam & heavy iron sliding handles (x=63..64)
    cv.vline(63, 76, 121, C("maple", 0))
    cv.vline(64, 76, 121, C("white", 2))
    cv.rect(60, 96, 61, 102, C("steel", 1))
    cv.p(60, 97, C("steel", 4))
    cv.rect(66, 96, 67, 102, C("steel", 1))
    cv.p(66, 97, C("steel", 4))

    # Dressed stone threshold ramp centered at bottom row h-1 (x=40..87, y=122..126)
    cv.rect(40, 122, 87, 126, C("stone", 0))
    cv.hline(41, 86, 123, C("stone", 6))
    cv.hline(41, 86, 124, C("stone", 4))
    cv.hline(41, 86, 125, C("stone", 3))
    for jx in range(48, 84, 10):
        cv.vline(jx, 123, 125, C("stone", 2))

    # ------------------------------------------------------------------
    # I. Farmyard Props: Hay Bales + Pitchfork (Left) & Steel Milk Cans + Barrel (Right)
    # ------------------------------------------------------------------
    # Left hay bales (x=10..35, y=111..125)
    draw_hay_bale(10, 113, 15, 11)
    draw_hay_bale(21, 116, 14, 9)
    # Leaning wooden pitchfork (x=35..38, y=98..124)
    cv.vline(36, 103, 123, C("wood", 4))
    cv.vline(37, 103, 123, C("wood", 1))
    cv.hline(34, 38, 103, C("steel", 2))
    for tx in (34, 36, 38):
        cv.vline(tx, 98, 102, C("steel", 5 if tx == 34 else 4))

    # Two tall galvanized steel dairy milk cans on right (x=92..108, y=108..125)
    for mx in (92, 101):
        # Lid & neck
        cv.rect(mx + 1, 108, mx + 5, 110, C("steel", 0))
        cv.hline(mx + 2, mx + 4, 109, C("coolwhite", 5))
        cv.hline(mx + 1, mx + 5, 111, C("steel", 2))
        # Cylindrical milk can body
        cv.rect(mx, 112, mx + 6, 124, C("steel", 0))
        for my in range(113, 124):
            cv.p(mx + 1, my, C("steel", 4))
            cv.p(mx + 2, my, C("coolwhite", 5))
            cv.p(mx + 3, my, C("steel", 5))
            cv.p(mx + 4, my, C("steel", 3))
            cv.p(mx + 5, my, C("steel", 2))
        cv.hline(mx + 1, mx + 5, 116, C("steel", 2))
        # Side handles
        cv.p(mx - 1, 113, C("steel", 3))
        cv.p(mx + 7, 113, C("steel", 2))

    # Rustic oak barrel at far right corner (x=109..118, y=112..124)
    cv.rect(110, 112, 117, 124, C("wood", 0))
    cv.hline(111, 116, 113, C("cedar", 5))
    for by in range(114, 124):
        for bx in range(111, 117):
            if by in (115, 121):
                cv.p(bx, by, C("steel", 3 if bx < 114 else 1))
            else:
                cv.p(bx, by, C("wood", 4 if bx in (111, 112) else (3 if bx < 115 else 2)))

    return cv


# ==============================================================================
# 3. fm-bld-stone-grain-silo.png (3x8 = 48x128px)
# ==============================================================================
def build_stone_grain_silo() -> Canvas:
    """Cylindrical 3x8 fieldstone & riveted steel-hoop grain silo with true
    horizontal left-lit -> right-shadowed 3D cylindrical shading, elliptically
    curved stone courses & tension hoops, domed standing-seam galvanized metal
    cap, grain chute pipe, iron safety ladder, and arched wooden hatch door
    centered at bottom row h-1 (dx=1, x=16..31).
    """
    cv = Canvas(48, 128)

    # ------------------------------------------------------------------
    # A. 2-Tone Elliptical Ground Contact Shadow (y=120..127)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(24.0, 122.5, 21.5, 4.5)

    # Cylinder horizontal span: x=5..39 (center cx=22.0, radius=17.0),
    # leaving x=40..45 on right for external galvanized grain blower/chute pipe!
    cx_cyl = 22.0
    r_cyl = 17.0
    xl_cyl, xr_cyl = 5, 39

    def cyl_drop(x: float) -> int:
        """3/4 elliptical downward curve (+3px at front center relative to rims)."""
        u = max(-1.0, min(1.0, (x - cx_cyl) / r_cyl))
        return int(round(3.2 * math.sqrt(max(0.0, 1.0 - u * u))))

    def cyl_stone_shade(x: int) -> int:
        """True cylindrical Lambertian tone index (1..6) for left-top sunlight."""
        u = (x - xl_cyl) / float(xr_cyl - xl_cyl)  # 0.0 left .. 1.0 right
        if u < 0.08:
            return 3  # subtle rim bounce light inside stone[0] contour
        if u < 0.34:
            return 6  # bright sunlit limestone highlight zone
        if u < 0.56:
            return 5  # warm sunlit mid-front
        if u < 0.74:
            return 4  # neutral midtone
        if u < 0.89:
            return 2  # cylindrical core shadow
        return 1      # deep right terminator

    # ------------------------------------------------------------------
    # B. Cylindrical Fieldstone Tower Body (y=37..122)
    # ------------------------------------------------------------------
    for x in range(xl_cyl, xr_cyl + 1):
        drop = cyl_drop(x)
        top_y = 37 + drop
        bot_y = 119 + drop
        if x in (xl_cyl, xr_cyl):
            cv.vline(x, top_y, bot_y, C("stone", 0))
            continue

        base_tone = cyl_stone_shade(x)
        for y in range(top_y, bot_y + 1):
            # Curved mortar course coordinate!
            cy_rel = y - drop - 38
            course = cy_rel // 5
            in_course = cy_rel % 5
            stag = (course % 2) * 4 + ((course // 2) % 2) * 2
            joint_w = 7 if 11 <= x <= 32 else 5  # foreshortened stone width near cylinder rims!
            in_block = (x + stag) % joint_w

            n = _hnoise(x // max(1, joint_w), course, 67)
            alt_ramp = (
                "cream" if (n % 5 == 0 and base_tone >= 4)
                else ("flagstone" if n % 4 == 0 else "stone")
            )
            max_i = len(R[alt_ramp]) - 1

            if in_course == 4 or in_block == 0:
                # Mortar joint shaded along cylinder normal
                m_idx = max(1, min(4, base_tone - 2))
                col = C("stone", m_idx)
            elif in_course == 0:
                # Top-lit bevel of each curved stone block
                b_idx = min(max_i, base_tone + (1 if base_tone < 6 else 0))
                col = C(alt_ramp, max(2, b_idx))
            else:
                jitter = -1 if (_hnoise(x, y, 109) > 205 and base_tone > 2) else 0
                col = C(alt_ramp, max(1, min(max_i, base_tone + jitter)))
            cv.p(x, y, col)

    # Flared Curved Dressed Stone Base Plinth (y=115+drop .. 121+drop, x=4..40)
    for x in range(4, 41):
        drop = cyl_drop(x)
        py0 = 115 + drop
        py1 = 121 + drop
        if x in (4, 40):
            cv.vline(x, py0, py1, C("stone", 0))
            continue
        st = cyl_stone_shade(max(xl_cyl + 1, min(xr_cyl - 1, x)))
        cv.p(x, py0, C("stone", 0))
        cv.p(x, py0 + 1, C("stone", min(6, st + 1)))
        for py in range(py0 + 2, py1):
            if (x + 2) % 7 == 0:
                cv.p(x, py, C("stone", max(1, st - 2)))
            else:
                cv.p(x, py, C("stone", max(1, st)))
        cv.p(x, py1, C("stone", 0))

    # 2px Curved Eaves Shadow Band cast onto top of stone cylinder!
    for x in range(xl_cyl + 1, xr_cyl):
        ey = 38 + cyl_drop(x)
        cv.darken(x, ey, steps=2, floor_idx=1)
        cv.darken(x, ey + 1, steps=2, floor_idx=1)
        cv.darken(x, ey + 2, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # C. 4 Elliptically Curved Riveted Steel Tension Hoops (y=51, 69, 87, 103)
    # ------------------------------------------------------------------
    for hoop_y in (50, 68, 86, 102):
        for x in range(xl_cyl, xr_cyl + 1):
            hy = hoop_y + cyl_drop(x)
            if x in (xl_cyl, xr_cyl):
                cv.p(x, hy, C("steel", 0))
                cv.p(x, hy + 1, C("steel", 0))
                continue
            u = (x - xl_cyl) / float(xr_cyl - xl_cyl)
            s_top = 6 if u < 0.34 else (5 if u < 0.58 else (3 if u < 0.82 else 1))
            s_bot = max(1, s_top - 2)
            cv.p(x, hy, C("steel", s_top))
            cv.p(x, hy + 1, C("steel", s_bot))
            # Rivet heads spaced along hoop
            if (x - xl_cyl) % 5 == 2 and xl_cyl + 1 < x < xr_cyl - 1:
                cv.p(x, hy, C("coolwhite", 5) if u < 0.45 else C("steel", min(6, s_top + 1)))
            # 1px cast shadow under steel hoop
            cv.darken(x, hy + 2, steps=1, floor_idx=1)

        # Turnbuckle tension lug box on right-front (x=28..32)
        ly = hoop_y + cyl_drop(30)
        cv.rect(28, ly - 1, 32, ly + 2, C("steel", 0))
        cv.hline(29, 31, ly, C("steel", 4))
        cv.hline(29, 31, ly + 1, C("steel", 2))

    # ------------------------------------------------------------------
    # D. Recessed Upper Grain-Sight Window (x=20..27, y=56..66)
    # ------------------------------------------------------------------
    cv.rect(19, 56, 28, 66, C("stone", 1))
    cv.hline(20, 27, 56, C("stone", 5))
    cv.rect(20, 57, 27, 65, C("wood", 0))
    cv.rect(21, 58, 26, 64, C("wood", 3))
    # Warm lantern + golden grain level visible behind paned glass
    for wy in range(59, 64):
        for wx in range(22, 26):
            if wy <= 60:
                cv.p(wx, wy, C("yellow", 5 if wx <= 23 else 4))
            else:
                cv.p(wx, wy, C("straw", 5 if wy == 61 else 4))
    cv.vline(24, 58, 64, C("wood", 2))
    cv.hline(19, 28, 66, C("stone", 5))
    cv.darken_rect(20, 67, 28, 67, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # E. External Galvanized Grain Blower / Chute Pipe (x=39..45, y=18..119)
    # ------------------------------------------------------------------
    # Curved gooseneck entering upper metal dome (y=18..28, x=35..43)
    for step in range(8):
        gx = 35 + step
        gy = 19 + (step * step) // 7
        cv.rect(gx, gy, gx + 2, gy + 2, C("steel", 0))
        cv.p(gx + 1, gy + 1, C("steel", 5 if step < 4 else 4))
    # Vertical galvanized chute pipe shaft (x=40..44, y=26..116)
    for y in range(26, 117):
        cv.p(40, y, C("steel", 0))
        cv.p(41, y, C("steel", 5))
        cv.p(42, y, C("coolwhite", 4) if y % 14 != 0 else C("steel", 2))
        cv.p(43, y, C("steel", 3))
        cv.p(44, y, C("steel", 0))
        # Pipe support brackets anchored to stone cylinder
        if y in (44, 64, 84, 104):
            cv.hline(38, 44, y, C("steel", 1))
            cv.hline(39, 43, y - 1, C("steel", 4))
    # Flared grain discharge hood at bottom of chute (x=39..45, y=115..119)
    cv.rect(39, 115, 45, 119, C("steel", 0))
    cv.rect(40, 116, 44, 118, C("steel", 4))
    cv.vline(41, 116, 118, C("coolwhite", 4))

    # ------------------------------------------------------------------
    # F. Domed Standing-Seam Galvanized Metal Cap (y=2..41, 32% height!)
    # ------------------------------------------------------------------
    dome_apex_y = 8
    dome_rim_y = 37
    for y in range(dome_apex_y, dome_rim_y + 5):
        # Smooth domed/ogive curve (wider bulge in middle than a flat triangle!)
        t = min(1.0, max(0.0, (y - dome_apex_y) / float(dome_rim_y - dome_apex_y)))
        half_w = int(round(3.0 + 17.5 * (t ** 0.78)))
        lx = int(round(cx_cyl)) - half_w
        rx = int(round(cx_cyl)) + half_w

        for x in range(lx, rx + 1):
            # Elliptical bottom rim cut: rim sits at y = dome_rim_y + cyl_drop(x)
            local_rim = dome_rim_y + int(round(3.2 * math.sqrt(max(0.0, 1.0 - ((x - cx_cyl) / max(1.0, half_w)) ** 2))))
            if y > local_rim:
                continue

            if x in (lx, rx) or y == local_rim:
                cv.p(x, y, C("steel", 0))
                continue
            if y == local_rim - 1:
                # Riveted galvanized eaves lip!
                u_r = (x - lx) / max(1.0, float(rx - lx))
                cv.p(x, y, C("coolwhite", 5) if u_r < 0.42 else C("steel", 4 if u_r < 0.75 else 2))
                continue

            u = (x - lx) / max(1.0, float(rx - lx))  # 0.0 left .. 1.0 right
            # Radial standing-seam ribs fanning from apex
            ang_slot = int(round((u - 0.5) * 10.0 * (0.4 + 0.6 * t)))
            on_rib = (abs((u - 0.5) * 10.0 * (0.4 + 0.6 * t) - ang_slot) < 0.11) and y > dome_apex_y + 3

            if u < 0.12:
                col = C("steel", 4)
            elif u < 0.28:
                col = C("coolwhite", 5) if not on_rib else C("steel", 5)
            elif u < 0.44:
                col = C("coolwhite", 4) if (x + y) % 2 == 0 else C("steel", 6)
                if on_rib:
                    col = C("steel", 4)
            elif u < 0.64:
                col = C("steel", 5 if not on_rib else 3)
            elif u < 0.82:
                col = C("steel", 3 if not on_rib else 2)
            else:
                col = C("steel", 2 if not on_rib else 1)
            cv.p(x, y, col)

    # Small Gabled Roof Inspection Hatch on Dome (x=25..33, y=21..31)
    cv.darken_rect(33, 24, 35, 32, steps=1, floor_idx=1)
    for step in range(5):
        cv.hline(29 - step, 29 + step, 21 + step, C("steel", 0))
        if step >= 1:
            cv.hline(29 - step + 1, 29 + step - 1, 21 + step, C("coolwhite", 4 if step < 3 else 3))
    cv.rect(25, 25, 33, 31, C("steel", 0))
    cv.rect(26, 26, 32, 30, C("wood", 3))
    cv.hline(26, 32, 26, C("wood", 5))
    cv.hline(26, 32, 28, C("wood", 1))
    cv.p(31, 29, C("yellow", 4))

    # Top Ventilator Cupola Cap & Lightning Finial (x=18..26, y=2..9)
    cv.vline(22, 2, 5, C("steel", 1))
    cv.p(22, 2, C("coolwhite", 5))
    cv.hline(19, 25, 5, C("steel", 0))
    cv.hline(18, 26, 6, C("steel", 0))
    cv.hline(19, 25, 6, C("coolwhite", 5))
    cv.rect(19, 7, 25, 9, C("steel", 0))
    cv.p(20, 8, C("coolwhite", 4))
    cv.p(21, 8, C("steel", 5))
    cv.p(22, 8, C("steel", 4))
    cv.p(23, 8, C("steel", 3))
    cv.p(24, 8, C("steel", 2))

    # ------------------------------------------------------------------
    # G. Iron Safety Rung Ladder on Sunlit Left-Front Face (x=9..14, y=38..113)
    # ------------------------------------------------------------------
    # Standoff cast shadow onto bright stones (+1px right, +1px down)
    for ly in range(39, 113):
        cv.darken(11, ly, steps=2, floor_idx=1)
        cv.darken(15, ly, steps=2, floor_idx=1)
    # Vertical side rails
    for y in range(38, 113):
        cv.p(9, y, C("steel", 1))
        cv.p(10, y, C("steel", 5 if y % 6 != 0 else 3))
        cv.p(14, y, C("steel", 4 if y % 6 != 0 else 2))
    # Horizontal iron rungs every 5px with 1px stone shadow below each rung
    for ry in range(41, 112, 5):
        cv.hline(10, 14, ry, C("steel", 5))
        cv.hline(10, 14, ry + 1, C("steel", 1))
        for rx in range(11, 14):
            cv.darken(rx, ry + 2, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # H. Arched Wooden Hatch Door Centered at Bottom Row h-1 (dx=1, x=15..31, y=99..125)
    # ------------------------------------------------------------------
    # Dressed stone voussoir arch surround centered at x=23 (dx=1 = 16..31!)
    arch_cx = 23.5
    for y in range(99, 123):
        for x in range(14, 34):
            if y < 107:
                d = math.hypot((x - arch_cx) * 1.0, (y - 107) * 1.15)
                if d > 9.6:
                    continue
                if d >= 6.8:
                    # Stone arch voussoirs
                    ang = math.atan2(y - 107, x - arch_cx)
                    joint = int(round((ang + math.pi) * 4.5))
                    if d >= 8.7 or abs((ang + math.pi) * 4.5 - joint) < 0.14:
                        cv.p(x, y, C("stone", 1))
                    else:
                        cv.p(x, y, C("stone", 6 if x < 24 else 4))
                else:
                    # Arched oak door interior!
                    cv.p(x, y, C("wood", 0 if d >= 5.9 else 4))
            else:
                if x in (14, 33):
                    cv.p(x, y, C("stone", 1))
                elif x in (15, 16):
                    cv.p(x, y, C("stone", 5 if (y % 4) != 0 else 3))
                elif x in (31, 32):
                    cv.p(x, y, C("stone", 4 if (y % 4) != 0 else 2))

    # Oak hatch door vertical planks (x=17..30, y=103..122, centered on dx=1!)
    for y in range(103, 123):
        for x in range(17, 31):
            if y < 107 and math.hypot(x - arch_cx, (y - 107) * 1.15) > 6.2:
                continue
            if x in (17, 30) or y == 122:
                cv.p(x, y, C("wood", 0))
            elif (x - 17) % 3 == 0:
                cv.p(x, y, C("wood", 2))
            else:
                tone = 5 if x < 23 else (4 if x < 27 else 3)
                cv.p(x, y, C("wood", tone) if (x + y) % 5 != 0 else C("cedar", tone))

    # Wrought-iron strap hinges & heavy brass ring handle on hatch door
    for hy in (109, 118):
        cv.hline(18, 25, hy, C("steel", 1))
        cv.hline(18, 24, hy - 1, C("steel", 4))
        cv.p(25, hy, C("steel", 5))
    cv.rect(27, 113, 28, 115, C("yellow", 5))
    cv.p(28, 115, C("yellow", 3))

    # Stone threshold step centered at dx=1, bottom row h-1 (x=14..33, y=123..126)
    cv.rect(14, 123, 33, 126, C("stone", 0))
    cv.hline(15, 32, 124, C("stone", 6))
    cv.hline(15, 32, 125, C("stone", 4))
    cv.vline(23, 124, 125, C("stone", 2))

    # Plump tied burlap grain sack leaning at left base (x=5..13, y=114..125)
    cv.hline(7, 11, 114, C("straw", 4))  # tied sack ears
    cv.hline(8, 10, 115, C("red", 3))    # red twine tie!
    for sy in range(116, 126):
        for sx in range(6, 14):
            # Rounded plump sack corners (skip 4 sharp corner pixels)
            if sy in (116, 125) and sx in (6, 13):
                continue
            if sy in (116, 125) or sx in (6, 13) or (sy in (117, 124) and sx in (6, 13)):
                cv.p(sx, sy, C("straw", 0))
            else:
                s_idx = 5 if (sx <= 9 and sy <= 120) else (4 if sx <= 10 else 3)
                cv.p(sx, sy, C("straw", s_idx) if (sx + sy) % 3 != 0 else C("cream", s_idx))

    return cv


# ==============================================================================
# 4. fm-bld-dutch-windmill.png (6x9 = 96x144px)
# ==============================================================================
def build_dutch_windmill() -> Canvas:
    """Octagonal 6x9 tapered stone-and-shingle Dutch smock mill with rotatable
    ogee cap roof (`darkwood`/`rooftile`), wooden reefing balcony (`stelling`),
    four grand diagonal wooden lattice + taut cream canvas sails (`wood`/`cream`/`kinari`)
    spanning cleanly across the upper half with zero edge clipping, flour sacks,
    carved millstone, and arched double doors centered at bottom row h-1 (dx=2..3).
    """
    cv = Canvas(96, 144)

    # ------------------------------------------------------------------
    # A. 2-Tone Opaque Ground Contact Shadow (y=135..143)
    # ------------------------------------------------------------------
    cv.ground_shadow_ellipse(47.5, 138.5, 41.0, 4.5)

    # ------------------------------------------------------------------
    # B. Lower Octagonal Tapered Fieldstone Mill Base (y=97..138)
    # ------------------------------------------------------------------
    # 3 octagonal facets: left sunlit, center front mid-lit, right shadowed
    for y in range(97, 139):
        t = (y - 97) / 41.0
        half_w = int(round(27.0 + t * 3.5))  # x=20..75 -> x=17..78
        lx = 47 - half_w
        rx = 48 + half_w
        # Octagonal facet boundaries (cant corners)
        c1 = lx + int(round((rx - lx) * 0.27))
        c2 = rx - int(round((rx - lx) * 0.27))

        course = (y - 97) // 5
        in_c = (y - 97) % 5
        stag = (course % 2) * 4

        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == 138:
                cv.p(x, y, C("stone", 0))
                continue
            # Facet lighting level: left=5..6, center=4..5, right=2..3
            if x < c1:
                facet_tone = 5
            elif x <= c2:
                facet_tone = 4
            else:
                facet_tone = 2

            # Crisp octagonal corner quoins along c1 & c2
            if x in (c1, c2):
                cv.p(x, y, C("stone", min(6, facet_tone + 1) if in_c != 4 else 2))
                continue

            joint_span = 6 if (x < c1 or x > c2) else 8
            in_b = (x + stag) % joint_span
            n = _hnoise(x // joint_span, course, 131)
            ramp = "cream" if (n % 5 == 0 and facet_tone >= 4) else (
                "flagstone" if n % 4 == 0 else "stone"
            )
            max_i = len(R[ramp]) - 1

            if in_c == 4 or in_b == 0:
                cv.p(x, y, C("stone", max(1, facet_tone - 2)))
            elif in_c == 0:
                cv.p(x, y, C(ramp, min(max_i, facet_tone + 1)))
            else:
                jit = -1 if (_hnoise(x, y, 149) > 205 and facet_tone > 2) else 0
                cv.p(x, y, C(ramp, max(1, min(max_i, facet_tone + jit))))

    # 2px Stage Overhang Shadow across top of stone base (y=97..99)
    cv.darken_rect(20, 97, 75, 98, steps=2, floor_idx=1)
    cv.darken_rect(19, 99, 76, 99, steps=1, floor_idx=1)

    # ------------------------------------------------------------------
    # C. Upper Octagonal Tapered Shingled Smock Body (y=42..92)
    # ------------------------------------------------------------------
    for y in range(42, 93):
        t = (y - 42) / 50.0
        half_w = int(round(17.5 + t * 8.5))  # x=30..65 at neck -> x=21..74 at stage!
        lx = 47 - half_w
        rx = 48 + half_w
        c1 = lx + int(round((rx - lx) * 0.28))
        c2 = rx - int(round((rx - lx) * 0.28))

        course = (y - 42) // 4
        in_r = (y - 42) % 4
        stag = (course % 2) * 3

        for x in range(lx, rx + 1):
            if x in (lx, rx):
                cv.p(x, y, C("wood", 0))
                continue
            # White/cream painted octagonal cant-post ribs!
            if x in (c1, c1 + 1):
                cv.p(x, y, C("cream", 6 if x == c1 else 4))
                continue
            if x in (c2 - 1, c2):
                cv.p(x, y, C("cream", 5 if x == c2 - 1 else 3))
                continue

            # 3-facet octagonal wooden weatherboard/shingle shading
            in_sh = (x + stag) % 5
            n = _hnoise((x + stag) // 5, course, 157)
            if x < c1:
                # Sunlit left facet (warm honey cedar/wood)
                ramp = "cedar" if n % 3 != 0 else "wood"
                idx = 2 if (in_r == 3 or in_sh == 0) else (6 if in_r == 0 else (5 if n < 170 else 4))
            elif x <= c2:
                # Front facet (rich oak midtone)
                ramp = "wood" if n % 3 != 0 else "cedar"
                idx = 2 if (in_r == 3 or in_sh == 0) else (5 if in_r == 0 else (4 if n < 165 else 3))
            else:
                # Shadowed right facet (deep aged oak)
                ramp = "darkwood" if n % 2 == 0 else "wood"
                idx = 1 if (in_r == 3 or in_sh == 0) else (4 if in_r == 0 else (3 if n < 160 else 2))
            cv.p(x, y, C(ramp, min(len(R[ramp]) - 1, idx)))

    # 2px Cap Eaves Shadow at neck of smock tower (y=43..45)
    cv.darken_rect(29, 43, 66, 44, steps=2, floor_idx=1)
    cv.darken_rect(29, 45, 66, 45, steps=1, floor_idx=1)

    # Two Warm-Lit Miller's Windows on Central Smock Facet
    draw_lit_paned_window(
        cv, 42, 52, 53, 63,
        frame_ramp="cream", curtain_ramp="orange",
        has_shutters=False, seed=41,
    )
    draw_lit_paned_window(
        cv, 41, 69, 54, 82,
        frame_ramp="cream", curtain_ramp="orange",
        has_shutters=False, seed=42,
    )

    # ------------------------------------------------------------------
    # D. Rotatable Dutch Ogee Cap Roof (`darkwood`/`rooftile`, y=17..43)
    # ------------------------------------------------------------------
    cap_top, cap_bot = 21, 41
    for y in range(cap_top, cap_bot + 1):
        t = (y - cap_top) / float(cap_bot - cap_top)
        # Classic curved Dutch dome cap silhouette
        half_w = int(round(5.0 + 14.5 * math.sin(t * math.pi * 0.52)))
        lx = 47 - half_w
        rx = 48 + half_w
        course = (y - cap_top) // 3
        in_r = (y - cap_top) % 3
        for x in range(lx, rx + 1):
            if x in (lx, rx) or y == cap_top:
                cv.p(x, y, C("darkwood", 0))
                continue
            u = (x - lx) / max(1.0, float(rx - lx))
            if in_r == 2:
                cv.p(x, y, C("darkwood", 1))
            elif u < 0.34:
                cv.p(x, y, C("rooftile", 4 if in_r == 0 else 3))
            elif u < 0.66:
                cv.p(x, y, C("darkwood", 5 if in_r == 0 else 4))
            else:
                cv.p(x, y, C("darkwood", 3 if in_r == 0 else 2))

    # Brass finial ornament atop cap (x=46..49, y=16..21)
    cv.vline(47, 16, 20, C("yellow", 4))
    cv.vline(48, 17, 20, C("yellow", 3))
    cv.hline(46, 49, 18, C("yellow", 5))
    cv.p(47, 16, C("yellow", 5))

    # Crisp Cream Wooden Curb Track Ring at Cap Base (x=27..68, y=41..43)
    cv.rect(27, 41, 68, 43, C("wood", 0))
    cv.hline(28, 67, 41, C("cream", 6))
    cv.hline(28, 67, 42, C("cream", 4))
    for dentil_x in range(30, 66, 4):
        cv.p(dentil_x, 42, C("wood", 3))

    # ------------------------------------------------------------------
    # E. Wooden Reefing Stage / Balcony (`stelling`, x=9..86, y=85..107)
    # ------------------------------------------------------------------
    # Diagonal heavy oak raking struts supporting balcony onto stone base!
    strut_specs = [(15, 22, True), (26, 31, True), (69, 64, False), (80, 73, False)]
    for sx_top, sx_bot, is_left in strut_specs:
        for i in range(11):
            sy = 96 + i
            sx = round(sx_top + (sx_bot - sx_top) * (i / 10.0))
            cv.p(sx - 1, sy, C("wood", 0))
            cv.p(sx, sy, C("wood", 4 if is_left else 2))
            cv.p(sx + 1, sy, C("darkwood", 1))

    # Balcony handrails & vertical balusters on left & right wings (y=85..92)
    for bx0, bx1, right_wing in ((10, 22, False), (73, 85, True)):
        cv.hline(bx0, bx1, 85, C("wood", 1))
        cv.hline(bx0, bx1, 86, C("cream", 6 if not right_wing else 5))
        for post_x in range(bx0 + 1, bx1, 4):
            cv.vline(post_x, 87, 92, C("cream", 5 if not right_wing else 4))
            cv.vline(post_x + 1, 87, 92, C("wood", 2))

    # Wrap-around horizontal stage deck beam (x=9..86, y=93..96)
    cv.rect(9, 93, 86, 96, C("wood", 0))
    for x in range(10, 86):
        hi = 6 if x < 58 else 4
        mid = 4 if x < 58 else 3
        cv.p(x, 94, C("cedar", hi) if (x % 5) != 0 else C("wood", 3))
        cv.p(x, 95, C("wood", mid) if (x % 5) != 0 else C("wood", 2))

    # ------------------------------------------------------------------
    # F. Four Grand Diagonal Wooden Lattice + Taut Cream Canvas Sails
    #    Centered at (47.5, 42.5), spanning x=7..88, y=4..81 (ZERO clipping!)
    # ------------------------------------------------------------------
    hub_x, hub_y = 47.5, 42.5
    sail_len = 38.0
    # 4 orthogonal diagonal unit vectors (45-degree classic X posture)
    s2 = math.sqrt(0.5)
    sail_dirs = [
        (-s2, -s2, True),   # Upper-Left blade (sunlit!)
        (s2, -s2, True),    # Upper-Right blade (sunlit!)
        (s2, s2, False),    # Lower-Right blade (warm mid-lit, over tower)
        (-s2, s2, False),   # Lower-Left blade (sunlit/mid, over tower)
    ]

    # Pass 1: Cast soft diagonal shadow from the lower two blades onto smock tower!
    for ux, uy, _ in sail_dirs[2:]:
        px_v, py_v = -uy, ux  # clockwise trailing perpendicular
        for y in range(44, 86):
            for x in range(18, 78):
                dx = (x - 2) - hub_x
                dy = (y - 3) - hub_y
                along = dx * ux + dy * uy
                across = dx * px_v + dy * py_v
                if 5.0 <= along <= sail_len and -1.8 <= across <= 7.8:
                    cv.darken(x, y, steps=2, floor_idx=1)

    # Pass 2: Render all 4 grand wooden lattice + taut cream canvas sails!
    for blade_i, (ux, uy, upper_lit) in enumerate(sail_dirs):
        px_v, py_v = -uy, ux  # consistent clockwise trailing sailcloth side!
        for y in range(2, 85):
            for x in range(3, 93):
                dx = x - hub_x
                dy = y - hub_y
                along = dx * ux + dy * uy
                across = dx * px_v + dy * py_v

                if along < 3.2 or along > sail_len + 0.6:
                    continue

                # 1) Main stout wooden whip spar: across in [-1.15 .. +1.15]
                if -1.15 <= across <= 1.15:
                    if abs(across) >= 0.72 or along >= sail_len - 0.3:
                        cv.p(x, y, C("wood", 0))
                    elif across < 0.0:
                        cv.p(x, y, C("wood", 5 if upper_lit else 4))
                    else:
                        cv.p(x, y, C("wood", 3 if upper_lit else 2))
                    continue

                # 2) Narrow leading wooden wind-board: across in [-2.6 .. -1.15], along >= 6.5
                if 6.5 <= along <= sail_len - 0.5 and -2.55 <= across < -1.15:
                    if across <= -2.0 or abs(along - 6.5) < 0.7 or along >= sail_len - 1.2:
                        cv.p(x, y, C("wood", 1))
                    else:
                        cv.p(x, y, C("cream", 5 if upper_lit else 4))
                    continue

                # 3) Trailing Wooden Lattice + Taut Cream/Kinari Canvas Sailcloth:
                #    across in [+1.15 .. +8.35], along in [6.5 .. sail_len - 0.5]
                if 6.5 <= along <= sail_len - 0.5 and 1.15 < across <= 8.35:
                    on_outer_rail = across >= 7.35
                    on_tip_bar = (along >= sail_len - 1.45) or (along <= 7.45)
                    rung_phase = (along - 7.0) % 5.2
                    on_rung = rung_phase < 0.95
                    on_mid_lath = 4.15 <= across <= 4.85

                    if across >= 7.85 or along >= sail_len - 0.85 or along <= 6.95:
                        # Clean wooden outer frame contour (wood[0], never ink[0]!)
                        cv.p(x, y, C("wood", 0))
                    elif on_outer_rail or on_tip_bar:
                        cv.p(x, y, C("wood", 4 if upper_lit else 3))
                    elif on_rung:
                        # Wooden lattice crossbar visible across taut cloth
                        cv.p(x, y, C("cedar", 4) if upper_lit else C("wood", 3))
                    elif on_mid_lath and rung_phase < 2.2:
                        cv.p(x, y, C("cream", 3))
                    else:
                        # Taut billowed cream & linen canvas cloth!
                        billow = 1 if (1.6 <= rung_phase <= 3.8 and across < 6.4) else 0
                        if upper_lit:
                            col = (
                                C("cream", min(6, 5 + billow))
                                if (x + y) % 4 != 0
                                else C("kinari", min(5, 4 + billow))
                            )
                        else:
                            col = (
                                C("cream", min(5, 4 + billow))
                                if (x + y) % 4 != 0
                                else C("kinari", min(4, 3 + billow))
                            )
                        # Soft crease shadow just behind each wooden crossbar
                        if 0.95 <= rung_phase < 1.65:
                            col = C("cream", 3 if upper_lit else 2)
                        cv.p(x, y, col)

    # Central Cast-Iron Windshaft Poll Hub & Brass Star (centered at 47.5, 42.5)
    for y in range(37, 49):
        for x in range(42, 54):
            d = math.hypot(x - hub_x, y - hub_y)
            if d <= 5.2:
                if d >= 4.1:
                    cv.p(x, y, C("steel", 0))
                elif d >= 2.6:
                    cv.p(x, y, C("steel", 5 if (x + y) < 90 else 3))
                elif d >= 1.3:
                    cv.p(x, y, C("yellow", 4))
                else:
                    cv.p(x, y, C("yellow", 5))

    # ------------------------------------------------------------------
    # G. Arched Double Mill Doors Centered at Bottom Row h-1 (dx=2..3, x=32..63, y=104..142)
    # ------------------------------------------------------------------
    arch_cx = 47.5
    for y in range(104, 138):
        for x in range(32, 64):
            if y < 114:
                d = math.hypot((x - arch_cx) * 0.95, (y - 114) * 1.15)
                if d > 14.8:
                    continue
                if d >= 11.2:
                    ang = math.atan2(y - 114, x - arch_cx)
                    v_slot = int(round((ang + math.pi) * 5.5))
                    if d >= 13.8 or abs((ang + math.pi) * 5.5 - v_slot) < 0.13:
                        cv.p(x, y, C("stone", 1))
                    else:
                        # Keystone at top center!
                        is_key = abs(x - arch_cx) <= 2.2 and y <= 106
                        cv.p(x, y, C("cream", 6) if is_key else C("stone", 6 if x < 48 else 4))
                else:
                    cv.p(x, y, C("wood", 0))
            else:
                if x in (32, 63):
                    cv.p(x, y, C("stone", 1))
                elif 33 <= x <= 35:
                    cv.p(x, y, C("stone", 5 if (y % 5) != 0 else 3))
                elif 60 <= x <= 62:
                    cv.p(x, y, C("stone", 4 if (y % 5) != 0 else 2))

    # Double Dutch Oak Mill Doors (x=36..59, y=106..137, centered at dx=2..3!)
    for y in range(106, 138):
        for x in range(36, 60):
            if y < 114 and math.hypot((x - arch_cx) * 0.95, (y - 114) * 1.15) > 10.6:
                continue
            if x in (36, 47, 48, 59) or y in (122, 137):
                cv.p(x, y, C("wood", 0 if x in (36, 47, 59) or y == 137 else 2))
            elif (x - 36) % 3 == 0:
                cv.p(x, y, C("wood", 2))
            else:
                leaf_hi = 5 if x < 47 else 4
                cv.p(x, y, C("wood", leaf_hi) if (x + y) % 4 != 0 else C("cedar", leaf_hi))

    # Warm glowing upper window panes in both mill door leaves + iron strap hinges
    for wx0 in (40, 52):
        cv.rect(wx0, 113, wx0 + 3, 117, C("wood", 1))
        cv.rect(wx0 + 1, 114, wx0 + 2, 116, C("yellow", 5))
        cv.p(wx0 + 2, 116, C("orange", 4))
    for hy in (119, 131):
        cv.hline(37, 43, hy, C("steel", 3))
        cv.hline(52, 58, hy, C("steel", 2))
    # Brass door ring handles
    cv.p(45, 125, C("yellow", 5))
    cv.p(50, 125, C("yellow", 5))

    # Wide 2-Step Stone Threshold Centered at dx=2..3, Bottom Row h-1 (x=31..64, y=138..142)
    cv.rect(32, 138, 63, 140, C("stone", 0))
    cv.hline(33, 62, 139, C("stone", 6))
    cv.rect(30, 140, 65, 142, C("stone", 0))
    cv.hline(31, 64, 141, C("stone", 5))
    for jx in (39, 48, 56):
        cv.p(jx, 139, C("stone", 3))
        cv.p(jx, 141, C("stone", 2))

    # ------------------------------------------------------------------
    # H. Foreground Mill Props: Plump Linen Flour Sacks (Left) & Carved Millstone (Right)
    # ------------------------------------------------------------------
    # Low wooden pallet at left base (x=9..30, y=138..140)
    cv.rect(9, 138, 30, 140, C("wood", 0))
    cv.hline(10, 29, 139, C("wood", 4))

    def draw_flour_sack(sx0: int, sy0: int, sw: int, sh: int) -> None:
        sx1, sy1 = sx0 + sw - 1, sy0 + sh - 1
        # Tied linen sack ears & red miller's twine
        mid_x = (sx0 + sx1) // 2
        cv.hline(mid_x - 2, mid_x + 2, sy0 - 2, C("cream", 5))
        cv.hline(mid_x - 1, mid_x + 1, sy0 - 1, C("red", 3))
        for sy in range(sy0, sy1 + 1):
            for sx in range(sx0, sx1 + 1):
                if sy in (sy0, sy1) and sx in (sx0, sx1):
                    continue
                if sy in (sy0, sy1) or sx in (sx0, sx1):
                    cv.p(sx, sy, C("cream", 0))
                else:
                    tone = 6 if (sx < mid_x and sy < sy0 + sh // 2) else (
                        5 if sx <= mid_x + 1 else 4
                    )
                    cv.p(sx, sy, C("cream", tone) if (sx + sy) % 4 != 0 else C("kinari", min(5, tone)))
        # Red miller's stencil stripe across sack belly
        cv.hline(sx0 + 2, sx1 - 2, sy0 + sh // 2, C("red", 3))

    draw_flour_sack(10, 130, 10, 9)
    draw_flour_sack(20, 131, 10, 8)
    draw_flour_sack(14, 123, 10, 8)

    # Carved Grooved Granite Millstone Leaning on Right Base (center 74.5, 131.5, r=8.0)
    mcx, mcy = 74.5, 131.5
    for y in range(122, 141):
        for x in range(65, 85):
            d = math.hypot(x - mcx, y - mcy)
            if d > 8.3:
                continue
            if d >= 7.2:
                cv.p(x, y, C("stone", 0))
            elif abs(x - mcx) <= 1.6 and abs(y - mcy) <= 1.6:
                # Square iron-lined millstone eye at center!
                cv.p(x, y, C("stone", 0 if abs(x - mcx) < 1.0 else 2))
            else:
                # Radial grinding furrows carved across granite face
                ang = math.atan2(y - mcy, x - mcx)
                furrow = int(round((ang + math.pi) * 3.8))
                on_furrow = abs((ang + math.pi) * 3.8 - furrow) < 0.16
                base_s = 6 if (x < mcx and y < mcy) else (5 if x < mcx + 2 else 3)
                cv.p(x, y, C("stone", max(2, base_s - (2 if on_furrow else 0))))

    return cv


# ==============================================================================
# CLI Entrypoint & Built-In Strict Palette/Alpha Verification
# ==============================================================================
BUILDERS = [
    ("fm-bld-farmhouse-cottage.png", build_farmhouse_cottage, (112, 112)),
    ("fm-bld-red-gambrel-barn.png", build_red_gambrel_barn, (128, 128)),
    ("fm-bld-stone-grain-silo.png", build_stone_grain_silo, (48, 128)),
    ("fm-bld-dutch-windmill.png", build_dutch_windmill, (96, 144)),
]


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument(
        "--out-dir",
        type=Path,
        default=DEFAULT_STAGE_DIR,
        help="Output directory for generated 1x PNGs",
    )
    args = ap.parse_args()

    out_dir: Path = args.out_dir.resolve()
    out_dir.mkdir(parents=True, exist_ok=True)
    allowed = load_palette(PALETTE_PATH)

    all_ok = True
    for filename, builder, expected_size in BUILDERS:
        cv = builder()
        assert (cv.w, cv.h) == expected_size, f"{filename}: {(cv.w, cv.h)} != {expected_size}"
        out_path = out_dir / filename
        cv.save(out_path)
        rep = verify_sprite(out_path, allowed, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({', '.join(rep.errors)})"
        print(
            f"[{status}] {filename:30s} {rep.width:3d}x{rep.height:<3d} "
            f"opaque={rep.opaque_pixels:5d} colors={rep.unique_colors:2d} "
            f"pv={rep.palette_violations} av={rep.alpha_violations} "
            f"black={rep.pure_black_pixels}"
        )
        if not rep.ok:
            all_ok = False

    return 0 if all_ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
