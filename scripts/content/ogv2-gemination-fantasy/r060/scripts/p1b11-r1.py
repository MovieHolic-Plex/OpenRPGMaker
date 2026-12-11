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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_starlight_boot_lamp() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow beneath sole (with warm ground bounce under scalloped front)
    hline(img, 5, 24, 27, asphalt[1])
    hline(img, 3, 26, 28, asphalt[1])
    hline(img, 4, 25, 29, asphalt[1])
    hline(img, 7, 22, 30, asphalt[1])
    hline(img, 5, 24, 28, asphalt[0])
    hline(img, 6, 23, 29, asphalt[0])
    hline(img, 11, 19, 29, yellow[0])
    hline(img, 13, 17, 30, cha[2])

    # 2. Back arc & inner hollow of the 3/4 oval cobalt cuff
    hline(img, 7, 17, 9, blue[0])
    px(img, 5, 10, blue[0])
    px(img, 6, 10, blue[0])
    px(img, 18, 10, blue[0])
    px(img, 19, 10, blue[0])
    hline(img, 7, 11, 10, blue[4])
    hline(img, 12, 17, 10, blue[2])
    px(img, 4, 11, blue[0])
    px(img, 20, 11, blue[0])
    px(img, 5, 11, blue[4])
    px(img, 6, 11, blue[3])
    px(img, 18, 11, blue[2])
    px(img, 19, 11, blue[1])
    # Warm lit cuff interior behind/around star base
    fill_rect(img, 6, 11, 18, 14, blue[0])
    fill_rect(img, 7, 12, 17, 14, orange[1])
    hline(img, 9, 15, 13, orange[2])

    # 3. Five-pointed amber glass star fitted firmly into the cuff (center x=12)
    star_rows = {
        1: ([(12, 12)], []),
        2: ([(11, 11), (13, 13)], [(12, 12)]),
        3: ([(10, 10), (14, 14)], [(11, 13)]),
        4: ([(10, 10), (14, 14)], [(11, 13)]),
        5: ([(4, 9), (15, 20)], [(10, 14)]),
        6: ([(3, 3), (21, 21)], [(4, 20)]),
        7: ([(4, 5), (19, 20)], [(6, 18)]),
        8: ([(6, 6), (18, 18)], [(7, 17)]),
        9: ([(7, 7), (17, 17)], [(8, 16)]),
        10: ([(7, 7), (17, 17)], [(8, 16)]),
        11: ([(6, 6), (18, 18)], [(7, 17)]),
        12: ([(6, 6), (12, 12), (18, 18)], [(7, 11), (13, 17)]),
        13: ([(5, 5), (10, 11), (13, 14), (19, 19)], [(6, 9), (15, 18)]),
        14: ([(5, 5), (9, 9), (15, 15), (19, 19)], [(6, 8), (16, 18)]),
    }
    for y, (outlines, fills) in star_rows.items():
        for x0, x1 in outlines:
            hline(img, x0, x1, y, orange[0])
        for x0, x1 in fills:
            for x in range(x0, x1 + 1):
                dx = x - 12
                dy = y - 8
                dist = math.hypot(dx, dy)
                if dist <= 1.8:
                    col = yellow[5]
                elif dist <= 3.0 and (dx <= 1 and dy <= 1):
                    col = yellow[4]
                elif dx < 0 and dy <= 1:
                    col = orange[5]
                elif dx <= 1 and dy < 0:
                    col = orange[5] if dx <= 0 else orange[4]
                elif dx < 0 and dy > 1:
                    col = orange[4] if x <= 8 else orange[3]
                elif dx > 2 and dy <= 0:
                    col = orange[3] if y == 6 else orange[2]
                else:
                    col = orange[2] if (dx + dy) < 6 else orange[1]
                px(img, x, y, col)
    # Facet ridge highlights & 3D thickness glints on amber glass star
    vline(img, 12, 2, 6, yellow[5])
    hline(img, 5, 10, 6, orange[5])
    px(img, 8, 6, yellow[5])
    px(img, 9, 6, yellow[5])
    px(img, 13, 3, orange[3])
    px(img, 13, 4, orange[3])
    hline(img, 14, 19, 7, orange[1])
    px(img, 7, 12, orange[4])
    px(img, 8, 11, orange[4])
    px(img, 16, 12, orange[2])
    px(img, 17, 13, orange[1])

    # 4. Cobalt slipper body (heel, rolled front cuff, top instep plane, and curled toe)
    # Front rolled cuff collar wrapping over the star's lower points
    for x in range(4, 21):
        y_shift = 0 if (x <= 6 or x >= 18) else (1 if (x <= 9 or x >= 15) else 2)
        yc = 12 + y_shift
        if x in (4, 20):
            vline(img, x, 12, 15, blue[0])
        else:
            top_c = blue[5] if 6 <= x <= 11 else (blue[4] if x <= 15 else blue[3])
            mid_c = blue[4] if 5 <= x <= 10 else (blue[3] if x <= 15 else blue[2])
            bot_c = blue[1]
            px(img, x, yc, blue[1] if x >= 16 else blue[2])
            px(img, x, yc + 1, top_c)
            px(img, x, yc + 2, mid_c)
            px(img, x, yc + 3, bot_c)

    # Main cobalt heel, vamp top plane, and curled toe columns
    boot_cols = {
        3: (19, 24),
        4: (16, 25),
        5: (15, 25),
        6: (15, 25),
        7: (16, 25),
        8: (16, 25),
        9: (17, 25),
        10: (17, 25),
        11: (17, 25),
        12: (17, 25),
        13: (17, 25),
        14: (17, 25),
        15: (17, 25),
        16: (17, 25),
        17: (17, 25),
        18: (16, 25),
        19: (16, 25),
        20: (17, 25),
        21: (18, 25),
        22: (19, 25),
        23: (19, 25),
        24: (19, 24),
        25: (19, 24),
        26: (15, 23),
        27: (16, 22),
        28: (17, 20),
    }
    for x, (yt, yb) in boot_cols.items():
        for y in range(yt, yb + 1):
            # Top-down 3/4 instep plane (y = 17..19 across x = 9..22)
            if 9 <= x <= 22 and y <= yt + 2:
                col = blue[5] if (10 <= x <= 16 and y == yt + 1) else blue[4]
            elif x <= 8:
                # Rounded heel counter with top-left light
                if x <= 5 and y <= 21:
                    col = blue[4]
                elif x <= 7 and y <= 23:
                    col = blue[3]
                elif y <= 24:
                    col = blue[2]
                else:
                    col = blue[1]
            else:
                # Toe box & upward curl shading
                if y <= yt + 1 and x <= 26:
                    col = blue[4]
                elif y <= 21:
                    col = blue[3]
                elif y <= 23:
                    col = blue[2]
                else:
                    col = blue[1]
            px(img, x, y, col)

    # Inward curled cobalt toe tip at (24..25, 15..17)
    px(img, 24, 16, blue[0])
    px(img, 24, 17, blue[0])
    px(img, 25, 15, blue[0])
    px(img, 26, 15, blue[0])
    px(img, 25, 16, blue[4])
    px(img, 25, 17, blue[2])
    px(img, 26, 16, blue[5])
    px(img, 26, 17, blue[4])
    px(img, 27, 16, blue[3])

    # Cobalt outer outlines (heel, vamp top slope, toe notch)
    vline(img, 3, 19, 24, blue[0])
    vline(img, 4, 15, 18, blue[0])
    px(img, 4, 25, blue[0])
    px(img, 20, 16, blue[0])
    px(img, 21, 17, blue[0])
    px(img, 22, 18, blue[0])
    px(img, 23, 18, blue[0])
    px(img, 24, 18, blue[0])
    px(img, 25, 18, blue[0])

    # 5. Scalloped front opening with bright glowing yellow light inside (3 rounded scallop lobes)
    # Frame sides
    vline(img, 9, 20, 25, blue[1])
    vline(img, 21, 20, 25, blue[0])
    # Fill yellow light chamber x=10..20, y=20..25
    for x in range(10, 21):
        for y in range(20, 26):
            # Distance from center of chamber (15, 22.5)
            d = abs(x - 15) * 0.45 + abs(y - 22.2) * 0.9
            if d < 1.8:
                c = yellow[5]
            elif d < 2.9:
                c = yellow[4]
            elif y == 25 or x in (10, 20):
                c = orange[4] if y == 25 else yellow[3]
            else:
                c = yellow[4]
            px(img, x, y, c)
    # Carve the 3 scalloped cobalt arches across the top of the window (arches at 10..12, 14..16, 18..20; cusps at 13, 17)
    for arch_cx in (11, 15, 19):
        px(img, arch_cx - 1, 19, blue[3])
        px(img, arch_cx, 19, blue[1])
        px(img, arch_cx + 1, 19, blue[3])
        px(img, arch_cx - 1, 20, blue[1])
        px(img, arch_cx, 20, yellow[5])
        px(img, arch_cx + 1, 20, blue[1])
        px(img, arch_cx, 21, yellow[5])
    # Two hanging cobalt scallop cusps at x=13 and x=17 dipping down to y=22
    for cusp_x in (13, 17):
        px(img, cusp_x, 19, blue[4])
        px(img, cusp_x, 20, blue[3])
        px(img, cusp_x, 21, blue[2])
        px(img, cusp_x, 22, blue[0])

    # 6. Thick curled leather sole resting beneath heel/vamp and curling up around the pointed toe
    # Flat & arched base sole (x = 4..25)
    for x in range(4, 26):
        yt = 26 if x <= 23 else 25
        yb = 28 if 5 <= x <= 22 else 27
        px(img, x, yb, cha[0])
        if x == 4:
            px(img, x, yt, cha[0])
        else:
            # Warm yellow light spilling onto the sole welt directly below the scalloped front
            if 10 <= x <= 20:
                welt = cha[7] if 12 <= x <= 18 else cha[6]
                mid = cha[5]
            elif x < 10:
                welt = cha[5]
                mid = cha[4]
            else:
                welt = cha[5]
                mid = cha[3]
            px(img, x, yt, welt)
            if yb - yt >= 2:
                px(img, x, yt + 1, mid)

    # Upward sweeping & curling sole at the toe (x = 26..30, y = 15..26)
    sole_curl = [
        (26, 24, cha[5]), (26, 25, cha[3]), (26, 26, cha[0]),
        (27, 23, cha[5]), (27, 24, cha[4]), (27, 25, cha[2]), (27, 26, cha[0]),
        (28, 21, cha[5]), (28, 22, cha[4]), (28, 23, cha[3]), (28, 24, cha[0]), (28, 25, cha[0]),
        (29, 17, cha[0]), (29, 18, cha[5]), (29, 19, cha[4]), (29, 20, cha[4]), (29, 21, cha[3]), (29, 22, cha[2]), (29, 23, cha[0]),
        (30, 18, cha[0]), (30, 19, cha[0]), (30, 20, cha[0]), (30, 21, cha[0]),
        # Top curl tip of the sole wrapping over the cobalt curl crest
        (27, 15, cha[0]), (28, 15, cha[0]),
        (28, 16, cha[6]), (29, 16, cha[0]),
        (28, 17, blue[3]),
    ]
    for sx, sy, scol in sole_curl:
        px(img, sx, sy, scol)

    return img


