#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Wave 12 (Fallen Star / beodeul_city P2):
Produces 3 large hero landmark buildings (1x RGBA PNGs):
  1. fs-p2-bd-snowfield-bath.png             (80x96   = 5x6 tiles)
  2. fs-p2-bd-snowfield-shed.png             (96x96   = 6x6 tiles)
  3. fs-p2-bd-wizard-tower-wizard-tower.png  (176x256 = 11x16 tiles)

All pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json,
binary alpha {0, 255}, zero #000000 pixels, 3/4 top-down Beodeul pixel art.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_palette(path: Path) -> tuple[dict[str, list[RGBA]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette(PALETTE_PATH)


def h2(a: int, b: int, seed: int = 0) -> int:
    v = (a * 374761393 + b * 668265263 + seed * 1442695041) & 0xFFFFFFFF
    v = ((v ^ (v >> 13)) * 1274126177) & 0xFFFFFFFF
    return (v ^ (v >> 16)) & 0xFFFFFFFF


def px(img: Image.Image, x: int, y: int, col: RGBA) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: RGBA) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: RGBA) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def draw_icicle(img: Image.Image, x: int, y0: int, length: int) -> None:
    white = P["white"]
    cw = P["coolwhite"]
    glass = P["glass"]
    tile = P["tile"]
    for dy in range(length):
        y = y0 + dy
        if dy == 0:
            px(img, x - 1, y, cw[3])
            px(img, x, y, white[6])
            px(img, x + 1, y, cw[2])
        elif dy == 1 and length >= 4:
            px(img, x, y, glass[6])
            px(img, x + 1, y, cw[1])
        elif dy < length - 1:
            px(img, x, y, cw[4] if dy % 2 == 0 else glass[5])
        else:
            px(img, x, y, glass[4] if length >= 4 else tile[4])


