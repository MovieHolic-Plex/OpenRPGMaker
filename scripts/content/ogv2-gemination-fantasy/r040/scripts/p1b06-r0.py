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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_shield_lid_provision_hamper() -> Image.Image:
    """32x32: Round blue shield boss-up over a square wicker hamper, overhanging front held by two leather straps."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the hamper
    hline(img, 5, 26, 28, asphalt[1])
    hline(img, 5, 26, 29, asphalt[1])
    hline(img, 7, 24, 29, asphalt[0])
    hline(img, 7, 24, 30, asphalt[1])
    hline(img, 10, 21, 30, asphalt[0])

    # 2. Square wicker hamper body (x=5..26, y=14..28)
    draw.rectangle([6, 15, 25, 27], fill=straw[2])
    # Wicker outer outline (straw[0])
    vline(img, 5, 15, 27, straw[0])
    vline(img, 26, 15, 27, straw[0])
    hline(img, 6, 25, 28, straw[0])

    # Corner vertical braided wicker posts (x=6..7 left lit, x=24..25 right shaded)
    for y in range(15, 27):
        if y % 2 == 0:
            put(img, 6, y, straw[5] if y < 22 else straw[4])
            put(img, 7, y, straw[3])
            put(img, 24, y, straw[2])
            put(img, 25, y, straw[1])
        else:
            put(img, 6, y, straw[4])
            put(img, 7, y, straw[2])
            put(img, 24, y, straw[1])
            put(img, 25, y, straw[1])

    # Bottom braided wicker foot trim (y=27)
    for x in range(6, 26):
        if x < 16:
            put(img, x, 27, straw[3] if x % 2 == 0 else straw[2])
        else:
            put(img, x, 27, straw[2] if x % 2 == 0 else straw[1])

    # Woven front wicker panel (x=8..23, y=15..26)
    for y in range(15, 27):
        for x in range(8, 24):
            cx = (x - 8) // 2
            sub = (x - 8) % 2
            cy = y - 15
            # Left-to-right volume shading across front face
            if cx <= 2:
                hi, mid, lo = straw[5], straw[4], straw[2]
            elif cx <= 5:
                hi, mid, lo = straw[4], straw[3], straw[2]
            else:
                hi, mid, lo = straw[3], straw[2], straw[1]

            if (cx + cy) % 2 == 0:
                put(img, x, y, hi if sub == 0 else mid)
            else:
                put(img, x, y, lo if sub == 1 else straw[1 if cx > 4 else 2])

    # 3. Round blue shield lying boss-up on top (3/4 ellipse overhanging sides & front)
    # Top plane ellipse row spans: y=4..14, x=2..29 (center 15.5, 9.0)
    top_spans = {
        4: (10, 21),
        5: (6, 25),
        6: (4, 27),
        7: (3, 28),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (3, 28),
        12: (4, 27),
        13: (6, 25),
        14: (10, 21),
    }

    # Bottom-most y of top plane for each x in 2..29
    y_bot = {}
    y_top = {}
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            y_bot[x] = max(y_bot.get(x, y), y)
            y_top[x] = min(y_top.get(x, y), y)

    # Cast overhang shadow from the shield rim onto the square hamper front
    for x in range(6, 26):
        yb = y_bot[x]
        # Front rim occupies yb+1 and yb+2; cast shadow sits at yb+3 and yb+4
        if yb + 3 <= 27:
            put(img, x, yb + 3, straw[0])
        if yb + 4 <= 27:
            curr = img.getpixel((x, yb + 4))
            put(img, x, yb + 4, straw[0] if x > 18 else straw[1])

    # Draw 2px front thickness of overhanging steel shield rim (yb+1, yb+2)
    for x in range(2, 30):
        yb = y_bot[x]
        if x < 9:
            rim_face = steel[4] if x < 5 else steel[3]
        elif x < 21:
            rim_face = steel[3] if x < 15 else steel[2]
        else:
            rim_face = steel[1]
        put(img, x, yb + 1, rim_face)
        put(img, x, yb + 2, steel[0])
        # Close outer vertical edge of rim at extreme left/right
        if x in (2, 29):
            put(img, x, yb + 1, steel[0])

    # Fill top plane of shield (steel rim + blue painted board field)
    for y, (xl, xr) in top_spans.items():
        for x in range(xl, xr + 1):
            nx = (x - 15.5) / 13.8
            ny = (y - 9.0) / 5.6
            dist = math.hypot(nx, ny)
            light = (-nx * 0.72 - ny * 0.69)

            is_upper_border = (y == y_top[x]) or (x == xl) or (x == xr)
            is_lower_border = (y == y_bot[x])

            if is_upper_border and not is_lower_border:
                put(img, x, y, steel[0])
            elif is_lower_border:
                # Front-top lip bevel of the steel rim
                if x in (2, 29):
                    put(img, x, y, steel[0])
                elif x < 11:
                    put(img, x, y, steel[5])
                elif x < 20:
                    put(img, x, y, steel[4])
                else:
                    put(img, x, y, steel[2])
            elif dist >= 0.77:
                # Steel rim top band
                if light > 0.35:
                    put(img, x, y, steel[6] if light > 0.58 else steel[5])
                elif light > -0.1:
                    put(img, x, y, steel[4])
                elif light > -0.45:
                    put(img, x, y, steel[3])
                else:
                    put(img, x, y, steel[2])
            elif dist >= 0.69:
                # Inner rim groove separating steel hoop from painted blue wood
                put(img, x, y, blue[0] if light < 0.25 else blue[1])
            else:
                # Blue painted wooden shield face with subtle board seams & convex sheen
                if y in (7, 11) and x % 3 != 0:
                    # Subtle painted wood plank seam
                    shade = 2 if light > 0.05 else 1
                else:
                    if light > 0.36:
                        shade = 5
                    elif light > 0.12:
                        shade = 4
                    elif light > -0.20:
                        shade = 3
                    else:
                        shade = 2
                put(img, x, y, blue[shade])

    # Small steel rim rivets around the shield hoop
    for rx, ry, col in [
        (7, 6, steel[6]),
        (15, 5, steel[6]),
        (23, 6, steel[5]),
        (4, 9, steel[6]),
        (27, 9, steel[3]),
        (7, 12, steel[5]),
        (24, 12, steel[3]),
    ]:
        put(img, rx, ry, col)

    # Central raised steel boss (boss-up!) at center of shield
    # Boss cast shadow onto bottom-right of blue field
    for sx, sy in [(18, 8), (19, 8), (18, 9), (19, 9), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10)]:
        put(img, sx, sy, blue[0])

    # Boss base flange (x=12..19, y=7..9)
    hline(img, 13, 18, 6, steel[2])
    hline(img, 12, 19, 7, steel[3])
    hline(img, 12, 19, 8, steel[3])
    hline(img, 12, 19, 9, steel[1])
    put(img, 12, 8, steel[5])  # left flange rivet
    put(img, 19, 8, steel[4])  # right flange rivet

    # Raised hemispherical boss dome protruding upward (y=5..9, x=13..18)
    hline(img, 14, 17, 5, steel[0])
    put(img, 13, 6, steel[0])
    put(img, 14, 6, steel[6])
    put(img, 15, 6, steel[6])
    put(img, 16, 6, steel[5])
    put(img, 17, 6, steel[3])
    put(img, 18, 6, steel[0])

    put(img, 13, 7, steel[0])
    put(img, 14, 7, steel[6])
    put(img, 15, 7, steel[5])
    put(img, 16, 7, steel[4])
    put(img, 17, 7, steel[2])
    put(img, 18, 7, steel[0])

    put(img, 13, 8, steel[1])
    put(img, 14, 8, steel[4])
    put(img, 15, 8, steel[3])
    put(img, 16, 8, steel[2])
    put(img, 17, 8, steel[1])
    put(img, 18, 8, steel[0])

    hline(img, 14, 17, 9, steel[0])

    # 4. Two leather straps holding the overhanging front shield rim down onto the hamper
    # Left strap x=8..11, Right strap x=20..23
    for s_idx, sx in enumerate([8, 20]):
        # Contact shadow on wicker to the right & below strap
        vline(img, sx + 4, 18, 25, straw[0])
        hline(img, sx + 1, sx + 3, 26, straw[0])

        for dx in range(4):
            x = sx + dx
            yb = y_bot[x]
            top_hook = yb - 1
            bot_end = 25

            if dx in (0, 3):
                # Dark leather side border (wood[0])
                vline(img, x, top_hook, bot_end, wood[0])
            else:
                # Top hook anchor & bright curve wrapping over the overhanging shield rim
                put(img, x, top_hook, wood[0])
                put(img, x, yb, wood[6] if (dx == 1 and s_idx == 0) else wood[5])
                put(img, x, yb + 1, wood[5] if dx == 1 else wood[4])
                put(img, x, yb + 2, wood[4] if dx == 1 else wood[3])
                # Slight shadow tuck directly under the overhanging rim (yb + 3)
                put(img, x, yb + 3, wood[2] if dx == 1 else wood[1])
                # Vertical strap down hamper face
                for y in range(yb + 4, bot_end):
                    if s_idx == 0:
                        col = wood[4] if dx == 1 else wood[3]
                    else:
                        col = wood[3] if dx == 1 else wood[2]
                    put(img, x, y, col)
                put(img, x, bot_end, wood[0])

        # Steel buckle fastening each strap on the hamper front (y=21..22)
        put(img, sx, 21, steel[0])
        put(img, sx + 1, 21, steel[6] if s_idx == 0 else steel[5])
        put(img, sx + 2, 21, steel[4])
        put(img, sx + 3, 21, steel[0])

        put(img, sx, 22, steel[0])
        put(img, sx + 1, 22, steel[4])
        put(img, sx + 2, 22, steel[2])
        put(img, sx + 3, 22, steel[0])

    return img


def draw_giants_bronze_comb() -> Image.Image:
    """32x16: Giant bronze comb lying diagonally in pale dust, arched spine & 5 blunt teeth casting one clearly toothed shadow."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    kinari = PAL["kinari"]
    stone = PAL["stone"]
    fw = PAL["floorwood"]
    yel = PAL["yellow"]

    # 1. Organic diagonal bed of pale dust across 32x16
    dust_spans = {
        1: (8, 12),
        2: (6, 14),
        3: (5, 14),
        4: (5, 15),
        5: (5, 15),
        6: (5, 15),
        7: (4, 15),
        8: (4, 15),
        9: (4, 15),
        10: (4, 15),
        11: (3, 15),
        12: (3, 15),
        13: (3, 15),
        14: (3, 14),
        15: (3, 14),
        16: (2, 14),
        17: (2, 14),
        18: (2, 14),
        19: (2, 13),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (2, 12),
        24: (2, 12),
        25: (2, 12),
        26: (2, 11),
        27: (2, 11),
        28: (3, 11),
        29: (3, 11),
        30: (4, 10),
        31: (5, 8),
    }

    dust_interior = set()
    for x, (yt, yb) in dust_spans.items():
        for y in range(yt, yb + 1):
            is_edge = (
                y == yt
                or y == yb
                or (x - 1 not in dust_spans)
                or (y < dust_spans[x - 1][0] or y > dust_spans[x - 1][1])
                or (x + 1 not in dust_spans)
                or (y < dust_spans[x + 1][0] or y > dust_spans[x + 1][1])
            )
            if is_edge:
                put(img, x, y, kinari[0])
            else:
                dust_interior.add((x, y))
                # Wind-rippled pale dust shading (top-left bright, bottom-right warm mid)
                ripple = (x + y * 2) % 7
                if y <= yt + 2 and x < 26:
                    col = kinari[5] if ripple != 0 else kinari[4]
                elif y >= yb - 1 or x >= 28:
                    col = kinari[2] if (x + y) % 2 == 0 else kinari[3]
                else:
                    if ripple in (0, 1, 2):
                        col = kinari[5]
                    elif ripple in (3, 4, 5):
                        col = kinari[4]
                    else:
                        col = kinari[3]
                put(img, x, y, col)

    # 2. Comb geometry definitions (diagonal tilt up-right + arched spine + 5 blunt teeth)
    # 5 blunt teeth, each 4px wide with 2px gaps (pitch = 6px): x=2..5, 8..11, 14..17, 20..23, 26..29
    tooth_xs = [2, 8, 14, 20, 26]
    tooth_ybases = [7, 6, 5, 4, 3]
    tooth_len = 4  # blunt stubby giant teeth: y_base+1 .. y_base+4

    # Spine [y_top, y_base] per column x in 2..29 (strongly arched crest in middle, tapered ends)
    spine_cols = {
        2: (5, 7),
        3: (4, 7),
        4: (4, 7),
        5: (3, 7),
        6: (3, 6),
        7: (3, 6),
        8: (2, 6),
        9: (2, 6),
        10: (2, 6),
        11: (1, 6),
        12: (1, 5),
        13: (1, 5),
        14: (1, 5),
        15: (1, 5),
        16: (1, 5),
        17: (1, 5),
        18: (1, 4),
        19: (1, 4),
        20: (1, 4),
        21: (1, 4),
        22: (1, 4),
        23: (1, 4),
        24: (1, 3),
        25: (1, 3),
        26: (1, 3),
        27: (2, 3),
        28: (2, 3),
        29: (2, 3),
    }

    # 3. Cast ONE clearly toothed shadow onto the pale dust (offset dx=+2, dy=+4/+5)
    shadow_core = set()
    # Continuous arched spine shadow band connecting across all gaps & below teeth
    for sx, (s_top, s_base) in spine_cols.items():
        for dy in range(1, 6):
            tx = sx + 2
            ty = s_base + dy
            # Trim bottom of spine band to s_base + 5 on left/mid, s_base + 5 on right so 5 shadow teeth jut out 2px
            max_band = s_base + 5
            if ty <= max_band and (tx, ty) in dust_interior:
                # Keep band ending right at y_tip + 1 so shadow teeth stick out cleanly below it
                # Notice tooth tip near sx is s_base + 4, so s_base + 5 is 1px below the bronze teeth tips!
                shadow_core.add((tx, ty))

    # Wait: make the spine shadow band end at s_base + 4..5 continuously, and make the 5 shadow teeth
    # project down to s_base + 6..7 (2 full rows below the continuous shadow spine bar!)
    shadow_core.clear()
    for sx in range(2, 29):
        _, s_base = spine_cols[sx]
        tx = sx + 2
        # Continuous diagonal arched spine shadow bar from s_base+1 down to s_base+5
        # Adjust bar bottom smoothly along diagonal so every shadow tooth protrudes 2px past it
        bar_bot = 12 - (sx - 2) // 6
        for ty in range(s_base + 1, bar_bot + 1):
            if (tx, ty) in dust_interior:
                shadow_core.add((tx, ty))

    # Add the 5 distinct blunt shadow teeth jutting out from the continuous shadow bar
    # Pitch = 6px: 3px wide shadow tooth + 3px wide bright lit pale dust gap!
    for idx, tx0 in enumerate(tooth_xs):
        bar_bot = 12 - idx
        sh_x_start = tx0 + 2  # 4..6, 10..12, 16..18, 22..24, 28..30
        for sx in range(sh_x_start, sh_x_start + 3):
            for sy in range(bar_bot + 1, bar_bot + 3):
                if (sx, sy) in dust_interior:
                    shadow_core.add((sx, sy))

    # Render toothed shadow onto the dust using dark stone/kinari shadow shades
    for (sx, sy) in shadow_core:
        # Soft dark rim at far tip, deep crisp core inside
        is_bottom_tip = (sx, sy + 1) not in shadow_core
        put(img, sx, sy, kinari[0] if is_bottom_tip and sx > 27 else stone[1])

    # 4. Draw the 5 thick blunt bronze teeth (3/4 top plane + dark right/bottom thickness)
    tooth_pixels = set()
    for tx0, yb in zip(tooth_xs, tooth_ybases):
        ytip = yb + tooth_len
        for dx in range(4):
            x = tx0 + dx
            for y in range(yb + 1, ytip + 1):
                tooth_pixels.add((x, y))
                if y == ytip:
                    # Blunt bottom outline
                    put(img, x, y, fw[0])
                elif dx == 0:
                    # Left dark bronze outline
                    put(img, x, y, fw[0])
                elif dx == 3:
                    # Right dark bronze outline
                    put(img, x, y, fw[0])
                elif y == ytip - 1:
                    # 3/4 vertical blunt front tip thickness
                    put(img, x, y, fw[2] if dx == 1 else fw[1])
                else:
                    # Top plane of thick bronze tooth (lit left bevel, shaded right bevel)
                    if dx == 1:
                        put(img, x, y, yel[4] if y == yb + 1 else yel[3])
                    else:
                        put(img, x, y, fw[4] if y == yb + 1 else fw[3])

    # 5. Draw the arched giant bronze spine (3/4 beveled arch + fuller groove + front thickness)
    for x, (yt, yb) in spine_cols.items():
        prev_yt, prev_yb = spine_cols.get(x - 1, (99, -1))
        next_yt, next_yb = spine_cols.get(x + 1, (99, -1))
        for y in range(yt, yb + 1):
            is_top = y == yt
            is_left = y < prev_yt or y > prev_yb
            is_right = y < next_yt or y > next_yb
            is_bot = y == yb

            if is_top or is_left or is_right:
                put(img, x, y, fw[0])
            elif is_bot:
                # Underside edge between teeth gets dark outline; above teeth blends into tooth root with 3/4 ridge
                if (x, y + 1) not in tooth_pixels:
                    put(img, x, y, fw[0])
                else:
                    # Inner tooth root join
                    in_tooth_inner = any(tx0 < x < tx0 + 3 for tx0 in tooth_xs)
                    put(img, x, y, fw[2] if in_tooth_inner else fw[0])
            elif y == yt + 1:
                # Bright top-left lit arch crest with specular glint near peak
                if 11 <= x <= 18:
                    put(img, x, y, yel[5])
                elif 5 <= x <= 24:
                    put(img, x, y, yel[4])
                else:
                    put(img, x, y, yel[3])
            elif y == yb - 1 and (yb - yt) >= 4:
                # 3/4 lower spine bevel / engraved fuller line
                put(img, x, y, fw[2] if x < 18 else fw[1])
            else:
                # Mid bronze top plane of spine
                put(img, x, y, yel[3] if x < 16 else fw[4])

    # A couple tiny pale dust grains nestled over the extreme lower-left edge where the comb settles into dust
    put(img, 2, 11, kinari[4])
    put(img, 1, 10, kinari[5])

    return img


