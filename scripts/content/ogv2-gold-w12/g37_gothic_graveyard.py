#!/usr/bin/env python3
"""Gold Standard 1-Pass Pixel-Art Generator — Worker G37 (`gothic-manor` Graveyard).
Authors the 6 Victorian / Gothic Manor graveyard monuments, dead oak, and funeral
hearse sprites for `tiledata/gothic-manor/ogv2-w12` using ONLY the locked palette
`harness/object-gen-v2/palettes/gothic-manor.json` (`pv=0`, binary alpha `0` or `255`
`av=0`, zero `#000000`):
  1. gm-w12-gargoyle-fountain.png   (64x64, 4x4 — Three-tier crimson gargoyle fountain)
  2. gm-w12-weeping-angel-tomb.png  (48x64, 3x4 — Marble Weeping Angel on Gothic tomb)
  3. gm-w12-open-grave-coffin.png   (48x48, 3x3 — Exhumed grave pit & mahogany coffin)
  4. gm-w12-tombstone-cluster.png   (64x32, 4x2 — Celtic cross & weathered headstones)
  5. gm-w12-dead-oak-ravens.png     (64x80, 4x5 — Gnarled lightning-scarred oak & ravens)
  6. gm-w12-hearse-carriage.png     (80x48, 5x3 — Ornate Victorian funeral hearse)
Anchored to Gold Standard references:
  - harness/object-gen-v2/references/mc-prop-kr-porter-blue-r.png
  - harness/object-gen-v2/references/mc-c-city-tree-keyaki.png
"""
from __future__ import annotations
import argparse
import json
import math
from pathlib import Path
from typing import Sequence
from PIL import Image
Color = tuple[int, int, int, int]
RGB = tuple[int, int, int]
CLEAR: Color = (0, 0, 0, 0)

# ============================================================================
# Locked Palette Loader & Deterministic 3/4 Pixel Canvas
# ============================================================================


class LockedPalette:
    """Strict palette loader over gothic-manor.json with semantic Gothic aliases."""
    ALIASES: dict[str, str] = {"slate": "ibushi", "brass": "yellow", "purple": "pink"}
    def __init__(self, palette_path: Path) -> None:
        raw = json.loads(palette_path.read_text(encoding="utf-8"))
        self.ramps: dict[str, tuple[Color, ...]] = {}
        self.allowed_rgb: set[RGB] = set()
        for name, hex_list in raw["ramps"].items():
            cols: list[Color] = []
            for hx in hex_list:
                s = hx.strip()
                rgb: RGB = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
                if rgb == (0, 0, 0):
                    raise ValueError(f"Pure black #000000 forbidden in ramp {name}")
                self.allowed_rgb.add(rgb)
                cols.append((rgb[0], rgb[1], rgb[2], 255))
            self.ramps[name] = tuple(cols)
        for alias, target in self.ALIASES.items():
            if alias not in self.ramps and target in self.ramps:
                self.ramps[alias] = self.ramps[target]
    def c(self, ramp: str, idx: int) -> Color:
        seq = self.ramps[ramp]
        return seq[max(0, min(len(seq) - 1, idx))]

def h2d(x: int, y: int, seed: int = 0) -> int:
    n = (x * 374761393 + y * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) >> 8) & 0xFF

class PixelCanvas:
    """Integer-grid RGBA pixel canvas with bespoke 3/4 Gothic sculpting primitives."""
    def __init__(self, width: int, height: int, pal: LockedPalette) -> None:
        if width % 16 != 0 or height % 16 != 0:
            raise ValueError(f"Dimensions {width}x{height} must be multiples of 16")
        self.w, self.h, self.pal = width, height, pal
        self.buf: list[Color] = [CLEAR] * (width * height)
    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.w and 0 <= y < self.h
    def get(self, x: int, y: int) -> Color:
        return self.buf[y * self.w + x] if self.in_bounds(x, y) else CLEAR
    def is_opaque(self, x: int, y: int) -> bool:
        return self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 255
    def px(self, x: int, y: int, col: Color | None) -> None:
        if col is not None and self.in_bounds(x, y):
            self.buf[y * self.w + x] = col
    def px_if_empty(self, x: int, y: int, col: Color) -> None:
        if self.in_bounds(x, y) and self.buf[y * self.w + x][3] == 0:
            self.buf[y * self.w + x] = col
    def hline(self, x0: int, x1: int, y: int, col: Color) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.px(x, y, col)
    def vline(self, x: int, y0: int, y1: int, col: Color) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.px(x, y, col)
    def fill_rect(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            for x in range(min(x0, x1), max(x0, x1) + 1):
                self.px(x, y, col)
    def line(self, x0: int, y0: int, x1: int, y1: int, col: Color) -> None:
        dx, sx = abs(x1 - x0), (1 if x0 < x1 else -1)
        dy, sy = -abs(y1 - y0), (1 if y0 < y1 else -1)
        err, x, y = dx + dy, x0, y0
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
    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: Color) -> None:
        if rx <= 0 or ry <= 0:
            return
        for y in range(max(0, int(cx * 0 + cy - ry - 1)), min(self.h - 1, int(cy + ry + 2))):
            ny = (y - cy) / ry
            for x in range(max(0, int(cx - rx - 1)), min(self.w - 1, int(cx + rx + 2))):
                nx = (x - cx) / rx
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)
    def fill_poly(self, pts: Sequence[tuple[float, float]], col: Color) -> None:
        if len(pts) < 3:
            return
        ys = [pt[1] for pt in pts]
        n = len(pts)
        for y in range(max(0, int(min(ys))), min(self.h - 1, int(math.ceil(max(ys)))) + 1):
            sy = y + 0.5
            xs = sorted(
                pts[i][0] + (sy - pts[i][1]) / (pts[(i + 1) % n][1] - pts[i][1]) * (pts[(i + 1) % n][0] - pts[i][0])
                for i in range(n)
                if (pts[i][1] <= sy < pts[(i + 1) % n][1]) or (pts[(i + 1) % n][1] <= sy < pts[i][1])
            )
            for j in range(0, len(xs) - 1, 2):
                xa, xb = int(math.ceil(xs[j] - 0.5)), int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)
    def contact_shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float) -> None:
        self.fill_ellipse(cx, cy, rx, ry, self.pal.c("asphalt", 0))
        self.fill_ellipse(cx - 0.4, cy - 0.3, max(1.0, rx - 1.6), max(1.0, ry - 1.0), self.pal.c("kuro", 0))
    def verify(self) -> tuple[int, int, int]:
        pv = av = pb = 0
        for r, g, b, a in self.buf:
            if a not in (0, 255):
                av += 1
            elif a == 255:
                pb += int((r, g, b) == (0, 0, 0))
                pv += int((r, g, b) not in self.pal.allowed_rgb)
        return pv, av, pb
    def to_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h))
        img.putdata(self.buf)
        return img

# ============================================================================
# Shared Gothic Cemetery Prop & Botanical Micro-Sculptors
# ============================================================================


def draw_moss_tuft(
    cv: PixelCanvas, cx: int, cy: int, size: int = 2, seed: int = 1
) -> None:
    """Clustered 2-5px cemetery moss cushion with top-left sunlit lichen."""
    p = cv.pal
    pts = [(0, 0), (-1, 0), (1, 0), (0, -1)]
    if size >= 2:
        pts.extend([(-1, -1), (1, 1), (0, 1), (-2, 0)])
    if size >= 3:
        pts.extend([(2, 0), (-1, 1), (1, -1), (-2, 1), (2, 1)])
    for dx, dy in pts:
        x, y = cx + dx, cy + dy
        if not cv.in_bounds(x, y):
            continue
        hv = h2d(x, y, seed)
        if dy < 0 or (dy == 0 and dx <= 0 and hv > 90):
            col = p.c("moss", 4 if hv > 180 else 3)
        elif dy == 0:
            col = p.c("moss", 2 if hv > 80 else 3)
        else:
            col = p.c("moss", 1 if hv > 60 else 0)
        cv.px(x, y, col)

def draw_crimson_rose(
    cv: PixelCanvas, cx: int, cy: int, wilted: bool = False, stems_dx: int = -1
) -> None:
    """Micro-sculpted 3/4 crimson cemetery rose bloom with dark foliage stem."""
    p = cv.pal
    cv.px(cx + stems_dx, cy + 1, p.c("foliage", 1))
    cv.px(cx + stems_dx * 2, cy + 2, p.c("foliage", 2))
    cv.px(cx + stems_dx, cy + 2, p.c("moss", 1))
    cv.px(cx - stems_dx, cy + 1, p.c("foliage", 2))
    cv.px(cx, cy + 1, p.c("maple", 1))
    cv.px(cx + 1, cy + 1, p.c("maple", 0))
    cv.px(cx - 1, cy, p.c("red", 2 if wilted else 3))
    cv.px(cx, cy, p.c("red", 1))
    cv.px(cx + 1, cy, p.c("maple", 2))
    cv.px(cx, cy - 1, p.c("red", 3 if wilted else 4))
    cv.px(cx - 1, cy - 1, p.c("red", 4 if not wilted else 2))
    if wilted:
        cv.px(cx + 2, cy + 2, p.c("red", 2))
        cv.px(cx + 3, cy + 2, p.c("maple", 1))

def draw_votive_candle(
    cv: PixelCanvas, x: int, y_base: int, height: int = 5, drip_side: int = -1
) -> None:
    """Melted ivory wax candle with dripping tallow and flickering amber flame."""
    p = cv.pal
    y_top = y_base - height + 1
    for y in range(y_top, y_base + 1):
        cv.px(x, y, p.c("cream", 5 if y < y_base else 4))
        cv.px(x + 1, y, p.c("cream", 3 if y < y_base else 2))
    cv.px(x - 1, y_base, p.c("cream", 4))
    cv.px(x + 2, y_base, p.c("cream", 2))
    if height >= 4:
        drip_x = x - 1 if drip_side < 0 else x + 2
        cv.px(drip_x, y_top + 1, p.c("cream", 5 if drip_side < 0 else 3))
        cv.px(drip_x, y_top + 2, p.c("cream", 4 if drip_side < 0 else 2))
    cv.px(x, y_top - 1, p.c("yellow", 5))
    cv.px(x + 1, y_top - 1, p.c("orange", 4))
    cv.px(x, y_top - 2, p.c("orange", 3))
    cv.px(x - 1, y_top - 1, p.c("yellow", 3))

# ============================================================================
# 1. gm-w12-gargoyle-fountain.png (64x64, 4x4 tiles)
#    Three-tier octagonal/elliptical mossy stone courtyard fountain with
#    dark-crimson rippling water, 3 gargoyle spouts & top gargoyle finial.
# ============================================================================


def oct_ellipse_dist(dx: float, dy: float, rx: float, ry: float) -> float:
    """Blended octagonal-elliptical norm for 3/4 carved Gothic stone basins."""
    nx = abs(dx) / max(0.5, rx)
    ny = abs(dy) / max(0.5, ry)
    ell = math.sqrt(nx * nx + ny * ny)
    oct_n = max(nx, ny, (nx + ny) * 0.735)
    return 0.55 * ell + 0.45 * oct_n

