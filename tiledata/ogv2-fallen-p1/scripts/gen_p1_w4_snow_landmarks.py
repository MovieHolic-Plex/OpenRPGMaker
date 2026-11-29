#!/usr/bin/env python3
"""
object-gen-v2 1-Pass Pixel Art Generator — Fallen Star P1 Wave 4 Snow Landmarks
Produces 5 1x RGBA PNGs in tiledata/ogv2-fallen-p1/pieces/:
  1. fs-p1-wagon.png            (64x48)
  2. fs-p1-frozen-warrior.png   (16x32)
  3. fs-p1-snowfield-pine.png   (32x64)
  4. fs-p1-snowfield-lamp.png   (16x48)
  5. fs-p1-snowfield-rock.png   (32x32)

Strict constraints verified programmatically:
  - exact target dimensions
  - palette_violations == 0 (locked to fable-city.json)
  - alpha_violations == 0 (binary alpha: 0 or 255 only)
  - pure_black == 0 (zero #000000 pixels)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(c) for c in hex_list]
        ramps[name] = cols
        for r, g, b, _ in cols:
            allowed_rgb.add((r, g, b))
    return ramps, allowed_rgb


class PixelCanvas:
    def __init__(self, w: int, h: int, ramps: dict[str, list[tuple[int, int, int, int]]]) -> None:
        self.w = w
        self.h = h
        self.R = ramps
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.p = self.img.load()

    def c(self, ramp: str, idx: int) -> tuple[int, int, int, int]:
        return self.R[ramp][idx]

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.p[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.hline(x0, x1, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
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

    def poly_fill(self, pts: list[tuple[float, float]], col: tuple[int, int, int, int]) -> None:
        min_y = max(0, int(math.floor(min(y for _, y in pts))))
        max_y = min(self.h - 1, int(math.ceil(max(y for _, y in pts))))
        n = len(pts)
        for y in range(min_y, max_y + 1):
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
                xa = int(math.ceil(xs[j] - 0.5))
                xb = int(math.floor(xs[j + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)


# ==============================================================================
# 1. fs-p1-wagon.png (64x48) — 3/4 Top-Down Snow-Dusted Covered Supply Wagon
# ==============================================================================
def build_wagon(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(64, 48, ramps)
    c = cv.c

    # --- Ground contact & snow-shadow footprint (opaque) ---
    for y in range(38, 46):
        dy = (y - 41.5) / 4.0
        half = int(23 * math.sqrt(max(0.0, 1.0 - dy * dy)))
        if half > 0:
            col = c("tile", 2) if y in (38, 45) else c("tile", 1)
            cv.hline(35 - half, 35 + half, y, col)
    cv.hline(15, 55, 44, c("coolwhite", 0))
    cv.hline(17, 53, 45, c("coolwhite", 1))

    # Helper to draw a 3/4 spoked wagon wheel
    def draw_wheel(cx: int, cy: int, rx: float, ry: float, far_side: bool = False) -> None:
        if far_side:
            # Darker shadowed wheel peeking behind wagon bed
            for y in range(cy - int(ry) - 1, cy + int(ry) + 2):
                for x in range(cx - int(rx) - 1, cx + int(rx) + 2):
                    nx = (x - cx) / rx
                    ny = (y - cy) / ry
                    d = math.hypot(nx, ny)
                    if 0.76 <= d <= 1.06:
                        cv.px(x, y, c("kuro", 0) if d > 0.92 else c("darkwood", 1))
                    elif d < 0.32:
                        cv.px(x, y, c("steel", 1))
            for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3), (-2, -2), (2, 2), (-2, 2), (2, -2)]:
                cv.line(cx, cy, cx + dx, cy + dy, c("darkwood", 1))
            return

        # 3D rim thickness on right/back (1px extruded iron tread)
        for y in range(cy - int(ry) - 1, cy + int(ry) + 2):
            for x in range(cx - int(rx) - 1, cx + int(rx) + 3):
                nx = (x - (cx + 1.0)) / rx
                ny = (y - cy) / ry
                d = math.hypot(nx, ny)
                if 0.78 <= d <= 1.05:
                    cv.px(x, y, c("kuro", 0))

        # Spokes first so felloe & hub sit cleanly over spoke ends
        spoke_angles = [i * math.pi / 4.0 for i in range(8)]
        for ang in spoke_angles:
            sx = cx + int(round(math.cos(ang) * (rx - 1.2)))
            sy = cy + int(round(math.sin(ang) * (ry - 1.2)))
            scol = c("cedar", 4) if math.sin(ang) < 0 and math.cos(ang) < 0.3 else c("wood", 3)
            if math.sin(ang) > 0.4:
                scol = c("wood", 2)
            cv.line(cx, cy, sx, sy, scol)

        # Outer iron tire + wooden felloe ring
        for y in range(cy - int(ry) - 1, cy + int(ry) + 2):
            for x in range(cx - int(rx) - 1, cx + int(rx) + 2):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                d = math.hypot(nx, ny)
                if 0.90 <= d <= 1.08:
                    # Iron tire rim
                    if ny < -0.35 and nx < 0.35:
                        cv.px(x, y, c("steel", 4))
                    elif ny < 0.2:
                        cv.px(x, y, c("steel", 2))
                    else:
                        cv.px(x, y, c("kuro", 0))
                elif 0.70 <= d < 0.90:
                    # Wooden felloe
                    if ny < -0.25 and nx < 0.4:
                        cv.px(x, y, c("cedar", 4))
                    elif ny < 0.35:
                        cv.px(x, y, c("wood", 4))
                    else:
                        cv.px(x, y, c("wood", 1))

        # Protruding 3/4 iron & oak axle hub
        cv.rect(cx - 1, cy - 1, cx + 1, cy + 1, c("wood", 2))
        cv.rect(cx - 1, cy - 1, cx, cy, c("steel", 4))
        cv.px(cx - 1, cy - 1, c("steel", 5))
        cv.px(cx + 1, cy + 1, c("kuro", 0))
        cv.px(cx, cy + 1, c("steel", 2))

    # --- Far-side (North) wheels & undercarriage in 3/4 depth ---
    draw_wheel(20, 34, 5.2, 5.2, far_side=True)
    draw_wheel(45, 34, 5.2, 5.2, far_side=True)
    # Dark axle bolsters & reach pole underneath wagon bed
    cv.rect(18, 32, 48, 35, c("darkwood", 0))
    cv.hline(19, 47, 33, c("darkwood", 2))
    cv.rect(20, 34, 24, 37, c("kuro", 1))
    cv.rect(45, 34, 49, 37, c("kuro", 1))

    # --- Dual 3/4 Hitch Shafts extending forward-left (x=1..14) ---
    # Far shaft (north shaft: higher & shifted right)
    cv.line(4, 26, 15, 22, c("darkwood", 1))
    cv.line(4, 25, 15, 21, c("wood", 3))
    cv.line(5, 24, 14, 21, c("cedar", 4))
    # Snow flecks on far shaft
    cv.px(7, 23, c("coolwhite", 4))
    cv.px(8, 23, c("white", 5))
    cv.px(4, 26, c("steel", 3))
    cv.px(3, 26, c("steel", 4))

    # Crossbar / singletree linking both shafts in 3/4 perspective
    cv.line(8, 24, 6, 31, c("darkwood", 1))
    cv.line(9, 24, 7, 31, c("wood", 4))
    cv.px(8, 27, c("steel", 3))

    # Near shaft (south shaft: lower & brighter)
    cv.line(1, 31, 13, 27, c("darkwood", 0))
    cv.line(1, 30, 13, 26, c("wood", 4))
    cv.line(2, 29, 12, 26, c("cedar", 5))
    # Iron hitch tip & snow fleck on near shaft
    cv.px(1, 30, c("steel", 4))
    cv.px(2, 30, c("steel", 3))
    cv.px(1, 31, c("kuro", 0))
    cv.px(5, 28, c("white", 6))
    cv.px(6, 28, c("coolwhite", 4))
    cv.px(9, 27, c("white", 5))

    # --- 3/4 Wagon Bed: Visible Front Deck + Interior Floor + Planked Side ---
    # Projection: u in [0..40] (West->East), v in [0..1] (South->North: dx=+7, dy=-6)
    # Front driver's footboard / tongue deck (u=-3..1, v=0..1)
    deck_pts = [(9, 27), (13, 27), (20, 21), (16, 21)]
    cv.poly_fill(deck_pts, c("wood", 3))
    cv.line(9, 27, 16, 21, c("darkwood", 1))
    cv.line(10, 27, 17, 21, c("cedar", 4))
    cv.line(9, 28, 13, 28, c("darkwood", 0))
    # Small snow drift on footboard corner
    cv.px(15, 21, c("white", 5))
    cv.px(16, 21, c("coolwhite", 4))

    # --- Open Front Canopy Interior + Supply Crates (visible inside hood!) ---
    # 3D Barrel hoop curve helper: u in [0..39], theta in [0..pi]
    # South rail at (12 + u, 25), North rail at (19 + u, 19)
    def hoop_xy(u: float, theta: float) -> tuple[float, float]:
        v = 0.5 * (1.0 - math.cos(theta))  # 0 (south) -> 1 (north)
        # Slightly fuller barrel arch
        h = 15.6 * (math.sin(theta) ** 0.86)
        x = 12.0 + u + 7.0 * v
        y = 25.0 - 6.0 * v - h
        return x, y

    # Fill dark interior opening at u=0..5
    front_arch_pts = [hoop_xy(0, math.pi * i / 16.0) for i in range(17)]
    cv.poly_fill(front_arch_pts, c("ink", 0))
    # Inner shaded canvas wall visible on far north side inside opening
    inner_north_pts = [hoop_xy(0, math.pi * i / 16.0) for i in range(7, 17)] + [(23, 21), (20, 12)]
    cv.poly_fill(inner_north_pts, c("kinari", 0))
    for y in range(9, 21):
        for x in range(15, 22):
            if cv.get(x, y) == c("kinari", 0) and (x + y) % 3 == 0:
                cv.px(x, y, c("cream", 0))

    # Cargo inside open front of wagon:
    # 1) Back tall wooden supply crate (x=16..22, y=13..21)
    cv.rect(16, 15, 21, 21, c("wood", 2))
    cv.poly_fill([(16, 15), (21, 15), (23, 13), (18, 13)], c("cedar", 3))
    cv.hline(16, 21, 15, c("cedar", 4))
    cv.vline(16, 15, 21, c("cedar", 3))
    cv.line(17, 20, 20, 16, c("wood", 3))
    cv.hline(16, 21, 18, c("darkwood", 1))
    # 2) Foreground oak crate peeking out onto front bed (x=13..18, y=18..25)
    cv.poly_fill([(13, 19), (18, 19), (20, 17), (15, 17)], c("floorwood", 4))
    cv.rect(13, 19, 18, 24, c("floorwood", 2))
    cv.hline(13, 18, 19, c("floorwood", 5))
    cv.vline(13, 19, 24, c("floorwood", 3))
    cv.vline(18, 19, 24, c("darkwood", 1))
    cv.line(14, 23, 17, 20, c("floorwood", 4))
    cv.hline(13, 18, 22, c("floorwood", 0))
    # 3) Tied grain sack beside crate (x=18..22, y=19..24)
    cv.rect(19, 20, 22, 24, c("straw", 3))
    cv.hline(19, 21, 20, c("straw", 5))
    cv.px(20, 19, c("straw", 4))
    cv.px(20, 20, c("red", 3))  # red twine tie

    # --- 3/4 Barrel-Vaulted Canvas Canopy (u = 0..38) ---
    # Render barrel strips from theta = 0 (near south rail) to theta = 0.84*pi (far top-north tangent)
    STEPS_TH = 44
    U_LEN = 39
    rib_us = {0, 9, 19, 29, 38}
    for ti in range(STEPS_TH - 1, -1, -1):
        th0 = math.pi * 0.85 * (ti / STEPS_TH)
        th1 = math.pi * 0.85 * ((ti + 1) / STEPS_TH)
        th_mid = 0.5 * (th0 + th1)

        # Determine canvas shading across the 3D barrel surface (top-left light!)
        # th_mid ~ 0.52*pi is sky-facing crown; th_mid -> 0 is vertical south side
        if th_mid > 0.73 * math.pi:
            # Far north horizon edge of roof
            col_main = c("coolwhite", 1)
        elif th_mid > 0.43 * math.pi:
            # Broad 3/4 top roof plane! Covered with fresh snow blanket (modulated later too)
            col_main = c("white", 5) if th_mid < 0.63 * math.pi else c("coolwhite", 4)
        elif th_mid > 0.30 * math.pi:
            # Upper-south shoulder of canvas
            col_main = c("kinari", 5)
        elif th_mid > 0.16 * math.pi:
            # Mid-south canvas side
            col_main = c("cream", 4)
        elif th_mid > 0.06 * math.pi:
            # Lower-south canvas skirt
            col_main = c("cream", 3)
        else:
            # Hem shadow at bed rail
            col_main = c("cream", 1)

        x0a, y0a = hoop_xy(0, th0)
        x0b, y0b = hoop_xy(0, th1)
        x1b, y1b = hoop_xy(U_LEN, th1)
        x1a, y1a = hoop_xy(U_LEN, th0)
        cv.poly_fill([(x0a, y0a), (x1a, y1a), (x1b, y1b), (x0b, y0b)], col_main)

    # Rear-east receding canvas gable shadow (at u = U_LEN)
    rear_pts = [hoop_xy(U_LEN, math.pi * 0.85 * i / 12.0) for i in range(13)] + [(51 + 7, 19), (51, 25)]
    for i in range(12):
        xa, ya = hoop_xy(U_LEN, math.pi * 0.85 * i / 12.0)
        xb, yb = hoop_xy(U_LEN, math.pi * 0.85 * (i + 1) / 12.0)
        cv.line(int(round(xa)), int(round(ya)), int(round(xb)), int(round(yb)), c("cream", 0))

    # Draw 5 curved 3D rib ridges across the canvas barrel + scalloped snow blanket on top plane!
    for u in range(0, U_LEN + 1):
        # Scalloped snow drift depth between ribs
        rib_dist = min(abs(u - ru) for ru in rib_us)
        sag = 0.04 * math.pi if rib_dist >= 3 else (0.02 * math.pi if rib_dist == 2 else 0.0)
        # Extra snow pocket drift around u=12..16 and u=23..27
        drift_bonus = 0.04 * math.pi if (11 <= u <= 16 or 22 <= u <= 27) else 0.0
        snow_low_th = (0.31 * math.pi) - sag - drift_bonus

        for ti in range(STEPS_TH + 1):
            th = math.pi * 0.84 * (ti / STEPS_TH)
            fx, fy = hoop_xy(u, th)
            px_i, py_i = int(round(fx)), int(round(fy))

            if th >= snow_low_th:
                # Fresh snow dusting across the broad 3/4 top roof plane!
                if th > 0.77 * math.pi:
                    sc = c("tile", 3)  # crisp dark-cool silhouette border on far north ridge
                elif th > 0.67 * math.pi:
                    sc = c("coolwhite", 3) if u < 26 else c("coolwhite", 2)
                elif th > snow_low_th + 0.07 * math.pi:
                    # Bright sunlit top snow blanket!
                    if u < 24 and rib_dist >= 1:
                        sc = c("white", 6)
                    elif u < 33:
                        sc = c("white", 5)
                    else:
                        sc = c("coolwhite", 4)
                elif th > snow_low_th + 0.025 * math.pi:
                    sc = c("coolwhite", 4) if u < 25 else c("coolwhite", 3)
                else:
                    # Crisp cool snow underside lip resting on warm canvas
                    sc = c("tile", 5) if u < 28 else c("coolwhite", 1)
                cv.px(px_i, py_i, sc)
            else:
                # Canvas subtle east-ward falloff & rib creases
                if u in rib_us:
                    if u == 0:
                        rc = c("wood", 2) if th < 0.15 * math.pi else c("cream", 1)
                    elif u == U_LEN:
                        rc = c("cream", 0)
                    else:
                        rc = c("cream", 2) if th > 0.15 * math.pi else c("cream", 1)
                    cv.px(px_i, py_i, rc)
                    if 0 < u < U_LEN and th > 0.12 * math.pi:
                        cv.px(px_i + 1, py_i, c("kinari", 5))
                elif u > 31 and th < 0.25 * math.pi:
                    # Slight right-end rounding shade
                    cv.px(px_i, py_i, c("cream", 2) if th > 0.10 * math.pi else c("cream", 1))

    # Re-carve crisp wooden front hoop rim around the open West hood (u=0) so interior crates pop!
    for i in range(28):
        th = math.pi * (i / 27.0)
        fx, fy = hoop_xy(0, th)
        ix, iy = int(round(fx)), int(round(fy))
        if th < 0.34 * math.pi:
            cv.px(ix, iy, c("wood", 2))
            cv.px(ix + 1, iy, c("cedar", 4))
        elif th > 0.72 * math.pi:
            cv.px(ix, iy, c("wood", 1))
        else:
            # Snow-topped front arch rim
            cv.px(ix, iy, c("white", 6) if th < 0.58 * math.pi else c("coolwhite", 3))
            cv.px(ix, iy + 1, c("wood", 3))

    # Canvas tie-down loops along bottom hem (y=24..25)
    for tx in range(15, 50, 5):
        cv.px(tx, 24, c("straw", 2))
        cv.px(tx, 25, c("straw", 4))

    # --- Weathered Oak Wagon Box Side & Receding 3/4 Tailgate ---
    # South plank wall: x=11..51, y=25..33
    cv.rect(11, 25, 51, 33, c("wood", 3))
    # Top side rail (y=25) with pockets of settled snow
    cv.hline(11, 51, 25, c("cedar", 4))
    for sx0, sx1 in [(19, 25), (32, 37), (43, 48)]:
        cv.hline(sx0, sx1, 25, c("white", 5))
        cv.hline(sx0 + 1, sx1 - 1, 24, c("white", 6))
        cv.px(sx1, 25, c("coolwhite", 3))
    # Horizontal oak plank seams & shading
    cv.hline(11, 51, 26, c("wood", 4))
    cv.hline(11, 51, 28, c("darkwood", 1))
    cv.hline(11, 51, 29, c("wood", 3))
    cv.hline(11, 51, 31, c("darkwood", 1))
    cv.hline(11, 51, 32, c("wood", 2))
    cv.hline(11, 51, 33, c("darkwood", 0))
    # Vertical exterior oak stanchions & iron corner straps
    for vx in [12, 19, 27, 35, 43, 50]:
        cv.vline(vx, 25, 33, c("cedar", 4) if vx not in (12, 50) else c("steel", 3))
        cv.vline(vx + 1, 26, 33, c("darkwood", 1) if vx not in (12, 50) else c("kuro", 1))
    cv.vline(11, 25, 33, c("darkwood", 0))

    # Receding East/Right Tailgate in 3/4 depth (x=51..58, y=19..33)
    tail_pts = [(52, 25), (58, 19), (58, 27), (52, 33)]
    cv.poly_fill(tail_pts, c("wood", 1))
    cv.line(52, 25, 58, 19, c("wood", 3))
    cv.line(52, 28, 58, 22, c("darkwood", 0))
    cv.line(52, 31, 58, 25, c("darkwood", 0))
    cv.line(52, 33, 58, 27, c("darkwood", 0))
    cv.vline(58, 19, 27, c("darkwood", 0))
    # Iron corner strap on tailgate
    cv.vline(52, 25, 33, c("steel", 2))
    cv.vline(57, 20, 27, c("steel", 1))

    # --- Near-side (South) Iron-Rimmed Spoked Wheels ---
    draw_wheel(22, 37, 6.2, 6.2, far_side=False)
    draw_wheel(46, 37, 6.2, 6.2, far_side=False)

    # --- Snow Banked Around Lower Wheel Rims (y=41..45) ---
    for wcx in (22, 46):
        cv.hline(wcx - 6, wcx + 6, 43, c("coolwhite", 4))
        cv.hline(wcx - 5, wcx + 4, 42, c("white", 6))
        cv.px(wcx - 6, 42, c("white", 5))
        cv.px(wcx + 5, 42, c("coolwhite", 3))
        cv.hline(wcx - 7, wcx + 7, 44, c("tile", 5))
        cv.hline(wcx - 5, wcx + 6, 45, c("tile", 3))

    return cv.img


# ==============================================================================
# 2. fs-p1-frozen-warrior.png (16x32) — Sentinel Warrior Frozen Inside Ice
# ==============================================================================
def build_frozen_warrior(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 32, ramps)
    c = cv.c

    # Ground shadow & snowy drift base (y=26..30)
    cv.hline(2, 13, 30, c("tile", 1))
    cv.hline(1, 14, 29, c("tile", 3))
    cv.hline(1, 14, 28, c("coolwhite", 3))
    cv.hline(2, 12, 27, c("white", 5))
    cv.hline(3, 9, 27, c("white", 6))

    # Main crystalline ice pillar silhouette (x=2..13, y=1..27)
    # Top pointed 3/4 crystal crown (y=1..7)
    crown_rows = {
        1: (7, 8),
        2: (5, 10),
        3: (4, 11),
        4: (3, 12),
        5: (2, 13),
        6: (2, 13),
    }
    for y, (x0, x1) in crown_rows.items():
        cv.hline(x0, x1, y, c("glass", 5))

    # Vertical faceted crystal body (y=7..27, x=2..13)
    for y in range(7, 28):
        # Left bright facet (x=3..5)
        cv.px(2, y, c("tile", 2) if y < 18 else c("glass", 1))
        cv.px(3, y, c("glass", 6) if y < 20 else c("glass", 5))
        cv.px(4, y, c("glass", 5) if y < 22 else c("glass", 4))
        cv.px(5, y, c("glass", 5) if y < 16 else c("glass", 4))
        # Center crystal prism face (x=6..10)
        for x in range(6, 11):
            cv.px(x, y, c("glass", 4) if y < 19 else c("glass", 3))
        # Right darker refracted facet (x=11..12) + dark crystal border (x=13)
        cv.px(11, y, c("glass", 3) if y < 15 else c("glass", 2))
        cv.px(12, y, c("glass", 2) if y < 18 else c("glass", 1))
        cv.px(13, y, c("glass", 0))

    # Sculpt 3/4 top crystal bevel planes (y=1..7) so top plane is unmistakably 3/4!
    cv.hline(7, 8, 1, c("tile", 3))
    cv.px(5, 2, c("tile", 3))
    cv.hline(6, 8, 2, c("white", 6))
    cv.hline(9, 10, 2, c("coolwhite", 4))
    cv.px(4, 3, c("tile", 3))
    cv.hline(5, 8, 3, c("white", 6))
    cv.hline(9, 10, 3, c("glass", 6))
    cv.px(11, 3, c("tile", 1))
    cv.px(3, 4, c("tile", 3))
    cv.hline(4, 7, 4, c("white", 6))
    cv.hline(8, 10, 4, c("coolwhite", 4))
    cv.px(11, 4, c("glass", 5))
    cv.px(12, 4, c("glass", 0))
    # Lower front ridge of top crystal facet (y=5..7)
    cv.hline(3, 6, 5, c("white", 5))
    cv.hline(7, 10, 5, c("glass", 6))
    cv.hline(11, 12, 5, c("glass", 4))
    cv.hline(4, 7, 6, c("white", 6))  # bright front bevel lip!
    cv.hline(8, 10, 6, c("coolwhite", 5))
    cv.px(7, 7, c("white", 6))
    cv.px(8, 7, c("coolwhite", 5))

    # --- Armored Medieval Sentinel Silhouette Encased Inside Ice ---
    # 1) Upright Halberd / Spear (x=10..11, y=5..24)
    cv.px(10, 5, c("white", 5))
    cv.px(10, 6, c("steel", 5))
    cv.px(11, 6, c("tile", 3))
    cv.px(10, 7, c("steel", 4))
    cv.px(11, 7, c("steel", 3))  # halberd axe wing
    cv.px(9, 7, c("tile", 4))    # halberd back spike
    cv.px(10, 8, c("steel", 3))
    cv.px(11, 8, c("tile", 2))
    cv.vline(10, 9, 24, c("navy", 1))

    # 2) Flowing Sentinel Cloak (left/back x=4..8, y=13..23)
    cv.rect(4, 15, 8, 23, c("blue", 1))
    cv.vline(4, 16, 23, c("navy", 2))
    cv.vline(8, 16, 22, c("navy", 1))

    # 3) Steel Great-Helm & Plume (x=5..8, y=8..13)
    cv.hline(5, 6, 8, c("blue", 2))     # frost-tinted helm crest
    cv.hline(6, 8, 9, c("steel", 4))    # helm crown
    cv.px(5, 10, c("tile", 3))
    cv.hline(6, 8, 10, c("steel", 5))   # brow plate
    cv.px(5, 11, c("steel", 2))
    cv.hline(6, 8, 11, c("glass", 0))   # dark T-visor slit!
    cv.px(5, 12, c("steel", 3))
    cv.px(6, 12, c("steel", 4))
    cv.px(7, 12, c("glass", 0))         # vertical visor breathing slit
    cv.px(8, 12, c("steel", 2))
    cv.hline(6, 8, 13, c("tile", 1))    # gorget shadow

    # 4) Broad Pauldrons, Breastplate & Gauntlet gripping Spear (y=14..19)
    # Left pauldron (x=4..5, y=14..15)
    cv.px(4, 14, c("steel", 4))
    cv.px(5, 14, c("steel", 5))
    cv.px(4, 15, c("tile", 3))
    cv.px(5, 15, c("steel", 2))
    # Breastplate (x=6..8, y=14..18)
    cv.hline(6, 8, 14, c("steel", 4))
    cv.px(6, 15, c("steel", 4))
    cv.px(7, 15, c("steel", 3))
    cv.px(8, 15, c("tile", 2))
    cv.hline(6, 8, 16, c("tile", 3))
    cv.hline(6, 8, 17, c("tile", 2))
    cv.hline(5, 8, 18, c("navy", 0))    # armored waist belt
    cv.px(7, 18, c("steel", 4))         # belt buckle
    # Right arm & gauntlet gripping spear shaft at x=9..10, y=15..16
    cv.px(9, 14, c("steel", 3))
    cv.px(9, 15, c("tile", 2))
    cv.px(9, 16, c("steel", 3))
    cv.px(10, 16, c("steel", 4))        # gauntlet hand on shaft!

    # 5) Armored Tassets & Greaves (y=19..25)
    cv.hline(5, 8, 19, c("steel", 2))
    # Left leg (x=5..6) & right leg (x=8)
    cv.vline(5, 20, 24, c("tile", 3))
    cv.vline(6, 20, 24, c("navy", 1))
    cv.vline(8, 20, 24, c("tile", 2))
    cv.vline(9, 20, 24, c("navy", 0))
    cv.hline(5, 6, 25, c("glass", 0))
    cv.hline(8, 9, 25, c("glass", 0))

    # --- Foreground Ice Facet Seams & Crisp Diagonal Specular Gleams ---
    # Vertical prism edge highlight at x=3 and subtle facet ridge at x=11
    cv.vline(3, 6, 16, c("white", 6))
    cv.vline(3, 17, 24, c("coolwhite", 5))
    # Diagonal specular gleams cutting across the front ice pane (authentic crystal refraction!)
    cv.line(4, 9, 6, 7, c("white", 6))
    cv.line(4, 21, 9, 16, c("glass", 6))
    cv.px(5, 20, c("white", 6))
    cv.px(6, 19, c("white", 6))
    cv.line(9, 24, 11, 22, c("glass", 6))

    # --- Flanking Ice Shards & Fresh Snow Drift Base (y=22..29) ---
    # Left crystal shard (x=1..3, y=22..27)
    cv.vline(1, 24, 27, c("tile", 2))
    cv.vline(2, 22, 27, c("white", 5))
    cv.vline(3, 23, 27, c("glass", 5))
    # Right crystal shard (x=12..14, y=23..28)
    cv.vline(12, 23, 27, c("glass", 4))
    cv.vline(13, 24, 28, c("glass", 2))
    cv.vline(14, 25, 28, c("glass", 0))

    # Sculpted snow cushion overlapping pillar base
    cv.hline(3, 8, 26, c("white", 6))
    cv.hline(9, 11, 26, c("coolwhite", 4))
    cv.hline(2, 9, 27, c("white", 6))
    cv.hline(10, 12, 27, c("coolwhite", 4))
    cv.hline(2, 7, 28, c("coolwhite", 5))
    cv.hline(8, 13, 28, c("tile", 5))
    cv.hline(2, 13, 29, c("tile", 4))
    cv.hline(3, 12, 30, c("tile", 1))

    return cv.img


# ==============================================================================
# 3. fs-p1-snowfield-pine.png (32x64) — Full-Scale Snow-Laden Frontier Pine Tree
# ==============================================================================
def build_pine(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(32, 64, ramps)
    c = cv.c

    # --- Snowy Root Mound & Ground Shadow (y=56..62, x=5..26) ---
    cv.hline(8, 24, 62, c("tile", 1))
    cv.hline(6, 26, 61, c("tile", 2))
    cv.hline(6, 25, 60, c("tile", 4))
    cv.hline(7, 24, 59, c("coolwhite", 4))
    cv.hline(8, 21, 58, c("white", 5))
    cv.hline(9, 17, 58, c("white", 6))
    cv.hline(10, 20, 57, c("white", 5))

    # --- Stout Textured Bark Trunk (x=12..19, y=50..59) ---
    for y in range(50, 59):
        cv.px(12, y, c("darkwood", 1))
        cv.px(13, y, c("wood", 3) if y > 53 else c("darkwood", 1))
        cv.px(14, y, c("cedar", 3) if (y % 2 == 0 and y > 53) else c("wood", 2))
        cv.px(15, y, c("wood", 2) if y > 52 else c("darkwood", 0))
        cv.px(16, y, c("darkwood", 2) if y % 2 == 1 else c("wood", 1))
        cv.px(17, y, c("darkwood", 1))
        cv.px(18, y, c("darkwood", 0))
        cv.px(19, y, c("darkwood", 0))
    # Flaring root toes into snow at y=57..59
    cv.px(11, 57, c("wood", 2))
    cv.px(11, 58, c("darkwood", 1))
    cv.px(20, 57, c("darkwood", 0))
    cv.px(20, 58, c("darkwood", 0))
    # Fresh snow flecks banked up against trunk base
    cv.hline(11, 15, 59, c("white", 6))
    cv.hline(16, 20, 59, c("coolwhite", 3))
    cv.px(13, 58, c("white", 5))

    # Helper to sculpt one lush conical 3/4 pine tier with scalloped evergreen fringe + snow cushion
    def draw_tier(
        y_top: int,
        y_bot: int,
        half_w_top: float,
        half_w_bot: float,
        lobes: int,
        snow_ratio: float,
    ) -> None:
        cx = 15.5
        span_y = max(1, y_bot - y_top)

        # Pass 1: Deep evergreen pine needle mass with 3/4 forward-curving scalloped boughs
        for x in range(1, 31):
            # Normalized horizontal offset from center [-1..1] at bottom width
            nx_bot = (x - cx) / half_w_bot
            if abs(nx_bot) > 1.04:
                continue

            # At which y does the conical slope reach column x?
            req_hw = abs(x - cx)
            if req_hw <= half_w_top:
                y_enter = y_top
            else:
                t_enter = (req_hw - half_w_top) / max(0.5, half_w_bot - half_w_top)
                y_enter = y_top + int(round(t_enter * (span_y * 0.62)))

            # 3/4 perspective curve: center hangs lower than outer tips!
            persp_drop = int(round(2.6 * (1.0 - nx_bot * nx_bot)))
            # Scalloped branch lobes hanging down
            lobe_wave = math.cos(nx_bot * lobes * math.pi)
            scallop = int(round(1.6 * max(0.0, lobe_wave) + 0.6 * lobe_wave))
            y_end = min(62, y_bot - 2 + persp_drop + scallop)

            if y_enter > y_end:
                continue

            for y in range(y_enter, y_end + 1):
                depth_from_hem = y_end - y
                # Rich evergreen needle clusters (foliage + midori + teal + moss)
                if depth_from_hem == 0:
                    # Crisp dark pine needle tips (material outline, zero #000000)
                    col = c("foliage", 0) if x >= 15 else c("teal", 0)
                elif depth_from_hem == 1:
                    col = c("foliage", 1) if x < 18 else c("foliage", 0)
                else:
                    # Textured needle clusters catching top-left sun on left side, cool teal shade on right
                    checker = (x * 3 + y * 5) % 7
                    if x < 11:
                        col = c("foliage", 3) if checker < 3 else (c("moss", 2) if checker == 3 else c("foliage", 2))
                    elif x < 17:
                        col = c("foliage", 2) if checker < 4 else (c("foliage", 3) if checker == 4 else c("teal", 1))
                    elif x < 22:
                        col = c("teal", 1) if checker < 3 else c("foliage", 1)
                    else:
                        col = c("foliage", 0) if checker < 4 else c("teal", 0)
                cv.px(x, y, col)

        # Pass 2: Thick sculpted cushions of crisp snow resting on upper plane of each bough!
        snow_span = int(round(span_y * snow_ratio))
        for x in range(2, 30):
            nx_bot = (x - cx) / (half_w_bot - 0.4)
            if abs(nx_bot) > 1.0:
                continue
            req_hw = abs(x - cx)
            if req_hw <= half_w_top:
                y_s0 = y_top
            else:
                t_enter = (req_hw - half_w_top) / max(0.5, (half_w_bot - 0.4) - half_w_top)
                y_s0 = y_top + int(round(t_enter * (span_y * 0.58)))

            persp_drop = int(round(2.0 * (1.0 - nx_bot * nx_bot)))
            lobe_wave = math.cos(nx_bot * lobes * math.pi)
            scallop = int(round(1.3 * lobe_wave))
            y_s1 = min(y_bot - 2, y_top + snow_span + persp_drop + scallop)

            # Leave occasional dark pine needle tufts peeking between snow cushions!
            if lobe_wave < -0.78 and abs(nx_bot) < 0.82:
                y_s1 -= 2

            if y_s0 > y_s1:
                continue

            for y in range(y_s0, y_s1 + 1):
                # Border outline on sky-facing outer slope vs pillow interior vs cool underside
                is_outer_edge = (y == y_s0 and req_hw > half_w_top + 0.8)
                dist_bot = y_s1 - y
                if is_outer_edge:
                    sc = c("coolwhite", 2) if x < 16 else c("tile", 3)
                elif dist_bot == 0:
                    # Cool slate-blue underside shadow of snow cushion + shadow on needles below
                    sc = c("tile", 5) if x < 18 else c("tile", 4)
                    if cv.get(x, y + 1)[3] == 255:
                        cv.px(x, y + 1, c("foliage", 0))
                elif dist_bot == 1:
                    sc = c("coolwhite", 4) if x < 17 else c("coolwhite", 3)
                else:
                    # Sunlit snow crown on upper-left, soft coolwhite on right
                    if x < 15:
                        sc = c("white", 6)
                    elif x < 20:
                        sc = c("white", 5) if (x + y) % 4 != 0 else c("white", 6)
                    elif x < 24:
                        sc = c("coolwhite", 4)
                    else:
                        sc = c("coolwhite", 3)
                cv.px(x, y, sc)

    # Draw 4 overlapping conical tiers from bottom (Tier 4) to top (Tier 1)
    # Tier 4 (Base sweeping boughs: y=41..54, width ~28px -> x=2..29)
    draw_tier(y_top=40, y_bot=54, half_w_top=7.5, half_w_bot=13.8, lobes=5, snow_ratio=0.58)

    # Cast deep shadow from Tier 3 onto Tier 4's upper snow
    for x in range(6, 26):
        if cv.get(x, 42)[3] == 255:
            cv.px(x, 42, c("tile", 4))
        if cv.get(x, 41)[3] == 255:
            cv.px(x, 41, c("tile", 3))

    # Tier 3 (Lower-mid boughs: y=28..42, width ~24px -> x=4..27)
    draw_tier(y_top=28, y_bot=42, half_w_top=5.8, half_w_bot=11.8, lobes=5, snow_ratio=0.58)

    for x in range(8, 24):
        if cv.get(x, 30)[3] == 255:
            cv.px(x, 30, c("tile", 4))
        if cv.get(x, 29)[3] == 255:
            cv.px(x, 29, c("tile", 3))

    # Tier 2 (Upper-mid boughs: y=16..30, width ~19px -> x=6..25)
    draw_tier(y_top=16, y_bot=30, half_w_top=4.0, half_w_bot=9.5, lobes=4, snow_ratio=0.58)

    for x in range(10, 22):
        if cv.get(x, 18)[3] == 255:
            cv.px(x, 18, c("tile", 4))

    # Tier 1 + Crown Spire (y=4..18, width ~14px -> x=9..22, with snow-capped leader at y=3..6)
    draw_tier(y_top=6, y_bot=18, half_w_top=1.5, half_w_bot=7.0, lobes=3, snow_ratio=0.60)

    # Crisp frontier pine leader spire at very top (y=3..7)
    cv.vline(15, 3, 6, c("white", 6))
    cv.vline(16, 4, 6, c("coolwhite", 4))
    cv.px(14, 5, c("white", 6))
    cv.px(14, 6, c("white", 6))
    cv.px(17, 6, c("tile", 4))
    cv.px(15, 7, c("foliage", 2))
    cv.px(16, 7, c("foliage", 1))

    return cv.img


# ==============================================================================
# 4. fs-p1-snowfield-lamp.png (16x48) — Frostford Winter Harbor Streetlamp
# ==============================================================================
def build_lamp(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(16, 48, ramps)
    c = cv.c

    # --- Ground Shadow & Snow Drift at Base (y=43..46, x=1..13) ---
    cv.hline(2, 12, 46, c("tile", 1))
    cv.hline(1, 13, 45, c("tile", 3))
    cv.hline(1, 11, 44, c("coolwhite", 4))
    cv.hline(2, 8, 44, c("white", 5))
    # Subtle warm lantern light tint on snow right below lantern (x=9..12, y=44)
    cv.hline(9, 11, 44, c("cream", 5))

    # --- Solid Stone-and-Iron Plinth Base (x=2..9, y=34..44) ---
    # 3/4 stone plinth block (x=2..9, y=38..43)
    cv.rect(2, 38, 9, 43, c("pavement", 2))
    cv.vline(2, 39, 43, c("pavement", 1))
    cv.vline(3, 39, 42, c("pavement", 4))  # sunlit left granite bevel
    cv.vline(4, 39, 42, c("stone", 4))
    cv.vline(8, 39, 43, c("pavement", 1))
    cv.vline(9, 39, 43, c("kuro", 0))      # dark stone shadow edge
    cv.hline(2, 9, 43, c("kuro", 0))
    # Chiseled panel inset on stone plinth
    cv.rect(4, 40, 7, 41, c("pavement", 3))
    cv.hline(4, 7, 42, c("pavement", 1))

    # Fresh snow cushion settled on 3/4 top bevel of stone plinth (y=37..39)
    cv.hline(2, 6, 38, c("white", 6))
    cv.hline(7, 9, 38, c("coolwhite", 4))
    cv.hline(3, 6, 37, c("white", 5))
    cv.hline(7, 8, 37, c("tile", 5))
    cv.px(2, 39, c("coolwhite", 4))
    cv.px(3, 39, c("white", 5))

    # Molded cast-iron pedestal collar (x=3..8, y=34..36)
    cv.hline(3, 8, 36, c("kuro", 1))
    cv.px(4, 36, c("steel", 3))
    cv.px(5, 36, c("steel", 2))
    cv.px(8, 36, c("kuro", 0))
    cv.hline(3, 8, 35, c("kuro", 2))
    cv.px(4, 35, c("steel", 4))
    cv.px(8, 35, c("kuro", 0))
    cv.hline(4, 7, 34, c("kuro", 0))

    # --- Sturdy 4px Cast-Iron & Dark-Timber Post (x=4..7, y=10..34) ---
    for y in range(10, 34):
        cv.px(4, y, c("kuro", 2))
        cv.px(5, y, c("steel", 3))  # crisp cylindrical highlight!
        cv.px(6, y, c("kuro", 1))
        cv.px(7, y, c("kuro", 0))

    # Ornamental iron rings / collars along the post (y=25..26 and y=15..16)
    for cy in (25, 15):
        cv.hline(3, 8, cy, c("steel", 2))
        cv.px(4, cy, c("steel", 4))
        cv.px(5, cy, c("steel", 5))
        cv.px(8, cy, c("kuro", 0))
        cv.hline(3, 8, cy + 1, c("kuro", 0))
        cv.px(4, cy + 1, c("kuro", 2))
    # Tiny snow fleck perched on lower collar!
    cv.px(3, 24, c("white", 6))
    cv.px(4, 24, c("coolwhite", 4))

    # Finial cap on top of main vertical post (x=4..7, y=8..9)
    cv.hline(4, 7, 9, c("steel", 3))
    cv.px(7, 9, c("kuro", 0))
    cv.hline(5, 6, 8, c("white", 6))  # snow dot on post finial

    # --- Curved Wrought-Iron Gooseneck Arm & Scroll Bracket (y=4..16, x=5..13) ---
    # Sturdy 2px arched iron arm sweeping over to x=11..12
    arm_pixels = [
        (6, 9), (6, 8), (7, 7), (7, 6), (8, 6), (8, 5),
        (9, 5), (10, 5), (11, 6), (11, 7), (12, 7), (12, 8),
    ]
    for ax, ay in arm_pixels:
        cv.px(ax, ay, c("steel", 3) if ay <= 6 else c("kuro", 2))
        cv.px(ax, ay + 1, c("kuro", 0))

    # Cute crest of white snow resting along top of curved iron arm (y=3..5)
    cv.hline(8, 10, 4, c("white", 6))
    cv.px(7, 5, c("white", 6))
    cv.px(11, 5, c("coolwhite", 4))

    # Ornamental wrought-iron S-scroll bracket under the arm (x=7..10, y=10..14)
    cv.px(8, 10, c("kuro", 1))
    cv.px(9, 10, c("steel", 2))
    cv.px(8, 11, c("steel", 2))
    cv.px(9, 12, c("kuro", 1))
    cv.px(8, 13, c("kuro", 2))
    cv.px(8, 14, c("steel", 2))

    # --- Hexagonal Brass Lantern with Warm Glow & Snow Cap (x=8..15, y=8..22) ---
    # Cute snow cap on pitched hex lantern roof (y=8..10)
    cv.hline(10, 12, 8, c("white", 6))
    cv.px(13, 8, c("coolwhite", 4))
    cv.hline(9, 12, 9, c("white", 6))
    cv.hline(13, 14, 9, c("coolwhite", 4))
    cv.px(8, 10, c("white", 5))
    cv.hline(9, 12, 10, c("coolwhite", 4))
    cv.hline(13, 14, 10, c("tile", 5))

    # Brass / dark bronze roof eaves (x=8..15, y=11..12)
    cv.hline(8, 15, 11, c("yellow", 2))
    cv.px(9, 11, c("yellow", 4))
    cv.px(10, 11, c("yellow", 3))
    cv.px(15, 11, c("kuro", 0))
    cv.hline(8, 15, 12, c("kuro", 0))
    cv.hline(9, 13, 12, c("yellow", 1))

    # Glowing hexagonal glass cage (x=9..14, y=13..19)
    for y in range(13, 20):
        # Left & right wrought-iron corner bars
        cv.px(9, y, c("kuro", 1))
        cv.px(14, y, c("kuro", 0))
        # Warm glowing interior panes (x=10..13)
        for x in range(10, 14):
            if y == 13:
                gcol = c("orange", 4) if x in (11, 12) else c("orange", 3)
            elif y in (14, 15, 16):
                if x in (11, 12) and y in (15, 16):
                    gcol = c("yellow", 5)  # incandescent warm flame heart (#f8eca0)
                elif x in (10, 11, 12):
                    gcol = c("yellow", 4)
                else:
                    gcol = c("orange", 4)
            elif y in (17, 18):
                gcol = c("yellow", 4) if x == 11 else c("orange", 4)
            else:
                gcol = c("orange", 3)
            cv.px(x, y, gcol)

    # Crisp central hex mullion bar (with bright flame gleam at y=15)
    cv.px(12, 13, c("orange", 1))
    cv.px(12, 14, c("yellow", 2))
    cv.px(11, 15, c("white", 6))  # pure flame sparkle!
    cv.px(12, 18, c("yellow", 2))
    cv.px(12, 19, c("orange", 1))

    # Tapered brass base pan & finial drop (y=20..22)
    cv.hline(9, 14, 20, c("yellow", 2))
    cv.px(10, 20, c("yellow", 4))
    cv.px(14, 20, c("kuro", 0))
    cv.hline(10, 13, 21, c("kuro", 1))
    cv.px(11, 21, c("yellow", 2))
    cv.hline(11, 12, 22, c("kuro", 0))

    return cv.img


# ==============================================================================
# 5. fs-p1-snowfield-rock.png (32x32) — Snow-Capped Alpine Boulder Cluster
# ==============================================================================
def build_rock(ramps: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    cv = PixelCanvas(32, 32, ramps)
    c = cv.c

    # --- Ground Contact Shadow & Base Snow Drifts (y=24..29, x=2..29) ---
    cv.hline(5, 27, 29, c("tile", 1))
    cv.hline(3, 29, 28, c("tile", 2))
    cv.hline(2, 29, 27, c("tile", 4))
    cv.hline(3, 27, 26, c("coolwhite", 3))

    # --- Boulder 3 (Right Flanking Angular Crag: x=19..29, y=13..26) ---
    right_rock = [(19, 16), (23, 13), (27, 14), (29, 19), (29, 25), (25, 26), (19, 25)]
    cv.poly_fill(right_rock, c("pavement", 2))
    # Shaded right-side granite cliff facet
    cv.poly_fill([(24, 15), (27, 14), (29, 19), (29, 25), (25, 26), (24, 21)], c("pavement", 1))
    cv.line(27, 14, 29, 19, c("kuro", 0))
    cv.vline(29, 19, 25, c("kuro", 0))
    cv.line(25, 26, 29, 25, c("kuro", 0))
    # Facet highlight ridge
    cv.line(23, 17, 24, 24, c("pavement", 3))
    # 3/4 Snow pillow on right crag (x=20..28, y=13..18)
    cv.poly_fill([(20, 16), (23, 13), (27, 14), (28, 17), (24, 18), (20, 17)], c("coolwhite", 4))
    cv.hline(22, 25, 14, c("white", 5))
    cv.hline(21, 24, 15, c("white", 6))
    cv.hline(24, 27, 17, c("tile", 5))
    cv.hline(21, 24, 17, c("coolwhite", 3))

    # --- Boulder 1 (Main Tall Central Alpine Granite Boulder: x=6..24, y=4..26) ---
    main_rock = [(6, 15), (7, 8), (11, 4), (18, 4), (22, 8), (24, 16), (23, 25), (15, 26), (7, 25)]
    cv.poly_fill(main_rock, c("pavement", 2))

    # Facet A: Sunlit Left Granite Plane (x=7..13, y=9..23)
    cv.poly_fill([(6, 15), (8, 9), (13, 11), (13, 24), (7, 24)], c("pavement", 4))
    cv.poly_fill([(7, 14), (8, 10), (11, 11), (11, 20), (7, 19)], c("concrete", 4))

    # Facet B: Chiseled Center Granite Plane (x=13..18, y=11..25)
    cv.poly_fill([(13, 11), (18, 11), (19, 25), (13, 25)], c("pavement", 2))
    # Crisp angular granite ridge & rock fissure
    cv.line(13, 11, 12, 23, c("stone", 4))
    cv.line(15, 13, 17, 22, c("pavement", 0))  # diagonal granite crack
    cv.line(16, 13, 18, 21, c("pavement", 3))  # sunlit edge beside crack
    cv.px(15, 16, c("stone", 3))
    cv.px(14, 18, c("concrete", 3))

    # Facet C: Deep Shaded Right Cliff Plane (x=18..24, y=9..25)
    cv.poly_fill([(18, 11), (22, 9), (24, 16), (23, 25), (19, 25)], c("pavement", 1))
    cv.poly_fill([(21, 13), (24, 16), (23, 25), (20, 25)], c("pavement", 0))
    # Material-colored outer silhouette borders (zero #000000!)
    cv.line(6, 15, 7, 9, c("pavement", 1))
    cv.line(22, 8, 24, 16, c("kuro", 0))
    cv.line(24, 16, 23, 25, c("kuro", 0))

    # Broad Sculpted 3/4 Snow Pillow on Main Boulder (x=7..22, y=4..13)
    snow_main = [(7, 10), (9, 6), (12, 4), (17, 4), (21, 7), (22, 11), (19, 13), (14, 12), (10, 13)]
    cv.poly_fill(snow_main, c("white", 5))
    # Top-left bright sunlight zone
    cv.poly_fill([(8, 9), (10, 5), (16, 5), (17, 9), (13, 11), (9, 11)], c("white", 6))
    # Right-side cool snow slope & overhanging shadow lip
    cv.poly_fill([(17, 5), (21, 7), (22, 11), (18, 12), (16, 9)], c("coolwhite", 4))
    cv.line(11, 4, 17, 4, c("coolwhite", 2))
    cv.line(8, 7, 11, 4, c("coolwhite", 3))
    cv.line(18, 5, 21, 7, c("tile", 4))
    # Scalloped overhanging snow lip casting cool shadow onto granite below
    for x, sy in [(8, 11), (9, 12), (10, 13), (11, 13), (12, 12), (13, 12), (14, 12),
                  (15, 12), (16, 13), (17, 13), (18, 13), (19, 13), (20, 12), (21, 11), (22, 11)]:
        cv.px(x, sy, c("tile", 5) if x < 17 else c("tile", 4))
        cv.px(x, sy - 1, c("coolwhite", 4) if x < 17 else c("coolwhite", 3))
        cv.px(x, sy + 1, c("pavement", 0))

    # --- Boulder 2 (Left Foreground Flanking Boulder: x=2..14, y=15..27) ---
    # Dark separation crevice behind foreground boulder
    cv.line(7, 15, 14, 18, c("kuro", 0))
    cv.line(14, 18, 14, 26, c("kuro", 0))

    left_rock = [(2, 20), (4, 16), (9, 15), (13, 17), (14, 22), (13, 27), (5, 27), (2, 25)]
    cv.poly_fill(left_rock, c("pavement", 3))
    # Left sunlit facet
    cv.poly_fill([(2, 20), (4, 18), (8, 19), (8, 26), (3, 25)], c("concrete", 4))
    # Right shaded facet of left boulder
    cv.poly_fill([(8, 19), (13, 18), (14, 22), (13, 27), (8, 27)], c("pavement", 1))
    cv.line(8, 19, 8, 26, c("stone", 4))
    cv.line(2, 20, 2, 25, c("pavement", 1))
    cv.line(2, 25, 5, 27, c("kuro", 0))
    cv.line(5, 27, 13, 27, c("kuro", 0))

    # Plump 3/4 Snow Cushion on Left Boulder (x=3..13, y=15..20)
    cv.poly_fill([(3, 19), (5, 16), (9, 15), (12, 17), (13, 19), (9, 20), (5, 20)], c("white", 6))
    cv.line(4, 17, 9, 15, c("coolwhite", 3))
    cv.line(10, 15, 12, 17, c("tile", 4))
    cv.hline(9, 12, 18, c("coolwhite", 4))
    for x, sy in [(3, 19), (4, 20), (5, 20), (6, 20), (7, 20), (8, 19), (9, 20), (10, 20), (11, 19), (12, 19)]:
        cv.px(x, sy, c("tile", 5) if x < 9 else c("tile", 4))
        cv.px(x, sy + 1, c("pavement", 0) if x >= 8 else c("pavement", 2))

    # --- Nestled Snow Cushions Around Base Crevices (y=24..28) ---
    # Front-center snow pocket between left & right boulders
    cv.hline(12, 21, 25, c("white", 6))
    cv.hline(10, 23, 26, c("white", 5))
    cv.hline(4, 9, 26, c("coolwhite", 4))
    cv.hline(23, 27, 26, c("coolwhite", 3))
    cv.hline(4, 19, 27, c("coolwhite", 4))
    cv.hline(20, 27, 27, c("tile", 5))

    return cv.img


def verify_png(path: Path, expected_size: tuple[int, int], allowed_rgb: set[tuple[int, int, int]]) -> dict[str, int]:
    im = Image.open(path).convert("RGBA")
    w, h = im.size
    assert (w, h) == expected_size, f"{path.name}: expected {expected_size}, got {(w, h)}"

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    assert palette_violations == 0, f"{path.name}: palette_violations={palette_violations}"
    assert alpha_violations == 0, f"{path.name}: alpha_violations={alpha_violations}"
    assert pure_black == 0, f"{path.name}: pure_black={pure_black}"

    return {
        "width": w,
        "height": h,
        "opaque": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("fs-p1-wagon.png", (64, 48), build_wagon),
        ("fs-p1-frozen-warrior.png", (16, 32), build_frozen_warrior),
        ("fs-p1-snowfield-pine.png", (32, 64), build_pine),
        ("fs-p1-snowfield-lamp.png", (16, 48), build_lamp),
        ("fs-p1-snowfield-rock.png", (32, 32), build_rock),
    ]

    for filename, expected_size, builder in specs:
        img = builder(ramps)
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_png(out_path, expected_size, allowed_rgb)
        print(
            f"OK {out_path} ({stats['width']}x{stats['height']}, opaque={stats['opaque']}): "
            f"pv={stats['palette_violations']} av={stats['alpha_violations']} pb={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
