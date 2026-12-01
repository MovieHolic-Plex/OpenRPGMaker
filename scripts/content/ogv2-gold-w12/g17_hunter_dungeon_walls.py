#!/usr/bin/env python3
"""
G17 — Authentic object-gen-v2 Gold Standard Generator
Pack: hunter-gate (Wave 12 Gold Upgrade — Dungeon Structures & Seamless 4x3 Walls)

Produces ONLY these 6 sprites into the target output directory (default:
tiledata/hunter-gate/ogv2-w12/_stage_g17):
  1. hg-dng-iron-portcullis.png   (4x4 = 64x64px)
  2. hg-dng-blue-flame-brazier.png (2x3 = 32x48px)
  3. hg-dng-fallen-hunter-gear.png (3x2 = 48x32px)
  4. hg-dng-abyss-bridge-h.png    (5x3 = 80x48px)
  5. hg-in-wall-guild.png         (4x3 = 64x48px, 0 mod 64 horizontal seamless)
  6. hg-in-wall-dungeon.png       (4x3 = 64x48px, 0 mod 64 horizontal seamless)

Strict Guarantees:
  - Locked palette: harness/object-gen-v2/palettes/hunter-gate.json (pv == 0)
  - Strict binary alpha: 0 or 255 only (av == 0)
  - Zero pure-black (#000000) pixels; material-colored dark contours only
  - Authentic 3/4 top-down RPG perspective with top-left daylight + local arcane glow
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


# ---------------------------------------------------------------------------
# Palette & Deterministic Hash Utilities
# ---------------------------------------------------------------------------


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    r = int(s[0:2], 16)
    g = int(s[2:4], 16)
    b = int(s[4:6], 16)
    if (r, g, b) == (0, 0, 0):
        raise ValueError("Pure black #000000 is strictly forbidden!")
    return (r, g, b, 255)


class Palette:
    """Locked palette wrapper around hunter-gate.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: Set[Tuple[int, int, int]] = set()
        for ramp_name, hex_list in raw["ramps"].items():
            converted = [hex_to_rgba(h) for h in hex_list]
            self.ramps[ramp_name] = converted
            for r, g, b, _ in converted:
                self.allowed_rgb.add((r, g, b))

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


def h2d(x: int, y: int, seed: int = 0) -> int:
    """Deterministic integer pixel hash (0..65535) for controlled stone/wood micro-grain."""
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFF)


# ---------------------------------------------------------------------------
# Pixel Canvas Helper
# ---------------------------------------------------------------------------


