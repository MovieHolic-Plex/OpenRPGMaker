#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for J01 (j01_inaka_farm) / Batch j01_b08:
Japanese Rural Farmhouse Sheds, Firewood, Compost, Tarp Sacks, Hoshigaki & Yard Props (10 items).

All opaque pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
BATCH_DIR = Path(__file__).resolve().parent
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    pal: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols = []
        for h in hexes:
            h = h.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((r, g, b, 255))
        pal[name] = cols
    return pal


P = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                if nx * nx + ny * ny <= 1.0:
                    self.set(x, y, c)

    def shadow_bar(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int] | None = None) -> None:
        col = c if c is not None else P["kuro"][1]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                if self.get(x, y)[3] == 0:
                    self.set(x, y, col)


# ---------------------------------------------------------------------------
# 1. jp-j01-firewood-shed-full (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_firewood_shed_full() -> Image.Image:
    c = Canvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    cream = P["cream"]
    steel = P["steel"]
    brick = P["brick"]
    rtile = P["rooftile"]
    red = P["red"]
    kuro = P["kuro"]

    # Ground shadows under rack and chopping stump
    c.shadow_bar(2, 28, 35, 30, kuro[1])
    c.shadow_bar(35, 27, 46, 30, kuro[1])

    # --- Left/Center Firewood Shed (x=2..33, y=2..29) ---
    # Timber base sill & feet
    c.rect(3, 27, 32, 28, wood[2])
    c.hline(4, 31, 27, wood[4])
    for fx in (3, 17, 31):
        c.rect(fx, 28, fx + 1, 29, dwood[1])

    # Deep interior recess behind firewood
    c.rect(4, 10, 31, 26, dwood[0])

    # Helper to draw individual split oak log ends inside a bay
    def fill_log_bay(bx0: int, bx1: int) -> None:
        # Rows of packed split logs (3x3 and 3x2 half-rounds/wedges)
        rows = [
            (24, [3, 3, 3, 3]),
            (21, [2, 3, 3, 2, 2]),
            (18, [3, 3, 3, 3]),
            (15, [2, 3, 2, 3, 2]),
            (12, [3, 3, 3, 3]),
        ]
        for r_idx, (ry, widths) in enumerate(rows):
            cx = bx0
            for i, lw in enumerate(widths):
                if cx >= bx1:
                    break
                x_end = min(bx1, cx + lw - 1)
                seed = (r_idx * 7 + i * 11 + bx0) % 5
                # Bark rim / split shadow
                c.rect(cx, ry, x_end, ry + 2, dwood[1] if seed % 2 == 0 else wood[1])
                # Bright split oak heartwood face
                face_hi = cream[5] if seed in (0, 3) else (cream[4] if seed == 1 else cedar[5])
                face_mid = cedar[4] if seed % 2 == 0 else cream[3]
                if x_end - cx >= 2:
                    c.set(cx + 1, ry + 1, face_hi)
                    c.set(cx, ry + 1, face_mid)
                    c.set(x_end, ry + 1, cedar[3])
                    if seed in (0, 2):
                        c.set(cx + 1, ry, cream[4])
                    else:
                        c.set(cx + 1, ry + 2, cedar[4])
                elif x_end - cx == 1:
                    c.set(cx, ry + 1, face_hi)
                    c.set(cx + 1, ry + 1, face_mid)
                cx = x_end + 1

    fill_log_bay(5, 16)
    fill_log_bay(19, 30)

    # Vertical cedar timber posts (left x=3..4, center x=17..18, right x=31..32)
    for px in (3, 17, 31):
        c.vline(px, 10, 28, wood[4])
        c.vline(px + 1, 10, 28, wood[2])
        c.vline(px - 1 if px == 3 else px + 2 if px == 31 else px, 10, 28,
                dwood[1] if px in (3, 31) else wood[4])
    c.vline(2, 10, 28, dwood[1])
    c.vline(33, 10, 28, dwood[1])
    # Horizontal cross-brace beam under roof
    c.hline(4, 31, 10, dwood[1])
    c.hline(4, 31, 11, dwood[2])

    # --- 3/4 Corrugated Tin Roof (y=2..9, 8px tall orthographic plane with 1px side eaves) ---
    c.rect(1, 2, 34, 9, steel[3])
    # Back ridge outline & side trim
    c.hline(1, 34, 2, steel[1])
    c.vline(1, 2, 9, steel[1])
    c.vline(34, 2, 9, steel[1])
    # Corrugated vertical ribs (3px period across x=2..33)
    for x in range(2, 34):
        phase = (x - 2) % 3
        if phase == 0:
            c.vline(x, 3, 8, steel[5])
            c.set(x, 3, steel[6])
        elif phase == 1:
            c.vline(x, 3, 8, steel[4])
        else:
            c.vline(x, 3, 8, steel[2])

    # Weathered rust patches on tin roof
    rust_spots = [
        (6, 4, brick[3]), (7, 4, rtile[3]), (7, 5, brick[2]),
        (14, 6, brick[3]), (15, 6, rtile[4]), (15, 7, brick[3]), (16, 7, brick[2]),
        (24, 3, brick[2]), (25, 4, rtile[3]), (26, 4, brick[3]),
        (28, 7, brick[3]), (29, 7, rtile[2]),
    ]
    for rx, ry, rc in rust_spots:
        c.set(rx, ry, rc)

    # Crisp corrugated front drip edge at y=9
    for x in range(2, 34):
        phase = (x - 2) % 3
        if x in (15, 16, 28, 29):
            c.set(x, 9, brick[4] if phase == 0 else brick[2])
        else:
            c.set(x, 9, steel[6] if phase == 0 else (steel[4] if phase == 1 else steel[1]))

    # --- Right: Chopping Block Stump + Embedded Red-Handled Axe (x=36..45) ---
    # Stump body (x=36..44, y=18..28)
    c.rect(36, 20, 44, 27, wood[2])
    # Bark vertical texture & shading
    c.vline(36, 20, 28, dwood[1])
    c.vline(37, 21, 28, wood[4])
    c.vline(38, 22, 28, wood[3])
    c.vline(39, 22, 28, wood[3])
    c.vline(40, 22, 28, wood[2])
    c.vline(41, 22, 28, dwood[3])
    c.vline(42, 22, 28, wood[1])
    c.vline(43, 21, 28, dwood[2])
    c.vline(44, 20, 28, dwood[1])
    # Flared root base at y=28..29
    c.set(35, 28, dwood[1])
    c.set(45, 28, dwood[1])
    c.hline(36, 44, 29, dwood[1])
    c.set(38, 28, wood[3])
    c.set(41, 28, dwood[2])

    # 3/4 Elliptical Wood-Ring Top Cap of Stump (y=18..21, 4px tall)
    c.hline(37, 43, 18, wood[2])
    c.hline(36, 44, 19, cream[4])
    c.hline(36, 44, 20, cream[5])
    c.hline(37, 43, 21, cedar[4])
    # Outer bark lip on ellipse left/right/front
    c.set(36, 19, dwood[2])
    c.set(44, 19, dwood[2])
    c.set(36, 20, wood[2])
    c.set(44, 20, dwood[1])
    c.hline(37, 43, 22, wood[1])
    # Growth ring center detail
    c.hline(39, 41, 19, cedar[4])
    c.set(40, 20, cedar[3])
    c.set(38, 20, cream[6])

    # Embedded Steel Axe Head + Red Handle (x=39..45, y=11..19)
    # Split notch & steel bit embedded in stump top
    c.set(39, 19, dwood[0])
    c.rect(39, 16, 42, 18, steel[3])
    c.vline(39, 16, 18, steel[5])  # bright cutting edge biting down
    c.set(39, 15, steel[6])
    c.set(40, 15, steel[4])
    c.set(41, 16, steel[4])
    c.set(42, 17, steel[1])
    # Angled red-painted wooden axe handle rising up-right (x=41..45, y=11..16)
    handle_pts = [
        (41, 15, red[3]), (42, 15, red[2]),
        (42, 14, red[4]), (43, 14, red[2]),
        (43, 13, red[4]), (44, 13, red[2]),
        (44, 12, red[5]), (45, 12, red[3]),
        (45, 11, cedar[5]), (44, 11, red[4]),
    ]
    for hx, hy, hc in handle_pts:
        c.set(hx, hy, hc)

    # Freshly split firewood billet resting on ground (x=33..36, y=28..29)
    c.hline(33, 35, 28, cream[5])
    c.hline(33, 35, 29, wood[2])
    c.set(36, 29, dwood[1])

    return c.img


