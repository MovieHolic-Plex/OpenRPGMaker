#!/usr/bin/env python3
"""Bespoke object-gen-v2 pixel art generator for micro-batch snow_north-b07 (finale of snow_north).

Items (all 2x2 = 32x32 RGBA, locked palette snow-north.json, binary alpha, zero #000000):
  1. sn-weapon-rack : 벽 무기 걸이(둥근 방패 + 엇건 도끼 둘)
  2. sn-well        : 우물(돌 둘레·눈 지붕·두레박)
  3. sn-woodpile    : 장작더미(처마 지붕 밑, 단면 나이테)
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/snow-north.json"
OUT_DIR = Path(__file__).resolve().parent / "snow_north-b07_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hv = h.lstrip("#")
            r, g, b = int(hv[0:2], 16), int(hv[2:4], 16), int(hv[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def put(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.put(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.put(x, y, c)

    def fill_span(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.put(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        self.img.save(path, "PNG")


# ---------------------------------------------------------------------------
# 1. sn-weapon-rack (32x32): 벽 무기 걸이(둥근 방패 + 엇건 도끼 둘)
# ---------------------------------------------------------------------------
def build_weapon_rack(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    dw = P["darkwood"]
    cha = P["cha"]
    wood = P["wood"]
    steel = P["steel"]
    orange = P["orange"]
    red = P["red"]
    blue = P["blue"]
    cream = P["cream"]
    white = P["white"]

    # Grounded contact shadow beneath the carved bracket feet & lower ledge
    c.hline(6, 27, 29, kuro[1])
    c.hline(5, 9, 30, kuro[0])
    c.hline(23, 27, 30, kuro[0])
    c.hline(9, 23, 29, kuro[0])

    # --- Top Carved Nordic Mantle Shelf (true 3/4 top plane y=1..7) ---
    # Raised carved Nordic post-cap finials on left & right
    for fx0, fx1, bcol in ((5, 7, orange[5]), (24, 26, orange[4])):
        c.hline(fx0, fx1, 1, dw[0])
        c.put(fx0, 2, dw[0])
        c.put(fx0 + 1, 2, bcol)
        c.put(fx1, 2, dw[0])

    # Stepped carved dragon-prow ends at y=3..6 (jutting out to x=2 and x=29 at top!)
    c.hline(4, 27, 2, dw[0])
    c.put(2, 3, dw[0])
    c.put(3, 3, cha[7])
    c.put(28, 3, cha[5])
    c.put(29, 3, dw[0])
    c.put(2, 4, dw[0])
    c.put(3, 4, cha[5])
    c.put(28, 4, cha[4])
    c.put(29, 4, dw[0])
    c.put(3, 5, dw[0])
    c.put(28, 5, dw[0])

    # 4px deep 3/4 top plank surface (y=3..6) with upper-left warm pine lighting & plank grain
    for y, col in ((3, cha[6]), (4, cha[5]), (5, cha[5]), (6, cha[4])):
        c.hline(4, 27, y, col)
    c.hline(4, 14, 3, cha[7])
    c.hline(8, 17, 4, cha[6])
    c.hline(5, 26, 5, cha[4])
    c.hline(6, 12, 5, cha[5])
    c.put(11, 4, cha[4])
    c.put(21, 4, cha[3])
    c.put(3, 6, dw[0])
    c.put(28, 6, dw[0])

    # Front carved mantle fascia lip (y=7) with brass Nordic diamond bosses
    c.put(3, 7, dw[0])
    c.hline(4, 16, 7, cha[6])
    c.hline(17, 27, 7, cha[5])
    c.put(28, 7, dw[0])
    for sx, scol in ((7, orange[5]), (11, cha[3]), (15, orange[5]), (16, orange[4]), (20, cha[3]), (24, orange[4])):
        c.put(sx, 7, scol)

    # Crisp overhang shadow under top mantle (y=8)
    c.hline(4, 27, 8, dw[0])

    # --- Stout Vertical Uprights & Recessed Smoked-Spruce Backboard (x=6..25, y=9..23) ---
    for y in range(9, 24):
        c.put(6, y, dw[0])
        c.put(7, y, cha[5] if y < 17 else cha[4])
        c.put(8, y, cha[3])
        c.put(23, y, cha[4])
        c.put(24, y, cha[2])
        c.put(25, y, dw[0])

        plank_tone = dw[2] if (y not in (13, 18)) else dw[1]
        if y in (10, 15, 20):
            plank_tone = wood[2]
        c.hline(9, 22, y, plank_tone)
        c.put(9, y, dw[0])

    # Forged iron strap brackets on posts (y=11, y=21)
    for by in (11, 21):
        c.put(6, by, kuro[0])
        c.put(7, by, steel[5])
        c.put(8, by, steel[3])
        c.put(23, by, steel[4])
        c.put(24, by, steel[2])
        c.put(25, by, kuro[0])

    # --- Lower Notched Weapon-Rest Ledge & Bracket Feet (y=24..29) ---
    c.hline(4, 27, 23, dw[0])
    for y, col in ((24, cha[5]), (25, cha[6]), (26, cha[4])):
        c.put(3, y, dw[0])
        c.hline(4, 27, y, col)
        c.put(28, y, dw[0])
    c.hline(4, 12, 24, cha[6])
    c.hline(11, 20, 24, cha[3])  # shadow directly under shield
    c.put(3, 27, dw[0])
    c.hline(4, 14, 27, cha[4])
    c.hline(15, 27, 27, cha[3])
    c.put(15, 27, orange[5])
    c.put(16, 27, orange[3])
    c.put(28, 27, dw[0])
    c.hline(4, 27, 28, dw[0])
    # Carved bracket feet on left (x=5..8) and right (x=23..26)
    c.hline(5, 8, 28, cha[3])
    c.put(8, 28, cha[2])
    c.hline(5, 8, 29, dw[0])
    c.hline(23, 26, 28, cha[2])
    c.hline(23, 26, 29, dw[0])

    # --- Two Crossed Viking Bearded Battle-Axes (엇건 도끼 둘) ---
    # Diagonal ashwood hafts crossing behind the shield
    for step in range(19):
        xa = 6 + step
        ya = 9 + int(round(step * 17 / 18))
        c.put(xa, ya - 1, dw[0])
        c.put(xa, ya, cha[6] if step < 8 else cha[5])
        c.put(xa, ya + 1, cha[3])

        xb = 25 - step
        yb = 9 + int(round(step * 17 / 18))
        c.put(xb, yb - 1, dw[0])
        c.put(xb, yb, cha[7] if step > 10 else cha[5])
        c.put(xb, yb + 1, cha[3])

    # Forged iron pommel caps resting over the lower shelf notches
    for px0, py0 in ((6, 26), (24, 26)):
        c.fill_span(px0, py0, px0 + 1, py0 + 1, steel[4])
        c.put(px0, py0, steel[6])
        c.put(px0 + 1, py0 + 1, steel[2])
        c.put(px0 - 1, py0, kuro[0])
        c.put(px0 + 2, py0 + 1, kuro[0])

    # Left Bearded Viking Axe Head (bold crescent + hooked lower beard with negative space gap at x=5!)
    left_axe = [
        (2, 6, kuro[0]), (3, 6, kuro[0]), (4, 6, kuro[0]),
        (1, 7, kuro[0]), (2, 7, white[6]), (3, 7, steel[6]), (4, 7, steel[4]), (5, 7, cha[6]), (6, 7, kuro[0]),
        (0, 8, kuro[0]), (1, 8, white[6]), (2, 8, steel[6]), (3, 8, steel[5]), (4, 8, steel[4]), (5, 8, orange[5]), (6, 8, kuro[0]),
        (0, 9, kuro[0]), (1, 9, steel[6]), (2, 9, steel[5]), (3, 9, steel[4]), (4, 9, steel[3]), (5, 9, steel[4]), (6, 9, orange[4]),
        (0, 10, kuro[0]), (1, 10, steel[6]), (2, 10, steel[5]), (3, 10, steel[3]), (4, 10, steel[2]), (5, 10, kuro[0]),
        (0, 11, kuro[0]), (1, 11, steel[5]), (2, 11, steel[4]), (3, 11, steel[3]), (4, 11, kuro[0]),
        (1, 12, kuro[0]), (2, 12, steel[5]), (3, 12, steel[4]), (4, 12, kuro[0]),
        (1, 13, kuro[0]), (2, 13, steel[5]), (3, 13, steel[3]), (4, 13, kuro[0]),
        (2, 14, kuro[0]), (3, 14, steel[4]), (4, 14, kuro[0]),
        (3, 15, kuro[0]),
    ]
    for ax, ay, col in left_axe:
        c.put(ax, ay, col)

    # Right Bearded Viking Axe Head (mirrored crescent + hooked beard with negative space gap at x=26!)
    right_axe = [
        (27, 6, kuro[0]), (28, 6, kuro[0]), (29, 6, kuro[0]),
        (25, 7, kuro[0]), (26, 7, cha[5]), (27, 7, steel[4]), (28, 7, steel[5]), (29, 7, steel[6]), (30, 7, kuro[0]),
        (25, 8, kuro[0]), (26, 8, orange[4]), (27, 8, steel[3]), (28, 8, steel[5]), (29, 8, steel[6]), (30, 8, white[5]), (31, 8, kuro[0]),
        (25, 9, orange[3]), (26, 9, steel[3]), (27, 9, steel[3]), (28, 9, steel[4]), (29, 9, steel[5]), (30, 9, steel[6]), (31, 9, kuro[0]),
        (26, 10, kuro[0]), (27, 10, steel[2]), (28, 10, steel[3]), (29, 10, steel[4]), (30, 10, steel[5]), (31, 10, kuro[0]),
        (27, 11, kuro[0]), (28, 11, steel[2]), (29, 11, steel[4]), (30, 11, steel[5]), (31, 11, kuro[0]),
        (27, 12, kuro[0]), (28, 12, steel[3]), (29, 12, steel[4]), (30, 12, kuro[0]),
        (27, 13, kuro[0]), (28, 13, steel[2]), (29, 13, steel[4]), (30, 13, kuro[0]),
        (27, 14, kuro[0]), (28, 14, steel[3]), (29, 14, kuro[0]),
        (28, 15, kuro[0]),
    ]
    for ax, ay, col in right_axe:
        c.put(ax, ay, col)

    # --- Hand-Tuned Pixel-Perfect 16x15 Round Viking Shield (x=8..23, y=9..23) ---
    # Exact pixel-art circle half-widths around cx=15.5 (even widths: 6, 10, 12, 14, 14, 16x5, 14, 14, 12, 10, 6)
    row_widths = [6, 10, 12, 14, 14, 16, 16, 16, 16, 16, 14, 14, 12, 10, 6]
    y_top = 9

    # Cast drop shadow 1px right, 1px down onto rack & hafts
    for i, rw in enumerate(row_widths):
        sy = y_top + i + 1
        sx0 = 16 - rw // 2 + 1
        sx1 = 15 + rw // 2 + 1
        c.hline(sx0, sx1, sy, dw[0])

    # Paint crisp round shield perimeter, forged iron rim, & quartered Norse clan planks
    inner_widths = [0, 4, 8, 10, 10, 12, 12, 12, 12, 12, 10, 10, 8, 4, 0]
    for i, rw in enumerate(row_widths):
        y = y_top + i
        x0 = 16 - rw // 2
        x1 = 15 + rw // 2
        iw = inner_widths[i]
        ix0 = 16 - iw // 2
        ix1 = 15 + iw // 2

        for x in range(x0, x1 + 1):
            light = (15.5 - x) + (16.0 - y)
            # Outer 1px dark contour
            if i in (0, len(row_widths) - 1) or x in (x0, x1):
                c.put(x, y, kuro[0])
                continue
            # Forged steel shield rim band
            if iw == 0 or x < ix0 or x > ix1:
                if light > 3.0:
                    c.put(x, y, steel[6])
                elif light > -1.0:
                    c.put(x, y, steel[4])
                elif light > -5.0:
                    c.put(x, y, steel[3])
                else:
                    c.put(x, y, steel[1])
                continue

            # Painted wooden shield face inside steel rim
            # Norse ivory crossbars (x in 15..16 or y in 16..16)
            if x in (15, 16) or y == 16:
                c.put(x, y, cream[6] if light > 1.5 else (cream[4] if light > -2.0 else cream[3]))
            else:
                is_crimson = (x < 15 and y < 16) or (x > 16 and y > 16)
                seam = x in (12, 19)
                if is_crimson:
                    idx = 4 if light > 2.0 else (3 if light > -2.5 else 2)
                    if seam:
                        idx = max(1, idx - 1)
                    c.put(x, y, red[idx])
                else:
                    idx = 5 if light > 2.0 else (4 if light > -2.5 else 3)
                    if seam:
                        idx = max(2, idx - 1)
                    c.put(x, y, blue[idx])

    # 8 Crisp steel rivets on the rim
    for rx, ry, rcol in (
        (14, 10, white[6]), (11, 11, white[5]), (9, 15, steel[6]), (11, 21, steel[5]),
        (17, 22, steel[4]), (20, 21, steel[4]), (22, 17, steel[5]), (20, 11, steel[6]),
    ):
        c.put(rx, ry, rcol)

    # Central Domed Iron & Bronze Shield Boss (Umbo: x=13..18, y=14..19)
    # Bronze flange ring (6x5 oval/octagon) + raised steel hemisphere
    flange = [
        (14, 13, orange[5]), (15, 13, orange[5]), (16, 13, orange[4]), (17, 13, orange[4]),
        (13, 14, orange[5]), (18, 14, orange[3]),
        (13, 15, orange[5]), (18, 15, orange[3]),
        (13, 16, orange[4]), (18, 16, orange[2]),
        (13, 17, orange[3]), (18, 17, dw[0]),
        (14, 18, orange[3]), (15, 18, orange[2]), (16, 18, dw[0]), (17, 18, dw[0]),
    ]
    for bx, by, bcol in flange:
        c.put(bx, by, bcol)
    # 4x4 steel dome center (x=14..17, y=14..17)
    dome = [
        (14, 14, white[6]), (15, 14, steel[6]), (16, 14, steel[5]), (17, 14, steel[3]),
        (14, 15, steel[6]), (15, 15, steel[5]), (16, 15, steel[4]), (17, 15, steel[2]),
        (14, 16, steel[5]), (15, 16, steel[4]), (16, 16, steel[3]), (17, 16, steel[1]),
        (14, 17, steel[3]), (15, 17, steel[2]), (16, 17, steel[1]), (17, 17, kuro[0]),
    ]
    for dx, dy, dcol in dome:
        c.put(dx, dy, dcol)

    return c


# ---------------------------------------------------------------------------
# 2. sn-well (32x32): 우물(돌 둘레·눈 지붕·두레박)
# ---------------------------------------------------------------------------
def build_well(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    ink = P["ink"]
    dw = P["darkwood"]
    cha = P["cha"]
    stone = P["stone"]
    pave = P["pavement"]
    rt = P["rooftile"]
    steel = P["steel"]
    orange = P["orange"]
    glass = P["glass"]
    white = P["white"]
    cw = P["coolwhite"]
    yellow = P["yellow"]

    # --- Grounded curved winter contact shadow at base (y=28..30) ---
    for x in range(6, 28):
        dx = (x - 16.5) / 11.0
        if abs(dx) <= 1.0:
            sy = int(round(28.2 + 1.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))
            c.put(x, min(30, sy), kuro[0])
            if sy - 1 >= 27:
                c.put(x, min(30, sy - 1), kuro[1])

    # --- 3/4 Elliptical Fjord-Granite Masonry Well Base (돌 둘레, y=15..29) ---
    cx, cy_top = 15.5, 19.4
    rx_out, ry_out = 10.6, 4.3
    rx_in, ry_in = 7.3, 2.5

    # Step A: Front curved granite cylinder wall (y=19..29)
    for x in range(5, 27):
        nx = (x - cx) / rx_out
        if abs(nx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_base = int(round(25.2 + 3.8 * arc))
        for y in range(int(cy_top), y_base + 1):
            if abs(nx) > 0.90 or y == y_base:
                c.put(x, y, kuro[0])
                continue
            if nx < -0.35:
                base_idx = 4
            elif nx < 0.25:
                base_idx = 3
            elif nx < 0.65:
                base_idx = 2
            else:
                base_idx = 1

            course = (y - 21) // 3
            mortar_h = ((y - 21) % 3 == 0) and (y >= 23)
            offset = 3 if (course % 2 == 1) else 0
            mortar_v = ((x + offset) % 5 == 0)
            if mortar_h or mortar_v:
                col = stone[max(0, base_idx - 2)]
            elif ((y - 21) % 3 == 1) and nx < 0.35:
                col = stone[min(6, base_idx + 1)]
            else:
                col = stone[base_idx] if ((x + course) % 2 == 0) else pave[base_idx + 1]
            c.put(x, y, col)

    # Step B: Full 3/4 Elliptical Stone Parapet Coping + Deep Dark Icy Water Shaft
    for y in range(15, 25):
        for x in range(4, 28):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_top) / ry_out
            d_out = math.hypot(dx_o, dy_o)
            if d_out > 1.05:
                continue

            dx_i = (x - cx) / rx_in
            dy_i = (y - (cy_top + 0.1)) / ry_in
            d_in = math.hypot(dx_i, dy_i)

            if d_in < 0.98:
                # Unmistakable deep fjord water inside well shaft
                if y <= 17:
                    c.put(x, y, glass[1] if x < 16 else glass[0])
                elif y == 18:
                    c.put(x, y, glass[4] if x in (10, 11) else (glass[2] if x < 19 else glass[1]))
                else:
                    c.put(x, y, glass[3] if (x in (19, 20) and y == 19) else (glass[1] if x < 17 else ink[0]))
            elif d_in < 1.10:
                c.put(x, y, kuro[0] if y < 19 else stone[5])
            elif d_out > 0.96:
                c.put(x, y, kuro[0] if y <= 20 else stone[1])
            else:
                angle = math.atan2(y - cy_top, x - cx)
                joint = any(abs(angle - a) < 0.11 for a in (-2.4, -1.5, -0.6, 0.4, 1.25, 2.15, 2.9))
                if joint:
                    c.put(x, y, stone[2])
                elif y < cy_top:
                    c.put(x, y, stone[3] if x < 15 else stone[2])
                else:
                    c.put(x, y, stone[6] if x < 14 else (stone[5] if x < 20 else stone[4]))

    # Pillowy snow cushions resting on front-left & front-right well coping + base snow drifts
    rim_snow = [
        (6, 20, white[6]), (7, 20, white[6]), (8, 20, white[5]),
        (6, 21, white[5]), (7, 21, white[6]), (8, 21, white[5]), (9, 21, cw[4]), (10, 21, cw[3]),
        (7, 22, cw[3]), (8, 22, cw[4]), (9, 22, cw[2]),
        (22, 20, white[5]), (23, 20, white[6]), (24, 20, white[5]),
        (21, 21, cw[4]), (22, 21, white[5]), (23, 21, cw[4]), (24, 21, cw[3]),
    ]
    for sx, sy, scol in rim_snow:
        c.put(sx, sy, scol)

    base_snow = [
        (4, 26, cw[2]), (5, 26, white[6]), (6, 26, white[5]),
        (4, 27, kuro[0]), (5, 27, white[5]), (6, 27, cw[4]), (7, 27, white[6]), (8, 27, cw[3]),
        (5, 28, kuro[0]), (6, 28, cw[2]), (7, 28, cw[3]), (8, 28, cw[2]), (9, 28, cw[1]),
        (24, 26, white[5]), (25, 26, cw[4]),
        (23, 27, white[5]), (24, 27, cw[3]), (25, 27, cw[2]), (26, 27, kuro[0]),
        (22, 28, cw[2]), (23, 28, cw[1]), (24, 28, kuro[0]),
    ]
    for sx, sy, scol in base_snow:
        c.put(sx, sy, scol)

    # --- Sturdy Spruce Canopy Posts, Iron Crank, Windlass & Hanging Bucket (두레박) ---
    for y in range(10, 20):
        sh = 1 if y <= 11 else 0
        c.put(6, y, dw[0])
        c.put(7, y, cha[5 - sh])
        c.put(8, y, cha[3 - sh])
        c.put(9, y, dw[0] if y < 18 else stone[2])

        c.put(22, y, dw[0] if y < 18 else stone[2])
        c.put(23, y, cha[4 - sh])
        c.put(24, y, cha[2 - sh])
        c.put(25, y, dw[0])

    # Horizontal windlass axle (x=9..22, y=12..13) + coiled hemp rope
    c.hline(9, 22, 11, dw[0])
    c.hline(9, 22, 12, cha[5])
    c.hline(9, 22, 13, cha[2])
    c.hline(9, 12, 14, dw[0])
    c.hline(19, 22, 14, dw[0])
    for rx in range(13, 19):
        c.put(rx, 12, yellow[5] if rx % 2 == 0 else yellow[3])
        c.put(rx, 13, yellow[2])
        c.put(rx, 14, dw[0])

    # Forged-iron crank handle protruding on the right (x=26..30, y=11..16)
    crank = [
        (26, 11, kuro[0]), (27, 11, kuro[0]),
        (26, 12, steel[4]), (27, 12, steel[5]), (28, 12, kuro[0]),
        (26, 13, kuro[0]), (27, 13, steel[4]), (28, 13, kuro[0]),
        (26, 14, kuro[0]), (27, 14, steel[3]), (28, 14, kuro[0]),
        (27, 15, steel[4]), (28, 15, cha[6]), (29, 15, cha[5]), (30, 15, dw[0]),
        (27, 16, kuro[0]), (28, 16, dw[0]), (29, 16, dw[0]),
    ]
    for kx, ky, kcol in crank:
        c.put(kx, ky, kcol)

    # Taut rope & Hanging Iron-Banded Wooden Bucket (두레박, x=13..18, y=14..20)
    c.put(15, 14, yellow[4])
    c.put(16, 14, yellow[2])
    c.put(15, 15, yellow[4])
    c.put(14, 15, steel[5])
    c.put(17, 15, steel[3])
    # Bucket elliptical open mouth showing fresh icy water glint
    c.put(13, 16, dw[0])
    c.put(14, 16, cha[6])
    c.put(15, 16, white[6])
    c.put(16, 16, glass[5])
    c.put(17, 16, cha[4])
    c.put(18, 16, dw[0])
    for x, col in ((13, dw[0]), (14, cha[6]), (15, cha[5]), (16, cha[4]), (17, cha[3]), (18, dw[0])):
        c.put(x, 17, col)
        c.put(x, 19, col)
    for x, col in ((13, kuro[0]), (14, steel[5]), (15, steel[4]), (16, steel[3]), (17, steel[2]), (18, kuro[0])):
        c.put(x, 18, col)
    c.hline(14, 17, 20, dw[0])

    # --- Sculpted Nordic Timber & Snow Canopy Roof (눈 지붕, y=1..11) ---
    # Carved spruce ridge pole + brass/wood finials peeking at top ends (x=2..29, y=1..3)
    c.hline(6, 25, 1, cw[1])
    c.hline(19, 25, 1, dw[0])
    # Left & right carved Nordic ridge-beam horns at y=2..3
    for rx, ry, rcol in (
        (2, 1, dw[0]), (3, 1, dw[0]), (2, 2, cha[6]), (3, 2, orange[5]), (4, 2, cha[5]), (2, 3, dw[0]), (3, 3, dw[0]),
        (28, 1, dw[0]), (29, 1, dw[0]), (27, 2, cha[4]), (28, 2, orange[4]), (29, 2, cha[3]), (28, 3, dw[0]), (29, 3, dw[0]),
    ):
        c.put(rx, ry, rcol)

    # Organic pitched canopy spans (y=2..9) with curved snow blanket & clustered slate shingles (zero 1px checkerboard!)
    roof_spans = {
        2: (4, 27),
        3: (4, 27),
        4: (3, 28),
        5: (3, 28),
        6: (2, 29),
        7: (2, 29),
        8: (2, 29),
        9: (3, 28),
    }
    # Diagonal curved snow boundary so snow drapes organically from upper-right ridge down toward lower-right eave
    snow_right_limit = {2: 24, 3: 25, 4: 24, 5: 23, 6: 21, 7: 19, 8: 17}

    for y, (x0, x1) in roof_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c.put(x, y, cw[1] if (x == x0 and y <= 7) else dw[0])
                continue
            if y == 9:
                c.put(x, y, cha[5] if x < 14 else (cha[4] if x < 22 else cha[3]))
                continue

            slim = snow_right_limit[y]
            if x > slim:
                # Clustered dark blue-slate timber shingles (3px wide plank shingle courses, no 1px dither!)
                shingle_joint = ((x + (y // 2) * 2) % 3 == 0)
                if y == 6:
                    c.put(x, y, rt[2])
                elif shingle_joint:
                    c.put(x, y, rt[2])
                else:
                    c.put(x, y, rt[4] if y < 8 else rt[3])
                continue
            if x == slim:
                # Soft shaded snow-drift edge overlapping the slate shingles
                c.put(x, y, cw[2])
                continue

            # Lush pillowy snow mounds on the 3/4 pitched roof slope
            if y <= 3 and x < 19:
                c.put(x, y, white[6])
            elif y <= 5 and x < 16:
                c.put(x, y, white[6])
            elif y <= 6:
                c.put(x, y, white[5] if x < 14 else cw[4])
            elif y == 7:
                c.put(x, y, white[5] if x in (5, 6, 7, 11, 12) else cw[4])
            else:
                c.put(x, y, cw[3] if x < 13 else cw[2])

    # Scalloped snow overhang tongues dipping onto front eave fascia (y=9) + icicles (y=9..12)
    for sx, scol in ((5, cw[3]), (6, white[5]), (7, white[5]), (8, cw[3]), (12, cw[3]), (13, white[5]), (14, cw[3])):
        c.put(sx, 9, scol)
    c.hline(3, 28, 10, dw[0])

    for ix, ilen in ((6, 3), (13, 2), (22, 2)):
        c.put(ix, 9, white[6])
        c.put(ix, 10, glass[6])
        c.put(ix, 11, glass[5])
        if ilen == 3:
            c.put(ix, 12, glass[4])

    return c


# ---------------------------------------------------------------------------
# 3. sn-woodpile (32x32): 장작더미(처마 지붕 밑, 단면 나이테)
# ---------------------------------------------------------------------------
def _draw_ringed_log(
    c: Canvas,
    x0: int,
    y0: int,
    w: int,
    h: int,
    bark_top: tuple[int, int, int, int],
    bark_dark: tuple[int, int, int, int],
    sap_hi: tuple[int, int, int, int],
    ring_mid: tuple[int, int, int, int],
    ring_lo: tuple[int, int, int, int],
    pith: tuple[int, int, int, int],
    protrude_top: bool = True,
    d_split: bool = False,
) -> None:
    """Draw a tightly-nested round or D-split cordwood log with rounded inner sapwood & growth rings."""
    if protrude_top:
        for dx in range(1, w - 1):
            c.put(x0 + dx, y0 - 1, bark_top)

    cx = (w - 1) / 2.0
    cy = (h - 1) / 2.0
    for dy in range(h):
        for dx in range(w):
            is_top_corner = (dy == 0) and (dx in (0, w - 1))
            is_bot_corner = (dy == h - 1) and (dx in (0, w - 1)) and not d_split
            if is_top_corner or is_bot_corner:
                continue
            if dx == 0 or dx == w - 1 or dy == 0 or dy == h - 1:
                c.put(x0 + dx, y0 + dy, bark_top if (dy == 0 and dx < w - 1) else bark_dark)
                continue

            # Round off the inner corners so the cut wood face reads as a true circle/oval (◎), never a square (▣)!
            is_inner_corner = (dx in (1, w - 2)) and (dy in (1, h - 2))
            dist = math.hypot(dx - cx, dy - cy)
            if dist <= 0.65:
                c.put(x0 + dx, y0 + dy, pith)
            elif is_inner_corner and (dx == w - 2 and dy == h - 2):
                c.put(x0 + dx, y0 + dy, ring_lo)
            elif is_inner_corner and (dx == w - 2 or dy == h - 2) and not (d_split and dy == h - 2):
                c.put(x0 + dx, y0 + dy, ring_mid)
            elif (dx + dy) <= (cx + cy + 0.1):
                c.put(x0 + dx, y0 + dy, sap_hi)
            elif (dx + dy) <= (cx + cy + 1.2):
                c.put(x0 + dx, y0 + dy, ring_mid)
            else:
                c.put(x0 + dx, y0 + dy, ring_lo)


def build_woodpile(P: dict[str, list[tuple[int, int, int, int]]]) -> Canvas:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    dw = P["darkwood"]
    cha = P["cha"]
    cedar = P["cedar"]
    aka = P["aka"]
    yellow = P["yellow"]
    glass = P["glass"]
    white = P["white"]
    cw = P["coolwhite"]

    # Asymmetric grounded winter contact shadow (wider on right under spilled logs!)
    c.hline(3, 29, 29, kuro[1])
    c.hline(4, 29, 30, kuro[0])

    # --- Open-Front Rustic Spruce Lean-To Frame (narrower than roof eaves: x=4..25, y=10..28) ---
    c.fill_span(4, 10, 25, 27, dw[0])
    c.hline(4, 25, 27, cha[4])
    c.hline(16, 25, 27, cha[3])
    c.hline(4, 25, 28, dw[0])

    # Left & Right rough-hewn spruce rack posts (x=3..4 and x=25..26, y=10..28)
    for y in range(10, 29):
        sh = 1 if y <= 12 else 0
        c.put(3, y, dw[0])
        c.put(4, y, cha[5 - sh] if (y % 5 != 0) else cha[3 - sh])
        c.put(25, y, cha[3 - sh] if (y % 5 != 0) else cha[2 - sh])
        c.put(26, y, dw[0])

    # --- Tightly-Packed Shared-Border Honeycomb Cordwood Stack (single 1px bark seams, zero grid voids!) ---
    # Row 4 (bottom tier on sill, y=22..26, 4px horizontal pitch so neighbors share 1px bark seam!)
    tier_bot = [
        (5, 22, 5, 5, cha[2], dw[1], yellow[5], cha[6], cha[4], aka[3], False, True),
        (9, 22, 6, 5, cha[3], dw[1], cha[7], cha[6], cha[4], cha[2], True, False),
        (14, 22, 6, 5, cw[2], dw[1], yellow[5], yellow[4], cha[5], aka[4], False, True),
        (19, 22, 6, 5, cha[2], dw[0], cha[7], cha[5], cha[4], cha[2], True, False),
    ]
    # Row 3 (staggered into valleys at y=18..22)
    tier_mid_lo = [
        (5, 18, 6, 5, cha[3], dw[1], cha[7], cha[6], cha[4], aka[3], True, False),
        (10, 18, 5, 5, cw[3], dw[1], yellow[5], cha[6], cha[4], cha[3], True, False),
        (14, 18, 6, 5, cha[3], dw[1], yellow[5], yellow[4], cha[5], aka[4], True, True),
        (19, 18, 6, 5, cha[2], dw[0], cha[7], cha[5], cha[3], cha[2], False, False),
    ]
    # Row 2 (staggered into valleys at y=14..18)
    tier_mid_hi = [
        (5, 14, 5, 5, cha[3], dw[1], yellow[5], cha[6], cha[4], cha[3], True, True),
        (9, 14, 6, 5, cha[2], dw[1], cha[7], cha[5], cha[4], aka[3], True, False),
        (14, 14, 5, 5, cw[2], dw[1], yellow[5], cha[6], cha[4], cha[3], True, False),
        (18, 14, 7, 5, cha[2], dw[0], yellow[4], cha[5], cha[4], aka[3], True, True),
    ]
    # Row 1 (top logs tucked into deep eave shadow at y=11..14)
    tier_top = [
        (6, 11, 5, 4, dw[1], dw[0], cha[6], cha[4], cha[3], cha[2], False, False),
        (11, 11, 5, 4, dw[1], dw[0], yellow[4], cha[5], cha[3], aka[2], False, False),
        (16, 11, 5, 4, dw[1], dw[0], cha[6], cha[4], cha[3], cha[2], False, True),
        (20, 11, 5, 4, dw[1], dw[0], cha[5], cha[4], cha[2], dw[2], False, False),
    ]

    for tier in (tier_bot, tier_mid_lo, tier_mid_hi, tier_top):
        for spec in tier:
            _draw_ringed_log(c, *spec)

    # Extra curved growth-ring arcs inside the wider 6x5 / 7x5 logs
    for rx, ry, rcol in ((11, 24, cha[4]), (16, 20, aka[3]), (11, 16, cha[4]), (21, 16, cha[3])):
        c.put(rx, ry, rcol)

    # --- Asymmetric Wind-Sculpted Snow & Split-Plank Lean-To Eave Roof (처마 지붕, x=1..28, y=1..11) ---
    roof_rows = {
        1: (4, 17),
        2: (2, 24),
        3: (1, 27),
        4: (1, 28),
        5: (1, 28),
        6: (1, 28),
        7: (1, 28),
        8: (1, 28),
        9: (2, 28),
    }
    snow_edge_x = {1: 17, 2: 22, 3: 22, 4: 21, 5: 20, 6: 19, 7: 18, 8: 16}

    for y, (x0, x1) in roof_rows.items():
        for x in range(x0, x1 + 1):
            if y == 1 or (y == 2 and x >= 18) or (y == 3 and x >= 25):
                c.put(x, y, cw[1] if x < 21 else dw[0])
                continue
            if x == x0 or x == x1:
                c.put(x, y, cw[1] if (x == x0 and y <= 7) else dw[0])
                continue
            if y == 9:
                is_rafter = x in (5, 6, 12, 13, 19, 20, 25, 26)
                c.put(x, y, cha[6] if (is_rafter and x < 16) else (cha[5] if is_rafter else cha[3]))
                continue

            se = snow_edge_x[y]
            if x > se:
                if x in (22, 25):
                    c.put(x, y, dw[1])
                else:
                    c.put(x, y, cha[5] if y <= 5 else (cha[4] if y <= 7 else cedar[2]))
                continue
            if x == se:
                c.put(x, y, cw[2])
                continue

            if y <= 3 and x < 16:
                c.put(x, y, white[6])
            elif y <= 5 and x < 14:
                c.put(x, y, white[6])
            elif y <= 6:
                c.put(x, y, white[5] if x < 12 else cw[4])
            elif y == 7:
                c.put(x, y, white[5] if x in (3, 4, 5, 9, 10) else cw[4])
            else:
                c.put(x, y, cw[3] if x < 11 else cw[2])

    for sx, scol in ((3, cw[3]), (4, white[5]), (5, white[6]), (6, cw[3]), (10, cw[3]), (11, white[5])):
        c.put(sx, 9, scol)
    c.hline(2, 27, 10, dw[0])
    c.hline(5, 24, 11, dw[0])
    c.put(5, 10, glass[6])
    c.put(5, 11, glass[5])
    c.put(5, 12, glass[4])
    c.put(15, 9, white[6])
    c.put(15, 10, glass[6])
    c.put(15, 11, glass[4])

    # --- Spilled 3/4 Birch & Pine Logs on Right + Drifted Snowbank on Left ---
    left_snow = [
        (2, 25, cw[2]), (3, 25, white[6]),
        (1, 26, cw[2]), (2, 26, white[6]), (3, 26, white[5]), (4, 26, white[5]),
        (0, 27, kuro[0]), (1, 27, white[5]), (2, 27, white[6]), (3, 27, cw[4]), (4, 27, cw[3]), (5, 27, white[5]),
        (1, 28, kuro[0]), (2, 28, cw[3]), (3, 28, cw[2]), (4, 28, cw[2]), (5, 28, cw[2]), (6, 28, cw[1]),
    ]
    for sx, sy, scol in left_snow:
        c.put(sx, sy, scol)

    # Upper spilled birch log resting diagonally outside right post (3/4 white birch bark cylinder + ringed face)
    c.hline(23, 28, 20, dw[0])
    c.hline(23, 27, 21, white[5])
    c.hline(23, 27, 22, cw[3])
    c.hline(23, 27, 23, cw[1])
    c.put(22, 21, dw[0])
    c.put(22, 22, dw[0])
    _draw_ringed_log(c, 26, 20, 5, 5, dw[0], dw[0], yellow[5], cha[6], cha[4], aka[3], False, False)

    # Lower foreground 3/4 split pine log lying in front-right (x=18..28, y=24..29)
    c.hline(18, 24, 24, dw[0])
    c.hline(18, 23, 25, cha[6])
    c.hline(18, 23, 26, cha[4])
    c.hline(18, 23, 27, cha[2])
    c.hline(18, 24, 28, dw[0])
    c.put(17, 25, dw[0])
    c.put(17, 26, dw[0])
    c.put(17, 27, dw[0])
    c.put(19, 24, white[5])
    c.put(20, 24, white[6])
    c.put(21, 24, cw[3])
    _draw_ringed_log(c, 23, 24, 5, 5, dw[0], dw[0], yellow[5], cha[6], cha[4], aka[4], False, False)

    # Snow tuft nestled against the spilled logs at (28..30, 26..28)
    c.put(28, 26, white[6])
    c.put(29, 26, cw[3])
    c.put(28, 27, white[5])
    c.put(29, 27, cw[3])
    c.put(30, 27, kuro[0])
    c.put(28, 28, cw[2])
    c.put(29, 28, kuro[0])

    return c


def main() -> None:
    ramps = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    builders = {
        "sn-weapon-rack": build_weapon_rack,
        "sn-well": build_well,
        "sn-woodpile": build_woodpile,
    }
    for item_id, fn in builders.items():
        canvas = fn(ramps)
        out_path = OUT_DIR / f"{item_id}.png"
        canvas.save(out_path)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
