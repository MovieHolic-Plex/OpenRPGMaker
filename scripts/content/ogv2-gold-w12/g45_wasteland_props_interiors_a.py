#!/usr/bin/env python3
"""
Gold-Standard Wasteland-Ruins Wave 1+2 Object Generator — Worker G45
Sprites authored (6):
  1. wl-w12-fuel-tank-skid.png      (64x48, 4x3) — Rusted diesel storage tank skid & glass-cylinder hand pump
  2. wl-w12-dead-joshua-cactus.png  (48x48, 3x3) — Bleached Joshua tree skeleton, sandstone cairn, horned skull & sign
  3. wl-w12-in-bunker-wall.png      (64x48, 4x3) — Mod-64 seamless bunker bulkhead wall with hazard pipe, lamp & gauge
  4. wl-w12-in-shanty-wall.png      (64x48, 4x3) — Mod-64 seamless shanty corrugated tin/plywood wall, map & bare bulb
  5. wl-w12-in-hydroponics-rack.png (64x48, 4x3) — 3-tier Vault UV/LED hydroponics grow rack & nutrient reservoir pump
  6. wl-w12-in-weapon-mod-bench.png (64x32, 4x2) — Gunsmith wood/steel workbench, pegboard, vise rifle & welding rig

Strict object-gen-v2 rules enforced:
  - Locked palette ONLY (wasteland-ruins.json, pv=0)
  - Binary alpha ONLY (0 or 255, av=0)
  - ZERO pure black (#000000)
  - Material-colored [0] soft contours (never uniform rectangular black boxes)
  - Unmistakable 3/4 top-down geometry (30-40% visible horizontal top planes)
"""

from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

from PIL import Image

RGBA = Tuple[int, int, int, int]
RGB = Tuple[int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)

ROOT_DIR = Path(__file__).resolve().parents[3]
DEFAULT_PALETTE_PATH = ROOT_DIR / "harness" / "object-gen-v2" / "palettes" / "wasteland-ruins.json"
DEFAULT_STAGE_DIR = ROOT_DIR / "tiledata" / "wasteland-ruins" / "ogv2-w12" / "_stage_g45"


def hex_to_rgba(hex_str: str) -> RGBA:
    s = hex_str.strip().lstrip("#")
    if len(s) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


class PaletteBank:
    """Locked palette accessor backed strictly by wasteland-ruins.json."""

    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: Dict[str, List[RGBA]] = {}
        self.allowed_rgb: Set[RGB] = set()
        for name, hex_list in raw["ramps"].items():
            conv = [hex_to_rgba(h) for h in hex_list]
            for c in conv:
                if (c[0], c[1], c[2]) == (0, 0, 0):
                    raise ValueError(f"Pure black detected in ramp {name}")
                self.allowed_rgb.add((c[0], c[1], c[2]))
            self.ramps[name] = conv

        # Semantic aliases mapped strictly to existing fable-city ramps
        self.ramps["terracotta"] = self.ramps["brick"]
        self.ramps["rust"] = self.ramps["rooftile"]
        self.ramps["oxide"] = self.ramps["aka"]
        self.ramps["tan"] = self.ramps["straw"]
        self.ramps["slate"] = self.ramps["kawara"]
        self.ramps["tin"] = self.ramps["ibushi"]
        self.ramps["purple"] = self.ramps["pavement"]

    def c(self, ramp: str, idx: int) -> RGBA:
        arr = self.ramps[ramp]
        clamped = max(0, min(len(arr) - 1, idx))
        return arr[clamped]

    def ramp(self, name: str) -> List[RGBA]:
        return self.ramps[name]


