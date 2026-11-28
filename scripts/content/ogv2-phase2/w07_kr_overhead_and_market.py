#!/usr/bin/env python3
"""OGv2 Phase-2 Worker 07: Korean Overhead Canopies, Alley Lights & Market Stalls (Pure 1-Pass).

Generates 6 1x pixel-art sprites locked to harness/object-gen-v2/palettes/fable-city.json:
  1. mc-prop-kr-bay-side.png          (16x32) - Curbside Parallel-Parking T-Divider Line
  2. mc-prop-kr-market-awning.png     (48x16) - 3/4 Sloped Blue-Cream Market Tarpaulin Awning
  3. mc-prop-kr-banner-hang.png       (64x16) - Stretched Korean Alley Promotional Cloth Banner
  4. mc-prop-kr-lantern-string.png    (48x16) - Sagging Alley Cheongsa-Chorong & Bulb String
  5. mc-prop-kr-pojangmacha-tent.png  (48x32) - Iconic Orange Tarpaulin Pojangmacha Tent & Stools
  6. mc-prop-kr-fruit-truck-stall.png (48x32) - Traditional Market Wooden Produce Flatbed Stand
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = ROOT / "tiledata" / "modern-city" / "ogv2-phase2-kr-complete" / "pieces"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)
            for h in hexes
        ]
    return ramps


P = load_ramps()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.im.load()

    def dot(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        xa = max(0, x0)
        xb = min(self.w - 1, x1)
        ya = max(0, y0)
        yb = min(self.h - 1, y1)
        for y in range(ya, yb + 1):
            for x in range(xa, xb + 1):
                self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x0, y, x1, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.rect(x, y0, x, y1, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        border: tuple[int, int, int, int],
        fill: tuple[int, int, int, int] | None = None,
    ) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def bitmap(
        self,
        x0: int,
        y0: int,
        rows: list[str],
        fg: tuple[int, int, int, int],
        shadow: tuple[int, int, int, int] | None = None,
    ) -> int:
        if shadow is not None:
            for dy, row in enumerate(rows):
                for dx, ch in enumerate(row):
                    if ch == "#":
                        self.dot(x0 + dx + 1, y0 + dy + 1, shadow)
        w = 0
        for dy, row in enumerate(rows):
            w = max(w, len(row))
            for dx, ch in enumerate(row):
                if ch == "#":
                    self.dot(x0 + dx, y0 + dy, fg)
        return w


# ==============================================================================
# 1. mc-prop-kr-bay-side.png (16x32, 1x2 decal on transparent background)
# ==============================================================================
def gen_prop_bay_side() -> Canvas:
    cv = Canvas(16, 32)

    # --- Top T-Cap (x=3..12, y=2..3) + raised thermoplastic bevel/edge wear ---
    # Subtle dark-grey asphalt edge wear around top bar
    cv.hline(4, 11, 1, P["asphalt"][3])
    cv.dot(3, 2, P["lane"][1])
    cv.vline(2, 2, 3, P["asphalt"][3])
    cv.vline(13, 2, 4, P["asphalt"][2])
    cv.hline(3, 6, 4, P["asphalt"][2])
    cv.hline(9, 12, 4, P["asphalt"][2])
    cv.dot(5, 4, P["lane"][0])
    cv.dot(10, 4, P["lane"][0])

    # Crisp white thermoplastic top cap (x=3..12, y=2..3)
    cv.hline(3, 11, 2, P["white"][6])
    cv.dot(12, 2, P["white"][5])
    cv.hline(3, 11, 3, P["white"][5])
    cv.dot(12, 3, P["white"][4])
    # Subtle glass-bead grit & tire-scuff wear on top T-bar
    cv.dot(5, 2, P["white"][4])
    cv.dot(10, 2, P["coolwhite"][4])
    cv.dot(4, 3, P["lane"][4])
    cv.dot(11, 3, P["white"][3])

    # --- Vertical Painted Center Stem (x=7..8, y=2..29) ---
    # Subtle dark-grey edge wear & raised right-side paint thickness shadow
    for y in range(4, 28):
        # Right thickness shadow (top-left sunlight)
        cv.dot(9, y, P["asphalt"][2] if y % 3 != 0 else P["lane"][0])
        # Selective left-edge wear & asphalt bevel
        if y in (4, 5, 8, 13, 14, 18, 23, 26, 27):
            cv.dot(6, y, P["asphalt"][3])
        elif y in (9, 15, 22):
            cv.dot(6, y, P["lane"][1])

    # Crisp thermoplastic stem body (x=7..8, y=2..29)
    for y in range(2, 30):
        cv.dot(7, y, P["white"][6])
        cv.dot(8, y, P["white"][5])

    # Realistic tire-crossing scuff bands & asphalt expansion crack
    # Tire scuff band 1 (y=10..11)
    cv.dot(7, 10, P["white"][4])
    cv.dot(8, 10, P["coolwhite"][3])
    cv.dot(7, 11, P["lane"][4])
    cv.dot(8, 11, P["white"][3])
    # Subtle asphalt expansion seam at tile boundary (y=16)
    cv.dot(7, 16, P["lane"][2])
    cv.dot(8, 16, P["white"][3])
    # Tire scuff band 2 (y=21..22)
    cv.dot(7, 21, P["white"][3])
    cv.dot(8, 21, P["lane"][4])
    cv.dot(7, 22, P["coolwhite"][4])
    cv.dot(8, 22, P["white"][4])
    # Extra glass-bead highlights
    for hy in (6, 14, 25):
        cv.dot(8, hy, P["white"][6])

    # --- Bottom T-Cap (x=3..12, y=28..29) + bottom/right thermoplastic shadow ---
    cv.hline(3, 6, 27, P["asphalt"][3])
    cv.hline(9, 12, 27, P["asphalt"][3])
    cv.vline(2, 28, 29, P["asphalt"][3])
    cv.vline(13, 28, 30, P["asphalt"][2])
    cv.hline(3, 12, 30, P["asphalt"][2])
    cv.dot(4, 30, P["lane"][0])
    cv.dot(11, 30, P["lane"][0])

    cv.hline(3, 11, 28, P["white"][6])
    cv.dot(12, 28, P["white"][5])
    cv.hline(3, 10, 29, P["white"][5])
    cv.hline(11, 12, 29, P["white"][4])
    # Subtle wear nicks on bottom T-cap
    cv.dot(5, 28, P["white"][4])
    cv.dot(9, 29, P["lane"][4])
    cv.dot(4, 29, P["white"][3])

    return cv


# ==============================================================================
# 2. mc-prop-kr-market-awning.png (48x16, 3x1 overhead canopy)
# ==============================================================================
def gen_prop_market_awning() -> Canvas:
    cv = Canvas(48, 16)

    # --- Left & Right Folding Steel Support Brackets on Transparent Edges ---
    # Left wall mount & angled arm (x=1..4, y=1..13)
    cv.vline(2, 1, 7, P["steel"][1])
    cv.vline(3, 1, 6, P["steel"][4])
    cv.dot(2, 2, P["steel"][5])  # wall bolt
    cv.dot(2, 6, P["steel"][5])
    # Angled folding arm strut toward front roller tube
    cv.dot(1, 7, P["steel"][2])
    cv.dot(2, 8, P["steel"][4])
    cv.dot(2, 9, P["steel"][3])
    cv.dot(3, 10, P["steel"][5])
    # Hanging steel crank eye-hook on left (x=1..2, y=10..13)
    cv.vline(1, 9, 12, P["steel"][2])
    cv.dot(2, 12, P["steel"][4])
    cv.dot(1, 13, P["steel"][3])

    # Right wall mount & angled arm (x=43..46, y=1..12)
    cv.vline(45, 1, 7, P["steel"][1])
    cv.vline(44, 1, 6, P["steel"][3])
    cv.dot(45, 2, P["steel"][5])
    cv.dot(45, 6, P["steel"][4])
    cv.dot(46, 7, P["steel"][1])
    cv.dot(45, 8, P["steel"][3])
    cv.dot(45, 9, P["steel"][2])
    cv.dot(44, 10, P["steel"][4])
    cv.vline(46, 9, 11, P["steel"][1])

    # --- Rear Wall-Mount Galvanized Steel Channel Bar (x=3..44, y=0..1) ---
    cv.hline(4, 43, 0, P["steel"][1])
    cv.hline(4, 43, 1, P["steel"][4])
    cv.hline(6, 26, 1, P["steel"][5])
    for bx in (6, 13, 20, 27, 34, 41):
        cv.dot(bx, 0, P["steel"][5])
        cv.dot(bx, 1, P["steel"][2])

    # --- 3/4 Sloped Blue-and-Cream Striped Tarpaulin Canopy (x=3..44, y=2..10) ---
    # 7 alternating stripes (6px each across x=3..44: Blue, Cream, Blue, Cream, Blue, Cream, Blue)
    for s_idx in range(7):
        sx0 = 3 + s_idx * 6
        sx1 = sx0 + 5
        is_blue = (s_idx % 2 == 0)

        for y in range(2, 11):
            # Slight 1px 3/4 trapezoid flare from rear (y=2..4: x=4..43) to front (y=5..10: x=3..44)
            xa = max(sx0, 4 if y <= 4 else 3)
            xb = min(sx1, 43 if y <= 4 else 44)

            for x in range(xa, xb + 1):
                # Left/right outer canopy hem contour
                if (y <= 4 and x in (4, 43)) or (y >= 5 and x in (3, 44)):
                    cv.dot(x, y, P["navy"][0] if is_blue else P["steel"][1])
                    continue

                if is_blue:
                    if y == 2:
                        c = P["blue"][5] if x < sx0 + 3 else P["blue"][4]
                    elif y in (3, 4):
                        c = P["blue"][4]
                    elif y in (5, 6, 7):
                        c = P["blue"][3]
                    elif y in (8, 9):
                        c = P["blue"][2]
                    else:  # y == 10: front roller-bar highlight
                        c = P["blue"][4]
                    # Subtle stitched seam crease on right edge of each stripe
                    if x == sx1 and y in (3, 4, 5, 6, 7, 8, 9):
                        c = P["navy"][2] if y <= 6 else P["navy"][1]
                else:
                    if y == 2:
                        c = P["white"][6] if x < sx0 + 3 else P["cream"][6]
                    elif y in (3, 4):
                        c = P["cream"][6]
                    elif y in (5, 6, 7):
                        c = P["cream"][5]
                    elif y in (8, 9):
                        c = P["cream"][4]
                    else:  # y == 10: front roller-bar highlight
                        c = P["cream"][6]
                    if x == sx1 and y in (3, 4, 5, 6, 7, 8, 9):
                        c = P["cream"][3]
                cv.dot(x, y, c)

    # --- Front Crease Line & Scalloped Front Valance (x=3..44, y=11..15) ---
    # Front galvanized bar peek behind scallop notches
    cv.hline(3, 44, 12, P["steel"][2])

    for s_idx in range(7):
        sx0 = 3 + s_idx * 6
        is_blue = (s_idx % 2 == 0)

        # y=11: crease under front roller bar
        for dx in range(6):
            x = sx0 + dx
            if x in (3, 44):
                cv.dot(x, 11, P["navy"][0])
            else:
                cv.dot(x, 11, P["navy"][1] if is_blue else P["cream"][2])

        # y=12..15: vertical valance stripe + rounded U-scallop bottom hem
        for dx in range(6):
            x = sx0 + dx
            if dx in (0, 5):
                # Scallop notch (shorter: y=12..13)
                cv.dot(x, 12, P["blue"][2] if is_blue else P["cream"][3])
                cv.dot(x, 13, P["navy"][0] if is_blue else P["cream"][0])
            else:
                # Scallop lobe belly (longer: y=12..15)
                cv.dot(x, 12, P["blue"][3] if is_blue else P["cream"][4])
                cv.dot(x, 13, P["blue"][2] if is_blue else P["cream"][3])
                # Crisp white/cream piping trim along scallop curve at y=14
                cv.dot(x, 14, P["coolwhite"][4] if is_blue else P["cream"][5])
                # Soft bottom contour at y=15
                cv.dot(x, 15, P["navy"][0] if is_blue else P["cream"][0])

    return cv


# ==============================================================================
# 3. mc-prop-kr-banner-hang.png (64x16, 4x1 overhead alley banner)
# ==============================================================================
def gen_prop_banner_hang() -> Canvas:
    cv = Canvas(64, 16)

    # --- Left Guy-Ropes & Pole Anchor Rings (x=0..5) ---
    # Top-left & bottom-left wall/pole iron brackets
    cv.rect(0, 0, 1, 2, P["steel"][2])
    cv.dot(0, 1, P["steel"][5])
    cv.rect(0, 13, 1, 15, P["steel"][2])
    cv.dot(0, 14, P["steel"][5])
    # Upper diagonal guy-rope (0,1) -> (5,3)
    upper_l = [(1, 1), (2, 1), (3, 2), (4, 2), (5, 3)]
    for rx, ry in upper_l:
        cv.dot(rx, ry, P["straw"][4])
        cv.dot(rx, ry + 1, P["wood"][2])
    # Lower diagonal guy-rope (0,14) -> (5,12)
    lower_l = [(1, 14), (2, 14), (3, 13), (4, 13), (5, 12)]
    for rx, ry in lower_l:
        cv.dot(rx, ry, P["straw"][4])
        cv.dot(rx, ry + 1, P["wood"][2])

    # --- Right Guy-Ropes & Pole Anchor Rings (x=58..63) ---
    cv.rect(62, 0, 63, 2, P["steel"][2])
    cv.dot(63, 1, P["steel"][5])
    cv.rect(62, 13, 63, 15, P["steel"][2])
    cv.dot(63, 14, P["steel"][5])
    # Upper diagonal guy-rope (58,3) -> (62,1)
    upper_r = [(58, 3), (59, 2), (60, 2), (61, 1), (62, 1)]
    for rx, ry in upper_r:
        cv.dot(rx, ry, P["straw"][4])
        cv.dot(rx, ry + 1, P["wood"][2])
    # Lower diagonal guy-rope (58,12) -> (62,14)
    lower_r = [(58, 12), (59, 13), (60, 13), (61, 14), (62, 14)]
    for rx, ry in lower_r:
        cv.dot(rx, ry, P["straw"][4])
        cv.dot(rx, ry + 1, P["wood"][2])

    # --- Wooden Stretcher Dowel Rods at Banner Ends (x=6 and x=57) ---
    for sx in (6, 57):
        cv.vline(sx, 1, 14, P["wood"][2])
        cv.vline(sx, 2, 13, P["cedar"][4])
        cv.dot(sx, 1, P["cedar"][5])
        cv.dot(sx, 14, P["wood"][1])

    # --- Stretched Cloth Banner Body (x=7..56) with Gentle 1px Catenary Sag ---
    for x in range(7, 57):
        sag = 1 if 18 <= x <= 45 else 0
        yt = 2 + sag
        yb = 13 + sag

        # Soft material hem contours (navy/cream, zero pure black)
        if x <= 18 or x >= 47:
            cv.dot(x, yt, P["navy"][2])
            cv.dot(x, yb, P["navy"][1])
        else:
            cv.dot(x, yt, P["cream"][2])
            cv.dot(x, yb, P["cream"][1])

        # Cloth interior fill: sky-blue left/right wings + warm cream center field
        for y in range(yt + 1, yb):
            # Diagonal chevron boundary between sky-blue wings & cream center
            in_left_blue = (x <= 16 + (y - yt) // 3)
            in_right_blue = (x >= 48 + (y - yt) // 4)

            if in_left_blue or in_right_blue:
                if y == yt + 1:
                    c = P["glass"][6]
                elif y <= yt + 5:
                    c = P["blue"][5]
                elif y <= yb - 3:
                    c = P["glass"][5]
                else:
                    c = P["blue"][4]
            else:
                if y == yt + 1:
                    c = P["white"][6]
                elif y <= yt + 5:
                    c = P["cream"][6]
                elif y <= yb - 3:
                    c = P["cream"][5]
                else:
                    c = P["cream"][4]
            cv.dot(x, y, c)

    # Subtle diagonal tension-fold sheen across cloth
    for i in range(5):
        cv.dot(19 + i, 5 + i, P["white"][6])
        cv.dot(41 + i, 6 + i, P["cream"][3])

    # Silver corner grommets
    for gx, gy in ((7, 3), (7, 12), (56, 3), (56, 12)):
        cv.dot(gx, gy, P["steel"][5])

    # --- Festive Korean Traditional Motif on Left Sky-Blue Wing (x=9..15, y=4..11) ---
    # Coral/gold/navy Korean market emblem (taegeuk-blossom)
    cv.rect(10, 5, 14, 10, P["navy"][2])
    cv.hline(11, 13, 4, P["yellow"][5])
    cv.hline(11, 13, 11, P["yellow"][4])
    cv.rect(10, 5, 14, 7, P["red"][4])
    cv.dot(11, 6, P["red"][5])
    cv.rect(10, 8, 14, 10, P["blue"][3])
    cv.dot(13, 8, P["red"][4])
    cv.dot(11, 7, P["blue"][3])

    # --- Decorative Coral/Navy Accent Bars on Right Sky-Blue Wing (x=50..54, y=5..10) ---
    cv.hline(50, 54, 5, P["navy"][2])
    cv.hline(50, 53, 7, P["red"][4])
    cv.hline(50, 54, 9, P["navy"][2])
    cv.dot(54, 7, P["yellow"][5])

    # --- Crisp Coral & Navy Hangul Stroke Blocks ("시장축제", ZERO English letters) ---
    hangul_blocks = [
        # "시" (coral)
        (20, P["red"][4], P["cream"][3], [
            "..#..#",
            "..#..#",
            ".#.#.#",
            ".#.#.#",
            "#..#.#",
            "#..#.#",
            ".....#",
        ]),
        # "장" (coral)
        (27, P["red"][3], P["cream"][3], [
            "####.#",
            ".##..#",
            "#..###",
            ".....#",
            ".####.",
            "#....#",
            ".####.",
        ]),
        # "축" (navy)
        (34, P["navy"][2], P["cream"][3], [
            "..##..",
            "######",
            ".#..#.",
            "######",
            "...#..",
            ".#####",
            ".....#",
        ]),
        # "제" (navy)
        (41, P["navy"][1], P["cream"][3], [
            "###.#.",
            ".#..#.",
            ".#.###",
            "#.#.#.",
            "#.#.#.",
            "....#.",
            "....#.",
        ]),
    ]
    for hx, fg_col, sh_col, rows in hangul_blocks:
        cv.bitmap(hx, 5, rows, fg_col, sh_col)

    return cv


# ==============================================================================
# 4. mc-prop-kr-lantern-string.png (48x16, 3x1 overhead festival lights)
# ==============================================================================
def gen_prop_lantern_string() -> Canvas:
    cv = Canvas(48, 16)

    # --- Wall/Pole Porcelain Insulator Hooks at Left & Right Ends ---
    cv.rect(0, 0, 1, 2, P["steel"][2])
    cv.dot(0, 0, P["steel"][5])
    cv.rect(46, 0, 47, 2, P["steel"][2])
    cv.dot(47, 0, P["steel"][5])

    # --- Gently Sagging Dark Insulated Electric Wire across Alley (x=0..47) ---
    def wire_y(x: int) -> int:
        if x <= 4 or x >= 43:
            return 1
        if x <= 11 or x >= 36:
            return 2
        if x <= 18 or x >= 29:
            return 3
        return 4

    for x in range(48):
        wy = wire_y(x)
        cv.dot(x, wy, P["kuro"][1] if x % 4 == 0 else P["kuro"][0])
        # Subtle top insulation highlight at catenary steps
        if x in (5, 12, 19, 28, 35, 42):
            cv.dot(x, wy - 1, P["kuro"][3])

    # --- Warm Golden String Bulbs Hanging Between Lanterns ---
    bulb_xs = [2, 9, 19, 28, 38, 45]
    for bx in bulb_xs:
        wy = wire_y(bx)
        # Dark brass/bakelite socket
        cv.dot(bx, wy + 1, P["kuro"][2])
        # Glowing warm golden glass filament bulb + soft solid-pixel glow rim
        cv.dot(bx, wy + 2, P["yellow"][5])
        cv.dot(bx - 1, wy + 2, P["orange"][4])
        cv.dot(bx + 1, wy + 2, P["yellow"][4])
        cv.dot(bx, wy + 3, P["yellow"][4])

    # --- 5 Alternating Red-and-Blue Korean Cheongsa-Chorong Silk Lanterns ---
    # Traditional Korean Cheongsa-chorong pairs red & blue silk panels with warm core light.
    # Alternating primary colorways across the 5 lanterns for rich rhythm!
    lantern_xs = [5, 14, 24, 33, 42]
    for idx, cx in enumerate(lantern_xs):
        wy = wire_y(cx)
        ty = wy + 1  # top wooden cap row
        red_dominant = (idx % 2 == 0)

        # Hanging cord & carved dark-wood top rim (cx-1..cx+1)
        cv.dot(cx, ty, P["kuro"][1])
        cv.hline(cx - 1, cx + 1, ty + 1, P["wood"][1])
        cv.dot(cx, ty + 1, P["cedar"][4])

        # Upper silk section (2 rows: ty+2..ty+3, width 5px: cx-2..cx+2)
        if red_dominant:
            # Crimson silk upper hood
            for ry in (ty + 2, ty + 3):
                cv.dot(cx - 2, ry, P["red"][1])
                cv.dot(cx - 1, ry, P["red"][4])
                cv.dot(cx, ry, P["orange"][4] if ry == ty + 2 else P["yellow"][4])
                cv.dot(cx + 1, ry, P["red"][3])
                cv.dot(cx + 2, ry, P["red"][1])
        else:
            # Royal blue silk upper hood
            for ry in (ty + 2, ty + 3):
                cv.dot(cx - 2, ry, P["navy"][1])
                cv.dot(cx - 1, ry, P["blue"][4])
                cv.dot(cx, ry, P["blue"][5] if ry == ty + 2 else P["glass"][6])
                cv.dot(cx + 1, ry, P["blue"][3])
                cv.dot(cx + 2, ry, P["navy"][0])

        # Warm glowing candle-lit middle seam (ty+4..ty+5)
        cv.dot(cx - 2, ty + 4, P["red"][2] if red_dominant else P["navy"][1])
        cv.dot(cx - 1, ty + 4, P["orange"][4] if red_dominant else P["blue"][4])
        cv.dot(cx, ty + 4, P["yellow"][5])
        cv.dot(cx + 1, ty + 4, P["orange"][3] if red_dominant else P["teal"][4])
        cv.dot(cx + 2, ty + 4, P["red"][1] if red_dominant else P["navy"][0])

        # Lower contrasting Cheongsa-chorong silk skirt (2 rows: ty+5..ty+6)
        if red_dominant:
            # Deep blue silk lower skirt under red upper hood
            for ry in (ty + 5, ty + 6):
                cv.dot(cx - 2, ry, P["navy"][1])
                cv.dot(cx - 1, ry, P["blue"][4])
                cv.dot(cx, ry, P["teal"][4] if ry == ty + 5 else P["blue"][3])
                cv.dot(cx + 1, ry, P["blue"][2])
                cv.dot(cx + 2, ry, P["navy"][0])
        else:
            # Crimson silk lower skirt under blue upper hood
            for ry in (ty + 5, ty + 6):
                cv.dot(cx - 2, ry, P["red"][1])
                cv.dot(cx - 1, ry, P["red"][4])
                cv.dot(cx, ry, P["orange"][4] if ry == ty + 5 else P["red"][3])
                cv.dot(cx + 1, ry, P["red"][2])
                cv.dot(cx + 2, ry, P["red"][0])

        # Carved dark-wood bottom collar (ty+7) & crimson/gold silk tassel (ty+8..ty+9)
        cv.hline(cx - 1, cx + 1, ty + 7, P["wood"][1])
        cv.dot(cx, ty + 7, P["yellow"][4])
        cv.dot(cx, ty + 8, P["red"][4])
        if ty + 9 < 16:
            cv.dot(cx, ty + 9, P["orange"][4] if red_dominant else P["yellow"][4])

    return cv


# ==============================================================================
# 5. mc-prop-kr-pojangmacha-tent.png (48x32, 3x2 street tent + LPG + stools)
# ==============================================================================
def gen_prop_pojangmacha_tent() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadow (x=2..46, y=28..30) ---
    cv.rect(3, 28, 46, 30, P["asphalt"][0])
    cv.hline(5, 45, 30, P["pavement"][0])
    cv.hline(2, 39, 29, P["asphalt"][0])

    # ==========================================================================
    # 1) 3/4 Sloped Bright Orange Tarpaulin Roof Canopy (x=2..39, y=1..10)
    # ==========================================================================
    # Rear ridge contour & sunlit ridge crest
    cv.hline(5, 36, 1, P["orange"][0])
    for y in range(2, 10):
        # Flare from x=4..37 at y=2..3 -> x=3..38 at y=4..6 -> x=2..39 at y=7..9
        pad = 2 if y <= 3 else (1 if y <= 6 else 0)
        xa = 2 + pad
        xb = 39 - pad
        for x in range(xa, xb + 1):
            if x in (xa, xb):
                cv.dot(x, y, P["orange"][0] if x == xb else P["orange"][1])
                continue
            # Top-left warm sunlight across vivid Korean pojangmacha orange tarp
            if y == 2:
                c = P["orange"][5] if x <= 26 else P["orange"][4]
            elif y <= 4:
                c = P["orange"][4] if x <= 24 else P["orange"][3]
            elif y <= 7:
                c = P["orange"][4] if x <= 14 else (P["orange"][3] if x <= 30 else P["red"][3])
            else:
                c = P["orange"][3] if x <= 20 else P["orange"][2]
            cv.dot(x, y, c)

    # Internal steel pipe rafters pressing subtly under stretched orange tarp
    for rx in (11, 20, 29):
        for ry in range(2, 9):
            cv.dot(rx, ry, P["orange"][5] if ry <= 5 else P["orange"][4])
            cv.dot(rx + 1, ry, P["orange"][2])

    # Front tarp eave fold & valance strip (x=2..39, y=9..10)
    cv.hline(3, 38, 9, P["orange"][5])
    cv.hline(25, 38, 9, P["orange"][4])
    cv.hline(2, 39, 10, P["red"][3])
    cv.hline(3, 22, 10, P["orange"][3])
    cv.dot(2, 10, P["orange"][0])
    cv.dot(39, 10, P["orange"][0])
    # Grommet eyelets along front orange valance
    for gx in (6, 13, 20, 27, 34):
        cv.dot(gx, 10, P["cream"][5])

    # ==========================================================================
    # 2) Rolled-Up Clear Vinyl Front Curtain (x=3..38, y=11..13)
    # ==========================================================================
    cv.hline(3, 38, 11, P["glass"][4])
    cv.hline(3, 38, 12, P["glass"][6])
    cv.hline(6, 28, 12, P["white"][6])  # glossy vinyl roll highlight
    cv.hline(3, 38, 13, P["glass"][3])
    cv.dot(3, 12, P["steel"][2])
    cv.dot(38, 12, P["steel"][2])
    # Orange tarp tie-straps holding rolled clear vinyl curtain up
    for tx in (8, 17, 25, 33):
        cv.vline(tx, 11, 13, P["red"][4])
        cv.dot(tx, 11, P["orange"][5])

    # ==========================================================================
    # 3) Side Tarpaulin Curtains, Steel Poles & Clear Vinyl Side Windows
    # ==========================================================================
    # Left side wall (x=3..5, y=13..27)
    cv.vline(3, 11, 27, P["orange"][1])
    cv.rect(4, 14, 5, 19, P["glass"][5])  # clear vinyl window panel
    cv.dot(4, 15, P["white"][6])
    cv.dot(5, 17, P["glass"][6])
    cv.rect(4, 20, 5, 27, P["orange"][3])
    cv.vline(6, 14, 27, P["steel"][4])    # front-left galvanized tent pole

    # Right side wall (x=36..38, y=13..27)
    cv.vline(35, 14, 27, P["steel"][3])   # front-right galvanized tent pole
    cv.rect(36, 14, 37, 19, P["glass"][4])
    cv.dot(36, 15, P["glass"][6])
    cv.rect(36, 20, 37, 27, P["orange"][2])
    cv.vline(38, 11, 27, P["orange"][0])

    # ==========================================================================
    # 4) Warm Glowing Pojangmacha Interior, Hanging Bulbs & Cooking Counter
    # ==========================================================================
    # Warm dark-amber interior backdrop (x=7..34, y=14..17)
    cv.rect(7, 14, 34, 17, P["rooftile"][1])
    cv.rect(9, 14, 32, 16, P["orange"][1])
    # Wooden hanging menu strips on back rail (abstract stroke ticks, ZERO English)
    for mx in (17, 20, 23):
        cv.rect(mx, 14, mx + 1, 16, P["cedar"][5])
        cv.dot(mx, 15, P["wood"][2])
    # Two warm incandescent bulbs glowing inside tent
    for lx in (12, 29):
        cv.dot(lx, 14, P["yellow"][5])
        cv.dot(lx - 1, 14, P["orange"][4])
        cv.dot(lx + 1, 14, P["orange"][4])
        cv.dot(lx, 15, P["yellow"][4])
    # Green soju bottles lined up on right shelf (x=31..34, y=15..17)
    for sx in (31, 33):
        cv.vline(sx, 16, 17, P["green"][3])
        cv.dot(sx, 15, P["white"][6])

    # 3/4 Stainless Steel Cooking Counter Deck (x=6..35, y=17..20)
    cv.rect(6, 17, 35, 20, P["steel"][4])
    cv.hline(6, 35, 17, P["steel"][5])
    cv.hline(6, 35, 20, P["steel"][2])

    # Left Pan: Glossy Red Tteokbokki Flat Pan ("떡볶이 판", x=8..17, y=17..19)
    cv.box(8, 17, 17, 19, P["steel"][2], P["red"][3])
    cv.hline(9, 16, 18, P["red"][4])
    cv.dot(10, 18, P["white"][6])     # rice cake (떡)
    cv.dot(13, 18, P["cream"][6])     # rice cake
    cv.dot(15, 18, P["orange"][4])    # fish cake triangle
    cv.dot(12, 18, P["foliage"][5])   # green scallion

    # Center Vat: Steaming Udon & Odeng Skewer Broth Pot ("어묵·우동 통", x=19..28, y=17..19)
    cv.box(19, 17, 28, 19, P["steel"][5], P["straw"][4])
    cv.vline(24, 17, 19, P["steel"][5])  # compartment divider
    cv.hline(20, 23, 18, P["yellow"][4])
    cv.hline(25, 27, 18, P["cream"][5])  # udon noodles in broth
    # Bamboo odeng skewers poking up + tiny steam wisps
    cv.dot(20, 16, P["cedar"][5])
    cv.dot(22, 16, P["straw"][5])
    cv.dot(14, 16, P["cream"][6])        # rising steam wisp
    cv.dot(25, 16, P["white"][6])        # rising steam wisp
    # Small white serving bowl & green soju bottle on counter right (x=30..34)
    cv.hline(30, 31, 18, P["white"][6])
    cv.dot(30, 17, P["red"][4])
    cv.vline(33, 17, 18, P["green"][4])

    # ==========================================================================
    # 5) Lower Orange Tarpaulin Skirt & Cart Wheels (x=5..36, y=21..28)
    # ==========================================================================
    cv.rect(5, 21, 36, 27, P["orange"][3])
    cv.hline(5, 36, 21, P["orange"][2])
    cv.rect(22, 21, 36, 27, P["orange"][2])
    cv.hline(5, 36, 27, P["orange"][0])
    for fx in (11, 17, 24, 31):
        cv.vline(fx, 21, 26, P["orange"][1])
    # Cart caster wheels under tent corners
    for wx in (6, 34):
        cv.rect(wx, 27, wx + 1, 28, P["kuro"][1])
        cv.dot(wx, 27, P["steel"][3])

    # ==========================================================================
    # 6) 3 Iconic Red Plastic Stools in Front (x=8..13, 18..23, 28..33, y=22..29)
    # ==========================================================================
    for sx in (8, 18, 28):
        # Shadow cast on tarp behind stool
        cv.rect(sx + 1, 22, sx + 5, 27, P["orange"][1])
        # 3/4 Molded Round Red Plastic Seat Top (y=22..24)
        cv.hline(sx + 1, sx + 4, 22, P["red"][4])
        cv.rect(sx, 23, sx + 5, 24, P["red"][3])
        cv.dot(sx + 1, 23, P["red"][5])  # glossy plastic highlight
        cv.dot(sx + 3, 23, P["red"][1])  # iconic center finger hole!
        cv.hline(sx, sx + 5, 24, P["red"][1])
        # 4 Splayed Red Plastic Legs & Cross-Ring (y=25..29)
        cv.vline(sx, 25, 29, P["red"][3])
        cv.vline(sx + 1, 25, 28, P["red"][1])
        cv.vline(sx + 4, 25, 28, P["red"][1])
        cv.vline(sx + 5, 25, 29, P["red"][2])
        cv.hline(sx + 1, sx + 4, 27, P["red"][2])
        cv.dot(sx, 29, P["red"][0])
        cv.dot(sx + 5, 29, P["red"][0])

    # ==========================================================================
    # 7) Side Grey 20kg LPG Gas Cylinder & Orange Rubber Hose (x=38..46, y=14..29)
    # ==========================================================================
    # Flexible orange gas hose connecting LPG regulator to tent burner
    cv.dot(41, 16, P["orange"][3])
    cv.dot(40, 17, P["orange"][4])
    cv.vline(39, 18, 20, P["orange"][4])
    cv.dot(38, 20, P["orange"][2])

    # Protective slotted steel top valve shroud (x=41..45, y=14..16)
    cv.box(41, 14, 45, 16, P["steel"][1], P["steel"][3])
    cv.hline(42, 44, 14, P["steel"][5])
    cv.dot(43, 15, P["red"][4])     # brass/red shutoff handwheel
    cv.dot(42, 15, P["yellow"][4])  # brass regulator

    # Cylindrical grey steel LPG tank body (x=40..46, y=17..27)
    cv.hline(41, 45, 17, P["steel"][4])
    cv.dot(42, 17, P["steel"][6])
    for gy in range(18, 28):
        cv.dot(40, gy, P["steel"][1])
        cv.dot(41, gy, P["steel"][4])
        cv.dot(42, gy, P["steel"][5])  # cylindrical left-center highlight
        cv.dot(43, gy, P["steel"][3])
        cv.dot(44, gy, P["steel"][3])
        cv.dot(45, gy, P["steel"][2])
        cv.dot(46, gy, P["kuro"][1])
    # Center circumferential weld seam (y=22) & red safety band (y=20)
    cv.hline(41, 45, 22, P["steel"][2])
    cv.hline(42, 44, 20, P["red"][3])
    # Steel ring base foot (x=41..45, y=28..29)
    cv.hline(41, 45, 28, P["steel"][2])
    cv.hline(41, 45, 29, P["kuro"][0])
    cv.dot(42, 28, P["steel"][4])

    return cv


# ==============================================================================
# 6. mc-prop-kr-fruit-truck-stall.png (48x32, 3x2 wooden produce flatbed stand)
# ==============================================================================
def gen_prop_fruit_truck_stall() -> Canvas:
    cv = Canvas(48, 32)

    # --- Ground Contact Shadow (x=2..46, y=28..30) ---
    cv.rect(3, 28, 45, 30, P["asphalt"][0])
    cv.hline(5, 44, 30, P["pavement"][0])

    # ==========================================================================
    # 1) Sturdy Timber Legs & Under-Deck Crate Storage (x=4..43, y=23..29)
    # ==========================================================================
    cv.rect(6, 24, 41, 27, P["wood"][0])  # deep shadow under flatbed
    # Lower storage crossbar
    cv.hline(6, 41, 27, P["wood"][2])

    # Spare blue plastic crate & kraft fruit box stored underneath
    cv.box(8, 24, 17, 28, P["navy"][1], P["blue"][3])
    cv.hline(9, 16, 25, P["blue"][4])
    cv.box(28, 24, 38, 28, P["wood"][1], P["cedar"][4])
    cv.hline(29, 37, 25, P["straw"][4])
    cv.hline(30, 35, 26, P["red"][3])

    # 3 Heavy Cedar Sawhorse Front Legs (x=4..6, 22..24, 41..43)
    for lx in (4, 22, 41):
        cv.rect(lx, 23, lx + 2, 29, P["cedar"][3])
        cv.vline(lx, 23, 29, P["cedar"][4])
        cv.vline(lx + 2, 23, 29, P["wood"][1])
        cv.hline(lx, lx + 2, 29, P["wood"][0])

    # ==========================================================================
    # 2) Tilted 3/4 Wooden Produce Flatbed Display Deck (x=2..45, y=11..23)
    # ==========================================================================
    # Rear headboard & green market-turf display bed
    cv.hline(4, 43, 11, P["wood"][1])
    cv.hline(4, 43, 12, P["cedar"][4])
    for y in range(13, 21):
        pad = 1 if y <= 16 else 0
        xa = 2 + pad
        xb = 45 - pad
        cv.hline(xa, xb, y, P["foliage"][1])  # dark green market mat lining
        # Wooden side rails
        cv.dot(xa, y, P["wood"][1])
        cv.dot(xa + 1, y, P["cedar"][4])
        cv.dot(xb - 1, y, P["cedar"][3])
        cv.dot(xb, y, P["wood"][0])

    # Internal wooden crate dividers across tilted deck
    for dx in (14, 24, 34):
        cv.vline(dx, 12, 20, P["cedar"][3])
        cv.vline(dx + 1, 12, 20, P["wood"][2])

    # Thick front cedar lip board (x=2..45, y=21..23)
    cv.hline(2, 45, 21, P["cedar"][5])
    cv.hline(2, 45, 22, P["cedar"][3])
    cv.hline(2, 45, 23, P["wood"][1])
    cv.vline(2, 21, 23, P["wood"][1])
    cv.vline(45, 21, 23, P["wood"][0])
    for nx in (6, 14, 24, 34, 42):
        cv.dot(nx, 22, P["wood"][1])

    # ==========================================================================
    # 3) Four Overflowing Korean Market Fruit Crates (x=4..43, y=11..20)
    # ==========================================================================

    # --- A. Striped Green Watermelons ("수박", x=4..13, y=12..20) ---
    def draw_watermelon(wx: int, wy: int) -> None:
        # 5x5 round watermelon with dark tiger stripes & curly stem
        cv.rect(wx + 1, wy, wx + 3, wy + 4, P["foliage"][4])
        cv.rect(wx, wy + 1, wx + 4, wy + 3, P["foliage"][4])
        # Sunlit top-left rind sheen
        cv.dot(wx + 1, wy + 1, P["foliage"][6])
        cv.dot(wx + 2, wy, P["foliage"][5])
        # Dark-green vertical jagged watermelon stripes!
        cv.vline(wx + 1, wy + 2, wy + 3, P["foliage"][0])
        cv.vline(wx + 3, wy + 1, wy + 3, P["foliage"][0])
        cv.dot(wx + 2, wy + 4, P["foliage"][1])
        cv.dot(wx + 4, wy + 2, P["foliage"][1])
        # Tiny T-stem at top
        cv.dot(wx + 2, wy - 1, P["straw"][3])

    draw_watermelon(4, 12)
    draw_watermelon(9, 12)
    draw_watermelon(4, 16)
    draw_watermelon(9, 16)

    # --- B. Bright Orange Tangerines in Blue Crate ("감귤", x=15..23, y=12..20) ---
    cv.rect(15, 13, 23, 20, P["blue"][2])
    cv.hline(15, 23, 20, P["blue"][4])
    tangerines = [
        (16, 12), (19, 12), (21, 13),
        (15, 15), (18, 14), (20, 15), (22, 15),
        (16, 17), (19, 17), (21, 17),
    ]
    for tx, ty in tangerines:
        cv.rect(tx, ty, tx + 1, ty + 1, P["orange"][4])
        cv.dot(tx, ty, P["orange"][5])
        cv.dot(tx + 1, ty + 1, P["orange"][3])
    # Tiny green tangerine leaf sprigs
    cv.dot(18, 13, P["foliage"][5])
    cv.dot(21, 16, P["foliage"][5])

    # --- C. Glossy Crimson Apples in Cedar Crate ("사과", x=25..33, y=12..20) ---
    cv.rect(25, 13, 33, 20, P["wood"][2])
    cv.hline(25, 33, 20, P["cedar"][4])
    apples = [
        (26, 12), (29, 12), (31, 12),
        (25, 15), (28, 14), (31, 15),
        (26, 17), (29, 17), (31, 17),
    ]
    for ax, ay in apples:
        cv.rect(ax, ay, ax + 2, ay + 2, P["red"][3])
        cv.dot(ax + 1, ay + 1, P["red"][4])
        cv.dot(ax, ay, P["pink"][5])      # glossy apple highlight
        cv.dot(ax + 2, ay + 2, P["red"][1])
        cv.dot(ax + 1, ay, P["wood"][1])  # stem dimple

    # --- D. Golden Korean Pears in Foam Nets ("배", x=35..43, y=12..20) ---
    cv.rect(35, 13, 43, 20, P["wood"][2])
    cv.hline(35, 43, 20, P["cedar"][4])
    pears = [
        (36, 12), (40, 12),
        (35, 15), (38, 15), (41, 15),
        (36, 17), (40, 17),
    ]
    for px, py in pears:
        cv.rect(px, py, px + 2, py + 2, P["yellow"][4])
        cv.dot(px, py, P["yellow"][5])
        cv.dot(px + 2, py + 1, P["yellow"][3])
        cv.dot(px + 1, py, P["wood"][2])  # pear stem
        # Iconic white protective foam cushion wrap on front row pears!
        if py == 17:
            cv.hline(px, px + 2, py + 2, P["white"][6])
            cv.dot(px + 1, py + 2, P["coolwhite"][4])

    # ==========================================================================
    # 4) Cardboard Hand-Written Price Tags (ZERO English letters!)
    # ==========================================================================
    price_tags = [
        (7, 19),   # watermelon price card
        (18, 19),  # tangerine price card
        (30, 19),  # apple/pear price card
    ]
    for kx, ky in price_tags:
        cv.box(kx, ky, kx + 4, ky + 3, P["wood"][2], P["cream"][6])
        cv.hline(kx + 1, kx + 3, ky, P["red"][4])  # red starburst top header
        # Red/dark marker price strokes (pure abstract ticks, no letters)
        cv.dot(kx + 1, ky + 1, P["red"][3])
        cv.dot(kx + 3, ky + 1, P["kuro"][1])
        cv.hline(kx + 1, kx + 3, ky + 2, P["red"][3])

    # ==========================================================================
    # 5) Small Tilted Market Shade Umbrella at Upper-Left (x=2..21, y=0..14)
    # ==========================================================================
    # Angled steel parasol pole rising from deck at (12, 14) up to canopy center
    cv.vline(12, 8, 14, P["steel"][4])
    cv.vline(13, 8, 13, P["steel"][2])

    # Top finial knob (x=11..12, y=0)
    cv.hline(11, 12, 0, P["yellow"][4])

    # 3/4 Octagonal Red-and-Cream Striped Market Parasol Canopy (x=2..21, y=1..8)
    canopy_spans = {
        1: (8, 15),
        2: (5, 18),
        3: (3, 20),
        4: (2, 21),
        5: (2, 21),
        6: (2, 21),
        7: (2, 21),
    }
    for cy, (xa, xb) in canopy_spans.items():
        for cx in range(xa, xb + 1):
            # 5 radial parasol gores across x=2..21
            gore = (cx - 2) // 4  # 0..4 -> Red, Cream, Red, Cream, Red
            is_red = (gore % 2 == 0)
            if cx in (xa, xb) or cy == 1:
                cv.dot(cx, cy, P["red"][1] if is_red else P["cream"][2])
                continue
            if is_red:
                if cy <= 3:
                    c = P["red"][5] if cx <= 11 else P["red"][4]
                elif cy <= 5:
                    c = P["red"][4] if cx <= 12 else P["red"][3]
                else:
                    c = P["red"][3] if cx <= 10 else P["red"][2]
            else:
                if cy <= 3:
                    c = P["white"][6] if cx <= 11 else P["cream"][6]
                elif cy <= 5:
                    c = P["cream"][6] if cx <= 12 else P["cream"][5]
                else:
                    c = P["cream"][5] if cx <= 10 else P["cream"][4]
            cv.dot(cx, cy, c)

    # Scalloped parasol valance fringe along y=8 (x=2..21)
    for cx in range(2, 22):
        gore = (cx - 2) // 4
        is_red = (gore % 2 == 0)
        if (cx - 2) % 4 in (0, 3):
            cv.dot(cx, 8, P["red"][0] if is_red else P["cream"][1])
        else:
            cv.dot(cx, 8, P["red"][3] if is_red else P["cream"][5])
            cv.dot(cx, 9, P["red"][0] if is_red else P["cream"][1])

    return cv


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgb = load_palette(PALETTE_PATH)

    specs = [
        ("mc-prop-kr-bay-side.png", gen_prop_bay_side),
        ("mc-prop-kr-market-awning.png", gen_prop_market_awning),
        ("mc-prop-kr-banner-hang.png", gen_prop_banner_hang),
        ("mc-prop-kr-lantern-string.png", gen_prop_lantern_string),
        ("mc-prop-kr-pojangmacha-tent.png", gen_prop_pojangmacha_tent),
        ("mc-prop-kr-fruit-truck-stall.png", gen_prop_fruit_truck_stall),
    ]

    failed = False
    print(f"{'Sprite':<34} {'Size':<8} {'Opaque':>7} {'Colors':>7} {'PV':>4} {'AV':>4} {'Black':>6} {'Status':<6} {'SHA256'}")
    print("-" * 145)
    for filename, fn in specs:
        cv = fn()
        out_path = OUT_DIR / filename
        cv.im.save(out_path, format="PNG")
        rep = verify_sprite(out_path, allowed_rgb, forbid_pure_black=True)
        status = "PASS" if rep.ok else f"FAIL ({'; '.join(rep.errors)})"
        print(
            f"{filename:<34} {f'{rep.width}x{rep.height}':<8} "
            f"{rep.opaque_pixels:>7} {rep.unique_colors:>7} "
            f"{rep.palette_violations:>4} {rep.alpha_violations:>4} "
            f"{rep.pure_black_pixels:>6} {status:<6} {rep.pixel_sha256}"
        )
        if not rep.ok:
            failed = True

    if failed:
        sys.exit(1)


if __name__ == "__main__":
    main()