# ---------------------------------------------------------------------------
# 2. jp-j01-compost-bin-wood (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_compost_bin_wood() -> Image.Image:
    c = Canvas(48, 32)
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    soil = P["soil"]
    straw = P["straw"]
    orange = P["orange"]
    maple = P["maple"]
    yellow = P["yellow"]
    moss = P["moss"]
    steel = P["steel"]
    kuro = P["kuro"]

    # Ground shadow
    c.shadow_bar(2, 28, 45, 30, kuro[1])

    # --- Twin-Bay Cedar-Slat Compost Enclosure (x=2..39, y=5..29) ---
    # Back upper board rim & inner north board depth (y=5..8)
    c.rect(2, 5, 39, 8, wood[1])
    c.hline(4, 19, 5, cedar[4])
    c.hline(22, 37, 5, cedar[4])
    c.hline(4, 19, 6, wood[3])
    c.hline(22, 37, 6, wood[3])
    c.hline(4, 19, 7, dwood[1])
    c.hline(22, 37, 7, dwood[1])

    # Vertical side rim walls in orthographic 3/4 (no trapezoid!)
    c.rect(2, 5, 4, 15, cedar[3])
    c.vline(2, 5, 28, dwood[1])
    c.vline(4, 7, 14, wood[1])

    c.rect(20, 5, 21, 15, cedar[3])
    c.vline(20, 6, 15, cedar[4])
    c.vline(21, 6, 15, wood[2])

    c.rect(37, 5, 39, 15, cedar[3])
    c.vline(37, 7, 14, wood[1])
    c.vline(39, 5, 28, dwood[1])

    # --- Bay 1 (Left, x=5..19, y=8..14): Rich Dark Humus Mound ---
    c.rect(5, 8, 19, 14, soil[1])
    # Mound contour & crumbly dark compost texture
    for y in range(8, 15):
        for x in range(5, 20):
            dx = (x - 12.0) / 7.5
            dy = (y - 11.0) / 3.8
            dist = dx * dx + dy * dy
            v = ((x * 13 + y * 29) % 11)
            if dist < 0.35:
                col = soil[3] if v < 4 else (soil[2] if v < 9 else dwood[4])
            elif dist < 0.78:
                col = soil[2] if v < 3 else (soil[1] if v < 8 else dwood[2])
            else:
                col = dwood[2] if v < 5 else soil[0]
            c.set(x, y, col)
    # Subtle decomposing bits in dark humus
    for hx, hy, hc in [(8, 9, straw[2]), (14, 10, soil[4]), (11, 12, moss[2]), (16, 12, orange[1])]:
        c.set(hx, hy, hc)

    # --- Bay 2 (Right, x=22..36, y=8..14): Autumn Leaves & Straw Compost ---
    c.rect(22, 8, 36, 14, soil[1])
    leaf_palette = [
        orange[4], orange[3], maple[4], maple[3],
        straw[4], straw[3], yellow[4], moss[2], soil[1],
    ]
    for y in range(8, 15):
        for x in range(22, 37):
            dx = (x - 29.0) / 7.5
            dy = (y - 11.0) / 3.8
            dist = dx * dx + dy * dy
            idx = (x * 17 + y * 23 + (x ^ y)) % len(leaf_palette)
            if dist > 0.92:
                c.set(x, y, soil[0] if (x + y) % 2 == 0 else maple[1])
            else:
                c.set(x, y, leaf_palette[idx])
    # Accent bright autumn leaf clusters (2px leaf shapes)
    leaves = [
        (25, 9, orange[5]), (26, 9, orange[4]),
        (30, 8, yellow[4]), (31, 9, orange[4]),
        (28, 11, maple[5]), (29, 11, maple[4]),
        (33, 11, straw[5]), (32, 12, straw[4]),
        (24, 12, orange[4]), (27, 13, yellow[3]),
        (34, 13, maple[4]),
    ]
    for lx, ly, lc in leaves:
        c.set(lx, ly, lc)

    # --- Front Cedar-Slat Wall (y=15..28) ---
    # Dark compost interior visible through slat gaps
    for x in range(4, 38):
        for y in range(16, 28):
            if x < 20:
                c.set(x, y, dwood[1] if (x + y) % 3 else soil[1])
            else:
                c.set(x, y, orange[2] if (x * 5 + y) % 7 == 0 else (straw[2] if (x + y) % 5 == 0 else dwood[1]))

    # Horizontal cedar slats: y=15..16 (top front rail), y=18..19, y=21..22, y=24..25, y=27..28
    slat_rows = [(15, True), (18, False), (21, False), (24, False), (27, False)]
    for sy, is_top in slat_rows:
        for bay_x0, bay_x1 in ((5, 19), (22, 36)):
            for x in range(bay_x0, bay_x1 + 1):
                grain = (x * 7 + sy * 3) % 9
                top_col = cedar[5] if is_top else (cedar[4] if grain != 0 else cedar[3])
                bot_col = cedar[3] if is_top else (cedar[2] if grain != 4 else wood[3])
                c.set(x, sy, top_col)
                c.set(x, sy + 1, bot_col)

    # 3 Sturdy Corner & Center Vertical Posts (front faces + 2x2 top caps!)
    posts = [(2, 4), (20, 21), (37, 39)]
    for px0, px1 in posts:
        # 2px post cap at y=5..6
        c.rect(px0, 5, px1, 6, cedar[5])
        c.set(px0, 5, dwood[1] if px0 == 2 else cedar[5])
        c.set(px1, 5, dwood[1] if px1 == 39 else cedar[4])
        # Post front shaft y=14..29
        c.rect(px0, 14, px1, 28, cedar[3])
        c.hline(px0, px1, 14, cedar[5])
        if px1 - px0 == 2:
            c.vline(px0, 14, 28, dwood[1] if px0 == 2 else wood[3])
            c.vline(px0 + 1, 15, 28, cedar[4])
            c.vline(px1, 14, 28, dwood[1] if px1 == 39 else wood[2])
        else:
            c.vline(px0, 15, 28, cedar[4])
            c.vline(px1, 15, 28, wood[2])
        c.hline(px0, px1, 29, dwood[1])

    # --- Leaning Pitchfork on Right (x=41..45, y=4..29, 1px air gap from post) ---
    # Top D-handle grip (x=41..44, y=4..7)
    c.hline(41, 44, 4, wood[2])
    c.set(42, 4, cedar[5])
    c.set(43, 4, cedar[4])
    c.set(41, 5, wood[2])
    c.set(44, 5, wood[2])
    c.hline(42, 43, 6, cedar[4])
    # Wooden shaft angling gently from (42, 7) down to (43, 21)
    for y in range(7, 22):
        sx = 42 if y < 14 else 43
        c.set(sx, y, cedar[5])
        c.set(sx + 1, y, wood[2])
    # Cleanly spaced 3-tine steel pitchfork head (x=41, 43, 45)
    c.hline(41, 45, 21, steel[5])
    c.hline(41, 45, 22, steel[3])
    for tx in (41, 43, 45):
        c.vline(tx, 23, 28, steel[5] if tx == 41 else steel[4])
        c.set(tx, 29, steel[2])

    return c.img