def draw_glowing_window(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    mullion_cols: int = 2,
    mullion_rows: int = 2,
    snow_sill: bool = True,
) -> None:
    dwood = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    yellow = P["yellow"]
    orange = P["orange"]
    rooft = P["rooftile"]
    white = P["white"]
    cw = P["coolwhite"]
    cream = P["cream"]

    # Pediment lintel above window
    hline(img, x0 - 1, x1 + 1, y0 - 2, dwood[0])
    for x in range(x0 - 1, x1 + 2):
        px(img, x, y0 - 1, cedar[3] if x < (x0 + x1) // 2 else wood[3])
    px(img, x0 - 1, y0 - 1, dwood[0])
    px(img, x1 + 1, y0 - 1, dwood[0])

    # Outer frame
    rect(img, x0, y0, x1, y1, dwood[0])
    rect(img, x0 + 1, y0 + 1, x1 - 1, y1 - 1, wood[3])
    hline(img, x0 + 1, x1 - 1, y0 + 1, wood[1])
    vline(img, x0 + 1, y0 + 1, y1 - 1, cedar[3])
    vline(img, x1 - 1, y0 + 1, y1 - 1, wood[2])

    # Warm glowing glass panes
    gx0, gy0, gx1, gy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
    gw = max(1, gx1 - gx0)
    gh = max(1, gy1 - gy0)
    for y in range(gy0, gy1 + 1):
        ty = (y - gy0) / gh
        for x in range(gx0, gx1 + 1):
            tx = (x - gx0) / gw
            rad = math.hypot(tx - 0.36, ty - 0.34)
            if rad < 0.28:
                col = yellow[5]
            elif rad < 0.50:
                col = yellow[4] if ty < 0.55 else orange[5]
            elif rad < 0.78:
                col = orange[4]
            elif rad < 1.02:
                col = orange[3]
            else:
                col = rooft[4]
            px(img, x, y, col)

    # Interior wooden mullions
    for ci in range(1, mullion_cols):
        mx = gx0 + round(ci * (gx1 - gx0) / mullion_cols)
        vline(img, mx, gy0, gy1, dwood[2])
        px(img, mx, gy0, dwood[1])
    for ri in range(1, mullion_rows):
        my = gy0 + round(ri * (gy1 - gy0) / mullion_rows)
        hline(img, gx0, gx1, my, dwood[2])

    # Subtle top interior curtain/transom shadow
    hline(img, gx0, gx1, gy0, orange[2])

    # Snow-draped wooden sill
    if snow_sill:
        hline(img, x0 - 1, x1 + 1, y1 + 1, white[6])
        for x in range(x0 - 1, x1 + 2):
            dist_c = abs(x - (x0 + x1) / 2.0)
            if dist_c < 3.5:
                px(img, x, y1 + 1, cream[6])
            elif x > (x0 + x1) // 2 + 2:
                px(img, x, y1 + 1, cw[5])
            px(img, x, y1 + 2, cw[3] if x < (x0 + x1) // 2 else cw[2])
        px(img, x0 - 1, y1 + 2, cw[1])
        px(img, x1 + 1, y1 + 2, cw[0])
        hline(img, x0, x1, y1 + 3, dwood[1])


# ===========================================================================
# 1. fs-p2-bd-snowfield-bath.png (80x96 = 5x6 tiles)
#    Snowfield Hearthside Bathhouse / Hot-Spring Inn
#    Body in x=1..71, y=8..95 (chimney+steam y=8..28), x=72..79 transparent
#    Exact door: x=41..55, y=67..94 | Left window: x=14..30, y=65..80
# ===========================================================================
def gen_snowfield_bath() -> Image.Image:
    img = Image.new("RGBA", (80, 96), CLEAR)
    dwood = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    cha = P["cha"]
    stone = P["stone"]
    conc = P["concrete"]
    pave = P["pavement"]
    white = P["white"]
    cw = P["coolwhite"]
    tile = P["tile"]
    kuro = P["kuro"]
    asph = P["asphalt"]
    ink = P["ink"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    navy = P["navy"]
    blue = P["blue"]
    steel = P["steel"]
    cream = P["cream"]

    # 1. Grounded contact shadow (strictly x <= 71)
    hline(img, 3, 70, 95, kuro[0])
    hline(img, 4, 71, 94, asph[0])
    for y in range(90, 95):
        px(img, 69, y, kuro[0])
        px(img, 70, y, asph[0])
        if y >= 92:
            px(img, 71, y, asph[1])

    # 2. Front Wall & Stone Foundation (x=3..68, y=56..94)
    # Stone foundation plinth y=89..94, x=2..69
    for y in range(89, 95):
        for x in range(2, 70):
            if y == 89:
                col = cw[4] if x < 40 else cw[3]
                if 40 <= x <= 56:
                    col = stone[4]
                px(img, x, y, col)
            elif y == 94:
                px(img, x, y, kuro[0] if x > 3 else stone[0])
            else:
                bx = (x + (4 if y >= 92 else 0)) // 8
                mortar = ((x + (4 if y >= 92 else 0)) % 8 == 0) or (y == 91 and x % 3 != 0)
                shade_bias = -1 if x > 55 else 0
                if x in (2, 69):
                    col = stone[0]
                elif mortar:
                    col = stone[1] if x < 52 else stone[0]
                else:
                    v = h2(bx, y // 2, 11) % 3
                    ramp = stone if v != 1 else conc
                    idx = max(1, min(5, 4 - (y - 90) // 2 + shade_bias - (1 if v == 2 else 0)))
                    if y == 90 and (x + (4 if y >= 92 else 0)) % 8 in (1, 2):
                        idx = min(6, idx + 1)
                    col = ramp[idx]
                px(img, x, y, col)

    # Main wall timber & lower stone wainscoting y=56..88, x=3..68
    for y in range(56, 89):
        course = (y - 56) // 4
        cy = (y - 56) % 4
        for x in range(3, 69):
            # Outer vertical outline
            if x in (3, 68):
                px(img, x, y, dwood[0])
                continue
            # Heavy corner & divider posts (x=4..6, x=38..39, x=65..67)
            if x in (4, 5, 6, 38, 39, 65, 66, 67):
                if x in (4, 38, 65):
                    col = wood[4] if x < 50 else wood[3]
                elif x in (6, 39, 67):
                    col = dwood[2]
                else:
                    col = wood[3] if (y + x) % 7 != 0 else dwood[3]
                if y < 60:
                    col = dwood[0] if y < 58 else dwood[1]
                px(img, x, y, col)
                continue

            # Lower warm dressed stone wainscoting (y=82..88)
            if y >= 83:
                if y == 83:
                    col = wood[2] if x < 52 else dwood[2]
                else:
                    row_s = (y - 84) // 3
                    off = 4 if row_s % 2 == 1 else 0
                    mortar = ((x + off) % 7 == 0) or (y == 86)
                    if mortar:
                        col = pave[1] if x < 54 else pave[0]
                    else:
                        hv = h2((x + off) // 7, row_s, 31) % 3
                        base_r = stone if hv != 1 else conc
                        idx = 4 if x < 36 else (3 if x < 56 else 2)
                        if y in (84, 87):
                            idx = min(5, idx + 1)
                        col = base_r[idx]
                px(img, x, y, col)
                continue

            # Horizontal cedar/timber clapboards (y=56..82)
            right_dim = 1 if x > 55 else 0
            if y <= 57:
                col = dwood[0]
            elif y == 58:
                col = dwood[1]
            elif y == 59:
                col = wood[1]
            else:
                if cy == 0:
                    col = dwood[2] if x < 56 else dwood[1]
                elif cy == 1:
                    col = cedar[4 - right_dim] if course % 2 == 0 else wood[5 - right_dim]
                elif cy == 2:
                    knot = h2(x // 6, course, 17) % 11 == 0 and (x % 6 == 3)
                    col = dwood[3] if knot else (wood[4 - right_dim] if course % 2 == 0 else cedar[3 - right_dim])
                else:
                    col = wood[2] if right_dim == 0 else dwood[2]
            px(img, x, y, col)

    # 3. Left Warm Glowing Multipane Window (x=14..30, y=65..80)
    draw_glowing_window(img, 14, 65, 30, 80, mullion_cols=2, mullion_rows=2, snow_sill=True)

    # 4. Exact Bathhouse Entrance Door (x=41..55, y=67..94)
    # Carved wooden hood above door (y=65..66, x=40..56)
    hline(img, 40, 56, 65, dwood[0])
    hline(img, 41, 55, 65, cw[4])
    hline(img, 42, 52, 65, white[5])
    hline(img, 40, 56, 66, wood[2])
    px(img, 40, 66, dwood[0])
    px(img, 56, 66, dwood[0])

    # Door outer jambs & header (x=41..55, y=67..94)
    rect(img, 41, 67, 55, 93, dwood[0])
    for y in range(68, 93):
        px(img, 42, y, cedar[3] if y < 86 else wood[3])
        px(img, 54, y, wood[2])
    hline(img, 42, 54, 67, dwood[0])
    hline(img, 42, 54, 68, wood[4])

    # Warm glowing transom fanlight (x=43..53, y=69..70)
    for x in range(43, 54):
        d = abs(x - 48)
        px(img, x, 69, yellow[5] if d <= 2 else (orange[4] if d <= 4 else dwood[2]))
        px(img, x, 70, dwood[1])

    # Indigo Hot-Spring Noren Curtain valance (x=43..53, y=71..76)
    for y in range(71, 77):
        for x in range(43, 54):
            if x in (46, 50) and y >= 72:
                col = dwood[1] if y < 76 else wood[3]
            else:
                col = navy[3] if x < 49 else navy[2]
                if y == 71:
                    col = blue[4] if x % 2 == 1 else dwood[2]
                elif y == 76:
                    col = white[5] if x not in (46, 50) else CLEAR
                if col != CLEAR:
                    px(img, x, y, col)
    # Tiny white steam wave emblem on center noren panel (x=47..49, y=73..74)
    px(img, 48, 73, white[6])
    px(img, 47, 74, cw[4])
    px(img, 49, 74, white[5])

    # Recessed cedar sliding bathhouse doors (x=43..53, y=77..92)
    for y in range(77, 93):
        for x in range(43, 54):
            if x == 48:
                col = dwood[1]
            elif y in (84, 85):
                col = wood[3] if y == 84 else dwood[2]
            elif y < 84 and x in (44, 46, 50, 52):
                # Warm backlit shoji/lattice upper door slats
                col = orange[4] if y < 80 else orange[3]
            else:
                plank = (x - 43) // 2
                col = cedar[3] if plank % 2 == 0 else wood[4]
                if x > 50:
                    col = wood[3]
                if y == 92:
                    col = dwood[1]
            px(img, x, y, col)
    # Brass sliding handle
    px(img, 50, 83, yellow[5])
    px(img, 50, 84, yellow[3])

    # Stone threshold step (x=40..56, y=93..94)
    hline(img, 40, 56, 93, stone[5])
    hline(img, 44, 52, 93, stone[6])
    px(img, 40, 93, cw[4])
    px(img, 56, 93, stone[2])
    hline(img, 40, 56, 94, stone[2])
    px(img, 40, 94, stone[0])
    px(img, 56, 94, stone[0])

    # 5. Glowing Bathhouse Lantern (left of door: x=33..37, y=66..75)
    hline(img, 34, 38, 66, steel[1])
    px(img, 35, 67, steel[0])
    rect(img, 34, 68, 36, 68, steel[2])
    for y in range(69, 74):
        px(img, 33, y, red[2])
        px(img, 34, y, orange[5] if y in (70, 71) else orange[4])
        px(img, 35, y, yellow[5] if y in (70, 71) else yellow[4])
        px(img, 36, y, orange[4] if y in (70, 71) else red[3])
        px(img, 37, y, red[1])
    hline(img, 34, 36, 74, steel[1])
    px(img, 35, 75, yellow[3])

    # 6. Hanging Wooden Bathhouse Signboard (right of door: x=58..64, y=64..77)
    hline(img, 58, 64, 64, steel[1])
    px(img, 59, 65, steel[3])
    px(img, 63, 65, steel[3])
    rect(img, 58, 66, 64, 77, dwood[0])
    rect(img, 59, 67, 63, 76, cedar[4])
    vline(img, 59, 67, 76, cedar[5])
    vline(img, 63, 67, 76, wood[3])
    # Hot-spring steam icon on signboard
    px(img, 60, 69, white[6])
    px(img, 62, 69, white[6])
    px(img, 61, 70, white[5])
    hline(img, 60, 62, 72, red[3])
    hline(img, 60, 62, 73, red[2])
    px(img, 61, 74, red[3])

    # Cedar bath bucket with snow cap at right foundation (x=58..64, y=86..93)
    rect(img, 58, 87, 64, 93, dwood[0])
    for y in range(88, 93):
        for x in range(59, 64):
            col = cedar[4] if x <= 60 else (cedar[3] if x <= 62 else wood[3])
            if y in (89, 91):
                col = steel[3] if x <= 61 else steel[2]
            px(img, x, y, col)
    hline(img, 58, 64, 86, white[6])
    hline(img, 59, 63, 87, cw[3])

    # 7. Tall Pitched Brown-Slate Shingle Roof + Sculpted Snowdrifts (y=12..56, x=1..70)
    for y in range(12, 57):
        if y <= 34:
            t = (y - 12) / 22.0
            xl = round(14 - 13 * t)
            xr = round(57 + 13 * t)
        else:
            xl, xr = 1, 70

        # Bargeboard gable frame thickness on sides
        barge_l = xl + (2 if y > 20 else 1)
        barge_r = xr - (2 if y > 20 else 1)

        sh_row = (y - 12) // 4
        sh_cy = (y - 12) % 4
        stag = 3 if sh_row % 2 == 1 else 0

        for x in range(xl, xr + 1):
            # Snow line along main slope: thick upper snowdrifts y=12..43 with organic wave
            wave = (
                3.2 * math.sin(x * 0.21 + 0.7)
                + 1.8 * math.cos(x * 0.47 - 0.4)
                + (3.5 if 10 <= x <= 26 else 0.0)
            )
            snow_bottom = 39.5 + wave

            # Outer roof edge outline
            if x == xl or x == xr:
                is_snow_edge = y <= snow_bottom - 1
                px(img, x, y, tile[1] if is_snow_edge else dwood[0])
                continue

            # Eave bottom lip y=56
            if y == 56:
                px(img, x, y, dwood[0])
                continue

            # Sculpted snowdrifts on upper/mid roof
            if y <= snow_bottom:
                depth_from_bottom = snow_bottom - y
                right_factor = (x - xl) / max(1.0, (xr - xl))
                if y <= 13:
                    col = tile[2] if y == 12 else white[6]
                elif depth_from_bottom < 1.1:
                    col = cw[0] if right_factor > 0.6 else cw[1]
                elif depth_from_bottom < 2.6:
                    col = cw[2] if right_factor > 0.5 else cw[3]
                else:
                    # Sunlit upper-left snow blanket -> soft blue-tinted right slope
                    if right_factor < 0.42 and y < 27:
                        col = white[6]
                    elif right_factor < 0.62 and y < 33:
                        col = white[5]
                    elif right_factor < 0.76:
                        col = cw[5]
                    elif right_factor < 0.89:
                        col = cw[4]
                    else:
                        col = cw[3]
                    # Subtle sculpted drift contours
                    if int(y + 1.8 * math.sin(x * 0.19)) % 7 == 0 and y > 17 and 0.22 < right_factor < 0.82:
                        col = cw[4] if col in (white[6], white[5]) else cw[3]
                px(img, x, y, col)
                continue

            # Diagonal timber bargeboards along left & right roof edges
            if x <= barge_l or x >= barge_r:
                col = cedar[3] if x <= barge_l else wood[2]
                if y % 5 == 0:
                    col = dwood[1]
                px(img, x, y, col)
                continue

            # Pillowy snow cushions clinging along eave (y=52..55)
            eave_snow = (
                (8 <= x <= 21)
                or (29 <= x <= 43)
                or (53 <= x <= 65)
            )
            if y >= 52 and eave_snow:
                pad_top = 52 + (1 if x in (8, 21, 29, 43, 53, 65) else 0)
                if y >= pad_top:
                    if y == pad_top:
                        col = white[6] if x < 48 else cw[5]
                    elif y == 55:
                        col = cw[1] if x > 45 else cw[2]
                    else:
                        col = cw[4] if x < 48 else cw[3]
                    px(img, x, y, col)
                    continue

            # Staggered brown-slate shingles
            sx = (x + stag) % 6
            tile_id = h2((x + stag) // 6, sh_row, 53) % 4
            right_shade = 1 if x > 48 else 0
            if sh_cy == 3:
                col = dwood[1] if sx not in (0, 5) else cha[0]
            elif sx == 0:
                col = cha[1] if right_shade == 0 else cha[0]
            else:
                idx = 4 - right_shade + (1 if (sh_cy == 0 and tile_id == 0) else 0) - (1 if tile_id == 3 else 0)
                idx = max(1, min(5, idx))
                col = cha[idx] if tile_id != 2 else wood[min(5, idx)]
            # Cast shadow right below upper snowdrift lip
            if y - snow_bottom < 1.6:
                col = cha[1] if x < 50 else cha[0]
            px(img, x, y, col)

    # 8. Sparkling Eave Icicles (y=55..62)
    for ix, ilen in ((9, 5), (15, 7), (20, 4), (32, 6), (40, 5), (55, 6), (62, 4)):
        draw_icicle(img, ix, 55, ilen)

    # 9. Sturdy Stone Chimney on Upper-Left (x=12..22, y=10..28) + Pale Steam Wisps (y=8..10)
    # Snow bank collar around chimney base (y=26..29, x=11..24)
    hline(img, 11, 23, 28, cw[2])
    hline(img, 11, 23, 27, cw[4])
    hline(img, 12, 21, 26, white[6])

    # Chimney shaft (x=12..22, y=13..27)
    for y in range(13, 28):
        row_c = (y - 13) // 3
        off = 3 if row_c % 2 == 1 else 0
        for x in range(12, 23):
            if x in (12, 22):
                col = stone[0]
            elif (y - 13) % 3 == 2 or (x + off) % 5 == 0:
                col = stone[1] if x < 18 else pave[0]
            else:
                col = stone[5] if x <= 15 else (stone[4] if x <= 18 else conc[2])
            px(img, x, y, col)

    # Projecting stone chimney cap & snow crown (x=11..23, y=10..13)
    hline(img, 11, 23, 13, stone[1])
    for x in range(11, 24):
        px(img, x, 12, stone[5] if x < 17 else stone[3])
    px(img, 11, 12, stone[0])
    px(img, 23, 12, stone[0])
    # Snow cap & dark warm flue
    hline(img, 12, 22, 11, cw[4])
    hline(img, 12, 16, 10, white[6])
    hline(img, 19, 22, 10, cw[5])
    hline(img, 16, 19, 11, ink[0])
    px(img, 17, 11, red[2])

    # Subtle pale steam wisps (y=8..10, strictly y >= 8)
    for sx, sy, scol in (
        (17, 10, cw[4]),
        (18, 10, white[5]),
        (18, 9, white[6]),
        (19, 9, cw[5]),
        (20, 9, cw[3]),
        (19, 8, cw[5]),
        (20, 8, white[6]),
        (21, 8, cw[4]),
        (23, 8, cw[3]),
    ):
        px(img, sx, sy, scol)

    return img


# ===========================================================================
# 2. fs-p2-bd-snowfield-shed.png (96x96 = 6x6 tiles)
#    Snowfield Timber Barn / Village Storehouse
#    Body in x=1..87, y=10..95, leaving right edge x=88..95 transparent
#    Exact double barn door: x=35..51, y=66..94 | Windows: x=13..26 & x=59..72
# ===========================================================================
def gen_snowfield_shed() -> Image.Image:
    img = Image.new("RGBA", (96, 96), CLEAR)
    dwood = P["darkwood"]
    wood = P["wood"]
    cedar = P["cedar"]
    soil = P["soil"]
    stone = P["stone"]
    flag = P["flagstone"]
    pave = P["pavement"]
    white = P["white"]
    cw = P["coolwhite"]
    tile = P["tile"]
    kuro = P["kuro"]
    asph = P["asphalt"]
    ink = P["ink"]
    steel = P["steel"]
    yellow = P["yellow"]
    orange = P["orange"]
    red = P["red"]
    cream = P["cream"]

    # 1. Grounded contact shadow (strictly x=2..87, y=90..95)
    hline(img, 3, 86, 95, kuro[0])
    hline(img, 4, 87, 94, asph[0])
    for y in range(90, 95):
        px(img, 85, y, kuro[0])
        px(img, 86, y, asph[0])
        if y >= 92:
            px(img, 87, y, asph[1])

    # 2. Lower Stone Plinth (x=2..85, y=84..94)
    for y in range(84, 95):
        for x in range(2, 86):
            if y == 84:
                px(img, x, y, cw[4] if x < 54 else cw[3])
            elif y == 94:
                px(img, x, y, kuro[0] if x > 3 else stone[0])
            else:
                row_s = (y - 85) // 3
                off = 5 if row_s % 2 == 1 else 0
                mortar = ((x + off) % 9 == 0) or (y in (87, 90))
                if x in (2, 85):
                    col = stone[0]
                elif mortar:
                    col = flag[1] if x < 64 else flag[0]
                else:
                    hv = h2((x + off) // 9, row_s, 71) % 3
                    ramp = flag if hv != 2 else stone
                    idx = 4 if x < 44 else (3 if x < 68 else 2)
                    if y in (85, 88, 91) and (x + off) % 9 in (1, 2):
                        idx = min(5, idx + 1)
                    col = ramp[idx]
                px(img, x, y, col)

    # 3. Dark Braced Barn Timber Facade (x=3..84, y=56..83)
    for y in range(56, 84):
        course = (y - 56) // 4
        cy = (y - 56) % 4
        for x in range(3, 85):
            if x in (3, 84):
                px(img, x, y, dwood[0])
                continue
            # Structural vertical barn posts (corners x=4..6, 81..83; portal posts x=32..34, 52..54)
            if x in (4, 5, 6, 32, 33, 34, 52, 53, 54, 81, 82, 83):
                if x in (4, 32, 52, 81):
                    col = wood[3] if x < 60 else dwood[4]
                elif x in (6, 34, 54, 83):
                    col = dwood[1]
                else:
                    col = dwood[4] if x < 60 else dwood[3]
                if y < 60:
                    col = dwood[0] if y < 58 else dwood[1]
                px(img, x, y, col)
                continue

            # Dark horizontal barn planks
            rdim = 1 if x > 62 else 0
            if y <= 57:
                col = dwood[0]
            elif y == 58:
                col = dwood[1]
            elif y == 59:
                col = dwood[2]
            else:
                if cy == 0:
                    col = dwood[1]
                elif cy == 1:
                    col = wood[3 - rdim] if course % 2 == 0 else dwood[5 - rdim]
                elif cy == 2:
                    col = dwood[4 - rdim] if course % 2 == 0 else wood[2]
                else:
                    col = dwood[2]
            px(img, x, y, col)

    # Diagonal knee-braces in outer bays (top corners of bays)
    for i in range(10):
        # Left bay corner braces
        px(img, 7 + i, 69 - i, wood[4])
        px(img, 8 + i, 69 - i, cedar[3])
        px(img, 31 - i, 69 - i, wood[4])
        px(img, 30 - i, 69 - i, dwood[3])
        # Right bay corner braces
        px(img, 55 + i, 69 - i, wood[3])
        px(img, 56 + i, 69 - i, dwood[4])
        px(img, 80 - i, 69 - i, wood[3])
        px(img, 79 - i, 69 - i, dwood[2])

    # 4. Symmetrical Glowing-Amber Shuttered Windows (x=13..26 and x=59..72, y=66..80)
    for wx0, wx1 in ((13, 26), (59, 72)):
        # Open wooden louvered shutters flanking each window (3px wide each side)
        for sx0, sx1, is_left in ((wx0 - 3, wx0 - 1, True), (wx1 + 1, wx1 + 3, False)):
            rect(img, sx0, 66, sx1, 80, dwood[0])
            for sy in range(67, 80):
                slat = cedar[3] if (sy % 2 == 0 and is_left) else wood[2 if not is_left else 3]
                if wx0 > 40 and not is_left:
                    slat = dwood[3] if sy % 2 == 0 else dwood[2]
                px(img, sx0 + 1, sy, slat)
            # Iron shutter strap hinges
            px(img, sx0 + 1, 69, steel[2])
            px(img, sx0 + 1, 77, steel[2])
        draw_glowing_window(img, wx0, 66, wx1, 80, mullion_cols=2, mullion_rows=2, snow_sill=True)

    # 5. Centered Wide Double Timber Entrance Door (EXACT x=35..51, y=66..94)
    # Heavy barn timber lintel beam (x=33..53, y=63..65)
    rect(img, 33, 63, 53, 65, dwood[0])
    hline(img, 34, 52, 64, cedar[4])
    hline(img, 39, 47, 64, orange[4])  # Warm lantern bounce on lintel
    hline(img, 34, 52, 65, wood[3])

    # Outer frame & double leaves x=35..51, y=66..93 (center split x=43)
    rect(img, 35, 66, 51, 93, dwood[0])
    for y in range(67, 93):
        for x in range(36, 51):
            if x == 43:
                col = dwood[0]
            else:
                plank = (x - 36) // 2
                col = wood[4] if plank % 2 == 0 else cedar[3]
                if x > 45:
                    col = wood[3] if plank % 2 == 0 else dwood[4]
                if y < 70:
                    # Warm lantern glow across top of barn doors
                    col = cedar[5] if 40 <= x <= 46 and x != 43 else col
                if y == 92:
                    col = dwood[1]
            px(img, x, y, col)

    # Horizontal timber rails & diagonal X cross-bracing on each leaf
    for y in (68, 79, 80, 90):
        for x in range(36, 51):
            if x != 43:
                px(img, x, y, cedar[4] if x < 43 else wood[4])
    # Diagonal cross-braces on left leaf (x=36..42) and right leaf (x=44..50)
    for dy in range(10):
        lx = 36 + round(dy * 6 / 9)
        rx = 50 - round(dy * 6 / 9)
        # Upper X-panel (y=69..78)
        px(img, lx, 69 + dy, cedar[4])
        px(img, 42 - (lx - 36), 69 + dy, wood[3])
        px(img, rx, 69 + dy, cedar[3])
        px(img, 44 + (50 - rx), 69 + dy, dwood[4])
        # Lower X-panel (y=81..90)
        px(img, lx, 81 + dy, cedar[4])
        px(img, 42 - (lx - 36), 81 + dy, wood[3])
        px(img, rx, 81 + dy, cedar[3])
        px(img, 44 + (50 - rx), 81 + dy, dwood[4])

    # Wrought-iron strap hinges & rivets + brass ring handles
    for hy in (70, 89):
        for hx in range(35, 41):
            px(img, hx, hy, steel[3] if hx % 2 == 0 else steel[1])
        for hx in range(46, 52):
            px(img, hx, hy, steel[2] if hx % 2 == 0 else steel[1])
    # Brass ring pulls near center seam
    for rx_h in (41, 45):
        px(img, rx_h, 80, yellow[5])
        px(img, rx_h, 81, yellow[3])
        px(img, rx_h, 82, orange[3])

    # Stone barn threshold ramp (x=34..52, y=93..94)
    hline(img, 34, 52, 93, stone[5])
    hline(img, 38, 48, 93, stone[6])
    hline(img, 34, 52, 94, flag[2])
    px(img, 34, 94, stone[0])
    px(img, 52, 94, stone[0])

    # Overhead Barn Lantern (x=41..45, y=57..63)
    px(img, 43, 57, steel[1])
    hline(img, 42, 44, 58, steel[2])
    for y in range(59, 63):
        px(img, 41, y, steel[1])
        px(img, 42, y, orange[5] if y <= 60 else orange[4])
        px(img, 43, y, yellow[5])
        px(img, 44, y, orange[4] if y <= 60 else red[3])
        px(img, 45, y, steel[0])
    hline(img, 42, 44, 63, steel[1])

    # 6. Foundation Props: Stacked Wooden Crates (left x=6..16, y=83..94) & Split Firewood (right x=72..83, y=85..94)
    # Left stacked supply crates with snow cap
    rect(img, 6, 85, 15, 93, dwood[0])
    for y in range(86, 93):
        for x in range(7, 15):
            col = cedar[4] if (x == 7 or y == 86 or x - 7 == y - 86) else cedar[3]
            if x >= 13:
                col = wood[3]
            px(img, x, y, col)
    hline(img, 6, 15, 84, white[6])
    hline(img, 7, 14, 85, cw[3])
    # Small top crate (x=8..13, y=81..84)
    rect(img, 8, 81, 13, 84, dwood[0])
    rect(img, 9, 82, 12, 83, cedar[4])
    hline(img, 8, 13, 80, white[6])
    hline(img, 9, 12, 81, cw[4])

    # Right stacked split firewood logs under snow-draped plank (x=72..83, y=85..94)
    rect(img, 72, 86, 83, 93, dwood[0])
    for ly in (88, 90, 92):
        for lx in range(73, 83, 2):
            px(img, lx, ly, cream[5] if (lx + ly) % 4 == 0 else cedar[5])
            px(img, lx + 1, ly, cedar[3])
            px(img, lx, ly - 1, wood[2])
            px(img, lx + 1, ly - 1, dwood[2])
    hline(img, 71, 84, 85, white[6])
    hline(img, 72, 83, 86, cw[3])
    hline(img, 79, 84, 85, cw[5])

    # 7. Broad Pitched Timber-Shingle Roof + Windswept Snowdrifts (y=12..56, x=1..86)
    for y in range(12, 57):
        if y <= 34:
            t = (y - 12) / 22.0
            xl = round(15 - 14 * t)
            xr = round(72 + 14 * t)
        else:
            xl, xr = 1, 86

        barge_l = xl + (2 if y > 20 else 1)
        barge_r = xr - (2 if y > 20 else 1)
        sh_row = (y - 12) // 4
        sh_cy = (y - 12) % 4
        stag = 4 if sh_row % 2 == 1 else 0

        for x in range(xl, xr + 1):
            # Windswept snowdrifts thicker on left-center, scalloped down over timber shakes
            wave = (
                3.6 * math.sin(x * 0.16 + 0.3)
                + 2.0 * math.cos(x * 0.39 + 1.1)
                - 0.04 * (x - 20)
            )
            snow_bottom = 39.0 + wave

            if x == xl or x == xr:
                px(img, x, y, tile[1] if y <= snow_bottom - 1 else dwood[0])
                continue
            if y == 56:
                px(img, x, y, dwood[0])
                continue

            if y <= snow_bottom:
                depth = snow_bottom - y
                rf = (x - xl) / max(1.0, (xr - xl))
                if y <= 13:
                    col = tile[2] if y == 12 else white[6]
                elif depth < 1.1:
                    col = cw[0] if rf > 0.55 else cw[1]
                elif depth < 2.7:
                    col = cw[2] if rf > 0.45 else cw[3]
                else:
                    # Crisp windswept diagonal snow ridge highlights
                    ridge_band = (x + y * 2) % 19
                    if rf < 0.46 and y < 28:
                        col = white[6]
                    elif rf < 0.65 and y < 34:
                        col = white[5] if ridge_band > 3 else white[6]
                    elif rf < 0.79:
                        col = cw[5] if ridge_band > 2 else cw[4]
                    elif rf < 0.90:
                        col = cw[4]
                    else:
                        col = cw[3]
                px(img, x, y, col)
                continue

            if x <= barge_l or x >= barge_r:
                col = wood[4] if x <= barge_l else dwood[3]
                if y % 5 == 0:
                    col = dwood[1]
                px(img, x, y, col)
                continue

            # Overhanging eave snowdrifts (y=52..55)
            eave_snow = (
                (6 <= x <= 20)
                or (28 <= x <= 38)
                or (49 <= x <= 63)
                or (71 <= x <= 82)
            )
            if y >= 52 and eave_snow:
                ptop = 52 + (1 if x in (6, 20, 28, 38, 49, 63, 71, 82) else 0)
                if y >= ptop:
                    if y == ptop:
                        col = white[6] if x < 55 else cw[5]
                    elif y == 55:
                        col = cw[1] if x > 50 else cw[2]
                    else:
                        col = cw[4] if x < 55 else cw[3]
                    px(img, x, y, col)
                    continue

            # Staggered weathered timber-shake shingles
            sx = (x + stag) % 7
            tid = h2((x + stag) // 7, sh_row, 89) % 4
            rsh = 1 if x > 56 else 0
            if sh_cy == 3:
                col = dwood[0] if sx == 0 else dwood[1]
            elif sx == 0:
                col = dwood[1]
            else:
                idx = max(1, min(5, 4 - rsh + (1 if (sh_cy == 0 and tid == 0) else 0) - (1 if tid == 3 else 0)))
                col = wood[idx] if tid != 2 else soil[min(4, idx)]
            if y - snow_bottom < 1.5:
                col = dwood[1]
            px(img, x, y, col)

    # 8. Central Barn Hayloft Dormer / Hoist Peak (x=36..50, y=10..27, peak strictly at y=10)
    for y in range(10, 26):
        hw = min(8, (y - 9))
        gx0, gx1 = 43 - hw, 43 + hw
        for x in range(gx0, gx1 + 1):
            if y <= 10 + hw:
                # Snow-capped mini-gable roof slopes
                if y - 10 >= hw - 1:
                    col = white[6] if x <= 43 else cw[4]
                    if x in (gx0, gx1):
                        col = tile[2]
                    px(img, x, y, col)
                elif y - 10 == hw - 2:
                    px(img, x, y, cw[2] if x > 43 else cw[3])
            else:
                # Dormer timber face & dark hayloft louver
                if x in (gx0, gx1):
                    px(img, x, y, dwood[0])
                elif 40 <= x <= 46 and 16 <= y <= 23:
                    if x in (40, 46) or y in (16, 23):
                        px(img, x, y, cedar[3] if x < 44 else wood[3])
                    else:
                        px(img, x, y, dwood[0] if y % 2 == 0 else dwood[3])
                else:
                    px(img, x, y, wood[3] if x < 43 else dwood[3])
    # Hayloft hoist beam & brass pulley hook (x=43, y=15..19)
    px(img, 43, 15, cedar[5])
    px(img, 43, 16, cedar[4])
    px(img, 43, 17, yellow[4])
    hline(img, 38, 48, 25, cw[3])
    hline(img, 39, 46, 24, white[5])

    # 9. Eave Icicles (y=55..62)
    for ix, ilen in ((8, 6), (16, 4), (31, 6), (37, 4), (50, 5), (56, 7), (73, 5), (80, 4)):
        draw_icicle(img, ix, 55, ilen)

    return img


# ===========================================================================
# 3. fs-p2-bd-wizard-tower-wizard-tower.png (176x256 = 11x16 tiles)
#    MAJOR HERO LANDMARK: 3/4 Top-Down Cylindrical Astral / Wizard Tower
#    Tower strictly in x=16..98, y=8..255 | x=104..175 100% TRANSPARENT!
#    Short base contact shadow only at x=91..103, y=239..252
#    Door: x=44..67, y=198..236 | Steps: x=34..78, y=236..255
# ===========================================================================
def gen_wizard_tower() -> Image.Image:
    img = Image.new("RGBA", (176, 256), CLEAR)
    cx = 56

    stone = P["stone"]
    conc = P["concrete"]
    pave = P["pavement"]
    ibushi = P["ibushi"]
    kawara = P["kawara"]
    steel = P["steel"]
    kuro = P["kuro"]
    asph = P["asphalt"]
    ink = P["ink"]
    navy = P["navy"]
    blue = P["blue"]
    glass = P["glass"]
    teal = P["teal"]
    yellow = P["yellow"]
    orange = P["orange"]
    rooft = P["rooftile"]
    red = P["red"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    moss = P["moss"]
    cream = P["cream"]

    def cyl_curve(x: int, rx: float, depth: float) -> float:
        u = (x - cx) / max(1.0, rx)
        if abs(u) >= 1.0:
            return 0.0
        return depth * math.sqrt(max(0.0, 1.0 - u * u))

    def ashlar_pixel(x: int, y: int, rx: int, curve_depth: float, course_h: int = 6, seed_tag: int = 1) -> RGBA:
        dx = x - cx
        u = dx / float(rx)
        if dx == -rx:
            return pave[0]
        if dx == rx:
            return ink[0]

        yc = y - cyl_curve(x, rx, curve_depth)
        course = int(math.floor(yc / course_h))
        in_y = yc - course * course_h

        # Foreshortened angular stone block columns around the cylinder
        theta = math.asin(max(-0.999, min(0.999, u)))  # -pi/2 .. +pi/2
        stag = 0.22 if (course % 2 == 1) else 0.0
        col_ang = (theta + 1.6 + stag) / 0.36
        block_col = int(math.floor(col_ang))
        frac_x = col_ang - block_col

        # Mortar joint detection (1px crisp horizontal & vertical joints)
        ang_step = 1.0 / max(2.5, rx * math.cos(theta) * 0.36)
        is_h_mortar = in_y < 1.0
        is_v_mortar = frac_x < min(0.24, ang_step)

        # Cylindrical lighting tone (0..6, sunlit upper-left u ~ -0.55, shadowed right u > 0.30)
        if u < -0.78:
            lit = 4
        elif u < -0.35:
            lit = 5
        elif u < 0.05:
            lit = 4
        elif u < 0.38:
            lit = 3
        elif u < 0.72:
            lit = 2
        elif u < 0.89:
            lit = 1
        else:
            lit = 2  # subtle cool rim bounce on far right cylinder edge

        hv = h2(block_col + 50, course + 50, seed_tag)
        ramp_pick = hv % 4
        ramp = stone if ramp_pick == 0 else (conc if ramp_pick == 1 else (ibushi if ramp_pick == 2 else pave))
        max_i = len(ramp) - 1

        if is_h_mortar or is_v_mortar:
            m_idx = max(0, lit - 2)
            return pave[min(len(pave) - 1, m_idx)] if u > 0.1 else stone[min(len(stone) - 1, max(1, m_idx))]

        # Subtle stone block tone variation + top bevel highlight
        delta = (1 if (hv >> 3) % 5 == 0 else 0) - (1 if (hv >> 5) % 5 == 0 else 0)
        if 1.0 <= in_y < 2.0 and frac_x > 0.25 and u < 0.35:
            delta += 1
        # Occasional hairline crack or alpine moss speck
        if (hv >> 7) % 29 == 0 and 2.2 <= in_y <= 3.5 and 0.4 < frac_x < 0.65:
            return moss[2 if u < 0.2 else 1]

        idx = max(1, min(max_i, lit + delta))
        return ramp[idx]

    # -----------------------------------------------------------------------
    # A. Short subtle base contact shadow on bottom-right ONLY (x=91..103, y=239..252)
    #    Strictly x <= 103 so x=104..175 has ZERO opaque pixels!
    # -----------------------------------------------------------------------
    for y in range(239, 253):
        span_t = 1.0 - abs(y - 245.5) / 7.5
        x_end = min(103, 92 + round(11.0 * span_t))
        for x in range(90, x_end + 1):
            px(img, x, y, kuro[0] if x < x_end - 2 else asph[0])

    # -----------------------------------------------------------------------
    # B. Cylindrical Shafts & Flared Ground Plinth (drawn back-to-front)
    # -----------------------------------------------------------------------
    # 1) Upper Observatory Tier (y=111..149, x=24..88, rx=32) + Middle Chamber Tier (y=158..198, x=24..88, rx=32)
    for y in range(111, 199):
        for x in range(cx - 32, cx + 32 + 1):
            px(img, x, y, ashlar_pixel(x, y, 32, 5.0, course_h=6, seed_tag=101))

    # Decorative carved stone belt course between Middle Chamber and Ground Entry Base (y_edge=193, curve=5.0, rx=33)
    for x in range(cx - 33, cx + 33 + 1):
        yc = round(193 + cyl_curve(x, 33, 5.0))
        u = (x - cx) / 33.0
        top_c = stone[6] if u < -0.1 else (conc[4] if u < 0.4 else pave[2])
        mid_c = conc[4] if u < 0.0 else (pave[3] if u < 0.45 else pave[1])
        dentil = ((x - cx) % 4 == 0) and abs(u) < 0.88
        if abs(x - cx) == 33:
            vline(img, x, yc, yc + 4, ink[0] if x > cx else pave[0])
        else:
            px(img, x, yc, pave[1])
            px(img, x, yc + 1, top_c)
            px(img, x, yc + 2, yellow[3] if (dentil and u < 0.3) else (yellow[1] if dentil else mid_c))
            px(img, x, yc + 3, pave[1] if u < 0.2 else pave[0])
            px(img, x, yc + 4, ink[0] if u > 0.25 else pave[1])

    # 2) Ground Entry Base upper cylinder (y=196..232, rx=34 -> x=22..90)
    for y in range(196, 234):
        for x in range(cx - 34, cx + 34 + 1):
            yc_belt = round(197 + cyl_curve(x, 33, 5.0))
            if y > yc_belt:
                col = ashlar_pixel(x, y, 34, 5.5, course_h=6, seed_tag=202)
                if y == yc_belt + 1 and abs(x - cx) < 34:
                    col = pave[0] if x > cx else pave[1]
                px(img, x, y, col)

    # 3) Flared Stone Buttress Plinth (x=18..94, rx=38, y_edge=225..246 curving +7px in front)
    for x in range(cx - 38, cx + 38 + 1):
        dx = abs(x - cx)
        u = (x - cx) / 38.0
        y_top = round(225 + cyl_curve(x, 38, 6.5))
        y_bot = round(244 + cyl_curve(x, 38, 7.5))
        for y in range(y_top, y_bot + 1):
            if dx == 38:
                px(img, x, y, ink[0] if x > cx else stone[0])
            elif y == y_bot:
                px(img, x, y, kuro[0] if x > cx - 10 else stone[0])
            elif y == y_top:
                px(img, x, y, stone[1] if u < 0 else pave[0])
            elif y <= y_top + 3:
                # Sloped 3/4 flared stone water-table bevel
                if u < -0.25:
                    col = stone[6] if y == y_top + 1 else conc[5]
                elif u < 0.25:
                    col = conc[5] if y == y_top + 1 else stone[4]
                elif u < 0.68:
                    col = pave[4] if y == y_top + 1 else pave[3]
                else:
                    col = pave[2]
                if (x - cx) % 7 == 0:
                    col = pave[2] if u < 0.2 else pave[1]
                px(img, x, y, col)
            else:
                col = ashlar_pixel(x, y, 38, 7.0, course_h=6, seed_tag=303)
                # Ground damp/weathering near bottom of plinth
                if y >= y_bot - 2 and dx < 37:
                    col = moss[1] if (x + y) % 9 == 0 else (pave[1] if u < 0.1 else pave[0])
                px(img, x, y, col)

        # Flanking carved buttress spurs on left (x=23..29) and right (x=83..89)
        if 23 <= x <= 29 or 83 <= x <= 89:
            by0 = y_top + 4
            by1 = y_bot + 1
            is_l = x < cx
            for y in range(by0, by1 + 1):
                if x in (23, 29, 83, 89) or y == by1:
                    px(img, x, y, stone[0] if is_l else ink[0])
                elif y <= by0 + 2:
                    px(img, x, y, stone[6] if is_l else pave[4])
                else:
                    px(img, x, y, stone[4] if is_l else pave[2])

    # -----------------------------------------------------------------------
    # C. Windows on Upper Observatory Tier & Middle Chamber Tier
    # -----------------------------------------------------------------------
    def draw_arched_tower_window(
        wx0: int,
        wy0: int,
        wx1: int,
        wy1: int,
        style: str,
        pointed: bool = True,
    ) -> None:
        wcx = (wx0 + wx1) / 2.0
        hrx = (wx1 - wx0) / 2.0
        arch_h = 6 if pointed else 5
        u_win = (wcx - cx) / 32.0
        frame_hi = stone[6] if u_win < 0.15 else conc[4]
        frame_mid = stone[4] if u_win < 0.15 else pave[3]
        frame_sh = pave[1] if u_win < 0.15 else pave[0]

        for y in range(wy0, wy1 + 1):
            for x in range(wx0, wx1 + 1):
                if y < wy0 + arch_h:
                    t = (y - wy0) / float(arch_h)
                    allow = hrx * (t ** 0.68 if pointed else math.sqrt(max(0.0, 1.0 - (1.0 - t) ** 2)))
                    dist = abs(x - wcx)
                    if dist > allow + 1.1:
                        continue
                    if dist >= allow - 0.3:
                        px(img, x, y, frame_hi if x <= wcx else frame_mid)
                        continue
                    if dist >= allow - 1.3:
                        px(img, x, y, kuro[0])
                        continue
                else:
                    if x in (wx0, wx1):
                        px(img, x, y, frame_hi if x == wx0 else frame_mid)
                        continue
                    if x in (wx0 + 1, wx1 - 1):
                        px(img, x, y, frame_sh if x == wx0 + 1 else kuro[1])
                        continue

                # Interior glowing stained glass
                gx_t = (x - (wx0 + 2)) / max(1.0, (wx1 - wx0 - 4))
                gy_t = (y - (wy0 + 2)) / max(1.0, (wy1 - wy0 - 3))
                if style == "amber":
                    r = math.hypot(gx_t - 0.42, gy_t - 0.35)
                    col = (
                        yellow[5]
                        if r < 0.28
                        else (yellow[4] if r < 0.52 else (orange[4] if r < 0.82 else orange[3]))
                    )
                elif style == "cobalt":
                    r = math.hypot(gx_t - 0.38, gy_t - 0.30)
                    col = (
                        glass[6]
                        if r < 0.22
                        else (blue[5] if r < 0.44 else (blue[4] if r < 0.72 else (blue[2] if gy_t < 0.75 else navy[2])))
                    )
                else:
                    # Astral centerpiece window: golden star core + azure-indigo stained glass
                    r = math.hypot(gx_t - 0.50, gy_t - 0.36)
                    if r < 0.22:
                        col = yellow[5]
                    elif r < 0.36:
                        col = orange[4]
                    elif gy_t < 0.55:
                        col = blue[4] if gx_t < 0.55 else blue[3]
                    else:
                        col = teal[3] if 0.3 < gx_t < 0.7 and gy_t > 0.75 else navy[3]

                # Crisp gothic mullion & diamond leadwork
                mid_x = round(wcx)
                if x == mid_x or y == wy0 + arch_h + (wy1 - wy0 - arch_h) // 2:
                    col = kuro[1]
                elif pointed and y < wy0 + arch_h + 3 and abs(abs(x - mid_x) - (wy0 + arch_h + 3 - y)) == 0:
                    col = kuro[1]
                px(img, x, y, col)

        # Projecting carved stone window sill (wy1+1 .. wy1+2)
        hline(img, wx0 - 1, wx1 + 1, wy1 + 1, cream[5] if style == "amber" else frame_hi)
        hline(img, wx0 - 1, wx1 + 1, wy1 + 2, frame_sh)
        px(img, wx0 - 1, wy1 + 2, ink[0])
        px(img, wx1 + 1, wy1 + 2, ink[0])

    # Upper Observatory Tier: two tall pointed gothic arched windows (y=120..142)
    draw_arched_tower_window(34, 120, 46, 142, style="amber", pointed=True)
    draw_arched_tower_window(65, 120, 77, 142, style="cobalt", pointed=True)

    # Carved brass-and-stone celestial astrolabe medallion between upper windows (x=53..59, y=126..134)
    for y in range(126, 135):
        for x in range(53, 60):
            d = math.hypot(x - 56, y - 130)
            if d <= 3.6:
                if d >= 2.7:
                    px(img, x, y, stone[1] if x > 56 else stone[5])
                elif x == 56 or y == 130:
                    px(img, x, y, yellow[4])
                else:
                    px(img, x, y, navy[2])
    px(img, 56, 130, yellow[5])

    # Middle Chamber Tier: three tall arched stained-glass windows (y=165..187)
    draw_arched_tower_window(29, 165, 39, 185, style="amber", pointed=False)
    draw_arched_tower_window(49, 167, 63, 188, style="astral", pointed=True)
    draw_arched_tower_window(73, 165, 83, 185, style="cobalt", pointed=False)

    # -----------------------------------------------------------------------
    # D. Mid Balcony Ring (y=146..162, x=20..92, rx=36)
    # -----------------------------------------------------------------------
    # Cast shadow from balcony onto Middle Chamber shaft below
    for x in range(cx - 32, cx + 32 + 1):
        ys = round(155 + cyl_curve(x, 36, 6.0))
        for dy in range(1, 4):
            if abs(x - cx) < 32:
                px(img, x, ys + dy, ink[0] if dy == 1 else pave[0])

    # Visible 3/4 back-side stone walkway floor on outer flanks (x=20..25 and x=87..92)
    for x in range(cx - 36, cx + 36 + 1):
        y_front = round(151 + cyl_curve(x, 36, 6.0))
        y_back = round(151 - 2.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 36.0) ** 2)))
        if abs(x - cx) >= 31:
            for y in range(y_back, y_front):
                px(img, x, y, stone[5] if x < cx else pave[3])

        # Curved stone balcony deck slab & corbel brackets (height 5px)
        u = (x - cx) / 36.0
        dx = abs(x - cx)
        for dy in range(5):
            y = y_front + dy
            if dx == 36:
                col = ink[0] if x > cx else stone[0]
            elif dy == 0:
                col = stone[6] if u < -0.1 else (conc[5] if u < 0.35 else pave[3])
            elif dy == 1:
                col = stone[5] if u < 0.0 else (conc[4] if u < 0.4 else pave[2])
                if (x - cx) % 6 == 0:
                    col = pave[2] if u < 0.2 else pave[1]
            elif dy == 2:
                col = pave[3] if u < 0.1 else pave[1]
            elif dy == 3:
                corbel = (x - cx) % 5 in (0, 1)
                col = (stone[4] if u < 0.1 else pave[2]) if corbel else pave[0]
            else:
                col = ink[0] if u > 0.15 else stone[0]
            px(img, x, y, col)

    # Carved Mahogany & Brass Balustrade (y=146..157, foreshortened vertical balusters + curved rail)
    baluster_angles = [-1.42, -1.22, -1.00, -0.78, -0.55, -0.32, -0.10, 0.10, 0.32, 0.55, 0.78, 1.00, 1.22, 1.42]
    baluster_xs = {cx + round(35.0 * math.sin(a)) for a in baluster_angles}
    brass_post_xs = {cx - 35, cx - 20, cx, cx + 20, cx + 35}

    for x in range(cx - 35, cx + 35 + 1):
        u = (x - cx) / 35.0
        y_deck = round(151 + cyl_curve(x, 36, 6.0))
        y_rail = y_deck - 5
        # Vertical balusters
        if x in brass_post_xs:
            for y in range(y_rail - 1, y_deck):
                px(img, x, y, yellow[5] if y == y_rail - 1 else (yellow[3] if u < 0.2 else yellow[1]))
        elif x in baluster_xs:
            for y in range(y_rail + 1, y_deck):
                px(img, x, y, cedar[3] if u < 0.0 else (wood[3] if u < 0.4 else dwood[2]))
        # Continuous curved mahogany handrail (2px tall)
        px(img, x, y_rail, cedar[5] if u < -0.15 else (cedar[3] if u < 0.35 else wood[2]))
        px(img, x, y_rail + 1, dwood[1] if u < 0.3 else dwood[0])

    # -----------------------------------------------------------------------
    # E. Grand Stone Archway & Oak-and-Iron Door (EXACT x=44..67, y=198..236)
    #    + Curved Three-Tier Stone Entrance Steps (EXACT x=34..78, y=236..255)
    # -----------------------------------------------------------------------
    # Carved radial-voussoir stone archway surround (x=39..72, y=193..236)
    arch_cy = 209
    for y in range(193, 237):
        for x in range(39, 73):
            dx = x - 55.5
            if y < arch_cy:
                dy = arch_cy - y
                r = math.hypot(dx / 1.02, dy)
                if 11.8 < r <= 16.8:
                    ang = math.atan2(dy, dx)
                    joint = int(round(ang * 9.0 / math.pi * 10)) % 10 == 0
                    if r > 15.8 or r < 12.6:
                        col = stone[1] if dx > 3 else stone[5]
                        if r < 12.6:
                            col = ink[0]
                    elif joint:
                        col = pave[2]
                    else:
                        # Warm keystone lantern bounce near top center
                        if abs(dx) < 5.5 and y < 201:
                            col = cream[6] if dx < 0 else cream[4]
                        else:
                            col = stone[6] if dx < -2 else (conc[5] if dx < 5 else pave[3])
                    px(img, x, y, col)
            else:
                # Vertical stone jambs x=39..43 and x=68..72
                if 39 <= x <= 43 or 68 <= x <= 72:
                    is_l = x <= 43
                    if x in (39, 72):
                        col = stone[1] if is_l else ink[0]
                    elif x in (43, 68):
                        col = ink[0]
                    elif (y - 209) % 6 == 0:
                        col = pave[2] if is_l else pave[1]
                    else:
                        col = stone[5] if is_l else conc[4]
                    px(img, x, y, col)

    # Recessed Double Oak-and-Iron Door strictly at x=44..67, y=198..236
    for y in range(198, 237):
        for x in range(44, 68):
            dx = x - 55.5
            if y < 209:
                r = math.hypot(dx, (209 - y) * 1.08)
                if r > 12.2:
                    continue
                if r > 10.7:
                    px(img, x, y, ink[0])
                    continue

            # Center meeting stile x=55..56 & outer recessed shadow x=44, 67
            if x in (44, 67):
                col = dwood[0]
            elif x == 55:
                col = dwood[1]
            elif x == 56:
                col = dwood[0]
            else:
                plank = (x - 45) // 3
                glow_d = math.hypot(dx, y - 200)
                if glow_d < 8.5:
                    col = cedar[5] if plank % 2 == 0 else cedar[4]
                elif glow_d < 15.0:
                    col = cedar[3] if plank % 2 == 0 else wood[4]
                else:
                    col = wood[3] if (plank % 2 == 0 and x < 56) else (wood[2] if x > 56 else dwood[4])
                if (x - 45) % 3 == 0:
                    col = dwood[2] if y > 206 else wood[2]
            px(img, x, y, col)

    # Ornate wrought-iron strap hinges, brass arch studs, and twin brass ring knockers
    for hy in (210, 221, 231):
        for hx in range(45, 53):
            px(img, hx, hy, steel[4] if hx % 2 == 1 else steel[2])
            px(img, hx, hy + 1, kuro[1])
        for hx in range(59, 67):
            px(img, hx, hy, steel[3] if hx % 2 == 1 else steel[1])
            px(img, hx, hy + 1, kuro[0])
    # Brass studs along upper rail & arch
    for sx, sy in ((47, 205), (50, 202), (53, 200), (58, 200), (61, 202), (64, 205), (48, 215), (63, 215)):
        px(img, sx, sy, yellow[4])
    # Twin brass ring knockers (x=52..53 and x=58..59, y=217..220)
    for kx in (52, 58):
        px(img, kx, 217, yellow[5])
        px(img, kx + 1, 217, yellow[4])
        px(img, kx, 218, yellow[4])
        px(img, kx + 1, 219, yellow[3])
        px(img, kx, 219, orange[3])

    # Keystone Wrought-Iron Lantern & Warm Glow (x=54..57, y=194..200)
    hline(img, 54, 57, 194, steel[1])
    for y in range(195, 199):
        px(img, 54, y, orange[4])
        px(img, 55, y, yellow[5])
        px(img, 56, y, yellow[5] if y <= 196 else yellow[4])
        px(img, 57, y, orange[3])
    hline(img, 54, 57, 199, steel[0])
    px(img, 55, 200, yellow[4])

    # Curved Three-Tier Stone Entrance Steps strictly at x=34..78, y=236..255
    step_tiers = [
        # (rx_tier, y_back, y_front_base,curve_d, riser_h)
        (22, 246, 250, 2.2, 3),  # Bottom Tier 3: x=34..78, reaches y=255
        (19, 241, 244, 2.2, 3),  # Middle Tier 2: x=37..75
        (16, 236, 239, 2.0, 3),  # Top Landing Tier 1: x=40..72
    ]
    for rx_s, yb, yf_base, cd, rh in step_tiers:
        for x in range(cx - rx_s, cx + rx_s + 1):
            u = (x - cx) / float(rx_s)
            yf = round(yf_base + cyl_curve(x, rx_s, cd))
            dx = abs(x - cx)
            # Tread top surface (yb .. yf)
            for y in range(yb, yf + 1):
                if dx == rx_s:
                    px(img, x, y, stone[0] if x < cx else ink[0])
                elif y == yf:
                    px(img, x, y, stone[6] if u < 0.25 else conc[5])
                else:
                    joint = (x - cx) % 7 == 0 and y > yb
                    if joint:
                        col = conc[3] if u < 0.2 else pave[2]
                    elif abs(x - cx) < 7 and yb == 236 and y < 239:
                        col = cream[5]  # warm door-lantern light spill on top landing
                    else:
                        col = stone[5] if u < 0.1 else (conc[4] if u < 0.5 else pave[3])
                    px(img, x, y, col)
            # Vertical curved stone riser (yf+1 .. yf+rh)
            for ry in range(1, rh + 1):
                y = yf + ry
                if y > 255:
                    continue
                if dx == rx_s or (ry == rh and yb == 246):
                    col = ink[0] if x >= cx - 6 else stone[0]
                elif ry == rh:
                    col = kuro[0]
                elif (x - cx) % 7 == 0:
                    col = pave[1] if u < 0.1 else pave[0]
                else:
                    col = stone[3] if u < -0.15 else (pave[2] if u < 0.35 else pave[1])
                px(img, x, y, col)

    # Low stone cheek blocks flanking upper steps (x=35..39 and x=73..77, y=239..247)
    for bx0, bx1, is_l in ((35, 39, True), (73, 77, False)):
        rect(img, bx0, 239, bx1, 247, stone[0] if is_l else ink[0])
        hline(img, bx0 + 1, bx1 - 1, 240, stone[6] if is_l else pave[4])
        rect(img, bx0 + 1, 241, bx1 - 1, 246, stone[4] if is_l else pave[2])

    # -----------------------------------------------------------------------
    # F. Ornate Cantilevered Stone Cornice & Battlement Rim (y=102..115, x=18..94)
    # -----------------------------------------------------------------------
    # Deep overhang shadow cast onto top of Upper Observatory Tier
    for x in range(cx - 32, cx + 32 + 1):
        yc = round(108 + cyl_curve(x, 38, 6.0))
        for dy in range(1, 5):
            if abs(x - cx) < 32:
                px(img, x, yc + dy, ink[0] if dy <= 2 else pave[0])

    for x in range(cx - 38, cx + 38 + 1):
        u = (x - cx) / 38.0
        dx = abs(x - cx)
        yc = round(103 + cyl_curve(x, 38, 6.0))
        crenel = ((x - cx + 38) // 4) % 2 == 0
        top_off = 0 if crenel else 1
        for dy in range(top_off, 6):
            y = yc + dy
            if dx == 38:
                col = ink[0] if x > cx else stone[0]
            elif dy == top_off:
                col = stone[6] if u < -0.05 else (conc[5] if u < 0.4 else pave[3])
            elif dy <= 2:
                col = stone[5] if u < 0.0 else (conc[4] if u < 0.4 else pave[2])
            elif dy == 3:
                # Gilded astral trim groove
                col = yellow[4] if (u < 0.15 and dx % 3 == 0) else (pave[2] if u < 0.2 else pave[1])
            elif dy == 4:
                bracket = (x - cx) % 5 in (0, 1)
                col = (stone[4] if u < 0.1 else pave[2]) if bracket else ink[0]
            else:
                col = ink[0]
            px(img, x, y, col)

    # -----------------------------------------------------------------------
    # G. Conical Cobalt-Indigo Shingle Spire (y=20..108) + Celestial Finial (y=8..20)
    # -----------------------------------------------------------------------
    for y in range(20, 110):
        t = max(0.0, min(1.0, (y - 20) / 83.0))
        rx_cone = 1.6 + 32.4 * t + 4.0 * (t ** 2.1)
        x_min = cx - int(math.floor(rx_cone))
        x_max = cx + int(math.floor(rx_cone))
        for x in range(x_min, x_max + 1):
            u = (x - cx) / max(1.0, rx_cone)
            if abs(u) > 1.0:
                continue
            y_eave_here = 103.0 + 6.0 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 38.0) ** 2))
            if y > round(y_eave_here):
                continue

            # Outline along left & right cone slopes and curved eave bottom
            if x == x_min or x == x_max or y == round(y_eave_here):
                if y == round(y_eave_here) and x_min < x < x_max:
                    px(img, x, y, yellow[3] if u < 0.25 else navy[0])
                else:
                    px(img, x, y, blue[0] if x < cx else navy[0])
                continue

            # Curved shingle course coordinates on the cone
            yc_sh = y - 5.5 * (rx_cone / 38.0) * math.sqrt(max(0.0, 1.0 - u * u))
            sh_row = int(math.floor(yc_sh / 5.0))
            in_sy = yc_sh - sh_row * 5.0

            theta = math.asin(max(-0.999, min(0.999, u)))
            n_around = max(3.0, rx_cone * 0.42)
            stag = 0.5 if (sh_row % 2 == 1) else 0.0
            scol_f = (theta / math.pi + 0.5) * n_around + stag
            scol = int(math.floor(scol_f))
            fx = scol_f - scol

            # Scalloped shingle overlap & side seam
            seam = fx < 0.14 or in_sy > 4.1 - 0.5 * abs(fx - 0.5)
            hv = h2(scol + 20, sh_row + 20, 777)

            # Moonlit left slope -> rich cobalt mid -> deep indigo right slope
            if u < -0.62:
                tone = 4
            elif u < -0.25:
                tone = 5 if (hv % 3 == 0 and in_sy < 2.2) else 4
            elif u < 0.12:
                tone = 3
            elif u < 0.48:
                tone = 2
            elif u < 0.80:
                tone = 1
            else:
                tone = 2 if u > 0.88 else 1  # subtle twilight rim

            if seam:
                col = navy[max(0, min(4, tone - 1))] if u > -0.1 else blue[max(1, tone - 2)]
            else:
                use_navy = (hv % 4 == 0) or (u > 0.35 and hv % 2 == 0)
                if use_navy:
                    col = navy[max(1, min(5, tone))]
                else:
                    col = blue[max(1, min(5, tone))]

            # Gold scalloped eave trim band 2px above eave
            if 1.2 <= (y_eave_here - y) <= 2.4 and (x + y) % 2 == 0:
                col = yellow[4] if u < 0.2 else yellow[2]

            px(img, x, y, col)

    # Embroidered Gold Crescent Moon & Star Constellation Motifs on Spire
    # 1) Gold Crescent Moon (centered around x=52, y=52)
    for y in range(47, 58):
        for x in range(47, 57):
            d_outer = math.hypot(x - 51.5, y - 52.0)
            d_inner = math.hypot(x - 53.3, y - 51.2)
            if d_outer <= 4.3 and d_inner >= 3.2:
                px(img, x, y, yellow[5] if x <= 50 else (yellow[4] if y < 54 else orange[4]))
    # Companion star beside crescent
    px(img, 55, 50, yellow[5])
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        px(img, 55 + dx, 50 + dy, yellow[4])

    # 2) Crisp 4-point Golden Stars across the cobalt shingles
    stars = [
        (55, 34, True),
        (43, 66, True),
        (65, 62, True),
        (34, 83, True),
        (57, 79, True),
        (73, 86, False),
        (46, 94, False),
        (64, 95, False),
        (49, 41, False),
        (61, 46, False),
    ]
    for sx, sy, big in stars:
        px(img, sx, sy, yellow[5])
        if big:
            px(img, sx - 1, sy, yellow[4])
            px(img, sx + 1, sy, yellow[3])
            px(img, sx, sy - 1, yellow[4])
            px(img, sx, sy + 1, orange[4])
            px(img, sx, sy - 2, yellow[3])
            px(img, sx, sy + 2, yellow[2])
        else:
            px(img, sx - 1, sy, yellow[3])
            px(img, sx, sy - 1, yellow[4])

    # Faint golden constellation dots linking motifs
    for gx, gy in ((53, 38), (47, 59), (51, 72), (61, 70), (40, 89), (67, 74)):
        px(img, gx, gy, rooft[6] if gx < 58 else yellow[2])

    # 3) Gilded Brass Celestial Finial at Spire Apex (strictly starting at x=56, y=8)
    px(img, 56, 8, yellow[5])
    px(img, 56, 9, yellow[5])
    px(img, 56, 10, yellow[4])
    px(img, 55, 10, yellow[3])
    # Astrolabe ring & star finial (y=11..16, x=53..59)
    for y in range(11, 17):
        for x in range(53, 60):
            d = math.hypot(x - 56, y - 13.5)
            if 1.8 <= d <= 2.9 and not (x > 56 and 12 <= y <= 15 and d > 2.4):
                px(img, x, y, yellow[5] if x <= 56 else yellow[3])
    px(img, 56, 13, yellow[5])
    px(img, 56, 14, orange[4])
    # Brass spire mast & collar knop (y=17..21)
    vline(img, 56, 17, 21, yellow[4])
    vline(img, 55, 18, 21, yellow[5])
    vline(img, 57, 18, 21, yellow[2])
    hline(img, 54, 58, 20, yellow[4])
    px(img, 54, 20, yellow[5])
    px(img, 58, 20, yellow[1])

    return img


# ===========================================================================
# Verification & Summary Output
# ===========================================================================
def verify_image(
    path: Path,
    expected_size: tuple[int, int],
    transparent_x_ranges: list[tuple[int, int]],
) -> dict[str, int | str]:
    im = Image.open(path).convert("RGBA")
    assert im.size == expected_size, f"{path.name}: size {im.size} != {expected_size}"
    w, h = im.size
    pal_v = 0
    alpha_v = 0
    black_v = 0
    opaque_px = 0
    min_x, max_x = w, -1
    min_y, max_y = h, -1

    for y in range(h):
        for x in range(w):
            r, g, b, a = im.getpixel((x, y))
            if a not in (0, 255):
                alpha_v += 1
            if a > 0:
                opaque_px += 1
                min_x = min(min_x, x)
                max_x = max(max_x, x)
                min_y = min(min_y, y)
                max_y = max(max_y, y)
                if (r, g, b) == (0, 0, 0):
                    black_v += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pal_v += 1
                for tx0, tx1 in transparent_x_ranges:
                    assert not (tx0 <= x <= tx1), (
                        f"{path.name}: opaque pixel at ({x},{y}) violates transparent range x={tx0}..{tx1}"
                    )

    assert pal_v == 0, f"{path.name}: palette_violations={pal_v}"
    assert alpha_v == 0, f"{path.name}: alpha_violations={alpha_v}"
    assert black_v == 0, f"{path.name}: pure_black={black_v}"
    return {
        "name": path.name,
        "size": f"{w}x{h}",
        "bbox": f"x={min_x}..{max_x}, y={min_y}..{max_y}",
        "opaque_px": opaque_px,
        "pv": pal_v,
        "av": alpha_v,
        "pb": black_v,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fs-p2-bd-snowfield-bath.png", (80, 96), [(0, 0), (72, 79)], gen_snowfield_bath),
        ("fs-p2-bd-snowfield-shed.png", (96, 96), [(0, 0), (88, 95)], gen_snowfield_shed),
        ("fs-p2-bd-wizard-tower-wizard-tower.png", (176, 256), [(0, 15), (104, 175)], gen_wizard_tower),
    ]

    results = []
    for filename, expected_size, trans_ranges, builder in specs:
        out_path = OUT_DIR / filename
        img = builder()
        img.save(out_path, format="PNG")
        res = verify_image(out_path, expected_size, trans_ranges)
        results.append(res)

    print(f"{'Sprite':<42} | {'Size':<8} | {'BBox':<22} | {'Opaque':>7} | {'PV':>2} | {'AV':>2} | {'PB':>2}")
    print("-" * 100)
    for r in results:
        print(
            f"{str(r['name']):<42} | {str(r['size']):<8} | {str(r['bbox']):<22} | "
            f"{int(r['opaque_px']):>7} | {int(r['pv']):>2} | {int(r['av']):>2} | {int(r['pb']):>2}"
        )


if __name__ == "__main__":
    main()