def draw_wizard_card_screen() -> Image.Image:
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    concrete = PAL["concrete"]
    white = PAL["white"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Smooth 5px front-to-back zigzag offset across each 14px-wide card
    dy_steps = [0, 0, 1, 1, 2, 2, 2, 3, 3, 3, 4, 4, 5, 5]
    cards = [
        # (x_start, lit_mode, symbol, reverse_slope)
        (3, "bright", "moon", False),
        (17, "shaded", "star", True),
        (31, "mid", "sun", False),
    ]

    # 1. Zigzag ground contact shadow beneath the three cards and their gold feet
    for x0, _, _, rev in cards:
        for i in range(14):
            x = x0 + i
            dy = dy_steps[13 - i] if rev else dy_steps[i]
            y_sh = 23 + dy
            px(img, x, y_sh, asphalt[1])
            px(img, x, y_sh + 1, asphalt[0])
            if i in (1, 2, 3, 4, 9, 10, 11, 12):
                px(img, x, y_sh + 2, asphalt[1])
    px(img, 2, 24, asphalt[1])
    px(img, 45, 29, asphalt[1])

    # 2. Draw each oversized playing card (3D top thickness + clipped cream corners + violet panel + short gold feet)
    FACE_H = 17  # j = 0..16
    for card_idx, (x0, mode, symbol, rev) in enumerate(cards):
        if mode == "bright":
            c_top = cream[6]
            c_hi = cream[5]
            c_mid = cream[4]
            c_lo = cream[3]
            v_ramp = [ink[0], ink[1], ink[2], concrete[1], white[0], white[1]]
        elif mode == "mid":
            c_top = cream[5]
            c_hi = cream[5]
            c_mid = cream[3]
            c_lo = cream[2]
            v_ramp = [ink[0], ink[1], ink[2], concrete[1], white[0], white[0]]
        else:
            c_top = cream[4]
            c_hi = cream[3]
            c_mid = cream[2]
            c_lo = cream[1]
            v_ramp = [ink[0], ink[0], ink[1], ink[2], concrete[1], concrete[1]]

        # Short gold feet (two per card: i = 2..4 and i = 9..11)
        for foot_i0 in (2, 9):
            for fi in range(3):
                i = foot_i0 + fi
                x = x0 + i
                dy = dy_steps[13 - i] if rev else dy_steps[i]
                yf = 5 + dy + FACE_H  # right below card bottom
                if fi == 0:
                    # 3/4 forward-left lit gold foot edge + outline
                    px(img, x - 1, yf + 1, yellow[0])
                    px(img, x - 1, yf + 2, yellow[0])
                    px(img, x, yf, yellow[4] if mode != "shaded" else yellow[3])
                    px(img, x, yf + 1, yellow[5] if mode != "shaded" else yellow[4])
                    px(img, x, yf + 2, yellow[0])
                elif fi == 1:
                    px(img, x, yf, yellow[3] if mode != "shaded" else yellow[2])
                    px(img, x, yf + 1, yellow[4] if mode != "shaded" else yellow[3])
                    px(img, x, yf + 2, yellow[0])
                else:
                    px(img, x, yf, yellow[1])
                    px(img, x, yf + 1, yellow[2] if mode != "shaded" else yellow[1])
                    px(img, x, yf + 2, yellow[0])
                    px(img, x + 1, yf + 1, yellow[0])

        # Card 3D top thickness plane + front face with 45-degree clipped corners
        for i in range(14):
            x = x0 + i
            dy = dy_steps[13 - i] if rev else dy_steps[i]

            # Diagonal corner clip amount at left/right columns
            if i in (0, 13):
                clip = 2
            elif i in (1, 12):
                clip = 1
            else:
                clip = 0

            y_face_top = 5 + dy
            # 3D visible top thickness plane (3px band above front face, following corner chamfer)
            yt_back = 2 + dy + clip
            px(img, x, yt_back, cream[0])
            px(img, x, yt_back + 1, c_top)
            px(img, x, yt_back + 2, c_hi if clip == 0 else c_mid)

            # Front card face (j = clip .. FACE_H - 1 - clip)
            j_min = clip
            j_max = FACE_H - 1 - clip
            for j in range(j_min, j_max + 1):
                y = y_face_top + j

                # Check outer 1px octagonal outline of card face
                is_outer_outline = (
                    j == j_min
                    or j == j_max
                    or i == 0
                    or i == 13
                    or (i in (1, 12) and j in (j_min, j_max))
                )
                # Clipped cream corners (bold triangular corner mounts) & 1px cream border
                d_tl = i + j
                d_tr = (13 - i) + j
                d_bl = i + (FACE_H - 1 - j)
                d_br = (13 - i) + (FACE_H - 1 - j)
                min_corner_d = min(d_tl, d_tr, d_bl, d_br)

                is_cream_frame = (
                    i == 1
                    or i == 12
                    or j == 1
                    or j == FACE_H - 2
                    or min_corner_d <= 5
                )

                if is_outer_outline:
                    col = cream[0]
                elif is_cream_frame:
                    # Shade clipped cream corners & frame top-left light -> bottom-right shadow
                    if d_tl <= 5 or (j == 1 and i <= 8) or (i == 1 and j <= 9):
                        col = c_hi
                    elif d_br <= 5 or j == FACE_H - 2 or i == 12:
                        col = c_lo
                    else:
                        col = c_mid
                else:
                    # Inner violet panel with subtle recessed border at top/left
                    if j == 2 or i == 2 or (min_corner_d == 6 and d_tl == 6):
                        col = v_ramp[1]
                    else:
                        diag = (i - 2) + (j - 2)
                        if diag <= 4:
                            col = v_ramp[5]
                        elif diag <= 9:
                            col = v_ramp[4]
                        elif diag <= 15:
                            col = v_ramp[3]
                        elif diag <= 19:
                            col = v_ramp[2]
                        else:
                            col = v_ramp[1]
                px(img, x, y, col)

        # 3. Single bold gold celestial emblem on each violet panel (Moon, Star, Sun)
        emblem_pixels: list[tuple[int, int]] = []
        if symbol == "moon":
            # Bold waxing/c-shaped crescent moon (i in 3..10, j in 4..12)
            moon_rows = {
                4: [6, 7, 8, 9],
                5: [5, 6, 7],
                6: [4, 5, 6],
                7: [3, 4, 5],
                8: [3, 4, 5],
                9: [3, 4, 5],
                10: [4, 5, 6],
                11: [5, 6, 7],
                12: [6, 7, 8, 9],
            }
            for mj, mis in moon_rows.items():
                for mi in mis:
                    emblem_pixels.append((mi, mj))
        elif symbol == "star":
            # Bold 9x9 five-pointed star centered at i=6, j=8
            star_mask = {
                4: [6],
                5: [6],
                6: [5, 6, 7],
                7: [2, 3, 4, 5, 6, 7, 8, 9, 10],
                8: [3, 4, 5, 6, 7, 8, 9],
                9: [4, 5, 6, 7, 8],
                10: [4, 5, 7, 8],
                11: [3, 4, 8, 9],
                12: [3, 9],
            }
            for sj, sis in star_mask.items():
                for si in sis:
                    emblem_pixels.append((si, sj))
        elif symbol == "sun":
            # Bold 9x9 radiant sun (circular 5x5 disc + 4 cardinal rays + 4 diagonal rays)
            sun_mask = {
                4: [6],
                5: [3, 6, 9],
                6: [5, 6, 7],
                7: [4, 5, 6, 7, 8],
                8: [2, 3, 4, 5, 6, 7, 8, 9, 10],
                9: [4, 5, 6, 7, 8],
                10: [5, 6, 7],
                11: [3, 6, 9],
                12: [6],
            }
            for uj, uis in sun_mask.items():
                for ui in uis:
                    emblem_pixels.append((ui, uj))

        emblem_set = set(emblem_pixels)
        # Subtle dark relief shadow 1px down-right inside violet field
        for ei, ej in emblem_pixels:
            if (ei + 1, ej + 1) not in emblem_set and 3 <= ei + 1 <= 11 and 3 <= ej + 1 <= 14:
                sx = x0 + ei + 1
                sdy = dy_steps[13 - (ei + 1)] if rev else dy_steps[ei + 1]
                sy = 5 + sdy + ej + 1
                px(img, sx, sy, ink[0])

        # Draw golden emblem following card's perspective slope
        for ei, ej in emblem_pixels:
            ex = x0 + ei
            edy = dy_steps[13 - ei] if rev else dy_steps[ei]
            ey = 5 + edy + ej
            if mode == "shaded":
                if ei <= 6 and ej <= 8:
                    gcol = yellow[4]
                elif ej >= 11 or ei >= 9:
                    gcol = yellow[2]
                else:
                    gcol = yellow[3]
            else:
                if (ei <= 6 and ej <= 7) or (symbol == "sun" and 5 <= ei <= 6 and 7 <= ej <= 8):
                    gcol = yellow[5]
                elif ej >= 11 or ei >= 9:
                    gcol = yellow[3]
                else:
                    gcol = yellow[4]
            px(img, ex, ey, gcol)

    # 4. Small gold hinge clasps connecting the three panels at x=16..17 and x=30..31
    for hx, h_dy in ((16, 5), (30, 0)):
        for hj in (5, 12):
            hy = 5 + h_dy + hj
            px(img, hx, hy, yellow[4])
            px(img, hx + 1, hy, yellow[2])
            px(img, hx, hy + 1, yellow[2])
            px(img, hx + 1, hy + 1, yellow[0])

    return img


def draw_hat_brim_birdbath() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    concrete = PAL["concrete"]
    white = PAL["white"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    stone = PAL["stone"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadow under birdbath and its three blocky feet
    for y in range(23, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.8
            ny = (y - 25.5) / 3.2
            d = nx * nx + ny * ny
            on_front_pad = (11 <= x <= 20 and 27 <= y <= 30 and abs(x - 15.5) + (y - 27) * 1.3 <= 6.2)
            if d <= 0.70 or (12 <= x <= 19 and 27 <= y <= 29):
                px(img, x, y, asphalt[0])
            elif d <= 1.0 or on_front_pad:
                px(img, x, y, asphalt[1])

    # 2. Three blocky stone feet (back-left, back-right, and front-center)
    def draw_blocky_foot(x0: int, y0: int, w: int, h: int, bright_side: bool) -> None:
        x1 = x0 + w - 1
        y1 = y0 + h - 1
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if x in (x0, x1) or y in (y0, y1):
                    px(img, x, y, stone[0])
                else:
                    split = x0 + (w // 2)
                    if y == y0 + 1:
                        col = stone[1]
                    elif x <= split:
                        if bright_side:
                            col = stone[5] if (x == x0 + 1 and y <= y0 + 3) else stone[4]
                        else:
                            col = stone[4] if x == x0 + 1 else stone[3]
                    else:
                        col = stone[2] if bright_side else stone[1]
                    px(img, x, y, col)

    # Left blocky foot (x=4..8, y=20..26) and right blocky foot (x=23..27, y=20..26)
    draw_blocky_foot(4, 20, 5, 7, True)
    draw_blocky_foot(23, 20, 5, 7, False)
    # Front blocky foot (x=13..18, y=23..29) - brim will droop directly over its top portion
    draw_blocky_foot(13, 23, 6, 7, True)

    # 3. Wide violet brim (3/4 top-down ellipse + 3D front wall + front droop over the front blocky foot)
    cx, cy = 15.5, 16.8
    rx, ry = 13.5, 5.8

    # Compute front droop offset across x = 10..21 (droops smoothly down to y=26 over front foot x=13..18)
    def droop_offset(x: int) -> float:
        if 10 <= x <= 21:
            t = (x - 15.5) / 5.5
            return 3.4 * math.cos(t * math.pi * 0.5) ** 1.5
        return 0.0

    # Front thickness / drooping skirt of the violet brim
    brim_top_bounds: dict[int, tuple[int, int]] = {}
    for x in range(2, 30):
        ys = [y for y in range(9, 28) if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0]
        if not ys:
            continue
        yt = min(ys)
        yb_base = max(ys)
        dr = droop_offset(x)
        yb_droop = int(round(yb_base + dr))
        brim_top_bounds[x] = (yt, yb_base)

        # Draw front thickness wall & drooping flap below yb_base
        wall_bot = max(yb_base + 1, yb_droop)
        for y in range(yt, wall_bot + 1):
            if y == yt or y == wall_bot or x in (2, 29):
                px(img, x, y, ink[0])
            elif y > yb_base:
                # Drooping front flap & front brim wall shading
                if 11 <= x <= 15:
                    col = white[0] if y <= yb_base + 1 else concrete[1]
                elif 16 <= x <= 20:
                    col = ink[2] if y <= wall_bot - 2 else ink[1]
                elif x < 11:
                    col = concrete[1] if y == yb_base + 1 else ink[2]
                else:
                    col = ink[1]
                px(img, x, y, col)
            else:
                # Top plane of the wide violet brim
                dx = x - cx
                dy = y - cy
                if dx + dy * 1.6 < -5.5:
                    col = white[1]
                elif dx + dy * 1.6 < -0.5:
                    col = white[0]
                elif dx + dy * 1.6 < 5.5:
                    col = concrete[1]
                elif dx + dy * 1.6 < 10.5:
                    col = ink[2]
                else:
                    col = ink[1]
                px(img, x, y, col)

        # Outline continuity along steep left/right curves and drooping skirt contour
        if x > 2 and (x - 1) in brim_top_bounds:
            prev_yt, prev_yb = brim_top_bounds[x - 1]
            prev_wall_bot = max(prev_yb + 1, int(round(prev_yb + droop_offset(x - 1))))
            for oy in range(min(yt, prev_yt), max(yt, prev_yt)):
                px(img, x if yt < prev_yt else x - 1, oy, ink[0])
            for oy in range(min(wall_bot, prev_wall_bot) + 1, max(wall_bot, prev_wall_bot) + 1):
                px(img, x if wall_bot > prev_wall_bot else x - 1, oy, ink[0])

        # Soft cast shadow from the drooping brim onto the exposed front blocky stone foot below
        if 14 <= x <= 17 and wall_bot + 1 <= 28:
            px(img, x, wall_bot + 1, stone[1])

    # Highlight crease on the left fold of the drooping brim so the downward drape reads crisply
    px(img, 12, 23, white[0])
    px(img, 13, 23, white[0])
    px(img, 14, 24, white[0])
    px(img, 15, 24, concrete[1])

    # 4. Wide pool of silver water filling the brim basin (x = 5..26, y = 13..20)
    rx_w, ry_w = 10.6, 3.9
    cy_w = 16.7
    for y in range(12, 22):
        for x in range(4, 28):
            nx = (x - cx) / rx_w
            ny = (y - cy_w) / ry_w
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                # Top-left inner basin rim casts a 1px dark reflection onto the silver water
                nx_shift = (x - (cx + 0.7)) / rx_w
                ny_shift = (y - (cy_w + 0.6)) / ry_w
                if nx_shift * nx_shift + ny_shift * ny_shift > 0.96 and (x < 19 and y < 18):
                    col = steel[1] if y <= 14 else steel[2]
                elif r2 > 0.84:
                    col = steel[3] if (x + y) < 32 else steel[4]
                else:
                    # Metallic silver sheen bands across the water
                    band = (y - 13) + (x - 5) * 0.12
                    if band < 1.8:
                        col = steel[4]
                    elif band < 3.6:
                        col = steel[5]
                    elif band < 5.2:
                        col = coolwhite[3]
                    else:
                        col = steel[6]
                px(img, x, y, col)

    # Shimmering concentric silver water ripples
    ripple_pts_bright = [
        (7, 16), (8, 15), (9, 15),
        (22, 16), (23, 17), (22, 18),
        (9, 18), (10, 19), (11, 19),
        (19, 19), (20, 19),
        # Meniscus ripple hugging the base of the central hat
        (10, 17), (10, 18), (11, 18), (12, 19), (13, 19),
        (18, 19), (19, 18), (20, 18), (21, 17),
    ]
    for rxp, ryp in ripple_pts_bright:
        px(img, rxp, ryp, coolwhite[5])
    for rxp, ryp in [(6, 17), (7, 18), (14, 20), (15, 20), (16, 20), (17, 20), (23, 16), (24, 17)]:
        px(img, rxp, ryp, coolwhite[4])
    # Subtle dark hat reflection directly beneath the hat crown in the front water
    hline(img, 14, 17, 19, steel[3])

    # 5. Crooked violet hat crown rising from the centre of the silver water
    # Format: y -> list of (x_start, x_end) horizontal segments
    hat_segments: dict[int, list[tuple[int, int]]] = {
        2: [(15, 17)],
        3: [(14, 19)],
        4: [(13, 20)],
        5: [(12, 21)],
        6: [(12, 22)],
        7: [(11, 17), (20, 23)],
        8: [(11, 17), (21, 23)],
        9: [(11, 17), (22, 22)],
        10: [(11, 17)],
        11: [(11, 17)],
        12: [(11, 18)],
        13: [(11, 18)],
        14: [(11, 19)],
        15: [(11, 19)],
        16: [(11, 20)],
        17: [(11, 20)],
        18: [(12, 19)],
    }

    hat_pixels = set()
    for hy, segs in hat_segments.items():
        for x0, x1 in segs:
            for hx in range(x0, x1 + 1):
                hat_pixels.add((hx, hy))

    for hx, hy in sorted(hat_pixels):
        is_bottom_waterline = (hy == 18) or (hy == 17 and hx in (11, 20))
        is_edge = (
            (hx - 1, hy) not in hat_pixels
            or (hx + 1, hy) not in hat_pixels
            or (hx, hy - 1) not in hat_pixels
            or (hx, hy + 1) not in hat_pixels
        )
        if is_bottom_waterline:
            col = ink[1] if 13 <= hx <= 17 else ink[0]
        elif is_edge:
            col = ink[0]
        else:
            # Cloth folds & top-left lighting on the crooked violet cone
            if (hy == 9 and 13 <= hx <= 16) or (hy == 13 and 14 <= hx <= 17):
                # Slouch fabric crease shadow
                col = ink[1]
            elif (hy == 10 and 12 <= hx <= 14) or (hy == 14 and 12 <= hx <= 14):
                # Lit fabric ridge right below the crease
                col = white[1] if hx == 12 else white[0]
            elif hy <= 4 and hx <= 17:
                col = white[1] if hx <= 15 else white[0]
            elif hx <= 13:
                col = white[1] if (hx == 12 and hy <= 12) else white[0]
            elif hx <= 15:
                col = concrete[1] if hy >= 7 else white[0]
            elif hx <= 17:
                col = ink[2] if hy >= 7 else concrete[1]
            else:
                # Drooping crooked right arch & tip interior
                col = concrete[1] if hy <= 5 else ink[2]
        px(img, hx, hy, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-starlight-boot-lamp", (32, 32), draw_starlight_boot_lamp()),
        ("fa-wizard-card-screen", (48, 32), draw_wizard_card_screen()),
        ("fa-hat-brim-birdbath", (32, 32), draw_hat_brim_birdbath()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        image.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()