# ---------------------------------------------------------------------------
# 3. jp-j01-fertilizer-stack-tarp (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_fertilizer_stack_tarp() -> Image.Image:
    c = Canvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    white = P["white"]
    cream = P["cream"]
    green = P["green"]
    red = P["red"]
    blue = P["blue"]
    navy = P["navy"]
    steel = P["steel"]
    asph = P["asphalt"]
    kuro = P["kuro"]
    straw = P["straw"]

    # Ground drop shadow
    c.shadow_bar(2, 28, 45, 30, kuro[1])

    # --- Wooden Farm Pallet (x=3..43, y=26..29) ---
    c.rect(3, 26, 43, 27, cedar[3])
    c.hline(4, 42, 26, cedar[5])
    c.vline(3, 26, 29, dwood[1])
    c.vline(43, 26, 29, dwood[1])
    # Pallet underside slots & 4 timber runner blocks
    c.rect(4, 28, 42, 29, kuro[0])
    for bx in (4, 16, 28, 40):
        c.rect(bx, 28, bx + 2, 29, wood[3])
        c.set(bx, 28, cedar[4])

    # --- Stacked 20kg Fertilizer Sacks Peeking Under Tarp (x=5..41, y=19..25) ---
    # 3 columns of plump white/cream agricultural sacks (x=5..16, 17..29, 30..41)
    sack_cols = [(5, 16), (17, 29), (30, 41)]
    for sx0, sx1 in sack_cols:
        # Lower sack (y=23..25)
        c.rect(sx0, 23, sx1, 25, white[4])
        c.hline(sx0 + 1, sx1 - 1, 23, white[5])
        c.hline(sx0, sx1, 25, cream[2])
        c.vline(sx0, 23, 25, white[2])
        c.vline(sx1, 23, 25, white[1])
        # JA fertilizer green/red print stripe
        c.hline(sx0 + 2, sx0 + 5, 24, green[3])
        c.hline(sx1 - 4, sx1 - 2, 24, red[3])

        # Upper visible sack layer (y=20..22)
        c.rect(sx0, 20, sx1, 22, white[3])
        c.hline(sx0 + 1, sx1 - 1, 21, white[5])
        c.hline(sx0, sx1, 22, white[2])
        c.vline(sx0, 20, 22, white[1])
        c.vline(sx1, 20, 22, white[1])
        c.hline(sx0 + 3, sx0 + 6, 21, green[4])

    # --- 3/4 Vivid Royal-Blue Poly Tarp ("Blue Sheet", x=3..43, y=5..21) ---
    # Outer vertical orthographic outline of tarp
    c.rect(4, 5, 42, 13, blue[3])  # 9px deep 3/4 top surface!
    c.hline(5, 41, 4, navy[1])
    c.vline(3, 6, 20, navy[1])
    c.vline(43, 6, 20, navy[1])

    # Woven poly-tarp sheen & subtle sack-tier contours on 3/4 top plane (y=5..13)
    for y in range(5, 14):
        for x in range(4, 43):
            # Subtle woven grid shimmer + soft pillowy sack mounds
            mound = (x in (16, 17, 29, 30))
            if y == 5:
                col = blue[4] if (x % 3 != 0) else blue[3]
            elif mound:
                col = blue[2] if y > 7 else blue[3]
            elif (x + y) % 5 == 0:
                col = blue[4]
            elif (x * 3 + y) % 7 == 0 and y < 11:
                col = blue[5]
            else:
                col = blue[3]
            c.set(x, y, col)

    # Crisp 3/4 front shoulder crease of tarp (y=13..14)
    for x in range(4, 43):
        dip = 1 if x in (16, 17, 29, 30) else 0
        c.set(x, 13 + dip, blue[5] if x % 4 != 0 else blue[4])
        c.set(x, 14, blue[4] if not dip else blue[3])

    # Vertical front draped skirt of blue tarp (y=15..20, wavy hem at y=20..21)
    for x in range(4, 43):
        pleat = (x - 4) % 6
        hem_y = 21 if pleat in (1, 2, 3) else 20
        for y in range(15, hem_y + 1):
            if y == hem_y:
                c.set(x, y, navy[1])
            elif pleat == 0:
                c.set(x, y, navy[2])
            elif pleat in (1, 2):
                c.set(x, y, blue[3] if y < 18 else blue[2])
            elif pleat == 3:
                c.set(x, y, blue[2])
            else:
                c.set(x, y, blue[1])

    # Silver aluminum grommets & straw/poly tie-down cords along tarp skirt
    for gx in (6, 18, 28, 40):
        c.set(gx, 19, steel[5])
        c.vline(gx, 20, 26, straw[4])
        c.set(gx + 1, 26, straw[2])

    # --- Two Old Black Rubber Tires Weighting Down the Tarp Top ---
    def draw_flat_tire(cx: int, cy: int) -> None:
        # Tarp contact shadow underneath tire
        c.ellipse(cx + 0.5, cy + 1.2, 5.6, 3.2, navy[1])
        # Tire lower rubber sidewall thickness
        c.ellipse(cx, cy + 0.8, 5.2, 2.9, kuro[0])
        # Tire upper rubber tread torus
        c.ellipse(cx, cy, 5.2, 2.7, asph[2])
        c.ellipse(cx - 0.3, cy - 0.3, 4.5, 2.1, asph[3])
        # Tread shoulder highlight on top-left
        c.hline(cx - 3, cx + 1, cy - 2, asph[4])
        c.set(cx - 4, cy - 1, asph[4])
        # Hollow center of tire showing dark shaded blue tarp inside!
        c.ellipse(cx, cy + 0.2, 2.3, 1.1, kuro[0])
        c.hline(cx - 1, cx + 1, cy, navy[2])
        # Subtle tread notches around front edge
        for nx in (cx - 3, cx - 1, cx + 1, cx + 3):
            c.set(nx, cy + 2, kuro[1])

    draw_flat_tire(13, 9)
    draw_flat_tire(32, 9)

    return c.img