def draw_cave_drip_fan() -> Image.Image:
    """32x32: Low charcoal boulder supporting a cream flowstone sheet folding into 3 thick scallops above ground."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under the low boulder
    hline(img, 4, 27, 28, kuro[1])
    hline(img, 5, 26, 29, kuro[1])
    hline(img, 7, 24, 29, kuro[0])
    hline(img, 8, 23, 30, kuro[1])
    hline(img, 11, 20, 30, kuro[0])

    # 2. Low charcoal boulder (x=2..29, y=4..28)
    boulder_spans = {
        4: (10, 20),
        5: (7, 23),
        6: (5, 25),
        7: (4, 26),
        8: (3, 27),
        9: (3, 28),
        10: (2, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (3, 29),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
        25: (4, 27),
        26: (4, 27),
        27: (5, 26),
        28: (7, 24),
    }

    for y, (xl, xr) in boulder_spans.items():
        prev_xl, prev_xr = boulder_spans.get(y - 1, (99, -1))
        next_xl, next_xr = boulder_spans.get(y + 1, (99, -1))
        for x in range(xl, xr + 1):
            is_outline = (
                y == 4
                or y == 28
                or x == xl
                or x == xr
                or x < prev_xl
                or x > prev_xr
                or x < next_xl
                or x > next_xr
            )
            if is_outline:
                put(img, x, y, kuro[0])
            else:
                # Faceted 3/4 charcoal rock planes (top-left lit, right/bottom dark)
                if y <= 11 and x <= 14:
                    # Top-left boulder crown & shoulder
                    if (x + y) == 13 or (y == 6 and 7 <= x <= 10):
                        col = kuro[5]
                    elif x < 10 and y < 10:
                        col = kuro[4]
                    else:
                        col = kuro[3]
                elif x <= 8 and y <= 21:
                    # Left faceted rock shoulder
                    if y in (12, 17) and x <= 6:
                        col = kuro[4]
                    elif y < 18:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                elif y <= 9 and x <= 22:
                    # Top-back crown ridge
                    col = kuro[3] if x < 18 else kuro[2]
                elif x >= 23 and y <= 16:
                    # Upper-right charcoal rock shoulder
                    col = kuro[2] if y < 12 else kuro[1]
                elif y >= 25:
                    # Low rock base ledge peeking out above the ground contact line
                    col = kuro[2] if (x < 13 and y == 27) else kuro[1]
                else:
                    col = kuro[1]
                put(img, x, y, col)

    # Add crisp rock facet cracks on exposed charcoal shoulders
    for cx, cy, col in [
        (4, 14, kuro[1]),
        (5, 15, kuro[1]),
        (3, 19, kuro[1]),
        (26, 13, kuro[0]),
        (27, 14, kuro[0]),
        (25, 19, kuro[0]),
        (26, 20, kuro[0]),
    ]:
        put(img, cx, cy, col)

    # 3. Cream sheet of flowstone fanning from top of boulder and folding into 3 thick scallops
    # Top plane spans: y=6..13 (fans outward from drip origin x=11..19 at y=6 to x=5..26 at y=13)
    # Front face spans: y=14..25 across x=4..27, divided into 3 thick rounded scallops:
    #   Left scallop:   x=4..11  (belly bottom y=24)
    #   Fold notch 1:   x=11     (pinches up to y=21)
    #   Center scallop: x=11..20 (belly bottom y=25)
    #   Fold notch 2:   x=20     (pinches up to y=21)
    #   Right scallop:  x=20..27 (belly bottom y=24)

    flow_top_spans = {
        6: (12, 18),
        7: (10, 20),
        8: (9, 22),
        9: (8, 23),
        10: (7, 24),
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
    }

    # Bottom hem y(x) for x in 4..27 defining the three thick scallops stopping at y=24..25 (above y=28 ground!)
    hem_y = {
        4: 21,
        5: 23,
        6: 24,
        7: 24,
        8: 24,
        9: 23,
        10: 22,
        11: 21,  # Fold pinch 1
        12: 23,
        13: 24,
        14: 25,
        15: 25,
        16: 25,
        17: 25,
        18: 24,
        19: 23,
        20: 21,  # Fold pinch 2
        21: 22,
        22: 23,
        23: 24,
        24: 24,
        25: 24,
        26: 23,
        27: 21,
    }

    # Left/right outer boundaries of front draping fan for y=14..25
    def flow_in_bounds(x: int, y: int) -> bool:
        if y < 6:
            return False
        if y <= 13:
            xl, xr = flow_top_spans[y]
            return xl <= x <= xr
        if x < 4 or x > 27:
            return False
        if x in (4, 27) and y < 15:
            return False
        return y <= hem_y[x]

    # Cast deep overhang shadow from the 3 thick hovering scallops onto the boulder base (y=hem_y+1 .. hem_y+2)
    for x in range(4, 28):
        hy = hem_y[x]
        for sy in range(hy + 1, min(28, hy + 3)):
            if boulder_spans[sy][0] < x < boulder_spans[sy][1]:
                put(img, x, sy, kuro[0])

    # Paint the cream flowstone sheet
    for y in range(6, 26):
        for x in range(4, 28):
            if not flow_in_bounds(x, y):
                continue

            # Material-matched outline (cream[0]) around outer perimeter of flowstone
            is_outer = (
                not flow_in_bounds(x - 1, y)
                or not flow_in_bounds(x + 1, y)
                or not flow_in_bounds(x, y - 1)
                or not flow_in_bounds(x, y + 1)
            )
            if is_outer:
                put(img, x, y, cream[0])
                continue

            # --- TOP PLANE (y = 6..13, ~40% of flowstone height, clear 3/4 view) ---
            if y <= 13:
                # Concentric mineral dripstone terraces fanning from (15, 6)
                r = math.hypot((x - 15.0) * 0.75, (y - 6.0) * 1.15)
                slope_bias = (15.5 - x) * 0.04
                if abs(r - 2.6) < 0.45 or abs(r - 5.2) < 0.45:
                    # Glossy wet rimstone highlight step
                    col = cream[6] if x <= 18 else cream[5]
                elif abs(r - 3.3) < 0.42 or abs(r - 5.9) < 0.42:
                    # Subtle terrace step crease
                    col = cream[4] if x <= 15 else cream[3]
                else:
                    if x <= 14 + slope_bias * 5:
                        col = cream[5]
                    elif x <= 20:
                        col = cream[4]
                    else:
                        col = cream[3]
                # Start of the two fold valleys curving forward across the brow (y=11..13)
                if y >= 11 and x in (11 + (13 - y) // 2, 20 - (13 - y) // 2):
                    col = cream[2] if y == 13 else cream[3]
                # Bright brow highlight at front rollover (y=13)
                if y == 13 and x not in (11, 20):
                    if x in (6, 7, 13, 14, 15, 22):
                        col = cream[6]
                    elif x < 23:
                        col = cream[5]
                put(img, x, y, col)
                continue

            # --- FRONT FACE: THREE THICK PLEATED SCALLOPS (y = 14..24) ---
            hy = hem_y[x]
            dist_from_hem = hy - y  # 1 = directly inside bottom outline, 2..3 = thick rolled lip

            # Determine which of the 3 scallops x belongs to, and normalized lobe coordinate u in [0..1]
            # Fold valleys fan slightly from x=11.5 (y=14) -> x=11 (y=21) and x=19.5 (y=14) -> x=20 (y=21)
            v1 = 11.5 - 0.5 * ((y - 14) / 7.0)
            v2 = 19.5 + 0.5 * ((y - 14) / 7.0)

            if abs(x - v1) <= 0.55 or abs(x - v2) <= 0.55:
                # Deep pleated fold crease between scallops
                col = cream[1] if y >= 16 else cream[2]
            else:
                if x < v1:
                    # Left Scallop (x ~ 5..10)
                    u = (x - 5.0) / max(1.0, (v1 - 5.5))
                    lobe_bias = 0
                elif x < v2:
                    # Center Scallop (x ~ 12..19)
                    u = (x - (v1 + 0.5)) / max(1.0, (v2 - v1 - 1.0))
                    lobe_bias = 0
                else:
                    # Right Scallop (x ~ 21..26), slightly less direct top-left light
                    u = (x - (v2 + 0.5)) / max(1.0, (26.0 - v2 - 0.5))
                    lobe_bias = -1

                # Cylindrical shading across each thick scallop lobe (top-left lit crest around u ~ 0.25)
                if u < 0.14:
                    shade = 3 + lobe_bias
                elif u < 0.42:
                    shade = 6 if (lobe_bias == 0 and u < 0.30 and y < hy - 2) else (5 + lobe_bias)
                elif u < 0.68:
                    shade = 4 + lobe_bias
                elif u < 0.88:
                    shade = 3 + lobe_bias
                else:
                    shade = 2

                # Thick 3px rolled bottom mineral lip on each scallop ("folds into three thick scallops")
                if dist_from_hem == 1:
                    # Under-turned thick mineral underside bevel just above cream[0] bottom outline
                    shade = min(shade, 2) if u < 0.55 else 1
                elif dist_from_hem == 2:
                    # Rounded lower lip transition
                    shade = max(2, shade - 1)
                elif dist_from_hem == 3:
                    # Swollen bulbous dripstone rim highlight just above the under-turn
                    shade = min(6, shade + 1)

                shade = max(1, min(6, shade))
                col = cream[shade]

            put(img, x, y, col)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shield-lid-provision-hamper", (32, 32), draw_shield_lid_provision_hamper()),
        ("fa-giants-bronze-comb", (32, 16), draw_giants_bronze_comb()),
        ("fa-cave-drip-fan", (32, 32), draw_cave_drip_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()