def build_gargoyle_fountain(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(64, 64, pal)
    p = pal
    cx = 31.5
    # --- 1A. Ground Contact Shadow & Stepped Octagonal Stone Plinth (y=49..62) ---
    for y in range(51, 63):
        for x in range(2, 62):
            d = oct_ellipse_dist(x - (cx + 1.0), y - 55.5, 29.0, 6.8)
            if d <= 0.90:
                cv.px(x, y, p.c("kuro", 0))
            elif d <= 1.02:
                cv.px(x, y, p.c("asphalt", 0))
    plinth_cy = 52.5
    plinth_rx, plinth_ry = 27.5, 6.8
    for y in range(47, 61):
        for x in range(3, 61):
            d_top = oct_ellipse_dist(x - cx, y - plinth_cy, plinth_rx, plinth_ry)
            # Vertical step face extruding 3px below the octagonal curb top
            in_front_step = False
            d_step = 9.0
            if y > plinth_cy:
                for lift in (1, 2, 3):
                    dl = oct_ellipse_dist(x - cx, (y - lift) - plinth_cy, plinth_rx, plinth_ry)
                    if dl <= 1.0:
                        in_front_step = True
                        d_step = min(d_step, dl)
            if d_top <= 1.0:
                # 3/4 step top shelf visible around basin base
                ang = math.atan2((y - plinth_cy) / plinth_ry, (x - cx) / plinth_rx)
                hv = h2d(x, y, 11)
                joint = int((ang + math.pi) / (math.pi / 6.0) * 8) % 8 == 0
                if d_top >= 0.93:
                    cv.px(x, y, p.c("stone", 0) if x > cx else p.c("slate", 1))
                elif joint:
                    cv.px(x, y, p.c("slate", 2))
                else:
                    light = 5 if x < cx - 6 else (4 if x < cx + 5 else 3)
                    if hv < 45:
                        light = max(2, light - 1)
                    cv.px(x, y, p.c("stone", light) if (x + y) % 5 else p.c("slate", light))
            elif in_front_step:
                # Vertical front curb risers with ashlar stone joints
                joint_x = (x in (11, 19, 27, 36, 44, 52))
                on_bottom = oct_ellipse_dist(x - cx, (y - 3) - plinth_cy, plinth_rx, plinth_ry) > 0.92
                if on_bottom or x <= 5 or x >= 58:
                    cv.px(x, y, p.c("stone", 0))
                elif joint_x:
                    cv.px(x, y, p.c("slate", 1))
                else:
                    tone = 3 if x < cx - 4 else (2 if x < cx + 8 else 1)
                    if y == int(plinth_cy + 1) and x < cx + 4:
                        tone += 1
                    cv.px(x, y, p.c("stone", tone) if x < cx else p.c("slate", tone))
    # --- 1B. Wide 3/4 Lower Courtyard Basin Wall & Gothic Blind Arcade (y=33..56) ---
    basin_cy = 41.5
    basin_rx, basin_ry = 27.5, 9.5
    for y in range(41, 57):
        t_h = (y - 41.5) / 14.5
        cur_rx = 26.2 - 1.8 * t_h
        cur_ry = 8.4 - 1.2 * t_h
        for x in range(4, 60):
            # Project front apron cylinder/octagon between y=basin_cy and y=basin_cy+12
            dx = x - cx
            if abs(dx) > cur_rx:
                continue
            y_rim_front = basin_cy + cur_ry * math.sqrt(max(0.0, 1.0 - (dx / cur_rx) ** 2))
            if y < y_rim_front - 0.5 or y > y_rim_front + 7.2:
                continue
            rel_y = y - y_rim_front
            nx = dx / cur_rx
            # Border & bottom plinth seam
            if abs(nx) > 0.94 or rel_y > 6.3:
                cv.px(x, y, p.c("stone", 0))
                continue
            if rel_y < 1.3:
                # Deep shadow under overhanging coping lip
                cv.px(x, y, p.c("slate", 0 if nx > 0.1 else 1))
                continue
            # Carved Gothic pointed blind arches around the curved front wall
            panel_u = (dx + 25.0) / 7.2
            frac = panel_u - math.floor(panel_u)
            in_arch_w = 0.20 <= frac <= 0.80
            arch_peak = 1.8 + abs(frac - 0.5) * 3.2
            in_niche = in_arch_w and (rel_y >= arch_peak) and (rel_y <= 5.5)
            hv = h2d(x, y, 23)
            if in_niche:
                shade = 1 if nx > -0.15 else 2
                if rel_y < arch_peak + 0.9:
                    shade = 0
                cv.px(x, y, p.c("slate", shade))
            else:
                base_t = 4 if nx < -0.25 else (3 if nx < 0.25 else 2)
                if hv < 45:
                    base_t = max(1, base_t - 1)
                cv.px(x, y, p.c("stone", base_t) if hv > 70 else p.c("slate", base_t + 1))
    # --- 1C. Lower Basin Coping Rim & Eerie Rippling Dark-Crimson Pool ---
    for y in range(31, 53):
        for x in range(3, 61):
            d_out = oct_ellipse_dist(x - cx, y - basin_cy, basin_rx, basin_ry)
            d_lip_bot = oct_ellipse_dist(x - cx, (y - 1.6) - basin_cy, basin_rx, basin_ry)
            d_in = oct_ellipse_dist(x - cx, y - (basin_cy + 0.3), 23.8, 7.6)
            if d_out > 1.0:
                if y > basin_cy and d_lip_bot <= 1.0:
                    # 2px front thickness of overhanging stone coping lip
                    tone = 2 if x < cx - 3 else (1 if x < cx + 8 else 0)
                    cv.px(x, y, p.c("stone", tone) if tone > 0 else p.c("stone", 0))
                continue
            if d_in > 1.0:
                # 3/4 wide stone coping top surface
                if d_out >= 0.94:
                    cv.px(x, y, p.c("stone", 0) if (x > cx + 6 or y > basin_cy + 3) else p.c("slate", 1))
                elif d_in <= 1.07:
                    # Crisp inner stone edge
                    cv.px(x, y, p.c("stone", 5 if (y > basin_cy and x < cx + 6) else 2))
                else:
                    hv = h2d(x, y, 31)
                    ang = math.atan2(y - basin_cy, x - cx)
                    radial_joint = int((ang + math.pi) / (math.pi / 8.0) * 10) % 10 == 0
                    if radial_joint:
                        cv.px(x, y, p.c("slate", 2))
                    else:
                        sun = 6 if (x < cx - 6 and y < basin_cy + 2) else (5 if x < cx + 5 else 3)
                        if hv < 55:
                            sun -= 1
                        cv.px(x, y, p.c("stone", sun))
            else:
                # Inside lower basin opening: back inner stone wall + crimson blood water
                d_water = oct_ellipse_dist(x - cx, y - (basin_cy + 1.3), 23.4, 7.2)
                if y < basin_cy and d_water > 1.0:
                    # Visible inner stone wall on far north side above blood surface
                    wall_t = 1 if x < cx - 4 else (2 if x < cx + 8 else 3)
                    if y >= basin_cy - 5.2 and d_water > 0.94:
                        wall_t = max(1, wall_t - 1)
                    cv.px(x, y, p.c("slate", wall_t))
                else:
                    # Eerie dark-crimson rippling blood water
                    hv = h2d(x, y, 47)
                    # Distance to 3 gargoyle stream splash centers
                    s1 = math.hypot((x - 18.0) * 0.75, (y - 41.5) * 1.65)
                    s2 = math.hypot((x - 31.5) * 0.75, (y - 45.2) * 1.65)
                    s3 = math.hypot((x - 45.0) * 0.75, (y - 41.5) * 1.65)
                    s_min = min(s1, s2, s3)
                    c_ped = math.hypot((x - cx) * 0.8, (y - 40.5) * 1.6)
                    if d_water > 0.92 and y < basin_cy + 1:
                        # Meniscus shadow along back waterline
                        cv.px(x, y, p.c("maple", 0))
                    elif s_min < 1.5:
                        cv.px(x, y, p.c("purple", 4))
                    elif 2.3 <= s_min <= 3.1 or 4.6 <= s_min <= 5.2:
                        # Pale crimson/purple concentric specular water ripples
                        cv.px(x, y, p.c("red", 4) if (x + y) % 2 == 0 else p.c("purple", 3))
                    elif c_ped < 6.2:
                        cv.px(x, y, p.c("maple", 1 if y < 41 else 2))
                    else:
                        # Deep claret/purple/crimson swirled pool body
                        depth = (y - (basin_cy - 5.0)) / 13.0
                        if depth < 0.30:
                            col = p.c("maple", 1) if hv > 90 else p.c("purple", 0)
                        elif depth < 0.65:
                            col = p.c("red", 2 if hv > 130 else 1) if hv > 55 else p.c("maple", 2)
                        else:
                            col = p.c("red", 3 if hv > 165 else 2) if hv > 70 else p.c("purple", 1)
                        cv.px(x, y, col)
    for sx, sy, ln in ((19, 49, 4), (20, 49, 2), (41, 49, 3), (30, 50, 3)):
        for dy in range(ln):
            cv.px(sx, sy + dy, p.c("maple", 2 if dy == 0 else 1))
    for mx, my, sz in ((9, 43, 3), (14, 49, 2), (24, 56, 2), (47, 54, 2), (53, 44, 2), (12, 55, 2)):
        draw_moss_tuft(cv, mx, my, sz, seed=mx * 7 + my)
    # --- 1D. Central Fluted Pedestal & Middle Fluted Stone Bowl (y=21..42) ---
    for y in range(31, 42):
        for x in range(26, 38):
            dx = x - cx
            if abs(dx) > 5.6:
                continue
            if abs(dx) >= 4.8:
                cv.px(x, y, p.c("stone", 0))
            elif y == 41:
                # Submerged crimson foam collar around column base
                cv.px(x, y, p.c("red", 4 if int(x) % 2 == 0 else 2))
            elif y == 31 or y == 32:
                cv.px(x, y, p.c("slate", 1))
            else:
                flute = int(x) % 2 == 0
                tone = (4 if dx < -1 else 3 if dx < 2 else 2) - (1 if flute else 0)
                cv.px(x, y, p.c("stone", max(1, tone)) if dx < 1 else p.c("slate", max(1, tone)))
    mid_cy = 26.2
    mid_rx, mid_ry = 16.5, 5.2
    for y in range(27, 34):
        t = (y - 27.0) / 6.0
        w_half = 15.2 * (1.0 - 0.58 * t)
        for x in range(15, 49):
            dx = x - cx
            if abs(dx) > w_half:
                continue
            y_rim = mid_cy + mid_ry * math.sqrt(max(0.0, 1.0 - (dx / max(1.0, mid_rx)) ** 2))
            if y < y_rim:
                continue
            if abs(dx) >= w_half - 1.0 or y == 33:
                cv.px(x, y, p.c("stone", 0))
            else:
                lobe = int((dx + 16.0) / 2.5) % 2 == 0
                tone = (4 if dx < -2 else 3 if dx < 4 else 2) - (0 if lobe else 1)
                cv.px(x, y, p.c("stone", max(1, tone)) if dx < 1 else p.c("slate", max(1, tone)))
    for y in range(20, 33):
        for x in range(14, 50):
            d_out = oct_ellipse_dist(x - cx, y - mid_cy, mid_rx, mid_ry)
            d_in = oct_ellipse_dist(x - cx, y - (mid_cy + 0.2), 13.4, 3.8)
            if d_out > 1.0:
                continue
            if d_in > 1.0:
                if d_out >= 0.90:
                    cv.px(x, y, p.c("stone", 0) if (x > cx + 4 or y > mid_cy + 2) else p.c("slate", 1))
                else:
                    sun = 6 if (x < cx - 3 and y <= mid_cy + 1) else (4 if x < cx + 5 else 3)
                    cv.px(x, y, p.c("stone", sun))
            else:
                if y < mid_cy - 1.5:
                    cv.px(x, y, p.c("slate", 2 if x > cx else 1))
                else:
                    rip = abs(x - cx) < 3.5 and abs(y - (mid_cy + 1.0)) < 1.4
                    if rip:
                        cv.px(x, y, p.c("red", 4) if (x + y) % 2 == 0 else p.c("purple", 3))
                    else:
                        cv.px(x, y, p.c("red", 2 if y > mid_cy else 1) if (x + y) % 3 else p.c("maple", 2))
    draw_moss_tuft(cv, 18, 26, 2, seed=71)
    draw_moss_tuft(cv, 44, 27, 2, seed=73)
    # --- 1E. 3 Grotesque Gargoyle Spouts & Trickling Crimson Streams ---
    for gx, gy, gc in (
        (15, 26, p.c("slate", 1)), (16, 25, p.c("stone", 4)), (17, 25, p.c("stone", 5)),
        (15, 27, p.c("stone", 0)), (16, 27, p.c("stone", 4)), (17, 27, p.c("slate", 2)), (18, 27, p.c("stone", 3)),
        (16, 28, p.c("stone", 0)), (17, 28, p.c("maple", 0)), (18, 28, p.c("stone", 2)),
        (15, 25, p.c("stone", 5)),  # horn
    ):
        cv.px(gx, gy, gc)
    for y in range(29, 42):
        sx = 17 if y < 34 else 18
        cv.px(sx, y, p.c("red", 4 if y % 3 == 0 else 3))
        cv.px(sx + 1, y, p.c("maple", 2 if y % 2 == 0 else 1))
    cv.px(17, 41, p.c("purple", 4))
    cv.px(19, 41, p.c("red", 5))
    for gx, gy, gc in (
        (48, 25, p.c("slate", 3)), (47, 25, p.c("stone", 3)), (46, 25, p.c("stone", 4)),
        (48, 27, p.c("stone", 0)), (47, 27, p.c("slate", 2)), (46, 27, p.c("slate", 3)), (45, 27, p.c("stone", 3)),
        (47, 28, p.c("stone", 0)), (46, 28, p.c("maple", 0)), (45, 28, p.c("slate", 1)),
    ):
        cv.px(gx, gy, gc)
    for y in range(29, 42):
        sx = 46 if y < 34 else 45
        cv.px(sx, y, p.c("red", 3 if y % 2 == 0 else 4))
        cv.px(sx - 1, y, p.c("maple", 1 if y % 2 == 0 else 2))
    cv.px(44, 41, p.c("red", 5))
    cv.px(46, 41, p.c("purple", 4))
    for gx, gy, gc in (
        (29, 29, p.c("stone", 4)), (30, 28, p.c("stone", 5)), (33, 28, p.c("slate", 3)), (34, 29, p.c("slate", 2)),
        (29, 30, p.c("stone", 0)), (30, 30, p.c("red", 3)), (31, 30, p.c("stone", 4)), (32, 30, p.c("stone", 3)),
        (33, 30, p.c("red", 3)), (34, 30, p.c("stone", 0)),
        (30, 31, p.c("stone", 3)), (31, 31, p.c("maple", 0)), (32, 31, p.c("maple", 0)), (33, 31, p.c("slate", 2)),
        (30, 32, p.c("stone", 0)), (33, 32, p.c("stone", 0)),
    ):
        cv.px(gx, gy, gc)
    for y in range(32, 46):
        cv.px(31, y, p.c("red", 4 if y % 3 == 1 else 3))
        cv.px(32, y, p.c("maple", 2 if y % 2 == 0 else 3))
        if y in (36, 40, 44):
            cv.px(30, y, p.c("red", 2))
    cv.px(30, 45, p.c("purple", 4))
    cv.px(33, 45, p.c("red", 5))
    # --- 1F. Top Weathered Gargoyle Finial Statue (y=2..26) ---
    for y in range(19, 26):
        for x in range(27, 37):
            if x in (27, 36):
                cv.px(x, y, p.c("stone", 0))
            elif y == 25:
                cv.px(x, y, p.c("red", 3 if x % 2 == 0 else 2))
            elif y == 19:
                cv.px(x, y, p.c("stone", 5 if x < 32 else 3))
            else:
                cv.px(x, y, p.c("stone", 4 if x < 31 else 2) if x < 32 else p.c("slate", 2))
    left_wing = [(28, 9), (24, 3), (21, 2), (18, 6), (17, 12), (19, 15), (21, 13), (23, 16), (25, 14), (27, 16)]
    right_wing = [(35, 9), (39, 3), (42, 2), (45, 6), (46, 12), (44, 15), (42, 13), (40, 16), (38, 14), (36, 16)]
    cv.fill_poly(left_wing, p.c("slate", 3))
    cv.fill_poly(right_wing, p.c("slate", 2))
    cv.line(28, 9, 24, 3, p.c("stone", 6))
    cv.line(24, 3, 21, 2, p.c("stone", 5))
    cv.line(21, 2, 18, 6, p.c("stone", 4))
    cv.line(18, 6, 17, 12, p.c("stone", 0))
    cv.line(23, 5, 20, 14, p.c("slate", 1))
    cv.line(25, 7, 23, 15, p.c("slate", 1))
    for wx, wy in ((18, 13), (19, 15), (21, 14), (23, 16), (25, 15)):
        cv.px(wx, wy, p.c("stone", 0))
    cv.line(35, 9, 39, 3, p.c("stone", 4))
    cv.line(39, 3, 42, 2, p.c("stone", 4))
    cv.line(42, 2, 45, 6, p.c("slate", 3))
    cv.line(45, 6, 46, 12, p.c("stone", 0))
    cv.line(40, 5, 43, 14, p.c("slate", 1))
    cv.line(38, 7, 40, 15, p.c("slate", 1))
    for wx, wy in ((45, 13), (44, 15), (42, 14), (40, 16), (38, 15)):
        cv.px(wx, wy, p.c("stone", 0))
    for y in range(8, 19):
        w_body = 4 if y < 12 else 5
        for x in range(int(32 - w_body), int(32 + w_body)):
            if abs(x - 31.5) >= w_body - 0.6:
                cv.px(x, y, p.c("stone", 0))
            else:
                tone = 5 if x < 30 else (4 if x < 33 else 2)
                cv.px(x, y, p.c("stone", tone) if x < 32 else p.c("slate", tone))
    for tx in (28, 29, 34, 35):
        cv.px(tx, 18, p.c("stone", 5 if tx < 31 else 3))
        cv.px(tx, 19, p.c("stone", 0))
    cv.line(29, 6, 27, 3, p.c("stone", 5))
    cv.px(27, 2, p.c("stone", 6))
    cv.line(34, 6, 36, 3, p.c("slate", 4))
    cv.px(36, 2, p.c("stone", 4))
    cv.fill_rect(29, 5, 34, 10, p.c("stone", 4))
    cv.vline(28, 6, 10, p.c("stone", 0))
    cv.vline(35, 6, 10, p.c("stone", 0))
    cv.hline(29, 34, 5, p.c("stone", 5))
    cv.px(30, 7, p.c("red", 3))
    cv.px(33, 7, p.c("red", 3))
    cv.px(30, 6, p.c("slate", 1))
    cv.px(33, 6, p.c("slate", 1))
    cv.fill_rect(30, 9, 33, 11, p.c("maple", 0))
    cv.px(30, 9, p.c("stone", 6))  # left fang
    cv.px(33, 9, p.c("stone", 5))  # right fang
    for y in range(10, 27):
        cv.px(31, y, p.c("red", 4 if y % 3 == 0 else 3))
        cv.px(32, y, p.c("maple", 2 if y % 2 == 0 else 1))
    cv.px(30, 26, p.c("purple", 4))
    cv.px(33, 26, p.c("red", 5))
    draw_moss_tuft(cv, 22, 6, 1, seed=91)
    draw_moss_tuft(cv, 29, 12, 1, seed=92)
    return cv

# ============================================================================
# 2. gm-w12-weeping-angel-tomb.png (48x64, 3x4 tiles)
#    Pale weathered marble Weeping Angel kneeling/bowed with folded feathered
#    wings atop a carved stepped Gothic stone tomb plinth with roses & candles.
# ============================================================================


def build_weeping_angel_tomb(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 64, pal)
    p = pal
    # --- 2A. Contact Shadow & Stepped Lower Gothic Foundation Slab (y=54..62) ---
    for y in range(57, 63):
        for x in range(2, 46):
            if y == 62 and (x < 6 or x > 42):
                continue
            outer = (x <= 3 or x >= 44 or y == 62)
            cv.px(x, y, p.c("asphalt", 0) if outer else p.c("kuro", 0))
    for y in range(54, 60):
        for x in range(3, 45):
            if x in (3, 44) or y == 59:
                cv.px(x, y, p.c("stone", 0))
            elif y == 54:
                cv.px(x, y, p.c("stone", 5 if x < 26 else 4))
            elif y == 55:
                cv.px(x, y, p.c("stone", 4 if x < 24 else 3) if x < 41 else p.c("slate", 2))
            elif x >= 41:
                # 3/4 right-side depth return of lower step
                cv.px(x, y, p.c("slate", 1))
            else:
                joint = x in (13, 24, 34)
                hv = h2d(x, y, 103)
                if joint:
                    cv.px(x, y, p.c("slate", 1))
                else:
                    tone = 3 if x < 20 else (2 if x < 34 else 1)
                    if y == 56 and x < 30:
                        tone += 1
                    if hv < 45:
                        tone = max(1, tone - 1)
                    cv.px(x, y, p.c("stone", tone) if x < 25 else p.c("slate", tone + 1))
    # --- 2B. Carved Gothic Sarcophagus Plinth & 3/4 Top Ledger Slab (y=35..55) ---
    ledger_poly = [(8, 35), (42, 35), (42, 37), (40, 42), (5, 42)]
    cv.fill_poly(ledger_poly, p.c("stone", 4))
    for y in range(35, 43):
        shift = int((42 - y) * 0.42)
        x_l = 5 + shift
        x_r = 40 + min(2, shift)
        for x in range(x_l, x_r + 1):
            hv = h2d(x, y, 109)
            if x == x_l:
                cv.px(x, y, p.c("slate", 1) if y > 36 else p.c("stone", 0))
            elif x == x_r or y == 35:
                cv.px(x, y, p.c("stone", 0) if x == x_r else p.c("stone", 5))
            elif y == 42:
                # Bright sunlit front cornice bevel
                cv.px(x, y, p.c("coolwhite", 5 if x < 26 else 4))
            else:
                tone = 5 if (x < 22 and y < 40) else (4 if x < 32 else 3)
                if hv < 50:
                    tone -= 1
                cv.px(x, y, p.c("coolwhite", min(5, tone)) if (x + y) % 3 == 0 else p.c("stone", tone))
    cv.hline(5, 40, 43, p.c("stone", 3))
    cv.px(5, 43, p.c("stone", 0))
    cv.px(40, 43, p.c("slate", 1))
    cv.line(40, 43, 42, 38, p.c("slate", 2))
    for y in range(38, 55):
        for x in range(39, 42):
            if y < 43 and x < 40:
                continue
            if x == 41 or y == 54:
                cv.px(x, y, p.c("stone", 0))
            else:
                cv.px(x, y, p.c("slate", 1 if x == 40 else 2))
    for y in range(44, 55):
        for x in range(6, 39):
            if x == 6:
                cv.px(x, y, p.c("stone", 0))
                continue
            if y == 44:
                # Deep cornice overhang shadow
                cv.px(x, y, p.c("slate", 1 if x < 24 else 0))
                continue
            if y == 54:
                cv.px(x, y, p.c("slate", 2 if x < 24 else 1))
                continue
            # Three Gothic pointed blind-arcade niches: left (9..15), center (18..27), right (30..36)
            in_left = 9 <= x <= 15
            in_mid = 18 <= x <= 27
            in_right = 30 <= x <= 36
            niche = False
            if in_left:
                peak = 45 + abs(x - 12)
                niche = y >= peak and y <= 52
            elif in_mid:
                peak = 45 + int(abs(x - 22.5) * 0.8)
                niche = y >= peak and y <= 52
            elif in_right:
                peak = 45 + abs(x - 33)
                niche = y >= peak and y <= 52
            if niche:
                # Recessed slate Gothic panel + raised marble cross inside center arch
                is_cross = in_mid and (
                    (x in (22, 23) and 46 <= y <= 52) or (20 <= x <= 25 and y == 48)
                )
                if is_cross:
                    cv.px(x, y, p.c("coolwhite", 4 if x == 22 else 3))
                else:
                    cv.px(x, y, p.c("slate", 1 if y <= 47 else 2))
            else:
                # Carved Gothic colonnettes & spandrels
                hv = h2d(x, y, 117)
                pilaster = x in (8, 16, 17, 28, 29, 37)
                tone = 4 if x < 18 else (3 if x < 30 else 2)
                if pilaster and x in (8, 17, 29):
                    tone = min(5, tone + 1)
                if hv < 45:
                    tone = max(2, tone - 1)
                cv.px(x, y, p.c("stone", tone) if hv > 60 else p.c("coolwhite", min(4, tone)))
    ivy_pts = [(7, 55), (8, 53), (7, 51), (9, 49), (8, 47), (9, 45), (10, 44), (11, 46)]
    for ix, iy in ivy_pts:
        cv.px(ix, iy, p.c("foliage", 2 if (ix + iy) % 2 == 0 else 1))
        cv.px(ix + 1, iy, p.c("moss", 3 if iy < 50 else 2))
    draw_moss_tuft(cv, 28, 55, 2, seed=121)
    draw_moss_tuft(cv, 38, 54, 1, seed=123)
    # --- 2C. Grand Feathered Marble Angel Wings (y=3..33, drawn behind/around body) ---
    left_wing_outer = [
        (21, 13), (19, 6), (16, 3), (12, 3), (9, 6),
        (7, 12), (7, 19), (9, 25), (12, 30), (16, 32), (19, 27), (21, 20),
    ]
    right_wing_outer = [
        (26, 13), (28, 7), (31, 4), (35, 4), (38, 7),
        (40, 13), (40, 20), (38, 26), (35, 31), (31, 33), (28, 28), (26, 20),
    ]
    cv.fill_poly(left_wing_outer, p.c("coolwhite", 4))
    cv.fill_poly(right_wing_outer, p.c("coolwhite", 3))
    for y in range(3, 34):
        for x in range(6, 42):
            if y >= 35 or not cv.is_opaque(x, y):
                continue
            is_left = x <= 23
            # Check wing boundary for soft coolwhite[0] marble contour
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny < 35 and not cv.is_opaque(nx, ny):
                    edge = True
                    break
            if edge:
                # Top-left sunlit wing arch keeps softer coolwhite[1], shadowed edges get coolwhite[0]
                if is_left and y <= 7 and x <= 17:
                    cv.px(x, y, p.c("coolwhite", 1))
                else:
                    cv.px(x, y, p.c("coolwhite", 0))
                continue
            # Sculpt 3 layered feather tiers inside each wing
            if is_left:
                rx_rel = x - 8
                if y <= 9:
                    # Upper covert arch crest — bright sunlit white marble
                    cv.px(x, y, p.c("white", 6 if y <= 6 else 5))
                elif y <= 19:
                    # Secondary overlapping plumes (3px wide scalloped columns)
                    col_band = rx_rel % 3
                    row_notch = (y + rx_rel // 3) % 4 == 0
                    if row_notch or col_band == 2:
                        cv.px(x, y, p.c("coolwhite", 2))
                    elif col_band == 0:
                        cv.px(x, y, p.c("white", 6 if x < 14 else 5))
                    else:
                        cv.px(x, y, p.c("coolwhite", 4))
                else:
                    # Sweeping primary flight feathers tapering inward
                    diag = (x + y // 2) % 3
                    if diag == 0:
                        cv.px(x, y, p.c("coolwhite", 1 if y > 27 else 2))
                    elif diag == 1:
                        cv.px(x, y, p.c("white", 5 if y < 25 else 4))
                    else:
                        cv.px(x, y, p.c("coolwhite", 3))
            else:
                rx_rel = 39 - x
                if y <= 10:
                    cv.px(x, y, p.c("white", 5 if y <= 6 else 4))
                elif y <= 20:
                    col_band = rx_rel % 3
                    row_notch = (y + rx_rel // 3) % 4 == 0
                    if row_notch or col_band == 2:
                        cv.px(x, y, p.c("coolwhite", 1))
                    elif col_band == 0:
                        cv.px(x, y, p.c("coolwhite", 4))
                    else:
                        cv.px(x, y, p.c("coolwhite", 3))
                else:
                    diag = (x - y // 2) % 3
                    if diag == 0:
                        cv.px(x, y, p.c("coolwhite", 1))
                    elif diag == 1:
                        cv.px(x, y, p.c("coolwhite", 3))
                    else:
                        cv.px(x, y, p.c("coolwhite", 2))
    cv.px(11, 11, p.c("moss", 3))
    cv.px(11, 12, p.c("moss", 2))
    cv.px(36, 14, p.c("moss", 2))
    cv.px(36, 15, p.c("moss", 1))
    # --- 2D. Marble Kneeling Weeping Angel Figure (x=13..34, y=10..39) ---
    for x in range(14, 34):
        cv.px(x, 38, p.c("coolwhite", 3 if x < 24 else 2))
        cv.px(x, 39, p.c("coolwhite", 0))
    cv.px(13, 38, p.c("coolwhite", 0))
    cv.px(34, 38, p.c("coolwhite", 0))
    robe_poly = [(18, 21), (29, 21), (32, 29), (33, 37), (14, 37), (15, 29)]
    cv.fill_poly(robe_poly, p.c("coolwhite", 4))
    for y in range(22, 38):
        half_w = 6.0 + (y - 22) * 0.28
        x_l = int(round(23.5 - half_w))
        x_r = int(round(23.5 + half_w))
        for x in range(x_l, x_r + 1):
            if x == x_l or x == x_r:
                cv.px(x, y, p.c("coolwhite", 0))
                continue
            # Sculpted diagonal/vertical fluted cloth folds + knee highlight at left-front
            fold_pos = (x - x_l + (y - 22) // 4) % 4
            knee_sun = (17 <= x <= 22 and 25 <= y <= 31)
            if y == 37:
                # Scalloped hem resting on cushion
                cv.px(x, y, p.c("coolwhite", 2 if x % 2 == 0 else 1))
            elif fold_pos == 0:
                cv.px(x, y, p.c("white", 6 if (x < 24 or knee_sun) else 5))
            elif fold_pos == 1:
                cv.px(x, y, p.c("white", 5) if x < 25 else p.c("coolwhite", 4))
            elif fold_pos == 2:
                cv.px(x, y, p.c("coolwhite", 3 if x < 26 else 2))
            else:
                cv.px(x, y, p.c("coolwhite", 1 if y > 26 else 2))
    cv.px(16, 36, p.c("moss", 3))
    cv.px(17, 37, p.c("moss", 2))
    cv.px(30, 36, p.c("moss", 2))
    for y in range(14, 23):
        for x in range(17, 31):
            if x in (17, 30):
                cv.px(x, y, p.c("coolwhite", 0))
            elif y <= 16:
                cv.px(x, y, p.c("white", 6 if x < 24 else 5))
            else:
                cv.px(x, y, p.c("coolwhite", 4 if x < 24 else 3))
    cv.hline(18, 28, 18, p.c("white", 6))
    cv.hline(18, 29, 19, p.c("white", 5))
    cv.hline(19, 29, 20, p.c("coolwhite", 3))
    cv.hline(19, 28, 21, p.c("coolwhite", 1))
    cv.px(23, 18, p.c("coolwhite", 3))
    cv.px(24, 19, p.c("white", 6))
    for y in range(9, 18):
        for x in range(19, 28):
            d_head = math.hypot((x - 23.2) / 4.1, (y - 13.2) / 4.2)
            if d_head > 1.0:
                continue
            if d_head >= 0.82 and y <= 13:
                cv.px(x, y, p.c("coolwhite", 0))
            elif y <= 11:
                cv.px(x, y, p.c("white", 6 if x < 24 else 5))
            elif (x + y) % 2 == 0:
                cv.px(x, y, p.c("white", 5) if x < 24 else p.c("coolwhite", 4))
            else:
                cv.px(x, y, p.c("coolwhite", 3 if x < 24 else 2))
    cv.px(21, 11, p.c("moss", 3))
    cv.px(23, 11, p.c("moss", 4))
    cv.px(25, 11, p.c("moss", 2))
    cv.hline(21, 25, 16, p.c("coolwhite", 2))
    cv.hline(22, 24, 17, p.c("coolwhite", 1))
    # --- 2E. Wilted Crimson Roses & Melted Wax Votive Candles ---
    draw_votive_candle(cv, 8, 40, height=5, drip_side=-1)
    draw_votive_candle(cv, 11, 41, height=3, drip_side=1)
    cv.px(9, 42, p.c("cream", 5))
    cv.px(9, 43, p.c("cream", 4))
    cv.px(9, 44, p.c("cream", 3))
    draw_votive_candle(cv, 35, 40, height=4, drip_side=1)
    draw_votive_candle(cv, 37, 54, height=4, drip_side=-1)
    draw_crimson_rose(cv, 18, 40, wilted=True, stems_dx=-1)
    draw_crimson_rose(cv, 22, 41, wilted=True, stems_dx=-1)
    cv.px(25, 54, p.c("red", 2))
    cv.px(26, 54, p.c("maple", 1))
    cv.px(21, 55, p.c("red", 3))
    return cv

# ============================================================================
# 3. gm-w12-open-grave-coffin.png (48x48, 3x3 tiles)
#    Freshly exhumed 3/4 rectangular grave pit with damp soil mound & stones,
#    headstone at north head, sunken half-slid-open mahogany hexagonal coffin
#    with crimson velvet lining, gravedigger's shovel & flickering oil lantern.
# ============================================================================


def build_open_grave_coffin(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(48, 48, pal)
    p = pal
    # --- 3A. Ground Contact Shadows under Turf Collar & Spoil Mound (y=39..46) ---
    cv.contact_shadow_ellipse(17.5, 43.0, 14.0, 3.4)
    cv.contact_shadow_ellipse(36.5, 42.5, 9.5, 3.6)
    # --- 3B. Weathered Gothic Headstone at North Head (x=8..24, y=1..15) ---
    hs_poly = [(9, 14), (8, 6), (11, 2), (19, 2), (22, 6), (22, 14)]
    cv.fill_poly(hs_poly, p.c("stone", 4))
    cv.fill_poly([(20, 2), (22, 3), (24, 7), (24, 14), (22, 14), (22, 6)], p.c("slate", 1))
    for y in range(2, 15):
        for x in range(8, 25):
            if not cv.is_opaque(x, y):
                continue
            edge = any(not cv.is_opaque(nx, ny) for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)))
            if edge:
                if y <= 4 and 11 <= x <= 18:
                    cv.px(x, y, p.c("stone", 0))
                elif x >= 23:
                    cv.px(x, y, p.c("stone", 0))
                else:
                    cv.px(x, y, p.c("stone", 0))
                continue
            if x >= 22:
                cv.px(x, y, p.c("slate", 1 if x == 23 else 2))
                continue
            # Sunlit top-left bevel & carved cross relief
            if y == 3 and 11 <= x <= 19:
                cv.px(x, y, p.c("stone", 6 if x < 16 else 5))
            elif (x == 15 and 5 <= y <= 11) or (13 <= x <= 17 and y == 7):
                cv.px(x, y, p.c("slate", 1))
            elif x == 16 and 5 <= y <= 11:
                cv.px(x, y, p.c("stone", 5))
            else:
                hv = h2d(x, y, 201)
                tone = 4 if x < 16 else 3
                if hv < 55:
                    tone -= 1
                cv.px(x, y, p.c("stone", tone))
    draw_moss_tuft(cv, 10, 5, 2, seed=205)
    draw_moss_tuft(cv, 20, 12, 1, seed=207)
    # --- 3C. Torn Cemetery Turf & Damp Earth Collar Around Grave Pit (x=2..31, y=12..45) ---
    for y in range(12, 46):
        for x in range(2, 32):
            # Organic lumpy outer turf margin (solid connected sod clumps, zero isolated dots!)
            wobble_l = 3 + ((y * 5 + 3) % 3 == 0)
            wobble_r = 29 + ((y * 7 + 1) % 3 == 0)
            wobble_t = 12 + ((x * 3) % 2)
            wobble_b = 44 - ((x * 5 + 2) % 2)
            if x < wobble_l or x > wobble_r or y < wobble_t or y > wobble_b:
                continue
            # Corner rounding
            if (x - wobble_l) + (y - wobble_t) < 2 or (wobble_r - x) + (y - wobble_t) < 2:
                continue
            if (x - wobble_l) + (wobble_b - y) < 2 or (wobble_r - x) + (wobble_b - y) < 2:
                continue
            hv = h2d(x, y, 211)
            on_outer = (
                x <= wobble_l + 1 or x >= wobble_r - 1 or y <= wobble_t + 1 or y >= wobble_b - 1
            )
            if y >= wobble_b - 1:
                cv.px(x, y, p.c("moss", 0) if hv > 80 else p.c("soil", 0))
            elif on_outer:
                cv.px(x, y, p.c("moss", 1 if y > 28 else 2) if hv > 70 else p.c("foliage", 1))
            else:
                # Lush torn cemetery moss/turf transitioning to trampled mud near pit lip
                near_pit = 5 <= x <= 28 and 14 <= y <= 42
                if near_pit:
                    cv.px(x, y, p.c("soil", 2 if hv > 100 else 1))
                else:
                    cv.px(x, y, p.c("moss", 3 if hv > 150 else 2) if hv > 60 else p.c("soil", 2))
    # --- 3D. Sunken 3/4 Rectangular Grave Pit Interior (x=6..27, y=15..42) ---
    cv.hline(6, 27, 14, p.c("soil", 0))
    cv.vline(5, 15, 42, p.c("soil", 0))
    cv.vline(28, 15, 42, p.c("soil", 0))
    cv.hline(6, 27, 42, p.c("soil", 0))
    for y in range(15, 42):
        for x in range(6, 28):
            hv = h2d(x, y, 223)
            if y <= 23 and x >= 9 - (23 - y) // 3:
                # Visible 3/4 north vertical soil cut wall (stratified loam, pebbles, roots)
                depth_y = y - 15
                if depth_y <= 1:
                    col = p.c("soil", 1 if hv > 90 else 2)
                elif depth_y <= 5:
                    col = p.c("soil", 3 if hv > 130 else 2) if x > 12 else p.c("soil", 2)
                else:
                    col = p.c("soil", 1 if hv > 110 else 0)
                cv.px(x, y, col)
            elif x <= 10:
                # Visible 3/4 west/left vertical soil cut wall (deeply shaded)
                tone = 2 if (x >= 8 and y < 28 and hv > 140) else (1 if x >= 7 and y < 34 else 0)
                cv.px(x, y, p.c("soil", tone) if tone > 0 else p.c("darkwood", 0))
            else:
                # Deep subterranean grave floor shadow
                cv.px(x, y, p.c("kuro", 0) if (x + y) % 2 == 0 else p.c("darkwood", 0))
    cv.line(12, 15, 11, 19, p.c("straw", 2))
    cv.px(12, 20, p.c("wood", 3))
    cv.line(22, 15, 23, 18, p.c("straw", 2))
    cv.px(18, 18, p.c("stone", 4))
    cv.px(19, 18, p.c("stone", 2))
    cv.px(9, 25, p.c("stone", 3))
    # --- 3E. Half-Slid-Open Mahogany Hexagonal Toe-Pincher Coffin (x=9..26, y=20..41) ---
    def coffin_span(ry: int, cx_mid: float) -> tuple[int, int]:
        if ry <= 5:
            hw = 3.2 + (ry / 5.0) * 2.6
        else:
            hw = 5.8 - ((ry - 5.0) / 13.0) * 2.8
        return int(round(cx_mid - hw)), int(round(cx_mid + hw))
    for y in range(20, 39):
        ry = y - 20
        xl, xr = coffin_span(ry, 15.5)
        for x in range(xl, xr + 1):
            on_rim = (
                y in (20, 38)
                or x in (xl, xl + 1, xr, xr - 1)
                or (y == 21 and (x <= xl + 2 or x >= xr - 2))
            )
            if x == xl or x == xr or y in (20, 38):
                cv.px(x, y, p.c("darkwood", 0))
            elif on_rim:
                # Beveled dark mahogany coffin box rim
                cv.px(x, y, p.c("wood", 3 if x <= 15 else 2))
            else:
                # Tufted crimson velvet interior lining + pale satin head pillow!
                if ry <= 4 and xl + 2 <= x <= xr - 2:
                    # Pleated ivory satin coffin pillow at head end
                    cv.px(x, y, p.c("cream", 4 if (x + y) % 2 == 0 else 3))
                else:
                    tuft = (x + y) % 3 == 0
                    if tuft:
                        cv.px(x, y, p.c("purple", 2) if y < 29 else p.c("red", 3))
                    else:
                        cv.px(x, y, p.c("red", 2 if x < 16 else 1) if (x * y) % 2 == 0 else p.c("maple", 2))
    for by in (25, 32):
        cv.px(9, by, p.c("brass", 3))
        cv.px(10, by + 1, p.c("brass", 4))
    for y in range(23, 42):
        ry = y - 23
        xl, xr = coffin_span(ry, 19.8)
        if cv.is_opaque(xl - 1, y) and y <= 37:
            cv.px(xl - 1, y, p.c("maple", 0))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y in (23, 41):
                cv.px(x, y, p.c("darkwood", 0))
            elif x == xl + 1 or y == 24:
                # Sunlit 3/4 beveled mahogany edge
                cv.px(x, y, p.c("cedar", 4 if y < 32 else 3))
            elif x == xr - 1 or y == 40:
                # Shaded right/foot bevel + 1px lid thickness
                cv.px(x, y, p.c("darkwood", 2))
            else:
                # Polished mahogany woodgrain lid face
                grain = (x * 2 + y) % 5 == 0
                tone = 4 if (x < 20 and y < 33) else 3
                cv.px(x, y, p.c("wood", tone) if not grain else p.c("darkwood", 3))
    for cy_c in range(27, 36):
        cv.px(20, cy_c, p.c("brass", 4 if cy_c < 32 else 3))
        cv.px(21, cy_c, p.c("brass", 2))
    for cx_c in range(18, 23):
        cv.px(cx_c, 30, p.c("brass", 5 if cx_c <= 20 else 3))
    # --- 3F. Mounded Damp Soil & Rocks Piled on East Side (x=28..46, y=24..44) ---
    mound_poly = [(28, 41), (28, 31), (32, 25), (38, 24), (43, 28), (46, 35), (45, 42), (35, 44)]
    cv.fill_poly(mound_poly, p.c("soil", 3))
    for y in range(24, 45):
        for x in range(28, 47):
            if not cv.is_opaque(x, y) or (x < 29 and y < 30):
                continue
            # Check mound silhouette contour
            on_edge = any(
                not cv.is_opaque(nx, ny)
                for nx, ny in ((x + 1, y), (x, y - 1), (x, y + 1), (x - 1, y))
            )
            if on_edge and (x >= 44 or y >= 43 or y <= 25):
                cv.px(x, y, p.c("soil", 0))
                continue
            hv = h2d(x, y, 251)
            # 3D diagonal ridge lighting from top-left across conical dirt heap
            ridge = (x - 35) * 0.7 + (y - 33) * 0.9
            if ridge < -3.0:
                tone = 5 if hv > 120 else 4
            elif ridge < 1.5:
                tone = 4 if hv > 150 else 3
            elif ridge < 5.5:
                tone = 2 if hv > 70 else 3
            else:
                tone = 1 if hv > 60 else 0
            cv.px(x, y, p.c("soil", tone) if hv > 65 else p.c("earth", max(0, tone - 1)))
    for rx_s, ry_s in ((33, 29), (41, 33), (38, 39), (43, 38)):
        cv.px(rx_s, ry_s, p.c("stone", 5))
        cv.px(rx_s + 1, ry_s, p.c("stone", 3))
        cv.px(rx_s, ry_s + 1, p.c("slate", 2))
        cv.px(rx_s + 1, ry_s + 1, p.c("stone", 0))
    # --- 3G. Iron-Bladed Gravedigger's Shovel Stuck in Mound (x=34..46, y=5..30) ---
    blade_poly = [(35, 22), (40, 23), (39, 28), (36, 30), (34, 27)]
    cv.fill_poly(blade_poly, p.c("steel", 3))
    for y in range(22, 30):
        for x in range(34, 41):
            if (x, y) in ((34, 22), (40, 22)):
                continue
            if cv.get(x, y) == p.c("steel", 3):
                if x == 34 or x == 40 or y == 22:
                    cv.px(x, y, p.c("steel", 0))
                elif x <= 36:
                    cv.px(x, y, p.c("steel", 5 if y < 26 else 4))
                elif x == 37:
                    cv.px(x, y, p.c("steel", 3))
                else:
                    cv.px(x, y, p.c("steel", 1))
    for bx, by, bc in (
        (34, 28, p.c("soil", 4)), (35, 28, p.c("soil", 5)), (36, 29, p.c("soil", 4)),
        (37, 29, p.c("soil", 3)), (38, 28, p.c("soil", 3)), (35, 29, p.c("soil", 2)),
    ):
        cv.px(bx, by, bc)
    for step in range(17):
        sy = 22 - step
        sx = 37 + int(round(step * 6.0 / 16.0))
        cv.px(sx - 1, sy, p.c("wood", 0))
        cv.px(sx, sy, p.c("cedar", 4 if step % 3 else 5))
        cv.px(sx + 1, sy, p.c("wood", 2))
    cv.px(37, 22, p.c("steel", 4))
    cv.px(38, 22, p.c("steel", 2))
    cv.hline(40, 46, 5, p.c("wood", 0))
    cv.hline(40, 46, 6, p.c("cedar", 5))
    cv.hline(40, 46, 7, p.c("wood", 2))
    cv.px(40, 6, p.c("wood", 0))
    cv.px(46, 6, p.c("wood", 0))
    # --- 3H. Flickering Wrought-Iron Oil Lantern at Pit Rim (x=25..32, y=32..43) ---
    for lx, ly in ((25, 42), (32, 39), (32, 40), (32, 41)):
        cv.px(lx, ly, p.c("orange", 2 if ly == 40 else 1))
    cv.hline(27, 30, 32, p.c("kuro", 2))
    cv.px(26, 33, p.c("kuro", 1))
    cv.px(31, 33, p.c("kuro", 1))
    cv.hline(27, 30, 34, p.c("brass", 4))
    cv.hline(26, 31, 35, p.c("kuro", 0))
    for y in range(36, 41):
        cv.px(26, y, p.c("kuro", 0))
        cv.px(31, y, p.c("kuro", 0))
        for x in range(27, 31):
            if (x in (28, 29)) and (37 <= y <= 39):
                cv.px(x, y, p.c("cream", 6) if y == 38 else p.c("yellow", 5))
            else:
                cv.px(x, y, p.c("yellow", 4) if y < 39 else p.c("orange", 4))
    cv.hline(26, 31, 41, p.c("brass", 3))
    cv.px(27, 41, p.c("brass", 5))
    cv.hline(26, 31, 42, p.c("kuro", 0))
    return cv

# ============================================================================
# 4. gm-w12-tombstone-cluster.png (64x32, 4x2 tiles)
#    Cluster of 4 varied 3/4 weathered headstones (tall ringed Celtic cross,
#    tilted R.I.P. slab, broken obelisk stump, mossy footstone) with dead grass,
#    crimson rose offering, and flickering votive candles.
# ============================================================================


def build_tombstone_cluster(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(64, 32, pal)
    p = pal
    # --- 4A. Organic Staggered 3/4 Ground Shadows & Cemetery Earth Bed (y=21..31) ---
    cv.contact_shadow_ellipse(13.0, 27.5, 10.5, 2.8)
    cv.contact_shadow_ellipse(29.5, 28.2, 11.5, 3.0)
    cv.contact_shadow_ellipse(45.5, 26.8, 8.5, 2.6)
    cv.contact_shadow_ellipse(56.0, 28.2, 6.8, 2.6)
    # Irregular damp cemetery soil, sunken kerb stones & mossy turf pockets (y=22..29)
    for y in range(22, 30):
        for x in range(3, 62):
            # Scalloped organic top/bottom edge so ground NEVER looks like a flat bar
            y_top_lim = 23 + int(round(1.4 * math.sin(x * 0.28)))
            y_bot_lim = 28 + (1 if 18 <= x <= 39 or 51 <= x <= 60 else 0)
            if y < y_top_lim or y > y_bot_lim:
                continue
            if (x < 5 or x > 60) and y > 26:
                continue
            hv = h2d(x, y, 307)
            if y == y_bot_lim:
                cv.px(x, y, p.c("soil", 0) if hv > 90 else p.c("kuro", 0))
            elif y == y_bot_lim - 1 and x in (9, 10, 11, 23, 24, 42, 43, 54, 55):
                # Sunken weathered burial plot kerb stone fragments
                cv.px(x, y, p.c("stone", 3 if hv > 100 else 2))
            else:
                if hv > 155:
                    cv.px(x, y, p.c("moss", 2 if y < 26 else 1))
                elif hv > 75:
                    cv.px(x, y, p.c("soil", 2 if y < 27 else 1))
                else:
                    cv.px(x, y, p.c("straw", 1 if y < 26 else 0))
    # Background dead autumn grass blades sprouting behind monuments (drawn first)
    for gx, gy_b, gh in (
        (3, 25, 5), (5, 24, 6), (19, 23, 5), (21, 22, 5),
        (38, 22, 5), (40, 22, 6), (50, 23, 5), (61, 26, 4),
    ):
        for dy in range(gh):
            bend = -1 if (dy >= 3 and gx % 2 == 0) else (1 if dy >= 3 else 0)
            col = p.c("straw", min(4, 1 + dy // 2)) if gx % 3 else p.c("moss", min(3, 1 + dy // 2))
            cv.px(gx + bend, gy_b - dy, col)
    # --- 4B. Monument 3 (Back-Right): Broken Gothic Obelisk Stump (x=39..50, y=6..25) ---
    # 3/4 square pedestal base (x=39..50, y=18..25: front x=39..47, 3/4 right side x=48..50)
    for y in range(18, 26):
        for x in range(39, 51):
            if x in (39, 50) or y == 25:
                cv.px(x, y, p.c("stone", 0))
            elif y == 18:
                cv.px(x, y, p.c("stone", 5 if x < 47 else 3))
            elif x >= 47:
                cv.px(x, y, p.c("slate", 1 if x == 49 else 2))
            elif y == 19:
                cv.px(x, y, p.c("stone", 4))
            else:
                cv.px(x, y, p.c("stone", 3 if x < 44 else 2))
    # Tapered obelisk shaft sheared off at jagged diagonal fracture (x=41..48, y=6..18)
    for y in range(6, 18):
        # Jagged diagonal fracture line across top (left side taller y=6, right side sheared y=10)
        frac_top = 6 + (x_frac := 0)
        for x in range(41, 49):
            jagged_y = 6 + (x - 41) // 2 + (1 if x in (43, 46) else 0)
            if y < jagged_y:
                continue
            if x in (41, 48):
                cv.px(x, y, p.c("stone", 0))
            elif y == jagged_y:
                # Freshly fractured pale inner limestone core along break!
                cv.px(x, y, p.c("stone", 6 if x < 45 else 5))
            elif y == jagged_y + 1:
                cv.px(x, y, p.c("coolwhite", 4 if x < 45 else 3))
            elif x >= 46:
                # 3/4 right side face of obelisk shaft
                cv.px(x, y, p.c("slate", 2 if y < 13 else 1))
            else:
                hv = h2d(x, y, 313)
                cv.px(x, y, p.c("stone", 4 if (x <= 43 and hv > 60) else 3))
    # Fallen pyramidal obelisk tip resting on ground at (x=48..53, y=23..27)
    tip_poly = [(48, 25), (51, 23), (53, 25), (50, 27)]
    cv.fill_poly(tip_poly, p.c("stone", 4))
    cv.px(50, 24, p.c("stone", 5))
    cv.px(52, 25, p.c("slate", 2))
    cv.hline(49, 52, 27, p.c("stone", 0))
    # --- 4C. Monument 2 (Left): Tilted Arched R.I.P. Slab (x=4..20, y=5..27) ---
    # Leans ~7 degrees left (top shifted -2px left relative to base) with 3px 3/4 right thickness
    for y in range(5, 27):
        tilt = int(round((20 - y) * 0.14))
        cx_s = 11.5 - tilt
        if y < 10:
            dy_a = 10 - y
            hw = math.sqrt(max(0.0, 6.2 * 6.2 - (dy_a * 1.15) ** 2))
        else:
            hw = 6.2
        xl = int(round(cx_s - hw))
        xr_front = int(round(cx_s + hw - 2.2))
        xr_side = int(round(cx_s + hw + 0.6))
        if xl >= xr_side:
            continue
        for x in range(xl, xr_side + 1):
            if x == xl or x == xr_side or y == 5 or y == 26:
                cv.px(x, y, p.c("stone", 0))
            elif x > xr_front:
                # 3/4 right-side thickness plane
                cv.px(x, y, p.c("slate", 1 if x == xr_side - 1 else 2))
            elif y <= 7:
                # Sunlit 3/4 arched top bevel
                cv.px(x, y, p.c("stone", 6 if x < cx_s else 5))
            else:
                # Chiseled recessed panel & R.I.P. + micro-cross relief
                in_panel = (xl + 2 <= x <= xr_front - 1) and (9 <= y <= 23)
                hv = h2d(x, y, 331)
                if in_panel:
                    cv.px(x, y, p.c("stone", 3 if hv > 80 else 2))
                else:
                    cv.px(x, y, p.c("stone", 4 if x < cx_s else 3))
    # Chisel crisp readable micro-cross (y=9..13) & "R.I.P" glyphs (y=15..18) on tilted slab
    cv.vline(10, 9, 13, p.c("slate", 1))
    cv.hline(9, 11, 10, p.c("slate", 1))
    cv.vline(11, 9, 13, p.c("stone", 5))
    # Tiny crisp pixel letters/grooves suggesting R · I · P + epitaph row
    for rx_p, ry_p in (
        (7, 15), (7, 16), (7, 17), (8, 15), (8, 16),   # R
        (10, 15), (10, 16), (10, 17),                  # I
        (12, 15), (12, 16), (12, 17), (13, 15), (13, 16),  # P
        (8, 20), (9, 20), (10, 20), (11, 20), (12, 20),
        (9, 22), (10, 22), (11, 22),
    ):
        cv.px(rx_p, ry_p, p.c("slate", 1))
    # Diagonal age crack & moss cap on tilted headstone shoulder
    cv.line(14, 12, 12, 15, p.c("slate", 0))
    draw_moss_tuft(cv, 7, 8, 2, seed=337)
    draw_moss_tuft(cv, 6, 24, 2, seed=339)
    # --- 4D. Monument 1 (Center Hero): Tall Ringed Celtic Stone Cross (x=21..38, y=1..28) ---
    # 3/4 Two-stepped carved Celtic plinth (x=21..38, y=21..28)
    for y in range(21, 28):
        xl = 22 if y < 24 else 21
        xr_f = 34 if y < 24 else 35
        xr_s = 37 if y < 24 else 38
        for x in range(xl, xr_s + 1):
            if x in (xl, xr_s) or y == 27:
                cv.px(x, y, p.c("stone", 0))
            elif y in (21, 24) and x <= xr_f:
                cv.px(x, y, p.c("stone", 5 if x < 30 else 4))
            elif x > xr_f:
                cv.px(x, y, p.c("slate", 1 if x == xr_s - 1 else 2))
            else:
                cv.px(x, y, p.c("stone", 3 if x < 29 else 2) if y != 23 else p.c("slate", 2))
    # Pierced Celtic Nimbus Ring (centered at (28.5, 9.5), outer r=6.3, inner r=4.1)
    # Drawn BEFORE cross shaft/arms so quadrant holes stay cleanly open!
    rcx, rcy = 28.5, 9.5
    for y in range(3, 17):
        for x in range(22, 36):
            d = math.hypot(x - rcx, y - rcy)
            d_side = math.hypot((x - 1.3) - rcx, y - rcy)
            if 4.0 <= d <= 6.2:
                if d >= 5.5 or d <= 4.5:
                    cv.px(x, y, p.c("stone", 0) if x > rcx + 2 else p.c("slate", 1))
                else:
                    cv.px(x, y, p.c("stone", 5 if (x < rcx and y < rcy) else 3))
            elif x > rcx and 4.0 <= d_side <= 6.1:
                # 3/4 right-side thickness of Celtic ring
                cv.px_if_empty(x, y, p.c("slate", 1))
    # Tall tapered Celtic shaft (x=26..32, y=1..21) & horizontal crossbeam (x=21..37, y=7..12)
    for y in range(1, 22):
        for x in range(26, 33):
            if x in (26, 32) or y == 1:
                cv.px(x, y, p.c("stone", 0))
            elif y == 2 and x <= 30:
                cv.px(x, y, p.c("stone", 6 if x < 29 else 5))
            elif x >= 31:
                cv.px(x, y, p.c("slate", 1))
            else:
                # Braided Celtic interlace carving down shaft
                braid = (x + y) % 2 == 0 and x in (28, 29) and y not in (8, 9, 10)
                if braid:
                    cv.px(x, y, p.c("slate", 2) if y % 3 else p.c("stone", 5))
                else:
                    cv.px(x, y, p.c("stone", 4 if x <= 28 else 3))
    for y in range(7, 13):
        for x in range(21, 38):
            if x in (21, 37) or (y in (7, 12) and not (27 <= x <= 30)):
                if y == 7 and 22 <= x <= 34:
                    cv.px(x, y, p.c("stone", 0))
                elif y == 12 and not (27 <= x <= 31):
                    cv.px(x, y, p.c("stone", 0))
                elif x in (21, 37):
                    cv.px(x, y, p.c("stone", 0))
            elif x >= 35:
                # 3/4 right end face of horizontal cross arm
                cv.px(x, y, p.c("slate", 1))
            elif y == 8 and not (28 <= x <= 29):
                cv.px(x, y, p.c("stone", 6 if x < 29 else 4))
            else:
                braid = (x + y) % 2 == 0 and y in (9, 10)
                cv.px(x, y, p.c("stone", 5 if braid and x < 31 else (4 if x < 29 else 3)))
    # Raised central Celtic jewel/boss at crossing (28..29, 9..10)
    cv.px(28, 9, p.c("stone", 6))
    cv.px(29, 9, p.c("stone", 5))
    cv.px(28, 10, p.c("stone", 4))
    cv.px(29, 10, p.c("slate", 2))
    draw_moss_tuft(cv, 23, 8, 1, seed=347)
    draw_moss_tuft(cv, 23, 24, 2, seed=349)
    # --- 4E. Monument 4 (Foreground Right): Mossy Footstone (x=52..61, y=15..28) ---
    for y in range(15, 29):
        hw = 3.5 if y == 15 else (4.5 if y >= 17 else 4.0)
        xl = int(round(56.0 - hw))
        xr = int(round(56.0 + hw))
        for x in range(xl, xr + 1):
            if x in (xl, xr) or y in (15, 28):
                cv.px(x, y, p.c("slate", 0))
            elif x >= xr - 1:
                cv.px(x, y, p.c("slate", 1))
            else:
                hv = h2d(x, y, 353)
                cv.px(x, y, p.c("slate", 4 if (x < 56 and y < 20) else (3 if hv > 90 else 2)))
    # Thick cushion moss blanket across top & left shoulder of footstone
    draw_moss_tuft(cv, 55, 16, 3, seed=359)
    draw_moss_tuft(cv, 58, 18, 2, seed=361)
    # --- 4F. Foreground Dead Grass Tufts, Crimson Rose Bouquet & Votive Candles ---
    draw_crimson_rose(cv, 16, 25, wilted=False, stems_dx=-1)
    draw_crimson_rose(cv, 19, 26, wilted=True, stems_dx=-1)
    draw_votive_candle(cv, 36, 26, height=4, drip_side=-1)
    draw_votive_candle(cv, 39, 27, height=3, drip_side=1)
    draw_votive_candle(cv, 50, 27, height=3, drip_side=-1)
    # Foreground dry grass blades overlapping lower plinth edges
    for fx, fy in ((11, 27), (12, 26), (33, 27), (34, 26), (45, 26), (46, 25), (59, 28)):
        cv.px(fx, fy, p.c("straw", 3))
        cv.px(fx, fy + 1, p.c("straw", 1))
    return cv

# ============================================================================
# 5. gm-w12-dead-oak-ravens.png (64x80, 4x5 tiles)
#    Gnarled, lightning-scarred ancient dead oak with furrowed 3D bark, hollow
#    knot hole, twisted roots clutching mossy skull & stones, sweeping gnarled
#    limbs & connected twig forks, 2 glossy blue-black ravens & dead leaves.
# ============================================================================


def sample_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int,
) -> list[tuple[float, float]]:
    pts: list[tuple[float, float]] = []
    for i in range(steps + 1):
        t = i / max(1, steps)
        u = 1.0 - t
        x = u * u * p0[0] + 2 * u * t * p1[0] + t * t * p2[0]
        y = u * u * p0[1] + 2 * u * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts

def sculpt_gnarled_limb(
    cv: PixelCanvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    r_start: float,
    r_end: float,
    seed: int = 1,
) -> None:
    """Sculpt a continuous 3D furrowed oak limb along a quadratic curve (zero stick lines)."""
    p = cv.pal
    length_est = math.hypot(p1[0] - p0[0], p1[1] - p0[1]) + math.hypot(p2[0] - p1[0], p2[1] - p1[1])
    steps = max(24, int(length_est * 3.0))
    pts = sample_quad_bezier(p0, p1, p2, steps)
    # Accumulate minimum normalized radial distance and local tangent/normal per pixel
    best: dict[tuple[int, int], tuple[float, float, float, float]] = {}
    for idx, (cx, cy) in enumerate(pts):
        t = idx / steps
        gnarl = 1.0 + 0.12 * math.sin(t * 9.5 + seed)
        rad = max(0.68, (r_start * (1.0 - t) + r_end * t) * gnarl)
        i_prev = max(0, idx - 1)
        i_next = min(steps, idx + 1)
        tx = pts[i_next][0] - pts[i_prev][0]
        ty = pts[i_next][1] - pts[i_prev][1]
        tlen = max(1e-4, math.hypot(tx, ty))
        tx /= tlen
        ty /= tlen
        x0 = max(0, int(math.floor(cx - rad - 1)))
        x1 = min(cv.w - 1, int(math.ceil(cx + rad + 1)))
        y0 = max(0, int(math.floor(cy - rad - 1)))
        y1 = min(cv.h - 1, int(math.ceil(cy + rad + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x + 0.5) - cx
                dy = (y + 0.5) - cy
                d = math.hypot(dx, dy)
                if d <= rad:
                    nd = d / rad
                    prev = best.get((x, y))
                    if prev is None or nd < prev[0]:
                        # Signed cross-axis position (-1 = sunward top-left side, +1 = shadow side)
                        sun_dot = (dx * -0.68 + dy * -0.73) / max(0.35, rad)
                        best[(x, y)] = (nd, sun_dot, rad, t)
    for (x, y), (nd, sun_dot, rad, _t) in best.items():
        hv = h2d(x, y, seed)
        if rad <= 1.25:
            # Fine gnarled terminal forks — connected 1-2px twigs with bark warmth
            if sun_dot > 0.05:
                cv.px(x, y, p.c("wood", 3 if hv > 90 else 2))
            else:
                cv.px(x, y, p.c("darkwood", 1 if hv > 70 else 0))
            continue
        if nd >= 0.84:
            # Soft material-colored bark contour
            cv.px(x, y, p.c("wood", 0) if sun_dot > 0.15 else p.c("kuro", 0))
            continue
        furrow = ((x * 2 + y) % 4 == 0) and (hv < 150)
        if sun_dot > 0.32:
            if furrow:
                col = p.c("wood", 2)
            else:
                col = p.c("cedar", 3) if hv > 175 else (p.c("wood", 4) if hv > 80 else p.c("slate", 3))
        elif sun_dot > -0.15:
            if furrow:
                col = p.c("darkwood", 1)
            else:
                col = p.c("wood", 2) if hv > 95 else p.c("slate", 2)
        else:
            col = p.c("darkwood", 1 if hv > 110 else 0) if hv > 55 else p.c("kuro", 1)
        cv.px(x, y, col)

def build_dead_oak_ravens(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(64, 80, pal)
    p = pal
    # --- 5A. Grounded Root Shadow & Damp Graveyard Earth Base (y=67..78) ---
    cv.contact_shadow_ellipse(32.0, 72.5, 23.5, 5.2)
    for y in range(69, 77):
        for x in range(11, 54):
            d = math.hypot((x - 32.0) / 21.0, (y - 72.0) / 4.2)
            if d <= 0.92 and h2d(x, y, 501) > 120:
                cv.px(x, y, p.c("soil", 1 if y < 73 else 0))
    # --- 5B. Mossy Stones (Right Root Pocket) & Back Root Buttresses ---
    # Back-left & back-right stabilizing roots
    sculpt_gnarled_limb(cv, (27, 56), (17, 63), (9, 70), 3.6, 1.1, seed=503)
    sculpt_gnarled_limb(cv, (37, 56), (48, 63), (55, 70), 3.6, 1.1, seed=505)
    # Weathered mossy boulders wedged inside right root pocket (x=42..52, y=64..73)
    cv.fill_ellipse(47.0, 68.5, 5.0, 3.8, p.c("stone", 3))
    for y in range(64, 73):
        for x in range(42, 53):
            d = math.hypot((x - 47.0) / 5.0, (y - 68.5) / 3.8)
            if d > 1.0:
                continue
            if d > 0.82:
                cv.px(x, y, p.c("stone", 0))
            elif x < 47 and y < 68:
                cv.px(x, y, p.c("stone", 5 if y == 65 else 4))
            elif x < 49 and y < 70:
                cv.px(x, y, p.c("slate", 3))
            else:
                cv.px(x, y, p.c("slate", 1))
    draw_moss_tuft(cv, 46, 65, 2, seed=509)
    # --- 5C. Massive Twisted Furrowed Oak Trunk & Primary Crown Boughs ---
    # Core S-curved ancient trunk (flared collar y=61 -> waist y=44 -> crown fork y=28)
    sculpt_gnarled_limb(cv, (32, 62), (29, 45), (32, 28), 8.2, 6.2, seed=511)
    sculpt_gnarled_limb(cv, (26, 61), (27, 52), (30, 40), 4.8, 3.4, seed=513)
    sculpt_gnarled_limb(cv, (38, 61), (36, 51), (34, 38), 4.8, 3.4, seed=515)
    # 4 Major Sweeping Gnarled Primary Boughs + Secondary Limbs + Connected Twig Forks
    # 1) Sweeping Left Bough (raven perch limb!)
    sculpt_gnarled_limb(cv, (29, 32), (18, 25), (6, 21), 4.6, 1.4, seed=521)
    sculpt_gnarled_limb(cv, (19, 25), (12, 16), (6, 10), 2.5, 0.85, seed=522)
    sculpt_gnarled_limb(cv, (12, 16), (14, 9), (11, 4), 1.5, 0.75, seed=523)
    sculpt_gnarled_limb(cv, (15, 26), (9, 32), (4, 36), 2.2, 0.80, seed=524)
    sculpt_gnarled_limb(cv, (22, 36), (14, 39), (8, 44), 2.1, 0.75, seed=525)
    # 2) Left-Center Skyward Fork
    sculpt_gnarled_limb(cv, (30, 29), (25, 17), (19, 5), 3.8, 0.90, seed=531)
    sculpt_gnarled_limb(cv, (25, 17), (28, 10), (27, 3), 2.1, 0.80, seed=532)
    sculpt_gnarled_limb(cv, (22, 11), (17, 10), (14, 7), 1.4, 0.75, seed=533)
    # 3) Right-Center Lightning-Shattered Spire
    sculpt_gnarled_limb(cv, (34, 29), (39, 17), (46, 5), 3.8, 0.90, seed=541)
    sculpt_gnarled_limb(cv, (38, 18), (34, 10), (35, 4), 2.2, 0.85, seed=542)
    sculpt_gnarled_limb(cv, (42, 11), (48, 10), (52, 6), 1.5, 0.75, seed=543)
    # 4) Sweeping Right Bough (second raven perch limb!)
    sculpt_gnarled_limb(cv, (35, 33), (46, 28), (59, 25), 4.5, 1.3, seed=551)
    sculpt_gnarled_limb(cv, (44, 28), (51, 19), (58, 13), 2.4, 0.85, seed=552)
    sculpt_gnarled_limb(cv, (49, 28), (54, 34), (60, 38), 2.1, 0.80, seed=553)
    sculpt_gnarled_limb(cv, (39, 38), (47, 41), (53, 45), 1.9, 0.75, seed=554)
    # --- 5D. Foreground Clutching Roots & Half-Buried Mossy Skull (y=58..76) ---
    # Muscular foreground roots curving AROUND the skull pocket & gripping earth
    sculpt_gnarled_limb(cv, (26, 58), (18, 64), (13, 74), 3.1, 0.95, seed=561)
    sculpt_gnarled_limb(cv, (31, 60), (29, 68), (33, 76), 3.0, 0.95, seed=562)
    sculpt_gnarled_limb(cv, (36, 59), (41, 67), (47, 75), 3.2, 0.95, seed=563)
    # Mossy human skull nestled cleanly inside left-front root cradle (x=19..26, y=65..73)
    cv.fill_ellipse(22.5, 68.5, 3.7, 3.3, p.c("cream", 4))
    for y in range(65, 73):
        for x in range(19, 27):
            d = math.hypot((x - 22.5) / 3.8, (y - 68.5) / 3.5)
            if d > 1.0:
                continue
            if d >= 0.82:
                cv.px(x, y, p.c("stone", 0))
            elif y <= 67:
                cv.px(x, y, p.c("cream", 5 if x < 23 else 3))
            else:
                cv.px(x, y, p.c("stone", 5 if x < 23 else 3))
    # Dark eye orbits, nasal cavity, jaw teeth & moss crown on skull
    for ex, ey in ((20, 68), (21, 68), (20, 69), (23, 68), (24, 68), (24, 69)):
        cv.px(ex, ey, p.c("kuro", 0))
    cv.px(22, 70, p.c("soil", 0))
    for tx in (20, 22, 24):
        cv.px(tx, 71, p.c("cream", 4))
        cv.px(tx + 1, 71, p.c("stone", 1))
    cv.px(21, 65, p.c("moss", 3))
    cv.px(22, 65, p.c("moss", 4))
    cv.px(23, 66, p.c("moss", 2))
    draw_moss_tuft(cv, 28, 69, 2, seed=567)
    draw_moss_tuft(cv, 38, 70, 2, seed=569)
    # --- 5E. Jagged Lightning Scar & Deep Hollow Knot Hole (y=17..54) ---
    scar_path = [
        (35, 17), (34, 20), (35, 23), (33, 26), (34, 29),
        (32, 32), (33, 35), (31, 38), (32, 41), (31, 43),
    ]
    for i in range(len(scar_path) - 1):
        x0, y0 = scar_path[i]
        x1, y1 = scar_path[i + 1]
        cv.line(x0 - 1, y0, x1 - 1, y1, p.c("kuro", 0))
        cv.line(x0, y0, x1, y1, p.c("cedar", 5))
        cv.line(x0 + 1, y0, x1 + 1, y1, p.c("straw", 3))
    for y in range(42, 54):
        for x in range(27, 36):
            d = math.hypot((x - 31.0) / 4.2, (y - 47.5) / 5.5)
            if d <= 1.0:
                sun = (x <= 31 and y <= 48)
                if d >= 0.72:
                    cv.px(x, y, p.c("cedar", 4 if sun else 2) if sun else p.c("darkwood", 2))
                else:
                    cv.px(x, y, p.c("kuro", 0) if y < 51 else p.c("ink", 0))
    # --- 5F. Sparse Clinging Dead Autumn Oak Leaves & Fallen Leaves ---
    leaf_clusters = [
        (6, 19), (12, 7), (20, 6), (45, 7), (56, 15),
        (58, 26), (57, 37), (6, 35), (9, 43),
        (14, 73), (36, 74), (50, 72),
    ]
    for lx, ly in leaf_clusters:
        cv.px(lx, ly, p.c("rooftile", 4))
        cv.px(lx + 1, ly, p.c("brick", 3))
        cv.px(lx, ly + 1, p.c("cha", 3))
        if ly < 60:
            cv.px(lx - 1, ly + 1, p.c("maple", 2))
    # --- 5G. 2 Glossy Blue-Black Ravens Perched on Upper Boughs ---
    # Helper to draw a crisp 3/4 glossy blue-black raven (facing +1 right or -1 left)
    def draw_raven(rx: int, ry: int, dir_x: int) -> None:
        for dt in range(1, 5):
            cv.px(rx - dir_x * (3 + dt), ry + 1 + dt // 2, p.c("kuro", 0))
            cv.px(rx - dir_x * (2 + dt), ry + 2 + dt // 2, p.c("navy", 1))
        for dy in range(-3, 3):
            for dx in range(-3, 4):
                wx = rx + dx * dir_x
                wy = ry + dy
                if dx * dx * 0.7 + dy * dy * 1.1 <= 7.2:
                    if dy == -2 and -2 <= dx <= 1:
                        col = p.c("navy", 3 if dx == -1 else 2)
                    elif dy == -1 and -2 <= dx <= 1:
                        col = p.c("navy", 4 if dx == 0 else 2)
                    elif dy >= 1:
                        col = p.c("kuro", 0)
                    else:
                        col = p.c("kuro", 1)
                    cv.px(wx, wy, col)
        hx = rx + 3 * dir_x
        hy = ry - 4
        for dy in range(-2, 2):
            for dx in range(-1, 3):
                if abs(dx - 0.4) + abs(dy) <= 2.4:
                    col = p.c("navy", 3) if dy == -2 else p.c("kuro", 1 if dy < 1 else 0)
                    cv.px(hx + dx * dir_x, hy + dy, col)
        cv.px(hx + 3 * dir_x, hy - 1, p.c("slate", 4))
        cv.px(hx + 4 * dir_x, hy, p.c("kuro", 2))
        cv.px(hx + 3 * dir_x, hy, p.c("yellow", 3))  # subtle beak glint
        cv.px(hx + 1 * dir_x, hy - 1, p.c("red", 4))
        cv.px(rx, ry + 3, p.c("yellow", 3))
        cv.px(rx + 2 * dir_x, ry + 3, p.c("yellow", 2))
    # Raven 1: Upper-left bough at (14, 19), facing right (+1)
    draw_raven(14, 19, dir_x=1)
    # Raven 2: Sweeping right bough at (51, 24), facing left (-1)
    draw_raven(51, 24, dir_x=-1)
    return cv

# ============================================================================
# 6. gm-w12-hearse-carriage.png (80x48, 5x3 tiles)
#    Ornate 3/4 side-facing Victorian funeral hearse carriage: lacquered body,
#    ~34% 3/4 roof plane with ostrich-plume finials & brass rail, raised front
#    coachman's box seat + whip socket & front shafts, beveled glass windows
#    with scalloped purple/crimson velvet drapes & mahogany coffin inside,
#    2 glowing amber brass carriage lamps, and multi-spoked wooden/iron wheels.
# ============================================================================


def draw_ostrich_plume_finial(
    cv: PixelCanvas, cx: int, y_base: int, tall: int = 5, near: bool = True
) -> None:
    """Carved brass urn finial topped with a lush curled black/indigo ostrich plume."""
    p = cv.pal
    # Brass urn socket on roof rail
    cv.px(cx, y_base, p.c("brass", 4 if near else 3))
    cv.px(cx, y_base - 1, p.c("brass", 5 if near else 3))
    # Feathery curled ostrich plume (kuro + navy sheen, curling slightly left at tip)
    for dy in range(2, tall + 2):
        py = y_base - dy
        cv.px(cx, py, p.c("kuro", 1 if dy < tall else 2))
        if dy >= 3:
            cv.px(cx - 1, py, p.c("navy", 2 if near else 1))
        if 2 <= dy <= tall:
            cv.px(cx + 1, py, p.c("kuro", 0) if dy < tall else p.c("ink", 1))
    # Soft drooping plume tip curl
    cv.px(cx - 2, y_base - tall, p.c("kuro", 1))

def draw_victorian_spoked_wheel(
    cv: PixelCanvas,
    cx: int,
    cy: int,
    radius: int,
    far_wheel: bool = False,
) -> None:
    """Sculpt a 3/4 multi-spoked Victorian wooden & iron carriage wheel."""
    p = cv.pal
    if far_wheel:
        for deg in range(0, 360, 45):
            rad_a = math.radians(deg)
            x1 = int(round(cx + (radius - 1) * math.cos(rad_a)))
            y1 = int(round(cy + (radius - 1) * math.sin(rad_a)))
            cv.line(cx, cy, x1, y1, p.c("darkwood", 1))
        for y in range(cy - radius - 1, cy + radius + 2):
            for x in range(cx - radius - 1, cx + radius + 3):
                d = math.hypot(x - cx, y - cy)
                if radius - 1.3 <= d <= radius + 0.4:
                    cv.px(x, y, p.c("kuro", 0) if d >= radius - 0.3 else p.c("darkwood", 2))
        cv.fill_rect(cx - 1, cy - 1, cx + 1, cy + 1, p.c("brass", 2))
        return
    # 1) Clear lower wheel interior slightly only over shadow/air? No — keep existing chassis
    #    behind upper wheel and let lower air gaps stay transparent where empty!
    # 2) 8 crisp radial wooden spokes (4 cardinal + 4 diagonal)
    spoke_angles = [0, 45, 90, 135, 180, 225, 270, 315]
    for deg in spoke_angles:
        rad_a = math.radians(deg)
        for step in range(2, radius - 1):
            sx = int(round(cx + step * math.cos(rad_a)))
            sy = int(round(cy + step * math.sin(rad_a)))
            sun = (sx <= cx and sy <= cy)
            cv.px(sx, sy, p.c("cedar", 4) if sun else p.c("wood", 2))
    # 3) 3/4 Rim thickness (+1px right iron bevel) + forged iron tire + crimson/wood felloe
    for y in range(cy - radius - 1, cy + radius + 2):
        for x in range(cx - radius - 1, cx + radius + 3):
            d_bevel = math.hypot((x - 1.0) - cx, y - cy)
            if x > cx and radius - 0.6 <= d_bevel <= radius + 0.45:
                cv.px(x, y, p.c("kuro", 0))
    for y in range(cy - radius - 1, cy + radius + 2):
        for x in range(cx - radius - 1, cx + radius + 2):
            d = math.hypot(x - cx, y - cy)
            if radius - 0.55 <= d <= radius + 0.50:
                # Forged steel/iron outer tire
                sun_tire = (x < cx and y < cy)
                cv.px(x, y, p.c("steel", 2 if sun_tire else 0) if sun_tire else p.c("kuro", 0))
            elif radius - 1.85 <= d < radius - 0.55:
                # Crimson-and-mahogany lacquered Victorian wooden felloe ring
                sun_f = (x <= cx and y <= cy)
                cv.px(x, y, p.c("maple", 3 if sun_f else 2) if (x + y) % 2 == 0 else p.c("wood", 4 if sun_f else 2))
    # 4) Turned brass axle hubcap at center
    for dy in range(-1, 2):
        for dx in range(-1, 2):
            if abs(dx) + abs(dy) <= 2:
                cv.px(cx + dx, cy + dy, p.c("brass", 5 if (dx <= 0 and dy <= 0) else 3))
    cv.px(cx, cy, p.c("brass", 5))

def build_hearse_carriage(pal: LockedPalette) -> PixelCanvas:
    cv = PixelCanvas(80, 48, pal)
    p = pal
    # --- 6A. Grounded 2-Step Contact Shadow Under Carriage & Shafts (y=41..46) ---
    for y in range(41, 47):
        for x in range(6, 68):
            dx_norm = abs(x - 37.0) / 31.5
            dy_norm = abs(y - 43.5) / 2.8
            if dx_norm * dx_norm * 0.85 + dy_norm * dy_norm <= 1.0:
                outer = (y in (41, 46) or x <= 8 or x >= 65)
                cv.px(x, y, p.c("asphalt", 0) if outer else p.c("kuro", 0))
    # Subtle soft shadow under extended front horse shafts (x=66..76, y=43..44)
    cv.hline(66, 75, 43, p.c("asphalt", 0))
    cv.hline(67, 73, 44, p.c("asphalt", 0))
    # --- 6B. Far-Side Wheel Peeks & Wrought-Iron Undercarriage Springs ---
    # Far-side rear wheel (shifted +5px right, -2px up) & far-side front wheel (+4px right, -2px up)
    draw_victorian_spoked_wheel(cv, 24, 33, radius=8, far_wheel=True)
    draw_victorian_spoked_wheel(cv, 61, 35, radius=6, far_wheel=True)
    # Rear iron footman step (x=2..6, y=31..34) & elliptical leaf springs + dropped chassis beam
    cv.hline(2, 6, 33, p.c("steel", 3))
    cv.hline(2, 6, 34, p.c("kuro", 0))
    cv.vline(5, 31, 33, p.c("kuro", 1))
    # Rear leaf-spring cradle & central undercarriage tie-rod (y=34..37)
    cv.hline(12, 58, 35, p.c("kuro", 1))
    cv.hline(14, 56, 36, p.c("kuro", 0))
    cv.line(11, 34, 16, 37, p.c("steel", 2))
    cv.line(22, 37, 27, 34, p.c("steel", 1))
    # Front fifth-wheel turntable bolster under coachman's boot (x=53..62, y=32..36)
    cv.fill_rect(53, 32, 61, 35, p.c("kuro", 1))
    cv.hline(54, 60, 33, p.c("steel", 2))
    # --- 6C. Far-Side Brass Carriage Lamp & Far-Side Ostrich Plume Finials ---
    # Far-side coach lamp peeking at right of coachman's seat (x=61..64, y=11..17)
    cv.hline(61, 63, 11, p.c("brass", 3))
    cv.fill_rect(61, 12, 63, 15, p.c("yellow", 4))
    cv.px(62, 13, p.c("cream", 6))
    cv.px(62, 14, p.c("orange", 4))
    cv.hline(61, 63, 16, p.c("kuro", 0))
    # Far-edge roof ostrich-plume finials (back edge of 3/4 roof at y=6)
    for fx in (11, 29, 48):
        draw_ostrich_plume_finial(cv, fx, y_base=6, tall=4, near=False)
    # --- 6D. Ornate 3/4 Hearse Body: Roof Plane (~34%), Glass Gallery & Coffin ---
    # 1) Clear 3/4 Roof Plane (y=6..15, ~34% of body height y=6..34!)
    #    Receding 3/4 mansard roof deck: far edge x=9..49 at y=6 -> near cornice x=6..51 at y=15
    roof_poly = [(9, 6), (49, 6), (51, 15), (6, 15)]
    cv.fill_poly(roof_poly, p.c("kuro", 3))
    for y in range(6, 16):
        t = (y - 6) / 9.0
        xl = int(round(9 - 3 * t))
        xr = int(round(49 + 2 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 6:
                cv.px(x, y, p.c("kuro", 0))
            elif y == 7:
                # Far brass gallery rail base & sunlit bevel
                cv.px(x, y, p.c("slate", 4 if x < 34 else 3))
            elif y == 15:
                # Overhanging lacquered roof cornice shadow line
                cv.px(x, y, p.c("kuro", 0))
            elif y == 14:
                # Near sunlit roof crown bevel
                cv.px(x, y, p.c("slate", 5 if x < 32 else 4))
            else:
                # Glossy midnight-black/navy roof deck with subtle longitudinal ribs
                rib = y in (9, 12)
                if rib:
                    cv.px(x, y, p.c("navy", 2 if x < 34 else 1))
                else:
                    cv.px(x, y, p.c("kuro", 4 if (x < 28 and y < 12) else 3))
    # Ornate wrought-brass roof gallery rails (far rail y=5..6, near rail y=12..14)
    for x in range(10, 49):
        if x % 4 == 0:
            cv.px(x, 5, p.c("brass", 3))
        else:
            cv.px(x, 5, p.c("brass", 2) if x % 2 == 0 else CLEAR if not cv.is_opaque(x, 5) else cv.get(x, 5))
    cv.hline(10, 48, 5, p.c("brass", 3))
    cv.hline(7, 50, 13, p.c("brass", 4))
    for x in range(8, 50, 4):
        cv.px(x, 14, p.c("brass", 3))
    # Near-edge roof ostrich-plume finials (front roof corners & center at y=13)
    for nx_f in (7, 29, 50):
        draw_ostrich_plume_finial(cv, nx_f, y_base=13, tall=5, near=True)
    # 2) Beveled Glass Hearse Gallery, Purple/Crimson Velvet Drapes & Mahogany Coffin (y=16..29)
    # Brass upper frieze molding (y=16) & lower beltline molding (y=29)
    cv.hline(6, 51, 16, p.c("brass", 4))
    cv.px(6, 16, p.c("kuro", 0))
    cv.px(51, 16, p.c("kuro", 0))
    cv.hline(6, 51, 29, p.c("brass", 3))
    cv.px(6, 29, p.c("kuro", 0))
    cv.px(51, 29, p.c("kuro", 0))
    # Fill midnight interior behind the 3 beveled glass bays (x=7..51, y=17..28)
    for y in range(17, 29):
        for x in range(7, 51):
            cv.px(x, y, p.c("navy", 0) if y < 23 else p.c("glass", 0))
    # 3/4 Polished Mahogany Coffin resting on bier inside glass gallery (x=12..46, y=22..28)
    #    3/4 beveled top lid (y=22..24) + mahogany side wall (y=25..28) + brass handles & cross!
    for x in range(13, 46):
        cv.px(x, 22, p.c("cedar", 4 if x < 32 else 3))
        cv.px(x, 23, p.c("wood", 5 if x < 30 else 4))
        cv.px(x, 24, p.c("cedar", 3))
    for y in range(25, 29):
        for x in range(12, 47):
            cv.px(x, y, p.c("wood", 3 if y == 25 else 2) if x < 34 else p.c("darkwood", 3))
    # Gleaming brass coffin lid cross & side bail handles visible through windows
    cv.hline(26, 33, 23, p.c("brass", 5))
    cv.px(29, 22, p.c("brass", 4))
    cv.px(29, 24, p.c("brass", 4))
    for hx_c in (15, 16, 28, 29, 41, 42):
        cv.px(hx_c, 26, p.c("brass", 4 if hx_c % 2 else 5))
    # Scalloped Purple & Crimson Velvet Funeral Drapes inside each of the 3 window bays
    bays = [(10, 21), (24, 35), (38, 48)]
    for bx0, bx1 in bays:
        bmid = (bx0 + bx1) / 2.0
        bw = (bx1 - bx0) / 2.0
        for x in range(bx0, bx1 + 1):
            # Swagged scalloped valance deeper at bay sides (tie-backs) and arched in center
            norm = abs(x - bmid) / max(1.0, bw)
            swag_y = 20 + int(round(2.4 * norm * norm))
            for y in range(17, swag_y + 1):
                pleat = (x + y) % 2 == 0
                if y == 17:
                    col = p.c("ink", 1)
                elif norm > 0.65:
                    # Rich royal purple/plum velvet side curtains
                    col = p.c("purple", 2 if pleat else 1)
                else:
                    # Deep crimson/claret center velvet swag
                    col = p.c("red", 2 if pleat else 1) if pleat else p.c("maple", 2)
                cv.px(x, y, col)
            # Gold fringe tassels along scalloped velvet bottom edge
            if x % 2 == 0:
                cv.px(x, swag_y + 1, p.c("brass", 4 if norm < 0.6 else 3))
        for step in range(5):
            gx = bx0 + 2 + step
            gy = 25 - step
            if gy > 19:
                cv.px(gx, gy, p.c("glass", 5 if step in (1, 2) else 4))
                if gx + 2 <= bx1 - 1 and gy + 1 <= 27:
                    cv.px(gx + 2, gy + 1, p.c("glass", 3))
    # 4 Carved Fluted Gothic Pilasters framing the 3 glass bays (x=6..9, 22..23, 36..37, 49..51)
    for px0, px1 in ((6, 9), (22, 23), (36, 37), (49, 51)):
        for y in range(17, 29):
            for x in range(px0, px1 + 1):
                if x in (6, 51):
                    cv.px(x, y, p.c("kuro", 0))
                elif y in (17, 28):
                    cv.px(x, y, p.c("brass", 3 if x == px0 else 2))
                else:
                    cv.px(x, y, p.c("kuro", 3 if x == px0 else 1))
    # 3) Lower Lacquered Rocker Panels & Carved Skirt (x=6..52, y=30..34)
    for y in range(30, 35):
        for x in range(6, 53):
            if x in (6, 52) or y == 34:
                cv.px(x, y, p.c("kuro", 0))
            elif y == 32 and 9 <= x <= 49:
                # Fine gold/brass coachwork pinstripe
                cv.px(x, y, p.c("brass", 3 if x < 34 else 2))
            elif y == 30:
                cv.px(x, y, p.c("navy", 1 if x < 34 else 0))
            else:
                cv.px(x, y, p.c("kuro", 2 if y == 31 else 1))
    # --- 6E. Raised Front Coachman's Box Seat, Whip & Horse Shafts (x=52..78) ---
    # 3/4 Tufted crimson leather box seat cushion (x=53..61, y=14..18) + brass armrest rail
    for y in range(14, 19):
        for x in range(53, 62):
            if y == 14:
                cv.px(x, y, p.c("maple", 4 if x < 59 else 3))
            elif x == 61:
                cv.px(x, y, p.c("maple", 1))
            else:
                tuft = (x + y) % 2 == 0
                cv.px(x, y, p.c("red", 3 if tuft else 2) if y < 17 else p.c("maple", 2))
    # Scrolled brass armrest on near side of seat
    cv.hline(54, 59, 17, p.c("brass", 4))
    cv.px(54, 16, p.c("brass", 5))
    cv.px(59, 16, p.c("brass", 3))
    # Lacquered coachman's boot & curved front dash/apron + footboard (x=52..69, y=19..32)
    boot_poly = [(52, 19), (62, 19), (65, 23), (68, 28), (68, 30), (62, 32), (52, 32)]
    cv.fill_poly(boot_poly, p.c("kuro", 2))
    for y in range(19, 33):
        for x in range(52, 69):
            if not cv.is_opaque(x, y) or x < 52:
                continue
            edge = any(not cv.is_opaque(nx, ny) for nx, ny in ((x + 1, y), (x, y - 1), (x, y + 1)))
            if edge:
                cv.px(x, y, p.c("kuro", 0))
            elif y == 20 and x <= 61:
                cv.px(x, y, p.c("navy", 2))
            elif x in (55, 60) and 21 <= y <= 30:
                cv.px(x, y, p.c("kuro", 3))
            else:
                cv.px(x, y, p.c("kuro", 1 if y > 26 else 2))
    # Iron coachman footboard lip & brass dash trim
    cv.line(62, 19, 65, 23, p.c("brass", 3))
    cv.hline(64, 69, 29, p.c("steel", 3))
    cv.hline(64, 69, 30, p.c("kuro", 0))
    # Curved brass whip socket (x=64, y=20..22) & slender arched carriage whip (x=64..73, y=6..21)
    cv.vline(64, 20, 22, p.c("brass", 4))
    whip_pts = sample_quad_bezier((64.0, 20.0), (67.0, 10.0), (72.0, 6.0), 18)
    for wx_f, wy_f in whip_pts:
        wx_i, wy_i = int(round(wx_f)), int(round(wy_f))
        cv.px(wx_i, wy_i, p.c("wood", 4 if wy_i > 12 else 3))
    cv.px(73, 7, p.c("straw", 3))  # fine silken whip lash tip
    cv.px(73, 8, p.c("straw", 2))
    # 3/4 Pair of Curved Wooden & Iron Horse Shafts (x=64..78, y=26..35)
    # Far shaft (recessed upper-right: y=26..29)
    for x in range(66, 77):
        sy = 28 - (x - 66) // 5
        cv.px(x, sy, p.c("wood", 2))
        cv.px(x, sy + 1, p.c("darkwood", 1))
    cv.px(77, 26, p.c("brass", 3))
    # Near shaft (foreground lower-right: x=63..78, y=31..34) + iron singletree bar
    cv.vline(65, 28, 33, p.c("steel", 2))
    for x in range(63, 79):
        sy = 33 - (x - 63) // 6
        cv.px(x, sy - 1, p.c("wood", 0))
        cv.px(x, sy, p.c("cedar", 4 if x < 74 else 5))
        cv.px(x, sy + 1, p.c("wood", 2))
        if x in (68, 74):
            # Iron harness trace loops
            cv.px(x, sy + 2, p.c("steel", 2))
    cv.px(78, 31, p.c("brass", 5))
    cv.px(79, 31, p.c("brass", 3))
    # --- 6F. Main Near-Pillar Glowing Amber Brass Carriage Lamp (x=49..55, y=11..24) ---
    # Pagoda brass cap & finial
    cv.px(52, 11, p.c("brass", 5))
    cv.hline(50, 54, 12, p.c("brass", 4))
    cv.hline(49, 55, 13, p.c("kuro", 0))
    # Beveled glowing amber lantern glass housing (x=50..54, y=14..19)
    for y in range(14, 20):
        cv.px(50, y, p.c("kuro", 0))
        cv.px(54, y, p.c("kuro", 0))
        for x in range(51, 54):
            if x == 52 and 15 <= y <= 17:
                cv.px(x, y, p.c("cream", 6))
            elif 15 <= y <= 18:
                cv.px(x, y, p.c("yellow", 5 if y < 18 else 4))
            else:
                cv.px(x, y, p.c("orange", 4))
    # Tapered brass lamp base & tail finial (y=20..24)
    cv.hline(50, 54, 20, p.c("brass", 4))
    cv.hline(51, 53, 21, p.c("brass", 3))
    cv.px(52, 22, p.c("brass", 4))
    cv.px(52, 23, p.c("brass", 2))
    cv.px(52, 24, p.c("kuro", 0))
    # --- 6G. Foreground Multi-Spoked Wooden & Iron Wheels ---
    # Large Rear Wheel (center 19, 35, radius 9 -> y=26..44)
    draw_victorian_spoked_wheel(cv, 19, 35, radius=9, far_wheel=False)
    # Smaller Front Turning Wheel (center 57, 37, radius 7 -> y=30..44)
    draw_victorian_spoked_wheel(cv, 57, 37, radius=7, far_wheel=False)
    return cv

# ============================================================================
# Batch Orchestrator & Strict Palette / Binary-Alpha Self-Verification
# ============================================================================


SPRITE_BUILDERS = (
    ("gm-w12-gargoyle-fountain.png", (64, 64), build_gargoyle_fountain),
    ("gm-w12-weeping-angel-tomb.png", (48, 64), build_weeping_angel_tomb),
    ("gm-w12-open-grave-coffin.png", (48, 48), build_open_grave_coffin),
    ("gm-w12-tombstone-cluster.png", (64, 32), build_tombstone_cluster),
    ("gm-w12-dead-oak-ravens.png", (64, 80), build_dead_oak_ravens),
    ("gm-w12-hearse-carriage.png", (80, 48), build_hearse_carriage),
)

def main() -> None:
    repo_root = Path(__file__).resolve().parents[3]
    default_palette = repo_root / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
    default_out = repo_root / "tiledata" / "gothic-manor" / "ogv2-w12" / "_stage_g37"
    parser = argparse.ArgumentParser(description="Generate G37 Gothic Manor graveyard gold sprites.")
    parser.add_argument("--palette", type=Path, default=default_palette, help="Path to gothic-manor.json")
    parser.add_argument("--out-dir", type=Path, default=default_out, help="Output staging directory")
    args = parser.parse_args()
    pal = LockedPalette(args.palette)
    args.out_dir.mkdir(parents=True, exist_ok=True)
    print(f"[G37] Loaded locked palette {args.palette.name} ({len(pal.allowed_rgb)} unique RGBs)")
    for filename, expected_dim, builder in SPRITE_BUILDERS:
        cv = builder(pal)
        if (cv.w, cv.h) != expected_dim:
            raise AssertionError(f"{filename}: expected {expected_dim}, got {(cv.w, cv.h)}")
        pv, av, pb = cv.verify()
        if pv != 0 or av != 0 or pb != 0:
            raise RuntimeError(
                f"{filename} failed internal check: pv={pv}, av={av}, pure_black={pb}"
            )
        out_path = args.out_dir / filename
        cv.to_image().save(out_path, format="PNG")
        opaque_px = sum(1 for px in cv.buf if px[3] == 255)
        print(
            f"  [OK] {filename:32s} {cv.w:2d}x{cv.h:2d}  "
            f"opaque={opaque_px:4d}  pv={pv}  av={av}  black={pb}"
        )

if __name__ == "__main__":
    main()