class PixelCanvas:
    """Crisp integer RGBA pixel buffer with bounded/toroidal helpers."""

    def __init__(self, w: int, h: int, wrap_x: bool = False) -> None:
        self.w = w
        self.h = h
        self.wrap_x = wrap_x
        self.buf: List[List[RGBA]] = [[TRANSPARENT for _ in range(w)] for _ in range(h)]

    def _norm_x(self, x: int) -> Optional[int]:
        if self.wrap_x:
            return x % self.w
        if 0 <= x < self.w:
            return x
        return None

    def px(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        self.buf[y][nx] = color

    def px_if_empty(self, x: int, y: int, color: RGBA) -> None:
        if not (0 <= y < self.h):
            return
        nx = self._norm_x(x)
        if nx is None:
            return
        if self.buf[y][nx][3] == 0:
            self.buf[y][nx] = color

    def get(self, x: int, y: int) -> RGBA:
        if not (0 <= y < self.h):
            return TRANSPARENT
        nx = self._norm_x(x)
        if nx is None:
            return TRANSPARENT
        return self.buf[y][nx]

    def hline(self, x0: int, x1: int, y: int, color: RGBA) -> None:
        if x1 < x0:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: RGBA) -> None:
        if y1 < y0:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        if x1 < x0:
            x0, x1 = x1, x0
        if y1 < y0:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)

    def line(self, x0: int, y0: int, x1: int, y1: int, color: RGBA) -> None:
        """Integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx, cy = x0, y0
        while True:
            self.px(cx, cy, color)
            if cx == x1 and cy == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx += sx
            if e2 <= dx:
                err += dx
                cy += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color: RGBA) -> None:
        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, color)

    def points(self, pts: Iterable[Tuple[int, int]], color: RGBA) -> None:
        for x, y in pts:
            self.px(x, y, color)

    def stamp_pattern(
        self,
        x0: int,
        y0: int,
        rows: Sequence[str],
        legend: Dict[str, Optional[RGBA]],
    ) -> None:
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch == "." or ch == " ":
                    continue
                col = legend.get(ch)
                if col is not None:
                    self.px(x0 + dx, y0 + dy, col)

    def to_image(self, pal: PaletteBank) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), TRANSPARENT)
        flat: List[RGBA] = []
        for y in range(self.h):
            for x in range(self.w):
                px = self.buf[y][x]
                a = px[3]
                if a not in (0, 255):
                    raise AssertionError(f"Alpha violation at ({x},{y}): {px}")
                if a == 255:
                    rgb = (px[0], px[1], px[2])
                    if rgb == (0, 0, 0):
                        raise AssertionError(f"Pure black violation at ({x},{y})")
                    if rgb not in pal.allowed_rgb:
                        raise AssertionError(f"Palette violation at ({x},{y}): {rgb}")
                flat.append(px)
        img.putdata(flat)
        return img


def det_hash(x: int, y: int, seed: int = 0) -> int:
    """Deterministic pixel coordinate hash for organic rust/bark/grain micro-clusters."""
    h = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    h = ((h ^ (h >> 13)) * 1274126177) & 0xFFFFFFFF
    return (h ^ (h >> 16)) & 0xFFFFFFFF


# ==============================================================================
# 1. wl-w12-fuel-tank-skid.png (64x48, 4x3)
#    녹슨 경유 저장 탱크와 수동 펌프
# ==============================================================================
def build_fuel_tank_skid(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    ib = pal.ramp("ibushi")
    br = pal.ramp("brick")
    rt = pal.ramp("rooftile")
    rd = pal.ramp("red")
    orng = pal.ramp("orange")
    yl = pal.ramp("yellow")
    gl = pal.ramp("glass")
    wh = pal.ramp("white")
    cr = pal.ramp("cream")
    dw = pal.ramp("darkwood")
    wd = pal.ramp("wood")

    # --- A. Grounded contact shadow & dark diesel spill puddle (y=41..47) ---
    cv.ellipse_fill(25.0, 44.2, 23.5, 2.8, ku[0])
    cv.ellipse_fill(49.5, 44.0, 11.8, 2.6, ku[0])
    cv.hline(5, 59, 45, ku[0])
    cv.hline(8, 56, 46, ku[0])
    # Oil/diesel stain under pump & valve
    for ox, oy in [
        (42, 45), (43, 45), (44, 45), (45, 45), (46, 45), (47, 45),
        (43, 46), (44, 46), (45, 46), (46, 46), (47, 46), (48, 46),
        (44, 47), (45, 47), (46, 47),
    ]:
        cv.px(ox, oy, dw[1])
    cv.px(45, 45, dw[2])

    # --- B. Heavy I-Beam Steel Skid Frame (x=2..61, y=36..44) ---
    # Rear skid rail (partially visible in 3/4 depth at y=35..38)
    cv.hline(5, 58, 35, st[0])
    cv.hline(5, 58, 36, st[3])
    cv.hline(5, 58, 37, st[1])
    # Cross-beams connecting front and rear skid runners in 3/4 perspective
    for cx in (8, 22, 36, 51):
        cv.line(cx, 36, cx - 2, 40, st[3])
        cv.line(cx + 1, 36, cx - 1, 40, st[4])
        cv.line(cx + 2, 36, cx, 40, st[1])

    # Front heavy I-beam runner: 3/4 top flange (y=39..40), recessed web (y=41..42), bottom flange (y=43..44)
    cv.hline(3, 60, 38, st[0])
    for x in range(3, 61):
        h = det_hash(x // 2, 39, 11) % 7
        top_c = br[3] if h == 0 else (st[5] if x < 38 else st[4])
        mid_c = br[2] if h in (0, 1) else st[3]
        web_c = dw[2] if h == 0 else ku[2]
        bot_c = br[2] if h == 1 else st[2]
        cv.px(x, 39, top_c)
        cv.px(x, 40, mid_c)
        cv.px(x, 41, web_c)
        cv.px(x, 42, ku[1])
        cv.px(x, 43, bot_c)
        cv.px(x, 44, st[0])

    # Left & right bevelled skid noses + front tow shackles
    for sx, dir_s in ((2, -1), (61, 1)):
        cv.vline(sx, 39, 43, st[0])
    # Tow shackle ring on left front I-beam end
    cv.px(1, 40, st[0])
    cv.px(1, 41, st[4])
    cv.px(1, 42, st[2])
    cv.px(2, 41, ku[1])
    cv.px(61, 40, st[3])
    cv.px(61, 41, st[2])
    cv.px(62, 41, st[0])
    cv.px(62, 42, st[0])

    # Rivets & rust streaks along front I-beam web
    for rx in range(6, 59, 6):
        cv.px(rx, 41, st[4])
        cv.px(rx + 1, 42, ku[0])

    # --- C. Steel Cradle Saddles Supporting Cylinder (x=9..15 & x=31..37, y=29..39) ---
    for sx0 in (9, 31):
        for dx in range(7):
            x = sx0 + dx
            for y in range(30, 39):
                if dx == 0 or dx == 6:
                    cv.px(x, y, st[0])
                elif dx == 1:
                    cv.px(x, y, st[4] if y < 35 else st[3])
                elif dx == 5:
                    cv.px(x, y, st[1])
                else:
                    cv.px(x, y, st[2] if (y + dx) % 3 else br[2])
        # Diagonal gusset braces on left and right of each cradle
        cv.line(sx0 - 2, 38, sx0, 33, st[3])
        cv.line(sx0 - 3, 38, sx0, 32, st[0])
        cv.line(sx0 + 8, 38, sx0 + 6, 33, st[2])
        cv.line(sx0 + 9, 38, sx0 + 6, 32, st[0])
        # Anchor bolts on skid top flange
        cv.px(sx0 + 1, 39, st[6])
        cv.px(sx0 + 5, 39, st[5])

    # --- D. Heavy Horizontal Cylindrical Rusted Diesel Storage Tank (x=3..43, y=6..34) ---
    # Cylinder spans y=6..34 (height 29px, center cy=20.0, ry=14.0).
    # In 3/4 view:
    #   y=6..16 (top 38%) = broad sunlit horizontal upper deck of cylinder!
    #   Left cap (x=3..9) = sunlit rounded convex dome end.
    #   Right cap (x=37..43) = foreshortened 3/4 elliptical end-cap showing cylinder cross-section!
    cy = 20.0
    ry = 14.0
    for y in range(6, 35):
        dy_norm = (y - cy) / ry
        chord = math.sqrt(max(0.0, 1.0 - dy_norm * dy_norm))
        x_left = int(round(8.0 - 4.8 * chord))
        x_right = int(round(38.5 + 4.5 * chord))

        # Base cylindrical tone from 3/4 top-left lighting
        if y == 6:
            base_idx = 0
        elif y <= 8:
            base_idx = 5
        elif y <= 11:
            base_idx = 6 if y in (9, 10) else 5
        elif y <= 15:
            base_idx = 4
        elif y <= 20:
            base_idx = 3
        elif y <= 26:
            base_idx = 2
        elif y <= 32:
            base_idx = 1
        else:
            base_idx = 0

        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 6 or y == 34:
                # Material-colored contour: rust contour where rusted, steel[0] elsewhere
                is_rust_edge = (det_hash(x // 3, y // 3, 5) % 4 == 0) and y > 14
                cv.px(x, y, br[0] if is_rust_edge else st[0])
                continue

            # Subtle left dome highlight
            tone = base_idx
            if x < x_left + 3 and 8 <= y <= 24:
                tone = min(6, tone + 1)

            # Cohesive multi-pixel rust & oxidation patches (2-5px clusters, not 1px noise)
            rx_cell = (x + (y // 3)) // 4
            ry_cell = y // 3
            rh = det_hash(rx_cell, ry_cell, 99) % 16
            fine = det_hash(x, y, 31) % 5

            # Heavy rust zones: around lower seam (y>=25), under hatch (x=15..22, y=12..16), left weld (x=10..13)
            rust_level = 0
            if (11 <= x <= 14 and 21 <= y <= 32) or (33 <= x <= 37 and 23 <= y <= 33):
                rust_level = 2
            elif y >= 27 and rh < 9:
                rust_level = 2 if fine < 3 else 1
            elif rh < 3 and 11 <= y <= 30:
                rust_level = 1
            elif 17 <= x <= 20 and 11 <= y <= 15 and fine < 3:
                rust_level = 1

            if rust_level == 2:
                r_idx = max(1, min(5, tone - 1))
                col = br[r_idx] if (x + y) % 2 == 0 else rt[max(1, min(5, r_idx))]
            elif rust_level == 1:
                col = rt[max(2, min(5, tone))] if tone >= 3 else br[max(1, tone)]
            else:
                # Weathered steel + ibushi gunmetal variation
                if tone == 6 and (x % 5 == 0):
                    col = st[5]
                elif (rx_cell + ry_cell) % 3 == 0 and 2 <= tone <= 5:
                    col = ib[tone + 1]
                else:
                    col = st[tone]
            cv.px(x, y, col)

    # Foreshortened 3/4 elliptical right end-cap dish (center x=39.2, y=20.0, rx=3.8, ry=13.2)
    for y in range(7, 34):
        dy_n = (y - 20.0) / 13.2
        if abs(dy_n) > 1.0:
            continue
        half_w = 3.6 * math.sqrt(max(0.0, 1.0 - dy_n * dy_n))
        xl = int(round(39.0 - half_w))
        xr = int(round(39.2 + half_w))
        for x in range(xl, xr + 1):
            if x == xl:
                # Chime rim bevel separating cylinder barrel from recessed end dish
                cv.px(x, y, st[5] if y < 18 else st[3])
            elif x == xr:
                cv.px(x, y, st[0])
            elif x == xl + 1:
                cv.px(x, y, st[1] if y < 26 else ku[1])
            else:
                # Shaded dished steel end-cap with rust patch near bottom pipe outlet
                if y > 24 and (x + y) % 2 == 0:
                    cv.px(x, y, br[2])
                elif y < 14:
                    cv.px(x, y, st[3])
                else:
                    cv.px(x, y, st[2] if x < xr - 1 else st[1])

    # Horizontal longitudinal weld seam at y=22 across tank body
    for x in range(6, 36):
        if x % 3 != 0:
            cv.px(x, 23, st[2] if x % 2 == 0 else br[2])
        if x % 4 == 0:
            cv.px(x, 24, st[4])

    # Three raised riveted circumferential steel bands (following elliptical curve!)
    for bx in (11, 24, 35):
        for y in range(6, 35):
            dy_n = (y - 20.0) / 14.0
            curve_shift = int(round(-1.6 * (1.0 - math.sqrt(max(0.0, 1.0 - dy_n * dy_n)))))
            rx = bx + curve_shift
            if y == 6 or y == 34:
                cv.px(rx, y, st[0])
                cv.px(rx + 1, y, st[0])
            else:
                band_lit = st[6] if y <= 11 else (st[4] if y <= 19 else (st[2] if y <= 28 else st[1]))
                band_shd = st[3] if y <= 13 else (st[1] if y <= 26 else ku[1])
                cv.px(rx, y, band_lit)
                cv.px(rx + 1, y, band_shd)
                # Rivet heads along band
                if y in (8, 12, 16, 20, 25, 30):
                    cv.px(rx, y, wh[5] if y <= 14 else st[5])
                    cv.px(rx + 1, y, st[0] if y > 20 else st[2])

    # --- E. Top 3/4 Manhole Hatch, Breather Vent & Dipstick Cap (y=2..12) ---
    # Raised elliptical manhole neck & bolted lid at x=14..22, y=4..11
    cv.ellipse_fill(18.0, 8.2, 4.6, 2.8, st[0])
    cv.ellipse_fill(18.0, 7.6, 4.2, 2.3, st[2])
    cv.ellipse_fill(18.0, 6.8, 3.8, 1.9, st[5])
    cv.hline(16, 20, 6, st[6])
    # Hatch bolts & hinge bar
    for hx, hy in ((15, 6), (18, 5), (21, 6), (15, 8), (18, 9), (21, 8)):
        cv.px(hx, hy, st[1])
    cv.rect(17, 4, 19, 5, st[3])
    cv.px(18, 4, st[6])
    # Rust streak dripping from hatch collar
    cv.px(16, 10, br[3])
    cv.px(17, 11, rt[3])
    cv.px(17, 12, rt[4])

    # Pressure breather goose-neck vent pipe (x=27..30, y=2..9)
    cv.vline(28, 3, 8, st[4])
    cv.vline(29, 3, 8, st[1])
    cv.vline(27, 4, 8, st[0])
    cv.hline(26, 30, 2, st[0])
    cv.hline(27, 29, 2, st[5])
    cv.hline(26, 30, 3, st[3])
    cv.px(26, 4, st[0])
    cv.px(30, 4, st[0])
    # Base flange on top of cylinder
    cv.hline(27, 30, 9, st[2])
    cv.px(28, 8, st[6])

    # Brass dipstick filler plug on left-top crown (x=7..9, y=6..8)
    cv.rect(7, 6, 9, 7, yl[3])
    cv.px(8, 6, yl[5])
    cv.px(7, 8, br[1])
    cv.px(9, 8, br[1])

    # --- F. "DIESEL" Stencil Plate & Flame Hazard Diamond on Front-Upper Belly ---
    # White/cream weathered stencil backing (x=14..22, y=15..20)
    cv.rect(14, 15, 22, 20, ku[2])
    cv.rect(15, 16, 21, 19, cr[4])
    cv.px(15, 16, cr[5])
    cv.px(21, 19, cr[2])
    # Crisp micro-glyph suggestion for "DSL" / fuel stencil in dark ink
    for gx, gy in (
        (16, 17), (16, 18), (17, 17), (17, 18),
        (19, 17), (18, 18),
        (20, 17), (20, 18),
    ):
        cv.px(gx, gy, ku[0])

    # NFPA / Hazmat Flame Diamond (center x=29, y=17, radius 4)
    diamond_rows = [
        "...k...",
        "..kRk..",
        ".kRYRk.",
        "kRYWYRk",
        ".kRYRk.",
        "..kRk..",
        "...k...",
    ]
    cv.stamp_pattern(
        26,
        14,
        diamond_rows,
        {"k": br[0], "R": rd[3], "Y": orng[4], "W": yl[5]},
    )

    # --- G. Feed Pipe + Brass Shutoff Valve from Tank to Pump (x=40..48, y=28..33) ---
    cv.hline(40, 48, 29, st[0])
    cv.hline(40, 48, 30, st[4])
    cv.hline(40, 48, 31, st[2])
    cv.hline(40, 48, 32, st[0])
    # Brass gate valve & tiny red handwheel at x=43..45, y=26..30
    cv.rect(43, 28, 45, 31, yl[3])
    cv.px(44, 28, yl[5])
    cv.px(44, 27, st[2])
    cv.hline(42, 46, 26, rd[3])
    cv.px(43, 26, rd[5])
    cv.px(45, 26, rd[2])

    # --- H. Vintage Glass-Cylinder Hand-Crank Fuel Dispenser Pump (x=47..57, y=3..39) ---
    # 1. Domed red metal pump bonnet at top (x=48..55, y=3..8) with 3/4 top cap
    bonnet_rows = [
        "..rrrr..",
        ".rRRRRr.",
        "rRHHMMMr",
        "rRMMMMdr",
        "rrrrrrrr",
    ]
    cv.stamp_pattern(
        48,
        3,
        bonnet_rows,
        {"r": rd[0], "R": rd[3], "H": rd[5], "M": rd[4], "d": rd[2]},
    )
    # Brass finial knob on top of pump dome
    cv.px(51, 2, yl[5])
    cv.px(52, 2, yl[3])

    # 2. Visible-measure Glass Fuel Cylinder (x=48..55, y=8..18)
    # Filled from y=12..17 with glowing golden-amber diesel + 3/4 elliptical meniscus at y=12!
    for y in range(8, 19):
        for x in range(48, 56):
            if x in (48, 55):
                # Protective steel tie-rods flanking glass cylinder
                cv.px(x, y, st[4] if x == 48 else st[1])
            elif x == 49:
                # Bright left glass specular reflection
                cv.px(x, y, gl[6] if y < 12 else yl[5])
            elif x == 54:
                # Shaded right glass edge
                cv.px(x, y, gl[2] if y < 12 else orng[2])
            else:
                if y < 12:
                    # Upper empty glass chamber showing sky/sky-blue refraction
                    cv.px(x, y, gl[4] if x == 50 else gl[3])
                elif y == 12:
                    # 3/4 amber diesel top meniscus!
                    cv.px(x, y, yl[5] if x in (50, 51, 52) else yl[4])
                else:
                    # Rich golden-amber diesel fuel column
                    cv.px(x, y, yl[4] if x <= 51 else (orng[4] if x == 52 else orng[3]))
        # Gallon graduation tick marks on glass
        if y in (10, 13, 16):
            cv.px(51, y, wh[5])

    # Steel collar plate between glass cylinder and lower red body (y=18..19)
    cv.hline(47, 56, 18, st[5])
    cv.hline(47, 56, 19, st[1])
    cv.px(47, 18, st[0])
    cv.px(56, 18, st[0])

    # 3. Lower Red Cast-Iron Pump Column (x=47..56, y=20..38)
    for y in range(20, 39):
        for x in range(47, 57):
            if x == 47 or x == 56 or y == 38:
                cv.px(x, y, rd[0])
            elif x == 48:
                cv.px(x, y, rd[4] if y < 32 else br[3])
            elif x in (54, 55):
                # 3/4 right side face of square pump column
                cv.px(x, y, rd[1] if y < 33 else br[1])
            else:
                rust_hit = (det_hash(x, y, 71) % 6 == 0) and y > 28
                cv.px(x, y, br[2] if rust_hit else (rd[3] if y < 30 else rd[2]))

    # White circular flow-meter dial on pump chest (x=49..53, y=21..25)
    cv.rect(49, 21, 53, 25, st[1])
    cv.rect(50, 22, 52, 24, wh[5])
    cv.px(51, 23, rd[2])
    cv.px(52, 22, ku[1])

    # Hand-crank arm on left side of pump housing (x=44..47, y=22..27)
    cv.hline(45, 47, 25, st[3])
    cv.vline(45, 22, 25, st[5])
    cv.vline(44, 21, 23, wd[3])
    cv.px(44, 21, wd[5])
    cv.px(44, 24, wd[0])

    # Pump cast-iron plinth bolted to skid at y=37..39
    cv.hline(46, 57, 37, st[4])
    cv.hline(46, 57, 38, st[1])

    # 4. Coiled Black Rubber Fuel Hose & Brass Nozzle on Right Side (x=56..62, y=21..36)
    # Nozzle holster & brass nozzle tip pointing up-left (x=56..59, y=19..23)
    cv.px(57, 19, yl[5])
    cv.px(58, 20, yl[4])
    cv.px(57, 20, st[4])
    cv.rect(56, 21, 58, 23, st[2])
    # Looping black rubber hose hanging down & coiling back up
    hose_pts_outer = [
        (58, 23), (59, 24), (60, 25), (61, 27), (61, 29), (61, 31),
        (60, 33), (59, 35), (58, 36), (57, 35), (56, 33),
    ]
    hose_pts_hi = [(59, 25), (60, 27), (60, 29), (60, 31), (59, 34)]
    cv.points(hose_pts_outer, ku[0])
    cv.points(hose_pts_hi, ku[3])
    # Secondary inner hose loop
    cv.points([(58, 26), (59, 28), (59, 30), (58, 32), (57, 33)], ku[1])

    # --- I. Foreground Red Steel Jerrycan on Skid Corner (x=37..45, y=33..45) ---
    # 3/4 top deck with iconic triple bar handle (y=33..36) + X-ribbed front face (y=37..44)
    jerry_rows = [
        ".rRRRRRr.",
        "rRkkHkkRr",
        "rRHHHHHRr",
        "rRRRRdddr",
        "rRdrRdddr",
        "rRRrRdddr",
        "rRdrRdddr",
        "rRRRRdddr",
        "rrrrrrrrr",
    ]
    cv.stamp_pattern(
        37,
        34,
        jerry_rows,
        {
            "r": rd[0],
            "R": rd[3],
            "H": rd[5],
            "d": rd[1],
            "k": ku[1],
        },
    )
    # Yellow brass screw spout on front-left corner of jerrycan top
    cv.px(38, 33, yl[5])
    cv.px(39, 33, yl[3])
    cv.px(38, 34, yl[4])

    return cv.to_image(pal)


# ==============================================================================
# 2. wl-w12-dead-joshua-cactus.png (48x48, 3x3)
#    황무지 고목과 해골 표지판
# ==============================================================================
def build_dead_joshua_cactus(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(48, 48)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    wd = pal.ramp("wood")
    cd = pal.ramp("cedar")
    sw = pal.ramp("straw")
    cr = pal.ramp("cream")
    wh = pal.ramp("white")
    ms = pal.ramp("moss")
    br = pal.ramp("brick")
    rt = pal.ramp("rooftile")
    sn = pal.ramp("stone")
    sl = pal.ramp("soil")
    rd = pal.ramp("red")

    # --- A. Desert Ground Contact Shadow & Dry Sand/Gravel Mound (y=39..46) ---
    cv.ellipse_fill(25.0, 43.2, 18.0, 3.2, ku[0])
    cv.ellipse_fill(18.5, 42.5, 11.5, 2.5, sl[0])
    cv.ellipse_fill(34.5, 43.5, 10.5, 2.5, sl[0])
    # Scattered desert pebbles & dry alkali soil highlights inside base footprint
    for px_x, px_y, col in [
        (9, 42, sl[2]), (10, 42, sl[3]), (12, 44, sl[1]), (14, 43, br[2]),
        (22, 44, sl[2]), (23, 44, sl[3]), (25, 45, sl[1]), (42, 43, br[2]),
        (43, 43, br[3]), (7, 43, ku[0]), (44, 44, ku[0]),
    ]:
        cv.px(px_x, px_y, col)

    # --- B. Sun-Bleached Twisted Joshua Tree Skeleton (Trunk + 4 Limbs) ---
    # Helper to draw an organic tapered limb segment with sun-bleached fibrous bark:
    # top-left lit in cream/straw, core in straw/cedar, right-under in cedar/wood[1], contour in wood[0]
    def draw_bark_limb(
        pts: Sequence[Tuple[float, float, float]], seed: int = 1
    ) -> None:
        # First pass: soft wood[0] contour
        for cx, cy, rad in pts:
            r_out = rad + 0.95
            for y in range(int(cy - r_out - 1), int(cy + r_out + 2)):
                for x in range(int(cx - r_out - 1), int(cx + r_out + 2)):
                    if (x - cx) ** 2 + (y - cy) ** 2 <= r_out * r_out:
                        cv.px(x, y, wd[0])
        # Second pass: fibrous sun-bleached desert wood interior
        for cx, cy, rad in pts:
            for y in range(int(cy - rad - 1), int(cy + rad + 2)):
                for x in range(int(cx - rad - 1), int(cx + rad + 2)):
                    dist_sq = (x - cx) ** 2 + (y - cy) ** 2
                    if dist_sq <= rad * rad:
                        # Directional light from top-left (-0.7, -0.7)
                        nx = (x - cx) / max(1.0, rad)
                        ny = (y - cy) / max(1.0, rad)
                        light = -0.68 * nx - 0.52 * ny
                        twist = ((x + y * 2 + seed) % 5 == 0)
                        if twist and light > -0.25:
                            # Diagonal bark fissure
                            col = cd[1] if light < 0.2 else sw[2]
                        elif light > 0.42:
                            col = cr[5] if (x + y) % 3 == 0 else sw[4]
                        elif light > 0.08:
                            col = sw[3] if (y % 2 == 0) else cr[3]
                        elif light > -0.32:
                            col = cd[3] if (y % 3 != 0) else sw[2]
                        else:
                            col = wd[2] if ny < 0.4 else wd[1]
                        cv.px(x, y, col)

    # 1. Flared gnarled roots gripping the desert floor (y=38..44)
    root_left = [(16.5, 38.0, 2.2), (14.5, 40.0, 1.8), (12.0, 41.5, 1.3), (10.0, 42.5, 0.9)]
    root_mid = [(18.5, 39.0, 2.2), (18.0, 41.5, 1.7), (17.0, 43.2, 1.1)]
    root_right = [(20.5, 38.5, 2.1), (22.5, 40.5, 1.6), (24.5, 42.0, 1.1)]
    draw_bark_limb(root_left, 3)
    draw_bark_limb(root_right, 5)
    draw_bark_limb(root_mid, 7)

    # 2. Main gnarled trunk rising from (18.5, 39) up to fork at (17.5, 19)
    trunk_pts = [
        (18.5, 38.0, 3.1), (18.2, 35.5, 2.9), (17.8, 33.0, 2.8),
        (17.5, 30.5, 2.7), (17.6, 28.0, 2.7), (18.0, 25.5, 2.6),
        (18.0, 23.0, 2.6), (17.6, 20.5, 2.5), (17.2, 18.5, 2.4),
    ]
    draw_bark_limb(trunk_pts, 11)

    # 3. High central-left fork & twin skyward limbs
    limb_upper_left = [
        (16.2, 17.5, 2.1), (14.2, 16.0, 1.9), (12.0, 14.5, 1.8),
        (10.2, 12.8, 1.7), (9.5, 10.8, 1.6), (9.5, 9.0, 1.5),
    ]
    limb_crown = [
        (17.5, 16.5, 2.0), (17.8, 14.2, 1.9), (18.2, 11.8, 1.8),
        (18.0, 9.5, 1.7), (17.6, 7.5, 1.6),
    ]
    # 4. Crooked sweeping right limb + upturned elbow
    limb_right = [
        (19.5, 21.0, 2.1), (22.0, 20.2, 2.0), (24.8, 19.5, 1.9),
        (27.5, 18.2, 1.8), (29.5, 16.2, 1.7), (30.5, 13.8, 1.6),
        (30.8, 11.5, 1.5),
    ]
    # 5. Lower snapped dead branch stub on left (x=10..15, y=23..26)
    limb_stub = [(15.8, 24.5, 1.6), (13.8, 24.0, 1.4), (11.8, 23.2, 1.2)]

    draw_bark_limb(limb_upper_left, 17)
    draw_bark_limb(limb_crown, 23)
    draw_bark_limb(limb_right, 29)
    draw_bark_limb(limb_stub, 37)

    # Splintered pale heartwood tip on snapped left stub
    cv.px(10, 22, wd[0])
    cv.px(11, 22, cr[5])
    cv.px(10, 23, cr[4])
    cv.px(11, 23, sw[4])
    # Hollow knot hole on main trunk (x=18, y=23)
    cv.px(18, 23, wd[0])
    cv.px(18, 24, wd[1])
    cv.px(17, 23, sw[4])

    # --- C. Sparse Thorny Dry Olive Joshua Rosette Tufts + Shaggy Dead Thatch Skirts ---
    def draw_joshua_tuft(cx: int, cy: int, rx: int, ry: int) -> None:
        # 1. Hanging shaggy golden-tan dead reflexed leaf skirt right below live rosette
        for dy in range(1, 5):
            for dx in range(-rx + 1, rx):
                if abs(dx) <= rx - (dy // 2):
                    sh_col = wd[0] if abs(dx) == rx - (dy // 2) else (
                        sw[4] if dx < 0 and dy < 3 else (sw[2] if dx <= 0 else cd[2])
                    )
                    cv.px(cx + dx, cy + ry - 1 + dy, sh_col)

        # 2. Spiky multi-lobed olive-drab needle rosette (NEVER a smooth oval ball!)
        # Radiate 11 dagger-leaf spikes around center
        spikes = [
            (-rx - 1, -1, ms[3]), (-rx, -3, ms[4]), (-rx + 1, -ry, ms[5]),
            (-1, -ry - 1, ms[5]), (1, -ry - 1, ms[4]), (rx - 1, -ry, ms[4]),
            (rx + 1, -2, ms[3]), (rx + 1, 0, ms[2]), (-rx - 1, 1, ms[3]),
            (-2, ry, ms[2]), (2, ry, ms[1]),
        ]
        # Core cluster body
        for y in range(cy - ry + 1, cy + ry):
            for x in range(cx - rx + 1, cx + rx):
                dx = x - cx
                dy = y - cy
                if dx * dx * ry * ry + dy * dy * rx * rx <= rx * rx * ry * ry:
                    # Clustered leaf pockets across moss[0..5]
                    if (dx + dy) % 3 == 0 and dx > 0 and dy >= 0:
                        col = ms[1]
                    elif dx <= -1 and dy <= -1:
                        col = ms[5] if (dx + dy) % 2 == 0 else ms[4]
                    elif dy <= 0 and dx <= 1:
                        col = ms[3]
                    else:
                        col = ms[2] if dy < 2 else ms[1]
                    cv.px(x, y, col)

        # Spiky outer dagger needles & moss[0] soft tips/recesses
        for sdx, sdy, scol in spikes:
            cv.line(cx, cy, cx + sdx, cy + sdy, scol)
            # Soft moss[0] shadow under lower/right spikes
            if sdy >= 0 or sdx > 1:
                cv.px_if_empty(cx + sdx, cy + sdy + 1, ms[0])
            else:
                cv.px_if_empty(cx + sdx - (1 if sdx < 0 else -1), cy + sdy, ms[0])
        # Sunlit top-left crown highlights & dark pocket recesses
        cv.px(cx - 1, cy - 2, ms[5])
        cv.px(cx - 2, cy - 1, ms[5])
        cv.px(cx, cy - 1, ms[4])
        cv.px(cx + 1, cy + 1, ms[0])
        cv.px(cx - 1, cy + 1, ms[1])

    # Three asymmetrical spiky Joshua tufts crowning the bleached limbs
    draw_joshua_tuft(9, 7, 4, 3)     # Upper-left limb tuft
    draw_joshua_tuft(18, 5, 5, 3)    # High central crown tuft
    draw_joshua_tuft(31, 9, 4, 3)    # Crooked right elbow tuft

    # --- D. Crooked Nailed Wooden Arrow Warning Sign on Trunk (x=5..23, y=27..34) ---
    # Pointing left-outward (`<` arrow tip at x=5..8) with weathered cedar grain & red skull/X warning!
    sign_rows = [
        "...wwwwwwwwwwwwwww.",
        "..wCCCCCCCCCCCCCCdw",
        ".wCCCCrCCrCCCCCCCdw",
        "wCCCCCrRRrCCCCkCCdw",
        ".wCCCCrRRrCCCCCCCdw",
        "..wCCCrCCrCccccccdw",
        "...wwwwwwwwwwwwwww.",
    ]
    cv.stamp_pattern(
        5,
        27,
        sign_rows,
        {
            "w": wd[0],
            "C": cd[5],
            "c": cd[3],
            "d": cd[2],
            "r": rd[3],
            "R": rd[2],
            "k": st[1],
        },
    )
    # Top 3/4 plank thickness highlight along upper bevel of arrow sign + iron nails into trunk
    cv.hline(8, 21, 28, cd[6])
    cv.px(17, 29, st[5])  # Upper nail head
    cv.px(18, 31, st[4])  # Lower nail head
    cv.px(17, 30, wd[1])  # Nail shadow
    # Split notch in weathered plank tail
    cv.px(23, 30, TRANSPARENT)
    cv.px(22, 30, wd[0])

    # --- E. Stacked Red-Sandstone Cairn (x=25..44, y=31..45) ---
    # Sculpted 3/4 flat-topped sandstone slabs (each slab has sunlit top plane + shaded front/right cliff face)
    def draw_sandstone_slab(
        x0: int, y0: int, w: int, h: int, top_h: int, tone_shift: int = 0
    ) -> None:
        for dy in range(h):
            for dx in range(w):
                # Chipped polygonal corners
                if (dx == 0 and dy in (0, h - 1)) or (dx == w - 1 and dy in (0, h - 1)):
                    continue
                x, y = x0 + dx, y0 + dy
                is_border = (
                    dx == 0
                    or dx == w - 1
                    or dy == 0
                    or dy == h - 1
                    or (dx == 1 and dy in (0, h - 1))
                    or (dx == w - 2 and dy in (0, h - 1))
                )
                if is_border:
                    cv.px(x, y, br[0] if dy >= top_h else sn[1])
                elif dy <= top_h:
                    # Unmistakable 3/4 sunlit horizontal sandstone top facet!
                    c_top = br[min(6, 5 + tone_shift)] if (dx + dy) % 3 != 0 else rt[5]
                    if dy == top_h:
                        c_top = br[min(6, 6 + tone_shift)]  # Crisp front-top edge highlight
                    cv.px(x, y, c_top)
                else:
                    # Shaded vertical rock front & darker right facet
                    if dx >= w - 3:
                        cv.px(x, y, br[1] if dy > top_h + 1 else br[2])
                    else:
                        cv.px(x, y, br[3] if (dx + dy) % 2 == 0 else rt[2])

    # Bottom wide foundation rocks
    draw_sandstone_slab(25, 39, 11, 6, 2, 0)
    draw_sandstone_slab(34, 39, 10, 6, 2, -1)
    # Middle tier rocks
    draw_sandstone_slab(27, 35, 14, 6, 2, 0)
    draw_sandstone_slab(32, 36, 10, 5, 2, -1)
    # Upper pedestal rock supporting the cattle skull
    draw_sandstone_slab(29, 32, 11, 5, 2, 0)

    # --- F. Bleached Horned Brahmin / Cattle Skull Atop Cairn (x=24..45, y=21..33) ---
    # 1. Sweeping curved left & right horns (x=24..30 & x=39..45, y=21..27)
    left_horn = [
        (30, 25, sw[3]), (29, 25, sw[4]), (28, 24, sw[4]), (27, 23, sw[5]),
        (26, 22, cr[5]), (25, 21, cr[4]),
        (30, 26, cd[2]), (29, 26, cd[2]), (28, 25, sw[2]), (27, 24, sw[3]),
        (26, 23, sw[2]),
    ]
    right_horn = [
        (39, 25, sw[3]), (40, 25, sw[3]), (41, 24, sw[4]), (42, 23, sw[4]),
        (43, 22, cr[4]), (44, 21, sw[3]),
        (39, 26, wd[2]), (40, 26, wd[2]), (41, 25, cd[2]), (42, 24, cd[2]),
        (43, 23, wd[2]),
    ]
    for hx, hy, hcol in left_horn + right_horn:
        cv.px(hx, hy, hcol)
        cv.px_if_empty(hx, hy - 1, wd[0])
        cv.px_if_empty(hx, hy + 1, wd[0])
    cv.px_if_empty(24, 21, wd[0])
    cv.px_if_empty(45, 21, wd[0])

    # 2. 3/4 Sun-bleached bovine cranium, dark eye orbits & tapered snout (x=30..39, y=23..33)
    skull_rows = [
        "..ssWWWWss..",
        ".sWWWWWWWWs.",
        "sWWWHHHWWWWs",
        "sWkkWWWWkkWs",
        "sWkkWCCWkkds",
        ".sWWWCCWWds.",
        "..sWWCCWds..",
        "..sWWnCWds..",
        "...sWCCds...",
        "...ssssss...",
    ]
    cv.stamp_pattern(
        29,
        23,
        skull_rows,
        {
            "s": cr[0],
            "W": cr[6],
            "H": wh[6],
            "C": cr[4],
            "d": cr[2],
            "k": ku[0],
            "n": wd[1],
        },
    )
    # Subtle cranial suture line on forehead
    cv.px(34, 25, cr[3])
    cv.px(34, 26, cr[3])

    return cv.to_image(pal)


# ==============================================================================
# 3. wl-w12-in-bunker-wall.png (64x48, 4x3 — MOD-64 HORIZONTALLY SEAMLESS!)
#    지하 벙커 격벽
# ==============================================================================
def build_in_bunker_wall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48, wrap_x=True)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    kw = pal.ramp("kawara")   # slate-steel bunker armor
    ib = pal.ramp("ibushi")
    rt = pal.ramp("rooftile")
    br = pal.ramp("brick")
    yl = pal.ramp("yellow")
    orng = pal.ramp("orange")
    rd = pal.ramp("red")
    cr = pal.ramp("cream")
    wh = pal.ramp("white")
    bl = pal.ramp("blue")

    # --- A. 3/4 Heavy Dark-Steel Wall-Thickness Top Cornice (y=0..5, mod-64 seamless) ---
    for x in range(64):
        cv.px(x, 0, st[0])  # Back outer contour of wall top
        # Recessed armored top deck with 16px-periodic structural tie-plates
        in_plate = (x % 16) in (5, 6, 7, 8, 9, 10)
        cv.px(x, 1, kw[3] if not in_plate else kw[4])
        cv.px(x, 2, kw[4] if not in_plate else st[4])
        cv.px(x, 3, kw[4] if (x % 2 == 0) else kw[3])
        cv.px(x, 4, kw[5])
        # Crisp bright front-top cornice lip bevel at y=5 + under-shadow at y=6
        cv.px(x, 5, st[6] if (x % 8 != 0) else kw[5])
        cv.px(x, 6, ku[1])

    # Top deck recessed hex-bolts every 16px (seamless across 0..63)
    for bx in range(0, 64, 16):
        cv.px(bx + 6, 2, st[1])
        cv.px(bx + 9, 2, st[1])
        cv.px(bx + 6, 3, st[5])
        cv.px(bx + 9, 3, st[5])

    # --- B. Recessed Armored Bulkhead Wall Panels (y=7..42) ---
    for y in range(7, 43):
        for x in range(64):
            # Subtle brushed horizontal steel grain & mid-height weld seam at y=24..25
            if y == 24:
                col = ku[1]
            elif y == 25:
                col = kw[4] if (x % 4 != 0) else st[4]
            elif y == 7:
                col = kw[1]
            elif y >= 40:
                col = kw[1] if (x + y) % 2 == 0 else ib[1]
            else:
                band = 3 if 9 <= y <= 21 else 2
                grain = det_hash(x // 3, y, 41) % 7
                if grain == 0:
                    col = ib[band + 1]
                elif grain == 1:
                    col = kw[band - 1]
                else:
                    col = kw[band]
            cv.px(x, y, col)

    # Panel corner rivets inside each 32px bay (Bay A: x=3..28, Bay B: x=35..60)
    for bay_x in (0, 32):
        for rx in (bay_x + 5, bay_x + 27):
            for ry in (9, 22, 27, 40):
                cv.px(rx, ry, st[5])
                cv.px(rx, ry + 1, ku[1])
        # Subtle rust oil weep under mid-weld seam
        for wx in (bay_x + 11, bay_x + 12, bay_x + 21):
            cv.px(wx, 25, rt[2])
            cv.px(wx, 26, br[1])

    # --- C. 32px-Periodic Riveted Steel H-Rib Pilasters (centered at x=0 and x=32!) ---
    # Spanning dx = -3..+2 around x=0 (i.e. x=61,62,63,0,1,2) and x=32 (x=29..34) -> 100% seamless!
    for rib_cx in (0, 32):
        # Projecting cornice capital at y=4..7
        for dx in range(-4, 4):
            cv.px(rib_cx + dx, 4, st[5] if dx < 2 else st[3])
            cv.px(rib_cx + dx, 5, st[6] if dx < 1 else st[4])
            cv.px(rib_cx + dx, 6, st[2])
        # Vertical H-column shaft (y=7..42)
        for y in range(7, 43):
            cv.px(rib_cx - 3, y, ku[1])          # Left outer recess shadow
            cv.px(rib_cx - 2, y, st[5])          # Left sunlit flange
            cv.px(rib_cx - 1, y, kw[3])          # Recessed web left
            cv.px(rib_cx, y, kw[2])              # Recessed web right
            cv.px(rib_cx + 1, y, st[4])          # Right flange face
            cv.px(rib_cx + 2, y, st[1])          # Right 3/4 side depth
            cv.px(rib_cx + 3, y, ku[0])          # Cast shadow onto panel to right

            # Twin rows of crisp steel rivets every 5px
            if y in (9, 14, 19, 24, 29, 34, 39):
                cv.px(rib_cx - 2, y, wh[5])
                cv.px(rib_cx + 1, y, st[5])
                cv.px(rib_cx - 2, y + 1, st[2])
                cv.px(rib_cx + 1, y + 1, ku[1])

        # Heavy welded base gusset boot at y=39..42
        for dx in (-4, 3):
            cv.px(rib_cx + dx, 41, st[3] if dx < 0 else st[1])
            cv.px(rib_cx + dx, 42, st[2] if dx < 0 else ku[1])

    # --- D. Bay A Upper (x=5..27, y=9..22): Caged Amber Bulkhead Lamp & Vault Plaque ---
    # 1. Bolted blue/yellow bunker sector stencil plaque (x=5..10, y=13..18)
    cv.rect(5, 13, 10, 18, ku[1])
    cv.rect(6, 14, 9, 17, bl[2])
    cv.hline(6, 9, 14, bl[4])
    # Tiny yellow "07" / chevron mark
    cv.px(7, 15, yl[4])
    cv.px(8, 15, yl[5])
    cv.px(8, 16, yl[4])

    # 2. Warm radial amber light wash on steel wall around lamp (center x=18, y=14)
    for y in range(8, 22):
        for x in range(12, 25):
            d = math.hypot(x - 18.0, y - 14.0)
            if 4.2 <= d <= 6.5 and (x + y) % 2 == 0:
                cv.px(x, y, kw[3] if d > 5.3 else rt[2])

    # 3. Caged Amber Bulkhead Wall Lamp (x=14..22, y=9..19)
    lamp_rows = [
        "..sssss..",
        ".skkkkkS.",
        "skOYYYOkS",
        "skYWWWYkS",
        "skkkkkkkS",
        "skYWWWYkS",
        "skOYYYOkS",
        "skOOOOOkS",
        ".skkkkkS.",
        "..sddds..",
    ]
    cv.stamp_pattern(
        14,
        9,
        lamp_rows,
        {
            "s": st[4],
            "S": st[1],
            "d": ku[0],
            "k": ku[1],
            "O": orng[3],
            "Y": yl[4],
            "W": wh[6],
        },
    )
    # Vertical wire guard bar across middle of amber lens
    for ly in (11, 12, 14, 15, 16):
        cv.px(18, ly, st[3] if ly < 14 else ku[2])

    # --- E. Bay B Upper (x=37..59, y=9..23): Brass Pressure Gauge & Louvered Vent ---
    # 1. Round brass-bezel analog pressure gauge (x=39..45, y=10..16)
    gauge_rows = [
        "..yyy..",
        ".yWWWy.",
        "yWWWrWy",
        "yWWRkWy",
        "yWkWWWy",
        ".yCCcy.",
        "..yyy..",
    ]
    cv.stamp_pattern(
        39,
        10,
        gauge_rows,
        {
            "y": yl[2],
            "W": cr[6],
            "C": cr[4],
            "c": cr[3],
            "r": rd[4],
            "R": rd[3],
            "k": ku[0],
        },
    )
    # Bright top-left brass bezel highlight + copper capillary stem down to hazard pipe!
    cv.px(40, 10, yl[5])
    cv.px(41, 10, yl[5])
    cv.vline(42, 17, 28, orng[3])
    cv.vline(43, 17, 28, br[1])
    cv.hline(41, 43, 22, st[4])  # Small wall clamp on capillary tube

    # 2. Bolted Recessed Steel Ventilation Louver Grille (x=48..58, y=10..21)
    cv.rect(48, 10, 58, 21, ku[1])
    cv.hline(48, 58, 10, st[4])
    cv.vline(48, 10, 21, st[4])
    cv.rect(49, 11, 57, 20, kw[2])
    for ly in (12, 14, 16, 18):
        cv.hline(50, 56, ly, ku[0])      # Dark air slot
        cv.hline(50, 56, ly + 1, st[4])  # Angled louver blade top highlight
    # Corner screws
    for gx, gy in ((49, 11), (57, 11), (49, 20), (57, 20)):
        cv.px(gx, gy, st[5])

    # --- F. Continuous Yellow-and-Black Hazard Stripe Conduit Pipe (y=29..34, mod-64!) ---
    # Period = 8px -> 64 % 8 == 0, so x=63 wraps into x=0 with ZERO seam break!
    for x in range(64):
        cv.px(x, 29, ku[0])  # Top pipe contour
        stripe_phase = (x + 0) % 8
        # Diagonal chevron/hazard slant across y=30..33
        for dy, y in enumerate((30, 31, 32, 33)):
            is_yellow = ((x + dy) % 8) < 4
            if is_yellow:
                if dy == 0:
                    col = yl[5]
                elif dy == 1:
                    col = yl[4]
                elif dy == 2:
                    col = yl[3]
                else:
                    col = yl[1]
            else:
                if dy == 0:
                    col = ku[4]
                elif dy == 1:
                    col = ku[2]
                elif dy == 2:
                    col = ku[1]
                else:
                    col = ku[0]
            cv.px(x, y, col)
        cv.px(x, 34, ku[0])  # Bottom pipe contour & cast shadow
        cv.px(x, 35, ku[1] if (x % 32) not in (61, 62, 63, 0, 1, 2) else st[1])

    # Heavy steel pipe-clamp collars bolted over the hazard pipe at both H-ribs (x=0 & x=32)
    for cx in (0, 32):
        for dx in (-2, -1, 0, 1):
            cv.px(cx + dx, 28, st[4])
            cv.px(cx + dx, 29, st[5] if dx < 0 else st[3])
            cv.px(cx + dx, 30, st[5] if dx < 0 else st[4])
            cv.px(cx + dx, 31, st[3])
            cv.px(cx + dx, 32, st[2])
            cv.px(cx + dx, 33, st[1])
            cv.px(cx + dx, 34, ku[0])
            cv.px(cx + dx, 35, st[3])

    # Red Cast-Iron Wheel Valve mounted on pipe in Bay A (center x=22, y=30)
    valve_rows = [
        "..rrrrr..",
        ".rRRRRdr.",
        "rRkRRkRdr",
        "rRRyyRRdr",
        "rRkRRkRdr",
        ".rRddRdr.",
        "..rrrrr..",
    ]
    cv.stamp_pattern(
        18,
        27,
        valve_rows,
        {"r": rd[0], "R": rd[4], "d": rd[2], "y": yl[4], "k": ku[0]},
    )
    cv.px(20, 28, rd[5])
    cv.px(21, 28, rd[5])

    # --- G. 3/4 Diamond-Plate Steel Kickboard / Plinth (y=43..47, mod-64 seamless!) ---
    for x in range(64):
        # 3/4 projecting top ledge of kickboard
        is_rib = (x % 32) in (30, 31, 0, 1)
        cv.px(x, 43, st[6] if is_rib else st[5])
        cv.px(x, 44, st[3])
        cv.px(x, 45, kw[2])
        cv.px(x, 46, st[1])
        cv.px(x, 47, st[0])
        # 4px-periodic diamond-plate tread lugs (64 % 4 == 0 -> seamless!)
        if x % 4 == 1:
            cv.px(x, 44, st[5])
            cv.px(x + 1, 45, ku[1])
        elif x % 4 == 3:
            cv.px(x, 45, st[4])
            cv.px(x + 1, 46, ku[0])

    return cv.to_image(pal)


# ==============================================================================
# 4. wl-w12-in-shanty-wall.png (64x48, 4x3 — MOD-64 HORIZONTALLY SEAMLESS!)
#    판잣집 실내 벽체
# ==============================================================================
def build_in_shanty_wall(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48, wrap_x=True)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    ib = pal.ramp("ibushi")
    br = pal.ramp("brick")
    rt = pal.ramp("rooftile")
    wd = pal.ramp("wood")
    cd = pal.ramp("cedar")
    fw = pal.ramp("floorwood")
    cr = pal.ramp("cream")
    wh = pal.ramp("white")
    yl = pal.ramp("yellow")
    orng = pal.ramp("orange")
    rd = pal.ramp("red")
    ms = pal.ramp("moss")
    tl = pal.ramp("teal")
    ea = pal.ramp("earth")

    # --- A. 3/4 Timber-and-Tin Top Wall-Thickness Cap (y=0..5, mod-64 seamless!) ---
    # Salvaged rough timber header with bent rusty tin flashing plates at x=12..25 and x=48..60
    for x in range(64):
        in_tin = (12 <= x <= 25) or (48 <= x <= 60)
        if in_tin:
            cv.px(x, 0, br[0] if x >= 48 else st[0])
            cv.px(x, 1, rt[3] if x >= 48 else ib[4])
            cv.px(x, 2, rt[4] if x >= 48 else ib[5])
            cv.px(x, 3, br[3] if x >= 48 else ib[4])
            cv.px(x, 4, rt[4] if x >= 48 else st[5])
            cv.px(x, 5, rt[5] if x >= 48 else st[6])
        else:
            grain = det_hash(x // 4, 2, 19) % 3
            cv.px(x, 0, wd[0])
            cv.px(x, 1, cd[3 + (grain % 2)])
            cv.px(x, 2, cd[4] if grain != 0 else wd[4])
            cv.px(x, 3, cd[3] if (x % 7 == 0) else cd[4])
            cv.px(x, 4, cd[5])
            cv.px(x, 5, cd[6] if (x % 5 != 0) else cd[5])
        # Under-cap cast shadow at y=6
        cv.px(x, 6, wd[1] if not in_tin else ku[1])

    # Nail heads along top cap plate
    for nx in (3, 13, 24, 31, 42, 49, 59):
        cv.px(nx, 2, st[1])
        cv.px(nx, 3, st[5])

    # --- B. Weathered Vertical Corrugated Iron Sheets (y=6..43, 4px period -> mod-64!) ---
    # 16 waves across 64px (64 % 4 == 0) -> x=63 (phase 3) wraps cleanly into x=0 (phase 0)!
    # Sheet zones (note x=56..63 and x=0..15 share the SAME galvanized tin family for seamless wrap!):
    for y in range(6, 44):
        for x in range(64):
            phase = x % 4  # 0: lit ridge, 1: mid-lit slope, 2: deep trough, 3: reflected slope
            # Determine salvaged sheet material patch
            if 16 <= x <= 31 and y < 27:
                # Oxidized red-rust corrugated sheet
                wave = (rt[4], br[3], br[1], br[2])[phase]
            elif 32 <= x <= 55 and y >= 26:
                # Olive-drab surplus scrap tin sheet
                wave = (ms[3], ms[2], ms[0], ms[1])[phase]
            else:
                # Weathered galvanized iron sheet (wraps seamlessly across x=56..63 -> 0..15!)
                rust_fleck = (det_hash(x // 2, y // 3, 61) % 8 == 0) and y > 22
                if rust_fleck:
                    wave = (rt[4], br[3], br[1], rt[2])[phase]
                else:
                    wave = (ib[5], ib[3], ib[1], ib[2])[phase]

            if y == 6:
                wave = ku[1]
            cv.px(x, y, wave)

    # Horizontal overlapped sheet seam + rivets at y=26
    for x in range(64):
        cv.px(x, 26, ku[1] if (x % 4 == 2) else br[1])
        if x % 8 == 0:
            cv.px(x, 25, st[5])
            cv.px(x, 27, ib[4])

    # Vertical salvaged timber wall post at x=29..32 (y=6..43)
    for y in range(6, 44):
        cv.px(29, y, wd[0])
        cv.px(30, y, wd[4] if (y % 6 != 0) else wd[3])
        cv.px(31, y, wd[3] if (y % 5 != 0) else wd[2])
        cv.px(32, y, wd[1])
        cv.px(33, y, ku[1])  # Cast shadow onto right sheet
    # Iron nails along timber post
    for py in (11, 21, 31, 39):
        cv.px(30, py, st[5])
        cv.px(31, py, wd[0])

    # --- C. Nailed Salvaged Plywood Patch Boards (Left Bay & Lower-Right Patch) ---
    # 1. Large salvaged plywood patch board (x=4..25, y=13..38)
    for y in range(13, 39):
        for x in range(4, 26):
            if x == 4 or x == 25 or y == 13 or y == 38:
                cv.px(x, y, wd[0])
            elif y == 14:
                # 3/4 top edge highlight of thick plywood patch
                cv.px(x, y, cd[6])
            elif x == 5:
                cv.px(x, y, cd[5])
            elif x == 24 or y == 37:
                cv.px(x, y, cd[2])
            else:
                # Warm rotary-cut plywood grain waves
                swirl = (x // 3 + (y // 2) + (det_hash(x // 4, y // 3, 83) % 2)) % 4
                cv.px(x, y, cd[4] if swirl in (0, 1) else (cd[5] if swirl == 2 else cd[3]))
    # Cast shadow below & right of plywood patch
    cv.hline(5, 26, 39, ku[1])
    cv.vline(26, 14, 39, ku[1])
    # Corner nails holding plywood to tin
    for nx, ny in ((6, 15), (23, 15), (6, 36), (23, 36)):
        cv.px(nx, ny, st[5])
        cv.px(nx, ny + 1, wd[1])

    # 2. Smaller weathered plank patch nailed over lower-right sheet (x=45..59, y=30..40)
    for y in range(30, 41):
        for x in range(45, 60):
            if x == 45 or x == 59 or y == 30 or y == 40:
                cv.px(x, y, wd[0])
            elif y == 31:
                cv.px(x, y, fw[5])
            elif y == 35:
                # Split crack between two narrow boards
                cv.px(x, y, wd[1])
            elif y == 36:
                cv.px(x, y, fw[5])
            else:
                cv.px(x, y, fw[4] if (x + y) % 3 != 0 else fw[3])
    cv.hline(46, 60, 41, ku[1])
    for nx, ny in ((47, 32), (57, 32), (47, 38), (57, 38)):
        cv.px(nx, ny, st[5])

    # --- D. Taped Wasteland Survival Poster / Sector Map on Left Plywood (x=8..21, y=17..32) ---
    for y in range(17, 33):
        for x in range(8, 22):
            # Curled dog-eared bottom-right corner
            if x >= 19 and y >= 30 and (x - 19) + (y - 30) >= 2:
                if (x - 19) + (y - 30) == 2:
                    cv.px(x, y, cr[6])  # Folded paper flap!
                else:
                    cv.px(x, y, wd[1])  # Shadow behind curl
                continue
            if x == 8 or x == 21 or y == 17 or y == 32:
                cv.px(x, y, cd[1])
            elif y in (18, 19):
                # Faded red warning header band on poster
                cv.px(x, y, rd[3] if x < 18 else rd[2])
            else:
                age = det_hash(x, y, 107) % 5
                cv.px(x, y, cr[5] if age < 3 else (cr[4] if age == 3 else cr[6]))

    # Miniature map river (teal), road (earth), and red hazard X inside map!
    for rx, ry in ((10, 22), (11, 23), (12, 24), (13, 24), (14, 25), (15, 26), (16, 28)):
        cv.px(rx, ry, tl[3])
    for ex, ey in ((11, 28), (12, 27), (14, 23), (16, 22), (18, 22)):
        cv.px(ex, ey, ea[1])
    # Red danger X marker at (17, 26)
    for dx, dy in ((16, 25), (18, 25), (17, 26), (16, 27), (18, 27)):
        cv.px(dx, dy, rd[3])
    # Two diagonal silver duct-tape strips at top corners of map
    cv.points([(7, 18), (8, 17), (9, 17), (8, 18)], st[5])
    cv.points([(20, 17), (21, 17), (22, 18), (21, 18)], st[5])

    # --- E. Seamless Exposed Electrical Conduit (y=8..9) & Glowing Bare Filament Bulb ---
    # Horizontal galvanized conduit pipe across all x=0..63 (seamless wrap!)
    for x in range(64):
        cv.px(x, 8, st[5] if (x % 4 != 2) else st[4])
        cv.px(x, 9, st[1])
        if x % 16 == 7:
            # Conduit saddle clip
            cv.px(x, 7, st[4])
            cv.px(x, 10, st[2])

    # Junction box at x=41..44, y=7..10 + drop cord to glowing bare filament bulb (x=42, y=18)
    cv.rect(41, 7, 44, 10, st[2])
    cv.hline(41, 44, 7, st[5])
    cv.px(41, 7, st[0])
    cv.px(44, 7, st[0])

    # Warm golden radial light wash on corrugated iron behind bare bulb (center x=42.5, y=18.5)
    for y in range(11, 27):
        for x in range(35, 51):
            dist = math.hypot(x - 42.5, y - 18.5)
            phase = x % 4
            if 2.8 <= dist <= 5.2:
                cv.px(x, y, yl[3] if phase in (0, 1) else orng[2])
            elif 5.2 < dist <= 7.8 and phase == 0:
                cv.px(x, y, cr[3] if (x + y) % 2 == 0 else ib[5])

    # Braided drop cord + brass socket + glowing glass bulb with incandescent white core
    cv.vline(42, 11, 13, ku[0])
    cv.vline(43, 11, 13, ku[2])
    # Brass screw socket (y=14..15)
    cv.rect(41, 14, 44, 15, yl[3])
    cv.px(42, 14, yl[5])
    # Glass bulb (x=40..45, y=16..21)
    bulb_rows = [
        ".yYYy.",
        "yYWWYy",
        "yYWWYy",
        "yYYYYy",
        ".yOOy.",
    ]
    cv.stamp_pattern(
        40,
        16,
        bulb_rows,
        {"y": orng[3], "Y": yl[5], "W": wh[6], "O": orng[4]},
    )

    # --- F. 3/4 Rusted Scrap-Iron & Timber Baseboard (y=44..47, mod-64 seamless!) ---
    for x in range(64):
        rust_patch = ((x // 5) % 3 == 0)
        # 3/4 projecting baseboard top lip at y=44
        cv.px(x, 44, rt[4] if rust_patch else cd[4])
        cv.px(x, 45, br[2] if rust_patch else wd[3])
        cv.px(x, 46, br[1] if rust_patch else wd[2])
        cv.px(x, 47, br[0] if rust_patch else wd[0])
        if x % 8 == 3:
            cv.px(x, 45, st[4])  # Baseboard nail/rivet

    return cv.to_image(pal)


# ==============================================================================
# 5. wl-w12-in-hydroponics-rack.png (64x48, 4x3)
#    수경재배 3단 선반
# ==============================================================================
def build_in_hydroponics_rack(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 48)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    cw = pal.ramp("coolwhite")
    wh = pal.ramp("white")
    pk = pal.ramp("pink")
    pv = pal.ramp("pavement")   # cool violet-purple ramp for UV grow lights
    mp = pal.ramp("maple")
    bl = pal.ramp("blue")
    nv = pal.ramp("navy")
    tl = pal.ramp("teal")
    gl = pal.ramp("glass")
    fl = pal.ramp("foliage")
    gr = pal.ramp("green")
    rd = pal.ramp("red")
    orng = pal.ramp("orange")
    yl = pal.ramp("yellow")

    # --- A. Grounded Contact Shadow (y=44..47) ---
    cv.hline(4, 60, 45, ku[0])
    cv.hline(3, 61, 46, ku[0])
    cv.hline(6, 59, 47, ku[0])

    # --- B. Recessed Back Rack Posts & Rear Cross-Braces (for true 3/4 depth!) ---
    for bx in (8, 46):
        cv.vline(bx, 10, 44, st[1])
        cv.vline(bx + 1, 10, 44, st[2])
    # Subtle rear diagonal wire brace visible in open gaps
    cv.line(10, 14, 45, 39, st[1])
    cv.line(45, 14, 10, 39, st[1])

    # --- C. Unmistakable 3/4 Top Reflector Hood (x=3..52, y=2..11 — 10px deep!) ---
    # Back edge y=2, broad horizontal Vault-white/brushed-steel top plane y=3..9, front bevel y=10..11
    for y in range(2, 12):
        # Slight 3/4 taper on side bevels (x=5..50 at y=2 widening to x=3..52 at y=9)
        inset = max(0, (8 - y) // 3)
        xl = 3 + inset
        xr = 52 - inset
        for x in range(xl, xr + 1):
            if y == 2 or x == xl or x == xr:
                cv.px(x, y, cw[0] if y < 9 else st[0])
            elif y == 9:
                # Crisp bright front-top hood corner highlight!
                cv.px(x, y, wh[6] if x < 46 else cw[5])
            elif y == 10:
                # Front fascia strip of reflector hood
                cv.px(x, y, cw[3] if x < 48 else cw[2])
            elif y == 11:
                cv.px(x, y, st[1])
            else:
                # Smooth Vault coolwhite + brushed steel top hood deck
                cv.px(x, y, cw[4] if (x + y) % 4 != 0 else cw[5])

    # Two recessed heat-dissipation louver vents on the 3/4 top hood (x=10..21 & x=34..45, y=4..7)
    for vx0 in (10, 34):
        cv.rect(vx0, 4, vx0 + 11, 7, st[2])
        cv.hline(vx0 + 1, vx0 + 10, 5, st[0])
        cv.hline(vx0 + 1, vx0 + 10, 6, cw[3])
        cv.hline(vx0 + 1, vx0 + 10, 7, st[1])
    # Central top ballast / digital timer module (x=24..31, y=3..7)
    cv.rect(24, 3, 31, 7, st[1])
    cv.rect(25, 4, 30, 6, st[4])
    cv.hline(25, 30, 4, cw[5])
    cv.px(26, 5, gr[4])  # Green active status LED
    cv.px(28, 5, pk[4])  # UV ballast indicator LED

    # --- D. Three Tiers of UV/LED Grow-Lights + Lush Crops + Blue Nutrient Troughs ---
    def draw_uv_light_strip(y_top: int) -> None:
        # Glowing violet-pink UV/LED tube tucked under hood/trough above (x=6..49)
        for x in range(6, 50):
            # Alternating bright white-pink LED diodes every 3px with purple/pink aura
            is_diode = (x % 3 == 1)
            cv.px(x, y_top, wh[6] if is_diode else pk[4])
            cv.px(x, y_top + 1, pk[3] if is_diode else pv[2])

    def draw_nutrient_trough(y_top: int, tier_idx: int) -> None:
        # y_top..y_top+3 (4px tall):
        #   y_top   : visible 3/4 shimmering cyan-teal nutrient water surface + blue back/front lip!
        #   y_top+1 : bright blue front-top rim bevel
        #   y_top+2..3 : shaded blue tray front wall + Vault stenciled badge
        for x in range(5, 51):
            if x == 5 or x == 50:
                cv.px(x, y_top, bl[0])
                cv.px(x, y_top + 1, bl[0])
                cv.px(x, y_top + 2, bl[0])
                cv.px(x, y_top + 3, nv[0])
            else:
                # Shimmering nutrient water strip along y_top
                water_glint = (x + tier_idx * 3) % 7 == 0
                cv.px(x, y_top, tl[5] if water_glint else (tl[3] if x % 2 == 0 else bl[4]))
                cv.px(x, y_top + 1, bl[5] if x < 45 else bl[4])
                cv.px(x, y_top + 2, bl[3] if x < 46 else bl[2])
                cv.px(x, y_top + 3, nv[1])
        # Small white Vault hydroponics level tag on left front of each trough
        cv.rect(8, y_top + 2, 12, y_top + 2, cw[5])
        cv.px(14, y_top + 2, gr[4])

    # Tier 1 (y=12..22): UV bar (12..13) + 6 Lush Butterhead Lettuce Rosettes (14..18) + Trough (19..22)
    draw_uv_light_strip(12)
    for cx in (10, 17, 24, 31, 38, 45):
        # Sculpted multi-leafed lettuce rosette (NOT flat rectangles!)
        lettuce_rows = [
            ".fGGpGf.",
            "fGLGGGgf",
            "fGGLgGdf",
            ".fgGGdf.",
            "..fddf..",
        ]
        cv.stamp_pattern(
            cx - 4,
            14,
            lettuce_rows,
            {
                "f": fl[0],
                "d": fl[2],
                "g": fl[4],
                "G": fl[5],
                "L": fl[6],
                "p": pk[4],  # subtle pink UV reflection on top leaf tip!
            },
        )
    draw_nutrient_trough(19, 0)

    # Tier 2 (y=23..33): UV bar (23..24) + Cherry Tomato & Basil Bushes (25..29) + Trough (30..33)
    draw_uv_light_strip(23)
    for cx in (11, 20, 29, 38, 45):
        bush_rows = [
            ".fgGGgf.",
            "fGGrRGgf",
            "fgGrrgGf",
            "fdrGGgRf",
            ".ffddff.",
        ]
        cv.stamp_pattern(
            cx - 4,
            25,
            bush_rows,
            {
                "f": fl[0],
                "d": fl[2],
                "g": gr[3],
                "G": fl[5],
                "r": rd[3],
                "R": rd[5],
            },
        )
        # Tiny bright specular dot on ripe cherry tomato!
        cv.px(cx, 26, wh[5])
    draw_nutrient_trough(30, 1)

    # Tier 3 (y=34..44): UV bar (34..35) + Dense Curly Kale & Mini Peppers (36..40) + Trough (41..44)
    draw_uv_light_strip(34)
    for cx in (10, 17, 24, 31, 38, 45):
        kale_rows = [
            ".ftGGtf.",
            "fGtLLtdf",
            "fgGooGdf",
            ".fdGGdf.",
        ]
        cv.stamp_pattern(
            cx - 4,
            37,
            kale_rows,
            {
                "f": fl[0],
                "d": fl[1],
                "g": fl[3],
                "G": fl[4],
                "L": fl[6],
                "t": tl[3],
                "o": orng[4] if (cx % 2 == 0) else fl[5],
            },
        )
    draw_nutrient_trough(41, 2)

    # --- E. Front Vertical Steel Rack Corner Posts (x=4..6 & x=49..51, y=9..46) ---
    for px0 in (4, 49):
        for y in range(9, 47):
            cv.px(px0, y, st[0])
            cv.px(px0 + 1, y, cw[4] if y % 4 != 0 else st[3])  # Slotted rack post holes!
            cv.px(px0 + 2, y, st[2] if px0 == 4 else st[1])
        # Leveling rubber foot pad at y=46
        cv.hline(px0 - 1, px0 + 3, 46, ku[1])

    # --- F. Right-Side Nutrient Reservoir Tube & Circulation Pump (x=52..62, y=13..46) ---
    # 1. Manifold feed pipes connecting reservoir into all 3 troughs (y=19, 30, 41)
    for ty in (19, 30, 41):
        cv.hline(51, 54, ty, cw[4])
        cv.hline(51, 54, ty + 1, st[2])
        cv.px(52, ty, yl[4])  # Brass union fitting

    # Vertical PVC riser manifold (x=53, y=18..38)
    cv.vline(53, 18, 38, cw[3])

    # 2. Translucent Cylindrical Nutrient Reservoir Tank (x=54..61, y=13..35)
    # 3/4 bolted steel top cap (y=13..15)
    cv.hline(55, 60, 13, st[0])
    cv.hline(54, 61, 14, st[5])
    cv.hline(54, 61, 15, st[2])
    cv.px(54, 14, st[0])
    cv.px(61, 14, st[0])
    cv.px(57, 12, yl[4])  # Brass air-bleed valve on tank cap
    cv.px(58, 12, st[1])

    # Clear cylinder body showing glowing teal-blue nutrient liquid from y=19..34
    for y in range(16, 36):
        for x in range(54, 62):
            if x == 54 or x == 61 or y == 35:
                cv.px(x, y, tl[0] if y >= 19 else st[0])
            elif x == 55:
                # Crisp left specular glass highlight
                cv.px(x, y, gl[6] if y < 19 else tl[5])
            elif x == 60:
                cv.px(x, y, gl[2] if y < 19 else tl[1])
            else:
                if y < 19:
                    cv.px(x, y, gl[3])
                elif y == 19:
                    # 3/4 elliptical top meniscus of cyan nutrient solution!
                    cv.px(x, y, tl[5] if x in (56, 57, 58) else tl[4])
                else:
                    # Rising oxygenation bubbles inside teal solution!
                    bubble = (x == 57 and y in (23, 28, 32)) or (x == 58 and y in (25, 30))
                    cv.px(x, y, wh[6] if bubble else (tl[4] if x <= 57 else tl[2]))
        if y in (21, 25, 29, 33):
            cv.px(59, y, cw[5])  # Volume scale ticks

    # 3. Heavy Cast-Iron/Blue Circulation Pump Motor at Base (x=53..62, y=36..45)
    for y in range(36, 46):
        for x in range(53, 63):
            if x == 53 or x == 62 or y == 36 or y == 45:
                cv.px(x, y, st[0])
            elif y == 37:
                cv.px(x, y, bl[4] if x < 59 else st[4])
            elif x >= 59:
                # Motor cooling fins on right housing
                cv.px(x, y, st[4] if (y % 2 == 0) else ku[1])
            else:
                cv.px(x, y, bl[3] if y < 41 else bl[2])
    # Tiny pressure dial + green run LED on pump housing
    cv.rect(55, 39, 56, 40, wh[5])
    cv.px(57, 42, gr[5])

    return cv.to_image(pal)


# ==============================================================================
# 6. wl-w12-in-weapon-mod-bench.png (64x32, 4x2)
#    무기 개조 작업대
# ==============================================================================
def build_in_weapon_mod_bench(pal: PaletteBank) -> Image.Image:
    cv = PixelCanvas(64, 32)
    st = pal.ramp("steel")
    ku = pal.ramp("kuro")
    ib = pal.ramp("ibushi")
    wd = pal.ramp("wood")
    cd = pal.ramp("cedar")
    fw = pal.ramp("floorwood")
    dw = pal.ramp("darkwood")
    rd = pal.ramp("red")
    br = pal.ramp("brick")
    orng = pal.ramp("orange")
    yl = pal.ramp("yellow")
    bl = pal.ramp("blue")
    gl = pal.ramp("glass")
    wh = pal.ramp("white")
    ms = pal.ramp("moss")

    # --- A. Grounded Contact Shadow (y=29..31) ---
    cv.hline(3, 61, 30, ku[0])
    cv.hline(5, 60, 31, ku[0])

    # --- B. Framed Pegboard Back Panel with Hand Tools & Rifle Blueprint (x=3..53, y=1..12) ---
    # Angle-iron frame with 2px 3/4 top cap at y=1..2
    cv.hline(3, 53, 1, st[0])
    cv.hline(4, 52, 2, st[5])  # 3/4 top rim highlight of pegboard frame!
    cv.vline(3, 1, 12, st[0])
    cv.vline(53, 1, 12, st[0])
    cv.vline(4, 2, 12, st[3])
    cv.vline(52, 2, 12, st[1])

    # Perforated pegboard interior (x=5..51, y=3..11)
    for y in range(3, 12):
        for x in range(5, 52):
            is_hole = (x % 2 == 0) and (y % 2 == 0)
            cv.px(x, y, wd[1] if is_hole else cd[2])

    # 1. Hung Wrenches (x=7..12, y=4..10)
    # Large open-end wrench at x=7..8
    cv.px(6, 4, st[5])
    cv.px(8, 4, st[5])
    cv.vline(7, 5, 9, st[5])
    cv.px(7, 10, st[3])
    # Smaller combination wrench at x=10..11
    cv.px(10, 4, st[6])
    cv.vline(10, 5, 8, st[4])
    cv.px(11, 8, st[2])

    # 2. Hung Hacksaw (x=13..21, y=4..8)
    cv.hline(14, 20, 4, st[4])          # Upper bow frame
    cv.vline(20, 4, 7, st[3])           # Front nose post
    cv.hline(15, 20, 7, st[6])          # Bright toothed hacksaw blade!
    cv.rect(13, 5, 14, 7, orng[4])      # Orange pistol grip handle
    cv.px(13, 5, orng[5])

    # 3. Pinned Blue Weapon Blueprint Schematic (x=23..39, y=3..11)
    cv.rect(23, 3, 39, 11, bl[2])
    cv.rect(24, 4, 38, 10, bl[3])
    cv.hline(24, 38, 4, bl[4])
    # Crisp white wireframe rifle silhouette & spec callouts drawn on blueprint!
    cv.hline(26, 36, 7, wh[6])          # Rifle barrel & receiver axis
    cv.rect(26, 7, 28, 8, bl[5])        # Blueprint stock
    cv.rect(29, 6, 32, 7, wh[6])        # Blueprint receiver & scope
    cv.px(31, 8, wh[5])                 # Magazine callout
    cv.px(35, 5, bl[5])                 # Crosshair / dimension tick
    cv.px(36, 5, wh[5])
    # Silver thumbtacks at top corners
    cv.px(24, 4, wh[6])
    cv.px(38, 4, wh[6])

    # 4. Hung Screwdriver & Pliers on Right Pegboard (x=41..50, y=4..10)
    # Red-handled screwdriver (x=42, y=4..9)
    cv.vline(42, 4, 6, rd[4])
    cv.px(42, 4, rd[5])
    cv.vline(42, 7, 9, st[5])
    # Needle-nose pliers (x=45..47, y=4..9)
    cv.px(46, 4, st[5])
    cv.px(46, 5, st[4])
    cv.vline(45, 6, 9, rd[3])
    cv.vline(47, 6, 9, rd[2])
    # Steel T-square / caliper at x=49..50
    cv.hline(49, 51, 4, st[5])
    cv.vline(50, 4, 9, st[4])

    # --- C. Broad 3/4 Oil-Stained Heavy Plank Workbench Top (x=2..54, y=12..21 — 10px deep!) ---
    # 33% of total sprite height = unmistakable horizontal 3/4 tabletop plane!
    for y in range(12, 22):
        inset = max(0, (15 - y) // 2)  # Subtle 3/4 perspective side bevel (x=4..52 -> x=2..54)
        xl = 2 + inset
        xr = 54 - inset
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                cv.px(x, y, st[0] if y >= 19 else wd[0])
            elif y == 12:
                cv.px(x, y, wd[1])  # Seam under pegboard
            elif y == 20:
                # Heavy steel front angle-iron edge guard on workbench lip!
                cv.px(x, y, st[5] if (x % 8 != 0) else st[6])
            elif y == 21:
                cv.px(x, y, st[1])
            elif y in (15, 18):
                # Horizontal plank joints between 3 thick oak bench planks
                cv.px(x, y, wd[2] if (x % 5 != 0) else wd[1])
            else:
                # Warm cedar/floorwood planks with dark gun-oil stain around center rifle work zone
                oil = (19 <= x <= 29 and 15 <= y <= 18 and (x + y) % 2 == 0) or (
                    11 <= x <= 15 and 16 <= y <= 18
                )
                if oil:
                    cv.px(x, y, dw[2] if (x % 3 == 0) else wd[2])
                else:
                    grain = (x // 4 + y) % 3
                    cv.px(x, y, cd[5] if grain == 0 else (fw[4] if grain == 1 else cd[4]))

    # --- D. Props on Workbench Top: Cast-Iron Vise + Rifle + Parts Tray + Soldering Lamp ---
    # 1. Heavy Cast-Iron Bench Vise bolted to front-left benchtop (x=6..14, y=10..22)
    vise_rows = [
        ".bbbbbb..",
        "bBBBBsbb.",
        "bBkkksBdb",
        ".bbbbbbdb",
        "..bBBbdb.",
        "..bsssdb.",
    ]
    cv.stamp_pattern(
        6,
        11,
        vise_rows,
        {"b": bl[0], "B": bl[4], "d": bl[2], "s": st[5], "k": ku[1]},
    )
    # Vise front screw spindle & T-handle bar hanging over front bench edge (x=8..10, y=17..22)
    cv.rect(8, 17, 10, 19, st[3])
    cv.px(9, 18, st[6])
    cv.hline(7, 11, 20, st[5])  # T-bar handle
    cv.px(7, 21, st[2])
    cv.px(11, 21, st[2])

    # 2. Partially Disassembled Rifle Barrel & Receiver Clamped in Vise (x=12..36, y=12..17)
    # Gunmetal barrel extending left-to-right through vise jaws (x=11..28, y=13..14)
    cv.hline(11, 27, 13, st[5])
    cv.hline(11, 27, 14, ku[1])
    cv.px(11, 13, st[6])  # Muzzle brake highlight
    cv.px(12, 12, st[4])  # Front iron sight post
    # Upper receiver & scope rail (x=21..28, y=12..15)
    cv.rect(21, 12, 28, 15, ku[2])
    cv.hline(22, 27, 12, st[5])
    cv.px(24, 13, st[6])  # Ejection port glint
    # Detached walnut rifle buttstock & brass cartridges resting right of receiver (x=29..35, y=14..17)
    cv.rect(30, 14, 35, 16, wd[3])
    cv.hline(30, 34, 14, fw[4])
    cv.vline(35, 14, 17, ku[1])  # Buttpad
    # Three gleaming brass cartridges & steel recoil spring on benchtop (x=20..26, y=17..18)
    for cx in (20, 22, 24):
        cv.px(cx, 17, yl[5])
        cv.px(cx, 18, orng[3])
    # Magnetic steel small-parts tray (x=37..42, y=16..19)
    cv.rect(37, 16, 42, 19, st[1])
    cv.rect(38, 17, 41, 18, st[4])
    cv.px(39, 17, yl[4])
    cv.px(40, 18, rd[3])

    # 3. Brass Soldering Blowlamp + Articulated Work Light on Right Benchtop (x=44..52, y=7..19)
    # Gooseneck work lamp arching from back-right (x=47..52, y=6..12)
    cv.line(51, 12, 50, 7, st[3])
    cv.line(50, 7, 47, 7, st[4])
    cv.rect(45, 7, 48, 9, st[2])
    cv.hline(45, 48, 7, st[5])
    cv.hline(45, 48, 9, yl[5])  # Warm glowing work-light bulb underside!
    cv.px(46, 10, yl[4])
    # Brass soldering blowtorch tank sitting at x=44..47, y=13..18 with tiny blue-white flame!
    cv.rect(44, 15, 47, 18, yl[3])
    cv.vline(45, 15, 18, yl[5])
    cv.px(44, 18, wd[0])
    cv.px(47, 18, wd[0])
    cv.hline(43, 45, 14, yl[4])  # Burner nozzle pointing left
    cv.px(41, 14, gl[6])         # Crisp blue-cyan pilot flame tip!
    cv.px(42, 14, wh[6])

    # --- E. Heavy Steel Frame, Ammo Shelf & Red Tool Drawers (x=3..53, y=22..30) ---
    # Steel square-tube legs at x=4..5, x=23..24, x=51..52
    for lx in (4, 23, 51):
        cv.vline(lx, 22, 30, st[4])
        cv.vline(lx + 1, 22, 30, st[1])
    # Left open lower steel shelf (x=6..22, y=22..29)
    cv.rect(6, 22, 22, 23, ku[0])     # Under-table shadow
    cv.rect(6, 24, 22, 28, ku[1])     # Dark recessed leg bay
    cv.hline(6, 22, 28, st[4])        # Lower steel shelf bar
    cv.hline(6, 22, 29, st[1])
    # Olive-drab steel ammo box (x=7..14, y=24..27) + red oil squirt can (x=17..20, y=24..27)
    cv.rect(7, 24, 14, 27, ms[2])
    cv.hline(7, 14, 24, ms[4])
    cv.px(10, 25, yl[4])              # Stenciled ammo mark
    cv.px(11, 25, yl[4])
    cv.rect(17, 25, 20, 27, rd[3])
    cv.px(18, 25, rd[5])
    cv.px(18, 24, yl[4])              # Brass oil spout

    # Right built-in Red Mechanic's Tool Chest (2 columns x 2 drawers, x=25..50, y=22..29)
    cv.rect(25, 22, 50, 29, rd[0])
    for col_x0, col_x1 in ((26, 37), (39, 49)):
        for dr_y0, dr_y1 in ((23, 25), (26, 28)):
            cv.rect(col_x0, dr_y0, col_x1, dr_y1, rd[3])
            cv.hline(col_x0, col_x1, dr_y0, rd[4])
            cv.hline(col_x0 + 2, col_x1 - 2, dr_y0 + 1, st[5])  # Bright aluminum drawer pull!
            cv.hline(col_x0, col_x1, dr_y1, rd[1])
    # Subtle grease/rust wear on lower drawer corner
    cv.px(38, 27, br[2])
    cv.px(49, 28, br[2])

    # --- F. Right-Side Blue Oxy-Acetylene Cylinder + Brass Regulator & Torch (x=54..62, y=8..30) ---
    # 1. Brass twin-gauge pressure regulator at top of cylinder (x=56..61, y=8..11)
    cv.px(56, 9, wh[6])   # Left micro-gauge dial
    cv.px(56, 8, yl[4])
    cv.px(60, 9, wh[6])   # Right micro-gauge dial
    cv.px(60, 8, yl[4])
    cv.rect(57, 9, 59, 11, yl[4])
    cv.px(58, 9, yl[5])

    # 2. Standing Blue Gas Cylinder with 3/4 rounded dome shoulder (x=56..61, y=12..30)
    for y in range(12, 31):
        for x in range(56, 62):
            if y == 12 and x in (56, 61):
                continue
            if x == 56 or x == 61 or y == 30 or (y == 12 and x in (57, 60)):
                cv.px(x, y, bl[0])
            elif y in (12, 13):
                # 3/4 rounded shoulder dome highlight!
                cv.px(x, y, bl[5] if x <= 58 else bl[4])
            elif x == 57:
                cv.px(x, y, bl[5])
            elif x == 58:
                cv.px(x, y, bl[4])
            elif x == 59:
                cv.px(x, y, bl[3])
            else:
                cv.px(x, y, bl[2])

    # Steel safety chain strapping gas cylinder to right bench leg (y=21..22)
    cv.hline(53, 61, 21, st[5])
    cv.hline(53, 61, 22, ku[1])

    # 3. Red/black twin welding hose looping onto right edge of bench to brass torch wand!
    cv.points([(56, 11), (55, 12), (54, 14), (54, 16), (53, 17), (52, 17)], rd[3])
    cv.points([(55, 13), (55, 15), (54, 17), (53, 18)], ku[1])
    # Brass oxy-acetylene welding torch wand resting on right benchtop (x=49..53, y=16..18)
    cv.hline(50, 52, 16, yl[5])
    cv.px(49, 15, st[6])  # Torch tip
    cv.px(51, 17, yl[3])

    return cv.to_image(pal)


# ==============================================================================
# Batch Entrypoint
# ==============================================================================
SPRITE_BUILDERS = [
    ("wl-w12-fuel-tank-skid.png", build_fuel_tank_skid, (64, 48)),
    ("wl-w12-dead-joshua-cactus.png", build_dead_joshua_cactus, (48, 48)),
    ("wl-w12-in-bunker-wall.png", build_in_bunker_wall, (64, 48)),
    ("wl-w12-in-shanty-wall.png", build_in_shanty_wall, (64, 48)),
    ("wl-w12-in-hydroponics-rack.png", build_in_hydroponics_rack, (64, 48)),
    ("wl-w12-in-weapon-mod-bench.png", build_in_weapon_mod_bench, (64, 32)),
]


def verify_seamless_horizontal(img: Image.Image, name: str) -> None:
    """Verify x=0 and x=w-1 horizontal wrap compatibility on indoor walls."""
    w, h = img.size
    px = img.load()
    for y in range(h):
        left_a = px[0, y][3]
        right_a = px[w - 1, y][3]
        if left_a != right_a:
            raise AssertionError(f"{name}: alpha mismatch across wrap at y={y}: {left_a} vs {right_a}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Worker G45 wasteland-ruins Wave12 sprites.")
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE_PATH)
    parser.add_argument("--out-dir", type=Path, default=DEFAULT_STAGE_DIR)
    args = parser.parse_args()

    pal = PaletteBank(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)

    for filename, builder_fn, expected_size in SPRITE_BUILDERS:
        img = builder_fn(pal)
        if img.size != expected_size:
            raise AssertionError(f"{filename}: expected {expected_size}, got {img.size}")
        if filename in ("wl-w12-in-bunker-wall.png", "wl-w12-in-shanty-wall.png"):
            verify_seamless_horizontal(img, filename)
        out_path = args.out_dir / filename
        img.save(out_path, format="PNG")
        print(f"[OK] {filename:34s} -> {img.size[0]}x{img.size[1]} saved to {out_path}")


if __name__ == "__main__":
    main()
