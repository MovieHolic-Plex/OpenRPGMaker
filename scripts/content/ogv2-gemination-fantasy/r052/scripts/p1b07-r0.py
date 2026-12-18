import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_hex_leather_tube(
    img: Image.Image,
    cx: int,
    y_top: int,
    body_h: int,
    strap_offset: int | None = None,
) -> None:
    cha = PAL["cha"]
    yel = PAL["yellow"]

    # Vertical front walls below mouth
    for dx in range(-4, 5):
        x = cx + dx
        if abs(dx) == 4:
            vline(img, x, y_top + 4, y_top + 3 + body_h, cha[0])
        elif abs(dx) == 3:
            y_start = y_top + 5
            y_end = y_top + 3 + body_h
            for y in range(y_start, y_end + 1):
                rel = y - y_start
                if dx == -3:
                    col = cha[5] if rel < body_h // 2 else cha[4]
                else:
                    col = cha[2] if rel == 0 else cha[1]
                pset(img, x, y, col)
            pset(img, x, y_top + 4 + body_h, cha[0])
        else:
            y_start = y_top + 6
            y_end = y_top + 4 + body_h
            for y in range(y_start, y_end + 1):
                rel = y - y_start
                if dx == -2:
                    col = cha[5] if rel < 2 else (cha[4] if rel < body_h - 2 else cha[3])
                elif dx == -1:
                    col = cha[6] if rel == 0 else (cha[5] if rel < body_h - 2 else cha[4])
                elif dx == 0:
                    col = cha[4] if rel < body_h // 2 else cha[3]
                elif dx == 1:
                    col = cha[3] if rel < body_h // 2 else cha[2]
                else:  # dx == 2
                    col = cha[2] if rel < body_h - 2 else cha[1]
                pset(img, x, y, col)
            pset(img, x, y_top + 5 + body_h, cha[0])

    # Subtle leather grain flecks
    if body_h >= 6:
        pset(img, cx - 2, y_top + 7, cha[3])
        pset(img, cx + 1, y_top + 8, cha[2])

    # Optional brass binding strap following hexagonal front contour
    if strap_offset is not None:
        for dx in range(-3, 4):
            x = cx + dx
            base_y = (y_top + 4 + strap_offset) if abs(dx) == 3 else (y_top + 5 + strap_offset)
            if dx <= -1:
                top_c, bot_c = yel[4], yel[2]
            elif dx == 0:
                top_c, bot_c = yel[3], yel[2]
            else:
                top_c, bot_c = yel[2], yel[1]
            pset(img, x, base_y - 1, yel[0])
            pset(img, x, base_y, top_c)
            pset(img, x, base_y + 1, bot_c)
            pset(img, x, base_y + 2, yel[0])

    # Hexagonal open mouth (9x6)
    # dy = 0
    hline(img, cx - 2, cx + 2, y_top + 0, cha[0])
    # dy = 1 (back leather rim)
    pset(img, cx - 3, y_top + 1, cha[0])
    pset(img, cx - 2, y_top + 1, cha[6])
    pset(img, cx - 1, y_top + 1, cha[6])
    pset(img, cx + 0, y_top + 1, cha[5])
    pset(img, cx + 1, y_top + 1, cha[4])
    pset(img, cx + 2, y_top + 1, cha[3])
    pset(img, cx + 3, y_top + 1, cha[0])
    # dy = 2 (open hollow cavity row 1)
    pset(img, cx - 4, y_top + 2, cha[0])
    pset(img, cx - 3, y_top + 2, cha[6])
    pset(img, cx - 2, y_top + 2, cha[0])
    pset(img, cx - 1, y_top + 2, cha[0])
    pset(img, cx + 0, y_top + 2, cha[1])
    pset(img, cx + 1, y_top + 2, cha[1])
    pset(img, cx + 2, y_top + 2, cha[2])
    pset(img, cx + 3, y_top + 2, cha[4])
    pset(img, cx + 4, y_top + 2, cha[0])
    # dy = 3 (open hollow cavity row 2)
    pset(img, cx - 4, y_top + 3, cha[0])
    pset(img, cx - 3, y_top + 3, cha[5])
    pset(img, cx - 2, y_top + 3, cha[0])
    pset(img, cx - 1, y_top + 3, cha[0])
    pset(img, cx + 0, y_top + 3, cha[0])
    pset(img, cx + 1, y_top + 3, cha[1])
    pset(img, cx + 2, y_top + 3, cha[2])
    pset(img, cx + 3, y_top + 3, cha[3])
    pset(img, cx + 4, y_top + 3, cha[0])
    # dy = 4 (front leather rim)
    pset(img, cx - 3, y_top + 4, cha[0])
    pset(img, cx - 2, y_top + 4, cha[5])
    pset(img, cx - 1, y_top + 4, cha[5])
    pset(img, cx + 0, y_top + 4, cha[4])
    pset(img, cx + 1, y_top + 4, cha[4])
    pset(img, cx + 2, y_top + 4, cha[3])
    pset(img, cx + 3, y_top + 4, cha[0])
    # dy = 5 (front mouth lip crease)
    hline(img, cx - 2, cx + 2, y_top + 5, cha[0])


