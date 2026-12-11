#!/usr/bin/env python3
"""Bespoke 1-pass gold-standard pixel art generator for batch modern_city-b23 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json
Rules:
- Zero shared box34 / framed_rect templates; every item has custom geometry & silhouette.
- Strict 100% locked palette (pv=0), binary alpha 0/255 (av=0), zero #000000 (pure_black=0).
- Clear 3/4 top-down orthographic perspective with upper-left lighting and grounded shadows.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b23_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


# ---------------------------------------------------------------------------
# Low-level pixel drawing helpers (NO box templates)
# ---------------------------------------------------------------------------

def new_canvas(w_tiles: int, h_tiles: int) -> Image.Image:
    return Image.new("RGBA", (w_tiles * 16, h_tiles * 16), (0, 0, 0, 0))


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def line(img: Image.Image, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        px(img, x, y, c)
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
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    color_fn,
) -> None:
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx if rx > 0 else 999.0
            ny = (y - cy) / ry if ry > 0 else 999.0
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                c = color_fn(x, y, nx, ny, d2)
                if c is not None:
                    px(img, x, y, c)


def stadium_dist2(x: float, y: float, x_left: float, x_right: float, cy: float, rx: float, ry: float) -> float:
    clamped_x = min(max(x, x_left), x_right)
    nx = (x - clamped_x) / rx if rx > 0 else 0.0
    ny = (y - cy) / ry if ry > 0 else 0.0
    return nx * nx + ny * ny


# ---------------------------------------------------------------------------
# 1. mc-in-r11-tr-baggage-belt (64x48) — 수하물 컨베이어(4x2)
# ---------------------------------------------------------------------------

def draw_baggage_belt() -> Image.Image:
    img = new_canvas(4, 3)  # 64x48
    kuro = P["kuro"]
    asph = P["asphalt"]
    steel = P["steel"]
    white = P["white"]
    blue = P["blue"]
    red = P["red"]
    cha = P["cha"]
    org = P["orange"]
    mid = P["midori"]
    glass = P["glass"]
    wood = P["wood"]

    xl, xr, cy = 14.5, 48.5, 22.5
    rx_out, ry_out = 11.5, 9.8

    # Grounded stadium contact shadow
    for y in range(28, 47):
        for x in range(3, 62):
            if stadium_dist2(x, y, xl + 1.0, xr + 1.0, 35.5, rx_out + 0.4, ry_out) <= 1.0:
                px(img, x, y, kuro[0])

    # Curved front stainless steel apron skirt (extruded downward from stadium lower half)
    for x in range(3, 61):
        ys = [y for y in range(12, 35) if stadium_dist2(x, y, xl, xr, cy, rx_out, ry_out) <= 1.0]
        if not ys:
            continue
        y_top_bot = max(ys)
        y_skirt_end = y_top_bot + 11
        if x < 10:
            c_main, c_hi, c_lo = steel[3], steel[4], steel[2]
        elif x < 25:
            c_main, c_hi, c_lo = steel[5], steel[6], steel[4]
        elif x < 42:
            c_main, c_hi, c_lo = steel[4], steel[5], steel[3]
        elif x < 53:
            c_main, c_hi, c_lo = steel[3], steel[4], steel[2]
        else:
            c_main, c_hi, c_lo = steel[2], steel[3], steel[1]

        for y in range(y_top_bot + 1, y_skirt_end + 1):
            dy = y - y_top_bot
            if x in (3, 60) or dy == 11:
                px(img, x, y, steel[0])
            elif dy == 1:
                px(img, x, y, steel[1])  # under-lip shadow
            elif dy == 2:
                px(img, x, y, c_hi)
            elif dy in (8, 9):
                # Black rubber bumper guard rail
                px(img, x, y, asph[2] if (dy == 8 and 10 <= x <= 44) else asph[0])
            elif dy == 10:
                px(img, x, y, kuro[1])  # recessed plinth
            else:
                if x in (16, 31, 46):
                    px(img, x, y, c_lo)
                elif x in (17, 32, 47) and dy < 7:
                    px(img, x, y, c_hi)
                else:
                    px(img, x, y, c_main)

    # Top stadium carousel rim + moving overlapping rubber crescent slats
    for y in range(12, 34):
        for x in range(3, 61):
            d_out = stadium_dist2(x, y, xl, xr, cy, rx_out, ry_out)
            if d_out > 1.0:
                continue
            d_rim = stadium_dist2(x, y, xl, xr, cy, rx_out - 1.8, ry_out - 1.6)
            d_in = stadium_dist2(x, y, xl, xr, cy, 4.2, 2.8)

            if d_rim > 1.0:
                if d_out > 0.84:
                    px(img, x, y, steel[1] if (x + y > 52) else steel[2])
                else:
                    px(img, x, y, steel[6] if (y <= 21 and x < 46) else steel[4])
            elif d_in <= 1.0:
                # Raised central brushed steel island spine
                if d_in > 0.70:
                    px(img, x, y, steel[1] if y > cy else steel[2])
                elif y <= 22:
                    if (x < 17 or x > 46) and ((x + y) % 3 == 0):
                        px(img, x, y, org[4])
                    else:
                        px(img, x, y, steel[5] if (x % 4 != 0) else steel[6])
                else:
                    px(img, x, y, steel[4])
            else:
                angle = math.atan2((y - cy) / ry_out, (x - min(max(x, xl), xr)) / rx_out)
                if xl <= x <= xr:
                    phase = (x + (y - 14)) % 4 if y < cy else (x - (y - 24)) % 4
                else:
                    phase = int((angle + math.pi) * 9.0) % 3
                if phase == 0:
                    c = kuro[1]
                elif phase == 1:
                    c = asph[3] if y < cy + 4 else asph[4]
                else:
                    c = asph[2]
                if stadium_dist2(x, y, xl, xr, cy, 5.2, 3.6) <= 1.0:
                    c = steel[1] if y < cy else steel[3]
                px(img, x, y, c)

    # Crisp front stainless rim highlight line along lower stadium edge
    for x in range(6, 58):
        ys = [y for y in range(20, 34) if stadium_dist2(x, y, xl, xr, cy, rx_out, ry_out) <= 1.0]
        if ys:
            yb = max(ys)
            px(img, x, yb - 1, white[5] if x < 38 else steel[5])
            px(img, x, yb, steel[1])

    # Central Airport Claim Flight Totem + Amber Strobe Beacon (x=28..35, y=8..23)
    for y in range(11, 23):
        for x in range(28, 36):
            if x in (28, 35) or y in (11, 22):
                px(img, x, y, steel[1] if (x == 35 or y == 22) else steel[4])
            elif y in (12, 13):
                px(img, x, y, steel[5])
            elif 14 <= y <= 18:
                px(img, x, y, kuro[0])
            else:
                px(img, x, y, steel[3])
    px(img, 30, 15, glass[6])
    px(img, 31, 15, glass[5])
    px(img, 33, 15, white[6])
    px(img, 30, 17, org[4])
    px(img, 31, 17, org[5])
    px(img, 32, 17, org[4])
    hline(img, 31, 32, 8, org[5])
    hline(img, 30, 33, 9, org[4])
    px(img, 31, 9, white[6])
    hline(img, 30, 33, 10, steel[2])

    # --- LUGGAGE 1: Upright Sapphire Ribbed Polycarbonate Spinner (x=8..17, y=4..20) ---
    hline(img, 9, 18, 20, kuro[0])
    vline(img, 11, 4, 8, steel[4])
    vline(img, 14, 4, 8, steel[3])
    hline(img, 11, 14, 4, kuro[1])
    px(img, 12, 4, kuro[3])
    for y in range(8, 20):
        for x in range(8, 17):
            if x in (8, 16) and y in (8, 19):
                continue
            if x == 8 or x == 16 or y == 8 or y == 19:
                px(img, x, y, blue[0] if (x == 16 or y == 19) else blue[1])
            elif y in (9, 10):
                px(img, x, y, blue[5] if y == 9 and x < 14 else blue[4])
            elif y == 11:
                px(img, x, y, blue[5])
            else:
                c = blue[4] if (y % 2 == 0 and x < 14) else (blue[2] if x >= 14 else blue[3])
                if x == 12:
                    c = steel[1]
                px(img, x, y, c)
    for cx_w in (9, 15):
        px(img, cx_w, 18, kuro[2])
        px(img, cx_w, 20, kuro[1])
    px(img, 15, 6, white[6])
    px(img, 16, 6, white[5])
    px(img, 16, 7, red[3])
    px(img, 17, 7, white[6])

    # --- LUGGAGE 2: Cognac Leather Strapped Trunk on Front Belt (x=17..28, y=23..32) ---
    hline(img, 18, 29, 32, kuro[0])
    for y in range(23, 32):
        for x in range(17, 29):
            if x in (17, 28) or y in (23, 31):
                px(img, x, y, wood[0] if (x == 28 or y == 31) else cha[2])
            elif 24 <= y <= 26:
                px(img, x, y, cha[6] if (y == 24 and x < 25) else cha[5])
            elif y == 27:
                px(img, x, y, cha[7] if x < 25 else cha[5])
            else:
                px(img, x, y, cha[4] if x < 25 else cha[3])
    for sx in (20, 25):
        vline(img, sx, 24, 30, wood[1])
        px(img, sx, 28, org[5])
    hline(img, 22, 23, 23, wood[0])
    px(img, 22, 25, glass[5])
    px(img, 23, 25, white[6])

    # --- LUGGAGE 3: Crimson Hardshell Carry-On (upper-right belt, x=40..50, y=9..19) ---
    hline(img, 41, 51, 19, kuro[0])
    for y in range(9, 19):
        for x in range(40, 51):
            if x in (40, 50) and y in (9, 18):
                continue
            if x in (40, 50) or y in (9, 18):
                px(img, x, y, red[0] if (x == 50 or y == 18) else red[1])
            elif 10 <= y <= 12:
                px(img, x, y, red[5] if (y == 10 and x < 47) else red[4])
            elif y == 13:
                px(img, x, y, steel[5])
            else:
                px(img, x, y, red[3] if (x < 47 and x % 2 == 0) else red[2])
    hline(img, 44, 46, 9, kuro[1])
    px(img, 39, 13, white[6])
    px(img, 38, 14, org[4])

    # --- LUGGAGE 4: Olive-Green Stuffed Canvas Duffel Bag (front-right, x=41..53, y=22..31) ---
    hline(img, 42, 54, 31, kuro[0])
    fill_ellipse(
        img,
        47.0,
        26.5,
        6.2,
        4.2,
        lambda x, y, nx, ny, d2: (
            mid[0]
            if d2 > 0.78
            else (
                mid[5]
                if (ny < -0.25 and nx < 0.3)
                else (mid[4] if ny < 0.25 else mid[2])
            )
        ),
    )
    for sx in (44, 50):
        vline(img, sx, 23, 30, kuro[1])
    hline(img, 45, 49, 22, kuro[2])
    hline(img, 43, 51, 25, steel[4])
    px(img, 52, 25, white[6])

    return img


# ---------------------------------------------------------------------------
# 2. mc-in-r13-jumbo-dept-fountain (48x64) — 아트리움 분수(3x3)
# ---------------------------------------------------------------------------

def draw_dept_fountain() -> Image.Image:
    img = new_canvas(3, 4)  # 48x64
    kuro = P["kuro"]
    stone = P["stone"]
    cw = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    teal = P["teal"]
    org = P["orange"]
    cha = P["cha"]

    cx = 23.5
    cy_pool = 39.5

    # Grounded elliptical shadow
    fill_ellipse(img, cx + 1.0, 50.5, 21.8, 10.8, lambda *_: kuro[0])

    # Lower carved marble plinth & curved fluted basin wall
    rx_b, ry_b = 21.0, 10.2
    for x in range(2, 46):
        ys = [y for y in range(28, 52) if ((x - cx) / rx_b) ** 2 + ((y - cy_pool) / ry_b) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        y_end = yb + 10
        nx = (x - cx) / rx_b
        if nx < -0.55:
            c_wall, c_flute, c_plinth = cw[3], stone[3], stone[3]
        elif nx < 0.15:
            c_wall, c_flute, c_plinth = cw[4], cw[2], stone[4]
        elif nx < 0.65:
            c_wall, c_flute, c_plinth = cw[2], stone[3], stone[3]
        else:
            c_wall, c_flute, c_plinth = stone[2], stone[1], stone[1]

        for y in range(yb + 1, y_end + 1):
            dy = y - yb
            if x in (2, 45) or dy == 10:
                px(img, x, y, stone[0])
            elif dy == 1:
                px(img, x, y, stone[2] if nx > 0.4 else cw[1])
            elif 2 <= dy <= 7:
                is_flute = (x % 4 == 0) and (3 <= dy <= 6)
                px(img, x, y, c_flute if is_flute else c_wall)
            elif dy == 8:
                px(img, x, y, cw[5] if nx < 0.2 else cw[3])
            else:
                px(img, x, y, c_plinth)

    # Wide 3/4 Marble Rim Coping
    def rim_color(x, y, nx, ny, d2):
        if d2 > 0.88:
            return stone[1] if (nx > 0.3 or ny > 0.5) else stone[2]
        if ny < -0.1 and nx < 0.25:
            return white[6] if d2 > 0.72 else cw[5]
        return cw[4] if nx < 0.35 else cw[3]

    fill_ellipse(img, cx, cy_pool, rx_b, ry_b, rim_color)

    # Inner vertical basin wall + Shimmering Sapphire/Cyan Water Pool
    rx_w, ry_w = 17.8, 7.8
    for y in range(30, 49):
        for x in range(5, 43):
            nx = (x - cx) / rx_w
            ny = (y - cy_pool) / ry_w
            d2 = nx * nx + ny * ny
            if d2 > 1.0:
                continue
            if d2 > 0.88:
                px(img, x, y, stone[1])
            elif y < cy_pool - 4.2:
                px(img, x, y, stone[2] if nx < 0 else stone[1])
            else:
                dist = math.sqrt(nx * nx + (ny * 1.15) ** 2)
                ring = abs(dist - 0.52) < 0.055 or abs(dist - 0.80) < 0.05
                if ring and ((x + y) % 2 == 0):
                    px(img, x, y, glass[6] if ny < 0.3 else white[5])
                elif dist < 0.35:
                    px(img, x, y, glass[2])
                elif ny < 0:
                    px(img, x, y, teal[2] if (x + y) % 3 == 0 else glass[3])
                else:
                    px(img, x, y, glass[4] if nx < 0.2 else glass[3])

    # Glinting wishing coins on submerged marble floor
    coins = [
        (10, 41, org[5]),
        (15, 44, cha[7]),
        (20, 44, org[5]),
        (27, 45, cha[7]),
        (32, 43, org[5]),
        (36, 40, cha[6]),
        (14, 38, org[4]),
        (33, 38, org[4]),
    ]
    for cx_c, cy_c, cc in coins:
        px(img, cx_c, cy_c, cc)
        px(img, cx_c + 1, cy_c, glass[1])

    # Foaming collar around central column base
    fill_ellipse(
        img, cx, 39.0, 5.8, 2.3,
        lambda x, y, nx, ny, d2: white[6] if (x + y) % 2 == 0 else glass[5],
    )

    # Lower Fluted Marble Column Shaft (x=20..27, y=30..39)
    for y in range(30, 40):
        for x in range(20, 28):
            if x in (20, 27):
                px(img, x, y, stone[1])
            elif x == 21:
                px(img, x, y, cw[5])
            elif x in (22, 24):
                px(img, x, y, cw[3])
            elif x == 23:
                px(img, x, y, stone[2])
            elif x == 25:
                px(img, x, y, stone[3])
            else:
                px(img, x, y, stone[1])

    # --- TIER 1 SCULPTED STONE BOWL (x=11..36, y=19..31) ---
    for dy, hw in enumerate([11, 10, 9, 7, 5, 4]):
        y = 26 + dy
        x0, x1 = int(24 - hw), int(23 + hw)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or dy == 5:
                px(img, x, y, stone[0] if x > 24 else stone[1])
            elif x < 21:
                px(img, x, y, stone[5] if (x % 3 != 0) else stone[2])
            elif x < 26:
                px(img, x, y, stone[3])
            else:
                px(img, x, y, stone[2] if (x % 3 != 0) else stone[1])

    # Tier 1 crisp carved marble rim & sapphire water surface
    fill_ellipse(
        img, cx, 23.0, 12.5, 4.5,
        lambda x, y, nx, ny, d2: (
            stone[0] if (d2 > 0.84 and ny > 0.2) else (
                stone[1] if d2 > 0.84 else (
                    white[6] if (ny > 0.35 and nx < 0.25) else (cw[5] if nx < 0.2 else stone[5])
                )
            )
        ),
    )
    fill_ellipse(
        img, cx, 22.8, 9.8, 2.8,
        lambda x, y, nx, ny, d2: (
            stone[2] if y < 21 else (glass[5] if (x + y) % 3 == 0 else glass[3])
        ),
    )

    # Upper Baluster Pedestal (x=21..26, y=13..22)
    for y in range(13, 23):
        for x in range(21, 27):
            if x in (21, 26):
                px(img, x, y, stone[1])
            elif x == 22:
                px(img, x, y, cw[5])
            elif x in (23, 24):
                px(img, x, y, stone[4])
            else:
                px(img, x, y, stone[2])

    # --- TIER 2 UPPER STONE BOWL (x=16..31, y=9..15) ---
    for dy, hw in enumerate([6, 5, 3]):
        y = 13 + dy
        for x in range(24 - hw, 24 + hw):
            px(img, x, y, stone[0] if x in (24 - hw, 23 + hw) else (stone[4] if x < 24 else stone[2]))
    fill_ellipse(
        img, cx, 11.0, 7.5, 2.8,
        lambda x, y, nx, ny, d2: stone[1] if d2 > 0.80 else (white[6] if (ny > 0.3 and nx < 0.2) else cw[4]),
    )
    fill_ellipse(
        img, cx, 10.9, 5.5, 1.6,
        lambda x, y, nx, ny, d2: glass[5] if (x + y) % 2 == 0 else glass[3],
    )

    # --- TRANSLUCENT-CYAN CASCADING WATER STREAMS (Distinct from stone bowls!) ---
    # Tier 2 -> Tier 1 arching streams from outer spouts
    for sx, dir_x in [(17, -1), (20, 0), (27, 0), (30, 1)]:
        for y in range(13, 23):
            wx = sx + (dir_x if y >= 18 else 0)
            px(img, wx, y, white[6] if (y % 4 == 1) else glass[5])
        px(img, sx + dir_x, 23, white[6])

    # Tier 1 -> Lower Pool 5 arching water streams from rim notches + splash rings
    stream_specs = [(12, -1, 39), (17, 0, 42), (23, 0, 43), (30, 0, 42), (35, 1, 39)]
    for sx, dir_x, y_hit in stream_specs:
        px(img, sx, 26, glass[6])  # spout lip gleam
        for y in range(27, y_hit):
            wx = sx + (dir_x if y >= 33 else 0)
            c = white[6] if ((y + sx) % 4 == 0) else (glass[6] if (y % 2 == 0) else glass[4])
            px(img, wx, y, c)
        hx = sx + dir_x
        px(img, hx - 1, y_hit, glass[6])
        px(img, hx, y_hit, white[6])
        px(img, hx + 1, y_hit, glass[6])

    # --- TOP FOUNTAIN JET PLUME (y=2..10) ---
    vline(img, 23, 2, 10, white[6])
    vline(img, 24, 3, 10, glass[6])
    vline(img, 22, 5, 10, glass[5])
    vline(img, 25, 5, 10, glass[5])
    for dx, dy, col in [(-3, 5, white[6]), (-4, 7, glass[5]), (3, 5, white[6]), (4, 7, glass[5]), (-2, 3, glass[6]), (2, 3, white[6])]:
        px(img, 23 + dx, dy, col)

    return img


# ---------------------------------------------------------------------------
# 3. mc-in-r13-jumbo-hosp-surgical-rig (48x64) — 수술대·무영등 세트(3x3)
# ---------------------------------------------------------------------------

def draw_surgical_rig() -> Image.Image:
    img = new_canvas(3, 4)  # 48x64
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    blue = P["blue"]
    teal = P["teal"]
    glass = P["glass"]
    asph = P["asphalt"]
    red = P["red"]
    org = P["orange"]
    green = P["green"]

    # Grounded shadows
    fill_ellipse(img, 23.0, 58.5, 13.8, 3.6, lambda *_: kuro[0])
    fill_ellipse(img, 40.5, 58.8, 5.8, 2.0, lambda *_: kuro[0])

    # --- HEAVY ELECTRO-HYDRAULIC STEEL BASE & TELESCOPING COLUMN ---
    for y in range(54, 60):
        for x in range(11, 35):
            if x in (11, 34) and y in (54, 59):
                continue
            if x in (11, 34) or y in (54, 59):
                px(img, x, y, steel[1])
            elif y in (55, 56):
                px(img, x, y, steel[5] if x < 24 else steel[4])
            elif y == 57:
                px(img, x, y, white[5] if x < 24 else steel[5])
            else:
                px(img, x, y, steel[2])
    px(img, 15, 56, org[4])
    px(img, 16, 56, org[5])
    px(img, 18, 56, green[4])
    px(img, 19, 56, green[3])
    for cx_w in (13, 32):
        px(img, cx_w, 60, kuro[1])
        px(img, cx_w + 1, 60, steel[3])

    # Accordion-bellows hydraulic central column (x=19..26, y=46..55)
    for y in range(46, 56):
        rib = (y % 2 == 0)
        for x in range(19, 27):
            if x in (19, 26):
                px(img, x, y, kuro[0])
            elif rib:
                px(img, x, y, kuro[3] if x < 23 else kuro[2])
            else:
                px(img, x, y, kuro[1])

    # --- OPERATING TABLE WITH BLUE SURGICAL DRAPE & ARMBOARD ---
    # Articulated black padded headrest cushion connected via chrome twin-hinge (x=3..9, y=30..37)
    hline(img, 7, 10, 33, steel[5])
    hline(img, 7, 10, 34, steel[2])
    for y in range(30, 37):
        for x in range(3, 8):
            if x in (3, 7) and y in (30, 36):
                continue
            if x in (3, 7) or y in (30, 36):
                px(img, x, y, kuro[0])
            elif y in (31, 32):
                px(img, x, y, asph[4] if x < 6 else asph[3])
            elif y == 33:
                px(img, x, y, asph[5])
            else:
                px(img, x, y, asph[2])

    # Stainless accessory side rail peeking below front drape
    hline(img, 10, 34, 47, steel[4])
    hline(img, 10, 34, 48, steel[1])

    # Main 3/4 Draped Surgical Table Bed (x=8..36, y=27..47)
    for y in range(27, 48):
        for x in range(8, 37):
            skirt_bottom = 46 + (x % 3 == 1)
            if y > skirt_bottom:
                continue
            if x in (8, 36) or y == 27 or y == skirt_bottom:
                px(img, x, y, blue[0] if (x == 36 or y == skirt_bottom) else blue[1])
            elif 28 <= y <= 40:
                dist_light = math.hypot((x - 22) * 0.7, (y - 34) * 1.2)
                if dist_light < 6.0:
                    c = blue[5]
                elif dist_light < 10.0:
                    c = blue[4]
                else:
                    c = blue[3] if x < 31 else blue[2]
                if x in (13, 31) and 29 <= y <= 39:
                    c = blue[2]
                px(img, x, y, c)
            elif y == 41:
                px(img, x, y, glass[6] if 15 <= x <= 28 else blue[5])
            else:
                pleat = x % 4
                if pleat == 0:
                    c = blue[1]
                elif pleat in (1, 2):
                    c = blue[3] if x < 28 else blue[2]
                else:
                    c = blue[2]
                px(img, x, y, c)

    # Sterile Teal Fenestrated Surgical Field Drape (layered folded surgical linen + sterile window)
    for y in range(29, 40):
        for x in range(15, 30):
            if x in (15, 29) or y in (29, 39):
                px(img, x, y, teal[1])
            elif x == 16 or y == 30:
                px(img, x, y, teal[5])  # crisp folded sterile towel highlight
            elif 19 <= x <= 25 and 33 <= y <= 36:
                # Recessed fenestration window: bright lit surgical pad + stainless retractor & suture detail
                if x in (19, 25) or y in (33, 36):
                    px(img, x, y, teal[2])
                else:
                    px(img, x, y, cw[5])
            else:
                px(img, x, y, teal[4] if (y < 35 and x < 26) else teal[3])
    # Stainless hemostat clamps & red surgical incision/gauze accent inside fenestration
    px(img, 20, 34, steel[5])
    px(img, 24, 35, steel[5])
    hline(img, 21, 23, 34, red[3])
    px(img, 22, 35, red[4])

    # Lateral Padded Arm-Board with Restraint Strap (팔 받침, x=1..12, y=38..45)
    hline(img, 9, 11, 43, steel[4])  # chrome rail clamp
    for y in range(38, 44):
        shift = (41 - y) // 2
        x0, x1 = 2 + max(0, shift), 11 + max(0, shift)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y in (38, 43):
                px(img, x, y, blue[0])
            elif x in (x0 + 3, x0 + 4):
                px(img, x, y, asph[2])  # dark velcro arm strap
            elif y <= 41:
                px(img, x, y, blue[4] if x < x1 - 1 else blue[3])
            else:
                px(img, x, y, blue[5])

    # --- CANTILEVERED STAINLESS MAYO INSTRUMENT STAND (기구 필드, x=33..46, y=35..59) ---
    vline(img, 43, 42, 58, steel[5])
    vline(img, 44, 42, 58, steel[2])
    hline(img, 36, 45, 58, steel[4])
    hline(img, 36, 45, 59, steel[1])
    for y in range(35, 44):
        for x in range(33, 46):
            if x in (33, 45) or y in (35, 43):
                px(img, x, y, steel[1] if (x == 45 or y == 43) else steel[3])
            elif y == 42:
                px(img, x, y, steel[5])
            elif x in (34, 44) or y == 36:
                px(img, x, y, steel[6] if y == 36 else steel[4])
            else:
                px(img, x, y, teal[3] if y < 40 else teal[2])
    for ix in (36, 38, 40):
        vline(img, ix, 37, 40, white[6])
        px(img, ix, 40, steel[4])
    px(img, 42, 38, white[6])
    px(img, 42, 39, red[4])
    px(img, 43, 39, red[3])

    # --- CEILING MOUNT BOOM & TWIN ARTICULATED LED SHADOWLESS LAMPS (y=1..21) ---
    fill_ellipse(
        img, 23.5, 2.5, 5.0, 1.8,
        lambda x, y, nx, ny, d2: steel[1] if d2 > 0.72 else (cw[5] if nx < 0 else cw[3]),
    )
    for y in range(3, 8):
        for x in range(21, 27):
            px(img, x, y, steel[1] if x in (21, 26) else (cw[4] if x < 24 else steel[3]))

    for dx in range(11):
        ax, ay = 21 - dx, 6 + (dx // 4)
        px(img, ax, ay - 1, steel[2])
        px(img, ax, ay, cw[5])
        px(img, ax, ay + 1, steel[3])
    for y in range(8, 12):
        px(img, 10, y, steel[2])
        px(img, 11, y, cw[4])
        px(img, 12, y, steel[2])

    for dx in range(11):
        ax, ay = 26 + dx, 6 + (dx // 4)
        px(img, ax, ay - 1, steel[2])
        px(img, ax, ay, cw[4])
        px(img, ax, ay + 1, steel[2])
    for y in range(8, 13):
        px(img, 35, y, steel[2])
        px(img, 36, y, cw[4])
        px(img, 37, y, steel[1])

    # Left Primary Petal-Array LED Shadowless Lamp Head (x=4..19, y=11..20)
    fill_ellipse(
        img, 11.5, 15.2, 7.8, 4.5,
        lambda x, y, nx, ny, d2: (
            steel[1] if d2 > 0.82 else (
                (cw[5] if nx < 0.1 else cw[3]) if ny < -0.15 else (
                    white[6] if ((x + y) % 2 == 0 and d2 < 0.62) else glass[6]
                )
            )
        ),
    )
    hline(img, 10, 13, 11, steel[4])
    px(img, 11, 17, teal[3])
    px(img, 12, 17, teal[2])
    px(img, 11, 18, teal[4])
    px(img, 12, 18, teal[2])

    # Right Secondary Satellite LED Shadowless Lamp Head (x=29..43, y=12..21)
    fill_ellipse(
        img, 36.0, 16.5, 6.8, 4.0,
        lambda x, y, nx, ny, d2: (
            steel[1] if d2 > 0.80 else (
                (cw[5] if nx < 0.0 else cw[3]) if ny < -0.10 else (
                    white[6] if ((x + y) % 2 == 0 and d2 < 0.58) else glass[5]
                )
            )
        ),
    )
    hline(img, 35, 37, 12, steel[3])
    px(img, 36, 18, teal[3])
    px(img, 36, 19, teal[2])

    return img


# ---------------------------------------------------------------------------
# 4. mc-in-r13-jumbo-mart-promo-pyramid (48x64) — 특판 피라미드 아일랜드(3x3)
# ---------------------------------------------------------------------------

def draw_mart_promo_pyramid() -> Image.Image:
    img = new_canvas(3, 4)  # 48x64
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cha = P["cha"]
    wood = P["wood"]
    red = P["red"]
    org = P["orange"]
    blue = P["blue"]
    green = P["green"]
    teal = P["teal"]

    cx = 23.5
    fill_ellipse(img, cx + 1.0, 51.5, 21.8, 10.2, lambda *_: kuro[0])

    # --- TIER 1: WIDE CIRCULAR OAK ISLAND BASE (x=2..45, y=37..60) ---
    rx1, ry1, cy1 = 21.0, 8.8, 45.5
    for x in range(2, 46):
        ys = [y for y in range(36, 55) if ((x - cx) / rx1) ** 2 + ((y - cy1) / ry1) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        y_end = yb + 9
        nx = (x - cx) / rx1
        c_slat = cha[4] if nx < -0.45 else (cha[5] if nx < 0.25 else (cha[3] if nx < 0.65 else cha[2]))

        for y in range(yb + 1, y_end + 1):
            dy = y - yb
            if x in (2, 45) or dy == 9:
                px(img, x, y, wood[0])
            elif dy == 1:
                if 9 <= x <= 38 and (x % 8 not in (0, 7)):
                    px(img, x, y, white[6] if (x % 8 != 1) else org[4])
                else:
                    px(img, x, y, wood[1])
            elif dy >= 7:
                px(img, x, y, kuro[2] if (dy == 7 and nx < 0.2) else kuro[1])
            else:
                px(img, x, y, wood[1] if (x % 3 == 0) else c_slat)

    fill_ellipse(
        img, cx, cy1, rx1, ry1,
        lambda x, y, nx, ny, d2: (
            wood[1] if d2 > 0.90 else (
                cha[7] if (d2 > 0.78 and ny > 0.2 and nx < 0.3) else (
                    cha[6] if (nx < 0.2 and (y % 3 != 0)) else cha[4]
                )
            )
        ),
    )

    def draw_carton(bx: int, by: int, bw: int, bh: int, ramp: list) -> None:
        for y in range(by, by + bh):
            for x in range(bx, bx + bw):
                if x in (bx, bx + bw - 1) or y in (by, by + bh - 1):
                    px(img, x, y, ramp[0])
                elif y <= by + 2:
                    px(img, x, y, ramp[4] if x < bx + bw - 2 else ramp[3])
                elif y == by + 3:
                    px(img, x, y, ramp[5])
                else:
                    px(img, x, y, ramp[3] if x < bx + bw - 2 else ramp[2])
        if bw >= 6 and bh >= 7:
            hline(img, bx + 2, bx + bw - 3, by + 5, white[6])
            px(img, bx + 2, by + 4, org[4])

    # Back & side cartons on Tier 1
    draw_carton(4, 37, 6, 8, blue)
    draw_carton(37, 37, 6, 8, green)
    draw_carton(4, 40, 6, 8, org)
    draw_carton(37, 40, 6, 8, teal)

    # --- TIER 2: MIDDLE CIRCULAR OAK RISER (x=8..39, y=27..41) ---
    rx2, ry2, cy2 = 15.0, 6.0, 34.0
    for x in range(8, 40):
        ys = [y for y in range(27, 41) if ((x - cx) / rx2) ** 2 + ((y - cy2) / ry2) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        for dy in range(1, 5):
            px(img, x, yb + dy, wood[0] if (dy == 4 or x in (8, 39)) else (cha[4] if x < 26 else cha[2]))

    fill_ellipse(
        img, cx, cy2, rx2, ry2,
        lambda x, y, nx, ny, d2: wood[1] if d2 > 0.88 else (cha[6] if nx < 0.25 else cha[4]),
    )

    # Abundant front ring of retail cartons around Tier 1
    draw_carton(8, 43, 6, 7, red)
    draw_carton(14, 44, 6, 7, org)
    draw_carton(20, 45, 7, 7, blue)
    draw_carton(27, 44, 6, 7, green)
    draw_carton(33, 43, 6, 7, red)

    def draw_can(cx0: int, cy0: int, ramp: list) -> None:
        hline(img, cx0 + 1, cx0 + 2, cy0, white[6])
        px(img, cx0, cy0 + 1, steel[4])
        px(img, cx0 + 1, cy0 + 1, steel[6])
        px(img, cx0 + 2, cy0 + 1, steel[5])
        px(img, cx0 + 3, cy0 + 1, steel[2])
        for dy in (2, 3):
            px(img, cx0, cy0 + dy, ramp[1])
            px(img, cx0 + 1, cy0 + dy, ramp[4] if dy == 2 else white[6])
            px(img, cx0 + 2, cy0 + dy, ramp[3])
            px(img, cx0 + 3, cy0 + dy, ramp[0])
        hline(img, cx0 + 1, cx0 + 2, cy0 + 4, ramp[0])

    for cx_c, rmp in [(9, red), (13, org), (31, teal), (35, blue)]:
        draw_can(cx_c, 28, rmp)

    # --- TIER 3: TOP WOOD DISK & TIGHT CAN PYRAMID (x=14..33, y=14..29) ---
    rx3, ry3, cy3 = 9.5, 3.8, 25.0
    for x in range(14, 34):
        ys = [y for y in range(20, 30) if ((x - cx) / rx3) ** 2 + ((y - cy3) / ry3) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        for dy in range(1, 4):
            px(img, x, yb + dy, wood[0] if (dy == 3 or x in (14, 33)) else (cha[4] if x < 25 else cha[2]))
    fill_ellipse(
        img, cx, cy3, rx3, ry3,
        lambda x, y, nx, ny, d2: wood[1] if d2 > 0.85 else (cha[6] if nx < 0.25 else cha[4]),
    )

    # Dense ring of cans on Tier 2
    tier2_front_cans = [
        (10, 31, org), (14, 32, red), (18, 33, blue),
        (22, 33, green), (26, 33, teal), (30, 32, org), (34, 31, red),
    ]
    for cx_c, cy_c, rmp in tier2_front_cans:
        draw_can(cx_c, cy_c, rmp)

    # Tight 3-row Can Pyramid on Tier 3
    for cx_c, rmp in [(15, red), (19, org), (23, red), (27, org), (30, red)]:
        draw_can(cx_c, 21, rmp)
    for cx_c, rmp in [(17, org), (21, red), (25, org), (28, red)]:
        draw_can(cx_c, 17, rmp)
    for cx_c, rmp in [(19, red), (24, org)]:
        draw_can(cx_c, 14, rmp)

    # --- CHROME POLE & JAGGED RED "SALE" STARBURST SIGN (y=1..15) ---
    vline(img, 23, 11, 17, white[6])
    vline(img, 24, 11, 17, steel[3])

    for y in range(1, 14):
        for x in range(9, 39):
            dx = (x - 23.5) / 14.0
            dy = (y - 7.0) / 6.2
            ang = math.atan2(dy, dx)
            r = math.hypot(dx, dy)
            spike = 0.82 + 0.20 * abs(math.cos(ang * 6.0))
            if r <= spike:
                if r > spike - 0.14:
                    px(img, x, y, red[0] if dy > 0.2 else org[5])
                elif r > spike - 0.24:
                    px(img, x, y, org[4] if dy < 0 else red[4])
                else:
                    px(img, x, y, red[3] if dy < 0.2 else red[2])

    glyphs = {
        "S": ["111", "100", "111", "001", "111"],
        "A": ["111", "101", "111", "101", "101"],
        "L": ["100", "100", "100", "100", "111"],
        "E": ["111", "100", "110", "100", "111"],
    }
    gx = 16
    for ch in "SALE":
        for ry, row in enumerate(glyphs[ch]):
            for rx_i, bit in enumerate(row):
                if bit == "1":
                    px(img, gx + rx_i, 6 + ry, red[0])
                    px(img, gx + rx_i, 5 + ry, white[6])
        gx += 4

    return img


# ---------------------------------------------------------------------------
# 5. mc-in-r13-jumbo-rest-banquet-round (48x64) — 원형 연회 테이블(3x3)
# ---------------------------------------------------------------------------

def draw_banquet_round() -> Image.Image:
    img = new_canvas(3, 4)  # 48x64
    kuro = P["kuro"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    red = P["red"]
    pink = P["pink"]
    org = P["orange"]
    cha = P["cha"]
    green = P["green"]
    fol = P["foliage"]
    steel = P["steel"]
    wood = P["wood"]

    cx = 23.5
    fill_ellipse(img, cx + 0.8, 51.5, 21.5, 10.0, lambda *_: kuro[0])

    # --- TUCKED CRIMSON & GILDED BANQUET CHAIRS (Framing 8-person round table) ---
    def draw_back_chair(x0: int, y0: int) -> None:
        for dy in range(9):
            for dx in range(7):
                if dy == 0 and dx in (0, 6):
                    continue
                x, y = x0 + dx, y0 + dy
                if dx in (0, 6) or dy == 0:
                    px(img, x, y, cha[6] if dy < 3 else cha[4])
                elif dy == 1:
                    px(img, x, y, wood[1])
                else:
                    px(img, x, y, red[4] if (dx < 4 and dy < 5) else red[2])

    draw_back_chair(20, 8)
    draw_back_chair(9, 11)
    draw_back_chair(31, 11)

    for side in (-1, 1):
        bx = 3 if side == -1 else 39
        for y in range(21, 39):
            for dx in range(6):
                x = bx + dx
                if y == 21 or dx in (0, 5):
                    px(img, x, y, cha[5] if y < 28 else wood[1])
                elif y < 31:
                    px(img, x, y, red[3] if side == -1 else red[2])
                else:
                    px(img, x, y, wood[1] if dx in (1, 4) else kuro[0])
        fx = 4 if side == -1 else 39
        for y in range(38, 53):
            for dx in range(5):
                x = fx + dx
                if y < 46:
                    px(img, x, y, cha[5] if (y == 38 or dx in (0, 4)) else red[2])
                elif dx in (0, 4):
                    px(img, x, y, wood[1])

    # --- FLOOR-LENGTH PLEATED WHITE TABLECLOTH SKIRT (x=6..41, y=28..59) ---
    rx_t, ry_t, cy_t = 17.5, 11.5, 28.0
    for x in range(6, 42):
        ys = [y for y in range(16, 42) if ((x - cx) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        wave = (x % 4 == 1) - (x % 5 == 0)
        y_hem = min(59, yb + 19 + wave)
        nx = (x - cx) / rx_t
        pleat = x % 4

        for y in range(yb + 1, y_hem + 1):
            if x in (6, 41) or y == y_hem:
                px(img, x, y, cw[0])
            elif y == yb + 1:
                px(img, x, y, cw[3] if nx < 0.3 else cw[2])
            else:
                if nx < -0.35:
                    cols = [cw[2], white[5], white[6], cw[4]]
                elif nx < 0.25:
                    cols = [cw[1], cw[4], white[5], cw[3]]
                else:
                    cols = [cw[0], cw[2], cw[3], cw[1]]
                c = cols[pleat]
                if y == y_hem - 1:
                    c = cw[1] if c in (white[5], white[6], cw[4]) else cw[0]
                px(img, x, y, c)

    # --- 3/4 ROUND WHITE LINEN TABLETOP ---
    def top_cloth(x, y, nx, ny, d2):
        if d2 > 0.91:
            return cw[2] if ny < 0 else white[6]
        if 0.78 < d2 <= 0.84:
            return cw[4]
        return white[6] if (nx + ny < 0.25) else white[5]

    fill_ellipse(img, cx, cy_t, rx_t, ry_t, top_cloth)

    # --- 8 RADIAL PLACE SETTINGS ---
    for i in range(8):
        ang = i * (math.pi / 4.0)
        px_c = int(round(cx + 13.5 * math.cos(ang)))
        py_c = int(round(cy_t + 8.6 * math.sin(ang)))
        for dx in (-1, 0, 1):
            for dy in (-1, 0):
                px(img, px_c + dx, py_c + dy, cw[3] if dx == -1 and dy == 0 else white[6])
        px(img, px_c, py_c - 1, red[3])
        px(img, px_c + 1, py_c - 1, red[4])
        gx = px_c + (2 if math.cos(ang) >= 0 else -2)
        px(img, gx, py_c - 1, glass[6])
        px(img, gx, py_c, steel[4])

    # --- GLASS LAZY SUSAN TURNTABLE (cx=23.5, cy=27.5, rx=9.8, ry=6.2) ---
    fill_ellipse(img, cx, 28.2, 9.8, 6.2, lambda *_: cw[2])
    fill_ellipse(
        img, cx, 27.3, 9.8, 6.2,
        lambda x, y, nx, ny, d2: (
            white[6] if (d2 > 0.82 and nx < 0.3) else (
                glass[5] if d2 > 0.82 else (glass[6] if (x - y) % 5 == 0 else glass[5])
            )
        ),
    )

    # 4 Banquet Feast Dishes on Crisp Porcelain Platters:
    # 1) Steamed fish platter (left)
    hline(img, 15, 19, 27, white[6])
    hline(img, 16, 18, 26, steel[3])
    px(img, 17, 26, green[4])
    # 2) Golden roast duck platter (front-left)
    hline(img, 17, 21, 31, white[6])
    hline(img, 18, 20, 30, org[4])
    px(img, 19, 29, org[5])
    # 3) Jade greens & dim sum dish (back-right)
    hline(img, 27, 31, 26, white[6])
    hline(img, 28, 30, 25, green[4])
    px(img, 29, 24, green[3])
    # 4) Crimson sweet-sour shrimp platter (front-right)
    hline(img, 26, 30, 31, white[6])
    hline(img, 27, 29, 30, red[4])
    px(img, 28, 29, org[5])

    # --- TALL FLORAL CENTERPIECE IN FLARED CRYSTAL/GOLD TRUMPET VASE (높은 꽃장식) ---
    # Flared gold pedestal base + slim crystal-gold trumpet stem + upper bowl (y=17..28)
    hline(img, 22, 25, 28, cha[4])
    hline(img, 22, 25, 27, org[5])
    for y in range(19, 27):
        px(img, 23, y, glass[6] if y in (21, 22, 23) else cha[7])
        px(img, 24, y, glass[4] if y in (21, 22, 23) else cha[4])
    hline(img, 21, 26, 18, cha[6])

    # Airy multi-bloom floral bouquet (roses, pink peonies, white lilies + delicate leaves — NO Christmas-tree cone!)
    # Trailing green leaves framing the lower & side edges
    leaf_pts = [
        (18, 16, fol[3]), (19, 17, fol[4]), (20, 17, fol[2]),
        (27, 17, fol[2]), (28, 17, fol[3]), (29, 16, fol[2]),
        (18, 13, fol[4]), (29, 13, fol[3]), (20, 9, fol[4]),
        (27, 9, fol[3]), (23, 7, fol[4]), (24, 15, fol[2]),
        (22, 16, fol[3]), (25, 16, fol[1]), (21, 12, fol[2]), (26, 12, fol[2]),
    ]
    for lx, ly, lc in leaf_pts:
        px(img, lx, ly, lc)

    # Plump clustered flower heads (2x2 & 3x2 blossoms in crimson, blush-pink, ivory-white, and gold)
    def draw_bloom(bx: int, by: int, c_hi: tuple, c_mid: tuple, c_lo: tuple) -> None:
        px(img, bx, by, c_hi)
        px(img, bx + 1, by, c_mid)
        px(img, bx, by + 1, c_mid)
        px(img, bx + 1, by + 1, c_lo)

    draw_bloom(22, 8, white[6], pink[5], pink[4])    # Top white-blush lily
    draw_bloom(19, 11, pink[5], pink[4], pink[3])    # Left pink peony
    draw_bloom(26, 10, red[5], red[4], red[2])       # Right crimson rose
    draw_bloom(22, 11, red[5], red[4], red[3])       # Center crimson rose
    draw_bloom(24, 13, white[6], cw[5], cw[3])       # Lower-right white rose
    draw_bloom(20, 14, org[5], org[4], red[3])       # Lower-left coral-amber bloom
    px(img, 23, 6, white[6])                         # Tallest lily bud tip
    px(img, 24, 7, pink[5])

    return img


# ---------------------------------------------------------------------------
# 6. mc-in-r13-jumbo-lobby-tree-bench (48x80) — 올리브나무 원형 벤치(3x3, h=5!)
# ---------------------------------------------------------------------------

def draw_lobby_tree_bench() -> Image.Image:
    img = new_canvas(3, 5)  # 48x80
    kuro = P["kuro"]
    stone = P["stone"]
    steel = P["steel"]
    cha = P["cha"]
    wood = P["wood"]
    cedar = P["cedar"]
    soil = P["soil"]
    org = P["orange"]
    white = P["white"]
    moss = P["moss"]
    mid = P["midori"]
    fol = P["foliage"]
    brick = P["brick"]

    cx = 23.5
    cy_bench = 60.5

    # Grounded circular shadow
    fill_ellipse(img, cx + 1.0, 68.0, 21.8, 9.8, lambda *_: kuro[0])

    # --- RECESSED DARK ARCHITECTURAL STEEL BENCH LEGS & APRON ---
    rx_o, ry_o = 21.2, 10.2
    for x in range(2, 46):
        ys = [y for y in range(49, 72) if ((x - cx) / rx_o) ** 2 + ((y - cy_bench) / ry_o) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        nx = (x - cx) / rx_o
        for dy in range(1, 8):
            y = yb + dy
            if dy <= 4:
                if x in (2, 45) or dy == 4:
                    px(img, x, y, wood[0])
                elif dy == 1:
                    px(img, x, y, cha[7] if nx < 0.25 else cha[5])
                else:
                    px(img, x, y, cha[5] if nx < -0.15 else (cha[4] if nx < 0.35 else cha[2]))
            else:
                is_leg = (7 <= x <= 10) or (17 <= x <= 20) or (27 <= x <= 30) or (37 <= x <= 40)
                if is_leg:
                    px(img, x, y, steel[3] if (x % 3 == 0) else steel[1])
                elif dy == 5 and 8 <= x <= 39:
                    px(img, x, y, kuro[0])

    # --- 3/4 WRAP-AROUND CIRCULAR OAK SLAT BENCH SEAT ---
    def oak_bench_seat(x, y, nx, ny, d2):
        if d2 > 0.91:
            return wood[1] if ny < 0 else wood[2]
        r = math.sqrt(d2)
        if abs(r - 0.78) < 0.045 or abs(r - 0.62) < 0.045:
            return wood[1]
        ang_idx = int((math.atan2(ny, nx) + math.pi) * 4.5)
        if abs((math.atan2(ny, nx) + math.pi) * 4.5 - ang_idx) < 0.06:
            return cha[3]
        if nx + ny < -0.2:
            return cha[6]
        if nx < 0.3:
            return cha[5]
        return cha[4]

    fill_ellipse(img, cx, cy_bench, rx_o, ry_o, oak_bench_seat)

    # --- INNER RAISED CARVED STONE PLANTER DRUM (x=9..38, y=46..63) ---
    rx_p, ry_p, cy_p = 13.8, 6.4, 53.5
    for x in range(9, 39):
        ys = [y for y in range(46, 61) if ((x - cx) / rx_p) ** 2 + ((y - cy_p) / ry_p) ** 2 <= 1.0]
        if not ys:
            continue
        yb = max(ys)
        nx = (x - cx) / rx_p
        for dy in range(1, 7):
            y = yb + dy
            if x in (9, 38) or dy == 6:
                px(img, x, y, stone[1])
            elif dy == 1:
                px(img, x, y, stone[2])
            else:
                c = stone[5] if nx < -0.2 else (stone[4] if nx < 0.35 else stone[2])
                if x % 6 == 0:
                    c = stone[2] if nx < 0.35 else stone[1]
                px(img, x, y, c)

    fill_ellipse(
        img, cx, cy_p, rx_p, ry_p,
        lambda x, y, nx, ny, d2: (
            stone[1] if d2 > 0.86 else (stone[6] if (nx < 0.25 and ny > -0.2) else stone[4])
        ),
    )

    fill_ellipse(
        img, cx, cy_p + 0.3, 11.4, 4.7,
        lambda x, y, nx, ny, d2: (
            stone[1] if y < 50 else (
                soil[2] if ((x * 3 + y * 5) % 7 == 0) else (soil[1] if (x + y) % 2 == 0 else soil[0])
            )
        ),
    )

    # --- 3 RECESSED LANDSCAPE UPLIGHTS IN SOIL ---
    uplights = [(15, 54), (24, 56), (32, 54)]
    for ux, uy in uplights:
        for dx in (-2, -1, 0, 1, 2):
            for dy in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 2:
                    px(img, ux + dx, uy + dy, soil[3])
        hline(img, ux - 1, ux + 1, uy, steel[4])
        px(img, ux, uy, white[6])
        px(img, ux, uy - 1, org[5])
        px(img, ux - 1, uy - 1, org[4])
        px(img, ux + 1, uy - 1, org[4])

    # --- GNARLED SCULPTED MEDITERRANEAN OLIVE TRUNK & BOUGHS ---
    for y in range(38, 55):
        twist = int(round(1.2 * math.sin((y - 38) * 0.42)))
        w_half = 3 + max(0, (y - 49) // 2)
        cx_t = 23 + twist
        for x in range(cx_t - w_half, cx_t + w_half + 1):
            if x in (cx_t - w_half, cx_t + w_half):
                px(img, x, y, wood[0] if y < 51 else soil[1])
            else:
                furrow = ((x + twist) % 3 == 0)
                if y >= 48:
                    c = org[4] if (not furrow and x in (cx_t - 1, cx_t + 1)) else (cha[5] if not furrow else wood[2])
                elif y >= 43:
                    c = cha[4] if not furrow else wood[2]
                else:
                    c = cedar[4] if (x < cx_t and not furrow) else (wood[3] if not furrow else wood[1])
                px(img, x, y, c)

    boughs = [
        (22, 40, 9, 27),
        (23, 39, 18, 24),
        (24, 39, 29, 23),
        (25, 40, 38, 28),
    ]
    for x0, y0, x1, y1 in boughs:
        line(img, x0, y0, x1, y1, wood[2])
        line(img, x0 - 1, y0, x1 - 1, y1, cedar[4])
        line(img, x0 + 1, y0, x1 + 1, y1, wood[0])

    # --- WIDE ROOF-LIKE SOARING OLIVE CANOPY (Cluster-Clump Pixel Grammar, x=2..45, y=3..37) ---
    clusters = [
        # Wide lower umbrella eaves (spanning full 44px width like a roof!)
        (8.5, 28.0, 7.5, 6.0, -1),
        (39.0, 28.5, 7.5, 6.0, -1),
        (23.5, 30.0, 10.5, 5.8, -1),
        # Broad mid-canopy bough crowns
        (7.5, 21.0, 6.8, 6.2, 0),
        (16.0, 20.5, 8.8, 7.2, 0),
        (31.5, 21.0, 8.8, 7.2, 0),
        (40.0, 21.5, 6.8, 6.2, 0),
        (23.8, 19.5, 9.8, 7.5, 0),
        # Sunlit upper roof domes
        (13.0, 13.0, 8.2, 6.8, 1),
        (34.0, 13.5, 8.2, 6.8, 1),
        (23.5, 9.8, 9.5, 7.2, 1),
    ]

    for ccx, ccy, crx, cry, layer in clusters:
        x0 = max(1, int(ccx - crx - 1))
        x1 = min(46, int(ccx + crx + 1))
        y0 = max(2, int(ccy - cry - 1))
        y1 = min(37, int(ccy + cry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - ccx) / crx
                ny = (y - ccy) / cry
                ang = math.atan2(ny, nx)
                scallop = 0.90 + 0.12 * math.sin(ang * 7.0 + ccx)
                d = math.hypot(nx, ny)
                if d > scallop:
                    continue
                if layer == -1 and d > scallop - 0.14 and ((x * 5 + y * 3) % 4 == 0):
                    continue

                # 2-3px organic leaf clump cell index (NO horizontal scanline banding!)
                clump = ((x // 2) * 7 + (y // 2) * 13) % 5

                if d > scallop - 0.13:
                    c = mid[0] if (ny > 0.15 or nx > 0.35) else mid[1]
                elif layer == -1:
                    if ny > 0.35 and 13 <= x <= 34 and clump in (0, 1):
                        c = cha[4]  # warm uplight caught on lowest olive leaves
                    else:
                        c = mid[1] if ny > 0 else mid[2]
                elif layer == 0:
                    if ny < -0.22 and nx < 0.25:
                        c = moss[4] if clump < 3 else mid[4]
                    elif ny < 0.28:
                        c = mid[3] if clump < 3 else moss[3]
                    else:
                        c = mid[1] if clump == 0 else mid[2]
                else:
                    if ny < -0.18 and nx < 0.22:
                        c = moss[5] if clump < 3 else mid[5]
                    elif ny < 0.28 and nx < 0.42:
                        c = moss[4] if clump < 3 else mid[4]
                    else:
                        c = mid[3] if ny < 0.45 else mid[2]
                px(img, x, y, c)

    # Deep interior bough pockets & tiny dark/green Mediterranean olives
    for bx, by in [(17, 25), (18, 26), (29, 25), (28, 26), (23, 23), (12, 23), (35, 24)]:
        px(img, bx, by, mid[0])
    for ox, oy, oc in [
        (11, 15, brick[0]), (16, 22, fol[4]), (22, 14, brick[0]),
        (30, 16, fol[4]), (35, 20, brick[0]), (25, 27, brick[0]), (8, 23, fol[4]),
    ]:
        px(img, ox, oy, oc)

    return img


# ---------------------------------------------------------------------------
# 7. mc-in-r13-jumbo-arcade-airhockey (64x64) — 4인용 에어하키(4x3)
# ---------------------------------------------------------------------------

def draw_arcade_airhockey() -> Image.Image:
    img = new_canvas(4, 4)  # 64x64
    kuro = P["kuro"]
    steel = P["steel"]
    white = P["white"]
    cw = P["coolwhite"]
    red = P["red"]
    blue = P["blue"]
    navy = P["navy"]
    glass = P["glass"]
    teal = P["teal"]
    org = P["orange"]

    x0, x1, y0, y1, cut = 4, 59, 13, 45, 7

    def in_oct(x: int, y: int, xa: int, xb: int, ya: int, yb: int, c: int) -> bool:
        if not (xa <= x <= xb and ya <= y <= yb):
            return False
        if (x - xa) + (y - ya) < c:
            return False
        if (xb - x) + (y - ya) < c:
            return False
        if (x - xa) + (yb - y) < c:
            return False
        if (xb - x) + (yb - y) < c:
            return False
        return True

    # Open-underneath grounded floor shadow pads under feet + subtle central floor shadow ring
    leg_spans = [(7, 12, 59), (18, 23, 61), (40, 45, 61), (51, 56, 59)]
    for lx0, lx1, ly1 in leg_spans:
        for y in range(ly1 - 1, ly1 + 2):
            hline(img, lx0 - 1, lx1 + 2, y, kuro[0])
    # Connecting grounded cast shadow strip on floor (leaves air gap y=54..57 visible between legs!)
    for y in range(58, 62):
        hline(img, 10, 54, y, kuro[0])

    # --- 4 STURDY ARCADE PEDESTAL LEGS WITH CHROME LEVELERS (y=50..61) ---
    for lx0, lx1, ly1 in leg_spans:
        for y in range(50, ly1 + 1):
            for x in range(lx0, lx1 + 1):
                if y == ly1:
                    px(img, x, y, steel[2])
                elif y == ly1 - 1:
                    px(img, x, y, steel[5] if x <= (lx0 + lx1) // 2 else steel[3])
                elif x in (lx0, lx1):
                    px(img, x, y, kuro[0])
                else:
                    px(img, x, y, steel[4] if x <= lx0 + 2 else steel[2])

    # --- CHAMFERED FRONT CABINET APRON SKIRT & COIN-OP PANEL (y=40..54) ---
    for x in range(x0, x1 + 1):
        ys = [y for y in range(y0, y1 + 1) if in_oct(x, y, x0, x1, y0, y1, cut)]
        if not ys:
            continue
        yb = max(ys)
        y_end = yb + 9
        is_left_bevel = x < x0 + cut
        is_right_bevel = x > x1 - cut
        for y in range(yb + 1, y_end + 1):
            dy = y - yb
            if x in (x0, x1) or dy == 9:
                px(img, x, y, kuro[0])
            elif dy == 1:
                px(img, x, y, kuro[1])
            elif dy == 3:
                px(img, x, y, glass[6] if not is_right_bevel else blue[4])
            elif dy == 4:
                px(img, x, y, blue[3] if not is_right_bevel else navy[2])
            else:
                if is_left_bevel:
                    px(img, x, y, navy[3])
                elif is_right_bevel:
                    px(img, x, y, navy[1])
                else:
                    px(img, x, y, navy[2] if dy < 7 else kuro[2])

    # Coin mech door & puck-return pocket
    for y in range(47, 54):
        for x in range(18, 25):
            px(img, x, y, kuro[0] if (x in (18, 24) or y in (47, 53)) else steel[3])
    px(img, 20, 49, red[4])
    px(img, 22, 49, red[4])
    for y in range(49, 53):
        for x in range(29, 35):
            px(img, x, y, steel[3] if y == 52 else kuro[0])

    # --- 3/4 OCTAGONAL RINK TOP: RED BUMPERS, CHROME CORNERS & WHITE AIR FIELD ---
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if not in_oct(x, y, x0, x1, y0, y1, cut):
                continue
            inside_rail = in_oct(x, y, x0 + 4, x1 - 4, y0 + 4, y1 - 4, cut - 2)
            if not inside_rail:
                on_outer = not in_oct(x, y, x0 + 1, x1 - 1, y0 + 1, y1 - 1, cut)
                is_corner = (
                    (x < x0 + cut + 2 and y < y0 + cut + 2)
                    or (x > x1 - cut - 2 and y < y0 + cut + 2)
                    or (x < x0 + cut + 2 and y > y1 - cut - 2)
                    or (x > x1 - cut - 2 and y > y1 - cut - 2)
                )
                if on_outer:
                    px(img, x, y, kuro[1] if not is_corner else steel[1])
                elif is_corner:
                    px(img, x, y, steel[6] if (x + y < 60) else steel[4])
                else:
                    inner_edge = not in_oct(x, y, x0 + 3, x1 - 3, y0 + 3, y1 - 3, cut - 1)
                    if y == y1 - 1:
                        px(img, x, y, red[5])
                    elif inner_edge:
                        px(img, x, y, red[4] if (x < 45 and y < 38) else red[3])
                    else:
                        px(img, x, y, red[1] if y > y0 + 2 else red[3])
            else:
                if y == y0 + 4 or x == x0 + 4:
                    px(img, x, y, cw[2])
                elif (x % 3 == 0) and (y % 3 == 0):
                    px(img, x, y, cw[3])
                else:
                    px(img, x, y, white[6] if (x + y < 78) else cw[5])

    # Rink blue lines & center face-off circle
    hline(img, 24, 39, 20, blue[4])
    vline(img, 24, 17, 20, blue[4])
    vline(img, 39, 17, 20, blue[4])

    hline(img, 24, 39, 38, blue[4])
    vline(img, 24, 38, 41, blue[4])
    vline(img, 39, 38, 41, blue[4])

    vline(img, 12, 24, 34, blue[4])
    hline(img, 8, 12, 24, blue[4])
    hline(img, 8, 12, 34, blue[4])

    vline(img, 51, 24, 34, blue[4])
    hline(img, 51, 55, 24, blue[4])
    hline(img, 51, 55, 34, blue[4])

    fill_ellipse(
        img, 31.5, 29.0, 6.2, 4.5,
        lambda x, y, nx, ny, d2: blue[3] if 0.68 <= d2 <= 1.0 else None,
    )
    px(img, 31, 29, red[3])
    px(img, 32, 29, red[3])

    # 4 Recessed Goal Slots (N, S, W, E)
    for y in range(13, 17):
        for x in range(25, 39):
            if y == 13 or x in (25, 38):
                px(img, x, y, steel[4])
            elif y == 14:
                px(img, x, y, steel[5] if x % 4 != 0 else teal[4])
            else:
                px(img, x, y, kuro[0])

    for y in range(42, 46):
        for x in range(25, 39):
            if y == 42:
                px(img, x, y, kuro[0])
            elif y == 43:
                px(img, x, y, white[5] if x not in (25, 38) else steel[2])
            elif y == 44:
                px(img, x, y, steel[4] if x not in (25, 38) else steel[1])
            else:
                px(img, x, y, steel[2])

    for y in range(24, 35):
        for x in range(4, 8):
            if x == 4 or y in (24, 34):
                px(img, x, y, steel[3])
            elif x == 5:
                px(img, x, y, steel[5])
            else:
                px(img, x, y, kuro[0])

    for y in range(24, 35):
        for x in range(56, 60):
            if x == 59 or y in (24, 34):
                px(img, x, y, steel[2])
            elif x == 58:
                px(img, x, y, steel[5])
            else:
                px(img, x, y, kuro[0])

    # 4 Player Mallets & Neon Puck
    def draw_mallet(mx: int, my: int, ramp: list) -> None:
        hline(img, mx + 1, mx + 4, my + 3, cw[1])
        for dy in range(3):
            for dx in range(5):
                if dx in (0, 4) and dy in (0, 2):
                    continue
                px(img, mx + dx, my + dy, ramp[1] if dy == 2 else ramp[3])
        px(img, mx + 2, my - 1, ramp[5])
        px(img, mx + 2, my, ramp[4])
        px(img, mx + 3, my, ramp[2])

    draw_mallet(29, 19, red)
    draw_mallet(31, 35, red)
    draw_mallet(12, 27, blue)
    draw_mallet(46, 28, blue)

    px(img, 24, 25, glass[5])
    px(img, 25, 25, glass[6])
    hline(img, 26, 28, 26, org[5])
    hline(img, 26, 28, 27, org[3])
    px(img, 27, 26, white[6])

    # Overhead Electronic Scoreboard Console (x=19..44, y=3..14)
    for sx in (21, 42):
        vline(img, sx, 9, 14, steel[5])
        vline(img, sx + 1, 9, 14, steel[2])

    for y in range(3, 12):
        for x in range(19, 45):
            if x in (19, 44) or y in (3, 11):
                px(img, x, y, kuro[0])
            elif y in (4, 5):
                px(img, x, y, steel[5] if y == 4 else steel[4])
            elif x in (20, 43) or y == 6:
                px(img, x, y, glass[5] if y == 6 else steel[3])
            else:
                px(img, x, y, kuro[0])

    score_cols = [(22, red[4]), (27, glass[6]), (33, teal[5]), (38, org[5])]
    for sx, scol in score_cols:
        px(img, sx, 7, scol)
        px(img, sx + 1, 7, scol)
        px(img, sx + 1, 8, white[6])
        px(img, sx, 9, scol)
        px(img, sx + 1, 9, scol)
    px(img, 31, 8, white[5])

    return img


# ---------------------------------------------------------------------------
# 8. mc-in-r13-jumbo-arcade-racing-twin (64x64) — 2인 레이싱 시뮬레이터(4x3)
# ---------------------------------------------------------------------------

def draw_arcade_racing_twin() -> Image.Image:
    img = new_canvas(4, 4)  # 64x64
    kuro = P["kuro"]
    steel = P["steel"]
    asph = P["asphalt"]
    white = P["white"]
    cw = P["coolwhite"]
    red = P["red"]
    blue = P["blue"]
    green = P["green"]
    org = P["orange"]
    glass = P["glass"]
    teal = P["teal"]
    conc = P["concrete"]

    # Grounded shadows under twin decks & center pod
    for y in range(56, 63):
        for x in range(3, 62):
            if 4 <= x <= 28 or 30 <= x <= 34 or 36 <= x <= 60:
                if y <= 61 or (6 <= x <= 27) or (37 <= x <= 58):
                    px(img, x, y, kuro[0])

    # Structural side pillars connecting marquee canopy down to triple-screen rigs
    for sx0, sx1 in [(4, 6), (25, 27), (36, 38), (57, 59)]:
        for y in range(13, 19):
            for x in range(sx0, sx1 + 1):
                px(img, x, y, kuro[0] if x in (sx0, sx1) else steel[3])

    # --- TOP CHECKERED "RACE" MARQUEE CANOPY (x=3..60, y=2..14) ---
    for y in range(2, 15):
        for x in range(3, 61):
            if x in (3, 60) and y < 5:
                continue
            if x in (3, 60) or y in (2, 14):
                px(img, x, y, kuro[0])
            elif 3 <= y <= 6:
                if x in (16, 47):
                    px(img, x, y, steel[5])
                elif y == 6:
                    px(img, x, y, steel[5])
                else:
                    px(img, x, y, kuro[3] if y <= 4 else kuro[2])
            else:
                if 20 <= x <= 43:
                    if x in (20, 43) or y in (7, 13):
                        px(img, x, y, org[4])
                    else:
                        px(img, x, y, red[3] if y < 11 else red[2])
                else:
                    chk = ((x // 2) + ((y - 7) // 2)) % 2
                    px(img, x, y, (white[6] if 7 < x < 56 else cw[4]) if chk == 0 else kuro[1])

    race_glyphs = {
        "R": ["110", "101", "110", "101", "101"],
        "A": ["010", "101", "111", "101", "101"],
        "C": ["111", "100", "100", "100", "111"],
        "E": ["111", "100", "110", "100", "111"],
    }
    gx = 24
    for ch in "RACE":
        for ry, row in enumerate(race_glyphs[ch]):
            for rx_i, bit in enumerate(row):
                if bit == "1":
                    px(img, gx + rx_i, 8 + ry, white[6] if ry < 3 else org[5])
        gx += 4

    # --- CENTER COIN & LINK POD (x=29..34, y=15..55) ---
    for y in range(15, 56):
        for x in range(29, 35):
            if y < 23:
                px(img, x, y, kuro[1] if x not in (29, 34) else kuro[0])
            elif 23 <= y <= 27:
                if x in (29, 34) or y == 23:
                    px(img, x, y, steel[1])
                elif y == 27:
                    px(img, x, y, white[5])
                else:
                    px(img, x, y, steel[5] if x < 32 else steel[4])
            else:
                if x in (29, 34) or y == 55:
                    px(img, x, y, kuro[0])
                else:
                    px(img, x, y, steel[3] if x < 32 else steel[2])
    hline(img, 31, 32, 25, teal[5])
    px(img, 31, 30, glass[6])
    px(img, 32, 30, glass[5])
    vline(img, 31, 34, 36, red[4])
    vline(img, 32, 34, 36, red[3])
    for y in range(41, 45):
        hline(img, 31, 32, y, kuro[1])

    # --- TWIN COCKPITS ---
    def build_cockpit(ox: int, accent: list, rival_col: tuple) -> None:
        # 1. Triple-Screen Surround Monitor Array
        for x in range(ox, ox + 26):
            if x <= ox + 5:
                y_top = 17 - (x - ox) // 2
                y_bot = 27 - (x - ox) // 3
            elif x >= ox + 20:
                y_top = 15 + (x - (ox + 20)) // 2
                y_bot = 25 + (x - (ox + 20)) // 3
            else:
                y_top, y_bot = 15, 25

            is_bezel_x = x in (ox, ox + 5, ox + 6, ox + 19, ox + 20, ox + 25)
            for y in range(y_top, y_bot + 1):
                if y in (y_top, y_bot) or is_bezel_x:
                    px(img, x, y, kuro[1] if y == y_top else kuro[0])
                else:
                    rel_y = y - y_top
                    mid_x = ox + 12.5
                    road_half = max(1.0, (rel_y - 3) * 1.4)
                    if rel_y <= 3:
                        c = white[6] if ((x + rel_y) % 6 == 0 and rel_y == 2) else blue[4 if rel_y <= 2 else 5]
                    elif rel_y == 4:
                        c = steel[3] if (x % 3 == 0) else teal[3]
                    else:
                        dx_r = abs(x - mid_x)
                        if dx_r <= road_half:
                            c = white[6] if (dx_r < 0.8 and rel_y % 2 == 0) else (conc[2] if rel_y < 7 else conc[1])
                        elif dx_r <= road_half + 1.4:
                            c = red[4] if (rel_y % 2 == 0) else white[6]
                        else:
                            c = green[4] if rel_y < 7 else green[3]
                    px(img, x, y, c)

        hline(img, ox + 12, ox + 13, 21, rival_col)
        hline(img, ox + 11, ox + 14, 22, kuro[0])
        px(img, ox + 12, 22, org[5])

        # 2. Sculpted Dashboard Cowl, Steering Wheel & Shifter
        for y in range(26, 35):
            for x in range(ox + 2, ox + 24):
                if x in (ox + 2, ox + 23) or y == 34:
                    px(img, x, y, kuro[0])
                elif y <= 28:
                    px(img, x, y, accent[4] if (ox + 5 <= x <= ox + 20) else kuro[3])
                else:
                    px(img, x, y, kuro[2] if x < ox + 16 else kuro[1])

        px(img, ox + 11, 29, glass[6])
        px(img, ox + 12, 29, org[5])
        px(img, ox + 14, 29, green[4])

        for dy in range(-2, 3):
            for dx in range(-3, 4):
                d = dx * dx + (dy * 1.2) ** 2
                if 4.0 <= d <= 9.5:
                    col = red[4] if (dy == -2 and dx == 0) else kuro[0]
                    px(img, ox + 12 + dx, 32 + dy, col)
                elif d < 2.2:
                    px(img, ox + 12 + dx, 32 + dy, steel[4])

        vline(img, ox + 19, 30, 33, steel[4])
        px(img, ox + 19, 29, accent[4])

        # 3. Diamond-Plate Cockpit Floor Deck & Brushed Aluminum Pedals
        for y in range(35, 61):
            for x in range(ox + 1, ox + 25):
                if x in (ox + 1, ox + 24) or y == 60:
                    px(img, x, y, kuro[0])
                elif y == 59:
                    if x < ox + 5 or x > ox + 20:
                        px(img, x, y, org[4] if (x % 2 == 0) else kuro[1])
                    else:
                        px(img, x, y, steel[3])
                elif y <= 41:
                    px(img, x, y, asph[0] if (x + y) % 2 == 0 else kuro[1])
                else:
                    px(img, x, y, steel[2] if ((x + y) % 3 == 0) else asph[2])

        for px_i, pw in [(ox + 9, 1), (ox + 12, 2), (ox + 15, 1)]:
            for dx in range(pw):
                vline(img, px_i + dx, 36, 38, steel[5] if dx == 0 else steel[4])
                px(img, px_i + dx, 36, white[5])

        # 4. Sculpted Red Racing Bucket Seat (Contoured headrest, shoulder bolsters & ribbed rear shell!)
        # Visible forward red thigh-cushion bolsters peeking ahead of backrest (y=41..47)
        for y in range(41, 48):
            for x in range(ox + 5, ox + 21):
                if x in (ox + 5, ox + 20) or y == 41:
                    px(img, x, y, red[0])
                else:
                    px(img, x, y, red[4] if x < ox + 13 else red[3])

        # Contoured high-back bucket seat (headrest y=37..41, wide shoulder wings y=42..47, tapered shell y=48..55)
        for y in range(37, 56):
            if y <= 40:
                xa, xb = ox + 8, ox + 17  # sculpted headrest
            elif y == 41:
                xa, xb = ox + 6, ox + 19  # neck shoulder flare
            elif y <= 47:
                xa, xb = ox + 5, ox + 20  # flared shoulder wings
            elif y <= 52:
                xa, xb = ox + 6, ox + 19  # mid bucket torso
            else:
                xa, xb = ox + 7, ox + 18  # seat base mount

            for x in range(xa, xb + 1):
                if y == 37 and x in (xa, xb):
                    continue
                if x in (xa, xb) or y in (37, 55):
                    px(img, x, y, red[0] if y < 48 else kuro[0])
                elif y <= 40:
                    # 3/4 Padded red headrest top & upper face
                    px(img, x, y, red[5] if (y <= 38 and x < ox + 15) else red[4])
                elif y == 41:
                    # Twin dark racing harness pass-through slots!
                    if x in (ox + 10, ox + 11, ox + 14, ox + 15):
                        px(img, x, y, kuro[0])
                    else:
                        px(img, x, y, red[4] if x < ox + 14 else red[3])
                elif y <= 45:
                    # Upper red padded shoulder bolster rim wrapping behind shell
                    if x in (xa + 1, xa + 2, xb - 2, xb - 1) or y == 42:
                        px(img, x, y, red[4] if x < ox + 14 else red[3])
                    else:
                        px(img, x, y, red[2] if y == 43 else kuro[2])
                else:
                    # Sleek molded dark fiberglass/carbon rear bucket shell with horizontal ribs
                    if x in (xa + 1, xb - 1) and y <= 50:
                        px(img, x, y, red[3] if x == xa + 1 else red[2])
                    elif y in (48, 51):
                        px(img, x, y, kuro[3] if x < ox + 14 else kuro[2])  # horizontal shell rib
                    else:
                        px(img, x, y, kuro[2] if x < ox + 13 else kuro[1])

        # Steel seat pedestal & slide rails bolted to checker deck (y=55..58)
        for y in range(56, 59):
            px(img, ox + 8, y, steel[4])
            px(img, ox + 9, y, steel[2])
            px(img, ox + 16, y, steel[4])
            px(img, ox + 17, y, steel[2])

    build_cockpit(3, blue, red[4])
    build_cockpit(35, red, glass[6])

    return img


# ---------------------------------------------------------------------------
# 9. mc-in-r13-jumbo-bakery-deck-oven (64x64) — 3단 데크 오븐(4x3)
# ---------------------------------------------------------------------------

def draw_bakery_deck_oven() -> Image.Image:
    img = new_canvas(4, 4)  # 64x64
    kuro = P["kuro"]
    steel = P["steel"]
    cw = P["coolwhite"]
    white = P["white"]
    brick = P["brick"]
    aka = P["aka"]
    cha = P["cha"]
    cedar = P["cedar"]
    wood = P["wood"]
    org = P["orange"]
    red = P["red"]
    green = P["green"]

    # Grounded shadows under oven legs & leaning wooden peel
    for y in range(59, 63):
        for x in range(5, 62):
            if (6 <= x <= 53 and y <= 61) or (53 <= x <= 61):
                px(img, x, y, kuro[0])

    # --- LOWER INDUSTRIAL STEEL STAND, CASTERS & SHEET-PAN RACK (x=5..52, y=53..61) ---
    for lx in (6, 48):
        for y in range(53, 62):
            for dx in range(4):
                x = lx + dx
                if y == 61:
                    px(img, x, y, kuro[1])
                elif dx in (0, 3):
                    px(img, x, y, steel[1])
                else:
                    px(img, x, y, steel[4] if dx == 1 else steel[3])

    # Under-oven recessed baking tray shelf (y=53..57, leaving y=58 open air above floor shadow!)
    for y in range(53, 58):
        for x in range(10, 48):
            if y in (53, 57):
                px(img, x, y, steel[3] if y == 53 else steel[2])
            elif y in (54, 56) and 13 <= x <= 43:
                px(img, x, y, steel[5] if x < 34 else steel[4])
            else:
                px(img, x, y, kuro[0])

    # --- ARTISAN BRICK-CLAD OVEN BODY (x=4..53, y=18..53) ---
    for y in range(18, 54):
        row = (y - 18) // 3
        mortar_y = ((y - 18) % 3 == 0)
        offset = 3 if (row % 2 == 1) else 0
        for x in range(4, 54):
            if x in (4, 53) or y == 53:
                px(img, x, y, brick[0])
                continue
            if y in (18, 19):
                px(img, x, y, brick[0] if y == 18 else brick[1])
                continue
            mortar_x = ((x + offset) % 6 == 0)
            if mortar_y or mortar_x:
                px(img, x, y, cedar[2] if x < 42 else cedar[1])
            else:
                b_var = ((x // 6) + row) % 3
                if x > 45:
                    c = brick[2] if b_var != 0 else aka[2]
                elif b_var == 0:
                    c = aka[4] if y < 38 else aka[3]
                elif b_var == 1:
                    c = brick[4] if x < 30 else brick[3]
                else:
                    c = cha[4]
                px(img, x, y, c)

    # --- 3 STACKED BAKING DECKS WITH GLOWING GLASS WINDOWS & BAKING BREAD ---
    deck_ys = [20, 31, 42]
    for d_idx, dy0 in enumerate(deck_ys):
        for y in range(dy0, dy0 + 10):
            for x in range(10, 43):
                if x in (10, 42) or y in (dy0, dy0 + 9):
                    px(img, x, y, steel[1] if (x == 42 or y == dy0 + 9) else steel[3])
                elif y == dy0 + 1 or x in (11, 41):
                    px(img, x, y, steel[5] if y == dy0 + 1 else steel[4])
                elif dy0 + 2 <= y <= dy0 + 6:
                    if y == dy0 + 6:
                        px(img, x, y, wood[1])
                    else:
                        glow = org[5] if (y == dy0 + 3 and 16 <= x <= 36) else (org[4] if y <= dy0 + 4 else org[3])
                        if (x - 13) == (y - (dy0 + 2)) or (x - 14) == (y - (dy0 + 2)):
                            glow = cha[7]
                        px(img, x, y, glow)
                elif y == dy0 + 7:
                    px(img, x, y, steel[2])
                else:
                    if x in (13, 14, 38, 39):
                        px(img, x, y, kuro[1])
                    elif 15 <= x <= 37:
                        px(img, x, y, white[6] if x < 30 else steel[5])
                    else:
                        px(img, x, y, steel[3])

        hy = dy0 + 5
        if d_idx == 0:
            for bx in (15, 21, 27, 33):
                hline(img, bx + 1, bx + 3, hy - 1, cha[7])
                hline(img, bx, bx + 4, hy, cha[5])
                px(img, bx + 2, hy - 1, aka[4])
                px(img, bx + 4, hy, wood[2])
        elif d_idx == 1:
            for bx in (14, 23, 32):
                hline(img, bx, bx + 6, hy, cha[6])
                hline(img, bx + 1, bx + 5, hy - 1, cha[7])
                px(img, bx + 2, hy - 1, aka[4])
                px(img, bx + 4, hy - 1, aka[4])
        else:
            for bx in (14, 19, 25, 30, 35):
                hline(img, bx, bx + 3, hy, cha[5])
                hline(img, bx + 1, bx + 2, hy - 1, cha[7])
                px(img, bx, hy, aka[3])

    # --- RIGHT STAINLESS CONTROL COLUMN (x=43..50, y=20..51) ---
    for y in range(20, 52):
        for x in range(43, 51):
            if x in (43, 50) or y in (20, 51):
                px(img, x, y, steel[1])
            else:
                px(img, x, y, steel[3] if x < 48 else steel[2])

    for dy0 in deck_ys:
        for x in range(45, 49):
            px(img, x, dy0 + 2, kuro[0])
            px(img, x, dy0 + 3, red[4] if x % 2 == 1 else org[5])
        for dx in (45, 46):
            for dy in (dy0 + 5, dy0 + 6):
                px(img, dx, dy, kuro[1])
        px(img, 45, dy0 + 5, white[6])
        px(img, 48, dy0 + 5, green[4])
        px(img, 48, dy0 + 7, org[5])

    # --- TOP BRUSHED STAINLESS EXHAUST HOOD & DUCT COLLAR (x=3..54, y=1..17) ---
    for y in range(5, 18):
        for x in range(3, 55):
            if x in (3, 54) or y in (5, 17):
                px(img, x, y, steel[1] if (x == 54 or y == 17) else steel[2])
            elif 6 <= y <= 11:
                band = x + y * 2
                c = cw[5] if 22 <= band <= 34 else (steel[5] if x < 38 else steel[4])
                px(img, x, y, c)
            elif y == 12:
                px(img, x, y, white[6] if x < 40 else steel[6])
            else:
                if x in (17, 36):
                    px(img, x, y, steel[2])
                elif y == 16:
                    px(img, x, y, steel[3])
                else:
                    px(img, x, y, steel[4] if x < 40 else steel[3])

    for y in range(3, 9):
        for x in range(24, 34):
            if x in (24, 33):
                px(img, x, y, steel[1])
            elif y == 8:
                px(img, x, y, steel[2])
            else:
                px(img, x, y, steel[5] if x < 29 else (steel[4] if x < 31 else steel[2]))
    fill_ellipse(
        img, 28.5, 3.0, 4.8, 1.8,
        lambda x, y, nx, ny, d2: steel[1] if d2 > 0.72 else (kuro[1] if d2 < 0.35 else cw[5]),
    )

    # --- LEANING WOODEN BAKER'S PEEL ON RIGHT SIDE (x=53..62, y=14..60) ---
    line(img, 53, 18, 53, 52, brick[0])
    for y in range(15, 46):
        hx = 55 + (y - 15) // 13
        px(img, hx - 1, y, wood[1])
        px(img, hx, y, cha[7] if y < 32 else cha[6])
        px(img, hx + 1, y, cha[4])
    px(img, 55, 14, cha[6])

    for y in range(44, 61):
        shoulder = max(0, 47 - y)
        xa, xb = 53 + shoulder, 61 - (shoulder // 2)
        for x in range(xa, xb + 1):
            if x in (xa, xb) or y == 60:
                px(img, x, y, cha[7] if y == 59 else wood[1])
            elif y >= 58:
                px(img, x, y, cha[7] if x < 59 else cha[6])
            else:
                c = cha[6] if (x <= 56 and (x + y) % 5 != 0) else (cha[5] if x < 59 else cha[4])
                if x == 57 and 46 <= y <= 55:
                    c = cha[4]
                px(img, x, y, c)
    # Subtle white flour dusting on peel blade
    px(img, 56, 52, cw[5])
    px(img, 58, 55, cw[4])

    return img


# ---------------------------------------------------------------------------
# 10. mc-in-r13-jumbo-home-sectional (64x64) — ㄱ자 소파·러그 세트(4x3)
# ---------------------------------------------------------------------------

def draw_home_sectional() -> Image.Image:
    img = new_canvas(4, 4)  # 64x64
    kuro = P["kuro"]
    navy = P["navy"]
    tile = P["tile"]
    brick = P["brick"]
    aka = P["aka"]
    cha = P["cha"]
    org = P["orange"]
    teal = P["teal"]
    mid = P["midori"]
    cedar = P["cedar"]
    kin = P["kinari"]
    wood = P["wood"]
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    steel = P["steel"]
    red = P["red"]

    # --- ASYMMETRIC LAYERED KILIM RUG (x=10..61, y=27..61 — breaks square outer box!) ---
    for y in range(27, 62):
        for x in range(10, 62):
            # Delicate 1px warm knotted fringes on left (x=10) & right (x=61)
            if x in (10, 61):
                if (y % 2 == 0) and 28 <= y <= 59:
                    px(img, x, y, cha[6] if x == 10 else cha[5])
                continue
            if y == 61:
                px(img, x, y, brick[1])
                continue
            if x in (11, 60) or y in (27, 60):
                px(img, x, y, brick[2])
            elif x in (12, 13, 58, 59) or y in (28, 29, 58, 59):
                saw = ((x + y) % 3 == 0)
                px(img, x, y, cha[6] if saw else brick[3])
            elif x in (14, 57) or y in (30, 57):
                px(img, x, y, cha[4])
            else:
                # Warm terracotta-crimson & deep indigo Anatolian Kilim diamond weave
                c = brick[1] if ((x + y) % 4 != 0) else navy[1]
                for mcx, mcy, col_out, col_in in [
                    (25, 44, aka[4], cha[6]),
                    (39, 44, mid[3], cha[6]),
                    (51, 44, aka[4], cha[6]),
                ]:
                    md = abs(x - mcx) + int(abs(y - mcy) * 1.35)
                    if md <= 2:
                        c = kin[4] if md == 0 else col_in
                    elif 4 <= md <= 5:
                        c = col_out
                    elif md == 7 and (abs(x - mcx) % 2 == 0):
                        c = cha[4]
                px(img, x, y, c)

    # --- PLUSH L-SHAPED WOVEN SLATE-BLUE FABRIC SECTIONAL SOFA (x=3..56, y=5..54) ---
    # Upholstered in rich 6-step heather slate-blue fabric (`tile[0..6]`) with warm walnut wood plinth & legs,
    # protruding rounded back pillows (like gold-v2 b09!), plump armrests, and colorful cushions!

    # Grounded shadows under sofa base & chaise wing
    hline(img, 5, 55, 32, kuro[0])
    for y in range(33, 55):
        for x in range(5, 25):
            px(img, x, y, brick[0] if x >= 11 else kuro[0])

    # Tapered Mid-Century Walnut Wood Sofa Legs
    for lx, ly in [(5, 30), (24, 30), (39, 30), (53, 30), (5, 51), (20, 51)]:
        for dy in range(3):
            px(img, lx, ly + dy, cha[5])
            px(img, lx + 1, ly + dy, wood[1])

    # 1. Rear Structural Frame & Walnut Wood Plinth Rail (Main 3-seat: x=4..56, y=7..30)
    for y in range(7, 31):
        for x in range(4, 57):
            if (x in (4, 56) and y == 7):
                continue
            if x in (4, 56) or y == 7:
                px(img, x, y, tile[0])
            elif 8 <= y <= 11:
                # 5px 3/4 Structural Backrest Top Rail
                px(img, x, y, tile[5] if (y == 8 and x < 50) else tile[4])
            elif y == 30:
                px(img, x, y, cha[5] if x < 44 else cha[3])  # warm walnut wood base rail
            elif y == 29:
                px(img, x, y, wood[1])
            else:
                px(img, x, y, tile[2])

    # Left Chaise Wing Structural Frame, Rounded Padded Left Armrest & Walnut Plinth (x=3..23, y=12..51)
    for y in range(12, 52):
        for x in range(3, 24):
            if (x == 3 and y in (12, 51)) or (x == 23 and y == 51):
                continue
            if y == 51:
                px(img, x, y, wood[1])
            elif y == 50:
                px(img, x, y, cha[5] if x < 18 else cha[3])  # walnut front chaise rail
            elif x == 3 or (x == 23 and y >= 30):
                px(img, x, y, tile[0])
            elif 4 <= x <= 8 and y <= 45:
                # Plump 6px wide 3/4 Left Padded Armrest with rounded bolster roll!
                if y == 12:
                    px(img, x, y, tile[0])
                elif x in (4, 5):
                    px(img, x, y, tile[5])
                elif x in (6, 7):
                    px(img, x, y, tile[4])
                else:
                    px(img, x, y, tile[6])  # sunlit inner piping
            elif 4 <= x <= 8 and 46 <= y <= 49:
                # Front bolster face of left armrest
                px(img, x, y, tile[6] if y == 46 else (tile[3] if y < 49 else tile[1]))

    # Right Plump Padded Armrest (x=51..56, y=13..29, 6px wide top plane + rounded bolster front!)
    for y in range(13, 30):
        for x in range(51, 57):
            if x == 56 and y == 13:
                continue
            if x in (51, 56) or y in (13, 29):
                px(img, x, y, tile[0])
            elif 14 <= y <= 23:
                px(img, x, y, tile[5] if x <= 53 else tile[4])
            elif y == 24:
                px(img, x, y, tile[6])
            else:
                px(img, x, y, tile[3] if x <= 53 else tile[2])

    # 2. Protruding Plump Rounded Back Cushions (rising to y=5 above rear frame y=7 — breaks flat top!)
    for bx0, bx1 in [(9, 23), (24, 37), (38, 50)]:
        for y in range(5, 19):
            for x in range(bx0, bx1 + 1):
                if (x in (bx0, bx1) and y in (5, 6, 18)):
                    continue
                if x in (bx0, bx1) or y in (5, 18):
                    px(img, x, y, tile[1] if y < 18 else tile[0])
                elif 6 <= y <= 9:
                    # 4px rounded 3/4 top crown of each plump back pillow
                    px(img, x, y, tile[6] if (y <= 7 and x < bx1 - 2) else tile[5])
                elif y == 10:
                    px(img, x, y, tile[6] if x < bx1 - 2 else tile[5])  # pillow front crest highlight
                elif y >= 16:
                    px(img, x, y, tile[2])  # soft tuck crease shadow
                else:
                    px(img, x, y, tile[4] if x < bx1 - 2 else tile[3])
        # Tailored horizontal stitch & button dimple
        mx = (bx0 + bx1) // 2
        hline(img, bx0 + 2, bx1 - 2, 13, tile[3])
        px(img, mx, 13, tile[1])
        px(img, mx, 14, tile[5])

    # 3. Deep 3/4 Seat Cushions + Rounded Bullnose Front Faces
    # Main center & right seats (x=23..37, x=38..50, y=18..29)
    for sx0, sx1 in [(23, 37), (38, 50)]:
        for y in range(18, 30):
            for x in range(sx0, sx1 + 1):
                if x in (sx0, sx1) or y == 29:
                    px(img, x, y, tile[1] if y < 26 else tile[0])
                elif y == 18:
                    px(img, x, y, tile[2])  # deep crease under back cushions
                elif 19 <= y <= 24:
                    px(img, x, y, tile[4] if x < sx1 - 2 else tile[3])
                elif y == 25:
                    px(img, x, y, tile[6] if x < sx1 - 2 else tile[5])  # sunlit front seat bullnose
                else:
                    px(img, x, y, tile[3] if (y < 28 and x < sx1 - 2) else tile[2])

    # Left Chaise Lounge Deep Cushion (Corner + Extended Chaise Ottoman: x=9..23, y=18..49)
    for cy0, cy1 in [(18, 32), (33, 49)]:
        for y in range(cy0, cy1 + 1):
            for x in range(9, 24):
                if x in (9, 23) or y == cy1:
                    px(img, x, y, tile[1] if y < 46 else tile[0])
                elif y == cy0:
                    px(img, x, y, tile[2])
                elif cy1 == 49 and y == 45:
                    px(img, x, y, tile[6] if x < 21 else tile[5])  # front chaise bullnose highlight
                elif cy1 == 49 and y > 45:
                    px(img, x, y, tile[3] if (y < 48 and x < 21) else tile[2])
                else:
                    px(img, x, y, tile[4] if (x < 21 and x > 10) else tile[3])

    # 4. Cozy Throw Pillows & Woven Cream Throw Blanket
    # Corner warm terracotta pillow (x=10..17, y=13..21)
    for y in range(13, 22):
        for x in range(10, 18):
            d = abs(x - 13.5) + abs(y - 17.0)
            if d <= 4.6:
                px(img, x, y, aka[1] if d > 3.5 else (aka[5] if (x + y < 30) else aka[4]))

    # Overlapping cream-oatmeal textured pillow (x=15..22, y=14..22)
    for y in range(14, 23):
        for x in range(15, 23):
            d = abs(x - 18.5) + abs(y - 18.0)
            if d <= 4.3:
                px(img, x, y, cedar[2] if d > 3.3 else (kin[5] if x < 19 else kin[3]))

    # Right corner warm mustard-amber pillow (x=43..50, y=13..21)
    for y in range(13, 22):
        for x in range(43, 51):
            d = abs(x - 46.5) + abs(y - 17.0)
            if d <= 4.5:
                px(img, x, y, org[1] if d > 3.4 else (org[5] if (x < 47 and y < 17) else org[4]))

    # Folded cream-and-ochre woven throw blanket draped over chaise front right (x=13..22, y=39..50)
    for y in range(39, 50):
        for x in range(13, 22):
            if x in (13, 21) or y == 39:
                px(img, x, y, cedar[2])
            elif x in (15, 19):
                px(img, x, y, cha[5])
            else:
                px(img, x, y, kin[5] if y < 45 else kin[3])
    for tx in (14, 16, 18, 20):
        px(img, tx, 50, kin[5])

    # --- ROUND WALNUT COFFEE TABLE WITH MUG, MAGAZINE & REMOTE (x=30..55, y=35..56) ---
    cx_t, cy_t, rx_t, ry_t = 42.5, 41.5, 11.8, 6.2
    fill_ellipse(img, cx_t + 0.8, 53.0, 10.2, 3.6, lambda *_: kuro[0])

    # Mid-century crossed walnut legs + X-stretcher
    line(img, 35, 52, 50, 52, wood[1])
    line(img, 38, 50, 47, 53, wood[2])
    for lx0, lx1, ly_end in [(34, 35, 54), (39, 40, 55), (46, 47, 55), (50, 51, 54)]:
        for y in range(46, ly_end + 1):
            px(img, lx0, y, cha[5] if y > 48 else wood[1])
            px(img, lx1, y, wood[1])

    # 2px thick curved walnut tabletop edge
    for x in range(31, 55):
        ys = [y for y in range(35, 49) if ((x - cx_t) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2 <= 1.0]
        if ys:
            yb = max(ys)
            px(img, x, yb + 1, cha[4] if x < 45 else wood[2])
            px(img, x, yb + 2, wood[0])

    # 3/4 Elliptical Warm Walnut Tabletop
    fill_ellipse(
        img, cx_t, cy_t, rx_t, ry_t,
        lambda x, y, nx, ny, d2: (
            wood[1] if d2 > 0.88 else (
                cha[6] if (d2 > 0.74 and ny > 0.15 and nx < 0.3) else (
                    cha[5] if (nx + ny < 0.1 and (y % 2 == 0)) else (cha[4] if nx < 0.4 else cha[3])
                )
            )
        ),
    )

    # Prop 1: Open Illustrated Magazine (x=34..41, y=39..44)
    for y in range(39, 44):
        for x in range(34, 42):
            if x == 38:
                px(img, x, y, cw[2])
            elif y == 43:
                px(img, x, y, cw[3])
            else:
                px(img, x, y, white[6] if x < 38 else white[5])
    px(img, 35, 40, glass[4])
    px(img, 36, 40, glass[5])
    px(img, 35, 41, aka[4])
    px(img, 39, 40, cw[2])
    px(img, 40, 41, cw[2])

    # Prop 2: Ceramic Coffee Mug on Coaster (x=45..50, y=36..42)
    hline(img, 45, 49, 42, cha[7])
    for y in range(38, 42):
        px(img, 45, y, cw[3])
        px(img, 46, y, white[6])
        px(img, 47, y, white[5])
        px(img, 48, y, cw[2])
    hline(img, 46, 47, 38, wood[0])
    px(img, 45, 37, white[6])
    px(img, 48, 37, white[5])
    px(img, 49, 39, white[5])
    px(img, 49, 40, cw[3])
    px(img, 47, 35, cw[5])

    # Prop 3: Sleek Black TV Remote Control (x=42..48, y=44..45)
    hline(img, 42, 48, 44, kuro[2])
    hline(img, 42, 48, 45, kuro[0])
    px(img, 43, 44, red[4])
    px(img, 45, 44, steel[5])
    px(img, 47, 44, steel[4])

    return img


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

BUILDERS = {
    "mc-in-r11-tr-baggage-belt": draw_baggage_belt,
    "mc-in-r13-jumbo-dept-fountain": draw_dept_fountain,
    "mc-in-r13-jumbo-hosp-surgical-rig": draw_surgical_rig,
    "mc-in-r13-jumbo-mart-promo-pyramid": draw_mart_promo_pyramid,
    "mc-in-r13-jumbo-rest-banquet-round": draw_banquet_round,
    "mc-in-r13-jumbo-lobby-tree-bench": draw_lobby_tree_bench,
    "mc-in-r13-jumbo-arcade-airhockey": draw_arcade_airhockey,
    "mc-in-r13-jumbo-arcade-racing-twin": draw_arcade_racing_twin,
    "mc-in-r13-jumbo-bakery-deck-oven": draw_bakery_deck_oven,
    "mc-in-r13-jumbo-home-sectional": draw_home_sectional,
}


def main() -> None:
    spec_path = Path(__file__).resolve().with_suffix(".json")
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    for item in spec["items"]:
        item_id = item["id"]
        expected_size = (item["w"] * 16, item["h"] * 16)
        img = BUILDERS[item_id]()
        assert img.size == expected_size, f"{item_id}: got {img.size}, expected {expected_size}"
        out_path = OUT_DIR / f"{item_id}.png"
        img.save(out_path)
        print(f"Generated {out_path.name} ({img.width}x{img.height})")


if __name__ == "__main__":
    main()