# ---------------------------------------------------------------------------
# 4. jp-j01-pesticide-sprayer-tk (2x2 = 32x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_pesticide_sprayer_tk() -> Image.Image:
    c = Canvas(32, 32)
    white = P["white"]
    cream = P["cream"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    steel = P["steel"]
    tile = P["tile"]
    kuro = P["kuro"]

    # Ground shadow
    c.shadow_bar(3, 28, 29, 30, kuro[1])

    # --- Steel Angle-Iron Skid Base (x=3..27, y=24..29) ---
    c.rect(3, 24, 27, 26, tile[2])
    c.hline(4, 26, 24, tile[4])
    c.hline(3, 27, 26, tile[0])
    # Skid runner legs & feet
    for lx in (4, 24):
        c.rect(lx, 27, lx + 2, 29, steel[2])
        c.set(lx + 1, 27, steel[4])
        c.hline(lx, lx + 2, 29, steel[0])
    c.hline(7, 23, 27, kuro[0])

    # --- 500L Ribbed Poly Rolling Tank ("ローリータンク", x=4..25, y=5..23, Form-Class A) ---
    # 3/4 Top Rounded-Rectangular Deck (y=6..12, 7px deep 3/4 top!)
    c.rect(5, 6, 24, 12, cream[5])
    c.hline(6, 23, 5, cream[1])
    c.vline(4, 7, 23, cream[1])
    c.vline(25, 7, 23, cream[1])
    # Bright top deck surface
    c.rect(6, 6, 23, 11, cream[6])
    c.hline(6, 22, 6, white[6])
    # Crisp 1px front shoulder edge of 3/4 tank top at y=12 + 1px under-shoulder crease at y=13
    c.hline(5, 24, 12, white[6])
    c.hline(5, 24, 13, cream[2])

    # Front vertical ribbed body (y=14..23, clearly shaded deeper than 3/4 top deck!)
    c.rect(5, 14, 24, 17, cream[4])
    # Translucent solution fill level below y=17
    c.rect(5, 18, 24, 23, cream[3])
    c.hline(5, 24, 17, yellow[3])
    # Right side cylindrical curvature shading
    c.vline(22, 13, 23, cream[2])
    c.vline(23, 13, 23, cream[1])
    c.vline(24, 13, 23, cream[0])
    c.vline(5, 14, 22, cream[5])
    c.hline(5, 24, 23, cream[1])

    # Molded structural ribs wrapping across 3/4 top and down front face (x=9, 20)
    for rx in (9, 20):
        c.vline(rx, 6, 12, white[6])
        c.vline(rx + 1, 6, 11, cream[4])
        c.vline(rx, 14, 16, cream[5])
        c.vline(rx, 18, 22, cream[4])
        c.vline(rx + 1, 14, 22, cream[2])

    # Steel hold-down straps clamping tank over 3/4 top onto skid (x=7, 22)
    for sx in (7, 22):
        c.vline(sx, 6, 24, steel[2])
        c.vline(sx, 7, 12, steel[5])
        c.set(sx, 13, steel[4])

    # Molded Liter Gauge Ticks on front center (x=13..15, y=15..21)
    for gy in (15, 17, 19, 21):
        c.hline(13, 14, gy, cream[1])

    # --- Prominent Yellow Top Manhole Hatch Lid (x=11..18, y=4..10) ---
    c.ellipse(14.5, 7.5, 4.0, 2.6, yellow[2])
    c.ellipse(14.5, 6.8, 3.8, 2.3, yellow[4])
    c.hline(12, 16, 5, yellow[5])
    c.hline(13, 16, 7, yellow[3])
    # Grip notches & small black air-vent cap in center
    for nx in (11, 13, 16, 18):
        c.set(nx, 8, orange[2])
    c.set(14, 6, red[3])
    c.set(15, 6, red[2])

    # Lower-left brass/red outlet ball-valve (x=5..8, y=20..22)
    c.rect(5, 21, 7, 22, steel[3])
    c.hline(6, 8, 20, red[3])
    c.set(6, 20, red[4])

    # --- Coiled Yellow Pressure-Sprayer Hose & Lance on Right Bracket (x=19..29, y=13..26) ---
    # Steel hose hanger bracket
    c.hline(24, 27, 15, steel[2])
    # Coiled bright yellow high-pressure sprayer hose loops (ellipse loops x=20..29, y=15..25)
    for y in range(15, 26):
        for x in range(20, 30):
            dx = (x - 24.5) / 4.3
            dy = (y - 20.0) / 5.0
            r2 = dx * dx + dy * dy
            if 0.30 <= r2 <= 1.02:
                if r2 > 0.82:
                    col = orange[2] if (y > 20 or x > 26) else yellow[3]
                elif (x + y) % 2 == 0:
                    col = yellow[5] if y < 20 else yellow[4]
                else:
                    col = yellow[3]
                c.set(x, y, col)
    # Hose lead connecting down to valve
    c.hline(8, 20, 22, yellow[3])
    c.hline(9, 19, 23, orange[2])

    # Silver/brass pressure spray lance wand clipped diagonally across hose coil
    wand_pts = [
        (22, 25, steel[3]), (23, 24, steel[4]), (24, 23, yellow[4]),  # brass grip trigger
        (25, 21, steel[5]), (26, 19, steel[5]), (27, 17, steel[6]),
        (28, 15, steel[6]), (29, 13, yellow[4]), (29, 12, steel[5]),  # brass nozzle tip
    ]
    for wx, wy, wc in wand_pts:
        c.set(wx, wy, wc)

    return c.img


# ---------------------------------------------------------------------------
# 5. jp-j01-farm-tool-rack-wall (3x2 = 48x32, Form-Class B)
# ---------------------------------------------------------------------------
def draw_farm_tool_rack_wall() -> Image.Image:
    c = Canvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    steel = P["steel"]
    straw = P["straw"]
    red = P["red"]
    navy = P["navy"]
    white = P["white"]
    kuro = P["kuro"]

    # Subtle ground/wall-foot shadow
    c.shadow_bar(2, 29, 45, 30, kuro[1])

    # --- Weathered Farmhouse Wooden Wall Backing + Overhanging Eave Cap (Form-Class B) ---
    # 3/4 Top protective timber eave ledge (x=2..45, y=2..5: 3px top + 1px front fascia)
    c.rect(2, 2, 45, 4, wood[4])
    c.hline(2, 45, 2, dwood[1])
    c.hline(3, 44, 3, cedar[5])
    c.hline(2, 45, 5, wood[2])
    c.vline(2, 2, 28, dwood[1])
    c.vline(45, 2, 28, dwood[1])

    # Dark weathered cedar vertical barn planks (x=3..44, y=6..28)
    for x in range(3, 45):
        plank_edge = (x - 3) % 5 == 0
        for y in range(6, 28):
            if y == 6:
                col = dwood[0]  # eave shadow under overhang
            elif plank_edge:
                col = dwood[1]
            else:
                grain = (x * 11 + y * 5) % 13
                col = dwood[3] if grain < 8 else (dwood[4] if grain < 11 else dwood[2])
            c.set(x, y, col)

    # Left & right sturdy rack side stiles + bottom shelf ledge (y=27..28)
    c.vline(3, 6, 28, wood[3])
    c.vline(44, 6, 28, wood[2])
    c.rect(2, 27, 45, 28, wood[3])
    c.hline(3, 44, 27, cedar[4])
    c.hline(2, 45, 29, dwood[1])

    # Two horizontal cedar peg-rails (y=9..10 and y=18..19)
    for ry in (9, 18):
        c.hline(4, 43, ry, cedar[4])
        c.hline(4, 43, ry + 1, wood[2])
        for px in (8, 16, 24, 33, 40):
            c.set(px, ry, cedar[6])

    # --- Tool 1: Japanese Kuwa Hoe (鍬, x=5..11, y=7..27) ---
    # Long pale oak handle
    c.vline(8, 8, 26, cedar[5])
    c.vline(9, 8, 26, cedar[3])
    # Broad steel L-blade hung head-up at y=7..10
    c.rect(5, 7, 11, 10, steel[4])
    c.hline(5, 11, 7, steel[6])
    c.vline(5, 7, 10, steel[5])
    c.vline(11, 7, 10, steel[2])
    c.hline(5, 11, 10, steel[2])
    # Dark socket collar at center of blade
    c.rect(8, 8, 9, 9, dwood[1])

    # --- Tool 2: Bamboo Leaf Rake (竹熊手, x=13..20, y=7..27) ---
    # Bamboo shaft
    c.vline(16, 12, 26, straw[4])
    c.vline(17, 12, 26, straw[2])
    for ny in (15, 19, 23):
        c.hline(16, 17, ny, straw[5])
    # Fanned bamboo tines at y=7..13
    tine_xs = [13, 14, 15, 16, 17, 18, 19, 20]
    for tx in tine_xs:
        top_y = 7 if tx in (15, 16, 17, 18) else 8
        c.vline(tx, top_y, 11, straw[4] if tx % 2 == 0 else straw[3])
        c.set(tx, top_y, straw[5])
    # Converging bamboo neck & red binding cord at y=11..12
    c.hline(14, 19, 11, red[3])
    c.set(15, 11, red[4])
    c.hline(15, 18, 12, straw[3])

    # --- Tool 3: Pair of Curved Sickles (鎌 kama, x=22..28, y=8..25) ---
    # Upper Sickle (草刈り鎌, x=22..28, y=8..16)
    c.vline(23, 11, 16, cedar[5])
    c.vline(24, 11, 16, wood[3])
    for bx, by, bc in [
        (24, 10, steel[3]), (24, 9, steel[5]), (25, 8, steel[6]),
        (26, 8, steel[6]), (27, 8, steel[5]), (28, 9, steel[4]),
        (28, 10, steel[3]), (26, 9, steel[3]), (27, 9, steel[2]),
    ]:
        c.set(bx, by, bc)

    # Lower Second Sickle (鋸鎌, x=22..27, y=18..25)
    c.vline(23, 21, 25, cedar[5])
    c.vline(24, 21, 25, wood[3])
    for bx, by, bc in [
        (24, 20, steel[3]), (24, 19, steel[5]), (25, 18, steel[6]),
        (26, 18, steel[6]), (27, 19, steel[4]), (26, 19, steel[2]),
    ]:
        c.set(bx, by, bc)

    # --- Tool 4: Conical Woven Straw Hat (菅笠, x=29..37, y=7..15) ---
    for y in range(7, 16):
        for x in range(29, 38):
            dx = (x - 33.0) / 4.3
            dy = (y - 11.0) / 4.3
            r2 = dx * dx + dy * dy
            if r2 <= 1.0:
                if r2 > 0.76:
                    col = straw[1] if (y > 11 or x > 34) else straw[3]
                elif r2 < 0.12:
                    col = straw[5]
                else:
                    # Conical directional lighting (bright upper-left cone face, shaded lower-right cone face)
                    cone_light = (dx + dy)
                    ring = int(math.sqrt(r2) * 5.5) % 2
                    if cone_light < -0.25:
                        col = straw[5] if ring == 0 else straw[4]
                    elif cone_light < 0.35:
                        col = straw[4] if ring == 0 else straw[3]
                    else:
                        col = straw[2] if ring == 0 else straw[1]
                c.set(x, y, col)
    # Pointed conical apex knot at center (33, 10..11)
    c.set(33, 10, straw[5])
    c.set(33, 11, wood[3])
    # Red woven hat cord loop hanging underneath
    c.set(32, 16, red[3])
    c.set(34, 16, red[3])
    c.set(33, 17, red[4])

    # --- Tool 5: Traditional Indigo Farm Apron (前掛け, x=37..43, y=14..26) ---
    # White hanging waist ties on peg (x=40, y=13..15)
    c.set(40, 13, white[5])
    c.set(39, 14, white[4])
    c.set(41, 14, white[3])
    # Indigo apron cloth body (x=37..43, y=15..25)
    c.rect(37, 15, 43, 25, navy[2])
    c.hline(37, 43, 15, white[4])  # traditional white canvas waistband
    for x in range(37, 44):
        fold = (x - 37) % 3
        for y in range(16, 26):
            if fold == 0:
                c.set(x, y, navy[3])
            elif fold == 1:
                c.set(x, y, navy[2])
            else:
                c.set(x, y, navy[1])
    # Traditional white sashiko/帆前掛け motif stripe near hem (y=23)
    for mx in (38, 40, 42):
        c.set(mx, 23, white[4])
    c.hline(37, 43, 24, red[3])

    return c.img


# ---------------------------------------------------------------------------
# 6. jp-j01-persimmon-hang-eave (3x2 = 48x32, Form-Class B)
# ---------------------------------------------------------------------------
def draw_persimmon_hang_eave() -> Image.Image:
    c = Canvas(48, 32)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    kawara = P["kawara"]
    stone = P["stone"]
    straw = P["straw"]
    orange = P["orange"]
    red = P["red"]
    cream = P["cream"]
    moss = P["moss"]
    kuro = P["kuro"]

    # Ground shadows under side posts & faint dappled shadow under persimmon curtain
    c.shadow_bar(2, 29, 8, 30, kuro[1])
    c.shadow_bar(39, 29, 45, 30, kuro[1])
    for sx in (8, 13, 18, 24, 29, 34, 39):
        c.rect(sx - 1, 29, sx + 1, 29, kuro[1])

    # --- Farmhouse Eave / Timber Drying Frame (x=2..45, y=2..29) ---
    # 3/4 Dark Kawara-Tile Eave Overhang Cap (y=2..6, 4px 3/4 roof slope + 1px front tile lip)
    c.rect(2, 2, 45, 5, kawara[3])
    c.hline(2, 45, 2, kawara[1])
    c.vline(2, 2, 6, kawara[1])
    c.vline(45, 2, 6, kawara[1])
    # Ribbed Japanese kawara roof tile columns across eave
    for x in range(3, 45):
        rib = (x - 3) % 4
        if rib == 0:
            c.vline(x, 3, 5, kawara[5])
            c.set(x, 6, kawara[6])  # round eave-end tile (軒丸瓦)
        elif rib == 1:
            c.vline(x, 3, 5, kawara[4])
            c.set(x, 6, kawara[4])
        else:
            c.vline(x, 3, 5, kawara[2])
            c.set(x, 6, kawara[1])

    # Heavy cedar main lintel beam beneath eave (x=3..44, y=7..8)
    c.hline(3, 44, 7, dwood[1])
    c.hline(3, 44, 8, wood[3])

    # Left & Right Sturdy Vertical Cedar Support Posts (x=3..5 and x=42..44, y=7..28)
    for px0 in (3, 42):
        c.vline(px0, 7, 27, dwood[1] if px0 == 3 else wood[4])
        c.vline(px0 + 1, 7, 27, cedar[4] if px0 == 3 else wood[3])
        c.vline(px0 + 2, 7, 27, wood[2] if px0 == 3 else dwood[1])
        # Diagonal knee-brace timber gussets under beam
        if px0 == 3:
            c.set(6, 9, wood[3])
            c.set(7, 9, wood[2])
            c.set(6, 10, wood[2])
        else:
            c.set(41, 9, wood[3])
            c.set(40, 9, wood[2])
            c.set(41, 10, wood[2])
        # Foundation Tsukaisaka Stone Blocks (束石, y=28..29)
        c.rect(px0 - 1, 28, px0 + 3, 29, stone[3])
        c.hline(px0, px0 + 2, 28, stone[5])
        c.set(px0 - 1, 29, stone[1])
        c.set(px0 + 3, 29, stone[1])

    # Horizontal Bamboo Drying Pole (竹竿) slung below lintel at y=9..10
    c.hline(5, 42, 9, straw[4])
    c.hline(5, 42, 10, straw[2])
    for jx in (11, 19, 28, 36):
        c.set(jx, 9, straw[5])
    # Twine lashing knots at both ends
    c.rect(5, 9, 6, 10, straw[5])
    c.rect(41, 9, 42, 10, straw[5])

    # --- Glowing Vertical Curtains of Peeled Orange Hoshigaki (干し柿) ---
    # 7 neatly spaced vertical twine strings across x=8..39 (5px spacing so 3px plump persimmons have crisp air gaps!)
    string_specs = [
        (8,  [12, 16, 20, 24], False),
        (13, [13, 17, 21, 25], True),
        (18, [12, 16, 20, 24], False),
        (24, [13, 17, 21],     False),
        (29, [12, 16, 20, 24], True),
        (34, [13, 17, 21, 25], False),
        (39, [12, 16, 20, 24], False),
    ]

    for sx, ys, has_sugar_bloom in string_specs:
        # Hemp string from bamboo pole down through all persimmons
        c.vline(sx, 9, ys[-1] + 2, straw[4])
        c.set(sx, 9, straw[5])
        for idx, py in enumerate(ys):
            # Plump 3x3 peeled persimmon centered at (sx, py+1)
            # Top dried calyx (ヘタ) at (sx, py)
            c.set(sx, py, dwood[2] if idx % 2 == 0 else moss[1])
            c.set(sx - 1, py, orange[4])
            c.set(sx + 1, py, orange[2])

            # Middle belly row (py + 1)
            c.set(sx - 1, py + 1, cream[5] if (has_sugar_bloom and idx == 1) else orange[5])
            c.set(sx,     py + 1, orange[4])
            c.set(sx + 1, py + 1, orange[2])

            # Bottom rounded tip (py + 2)
            c.set(sx - 1, py + 2, orange[3])
            c.set(sx,     py + 2, red[3] if idx % 2 == 1 else orange[2])
            c.set(sx + 1, py + 2, red[1])

    return c.img


# ---------------------------------------------------------------------------
# 7. jp-j01-outdoor-sink-wash (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_outdoor_sink_wash() -> Image.Image:
    c = Canvas(48, 32)
    conc = P["concrete"]
    stone = P["stone"]
    tile = P["tile"]
    glass = P["glass"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    white = P["white"]
    cwhite = P["coolwhite"]
    foli = P["foliage"]
    green = P["green"]
    cedar = P["cedar"]
    wood = P["wood"]
    dwood = P["darkwood"]
    kuro = P["kuro"]

    # Ground shadows under concrete sink blocks & wooden drain stand
    c.shadow_bar(3, 28, 36, 30, kuro[1])
    c.shadow_bar(35, 27, 46, 30, kuro[1])

    # --- Rear Water Standpipe & Brass Faucet (蛇口, x=8..14, y=3..12) ---
    # Insulated grey water riser column behind sink
    c.vline(8, 3, 11, conc[1])
    c.vline(9, 3, 11, conc[5])
    c.vline(10, 3, 11, conc[3])
    c.hline(8, 10, 3, conc[5])
    # Gleaming brass garden faucet at y=4..8
    c.hline(10, 12, 6, yellow[4])
    c.set(11, 5, yellow[5])
    c.hline(10, 12, 4, red[3])  # red/brass T-handle wheel
    c.set(11, 4, red[4])
    c.set(13, 6, yellow[4])
    c.set(13, 7, yellow[3])
    c.set(13, 8, orange[2])  # brass spout mouth
    # Sparkling water droplets falling into basin
    c.set(13, 10, glass[6])
    c.set(13, 12, glass[5])

    # --- Concrete Cinder-Block Legs & Drain Pipe (y=26..29) ---
    c.rect(6, 26, 33, 28, kuro[0])  # dark open space under sink
    for lx0, lx1 in ((4, 10), (28, 34)):
        c.rect(lx0, 26, lx1, 29, conc[3])
        c.hline(lx0 + 1, lx1 - 1, 26, conc[4])
        c.vline(lx0, 26, 29, conc[1])
        c.vline(lx1, 26, 29, conc[1])
        c.hline(lx0, lx1, 29, conc[1])
    # Grey PVC drain pipe curving down under left drain
    c.rect(12, 26, 13, 28, cwhite[2])
    c.hline(13, 17, 28, cwhite[1])

    # --- 3/4 Terrazzo Concrete Washbasin ("外流し", x=4..34, y=10..25, Form-Class A) ---
    # Outer vertical orthographic outline
    c.rect(4, 10, 34, 19, conc[5])  # 10px deep 3/4 top rim plane!
    c.hline(4, 34, 10, conc[2])
    c.vline(4, 10, 25, conc[1])
    c.vline(34, 10, 25, conc[1])

    # Terrazzo stone flecks on broad concrete rim
    for rx, ry, rc in [
        (6, 11, stone[4]), (16, 11, tile[5]), (25, 11, conc[6]), (31, 11, stone[3]),
        (5, 14, conc[6]), (33, 15, stone[3]), (8, 18, conc[6]), (21, 18, stone[4]),
    ]:
        c.set(rx, ry, rc)

    # Sunken 3/4 Interior Trough (x=7..31, y=12..17)
    # Inner north vertical wall (3px tall 3/4 depth inside basin: y=12..14)
    c.rect(7, 12, 31, 14, conc[2])
    c.hline(7, 31, 12, conc[1])
    c.vline(7, 12, 17, conc[1])
    c.vline(31, 12, 17, conc[3])
    # Wet sunken trough floor (y=15..17) with puddle & steel drain strainer
    c.rect(8, 15, 30, 17, conc[3])
    c.rect(9, 15, 17, 17, glass[3])
    c.hline(11, 15, 16, glass[5])
    c.set(13, 16, glass[6])  # ripple under faucet
    c.rect(9, 16, 10, 17, conc[1])  # drain hole

    # Bright front lip edge of concrete basin at y=19
    c.hline(5, 33, 19, conc[6])

    # Vertical Front Concrete Apron Wall (y=20..25)
    for y in range(20, 26):
        for x in range(5, 34):
            if y == 25:
                col = conc[1]
            elif x < 16 and y < 23 and (x + y) % 2 == 0:
                col = conc[2]  # damp splash darkening below faucet
            elif (x * 7 + y * 11) % 9 == 0:
                col = stone[3]
            elif (x * 5 + y * 3) % 11 == 0:
                col = conc[4]
            else:
                col = conc[3]
            c.set(x, y, col)

    # --- Freshly Scrubbed White Daikon Radishes in Sink Right Half (x=18..33, y=12..17) ---
    # Wet shadow pocket around radishes so bright white roots pop sharply against concrete
    c.rect(18, 13, 28, 17, conc[1])
    # Daikon 1 (upper)
    c.hline(19, 26, 13, white[6])
    c.hline(19, 26, 14, cwhite[4])
    c.set(18, 13, white[5])
    # Leafy green crown extending over right rim
    for gx, gy, gc in [
        (27, 12, foli[5]), (28, 12, foli[6]), (29, 11, foli[4]), (29, 12, foli[2]),
        (27, 13, foli[4]), (28, 13, green[4]), (30, 12, foli[5]), (31, 12, foli[2]),
    ]:
        c.set(gx, gy, gc)

    # Daikon 2 (lower in basin, separated by 1px dark wet shadow at y=15)
    c.hline(19, 27, 15, conc[1])
    c.hline(20, 27, 16, white[6])
    c.hline(20, 27, 17, cwhite[3])
    c.set(19, 16, white[5])
    for gx, gy, gc in [
        (28, 15, foli[5]), (29, 15, green[4]), (30, 14, foli[6]),
        (28, 16, foli[3]), (30, 16, foli[4]), (31, 15, foli[2]),
    ]:
        c.set(gx, gy, gc)

    # --- Right Side: Low Cedar Drain Stand + Vivid Green Plastic Colander (ザル, x=36..45) ---
    # Low slatted wooden stand (x=36..45, y=22..29)
    c.rect(36, 22, 45, 24, cedar[4])
    c.hline(36, 45, 22, cedar[5])
    c.hline(36, 45, 25, wood[2])
    c.rect(37, 26, 38, 29, wood[2])
    c.rect(43, 26, 44, 29, wood[2])
    c.set(37, 26, cedar[3])
    c.set(43, 26, cedar[3])

    # Vivid Green Plastic Colander (3/4 bowl x=36..45, y=15..22) holding scrubbed daikon/carrots
    c.ellipse(40.5, 19.5, 4.5, 2.8, green[2])
    c.ellipse(40.5, 18.5, 4.6, 2.5, green[3])
    # Colander rim ellipse at y=16..18
    c.ellipse(40.5, 17.0, 4.6, 1.8, green[4])
    c.ellipse(40.5, 17.2, 3.4, 1.1, green[1])
    # Mesh perforations on front of green colander
    for mx in (38, 40, 42):
        c.set(mx, 20, green[1])
        c.set(mx + 1, 19, green[5])
    # Fresh white turnip/daikon & bright carrot inside green colander!
    c.rect(38, 15, 40, 17, white[6])
    c.set(38, 17, cwhite[3])
    c.set(37, 14, foli[5])
    c.set(38, 14, foli[4])
    c.hline(41, 43, 16, orange[4])
    c.set(42, 15, orange[5])
    c.set(44, 15, foli[5])

    return c.img


# ---------------------------------------------------------------------------
# 8. jp-j01-oil-drum-burn-can (2x2 = 32x32, Form-Class C / Cylinder)
# ---------------------------------------------------------------------------
def draw_oil_drum_burn_can() -> Image.Image:
    c = Canvas(32, 32)
    kuro = P["kuro"]
    asph = P["asphalt"]
    steel = P["steel"]
    conc = P["concrete"]
    white = P["white"]
    brick = P["brick"]
    rtile = P["rooftile"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    straw = P["straw"]
    orange = P["orange"]
    red = P["red"]
    yellow = P["yellow"]

    # Ground shadow & scattered grey ash flecks
    c.shadow_bar(3, 28, 29, 30, kuro[1])
    c.set(4, 30, conc[3])
    c.set(19, 30, conc[2])

    # --- Soot-Darkened Rusted 200L Steel Burn Barrel (x=4..19, y=5..29) ---
    # Cylindrical body (x=4..19, y=8..28)
    for y in range(8, 29):
        for x in range(4, 20):
            # Left-to-right cylindrical lighting + patchy soot (top) & oxidized rust (middle/bottom)
            nx = (x - 4) / 15.0  # 0.0 left .. 1.0 right
            noise = (x * 13 + y * 19 + (x * y)) % 11
            is_rust = (y > 12 and noise in (0, 1, 2, 3, 4)) or (y > 19 and noise < 7)

            if x in (4, 19):
                col = kuro[0] if not is_rust else dwood[1]
            elif nx < 0.25:
                col = brick[4] if is_rust else asph[3]
            elif nx < 0.55:
                col = rtile[3] if is_rust else (kuro[3] if y < 14 else asph[2])
            elif nx < 0.80:
                col = brick[2] if is_rust else kuro[2]
            else:
                col = brick[1] if is_rust else kuro[1]
            c.set(x, y, col)

    # Rounded bottom rim of drum (y=28..29)
    c.hline(5, 18, 29, kuro[0])
    c.hline(6, 17, 28, brick[2])

    # Two classic 200L Drum Horizontal Rolling Ribs (y=14..15 and y=21..22)
    for ry in (14, 21):
        c.set(3, ry, dwood[1])
        c.set(20, ry, kuro[0])
        for x in range(4, 20):
            if x < 9:
                hi, lo = (rtile[4] if ry == 21 else steel[3]), brick[2]
            elif x < 15:
                hi, lo = brick[3], dwood[2]
            else:
                hi, lo = dwood[2], kuro[0]
            c.set(x, ry, hi)
            c.set(x, ry + 1, lo)

    # Punched air-draft holes near bottom glowing warmly with live embers inside! (y=24..26)
    for hx, hy, hc in [
        (7, 25, orange[4]), (11, 26, yellow[4]), (15, 25, red[3]), (17, 24, orange[2]),
    ]:
        c.set(hx, hy, hc)
        c.set(hx, hy - 1, red[1])

    # --- 3/4 Elliptical Open Top Mouth of Drum (x=4..19, y=5..10, 6px tall ellipse!) ---
    c.ellipse(11.5, 7.5, 7.6, 2.7, steel[3])
    c.ellipse(11.5, 7.7, 6.6, 1.9, kuro[0])  # soot-blackened inner wall
    # Crisp highlighted steel rim edges
    c.hline(7, 15, 5, steel[4])
    c.hline(6, 16, 10, kuro[2])
    c.hline(8, 14, 10, brick[3])

    # Faint Glowing Embers & Grey Wood Ash inside the Barrel Mouth (y=7..9)
    ember_pixels = [
        (8, 8, conc[3]), (9, 8, orange[4]), (10, 8, yellow[4]), (11, 8, red[3]),
        (12, 8, conc[2]), (13, 8, orange[5]), (14, 8, red[2]), (15, 8, conc[2]),
        (9, 7, red[2]), (11, 7, orange[3]), (13, 7, conc[3]),
        (10, 9, red[3]), (12, 9, orange[3]),
    ]
    for ex, ey, ec in ember_pixels:
        c.set(ex, ey, ec)

    # Faint Ash Wisps & 1px Ember Spark Drifting Above Mouth (y=1..4, binary alpha!)
    wisps = [
        (10, 4, conc[3]), (11, 3, conc[4]), (11, 2, conc[5]),
        (14, 3, conc[3]), (15, 2, conc[4]), (14, 1, white[3]),
        (12, 4, orange[4]),  # tiny rising ember spark
    ]
    for wx, wy, wc in wisps:
        c.set(wx, wy, wc)

    # --- Bundled Dry Twigs (柴束) Leaning/Resting Beside Drum on Right (x=20..29, y=17..29) ---
    # Angled stack of dry twigs & branches bound round the middle
    twig_cols = [wood[2], cedar[4], wood[3], cedar[3], dwood[3], cedar[5]]
    for i, tx in enumerate(range(21, 29)):
        top_y = 17 + ((i * 3) % 3)
        bot_y = 28 if i in (0, 7) else 29
        col = twig_cols[i % len(twig_cols)]
        c.vline(tx, top_y, bot_y, col)
        c.set(tx, top_y, cedar[5] if i % 2 == 0 else wood[4])  # cut twig tips
        c.set(tx, bot_y, dwood[1])
    # Protruding side branch forks at top
    c.set(20, 18, wood[4])
    c.set(29, 19, cedar[4])
    # Straw rope binding around waist of twig bundle (y=23..24)
    c.hline(21, 28, 23, straw[5])
    c.hline(21, 28, 24, straw[3])
    c.set(24, 23, straw[2])  # knot

    return c.img


# ---------------------------------------------------------------------------
# 9. jp-j01-propane-gas-cages (2x2 = 32x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_propane_gas_cages() -> Image.Image:
    c = Canvas(32, 32)
    conc = P["concrete"]
    cwhite = P["coolwhite"]
    white = P["white"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    kuro = P["kuro"]

    # Ground shadow
    c.shadow_bar(2, 28, 29, 30, kuro[1])

    # --- 3/4 Concrete Pad Foundation (x=3..28, y=24..29) ---
    c.rect(3, 24, 28, 27, conc[4])
    c.hline(3, 28, 24, conc[2])
    c.vline(3, 24, 29, conc[1])
    c.vline(28, 24, 29, conc[1])
    c.hline(4, 27, 27, conc[6])  # bright front top edge of concrete pad
    c.hline(4, 27, 28, conc[3])  # concrete slab vertical front thickness
    c.hline(3, 28, 29, conc[1])

    # Back galvanised pipe rack frame / wall-tie posts (x=4, x=15..16, x=27)
    c.vline(4, 12, 26, steel[2])
    c.vline(27, 12, 26, steel[1])
    c.hline(4, 27, 12, steel[2])
    c.rect(15, 3, 16, 25, steel[2])
    c.vline(15, 3, 11, steel[4])

    # --- Brass Pressure Manifold & Automatic Changeover Regulator (x=13..18, y=3..7) ---
    c.rect(14, 3, 17, 6, cwhite[4])
    c.rect(15, 4, 16, 5, white[6])
    c.set(15, 4, red[3])  # indicator gauge window
    # Twin brass manifold valves & orange/black high-pressure pigtail hoses
    c.set(13, 5, yellow[4])
    c.set(18, 5, yellow[4])
    c.set(12, 5, orange[3])
    c.set(11, 6, kuro[2])
    c.set(19, 5, orange[3])
    c.set(20, 6, kuro[2])

    # --- Pair of Tall Pale-Grey 50kg LP Propane Cylinders (Left x=6..14, Right x=17..25) ---
    def draw_cylinder(x0: int) -> None:
        # x0..x0+8 (9px wide cylinder)
        # Foot ring on concrete pad (y=26..27)
        c.hline(x0 + 1, x0 + 7, 27, steel[1])
        c.hline(x0 + 1, x0 + 7, 26, steel[2])

        # Cylindrical body (y=11..25)
        shades = [
            steel[1],     # +0 left outline
            cwhite[3],    # +1
            white[5],     # +2 highlight
            cwhite[5],    # +3 bright core
            cwhite[4],    # +4
            cwhite[3],    # +5
            cwhite[2],    # +6
            cwhite[1],    # +7 right shade
            steel[1],     # +8 right outline
        ]
        for dx, col in enumerate(shades):
            c.vline(x0 + dx, 11, 25, col)

        # Mid-body horizontal weld seam at y=18
        c.hline(x0 + 1, x0 + 7, 18, cwhite[2])
        c.set(x0 + 2, 18, cwhite[4])

        # 3/4 Rounded Domed Shoulder of Cylinder (y=8..11, 4px curved 3/4 dome!)
        c.hline(x0 + 1, x0 + 7, 10, cwhite[4])
        c.hline(x0 + 2, x0 + 5, 10, white[6])
        c.set(x0 + 1, 10, steel[2])
        c.set(x0 + 7, 10, cwhite[1])

        c.hline(x0 + 2, x0 + 6, 9, white[5])
        c.set(x0 + 1, 9, steel[2])
        c.set(x0 + 7, 9, steel[2])

        c.hline(x0 + 2, x0 + 6, 8, steel[2])
        c.hline(x0 + 3, x0 + 5, 8, white[6])

        # Slotted Steel Valve Shroud Collar ("プロテクター", x0+2..x0+6, y=5..8)
        c.rect(x0 + 2, 5, x0 + 6, 7, cwhite[3])
        c.vline(x0 + 2, 5, 7, steel[2])
        c.vline(x0 + 6, 5, 7, steel[1])
        c.hline(x0 + 2, x0 + 6, 5, cwhite[5])
        # Brass cylinder valve gleaming inside shroud slot
        c.set(x0 + 4, 6, yellow[4])
        c.set(x0 + 4, 7, yellow[3])
        c.set(x0 + 3, 6, kuro[2])

        # Iconic Japanese Vertical Red "火気厳禁" Stencil Characters (x0+4, y=13..16)
        for ry in (13, 15, 16):
            c.set(x0 + 4, ry, red[3])
        c.set(x0 + 4, 14, red[4])
        # Grey "LPガス" stencil mark above
        c.set(x0 + 3, 12, steel[3])
        c.set(x0 + 5, 12, steel[3])

    draw_cylinder(6)
    draw_cylinder(17)

    # --- Galvanized Steel Safety Chain Wrapping Both Cylinders (y=17..18) ---
    for x in range(4, 28):
        cy = 18 if (7 <= x <= 24) else 17
        col = white[6] if x % 2 == 0 else steel[2]
        c.set(x, cy, col)
        if 7 <= x <= 24:
            c.set(x, cy + 1, steel[1] if x % 2 == 0 else cwhite[2])

    return c.img


# ---------------------------------------------------------------------------
# 10. jp-j01-kerosene-tank-home (2x2 = 32x32, Form-Class A)
# ---------------------------------------------------------------------------
def draw_kerosene_tank_home() -> Image.Image:
    c = Canvas(32, 32)
    cream = P["cream"]
    white = P["white"]
    steel = P["steel"]
    conc = P["concrete"]
    red = P["red"]
    blue = P["blue"]
    orange = P["orange"]
    kuro = P["kuro"]

    # Ground shadow & concrete base pads
    c.shadow_bar(3, 28, 29, 30, kuro[1])
    c.rect(4, 28, 27, 29, conc[3])
    c.hline(5, 26, 28, conc[5])

    # --- Rear Steel Stand Legs & Cross-Braces (drawn behind poly-cans) ---
    c.vline(7, 16, 27, steel[1])
    c.vline(24, 16, 27, steel[1])
    c.hline(6, 25, 21, steel[2])

    # --- Two Vivid Red 18L Kerosene Poly-Cans ("灯油ポリタンク") Tucked Underneath ---
    def draw_red_polycan(cx0: int) -> None:
        # 7px wide x 9px tall (cx0..cx0+6, y=19..28)
        # 3/4 Top shoulder (y=20..21) + twin white screw caps at y=19!
        c.rect(cx0, 20, cx0 + 6, 28, red[3])
        c.hline(cx0 + 1, cx0 + 5, 20, red[4])
        c.hline(cx0 + 1, cx0 + 5, 21, red[5])
        # Molded center handle bar on top
        c.hline(cx0 + 2, cx0 + 4, 19, red[4])
        # Iconic twin white screw caps (left & right of handle)
        c.set(cx0 + 1, 19, white[6])
        c.set(cx0 + 5, 19, white[5])

        # Vertical ribbed front body (y=22..28)
        c.vline(cx0, 21, 28, red[1])
        c.vline(cx0 + 6, 21, 28, red[0])
        c.hline(cx0, cx0 + 6, 28, red[0])
        # Molded vertical strength ribs
        c.vline(cx0 + 1, 22, 27, red[4])
        c.vline(cx0 + 2, 22, 27, red[2])
        c.vline(cx0 + 3, 22, 27, red[4])
        c.vline(cx0 + 4, 22, 27, red[2])
        c.vline(cx0 + 5, 22, 27, red[3])

    draw_red_polycan(8)
    draw_red_polycan(17)

    # --- Front Braced Steel Legs of Elevated Tank (x=5..6 and x=25..26, y=16..29) ---
    for lx in (5, 25):
        c.vline(lx, 16, 28, steel[4] if lx == 5 else steel[3])
        c.vline(lx + 1, 16, 28, steel[2])
        c.rect(lx - 1, 28, lx + 2, 29, conc[4])
        c.hline(lx - 1, lx + 2, 29, conc[1])

    # Copper kerosene feed valve & filter cup under tank left-center (x=14..16, y=17..19)
    c.set(15, 17, orange[4])
    c.set(15, 18, white[4])  # small glass sediment cup
    c.vline(6, 18, 27, orange[3])  # thin copper feed line clipped along left leg

    # --- Elevated Cream-White 490L Steel Home Tank ("ホームタンク", x=3..28, y=4..16, Form-Class A) ---
    # Pill-shaped 3/4 oval-cylinder tank:
    # 3/4 Broad Rounded Top Surface (y=4..10, 7px deep 3/4 top!) + shaded front body (y=11..16)
    for y in range(4, 17):
        if y in (4, 16):
            x0, x1 = 6, 25
        elif y in (5, 15):
            x0, x1 = 4, 27
        else:
            x0, x1 = 3, 28

        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (4, 16):
                col = cream[1]
            elif y <= 6:
                col = cream[6] if x < 23 else cream[5]
            elif y <= 9:
                col = cream[5] if x < 24 else cream[4]
            elif y == 10:
                col = white[6] if x < 25 else cream[5]  # crisp 3/4 front shoulder highlight!
            elif y == 11:
                col = cream[2]  # crisp horizontal center weld flange seam
            elif y <= 13:
                col = cream[4] if x < 23 else cream[3]
            elif y == 14:
                col = cream[3] if x < 23 else cream[2]
            else:
                col = cream[2] if x < 22 else cream[1]
            c.set(x, y, col)

    # Top-left Red Filler Cap (給油口, x=8..11, y=3..6)
    c.rect(8, 4, 11, 5, red[4])
    c.hline(9, 10, 3, red[5])
    c.hline(8, 11, 6, red[2])

    # Top-right Round Fuel Level Gauge (油量計, x=20..22, y=5..7)
    c.rect(20, 5, 22, 7, steel[2])
    c.set(21, 6, white[6])
    c.set(21, 5, steel[4])

    # Front Manufacturer Emblem Badge Decal (x=13..18, y=12..13)
    c.hline(13, 18, 12, blue[4])
    c.hline(14, 17, 13, red[3])

    return c.img


# ---------------------------------------------------------------------------
# Batch Spec & 4x Labeled QA Contact Sheet
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j01-firewood-shed-full",   3, 2, "A", "Firewood Shed & Axe",     draw_firewood_shed_full),
    ("jp-j01-compost-bin-wood",     3, 2, "A", "Twin Cedar Compost Bin",  draw_compost_bin_wood),
    ("jp-j01-fertilizer-stack-tarp",3, 2, "A", "Tarp Fertilizer Stack",   draw_fertilizer_stack_tarp),
    ("jp-j01-pesticide-sprayer-tk", 2, 2, "A", "500L Sprayer Tank",       draw_pesticide_sprayer_tk),
    ("jp-j01-farm-tool-rack-wall",  3, 2, "B", "Barn Farm Tool Rack",     draw_farm_tool_rack_wall),
    ("jp-j01-persimmon-hang-eave",  3, 2, "B", "Hoshigaki Drying Eave",   draw_persimmon_hang_eave),
    ("jp-j01-outdoor-sink-wash",    3, 2, "A", "Concrete Outdoor Sink",   draw_outdoor_sink_wash),
    ("jp-j01-oil-drum-burn-can",    2, 2, "C", "Rusted Burn Barrel",      draw_oil_drum_burn_can),
    ("jp-j01-propane-gas-cages",    2, 2, "A", "Twin LP Propane Cages",   draw_propane_gas_cages),
    ("jp-j01-kerosene-tank-home",   2, 2, "A", "Home Kerosene Tank",      draw_kerosene_tank_home),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, str, Image.Image]]) -> None:
    cols = 5
    rows = 2
    card_w, card_h = 264, 212
    pad = 16
    header_h = 36
    sheet_w = pad * 2 + cols * card_w + (cols - 1) * 12
    sheet_h = header_h + pad + rows * card_h + (rows - 1) * 12 + pad

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 30, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 11),
        "J01 (j01_inaka_farm) / Batch j01_b08 - Farmhouse Sheds, Firewood, Fertilizer, Hoshigaki & Yard Props (4x Nearest QA)",
        fill=(232, 234, 240, 255),
        font=font,
    )

    for idx, (slug, tw, th, fclass, label, img) in enumerate(rendered):
        r = idx // cols
        col_i = idx % cols
        cx = pad + col_i * (card_w + 12)
        cy = header_h + pad + r * (card_h + 12)

        draw.rectangle([cx, cy, cx + card_w - 1, cy + card_h - 1], fill=(38, 41, 52, 255), outline=(68, 73, 90, 255))
        draw.text((cx + 8, cy + 7), f"#{idx + 1} {tw}x{th} ({fclass}) {label}", fill=(224, 228, 238, 255), font=font)

        # 1x inset top-right
        ix = cx + card_w - img.width - 10
        iy = cy + 8
        sheet.alpha_composite(img, (ix, iy))

        # 4x checkerboard stage centered
        up = img.resize((img.width * 4, img.height * 4), Image.Resampling.NEAREST)
        sx = cx + (card_w - up.width) // 2
        sy = cy + 34 + (146 - up.height) // 2

        # 16px tile grid checkerboard (64x64 at 4x)
        for gy in range(0, up.height, 16):
            for gx in range(0, up.width, 16):
                chk = (46, 50, 64, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (41, 45, 58, 255)
                draw.rectangle([sx + gx, sy + gy, sx + gx + 15, sy + gy + 15], fill=chk)
        # 16px grid lines (64px at 4x)
        for gx in range(0, up.width + 1, 64):
            draw.line([sx + gx, sy, sx + gx, sy + up.height], fill=(62, 67, 84, 255))
        for gy in range(0, up.height + 1, 64):
            draw.line([sx, sy + gy, sx + up.width, sy + gy], fill=(62, 67, 84, 255))

        sheet.alpha_composite(up, (sx, sy))
        draw.text((cx + 8, cy + card_h - 19), f"{slug} ({img.width}x{img.height}px)", fill=(168, 174, 192, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, str, Image.Image]] = []
    for slug, tw, th, fclass, label, fn in ITEMS:
        img = fn()
        assert img.size == (tw * 16, th * 16), f"{slug}: expected {(tw * 16, th * 16)}, got {img.size}"
        out = PIECES_DIR / f"{slug}.png"
        img.save(out)
        rendered.append((slug, tw, th, fclass, label, img))
    build_preview_4x(rendered)
    print(f"Generated {len(rendered)} sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