def make_open_tube_bundle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pav = PAL["pavement"]
    cha = PAL["cha"]
    crm = PAL["cream"]
    red = PAL["red"]
    yel = PAL["yellow"]

    # Opaque floor contact shadow under the hexagonal bundle footprint
    shadow_rows = {
        24: (4, 28, pav[0]),
        25: (3, 29, pav[0]),
        26: (4, 29, pav[0]),
        27: (6, 28, pav[0]),
        28: (7, 26, pav[0]),
        29: (8, 25, pav[0]),
        30: (10, 23, pav[0]),
    }
    for sy, (x1, x2, col) in shadow_rows.items():
        hline(img, x1, x2, sy, col)
    for sy, (x1, x2) in [(25, (5, 27)), (26, (6, 27)), (27, (8, 25)), (28, (8, 24)), (29, (9, 23))]:
        hline(img, x1, x2, sy, ink[0])

    # Back two short honeycomb tubes
    draw_hex_leather_tube(img, cx=12, y_top=9, body_h=7, strap_offset=None)
    draw_hex_leather_tube(img, cx=20, y_top=9, body_h=7, strap_offset=None)

    # Middle left & middle right short honeycomb tubes
    draw_hex_leather_tube(img, cx=8, y_top=13, body_h=7, strap_offset=3)
    draw_hex_leather_tube(img, cx=24, y_top=13, body_h=7, strap_offset=3)

    # Taller central leather tube rising out of the honeycomb center
    draw_hex_leather_tube(img, cx=16, y_top=10, body_h=10, strap_offset=None)

    # Rolled cream scroll protruding from the taller central tube's open mouth
    # Top outline of scroll
    hline(img, 15, 17, 2, crm[0])
    # Spiral rolled top plane (y = 3..5)
    pset(img, 14, 3, crm[0])
    pset(img, 15, 3, crm[6])
    pset(img, 16, 3, crm[6])
    pset(img, 17, 3, crm[5])
    pset(img, 18, 3, crm[0])

    pset(img, 14, 4, crm[0])
    pset(img, 15, 4, crm[6])
    pset(img, 16, 4, crm[1])  # spiral swirl center
    pset(img, 17, 4, crm[4])
    pset(img, 18, 4, crm[0])

    pset(img, 14, 5, crm[0])
    pset(img, 15, 5, crm[6])
    pset(img, 16, 5, crm[5])
    pset(img, 17, 5, crm[4])
    pset(img, 18, 5, crm[0])

    # Scroll cylinder shaft descending into central mouth (y = 6..13)
    for y in range(6, 14):
        pset(img, 14, y, crm[0])
        pset(img, 15, y, crm[5] if y < 11 else crm[4])
        pset(img, 16, y, crm[4] if y < 12 else crm[3])
        pset(img, 17, y, crm[3] if y % 2 == 0 else crm[2])  # outer parchment edge seam
        pset(img, 18, y, crm[0])

    # Small crimson scroll tie ribbon at y = 8
    pset(img, 14, 8, red[0])
    pset(img, 15, 8, red[4])
    pset(img, 16, 8, red[3])
    pset(img, 17, 8, red[2])
    pset(img, 18, 8, red[0])
    pset(img, 16, 9, red[1])

    # Re-establish front lip of central taller tube in front of scroll base (y = 14..15)
    pset(img, 13, 14, cha[0])
    pset(img, 14, 14, cha[5])
    pset(img, 15, 14, cha[5])
    pset(img, 16, 14, cha[4])
    pset(img, 17, 14, cha[4])
    pset(img, 18, 14, cha[3])
    pset(img, 19, 14, cha[0])
    hline(img, 14, 18, 15, cha[0])

    # Front two short honeycomb tubes
    draw_hex_leather_tube(img, cx=12, y_top=17, body_h=7, strap_offset=3)
    draw_hex_leather_tube(img, cx=20, y_top=17, body_h=7, strap_offset=3)

    # Central brass buckle joining the front binding strap across x = 15..17, y = 24..27
    hline(img, 15, 17, 24, yel[0])
    hline(img, 15, 17, 27, yel[0])
    vline(img, 14, 24, 27, yel[0])
    vline(img, 18, 24, 27, yel[0])
    pset(img, 15, 25, yel[5])
    pset(img, 16, 25, yel[3])
    pset(img, 17, 25, yel[2])
    pset(img, 15, 26, yel[3])
    pset(img, 16, 26, yel[1])
    pset(img, 17, 26, yel[2])

    return img