class Canvas:
    def __init__(self, w: int, h: int, pal: Palette, bg: RGBA = TRANSPARENT) -> None:
        self.w = w
        self.h = h
        self.pal = pal
        self.buf: List[List[RGBA]] = [[bg for _ in range(w)] for _ in range(h)]

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h

    def set_px(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y][x] = col

    def wrap_px(self, x: int, y: int, col: RGBA) -> None:
        """Sets pixel wrapping x modulo self.w (for strict horizontal seamless walls/bridges)."""
        if 0 <= y < self.h:
            self.buf[y][x % self.w] = col

    def get_px(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.buf[y][x]
        return TRANSPARENT

    def wrap_get(self, x: int, y: int) -> RGBA:
        if 0 <= y < self.h:
            return self.buf[y][x % self.w]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, col: RGBA, wrap: bool = False) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            if wrap:
                self.wrap_px(x, y, col)
            else:
                self.set_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA, wrap: bool = False) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            if wrap:
                self.wrap_px(x, y, col)
            else:
                self.set_px(x, y, col)

    def fill_rect(
        self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap: bool = False
    ) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if wrap:
                    self.wrap_px(x, y, col)
                else:
                    self.set_px(x, y, col)

    def stroke_rect(
        self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap: bool = False
    ) -> None:
        self.hline(x0, x1, y0, col, wrap=wrap)
        self.hline(x0, x1, y1, col, wrap=wrap)
        self.vline(x0, y0, y1, col, wrap=wrap)
        self.vline(x1, y0, y1, col, wrap=wrap)

    def line(
        self, x0: int, y0: int, x1: int, y1: int, col: RGBA, wrap: bool = False
    ) -> None:
        """Bresenham integer pixel line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if wrap:
                self.wrap_px(x, y, col)
            else:
                self.set_px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def fill_ellipse(
        self, cx: float, cy: float, rx: float, ry: float, col: RGBA, wrap: bool = False
    ) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    if wrap:
                        self.wrap_px(x, y, col)
                    else:
                        self.set_px(x, y, col)

    def fill_poly(self, pts: Sequence[Tuple[float, float]], col: RGBA, wrap: bool = False) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = int(math.floor(min(ys)))
        y_max = int(math.ceil(max(ys)))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: List[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for i in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[i] - 0.5))
                xb = int(math.floor(xs[i + 1] - 0.5))
                for x in range(xa, xb + 1):
                    if wrap:
                        self.wrap_px(x, y, col)
                    else:
                        self.set_px(x, y, col)

    def bevel_stone_block(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        ramp: Sequence[RGBA],
        base_idx: int,
        seed: int = 1,
        wrap: bool = False,
        mortar: Optional[RGBA] = None,
    ) -> None:
        """
        Draws a hand-dressed ashlar stone block with top-left sunlit bevel,
        bottom-right shadow pocket, and subtle 2-3px clustered surface texture.
        """
        hi = ramp[min(len(ramp) - 1, base_idx + 1)]
        mid = ramp[max(0, min(len(ramp) - 1, base_idx))]
        lo = ramp[max(0, base_idx - 1)]
        deep = mortar if mortar is not None else ramp[0]

        w_span = x1 - x0 + 1
        h_span = y1 - y0 + 1
        if w_span <= 0 or h_span <= 0:
            return

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Clustered 2px horizontal stone grain
                gx = (x // 2) + seed * 7
                hv = h2d(gx, y, seed)
                col = mid
                if y == y0 and x < x1:
                    col = hi if (hv % 5 != 0) else mid
                elif x == x0 and y < y1:
                    col = hi if (hv % 3 == 0) else mid
                elif y == y1 or x == x1:
                    col = lo
                else:
                    if hv % 11 == 0:
                        col = hi
                    elif hv % 7 == 0:
                        col = lo
                if wrap:
                    self.wrap_px(x, y, col)
                else:
                    self.set_px(x, y, col)

        # Chiseled corner nicks so blocks feel ancient rather than ruler-flat
        if w_span >= 4 and h_span >= 4:
            if wrap:
                self.wrap_px(x0, y0, mid)
                self.wrap_px(x1, y1, deep)
            else:
                self.set_px(x0, y0, mid)
                self.set_px(x1, y1, deep)

    def assert_valid(self, require_full_opaque: bool = False) -> None:
        for y in range(self.h):
            for x in range(self.w):
                r, g, b, a = self.buf[y][x]
                if a == 0:
                    if require_full_opaque:
                        raise AssertionError(f"Unexpected transparent pixel at ({x},{y})")
                    continue
                if a != 255:
                    raise AssertionError(f"Alpha violation ({a}) at ({x},{y})")
                if (r, g, b) == (0, 0, 0):
                    raise AssertionError(f"Pure black violation at ({x},{y})")
                if (r, g, b) not in self.pal.allowed_rgb:
                    raise AssertionError(f"Palette violation {(r,g,b)} at ({x},{y})")

    def save(self, out_path: Path, require_full_opaque: bool = False) -> None:
        self.assert_valid(require_full_opaque=require_full_opaque)
        img = Image.new("RGBA", (self.w, self.h))
        flat: List[RGBA] = [px for row in self.buf for px in row]
        img.putdata(flat)
        out_path.parent.mkdir(parents=True, exist_ok=True)
        img.save(out_path, format="PNG")


# ---------------------------------------------------------------------------
# Shared Micro-Motif Painters (Flames, Crystals, Runes)
# ---------------------------------------------------------------------------


def paint_soulfire_tongue(
    cv: Canvas,
    cx: int,
    base_y: int,
    height: int,
    half_w: int,
    pal: Palette,
    lean: int = 0,
    seed: int = 1,
) -> None:
    """
    Paints an asymmetric arcane blue-cyan-white soulfire tongue rising upward
    from `base_y` to `base_y - height + 1`.
    """
    c_aura = pal.c("navy", 2)
    c_outer = pal.c("blue", 3)
    c_mid = pal.c("blue", 4)
    c_cyan = pal.c("teal", 4)
    c_bright = pal.c("teal", 5)
    c_core = pal.c("white", 6)

    for dy in range(height):
        y = base_y - dy
        t = dy / max(1, height - 1)  # 0 at base -> 1 at tip
        # S-curve sway for lively organic fire
        sway = int(round(math.sin(t * math.pi * 1.4 + seed * 0.7) * 1.2 + lean * t))
        cur_cx = cx + sway
        cur_hw = max(0.4, half_w * ((1.0 - t) ** 0.72))

        x_lo = int(math.floor(cur_cx - cur_hw - 1))
        x_hi = int(math.ceil(cur_cx + cur_hw + 1))
        for x in range(x_lo, x_hi + 1):
            dist = abs(x - cur_cx) / max(0.65, cur_hw)
            if dist > 1.22:
                continue
            # Flicker notch near edges
            hv = h2d(x, y, seed)
            if dist > 0.98 and (t > 0.35 and hv % 3 == 0):
                continue

            if t > 0.86:
                col = c_outer if dist > 0.45 else c_cyan
            elif dist > 0.92:
                col = c_aura if t > 0.45 else c_outer
            elif dist > 0.66:
                col = c_outer if t > 0.55 else c_mid
            elif dist > 0.38:
                col = c_cyan if t < 0.72 else c_mid
            elif dist > 0.18:
                col = c_bright if t < 0.58 else c_cyan
            else:
                col = c_core if t < 0.44 else (c_bright if t < 0.72 else c_cyan)

            cv.set_px(x, y, col)


# ---------------------------------------------------------------------------
# 1. hg-dng-iron-portcullis.png (4x4 = 64x64px)
#    Imposing Boss-Room Skull-Arch Stone Gateway with heavy 3/4 lintel top,
#    twin battered piers, spiked wrought-iron portcullis & glowing blue rune eyes.
# ---------------------------------------------------------------------------


def build_iron_portcullis(pal: Palette) -> Canvas:
    cv = Canvas(64, 64, pal)

    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    cream = pal.ramp("cream")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    white = pal.ramp("white")
    coolw = pal.ramp("coolwhite")

    # --- Ground Contact Shadow & Stone Threshold Sill (y=57..63) ---
    cv.fill_ellipse(31.5, 61.5, 30.5, 2.2, ink[0])
    cv.hline(3, 60, 62, ink[0])
    cv.hline(6, 57, 63, asph[0])

    # Carved basalt threshold sill between the twin piers (x=15..48, y=57..61)
    cv.fill_rect(15, 57, 48, 61, asph[1])
    cv.hline(15, 48, 57, pave[3])
    cv.hline(16, 47, 58, pave[2])
    cv.hline(15, 48, 61, ink[0])
    # Subtle blue rune reflection across the threshold center
    for x in range(21, 43):
        d = abs(x - 31.5)
        if d < 5:
            cv.set_px(x, 57, teal[2])
            cv.set_px(x, 58, blue[2])
        elif d < 10:
            cv.set_px(x, 57, blue[2])
            cv.set_px(x, 58, navy[2])
    # Sill block joints
    for jx in (22, 31, 40):
        cv.vline(jx, 57, 60, asph[0])

    # --- Deep Recessed Boss-Room Portal Interior (x=14..49, y=18..56) ---
    cv.fill_rect(14, 18, 49, 56, ink[0])
    # Subtle receding dungeon corridor perspective & abyssal blue floor mist inside
    for y in range(44, 57):
        for x in range(16, 48):
            dist_c = abs(x - 31.5)
            if y >= 52 and dist_c < 13:
                cv.set_px(x, y, navy[1] if (x + y) % 2 == 0 else navy[0])
            elif y >= 47 and dist_c < 10 and (x + y) % 3 == 0:
                cv.set_px(x, y, navy[0])
    # Inner arch reveal bevel (depth thickness of the stone arch inside the doorway)
    for y in range(22, 57):
        cv.set_px(16, y, asph[1])
        cv.set_px(17, y, asph[0])
        cv.set_px(47, y, ink[0])
        cv.set_px(46, y, asph[0])

    # --- Twin Monumental Battered Stone Piers (x=2..15 and x=48..61, y=14..61) ---
    courses = [
        (14, 20, [2, 9, 15], [48, 54, 61]),
        (21, 27, [2, 7, 15], [48, 56, 61]),
        (28, 34, [2, 10, 15], [48, 53, 61]),
        (35, 41, [2, 8, 15], [48, 55, 61]),
        (42, 48, [2, 10, 15], [48, 54, 61]),
        (49, 54, [2, 7, 15], [48, 56, 61]),
    ]
    for ci, (cy0, cy1, l_splits, r_splits) in enumerate(courses):
        # Left pier blocks
        for bi in range(len(l_splits) - 1):
            bx0 = l_splits[bi]
            bx1 = l_splits[bi + 1] - (1 if bi == 0 else 0)
            b_tone = 3 if (ci + bi) % 2 == 0 else 2
            cv.bevel_stone_block(bx0, cy0, bx1, cy1 - 1, pave, b_tone, seed=ci * 13 + bi)
        cv.hline(2, 15, cy1, ink[0])
        if len(l_splits) > 2:
            cv.vline(l_splits[1], cy0, cy1, ink[0])

        # Right pier blocks (slightly darker on far right for 3/4 daylight)
        for bi in range(len(r_splits) - 1):
            bx0 = r_splits[bi] + (1 if bi > 0 else 0)
            bx1 = r_splits[bi + 1]
            b_tone = 2 if (ci + bi) % 2 == 0 else 1
            cv.bevel_stone_block(bx0, cy0, bx1, cy1 - 1, pave, b_tone, seed=ci * 19 + bi + 5)
        cv.hline(48, 61, cy1, ink[0])
        if len(r_splits) > 2:
            cv.vline(r_splits[1], cy0, cy1, ink[0])

        # Outer vertical pier contours (material-colored dark stone, never #000000)
        cv.vline(2, cy0, cy1, stone[0])
        cv.vline(3, cy0, cy1 - 1, pave[4] if ci < 4 else pave[3])  # Top-left light catch
        cv.vline(61, cy0, cy1, ink[0])
        cv.vline(15, cy0, cy1, asph[0])
        cv.vline(48, cy0, cy1, stone[0])

    # Heavy Battered Pier Plinth Bases (x=1..16 and x=47..62, y=54..61)
    for px0, px1, seed_off in ((1, 16, 41), (47, 62, 73)):
        cv.hline(px0, px1, 54, stone[4])
        cv.bevel_stone_block(px0 + 1, 55, (px0 + px1) // 2, 60, pave, 3 if px0 < 20 else 2, seed=seed_off)
        cv.bevel_stone_block((px0 + px1) // 2 + 1, 55, px1 - 1, 60, pave, 2 if px0 < 20 else 1, seed=seed_off + 3)
        cv.vline((px0 + px1) // 2, 55, 60, ink[0])
        cv.vline(px0, 54, 61, stone[0])
        cv.vline(px1, 54, 61, ink[0])
        cv.hline(px0, px1, 61, ink[0])

    # --- Sweeping Voussoir Stone Arch & Spandrels (x=13..50, y=14..35) ---
    arch_cx, arch_cy = 31.5, 35.0
    r_inner_x, r_inner_y = 15.6, 15.2
    r_outer_x, r_outer_y = 21.5, 20.8

    for y in range(14, 36):
        for x in range(12, 52):
            dx = x - arch_cx
            dy = y - arch_cy
            if dy > 0:
                continue
            di = math.hypot(dx / r_inner_x, dy / r_inner_y)
            do = math.hypot(dx / r_outer_x, dy / r_outer_y)
            if di >= 1.0 and do <= 1.0:
                ang = math.atan2(-dy, dx)  # 0..pi
                # 9 radial wedge-shaped voussoirs
                sector = int(ang / (math.pi / 9.0))
                edge_dist = abs((ang % (math.pi / 9.0)) - (math.pi / 18.0))
                if abs(di - 1.0) < 0.065 or abs(do - 1.0) < 0.055:
                    cv.set_px(x, y, ink[0])
                elif edge_dist > (math.pi / 18.0 - 0.045):
                    cv.set_px(x, y, stone[0])
                else:
                    # Top-left voussoirs brighter than bottom-right
                    shade = 4 if (dx < -2 and dy < -5) else (3 if dx < 8 else 2)
                    if sector % 2 == 1:
                        shade = max(1, shade - 1)
                    if di < 1.12 and dy < -3:
                        shade = min(5, shade + 1)
                    cv.set_px(x, y, pave[shade])
                    # Carved glowing cyan rune dots on alternating arch voussoirs
                    if 1.35 < di < 1.62 and abs(edge_dist) < 0.06 and sector in (1, 2, 6, 7):
                        cv.set_px(x, y, teal[4])
                        cv.set_px(x, y + 1, blue[3])
            elif do > 1.0 and 12 <= x <= 51 and 14 <= y <= 24:
                # Spandrel masonry corners between arch extrados, piers, and lintel
                if cv.get_px(x, y) == ink[0] or (14 <= x <= 49 and y <= 22):
                    hv = h2d(x // 2, y, 99)
                    col = asph[2] if hv % 3 != 0 else asph[3]
                    if y == 14 or y == 19:
                        col = ink[0]
                    cv.set_px(x, y, col)

    # --- Wrought-Iron Portcullis Grate & Armor-Piercing Spikes (x=17..46, y=21..56) ---
    bar_xs = [19, 25, 31, 37, 43]
    cross_ys = [29, 39, 49]

    # Heavy horizontal iron crossbars first (behind/interlocked with vertical bars)
    for cy in cross_ys:
        for x in range(17, 47):
            # Ensure crossbar stays tucked inside the arched opening
            dx = x - arch_cx
            dy = cy - arch_cy
            if dy < 0 and math.hypot(dx / r_inner_x, dy / r_inner_y) >= 0.98:
                continue
            cv.set_px(x, cy - 1, steel[3])
            cv.set_px(x, cy, steel[1])
            cv.set_px(x, cy + 1, kuro[0])

    # 5 Cylindrical Vertical Iron Bars + Bottom Forged Spikes
    for bx in bar_xs:
        # Compute top y inside arch
        dx = bx - arch_cx
        ratio = min(0.99, abs(dx) / (r_inner_x - 0.6))
        top_y = int(math.ceil(arch_cy - math.sqrt(max(0.0, 1.0 - ratio * ratio)) * (r_inner_y - 0.6)))
        top_y = max(21, top_y)

        for y in range(top_y, 53):
            cv.set_px(bx - 1, y, kuro[1])
            # Specular steel ridge catching blue rune light near top
            center_col = steel[5] if y < 34 else steel[4]
            if y < 27 and abs(bx - 31) <= 6:
                center_col = coolw[4]
            cv.set_px(bx, y, center_col)
            cv.set_px(bx + 1, y, kuro[0])

        # Sharp forged triangular spike tip (y=53..56, hovering above y=57 sill)
        cv.set_px(bx - 1, 53, steel[2])
        cv.set_px(bx, 53, steel[5])
        cv.set_px(bx + 1, 53, kuro[1])
        cv.set_px(bx - 1, 54, kuro[2])
        cv.set_px(bx, 54, coolw[4])
        cv.set_px(bx + 1, 54, kuro[0])
        cv.set_px(bx, 55, steel[5])
        cv.set_px(bx + 1, 55, kuro[0])
        cv.set_px(bx, 56, coolw[5])

        # Bright forged rivets at crossbar intersections
        for cy in cross_ys:
            if cy >= top_y:
                cv.set_px(bx - 1, cy - 1, steel[2])
                cv.set_px(bx, cy - 1, coolw[5])
                cv.set_px(bx + 1, cy - 1, steel[1])
                cv.set_px(bx, cy, steel[4])
                cv.set_px(bx + 1, cy, kuro[0])

    # Side iron guide-chains inside portal jambs (x=17, x=45)
    for y in range(26, 55):
        link = y % 4
        if link in (0, 1):
            cv.set_px(17, y, steel[3] if link == 0 else kuro[2])
            cv.set_px(45, y, steel[2] if link == 0 else kuro[1])

    # --- Heavy 3/4 Stepped Stone Lintel Top & Cornice (y=1..14, x=1..62) ---
    # 3/4 Top Horizontal Roof Plane (y=2..8, x=2..61)
    cv.hline(3, 60, 1, stone[0])
    top_joints = [2, 14, 26, 38, 50, 61]
    for si in range(len(top_joints) - 1):
        sx0 = top_joints[si] + (1 if si > 0 else 0)
        sx1 = top_joints[si + 1]
        shade = 5 if si < 2 else (4 if si < 4 else 3)
        cv.bevel_stone_block(sx0, 2, sx1, 8, pave, shade, seed=200 + si)
        if si > 0:
            cv.vline(top_joints[si], 2, 8, asph[1])

    # Recessed arcane drainage/rune groove across the 3/4 roof slab (y=4..5)
    cv.hline(6, 57, 4, asph[1])
    cv.hline(6, 57, 5, pave[2])
    for rx in (11, 23, 31, 32, 41, 52):
        cv.set_px(rx, 4, teal[3])
        cv.set_px(rx, 5, blue[3])

    # Crenelated / Raised Boss-Gate Battlement Caps on top plane (y=0..3)
    for cx0, cx1 in ((4, 10), (20, 25), (38, 43), (53, 59)):
        cv.hline(cx0, cx1, 0, stone[0])
        cv.hline(cx0, cx1, 1, stone[5])
        cv.hline(cx0, cx1, 2, pave[4])
        cv.vline(cx0, 0, 2, stone[0])
        cv.vline(cx1, 0, 2, ink[0])
        cv.hline(cx0 + 1, cx1 - 1, 3, asph[1])

    # Twin Winch Chain Slots cutting through the 3/4 lintel (x=15..18 and x=45..48, y=3..14)
    for wx in (15, 45):
        cv.fill_rect(wx, 3, wx + 3, 13, ink[0])
        cv.stroke_rect(wx - 1, 3, wx + 4, 13, kuro[1])
        for wy in range(4, 15):
            if wy % 3 == 0:
                cv.set_px(wx + 1, wy, coolw[4])
                cv.set_px(wx + 2, wy, steel[4])
            elif wy % 3 == 1:
                cv.set_px(wx + 1, wy, steel[3])
                cv.set_px(wx + 2, wy, kuro[2])
            else:
                cv.set_px(wx + 1, wy, kuro[1])
                cv.set_px(wx + 2, wy, kuro[0])

    # Projecting Cornice Lip & Carved Dentil Frieze (y=9..14, x=1..62)
    cv.hline(1, 62, 9, stone[6])
    cv.hline(1, 62, 10, pave[4])
    cv.hline(1, 62, 11, pave[2])
    cv.hline(1, 62, 12, asph[2])
    # Dentil corbel blocks along y=12..13
    for dx in range(3, 60, 5):
        if 14 <= dx <= 19 or 44 <= dx <= 49 or 24 <= dx <= 39:
            continue
        cv.fill_rect(dx, 12, dx + 2, 13, pave[3])
        cv.set_px(dx + 2, 13, asph[0])
    cv.hline(2, 61, 14, ink[0])
    cv.vline(1, 9, 13, stone[0])
    cv.vline(62, 9, 13, ink[0])

    # Re-apply winch chain highlights over cornice front (y=9..14)
    for wx in (15, 45):
        for wy in range(9, 15):
            cv.set_px(wx, wy, ink[0])
            cv.set_px(wx + 3, wy, ink[0])
            cv.set_px(wx + 1, wy, steel[5] if wy % 2 == 0 else steel[2])
            cv.set_px(wx + 2, wy, steel[2] if wy % 2 == 0 else kuro[1])

    # --- Sculpted Boss-Room Horned Skull Keystone (x=22..41, y=11..29) ---
    # Sweeping Demon/Boss Horns curving outward from skull temples
    horn_l = [(25, 16), (22, 14), (20, 12), (19, 10), (21, 11), (24, 13), (26, 15)]
    horn_r = [(38, 16), (41, 14), (43, 12), (44, 10), (42, 11), (39, 13), (37, 15)]
    cv.fill_poly(horn_l, stone[4])
    cv.fill_poly(horn_r, stone[3])
    cv.line(19, 10, 24, 15, stone[0])
    cv.line(20, 11, 25, 14, cream[4])
    cv.line(44, 10, 39, 15, ink[0])
    cv.line(43, 11, 38, 14, stone[4])

    # Cranium dome & cheekbones (x=25..38, y=12..25)
    cv.fill_ellipse(31.5, 17.5, 6.8, 5.6, cream[4])
    # Skull contour
    for y in range(11, 29):
        for x in range(24, 40):
            dx = abs(x - 31.5)
            # Sculpted cranium + zygomatic arch + upper jaw
            in_dome = ((x - 31.5) / 6.5) ** 2 + ((y - 17.2) / 5.2) ** 2 <= 1.0
            in_cheek = (19 <= y <= 23) and (dx <= 6.2)
            in_jaw = (23 <= y <= 27) and (dx <= 4.3)
            if in_dome or in_cheek or in_jaw:
                # Shading across bone from top-left cream[5..6] to bottom-right stone[2..3]
                if y <= 14 and x <= 33:
                    col = cream[5]
                elif x <= 29 and y <= 20:
                    col = cream[4]
                elif x >= 35 or y >= 24:
                    col = stone[3]
                else:
                    col = cream[3]
                cv.set_px(x, y, col)

    # Dark sculpted outline around skull & jaw
    skull_border = [
        (27, 11), (28, 11), (29, 11), (30, 11), (31, 11), (32, 11), (33, 11), (34, 11), (35, 11), (36, 11),
        (25, 12), (26, 12), (37, 12), (38, 12),
        (24, 13), (24, 14), (39, 13), (39, 14),
        (24, 17), (24, 18), (24, 19), (24, 20), (24, 21), (25, 22), (26, 23),
        (39, 17), (39, 18), (39, 19), (39, 20), (39, 21), (38, 22), (37, 23),
        (26, 24), (26, 25), (26, 26), (26, 27),
        (37, 24), (37, 25), (37, 26), (37, 27),
        (27, 28), (28, 28), (29, 28), (30, 28), (31, 28), (32, 28), (33, 28), (34, 28), (35, 28), (36, 28),
    ]
    for bx, by in skull_border:
        cv.set_px(bx, by, ink[0])

    # Cranial suture crack & brow ridge
    cv.set_px(32, 12, stone[2])
    cv.set_px(31, 13, stone[2])
    cv.set_px(31, 14, stone[3])
    cv.hline(26, 30, 17, cream[5])
    cv.hline(33, 37, 17, stone[4])

    # Blazing Blue-Cyan Rune Eyes in Deep Skull Sockets!
    # Left eye socket: x=26..30, y=18..21; Right eye socket: x=33..37, y=18..21
    for ex0, ex1 in ((26, 30), (33, 37)):
        cv.fill_rect(ex0, 18, ex1, 21, ink[0])
        cv.set_px(ex0, 18, navy[1])
        cv.set_px(ex1, 21, navy[1])
        # Outer cobalt glow
        cv.set_px(ex0 + 1, 18, blue[3])
        cv.set_px(ex0 + 2, 18, blue[4])
        cv.set_px(ex0 + 3, 18, blue[3])
        cv.set_px(ex0 + 1, 21, blue[3])
        cv.set_px(ex0 + 2, 21, blue[4])
        cv.set_px(ex0 + 3, 21, blue[2])
        # Blazing cyan-white rune core
        cv.set_px(ex0 + 1, 19, teal[4])
        cv.set_px(ex0 + 2, 19, white[6])
        cv.set_px(ex0 + 3, 19, teal[5])
        cv.set_px(ex0 + 1, 20, blue[4])
        cv.set_px(ex0 + 2, 20, teal[5])
        cv.set_px(ex0 + 3, 20, teal[4])
    # Trailing cyan mana wisp rising from eye corners
    cv.set_px(25, 17, blue[4])
    cv.set_px(24, 16, teal[3])
    cv.set_px(38, 17, blue[4])
    cv.set_px(39, 16, teal[3])

    # Hollow nasal cavity & carved skull fangs (y=21..27)
    cv.set_px(31, 21, ink[0])
    cv.set_px(32, 21, ink[0])
    cv.set_px(31, 22, ink[0])
    cv.set_px(32, 22, ink[0])
    cv.set_px(30, 22, stone[1])
    cv.set_px(33, 22, stone[1])

    for fx in (28, 30, 32, 34, 36):
        cv.set_px(fx, 25, cream[5] if fx <= 32 else cream[4])
        cv.set_px(fx, 26, cream[4] if fx <= 32 else stone[4])
        cv.set_px(fx, 27, stone[3])
    for gx in (27, 29, 31, 33, 35):
        cv.set_px(gx, 25, stone[1])
        cv.set_px(gx, 26, ink[0])
        cv.set_px(gx, 27, ink[0])

    # --- Twin Iron Pier Mana-Torches / Cressets (Left x=7..11, Right x=52..56, y=27..41) ---
    for tx in (9, 54):
        # Soft blue wall glow halo on pier stones
        for gy in range(25, 37):
            for gx in range(tx - 4, tx + 5):
                d = math.hypot(gx - tx, gy - 30)
                if 2.2 < d < 4.8 and cv.get_px(gx, gy) != ink[0]:
                    cv.set_px(gx, gy, blue[1] if d > 3.6 else navy[3])
        # Iron cresset basket & wall bracket
        cv.hline(tx - 2, tx + 2, 33, steel[4])
        cv.fill_rect(tx - 2, 34, tx + 2, 36, kuro[1])
        cv.set_px(tx - 1, 34, steel[3])
        cv.set_px(tx + 2, 35, ink[0])
        cv.vline(tx, 37, 40, kuro[1])
        cv.set_px(tx - 1, 39, steel[2])
        cv.set_px(tx, 41, ink[0])
        # Miniature roaring soulfire
        paint_soulfire_tongue(cv, tx, 32, 7, 2, pal, lean=-1 if tx < 30 else 1, seed=tx)

    return cv


# ---------------------------------------------------------------------------
# 2. hg-dng-blue-flame-brazier.png (2x3 = 32x48px)
#    Tripod black-iron dungeon brazier (kuro/steel) roaring with tiered
#    azure-cyan-white arcane soulfire (navy/blue/teal/white).
# ---------------------------------------------------------------------------


def build_blue_flame_brazier(pal: Palette) -> Canvas:
    cv = Canvas(32, 48, pal)

    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    coolw = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # --- Ground Contact Shadow & Reflected Arcane Pool (y=41..46) ---
    cv.fill_ellipse(15.5, 44.0, 11.5, 2.4, ink[0])
    cv.fill_ellipse(15.5, 43.8, 8.2, 1.6, navy[0])
    cv.fill_ellipse(15.5, 43.6, 5.0, 1.0, navy[1])
    for rx in (14, 15, 16, 17):
        cv.set_px(rx, 43, blue[1])

    # --- Forged Black-Iron Tripod Stand (y=29..45) ---
    # 1) Recessed rear center leg (x=15..16, y=30..42) for genuine 3/4 depth
    for y in range(30, 43):
        cv.set_px(14, y, ink[0])
        cv.set_px(15, y, kuro[2] if y < 36 else kuro[1])
        cv.set_px(16, y, kuro[1] if y < 36 else kuro[0])
        cv.set_px(17, y, ink[0])
    cv.fill_rect(14, 41, 17, 42, kuro[0])

    # 2) Elliptical wrought-iron stretcher ring binding the 3 legs (y=35..38)
    for y in range(35, 39):
        for x in range(8, 24):
            nx = (x - 15.5) / 7.8
            ny = (y - 36.5) / 1.8
            d = nx * nx + ny * ny
            if 0.42 <= d <= 1.05:
                if y <= 36:
                    cv.set_px(x, y, kuro[2] if x < 18 else kuro[1])
                else:
                    cv.set_px(x, y, steel[3] if 11 <= x <= 18 else kuro[2])
                    if y == 38:
                        cv.set_px(x, y, ink[0])

    # 3) Two Splayed Curved Front Claw-Footed Iron Legs (left & right)
    for y in range(29, 45):
        t = (y - 29) / 15.0
        # Left leg curves outward from x=9.5 down to x=5.5
        lx = int(round(9.8 - t * 4.2 - math.sin(t * math.pi) * 0.6))
        cv.set_px(lx - 1, y, kuro[0])
        cv.set_px(lx, y, steel[4] if y < 38 else steel[3])
        cv.set_px(lx + 1, y, kuro[2])
        cv.set_px(lx + 2, y, ink[0])

        # Right leg curves outward from x=21.5 down to x=25.5
        rx = int(round(21.2 + t * 4.2 + math.sin(t * math.pi) * 0.6))
        cv.set_px(rx - 2, y, kuro[1])
        cv.set_px(rx - 1, y, steel[3] if y < 38 else kuro[3])
        cv.set_px(rx, y, kuro[1])
        cv.set_px(rx + 1, y, ink[0])

    # Scrolled lion-paw tripod feet (y=43..45)
    # Left foot (x=3..8)
    cv.fill_rect(4, 43, 7, 45, kuro[1])
    cv.set_px(3, 44, kuro[2])
    cv.set_px(4, 43, steel[4])
    cv.set_px(5, 43, steel[3])
    cv.hline(3, 7, 45, ink[0])
    # Right foot (x=23..28)
    cv.fill_rect(24, 43, 27, 45, kuro[1])
    cv.set_px(28, 44, kuro[0])
    cv.set_px(25, 43, steel[3])
    cv.set_px(26, 43, kuro[3])
    cv.hline(24, 28, 45, ink[0])

    # Rivets at leg-stretcher joints
    cv.set_px(8, 36, coolw[4])
    cv.set_px(23, 36, steel[5])

    # --- 3/4 Wrought-Iron Cauldron Fire Bowl (x=4..27, y=18..30) ---
    # Bowl upper back rim (y=18..21)
    cv.fill_ellipse(15.5, 21.0, 11.2, 3.2, kuro[1])
    cv.fill_ellipse(15.5, 21.0, 9.6, 2.3, ink[0])

    # Glowing Cracked Mana-Coal & Crystal Ember Bed inside 3/4 Bowl (y=19..22, x=7..24)
    for y in range(19, 23):
        for x in range(7, 25):
            nx = (x - 15.5) / 9.0
            ny = (y - 20.8) / 2.0
            if nx * nx + ny * ny <= 1.0:
                hv = h2d(x, y, 55)
                if hv % 5 == 0:
                    cv.set_px(x, y, kuro[1])  # Charred black coal chunk
                elif hv % 4 == 0:
                    cv.set_px(x, y, white[6])  # White-hot mana fissure
                elif hv % 2 == 0:
                    cv.set_px(x, y, teal[5])  # Cyan ember
                else:
                    cv.set_px(x, y, blue[4])

    # Sculpted Bowl Belly (y=22..30)
    for y in range(22, 31):
        v = (y - 22) / 8.0
        half_w = 11.2 * math.sqrt(max(0.18, 1.0 - (v * 0.82) ** 2))
        x0 = int(round(15.5 - half_w))
        x1 = int(round(15.5 + half_w))
        for x in range(x0, x1 + 1):
            u = (x - 15.5) / max(1.0, half_w)  # -1..+1
            if x == x0:
                col = kuro[0]
            elif x == x1:
                col = ink[0]
            elif y == 30:
                col = ink[0]
            elif y == 22:
                # Front beveled iron rim catching bright cyan firelight from above!
                if -0.55 <= u <= 0.45:
                    col = glass[5] if abs(u) < 0.25 else steel[5]
                else:
                    col = steel[3] if u < 0 else kuro[3]
            elif y == 23:
                col = kuro[0]  # Sharp undercut below lip
            elif y == 27:
                # Riveted iron belly band
                col = steel[3] if u < -0.15 else (kuro[3] if u < 0.4 else kuro[1])
            else:
                # Curved iron basin shading (top-left steel sheen -> right shadow)
                if u < -0.55:
                    col = kuro[2]
                elif u < -0.15:
                    col = steel[2] if y < 27 else kuro[3]
                elif u < 0.35:
                    col = kuro[2]
                else:
                    col = kuro[1]
            cv.set_px(x, y, col)

    # Pierced glowing arcane air-vents along the bowl belly (y=25..26)
    for vx in (9, 13, 18, 22):
        cv.set_px(vx, 25, teal[5] if vx in (13, 18) else teal[4])
        cv.set_px(vx, 26, blue[4] if vx in (13, 18) else blue[3])
    # Belly band rivets (y=27)
    for rx in (7, 11, 15, 20, 24):
        cv.set_px(rx, 27, coolw[4] if rx <= 15 else steel[4])

    # Forged Side Carrying Ring Handles (left x=2..4, right x=27..29, y=23..28)
    # Left ring
    cv.set_px(4, 23, steel[4])
    cv.set_px(3, 23, steel[3])
    cv.vline(2, 24, 27, steel[3])
    cv.vline(3, 24, 27, ink[0])
    cv.set_px(3, 28, kuro[1])
    cv.set_px(4, 28, ink[0])
    # Right ring
    cv.set_px(27, 23, steel[3])
    cv.set_px(28, 23, kuro[3])
    cv.vline(28, 24, 27, ink[0])
    cv.vline(29, 24, 27, kuro[2])
    cv.set_px(28, 28, ink[0])
    cv.set_px(27, 28, ink[0])

    # --- Roaring Multi-Tiered Arcane Soulfire (y=2..21) ---
    # Left, Right, and Tall Central Swirling Flame Tongues
    paint_soulfire_tongue(cv, 11, 21, 13, 3, pal, lean=-1, seed=11)
    paint_soulfire_tongue(cv, 20, 21, 14, 3, pal, lean=1, seed=23)
    paint_soulfire_tongue(cv, 15, 21, 19, 4, pal, lean=1, seed=7)
    paint_soulfire_tongue(cv, 17, 21, 15, 3, pal, lean=-1, seed=17)

    # Organic 1px dark-indigo/cobalt heat aura hugging the sculpted flame tongues
    flame_Snap = [[cv.get_px(x, y) for x in range(32)] for y in range(22)]
    for y in range(2, 21):
        for x in range(4, 28):
            if flame_Snap[y][x] != TRANSPARENT:
                continue
            adj_flame = 0
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < 32 and 0 <= ny < 22 and flame_Snap[ny][nx] != TRANSPARENT:
                    adj_flame += 1
            if adj_flame >= 2 or (adj_flame == 1 and y >= 13 and (x + y) % 2 == 0):
                cv.set_px(x, y, blue[2] if y >= 15 else navy[2])

    # Extra crisp white-hot heart right above the mana-coals (y=15..21)
    for y in range(15, 22):
        w_core = 3 if y >= 19 else (2 if y >= 17 else 1)
        for dx in range(-w_core, w_core + 1):
            x = 15 + dx
            if abs(dx) <= w_core - 1:
                cv.set_px(x, y, white[6])
            else:
                cv.set_px(x, y, teal[5])

    # Rising arcane embers / wisps (y=2..11)
    sparks = [
        (13, 2, teal[4]),
        (16, 1, blue[4]),
        (19, 4, teal[5]),
        (9, 7, teal[4]),
        (8, 6, blue[3]),
        (23, 6, teal[5]),
        (24, 5, blue[3]),
        (6, 12, blue[4]),
        (25, 11, teal[4]),
    ]
    for sx, sy, scol in sparks:
        cv.set_px(sx, sy, scol)

    return cv


# ---------------------------------------------------------------------------
# 3. hg-dng-fallen-hunter-gear.png (3x2 = 48x32px)
#    Atmospheric raid expedition remains on stone: cracked tactical shield,
#    notched steel broadsword, torn backpack, shattered potion vial & dim hunter ID tag.
# ---------------------------------------------------------------------------


def build_fallen_hunter_gear(pal: Palette) -> Canvas:
    cv = Canvas(48, 32, pal)

    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    steel = pal.ramp("steel")
    kuro = pal.ramp("kuro")
    wood = pal.ramp("wood")
    darkw = pal.ramp("darkwood")
    straw = pal.ramp("straw")
    cream = pal.ramp("cream")
    moss = pal.ramp("moss")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    red = pal.ramp("red")
    maple = pal.ramp("maple")
    yellow = pal.ramp("yellow")
    coolw = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # --- Ground Contact Shadows & Scattered Cavern Rubble (y=19..30) ---
    cv.fill_ellipse(13.0, 23.5, 10.5, 4.2, ink[0])
    cv.fill_ellipse(25.5, 24.5, 10.0, 4.0, ink[0])
    cv.fill_ellipse(36.5, 25.5, 8.5, 3.4, ink[0])
    # Small weathered stone rubble slab on right under sword tip & ID tag (x=27..43, y=22..28)
    cv.fill_ellipse(35.0, 24.8, 7.2, 2.6, asph[1])
    cv.fill_ellipse(34.5, 24.2, 5.8, 1.9, asph[2])
    for rx, ry, rc in ((5, 25, asph[2]), (6, 25, asph[3]), (22, 28, asph[2]), (43, 23, asph[2])):
        cv.set_px(rx, ry, rc)

    # --- 1) Torn Expedition Rucksack & Bedroll (Left: x=3..19, y=5..24) ---
    # Rolled canvas bedroll strapped atop the pack (x=5..18, y=5..9)
    cv.fill_rect(5, 5, 18, 9, straw[3])
    cv.hline(6, 17, 5, straw[4])
    cv.hline(5, 18, 6, cream[4])
    cv.hline(5, 18, 9, straw[1])
    cv.stroke_rect(5, 5, 18, 9, wood[0])
    # Rolled spiral end on left (x=5..7, y=6..8)
    cv.set_px(6, 6, straw[2])
    cv.set_px(6, 7, wood[1])
    cv.set_px(7, 7, straw[4])
    # Twin leather bedroll cinch straps (x=9, x=15)
    for sx in (9, 15):
        cv.vline(sx, 5, 9, wood[2])
        cv.set_px(sx, 6, wood[4])

    # Main 3/4 Slumped Canvas & Leather Backpack Body (x=4..19, y=9..23)
    cv.fill_rect(4, 10, 18, 22, moss[2])
    # Side pocket on left (x=3..5, y=13..21)
    cv.fill_rect(3, 13, 5, 21, moss[1])
    cv.vline(2, 14, 20, moss[0])
    cv.set_px(4, 13, moss[3])
    cv.set_px(4, 16, yellow[3])  # Side pouch stud

    # Top flap (x=5..18, y=10..15) with 3/4 top-left highlight
    cv.fill_rect(5, 10, 18, 15, moss[3])
    cv.hline(5, 17, 10, moss[4])
    cv.hline(5, 18, 15, moss[0])
    # Lower leather reinforcement bottom (y=19..22)
    cv.fill_rect(4, 19, 18, 22, wood[2])
    cv.hline(5, 17, 19, wood[3])
    cv.hline(4, 18, 23, ink[0])
    cv.vline(4, 10, 22, moss[0])
    cv.vline(19, 11, 22, ink[0])

    # Leather vertical straps & brass buckles (x=8, x=15)
    for sx in (8, 15):
        cv.vline(sx, 10, 20, wood[2])
        cv.set_px(sx, 11, wood[4])
        cv.set_px(sx, 15, yellow[4])  # Brass buckle!
        cv.set_px(sx, 16, yellow[2])

    # Jagged Monster-Claw Tear Ripping Across the Backpack Front (x=10..16, y=12..19)
    claw_pts = [(10, 12), (11, 13), (12, 14), (13, 15), (14, 16), (15, 17), (16, 18)]
    for cx, cy in claw_pts:
        cv.set_px(cx, cy, ink[0])
        cv.set_px(cx, cy + 1, darkw[0])
        cv.set_px(cx + 1, cy - 1, cream[3])  # Frayed torn canvas thread
        cv.set_px(cx - 1, cy + 1, moss[1])

    # --- 2) Cracked Tactical Hunter Heater Shield (Center: x=17..35, y=10..26) ---
    # Tilted 3/4 Heater Shield Silhouette
    shield_pts = [
        (19, 11),
        (31, 10),
        (34, 13),
        (33, 20),
        (26, 26),
        (19, 23),
        (17, 16),
    ]
    cv.fill_poly(shield_pts, navy[2])

    # Shield enameled face shading & steel bevel rim
    for y in range(10, 27):
        row_xs = [x for x in range(16, 36) if cv.get_px(x, y) == navy[2]]
        if not row_xs:
            continue
        x_lo, x_hi = min(row_xs), max(row_xs)
        for x in range(x_lo, x_hi + 1):
            if x == x_lo or y <= 11:
                # Sunlit top-left forged steel rim
                cv.set_px(x, y, steel[5] if x < 27 else steel[4])
            elif x == x_lo + 1 or y == 12:
                cv.set_px(x, y, steel[3])
            elif x == x_hi or y >= 25:
                cv.set_px(x, y, kuro[0])
            elif x == x_hi - 1:
                cv.set_px(x, y, steel[2])
            else:
                # Curved enameled navy field
                cv.set_px(x, y, navy[3] if (x + y < 41) else navy[1])
        # Dark material contour outside shield
        cv.set_px(x_lo - 1, y, kuro[0])
        cv.set_px(x_hi + 1, y, ink[0])

    # Golden Hunter Guild Chevron Emblem on Shield Face (centered ~x=25, y=15..20)
    chevron = [
        (25, 15, yellow[5]),
        (24, 16, yellow[4]), (26, 16, yellow[3]),
        (23, 17, yellow[4]), (25, 17, yellow[5]), (27, 17, yellow[3]),
        (22, 18, yellow[3]), (28, 18, yellow[2]),
        (25, 19, yellow[4]),
    ]
    for gx, gy, gc in chevron:
        cv.set_px(gx, gy, gc)

    # Dramatic Shattered Monster-Impact Crack Splitting the Shield!
    crack_main = [(21, 12), (22, 13), (23, 15), (24, 16), (25, 18), (27, 20), (28, 22), (29, 24)]
    for kx, ky in crack_main:
        cv.set_px(kx, ky, ink[0])
        cv.set_px(kx + 1, ky, ink[0] if ky in (15, 16, 18) else steel[5])
        cv.set_px(kx - 1, ky, kuro[1])
    # Branch crack
    cv.set_px(26, 16, ink[0])
    cv.set_px(27, 15, ink[0])
    cv.set_px(28, 15, coolw[4])

    # --- 3) Notched Steel Broadsword Driven Diagonally (Right: x=25..45, y=2..25) ---
    # Blade runs from crossguard at (37, 10) down-left to fractured tip at (26, 22)
    for step in range(13):
        bx = 37 - step
        by = 10 + step
        # Blade width ~4px perpendicular to diagonal
        cv.set_px(bx - 2, by - 1, kuro[1])
        cv.set_px(bx - 1, by - 1, coolw[5] if step < 8 else steel[5])  # Upper sunlit bevel!
        cv.set_px(bx, by - 1, steel[4])
        cv.set_px(bx, by, steel[2])  # Central fuller / lower bevel
        cv.set_px(bx + 1, by, steel[3] if step < 9 else steel[2])
        cv.set_px(bx + 1, by + 1, kuro[0])

    # Two distinct combat notches gouged out of the blade edge!
    for nx, ny in ((33, 13), (29, 17)):
        cv.set_px(nx - 1, ny, ink[0])
        cv.set_px(nx - 2, ny, navy[1])
        cv.set_px(nx, ny, steel[5])

    # Dried crimson battle residue near the broken/buried tip (x=25..29, y=19..24)
    cv.set_px(27, 20, red[2])
    cv.set_px(26, 21, red[1])
    cv.set_px(28, 21, maple[2])
    cv.set_px(25, 22, ink[0])
    cv.set_px(26, 22, maple[1])
    cv.set_px(27, 22, kuro[0])

    # Wide Brass & Steel Crossguard perpendicular to blade ((34, 7) -> (40, 13))
    for g in range(-3, 4):
        gx = 37 + g
        gy = 10 + g
        cv.set_px(gx, gy, yellow[4] if g <= 0 else yellow[3])
        cv.set_px(gx - 1, gy, yellow[5] if g <= 0 else yellow[2])
        cv.set_px(gx, gy + 1, wood[0])
    cv.set_px(33, 6, yellow[5])
    cv.set_px(41, 14, yellow[2])

    # Leather-wrapped Hilt ((38, 9) -> (42, 5)) & Heavy Steel Pommel ((43, 4))
    for h in range(1, 6):
        hx = 37 + h
        hy = 10 - h
        cv.set_px(hx, hy, wood[3] if h % 2 == 1 else wood[1])
        cv.set_px(hx - 1, hy, wood[4] if h % 2 == 1 else wood[2])
        cv.set_px(hx + 1, hy, ink[0])
    # Faceted steel & gold pommel (x=42..45, y=2..5)
    cv.fill_rect(42, 2, 45, 5, kuro[1])
    cv.set_px(43, 2, coolw[5])
    cv.set_px(44, 2, steel[4])
    cv.set_px(43, 3, yellow[4])
    cv.set_px(44, 3, steel[3])
    cv.set_px(45, 5, TRANSPARENT)
    cv.set_px(42, 5, TRANSPARENT)

    # --- 4) Shattered Mana/HP Potion Vial & Spilled Elixir (Front-Left: x=7..20, y=23..30) ---
    # Glowing spilled cyan-teal mana puddle on the cavern floor (x=11..20, y=25..30)
    cv.fill_ellipse(15.5, 27.6, 4.6, 1.9, teal[1])
    cv.fill_ellipse(15.2, 27.4, 3.4, 1.3, teal[3])
    cv.hline(14, 16, 27, teal[5])
    cv.set_px(15, 27, white[6])
    # Separate droplets + tiny crimson HP potion drop
    cv.set_px(21, 28, teal[4])
    cv.set_px(22, 29, teal[2])
    cv.set_px(19, 25, red[3])
    cv.set_px(20, 25, red[1])

    # Broken glass bottle neck + wooden cork (x=7..13, y=24..28)
    cv.fill_rect(7, 25, 9, 27, wood[3])  # Cork
    cv.set_px(8, 25, wood[5])
    cv.set_px(7, 27, wood[1])
    # Jagged shattered glass collar & shards
    cv.fill_rect(10, 24, 12, 28, glass[3])
    cv.set_px(10, 24, coolw[5])
    cv.set_px(11, 25, white[6])
    cv.set_px(12, 24, glass[5])
    cv.set_px(13, 26, coolw[4])
    cv.set_px(10, 28, glass[1])
    # Loose glass shards
    cv.set_px(13, 29, coolw[5])
    cv.set_px(17, 29, glass[5])

    # --- 5) Dim Hunter Association ID Tag on Ball-Chain (Front-Right: x=32..44, y=24..30) ---
    # Fine metallic ball-chain loop on the stone
    chain_pts = [(33, 26), (34, 25), (36, 25), (37, 26), (35, 28), (33, 27)]
    for cx, cy in chain_pts:
        cv.set_px(cx, cy, steel[4] if (cx + cy) % 2 == 0 else kuro[2])

    # Rectangular Silver-White Hunter Rank License / Dog-Tag (x=37..44, y=25..29)
    cv.fill_rect(37, 25, 44, 29, kuro[0])
    cv.fill_rect(38, 25, 43, 28, coolw[4])
    cv.hline(38, 43, 25, white[6])
    cv.vline(43, 26, 28, coolw[2])
    # Micro Hunter rank bar + dim cyan/amber status chip on ID card!
    cv.set_px(39, 26, teal[4])
    cv.set_px(39, 27, blue[4])
    cv.set_px(41, 26, navy[2])
    cv.set_px(42, 26, navy[2])
    cv.set_px(41, 27, red[3])  # Critical/KIA status indicator

    return cv


# ---------------------------------------------------------------------------
# 4. hg-dng-abyss-bridge-h.png (5x3 = 80x48px)
#    Strict Row Layout:
#      - ry=0 (y=0..15): North rune parapet (3/4 basalt coping + 4 rune bollards)
#      - ry=1 (y=16..31): Walkable carved basalt slab deck + recessed cyan rune channels
#      - ry=2 (y=32..47): South rune parapet & monumental basalt arch underside!
#    Also seamless mod 80 on x=0..79 so multiple spans chain cleanly across wide chasms!
# ---------------------------------------------------------------------------


def build_abyss_bridge_h(pal: Palette) -> Canvas:
    cv = Canvas(80, 48, pal)

    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    tarmac = pal.ramp("tarmac")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    kuro = pal.ramp("kuro")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    coolw = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # 4 symmetrically spaced bollard centers across 80px (20px spacing -> seamless mod 80!)
    pier_xs = [9, 29, 49, 69]

    # =======================================================================
    # RY = 0 (y=0..15): NORTH RUNE PARAPET
    # =======================================================================
    # Continuous North Basalt Rail (y=3..15, x=0..79)
    cv.hline(0, 79, 3, stone[0], wrap=True)
    # 3/4 Top Coping Stone Slabs (y=4..7)
    for bx in range(0, 80, 10):
        shade = 4 if (bx // 10) % 2 == 0 else 3
        cv.bevel_stone_block(bx, 4, bx + 9, 7, pave, shade, seed=300 + bx, wrap=True)
        cv.vline(bx, 4, 7, asph[1], wrap=True)
    cv.hline(0, 79, 4, stone[5], wrap=True)
    cv.hline(0, 79, 7, asph[1], wrap=True)

    # South-facing Inner Parapet Wall (y=8..14) + Shadow onto Deck (y=15)
    for y in range(8, 15):
        base_c = asph[2] if y in (8, 12) else (asph[1] if y in (13, 14) else kuro[1])
        cv.hline(0, 79, y, base_c, wrap=True)
    cv.hline(0, 79, 8, pave[2], wrap=True)
    cv.hline(0, 79, 13, pave[2], wrap=True)  # Basal curb lip
    cv.hline(0, 79, 14, kuro[0], wrap=True)
    cv.hline(0, 79, 15, ink[0], wrap=True)   # Drop shadow onto walkable deck

    # Continuous Recessed Cyan Rune Channel along North Parapet Face (y=9..11)
    cv.hline(0, 79, 9, navy[0], wrap=True)
    cv.hline(0, 79, 11, navy[1], wrap=True)
    for x in range(80):
        m = x % 10
        if m in (0, 5):
            cv.wrap_px(x, 10, blue[2])
        elif m in (2, 7):
            cv.wrap_px(x, 10, teal[5])
            cv.wrap_px(x, 9, blue[3])
        else:
            cv.wrap_px(x, 10, teal[3])

    # Weathered Battle Chip on North Rail (x=41..44, y=3..5) for ancient character
    cv.hline(42, 44, 3, TRANSPARENT)
    cv.hline(42, 44, 4, stone[0])
    cv.hline(42, 44, 5, pave[3])

    # 4 Carved Basalt Rune Bollards / Piers on North Parapet (y=1..14)
    for pi, px in enumerate(pier_xs):
        # 3/4 Pier Cap (y=1..5, width 8px: px-3..px+4)
        cv.hline(px - 3, px + 4, 1, stone[0], wrap=True)
        cv.bevel_stone_block(px - 3, 2, px + 4, 5, stone, 4, seed=400 + pi, wrap=True)
        cv.hline(px - 2, px + 3, 2, stone[6], wrap=True)
        cv.vline(px - 4, 2, 14, stone[0], wrap=True)
        cv.vline(px + 5, 2, 14, ink[0], wrap=True)

        # Chiseled Pier Shaft (y=6..14)
        cv.hline(px - 3, px + 4, 6, ink[0], wrap=True)
        cv.bevel_stone_block(px - 3, 7, px + 4, 13, pave, 2, seed=420 + pi, wrap=True)
        cv.hline(px - 3, px + 4, 14, ink[0], wrap=True)

        # Glowing Diamond Cyan Rune Carved into Each Bollard Face (y=8..12)
        cv.fill_rect(px - 1, 8, px + 2, 12, navy[1], wrap=True)
        cv.wrap_px(px, 8, blue[4])
        cv.wrap_px(px + 1, 8, blue[3])
        cv.wrap_px(px - 1, 10, teal[4])
        cv.wrap_px(px, 9, teal[4])
        cv.wrap_px(px + 1, 9, teal[5])
        cv.wrap_px(px, 10, white[6])
        cv.wrap_px(px + 1, 10, teal[5])
        cv.wrap_px(px + 2, 10, teal[3])
        cv.wrap_px(px, 11, teal[4])
        cv.wrap_px(px + 1, 11, blue[4])

    # =======================================================================
    # RY = 1 (y=16..31): WALKABLE CARVED BASALT DECK (Low-Contrast Walkable!)
    # =======================================================================
    # Base slate-basalt deck in fine-stepped tarmac/asphalt so characters pop cleanly
    for y in range(16, 32):
        for x in range(80):
            hv = h2d(x // 2, y, 501)
            col = tarmac[3] if hv % 3 != 0 else tarmac[2]
            if hv % 9 == 0:
                col = tarmac[4]
            cv.wrap_px(x, y, col)

    # Staggered basalt flagstone courses across the walkway (y=16..31)
    # Course 1: y=16..20, Course 2: y=21..26, Course 3: y=27..31
    deck_courses = [
        (16, 20, 0),
        (21, 26, 8),
        (27, 31, 4),
    ]
    for cy0, cy1, x_off in deck_courses:
        cv.hline(0, 79, cy1, tarmac[0], wrap=True)
        for bx in range(0, 80, 16):
            jx = (bx + x_off) % 80
            cv.vline(jx, cy0, cy1, tarmac[0], wrap=True)
            # Subtle partial top-edge highlight on slab
            for hx in range(jx + 2, jx + 9):
                if h2d(hx, cy0, 515) % 2 == 0:
                    cv.wrap_px(hx, cy0 + 1, tarmac[5])

    # Twin Recessed Glowing Cyan Rune Channels Framing the Walkable Center!
    # North deck channel (y=17..18) and South deck channel (y=29..30)
    for ry_chan in (17, 29):
        cv.hline(0, 79, ry_chan, navy[1], wrap=True)
        cv.hline(0, 79, ry_chan + 1, tarmac[1], wrap=True)
        for x in range(80):
            m = (x + (0 if ry_chan == 17 else 5)) % 10
            if m in (1, 2, 3):
                cv.wrap_px(x, ry_chan, teal[3])
            elif m == 5:
                cv.wrap_px(x, ry_chan, teal[5])
                cv.wrap_px(x, ry_chan + 1, blue[3])
            elif m in (7, 8):
                cv.wrap_px(x, ry_chan, blue[3])

    # Central ancient carved geometric keystone strip (y=23..24) + weathered crack
    for x in range(0, 80, 20):
        # Subtle recessed mana node medallions along the bridge centerline
        cx = x + 19
        cv.fill_rect(cx - 2, 22, cx + 2, 25, tarmac[1], wrap=True)
        cv.wrap_px(cx - 1, 23, blue[3])
        cv.wrap_px(cx, 23, teal[4])
        cv.wrap_px(cx + 1, 23, blue[3])
        cv.wrap_px(cx, 24, teal[3])

    # Subtle hairline stone fracture across center-right slabs (x=43..48, y=19..28)
    for step, fx in enumerate([43, 44, 44, 45, 46, 46, 47, 47, 48]):
        fy = 19 + step
        if fy not in (17, 29):
            cv.wrap_px(fx, fy, asph[0])
            cv.wrap_px(fx + 1, fy, tarmac[4])

    # =======================================================================
    # RY = 2 (y=32..47): SOUTH RUNE PARAPET & MONUMENTAL ARCH UNDERSIDE
    # =======================================================================
    # 1) South Basalt Rune Parapet (y=32..38) in true 3/4 perspective
    cv.hline(0, 79, 32, stone[0], wrap=True)
    for bx in range(0, 80, 10):
        shade = 4 if (bx // 10) % 2 == 0 else 3
        cv.bevel_stone_block(bx, 33, bx + 9, 35, pave, shade, seed=600 + bx, wrap=True)
        cv.vline(bx, 33, 35, asph[1], wrap=True)
    cv.hline(0, 79, 33, stone[5], wrap=True)

    # South Parapet Outer Front Face (y=36..38) with Cyan Rune Strip
    cv.hline(0, 79, 36, asph[2], wrap=True)
    cv.hline(0, 79, 37, navy[1], wrap=True)
    for x in range(80):
        m = x % 10
        if m in (2, 7):
            cv.wrap_px(x, 37, teal[5])
        elif m in (1, 3, 6, 8):
            cv.wrap_px(x, 37, teal[3])
        else:
            cv.wrap_px(x, 37, blue[2])
    cv.hline(0, 79, 38, ink[0], wrap=True)

    # Matching 4 South Bollards (y=31..38) projecting slightly onto deck edge y=31
    for pi, px in enumerate(pier_xs):
        cv.hline(px - 3, px + 4, 31, stone[0], wrap=True)
        cv.bevel_stone_block(px - 3, 32, px + 4, 34, stone, 4, seed=640 + pi, wrap=True)
        cv.hline(px - 2, px + 3, 32, stone[6], wrap=True)
        cv.bevel_stone_block(px - 3, 35, px + 4, 38, pave, 2, seed=660 + pi, wrap=True)
        cv.vline(px - 4, 32, 38, stone[0], wrap=True)
        cv.vline(px + 5, 32, 38, ink[0], wrap=True)
        cv.hline(px - 3, px + 4, 38, ink[0], wrap=True)
        # Glowing South Bollard Rune
        cv.wrap_px(px, 36, white[6])
        cv.wrap_px(px + 1, 36, teal[5])
        cv.wrap_px(px - 1, 36, blue[4])
        cv.wrap_px(px, 37, teal[4])
        cv.wrap_px(px + 1, 37, blue[3])

    # 2) Spandrel Masonry & Monumental Basalt Arch Underside (y=39..47)
    # Fill spandrel masonry first across x=0..79, y=39..47 (wrapping mod 80 at piers!)
    spandrel_courses = [
        (39, 41, 0),
        (42, 44, 5),
        (45, 47, 2),
    ]
    for sy0, sy1, x_off in spandrel_courses:
        for bx in range(0, 80, 10):
            sx = bx + x_off
            cv.bevel_stone_block(sx, sy0, sx + 8, sy1, asph, 2, seed=700 + sy0 + bx, wrap=True)
            cv.vline(sx + 9, sy0, sy1, ink[0], wrap=True)
        cv.hline(0, 79, sy1, ink[0], wrap=True)

    # Carve the Sweeping Basalt Arch Ring & Recessed Abyssal Vault (centered at x=39.5, y=49.0)
    arch_cx, arch_cy = 39.5, 49.5
    rx_in, ry_in = 24.5, 8.2
    rx_out, ry_out = 30.5, 10.6

    for y in range(39, 48):
        for x in range(8, 72):
            dx = x - arch_cx
            dy = y - arch_cy  # negative
            di = math.hypot(dx / rx_in, dy / ry_in)
            do = math.hypot(dx / rx_out, dy / ry_out)
            if di <= 1.0:
                # Inside the arch opening: deep 3D vaulted stone soffit receding
                # into dark-indigo abyssal chasm shadow + upward mana wisps
                if di > 0.86:
                    cv.set_px(x, y, ink[0])
                elif int(abs(dx)) % 7 == 0:
                    # Curved structural stone vault ribs under the bridge deck
                    cv.set_px(x, y, kuro[2] if di > 0.70 else navy[1])
                else:
                    # Deep abyssal chasm shadow + rising arcane mana mist wisps
                    if y >= 46 and (int(dx + 40) % 6 in (1, 2)):
                        cv.set_px(x, y, blue[2] if int(dx + 40) % 6 == 1 else teal[2])
                    elif y >= 44 and (x + y) % 4 == 0:
                        cv.set_px(x, y, navy[2])
                    else:
                        cv.set_px(x, y, navy[0] if y >= 45 else ink[0])
            elif di <= 1.0 and do <= 1.0:
                pass
            elif 1.0 < di and do <= 1.0:
                # Beveled radial arch voussoirs!
                ang = math.atan2(-dy, dx)
                sector = int(ang / (math.pi / 11.0))
                edge = abs((ang % (math.pi / 11.0)) - (math.pi / 22.0))
                if di < 1.09 or do > 0.94:
                    cv.set_px(x, y, ink[0])
                elif edge > (math.pi / 22.0 - 0.045):
                    cv.set_px(x, y, kuro[0])
                else:
                    shade = 4 if dx < -4 else (3 if dx < 10 else 2)
                    if sector % 2 == 1:
                        shade = max(1, shade - 1)
                    cv.set_px(x, y, pave[shade])

    # Central Sculpted Arch Keystone with Glowing Cyan Sigil (x=36..43, y=38..42)
    cv.fill_rect(36, 38, 43, 42, ink[0])
    cv.bevel_stone_block(37, 38, 42, 41, stone, 4, seed=777)
    cv.set_px(39, 39, white[6])
    cv.set_px(40, 39, teal[5])
    cv.set_px(39, 40, teal[4])
    cv.set_px(40, 40, blue[4])

    return cv


# ---------------------------------------------------------------------------
# 5. hg-in-wall-guild.png (4x3 = 64x48px)
#    Seamless 4x3 modern Hunter Association marble & brass interior wall:
#      - Strictly 0 mod 64 horizontal wrap (every horizontal feature wraps cleanly!)
#      - Clear 3/4 top wall-thickness cornice (y=0..5)
#      - Navy acoustic upper frieze (y=6..14) + brass architrave
#      - Polished coolwhite/white marble pilasters & panels (y=15..42)
#      - Illuminated Hunter Association Winged-Sword & Gate-Star Emblem
#      - Crisp sleek brass & dark-slate baseboard (y=43..47)
# ---------------------------------------------------------------------------


def build_wall_guild(pal: Palette) -> Canvas:
    cv = Canvas(64, 48, pal, bg=pal.c("white", 5))

    ink = pal.ramp("ink")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    white = pal.ramp("white")
    coolw = pal.ramp("coolwhite")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    glass = pal.ramp("glass")
    yellow = pal.ramp("yellow")

    # =======================================================================
    # 1) 3/4 TOP WALL-THICKNESS CORNICE (y=0..5, wrapping mod 64)
    # =======================================================================
    cv.hline(0, 63, 0, navy[1], wrap=True)  # Crisp architectural wall-cut top edge
    # 3/4 horizontal polished quartz-marble cornice slab (y=1..3)
    cv.hline(0, 63, 1, coolw[4], wrap=True)
    cv.hline(0, 63, 2, coolw[5], wrap=True)
    cv.hline(0, 63, 3, white[6], wrap=True)
    # Subtle 16px-periodic architectural slab joints on the 3/4 cornice top
    for jx in (0, 16, 32, 48):
        cv.wrap_px(jx, 1, coolw[2])
        cv.wrap_px(jx, 2, coolw[3])
        cv.wrap_px(jx, 3, coolw[4])
    # Brushed Gold-Brass Crown Molding Lip (y=4)
    for x in range(64):
        m = x % 16
        b_col = yellow[4] if m not in (0, 15) else yellow[3]
        if m in (3, 4, 5):
            b_col = yellow[5]
        cv.wrap_px(x, 4, b_col)
    # Recessed Cyan-Ice Architectural LED Cove Strip (y=5)
    for x in range(64):
        m = x % 8
        if m in (2, 3, 4):
            cv.wrap_px(x, 5, white[6] if m == 3 else glass[6])
        elif m in (1, 5):
            cv.wrap_px(x, 5, teal[5])
        else:
            cv.wrap_px(x, 5, teal[4])

    # =======================================================================
    # 2) NAVY ACOUSTIC UPPER FRIEZE & BRASS ARCHITRAVE (y=6..14)
    # =======================================================================
    cv.hline(0, 63, 6, navy[2], wrap=True)  # Downward glow from LED cove
    for y in range(7, 13):
        for x in range(64):
            # Vertical 2px acoustic slat micro-fluting
            if x % 2 == 0:
                col = navy[2] if y <= 8 else navy[1]
            else:
                col = navy[1] if y <= 9 else navy[0]
            cv.wrap_px(x, y, col)
    # Brass frieze trim molding at y=13 + soft shadow at y=14
    for x in range(64):
        cv.wrap_px(x, 13, yellow[4] if (x % 8) < 5 else yellow[3])
        cv.wrap_px(x, 14, coolw[1])

    # =======================================================================
    # 3) POLISHED CALACATTA MARBLE WALL FIELD & WAINSCOT (y=15..42)
    # =======================================================================
    # Base luminous polished white marble across x=0..63, y=15..42
    for y in range(15, 43):
        for x in range(64):
            # Gentle vertical light falloff from cove LED + smooth marble sheen
            if y <= 18:
                col = white[6]
            elif y <= 33:
                col = white[5] if (x + y) % 7 != 0 else coolw[5]
            else:
                col = coolw[4] if y >= 39 else coolw[5]
            cv.wrap_px(x, y, col)

    # Organic diagonal Calacatta marble veins (periodic mod 64!)
    for x in range(64):
        for y in range(15, 43):
            # Continuous periodic wave function mod 64 (2*pi*x/64)
            theta = (2.0 * math.pi * x) / 64.0
            v1 = math.sin(theta * 2.0 + y * 0.21) + 0.45 * math.cos(theta * 3.0 - y * 0.14)
            v2 = math.cos(theta * 1.0 - y * 0.19 + 1.2)
            if abs(v1 - 0.52) < 0.075:
                cv.wrap_px(x, y, coolw[3])
            elif abs(v1 - 0.52) < 0.13:
                cv.wrap_px(x, y, white[4])
            elif abs(v2 + 0.62) < 0.055:
                cv.wrap_px(x, y, coolw[3])

    # Sleek Horizontal Wainscot Chair-Rail (y=34..35)
    for x in range(64):
        cv.wrap_px(x, 34, yellow[4] if (x % 16) < 10 else yellow[3])
        cv.wrap_px(x, 35, coolw[2])

    # Left & Right Recessed Marble Architectural Panel Moldings (x=6..19 and x=45..58)
    for px0, px1 in ((6, 19), (45, 58)):
        # Upper recessed marble panel frame (y=17..32)
        cv.hline(px0, px1, 17, coolw[2])
        cv.vline(px0, 17, 32, coolw[2])
        cv.hline(px0 + 1, px1, 32, white[6])
        cv.vline(px1, 18, 32, white[6])
        # Subtle brass corner pins
        for cx, cy in ((px0 + 1, 18), (px1 - 1, 18), (px0 + 1, 31), (px1 - 1, 31)):
            cv.set_px(cx, cy, yellow[3])

        # Lower wainscot panel frame (y=37..41)
        cv.hline(px0, px1, 37, coolw[2])
        cv.vline(px0, 37, 41, coolw[2])
        cv.hline(px0 + 1, px1, 41, white[6])
        cv.vline(px1, 38, 41, white[6])

    # =======================================================================
    # 4) SEAMLESS FLUTED MARBLE & BRASS PILASTER STRADDLING x=60..63 + x=0..3
    #    (Forms one grand 8px pilaster centered across the 64px wrap seam!)
    # =======================================================================
    # Pilaster extends from frieze (y=6) down through marble body (y=42)
    pilaster_offsets = [-4, -3, -2, -1, 0, 1, 2, 3]  # wrapped mod 64 -> 60..63, 0..3
    # Shadow reveal columns just outside pilaster (dx = -5 -> x=59, dx = +4 -> x=4)
    cv.vline(59, 6, 42, coolw[2], wrap=True)
    cv.vline(4, 6, 42, coolw[1], wrap=True)

    # Upper Frieze Pilaster Piercing (y=6..14)
    for y in range(6, 15):
        for dx in pilaster_offsets:
            if y in (6, 13):
                col = yellow[5] if dx <= 0 else yellow[3]
            elif y == 14:
                col = yellow[2]
            else:
                col = navy[3] if dx in (-3, 0) else (navy[2] if dx < 2 else navy[1])
            cv.wrap_px(dx, y, col)

    # Brass Capital (y=15..17) & Brass Base Collar (y=40..42)
    for dx in pilaster_offsets:
        hi_brass = yellow[5] if dx in (-3, -2, -1) else (yellow[4] if dx <= 1 else yellow[2])
        mid_brass = yellow[4] if dx <= 0 else yellow[2]
        cv.wrap_px(dx, 15, hi_brass)
        cv.wrap_px(dx, 16, mid_brass)
        cv.wrap_px(dx, 17, coolw[2])

        cv.wrap_px(dx, 40, hi_brass)
        cv.wrap_px(dx, 41, mid_brass)
        cv.wrap_px(dx, 42, yellow[1])

    # Fluted White Marble Pilaster Shaft (y=18..39)
    shaft_profile = {
        -4: coolw[3],
        -3: white[6],   # Sunlit left arris
        -2: coolw[3],   # Flute 1 shadow
        -1: white[5],   # Central ridge
         0: white[6],   # Central ridge highlight
         1: coolw[3],   # Flute 2 shadow
         2: white[5],   # Right arris
         3: coolw[2],   # Right bevel shadow
    }
    for y in range(18, 40):
        for dx, scol in shaft_profile.items():
            if y in (34, 35):
                # Brass ring band continuing chair-rail across pilaster
                rcol = yellow[5] if dx <= -1 else (yellow[4] if dx <= 1 else yellow[2])
                if y == 35:
                    rcol = yellow[2] if dx <= 0 else yellow[1]
                cv.wrap_px(dx, y, rcol)
            else:
                cv.wrap_px(dx, y, scol)

    # =======================================================================
    # 5) CENTRAL ILLUMINATED HUNTER ASSOCIATION EMBLEM PLAQUE (x=21..43, y=16..38)
    # =======================================================================
    # Recessed marble architectural niche (x=21..43, y=16..38)
    cv.fill_rect(21, 16, 43, 38, coolw[4])
    cv.hline(21, 43, 16, coolw[2])
    cv.vline(21, 16, 38, coolw[2])
    cv.hline(22, 43, 38, white[6])
    cv.vline(43, 17, 38, white[6])

    # Backlit Cyan-Ice LED Halo behind the Association Shield (x=23..41, y=17..37)
    shield_poly_outer = [
        (25, 17), (39, 17), (41, 19), (41, 29), (32, 37), (23, 29), (23, 19)
    ]
    cv.fill_poly(shield_poly_outer, glass[5])
    for hx, hy in [(25, 17), (39, 17), (23, 24), (41, 24), (32, 37)]:
        cv.set_px(hx, hy, teal[5])

    # Beveled Gold-Brass Shield Rim (x=24..40, y=18..36)
    shield_poly_brass = [
        (26, 18), (38, 18), (40, 20), (40, 28), (32, 36), (24, 28), (24, 20)
    ]
    cv.fill_poly(shield_poly_brass, yellow[4])

    # Deep Royal-Navy Enameled Shield Field (x=25..39, y=19..34)
    shield_poly_inner = [
        (27, 19), (37, 19), (39, 21), (39, 28), (32, 34), (25, 28), (25, 21)
    ]
    cv.fill_poly(shield_poly_inner, navy[1])
    # Top-left sheen inside navy shield
    for y in range(20, 27):
        for x in range(26, 32):
            if cv.get_px(x, y) == navy[1] and (x + y) < 52:
                cv.set_px(x, y, navy[2])

    # Iconic Hunter Association Winged-Sword & Awakened Gate-Star Crest (centered at x=32)
    # Central vertical golden/white broadsword (x=32, y=20..32)
    cv.set_px(32, 20, white[6])
    for y in range(21, 31):
        cv.set_px(32, y, white[6] if y <= 26 else yellow[5])
    # Sword crossguard (y=29) & pommel (y=32)
    cv.hline(30, 34, 29, yellow[5])
    cv.set_px(32, 31, yellow[4])
    cv.set_px(32, 32, yellow[5])

    # Sweeping Golden Hunter Wings ("H"-wing silhouette, x=27..37, y=22..28)
    wing_pixels = [
        # Left wing
        (27, 22, yellow[5]), (27, 23, yellow[5]), (27, 24, yellow[4]), (27, 25, yellow[4]),
        (28, 23, yellow[5]), (28, 24, yellow[5]), (28, 25, yellow[4]), (28, 26, yellow[3]),
        (29, 25, yellow[5]), (29, 26, yellow[4]), (29, 27, yellow[3]),
        (30, 26, yellow[5]), (30, 27, yellow[4]),
        # Right wing
        (37, 22, yellow[4]), (37, 23, yellow[4]), (37, 24, yellow[3]), (37, 25, yellow[3]),
        (36, 23, yellow[4]), (36, 24, yellow[4]), (36, 25, yellow[3]), (36, 26, yellow[2]),
        (35, 25, yellow[4]), (35, 26, yellow[3]), (35, 27, yellow[2]),
        (34, 26, yellow[4]), (34, 27, yellow[3]),
    ]
    for wx, wy, wc in wing_pixels:
        cv.set_px(wx, wy, wc)

    # Glowing Cyan Gate-Core Gem at Sword Heart (x=31..33, y=25..27)
    cv.set_px(32, 26, white[6])
    cv.set_px(31, 26, teal[5])
    cv.set_px(33, 26, teal[5])
    cv.set_px(32, 25, teal[5])
    cv.set_px(32, 27, teal[4])

    # =======================================================================
    # 6) CRISP SLEEK BRASS & DARK-SLATE BASEBOARD (y=43..47, wrapping mod 64)
    # =======================================================================
    for x in range(64):
        in_pilaster = (x <= 4) or (x >= 59)
        cv.wrap_px(x, 43, yellow[5] if in_pilaster else yellow[4])
        cv.wrap_px(x, 44, steel[2] if in_pilaster else kuro[2])
        cv.wrap_px(x, 45, kuro[2] if in_pilaster else navy[0])
        cv.wrap_px(x, 46, kuro[1])
        cv.wrap_px(x, 47, kuro[0])  # Grounded floor-junction shadow (zero #000000!)

    # Subtle pilaster plinth vertical bevels on baseboard
    cv.vline(59, 43, 46, yellow[2], wrap=True)
    cv.vline(4, 43, 46, kuro[0], wrap=True)

    return cv


# ---------------------------------------------------------------------------
# 6. hg-in-wall-dungeon.png (4x3 = 64x48px)
#    Seamless 4x3 subterranean Mana-Cavern obsidian ashlar wall:
#      - Strictly 0 mod 64 horizontal wrap (every stone course & cornice wraps!)
#      - Clear 3/4 stone cornice top (y=0..5)
#      - Obsidian/basalt ashlar dressed blocks + seamless buttress rib (y=6..42)
#      - Branching glowing cyan mana-crystal vein fissure (x=9..33)
#      - Forged wrought-iron wall sconce with roaring mana flame (x=45..54)
#      - Crisp carved obsidian plinth baseboard (y=43..47)
# ---------------------------------------------------------------------------


def build_wall_dungeon(pal: Palette) -> Canvas:
    cv = Canvas(64, 48, pal, bg=pal.c("kuro", 1))

    ink = pal.ramp("ink")
    asph = pal.ramp("asphalt")
    pave = pal.ramp("pavement")
    stone = pal.ramp("stone")
    kuro = pal.ramp("kuro")
    steel = pal.ramp("steel")
    navy = pal.ramp("navy")
    blue = pal.ramp("blue")
    teal = pal.ramp("teal")
    tile = pal.ramp("tile")
    glass = pal.ramp("glass")
    coolw = pal.ramp("coolwhite")
    white = pal.ramp("white")

    # =======================================================================
    # 1) 3/4 STONE CORNICE TOP (y=0..5, wrapping mod 64)
    # =======================================================================
    cv.hline(0, 63, 0, ink[0], wrap=True)
    # 4 heavy 16px-wide carved obsidian/basalt cornice capstones (mod 64 seamless!)
    for bx in range(0, 64, 16):
        shade = 3 if (bx // 16) % 2 == 0 else 2
        cv.bevel_stone_block(bx, 1, bx + 14, 3, kuro, shade, seed=800 + bx, wrap=True)
        cv.vline(bx + 15, 1, 4, ink[0], wrap=True)
    # Projecting beveled stone cornice lip at y=4 + deep undercut shadow at y=5
    for x in range(64):
        lip = kuro[5] if (x % 16) not in (14, 15) else kuro[2]
        # Cyan glow tint on cornice lip above vein (x=12..28) & sconce (x=45..54)
        if 14 <= x <= 26 or 46 <= x <= 53:
            lip = tile[4] if (x % 16) != 15 else kuro[3]
        cv.wrap_px(x, 4, lip)
        cv.wrap_px(x, 5, ink[0])

    # Subtle glowing mana dust seam on 3/4 cornice top right above the crystal fissure
    for x in range(13, 23):
        if x % 3 != 0:
            cv.wrap_px(x, 2, teal[2] if x not in (16, 17) else teal[4])

    # =======================================================================
    # 2) OBSIDIAN ASHLAR DRESSED BLOCK COURSES (y=6..42, wrapping mod 64!)
    # =======================================================================
    # Every course partitions 64px cleanly so blocks crossing x=63->0 wrap seamlessly!
    ashlar_courses = [
        (6, 14, [0, 16, 30, 48]),     # 4 blocks per 64px
        (15, 23, [8, 22, 40, 54]),    # Staggered mod 64!
        (24, 32, [2, 18, 34, 50]),    # Staggered mod 64!
        (33, 42, [10, 26, 42, 56]),   # Staggered mod 64!
    ]
    for ci, (cy0, cy1, joints) in enumerate(ashlar_courses):
        n_b = len(joints)
        for bi in range(n_b):
            jx0 = joints[bi]
            jx1 = joints[(bi + 1) % n_b]
            width = (jx1 - jx0) % 64
            ramp_choice = kuro if (ci + bi) % 2 == 0 else asph
            base_tone = 2 if (ci + bi) % 3 != 0 else 3
            cv.bevel_stone_block(
                jx0,
                cy0,
                jx0 + width - 2,
                cy1 - 1,
                ramp_choice,
                base_tone,
                seed=850 + ci * 17 + bi,
                wrap=True,
                mortar=ink[0],
            )
            # Vertical mortar joint
            cv.vline(jx0 + width - 1, cy0, cy1, ink[0], wrap=True)
        # Horizontal mortar joint
        cv.hline(0, 63, cy1, ink[0], wrap=True)

    # =======================================================================
    # 3) SEAMLESS OBSIDIAN RIB-BUTTRESS STRADDLING x=60..63 + x=0..3 (8px wide)
    # =======================================================================
    cv.vline(59, 6, 42, ink[0], wrap=True)
    cv.vline(4, 6, 42, ink[0], wrap=True)
    buttress_profile = {
        -4: kuro[1],
        -3: kuro[4],   # Left beveled arris
        -2: kuro[3],
        -1: navy[1],   # Recessed carved arcane rune groove
         0: kuro[0],
         1: kuro[3],
         2: kuro[2],
         3: kuro[0],
    }
    for y in range(6, 43):
        for dx, bcol in buttress_profile.items():
            # Glowing rune dashes inside the buttress groove
            if dx == -1 and (y % 8) in (2, 3, 4):
                bcol = teal[3] if (y % 8) == 3 else blue[3]
            cv.wrap_px(dx, y, bcol)

    # Riveted Wrought-Iron Reinforcement Clamp Bands on Buttress (y=13..15 & y=31..33)
    for by in (13, 31):
        for dx in range(-4, 4):
            cv.wrap_px(dx, by, steel[3] if dx <= 0 else kuro[3])
            cv.wrap_px(dx, by + 1, kuro[2] if dx <= 0 else kuro[1])
            cv.wrap_px(dx, by + 2, ink[0])
        cv.wrap_px(-2, by, coolw[4])
        cv.wrap_px(1, by, steel[4])

    # =======================================================================
    # 4) RADIAL AMBIENT LIGHT WASH AROUND CRYSTAL FISSURE & SCONCE
    # =======================================================================
    # Subtle subsurface cobalt-cyan rock rim illumination on stone bevels only
    glow_sources = [
        (19.0, 23.0, 9.5, tile[2], navy[1]),    # Crystal vein mid glow
        (23.0, 36.0, 7.5, tile[2], navy[1]),    # Crystal vein lower glow
        (49.5, 19.0, 10.0, tile[2], navy[1]),   # Torch sconce azure glow
    ]
    for gcx, gcy, gr, c_near, c_far in glow_sources:
        for y in range(6, 43):
            for x in range(5, 59):
                cur = cv.get_px(x, y)
                if cur == ink[0]:
                    continue  # Preserve crisp dark mortar lines!
                d = math.hypot(x - gcx, y - gcy)
                if d < gr:
                    if d < gr * 0.55 and cur in (kuro[3], kuro[4], asph[3], asph[4]):
                        cv.set_px(x, y, tile[3])
                    elif d < gr * 0.72 and cur in (kuro[3], asph[3]):
                        cv.set_px(x, y, c_near)
                    elif d < gr * 0.45 and cur in (kuro[1], asph[1]):
                        cv.set_px(x, y, c_far)

    # =======================================================================
    # 5) GLOWING CYAN MANA-CRYSTAL VEIN FISSURE (x=9..33, y=8..42)
    # =======================================================================
    main_vein = [
        (13, 8), (14, 9), (15, 11), (16, 13), (17, 15), (18, 17),
        (19, 19), (19, 21), (20, 23), (21, 25), (21, 27), (22, 29),
        (23, 31), (23, 33), (24, 35), (24, 37), (23, 39), (23, 41), (23, 42),
    ]
    branch_upper = [(19, 20), (21, 18), (23, 17), (25, 15), (27, 13), (29, 11), (30, 10)]
    branch_lower = [(20, 26), (18, 28), (16, 30), (14, 32), (13, 34), (12, 36)]

    # Carve dark tectonic crack & cyan inner rim first
    for path, thickness in ((main_vein, 2), (branch_upper, 1), (branch_lower, 1)):
        for i in range(len(path) - 1):
            x0, y0 = path[i]
            x1, y1 = path[i + 1]
            # Outer cobalt-teal fissure glow rim
            cv.line(x0 - 1, y0, x1 - 1, y1, blue[3])
            cv.line(x0 + thickness, y0, x1 + thickness, y1, navy[2])
            # Core glowing mana stream
            cv.line(x0, y0, x1, y1, teal[4])
            if thickness == 2:
                cv.line(x0 + 1, y0, x1 + 1, y1, teal[3])

    # Sculpted Faceted Raw Cyan Mana-Crystal Clusters erupting along the fissure!
    crystal_clusters = [
        # (cx, cy, dx_tip, dy_tip, size)
        (16, 14, -2, -2, 2),
        (20, 22, 3, -2, 3),
        (26, 14, 2, -2, 2),
        (15, 31, -2, -1, 2),
        (23, 33, 3, -2, 3),
    ]
    for ccx, ccy, dtx, dty, csz in crystal_clusters:
        # Faceted prism shard body
        cv.line(ccx, ccy, ccx + dtx, ccy + dty, teal[5])
        cv.line(ccx, ccy + 1, ccx + dtx, ccy + dty + 1, teal[3])
        cv.set_px(ccx + dtx, ccy + dty, white[6])  # Razor-sharp specular prism tip!
        cv.set_px(ccx, ccy, glass[6])
        if csz >= 3:
            cv.set_px(ccx + (1 if dtx > 0 else -1), ccy, white[6])
            cv.set_px(ccx + dtx, ccy + dty - 1, glass[5])

    # =======================================================================
    # 6) FORGED WROUGHT-IRON WALL SCONCE & ROARING MANA TORCH (x=45..54, y=11..35)
    # =======================================================================
    sx = 49
    # Iron diamond/shield backplate bolted to the ashlar wall (x=47..51, y=24..34)
    cv.fill_rect(48, 24, 50, 33, kuro[1])
    cv.vline(47, 26, 31, kuro[0])
    cv.vline(51, 26, 31, ink[0])
    cv.set_px(49, 25, steel[4])  # Top rivet
    cv.set_px(49, 32, steel[3])  # Bottom rivet
    cv.set_px(49, 34, ink[0])

    # Curved bracket arm & spiked wrought-iron cresset basket (x=45..53, y=21..26)
    cv.hline(45, 53, 22, steel[4])
    cv.set_px(45, 21, steel[5])  # Left basket spike
    cv.set_px(49, 21, coolw[5])  # Center basket spike catching flame light
    cv.set_px(53, 21, steel[3])  # Right basket spike
    cv.fill_rect(46, 23, 52, 25, kuro[1])
    # Glowing mana coals visible between cresset bars!
    cv.set_px(47, 23, teal[4])
    cv.set_px(49, 23, white[6])
    cv.set_px(51, 23, blue[4])
    cv.vline(48, 22, 25, kuro[2])
    cv.vline(50, 22, 25, kuro[0])
    cv.hline(46, 52, 26, ink[0])

    # Roaring Azure-Cyan Mana Flame in Sconce (y=11..21)
    paint_soulfire_tongue(cv, 49, 21, 10, 3, pal, lean=0, seed=91)
    paint_soulfire_tongue(cv, 47, 21, 7, 2, pal, lean=-1, seed=92)
    paint_soulfire_tongue(cv, 51, 21, 7, 2, pal, lean=1, seed=93)
    cv.set_px(48, 10, teal[4])
    cv.set_px(51, 12, blue[4])

    # =======================================================================
    # 7) CRISP CARVED OBSIDIAN PLINTH BASEBOARD (y=43..47, wrapping mod 64!)
    # =======================================================================
    # Top beveled plinth ledge at y=43
    for x in range(64):
        in_buttress = (x <= 4) or (x >= 59)
        ledge_c = kuro[5] if in_buttress else kuro[4]
        if 20 <= x <= 26:
            ledge_c = teal[3] if x in (22, 23, 24) else tile[4]
        cv.wrap_px(x, 43, ledge_c)

    # Heavy battered basalt foot-course blocks (y=44..46, wrapping mod 64!)
    for bx in range(0, 64, 16):
        cv.bevel_stone_block(bx + 2, 44, bx + 16, 46, kuro, 2, seed=950 + bx, wrap=True, mortar=ink[0])
        cv.vline(bx + 1, 43, 46, ink[0], wrap=True)

    # Small faceted mana-crystal sprout tucked at the base of the vein (x=21..25, y=42..46)
    cv.line(23, 46, 22, 42, teal[5])
    cv.line(24, 46, 25, 43, teal[4])
    cv.set_px(22, 42, white[6])
    cv.set_px(25, 43, glass[6])
    cv.set_px(23, 45, teal[5])

    # Crisp grounded cavern floor-meet shadow line (y=47, zero #000000!)
    cv.hline(0, 63, 47, ink[0], wrap=True)

    return cv


# ---------------------------------------------------------------------------
# Horizontal Seamless Continuity Check (for 0 mod 64 walls & mod 80 bridge)
# ---------------------------------------------------------------------------


def verify_horizontal_wrap(cv: Canvas, name: str) -> None:
    """
    Ensures x=0 and x=w-1 have no accidental un-wrapped discontinuities
    (e.g., blank alpha gaps or extreme unintended luminance cliffs across seam).
    """
    for y in range(cv.h):
        left_px = cv.get_px(0, y)
        right_px = cv.get_px(cv.w - 1, y)
        if (left_px[3] == 0) != (right_px[3] == 0):
            raise AssertionError(
                f"{name}: alpha mismatch across horizontal seam at y={y}: "
                f"left={left_px}, right={right_px}"
            )


# ---------------------------------------------------------------------------
# Entry Point
# ---------------------------------------------------------------------------


def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "hunter-gate.json"
    default_out = repo_root / "tiledata" / "hunter-gate" / "ogv2-w12" / "_stage_g17"

    parser = argparse.ArgumentParser(description="Generate G17 hunter-gate Gold Standard sprites.")
    parser.add_argument("--palette", type=Path, default=default_palette)
    parser.add_argument("--out", type=Path, default=default_out)
    args = parser.parse_args()

    pal = Palette(args.palette)
    out_dir: Path = args.out
    out_dir.mkdir(parents=True, exist_ok=True)

    jobs = [
        ("hg-dng-iron-portcullis.png", build_iron_portcullis(pal), False, False),
        ("hg-dng-blue-flame-brazier.png", build_blue_flame_brazier(pal), False, False),
        ("hg-dng-fallen-hunter-gear.png", build_fallen_hunter_gear(pal), False, False),
        ("hg-dng-abyss-bridge-h.png", build_abyss_bridge_h(pal), False, True),
        ("hg-in-wall-guild.png", build_wall_guild(pal), True, True),
        ("hg-in-wall-dungeon.png", build_wall_dungeon(pal), True, True),
    ]

    for filename, canvas, full_opaque, check_wrap in jobs:
        if check_wrap:
            verify_horizontal_wrap(canvas, filename)
        target = out_dir / filename
        canvas.save(target, require_full_opaque=full_opaque)
        print(f"[G17] Saved {filename} ({canvas.w}x{canvas.h}) -> {target}")


if __name__ == "__main__":
    main()