def make_ink_blotter_rocker() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = PAL["wood"]
    pink = PAL["pink"]
    mid = PAL["midori"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Contact shadow beneath curved rocker belly
    hline(img, 8, 23, 15, pav[0])
    hline(img, 10, 21, 15, ink[0])
    hline(img, 6, 8, 14, pav[0])
    hline(img, 23, 25, 14, pav[0])

    # Flat folio-width walnut top plane (y = 4..8, x = 2..29)
    hline(img, 3, 28, 4, wood[0])
    for y in (5, 6, 7):
        pset(img, 2, y, wood[0])
        pset(img, 29, y, wood[0])
        for x in range(3, 29):
            if y == 5:
                col = wood[5] if x < 14 else (wood[4] if x < 23 else wood[3])
            elif y == 6:
                # Subtle walnut grain + cast shadow under broad loop grip
                if 11 <= x <= 21:
                    col = wood[2] if x >= 16 else wood[3]
                else:
                    col = wood[5] if x in (4, 5, 6, 8) else (wood[4] if x < 22 else wood[3])
            else:  # y == 7 front bevel of walnut top plate
                col = wood[6] if x < 11 else (wood[5] if x < 21 else wood[4])
            pset(img, x, y, col)

    # Walnut grain accents on top deck
    hline(img, 5, 7, 5, wood[6])
    hline(img, 24, 26, 6, wood[2])

    # Curved rocker front layers: walnut wedge + thick pink paper band + curved felt underside
    for x in range(2, 30):
        if x in (2, 29):
            # Outermost vertical edges of upturned rocker ends
            vline(img, x, 8, 10, pink[0])
            pset(img, x, 11, mid[0])
            continue

        if x in (3, 4, 27, 28):
            arc = 0
        elif x in (5, 6, 7, 8, 23, 24, 25, 26):
            arc = 1
        else:
            arc = 2

        # Front clamp seam of walnut top & curved walnut core wedge
        if arc == 0:
            pset(img, x, 7, wood[0])
            y_pink = 8
        elif arc == 1:
            pset(img, x, 8, wood[0])
            y_pink = 9
        else:
            pset(img, x, 8, wood[0])
            pset(img, x, 9, wood[3] if x < 16 else wood[2])
            y_pink = 10

        # Thick 3px band of pink blotting paper curving along the entire front
        if x < 11:
            p_top, p_mid, p_bot = pink[5], pink[4], pink[3]
        elif x < 21:
            p_top, p_mid, p_bot = pink[4], pink[3], pink[2]
        else:
            p_top, p_mid, p_bot = pink[3], pink[2], pink[1]

        # Subtle blotting paper texture flecks
        if x in (7, 13, 18):
            p_mid = pink[5] if x == 7 else pink[4]
        if x in (15, 24):
            p_bot = pink[1]

        pset(img, x, y_pink, p_top)
        pset(img, x, y_pink + 1, p_mid)
        pset(img, x, y_pink + 2, p_bot)

        # Curved green baize felt underside (2px visible band: cushion + dark felt outline)
        y_felt = y_pink + 3
        if x < 10:
            f_col = mid[5] if x in (4, 5) else mid[4]
        elif x < 21:
            f_col = mid[3]
        else:
            f_col = mid[2] if x < 26 else mid[1]

        pset(img, x, y_felt, f_col)
        pset(img, x, y_felt + 1, mid[0])

    # Broad walnut loop grip above the top plane (x = 8..23, y = 0..5) with open pass-through window
    hline(img, 10, 21, 0, wood[0])
    # y = 1: top plane of arched loop grip
    pset(img, 9, 1, wood[0])
    hline(img, 10, 15, 1, wood[6])
    hline(img, 16, 19, 1, wood[5])
    hline(img, 20, 21, 1, wood[4])
    pset(img, 22, 1, wood[0])
    # y = 2: front bevel of loop top bar
    pset(img, 8, 2, wood[0])
    pset(img, 9, 2, wood[5])
    pset(img, 10, 2, wood[5])
    hline(img, 11, 16, 2, wood[4])
    hline(img, 17, 20, 2, wood[3])
    pset(img, 21, 2, wood[3])
    pset(img, 22, 2, wood[2])
    pset(img, 23, 2, wood[0])
    # y = 3: bottom inner outline of loop arch + left/right loop pillars
    pset(img, 8, 3, wood[0])
    pset(img, 9, 3, wood[5])
    pset(img, 10, 3, wood[3])
    hline(img, 11, 20, 3, wood[0])
    pset(img, 21, 3, wood[3])
    pset(img, 22, 3, wood[1])
    pset(img, 23, 3, wood[0])
    # y = 4: left & right loop pillars flanking open window (x = 12..19 shows top deck edge)
    pset(img, 8, 4, wood[0])
    pset(img, 9, 4, wood[4])
    pset(img, 10, 4, wood[3])
    pset(img, 11, 4, wood[0])
    pset(img, 20, 4, wood[0])
    pset(img, 21, 4, wood[3])
    pset(img, 22, 4, wood[1])
    pset(img, 23, 4, wood[0])
    # y = 5: brass mounting collars anchoring the broad loop grip onto the walnut top
    pset(img, 8, 5, yel[0])
    pset(img, 9, 5, yel[4])
    pset(img, 10, 5, yel[3])
    pset(img, 11, 5, yel[0])
    pset(img, 20, 5, yel[0])
    pset(img, 21, 5, yel[3])
    pset(img, 22, 5, yel[1])
    pset(img, 23, 5, yel[0])

    return img


def make_scroll_wing_chair() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = PAL["cream"]
    grn = PAL["green"]
    wood = PAL["wood"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Opaque floor contact shadow beneath chair & legs
    for sy, (x1, x2) in [(26, (5, 26)), (27, (4, 27)), (28, (5, 26)), (29, (5, 26)), (30, (7, 24))]:
        hline(img, x1, x2, sy, pav[0])
    for sy, (x1, x2) in [(27, (6, 25)), (28, (7, 24)), (29, (8, 23))]:
        hline(img, x1, x2, sy, ink[0])

    # Back wooden legs (peeking slightly behind armrests in 3/4 view)
    for y in range(23, 27):
        pset(img, 4, y, wood[0])
        pset(img, 5, y, wood[2])
        pset(img, 26, y, wood[1])
        pset(img, 27, y, wood[0])
    hline(img, 4, 5, 27, wood[0])
    hline(img, 26, 27, 27, wood[0])

    # Flaring silhouette bounds for the two broad parchment-colored leather panels (y = 7..16)
    flare_left = {
        7: 4,
        8: 3,
        9: 3,
        10: 3,
        11: 4,
        12: 4,
        13: 5,
        14: 5,
        15: 6,
        16: 6,
    }
    for y, xl in flare_left.items():
        xr = 31 - xl
        # Left broad panel (xl .. 15)
        pset(img, xl, y, crm[0])
        pset(img, 15, y, crm[0])
        for x in range(xl + 1, 15):
            if y >= 15:
                col = crm[2]
            elif x <= xl + 2:
                col = crm[5] if y < 12 else crm[4]
            elif x <= 10:
                col = crm[4] if y < 13 else crm[3]
            else:
                col = crm[3] if y < 14 else crm[2]
            pset(img, x, y, col)
        # Decorative leather stitch line following left panel flare
        if 8 <= y <= 13:
            pset(img, xl + 2, y, crm[3])

        # Right broad panel (16 .. xr)
        pset(img, 16, y, crm[4] if y < 14 else crm[3])
        pset(img, xr, y, crm[0])
        for x in range(17, xr):
            if y >= 15:
                col = crm[1]
            elif x <= 20:
                col = crm[4] if y < 12 else crm[3]
            elif x <= 24:
                col = crm[3] if y < 13 else crm[2]
            else:
                col = crm[2]
            pset(img, x, y, col)
        # Decorative leather stitch line following right panel flare
        if 8 <= y <= 13:
            pset(img, xr - 2, y, crm[2])

    # Top horizontal rolled scroll crests of the TWO broad panels (split by V-cleft at x = 14..17)
    # Left panel rolled top cylinder (x = 5..15, y = 2..6)
    hline(img, 5, 13, 2, crm[0])
    hline(img, 5, 10, 3, crm[6])
    hline(img, 11, 13, 3, crm[5])
    pset(img, 14, 3, crm[0])
    hline(img, 5, 11, 4, crm[5])
    hline(img, 12, 14, 4, crm[4])
    pset(img, 15, 4, crm[0])
    hline(img, 6, 14, 5, crm[3])
    pset(img, 15, 5, crm[0])
    hline(img, 6, 14, 6, crm[2])  # overhang shadow under rolled scroll top
    pset(img, 15, 6, crm[0])

    # Right panel rolled top cylinder (x = 16..26, y = 2..6)
    hline(img, 18, 26, 2, crm[0])
    pset(img, 17, 3, crm[0])
    hline(img, 18, 22, 3, crm[5])
    hline(img, 23, 26, 3, crm[4])
    pset(img, 16, 4, crm[0])
    hline(img, 17, 21, 4, crm[5])
    hline(img, 22, 26, 4, crm[4])
    pset(img, 16, 5, crm[0])
    hline(img, 17, 25, 5, crm[3])
    pset(img, 16, 6, crm[0])
    hline(img, 17, 25, 6, crm[2])  # overhang shadow under rolled scroll top

    # Outward-curling spiral scroll volute on Left Wing top (x = 1..6, y = 3..8)
    left_volute = {
        3: [(2, 0), (3, 0), (4, 0), (5, 0)],
        4: [(1, 0), (2, 6), (3, 6), (4, 5), (5, 5), (6, 5)],
        5: [(1, 0), (2, 6), (3, 1), (4, 1), (5, 5), (6, 4)],
        6: [(1, 0), (2, 5), (3, 1), (4, 6), (5, 1), (6, 4)],
        7: [(1, 0), (2, 4), (3, 3), (4, 2), (5, 1), (6, 3)],
        8: [(2, 0), (3, 0), (4, 0), (5, 2)],
    }
    for vy, row in left_volute.items():
        for vx, idx in row:
            pset(img, vx, vy, crm[idx])

    # Outward-curling spiral scroll volute on Right Wing top (x = 25..30, y = 3..8)
    right_volute = {
        3: [(26, 0), (27, 0), (28, 0), (29, 0)],
        4: [(25, 4), (26, 5), (27, 5), (28, 5), (29, 4), (30, 0)],
        5: [(25, 4), (26, 4), (27, 1), (28, 1), (29, 4), (30, 0)],
        6: [(25, 3), (26, 1), (27, 5), (28, 1), (29, 3), (30, 0)],
        7: [(25, 2), (26, 1), (27, 2), (28, 2), (29, 3), (30, 0)],
        8: [(26, 1), (27, 0), (28, 0), (29, 0)],
    }
    for vy, row in right_volute.items():
        for vx, idx in row:
            pset(img, vx, vy, crm[idx])

    # Dark green upholstered seat cushion (x = 8..23, y = 15..24)
    # Top plane of seat (y = 15..21)
    hline(img, 8, 23, 15, grn[0])
    for y in range(16, 22):
        pset(img, 8, y, grn[0])
        pset(img, 23, y, grn[0])
        for x in range(9, 23):
            if y == 16:
                col = grn[2] if x < 14 else grn[1]
            elif y <= 19:
                col = grn[3] if (x < 15 and y >= 17) else grn[2]
            else:  # plump front crown of seat top plane (y = 20..21)
                if x < 15 and y == 20:
                    col = grn[4]
                elif x < 20:
                    col = grn[3]
                else:
                    col = grn[2]
            pset(img, x, y, col)

    # Tufted leather dimples on green seat top plane
    pset(img, 12, 18, grn[1])
    pset(img, 12, 19, grn[4])
    pset(img, 19, 18, grn[1])
    pset(img, 19, 19, grn[3])

    # Front vertical cushion face (y = 22..24)
    for y in (22, 23):
        pset(img, 8, y, grn[0])
        pset(img, 23, y, grn[0])
        for x in range(9, 23):
            if y == 22:
                col = grn[2] if x < 17 else grn[1]
            else:
                col = grn[1] if x < 20 else grn[0]
            pset(img, x, y, col)
    hline(img, 8, 23, 24, grn[0])

    # Low padded dark-green armrests + walnut supports (left x = 5..8, right x = 23..26)
    # Left armrest
    hline(img, 6, 7, 14, grn[0])
    for y in range(15, 20):
        pset(img, 5, y, grn[0])
        pset(img, 6, y, grn[4] if y < 18 else grn[3])
        pset(img, 7, y, grn[3] if y < 19 else grn[2])
        pset(img, 8, y, grn[0])
    hline(img, 5, 8, 20, grn[0])
    for y in range(21, 25):
        pset(img, 5, y, wood[0])
        pset(img, 6, y, wood[5] if y == 21 else wood[4])
        pset(img, 7, y, wood[3])
        pset(img, 8, y, wood[0])

    # Right armrest
    hline(img, 24, 25, 14, grn[0])
    for y in range(15, 20):
        pset(img, 23, y, grn[0])
        pset(img, 24, y, grn[3] if y < 18 else grn[2])
        pset(img, 25, y, grn[2] if y < 19 else grn[1])
        pset(img, 26, y, grn[0])
    hline(img, 23, 26, 20, grn[0])
    for y in range(21, 25):
        pset(img, 23, y, wood[0])
        pset(img, 24, y, wood[3])
        pset(img, 25, y, wood[2] if y < 23 else wood[1])
        pset(img, 26, y, wood[0])

    # Carved walnut front seat apron & brass upholstery studs (y = 25..26, x = 6..25)
    pset(img, 6, 25, wood[0])
    pset(img, 25, 25, wood[0])
    for x in range(7, 25):
        pset(img, x, 25, wood[4] if x < 16 else (wood[3] if x < 21 else wood[2]))
    for sx in (10, 14, 17, 21):
        pset(img, sx, 25, yel[3])
    hline(img, 9, 22, 26, wood[0])

    # Front two walnut chair legs (left x = 6..8, right x = 23..25, y = 26..29)
    for y in range(26, 29):
        pset(img, 6, y, wood[0])
        pset(img, 7, y, wood[5] if y == 28 else wood[4])
        pset(img, 8, y, wood[2] if y < 28 else wood[0])

        pset(img, 23, y, wood[0])
        pset(img, 24, y, wood[3] if y < 28 else wood[2])
        pset(img, 25, y, wood[0])
    hline(img, 6, 8, 29, wood[0])
    hline(img, 23, 25, 29, wood[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-open-tube-bundle", (32, 32), make_open_tube_bundle()),
        ("fa-library-ink-blotter-rocker", (32, 16), make_ink_blotter_rocker()),
        ("fa-library-scroll-wing-chair", (32, 32), make_scroll_wing_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()