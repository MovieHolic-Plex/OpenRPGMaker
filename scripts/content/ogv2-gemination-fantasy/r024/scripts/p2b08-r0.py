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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel {idx}")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_ski_jump_snowboard():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    maple = PAL["maple"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Soft opaque ground contact shadow (slightly offset down-right from top-left light)
    draw.line([(4, 12), (6, 12)], fill=pavement[1])
    draw.line([(6, 13), (30, 13)], fill=asphalt[1])
    draw.line([(8, 13), (28, 13)], fill=asphalt[0])
    draw.line([(10, 14), (27, 14)], fill=asphalt[1])
    draw.line([(13, 14), (24, 14)], fill=asphalt[0])

    # Upturned blunt nose on the left (x = 1..8), rising 3 px above the flat deck
    # x = 1: broad 4px blunt tip edge
    for y in range(4, 8):
        put_px(img, 1, y, red[0])

    # x = 2
    put_px(img, 2, 3, red[0])
    put_px(img, 2, 4, red[5])
    put_px(img, 2, 5, red[5])
    put_px(img, 2, 6, red[4])
    put_px(img, 2, 7, red[3])
    put_px(img, 2, 8, cedar[3])
    put_px(img, 2, 9, maple[0])

    # x = 3
    put_px(img, 3, 2, red[0])
    put_px(img, 3, 3, red[5])
    put_px(img, 3, 4, red[5])
    put_px(img, 3, 5, red[4])
    put_px(img, 3, 6, red[4])
    put_px(img, 3, 7, red[3])
    put_px(img, 3, 8, red[1])
    put_px(img, 3, 9, cedar[3])
    put_px(img, 3, 10, maple[0])

    # x = 4
    put_px(img, 4, 2, red[0])
    put_px(img, 4, 3, red[5])
    put_px(img, 4, 4, red[4])
    put_px(img, 4, 5, red[4])
    put_px(img, 4, 6, red[4])
    put_px(img, 4, 7, red[3])
    put_px(img, 4, 8, red[2])
    put_px(img, 4, 9, cedar[3])
    put_px(img, 4, 10, maple[0])

    # x = 5
    put_px(img, 5, 2, red[0])
    put_px(img, 5, 3, red[4])
    put_px(img, 5, 4, red[4])
    put_px(img, 5, 5, red[4])
    put_px(img, 5, 6, red[3])
    put_px(img, 5, 7, red[3])
    put_px(img, 5, 8, red[2])
    put_px(img, 5, 9, red[1])
    put_px(img, 5, 10, cedar[2])
    put_px(img, 5, 11, maple[0])

    # x = 6
    put_px(img, 6, 3, red[0])
    put_px(img, 6, 4, red[4])
    put_px(img, 6, 5, red[3])
    put_px(img, 6, 6, red[3])
    put_px(img, 6, 7, red[2])
    put_px(img, 6, 8, red[2])
    put_px(img, 6, 9, red[1])
    put_px(img, 6, 10, cedar[2])
    put_px(img, 6, 11, maple[0])

    # x = 7 (concave bend where nose meets flat board)
    put_px(img, 7, 4, red[0])
    put_px(img, 7, 5, red[3])
    put_px(img, 7, 6, red[3])
    put_px(img, 7, 7, red[2])
    put_px(img, 7, 8, red[2])
    put_px(img, 7, 9, red[2])
    put_px(img, 7, 10, red[1])
    put_px(img, 7, 11, cedar[2])
    put_px(img, 7, 12, maple[0])

    # x = 8..27: broad flat snow-riding deck + front thickness sidewall
    for x in range(8, 28):
        put_px(img, x, 5, red[0])
        put_px(img, x, 6, red[4] if x < 20 else red[3])
        put_px(img, x, 7, red[4] if (9 <= x < 16) else red[3])
        # Longitudinal ski-jump tracking groove across center of deck
        put_px(img, x, 8, red[2] if x >= 9 else red[1])
        put_px(img, x, 9, red[3] if x < 23 else red[2])
        # Front top-deck bevel highlight above wood-laminate sidewall
        put_px(img, x, 10, red[4] if (9 <= x < 19) else red[3])
        side_col = cedar[4] if x < 14 else (cedar[3] if x < 22 else cedar[2])
        put_px(img, x, 11, side_col)
        put_px(img, x, 12, maple[0])

    # Blunt rounded tail (x = 28..30)
    put_px(img, 28, 5, red[0])
    put_px(img, 28, 6, red[2])
    put_px(img, 28, 7, red[3])
    put_px(img, 28, 8, red[2])
    put_px(img, 28, 9, red[2])
    put_px(img, 28, 10, red[2])
    put_px(img, 28, 11, cedar[1])
    put_px(img, 28, 12, maple[0])

    put_px(img, 29, 6, red[0])
    put_px(img, 29, 7, red[2])
    put_px(img, 29, 8, red[2])
    put_px(img, 29, 9, red[1])
    put_px(img, 29, 10, cedar[1])
    put_px(img, 29, 11, maple[0])

    for y in range(7, 11):
        put_px(img, 30, y, maple[0])

    # Two raised 3D leather foot loops arching across the top plane (bx = 10 and bx = 19)
    for bx in (10, 19):
        # Cast drop shadow on the red deck to the right of each raised strap
        for y in range(6, 11):
            put_px(img, bx + 6, y, red[1] if y < 9 else maple[1])

        # Back anchor & left side of raised arch (protrudes to y = 3 above board back edge y = 5)
        put_px(img, bx, 4, wood[0])
        put_px(img, bx, 5, wood[0])
        put_px(img, bx, 6, wood[3])
        put_px(img, bx, 7, red[1])
        put_px(img, bx, 8, red[1])

        put_px(img, bx + 1, 3, wood[0])
        put_px(img, bx + 1, 4, cedar[5])
        put_px(img, bx + 1, 5, cedar[4])
        # Visible dark tunnel hollow underneath the raised leather arch
        put_px(img, bx + 1, 6, darkwood[0])
        put_px(img, bx + 1, 7, darkwood[0])
        put_px(img, bx + 1, 8, maple[0])

        put_px(img, bx + 2, 3, wood[0])
        put_px(img, bx + 2, 4, cedar[5])
        put_px(img, bx + 2, 5, cedar[4])
        put_px(img, bx + 2, 6, wood[0])
        put_px(img, bx + 2, 7, darkwood[0])
        put_px(img, bx + 2, 8, maple[0])
        put_px(img, bx + 2, 9, maple[1])

        # Front strap leg descending to front deck edge with rivet fastener
        put_px(img, bx + 3, 3, wood[0])
        put_px(img, bx + 3, 4, cedar[4])
        put_px(img, bx + 3, 5, wood[5])
        put_px(img, bx + 3, 6, wood[4])
        put_px(img, bx + 3, 7, wood[0])
        put_px(img, bx + 3, 8, wood[0])
        put_px(img, bx + 3, 9, wood[3])
        put_px(img, bx + 3, 10, wood[2])
        put_px(img, bx + 3, 11, wood[0])

        put_px(img, bx + 4, 4, wood[0])
        put_px(img, bx + 4, 5, wood[4])
        put_px(img, bx + 4, 6, wood[5])
        put_px(img, bx + 4, 7, wood[4])
        put_px(img, bx + 4, 8, wood[3])
        put_px(img, bx + 4, 9, wood[4])
        put_px(img, bx + 4, 10, yellow[4])  # Brass rivet on front edge
        put_px(img, bx + 4, 11, wood[0])

        for y in range(5, 11):
            put_px(img, bx + 5, y, wood[0])

    return img


def draw_ice_lantern_bucket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    glass = PAL["glass"]
    blue = PAL["blue"]
    tile = PAL["tile"]
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    cx = 15.5
    top_cy = 7.4
    top_rx = 11.0
    top_ry = 4.3
    bot_cy = 25.3
    bot_rx = 8.0
    bot_ry = 3.1

    # Deterministic uneven melt/frost offsets along the bucket's open rim
    back_rim_wave = [
        0, 0, 0, 0, 0, 0, -1, -1, 0, 0, 1, 0, -1, -1, -1, 0,
        0, 1, 0, -1, -1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0,
    ]
    front_rim_wave = [
        0, 0, 0, 0, 0, 0, 0, 0, -1, -1, 0, 0, 0, 1, 1, 1,
        1, 0, -1, -1, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    ]
    inner_wave = [
        0, 0, 0, 0, 0, 0, 0, 0, 0, -1, 0, 0, 1, 0, 0, 1,
        1, 0, 0, -1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,
    ]

    # Opaque icy ground contact shadow under narrow base (offset slightly bottom-right)
    for y in range(25, 31):
        for x in range(6, 27):
            sd = ((x - 16.3) / 9.4) ** 2 + ((y - 27.6) / 2.7) ** 2
            if sd <= 1.0:
                put_px(img, x, y, tile[0] if sd < 0.62 else tile[1])

    def wall_rx(y):
        t = max(0.0, min(1.0, (y - top_cy) / (bot_cy - top_cy)))
        return top_rx + (bot_rx - top_rx) * t

    def in_top_ellipse(x, y):
        wy = back_rim_wave[x] * 0.65 if y < top_cy else front_rim_wave[x] * 0.65
        dx = (x - cx) / top_rx
        dy = (y - (top_cy + wy)) / top_ry
        return (dx * dx + dy * dy) <= 1.0

    # Build clean binary silhouette mask of the tapered bucket standing on its narrow end
    mask = [[False] * 32 for _ in range(32)]
    for y in range(2, 30):
        for x in range(3, 29):
            if in_top_ellipse(x, y):
                mask[y][x] = True
            elif top_cy <= y <= bot_cy:
                if abs(x - cx) <= wall_rx(y):
                    mask[y][x] = True
            elif y > bot_cy:
                bd = ((x - cx) / bot_rx) ** 2 + ((y - bot_cy) / bot_ry) ** 2
                if bd <= 1.0:
                    mask[y][x] = True

    flame_cx, flame_cy = 15.5, 18.7

    for y in range(2, 30):
        for x in range(3, 29):
            if not mask[y][x]:
                continue

            is_outline = (
                not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )

            top_elem = in_top_ellipse(x, y)

            if is_outline:
                if top_elem and y <= 10:
                    col = coolwhite[0] if x < 19 else tile[1]
                elif y >= 26 or x >= 17:
                    col = glass[0]
                else:
                    col = blue[0]
                put_px(img, x, y, col)
                continue

            if top_elem:
                # Uneven open top plane + recessed hollow cavity
                idx = (x - cx) / 7.3
                idy = (y - (top_cy + 0.25 + inner_wave[x] * 0.5)) / 2.55
                idist = math.sqrt(idx * idx + idy * idy)

                if idist <= 1.0:
                    if idist > 0.77:
                        # Crisp inner edge of uneven open rim
                        col = coolwhite[1] if y >= 8 else tile[2]
                    else:
                        # Hollow interior wall lit from below by the flame
                        if y <= 6:
                            col = blue[1] if x < 18 else glass[1]
                        elif y == 7:
                            col = blue[2] if x < 18 else glass[1]
                        elif y == 8:
                            if 14 <= x <= 17:
                                col = glass[4]
                            else:
                                col = blue[2] if x < 19 else glass[2]
                        else:
                            if 15 <= x <= 16:
                                col = orange[3]
                            elif 13 <= x <= 18:
                                col = cream[3]
                            else:
                                col = glass[4]
                else:
                    # Milky frosty top rim plane
                    if x < 12:
                        col = white[6] if (x + y) % 3 == 0 else coolwhite[5]
                    elif x < 19:
                        if y >= 10 and 14 <= x <= 17:
                            col = cream[5]  # subtle warm glow under front melt dip
                        else:
                            col = coolwhite[5] if y <= 6 else coolwhite[4]
                    else:
                        col = coolwhite[3] if y <= 8 else coolwhite[2]
                put_px(img, x, y, col)
            else:
                # Tapered bucket front face of milky blue ice
                rx_here = wall_rx(min(y, bot_cy))
                nx = (x - cx) / rx_here
                # Check distance below front rim lip for frosty milky drip fringe
                dx_top = min(0.99, abs(x - cx) / top_rx)
                front_lip_y = top_cy + front_rim_wave[x] * 0.65 + top_ry * math.sqrt(1.0 - dx_top * dx_top)
                lip_dist = y - front_lip_y

                df = math.hypot((x - flame_cx) * 1.15, (y - flame_cy) * 0.85)

                if lip_dist <= 1.5:
                    # Milky uneven frost overhang just below the open rim
                    if nx < -0.25:
                        col = coolwhite[5]
                    elif nx < 0.35:
                        col = glass[6] if not (14 <= x <= 17) else coolwhite[4]
                    else:
                        col = coolwhite[3]
                elif y >= 25:
                    # Thick cloudy frozen ice base at the narrow bottom end
                    if nx < -0.3:
                        col = coolwhite[4] if y == 25 else coolwhite[3]
                    elif nx < 0.3:
                        col = glass[5] if y == 25 else tile[4]
                    else:
                        col = tile[2] if y == 25 else glass[1]
                elif nx < -0.62:
                    # Milky left wall edge catching top-left light
                    col = coolwhite[4] if y < 19 else glass[6]
                elif nx > 0.58:
                    # Shaded thick right wall edge
                    col = tile[3] if y < 18 else (glass[2] if nx < 0.78 else glass[1])
                else:
                    # Translucent blue front window diffusing light around the flame
                    if df < 2.8:
                        col = glass[6]
                    elif df < 4.3:
                        col = blue[5] if nx < 0.1 else glass[5]
                    elif df < 6.0:
                        col = blue[4] if nx < 0.25 else glass[4]
                    elif df < 7.8:
                        col = blue[3] if nx < 0.2 else glass[3]
                    else:
                        col = blue[2] if nx < 0.15 else blue[1]
                put_px(img, x, y, col)

    # Subtle frost crystal veins and refraction flecks on the milky-blue front
    for fx, fy, fcol in [
        (9, 15, coolwhite[5]),
        (10, 16, glass[6]),
        (10, 17, glass[6]),
        (8, 20, coolwhite[4]),
        (9, 21, glass[6]),
        (21, 16, tile[4]),
        (20, 17, blue[2]),
        (21, 21, glass[1]),
        (20, 22, glass[1]),
        (14, 23, cream[3]),
        (15, 23, cream[4]),
        (16, 23, cream[4]),
        (17, 23, glass[5]),
    ]:
        if mask[fy][fx]:
            put_px(img, fx, fy, fcol)

    # Single amber flame clearly visible through the blue front (x = 14..17, y = 15..22)
    flame_pixels = [
        (15, 15, orange[3]),
        (15, 16, orange[4]), (16, 16, orange[3]),
        (14, 17, orange[3]), (15, 17, yellow[4]), (16, 17, orange[4]), (17, 17, orange[2]),
        (14, 18, orange[4]), (15, 18, yellow[5]), (16, 18, yellow[4]), (17, 18, orange[3]),
        (14, 19, orange[4]), (15, 19, yellow[5]), (16, 19, yellow[5]), (17, 19, orange[4]),
        (14, 20, orange[3]), (15, 20, yellow[4]), (16, 20, yellow[4]), (17, 20, orange[3]),
        (15, 21, orange[3]), (16, 21, orange[2]),
        (15, 22, orange[1]), (16, 22, tile[2]),
    ]
    for fx, fy, fcol in flame_pixels:
        put_px(img, fx, fy, fcol)

    return img


def draw_fur_hand_muff():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    red = PAL["red"]
    maple = PAL["maple"]
    pavement = PAL["pavement"]

    # Soft opaque ground contact shadow
    draw.line([(5, 13), (28, 13)], fill=pavement[0])
    draw.line([(5, 14), (27, 14)], fill=pavement[1])
    draw.line([(8, 14), (24, 14)], fill=pavement[0])

    # Build cushion-sized horizontal muff silhouette in 3/4 view (front-left wide opening -> back-right end)
    mask = [[False] * 32 for _ in range(16)]
    for y in range(1, 14):
        for x in range(2, 30):
            # Left plump collar around wide front opening
            d_left = ((x - 8.5) / 6.3) ** 2 + ((y - 7.5) / 5.9) ** 2
            # Right plump fur end receding slightly back-right
            d_right = ((x - 23.8) / 5.4) ** 2 + ((y - 6.6) / 5.4) ** 2
            # Plush cylinder bridge connecting both ends
            in_mid = False
            if 8 <= x <= 24:
                t = (x - 8.0) / 16.0
                cy_t = 7.5 * (1.0 - t) + 6.6 * t
                ry_t = 5.9 * (1.0 - t) + 5.4 * t
                # Gentle 1px cinch where the broad ribbon wraps around the middle
                if 16 <= x <= 20:
                    ry_t -= 0.85
                if abs(y - cy_t) <= ry_t:
                    in_mid = True

            if d_left <= 1.0 or d_right <= 1.0 or in_mid:
                mask[y][x] = True

    # Add pixel-art shaggy fur tufts around the outer contour
    for tx, ty in [
        (2, 6), (2, 9), (4, 2), (10, 1), (13, 1),
        (22, 1), (25, 1), (28, 3), (29, 6), (29, 8), (28, 10), (6, 13), (12, 13),
    ]:
        mask[ty][tx] = True

    # Render base plush white fur volume and material-colored outline
    for y in range(1, 15):
        for x in range(1, 31):
            if not mask[y][x]:
                continue
            is_outline = (
                not mask[y - 1][x]
                or not mask[y + 1][x]
                or not mask[y][x - 1]
                or not mask[y][x + 1]
            )
            if is_outline:
                col = white[0] if (y <= 6 or (x <= 6 and y <= 10)) else coolwhite[0]
            else:
                if y <= 3:
                    col = white[6]
                elif y <= 5:
                    col = white[6] if x in (10, 11, 13, 14, 22, 23) else white[5]
                elif y <= 7:
                    col = white[4]
                elif y <= 9:
                    col = white[3]
                elif y <= 11:
                    col = white[2]
                else:
                    col = white[1]
            put_px(img, x, y, col)

    # Soft fur-lock texture strokes & cinch creases beside the middle ribbon
    fur_strokes = [
        (12, 4, white[4]), (13, 4, white[4]),
        (13, 6, white[3]), (14, 6, white[3]),
        (13, 8, white[2]), (14, 8, white[2]),
        (12, 10, coolwhite[2]), (13, 10, white[1]),
        (15, 3, white[3]), (15, 5, white[3]), (16, 7, white[2]), (16, 9, white[1]), (15, 11, coolwhite[1]),
        (22, 4, white[4]), (23, 4, white[5]),
        (23, 6, white[3]), (24, 6, white[3]),
        (25, 5, white[4]), (26, 5, white[4]),
        (22, 8, white[2]), (23, 8, coolwhite[2]),
        (25, 8, white[2]), (26, 9, coolwhite[1]),
        (23, 10, coolwhite[1]), (24, 10, white[1]),
    ]
    for fx, fy, fcol in fur_strokes:
        if mask[fy][fx]:
            put_px(img, fx, fy, fcol)

    # Wide front opening (x = 4..11, y = 4..11) showing deep red quilted lining inside
    open_cx, open_cy = 7.8, 7.7
    open_rx, open_ry = 3.7, 3.6
    for y in range(4, 12):
        for x in range(4, 13):
            d_open = math.sqrt(((x - open_cx) / open_rx) ** 2 + ((y - open_cy) / open_ry) ** 2)
            if d_open <= 1.02:
                if d_open > 0.78:
                    # Fluffy white fur rim overhanging the deep red lining
                    if y <= 6 or x >= 11:
                        col = white[3] if (x + y) % 2 == 0 else maple[0]
                    else:
                        col = maple[1] if x >= 8 else red[1]
                else:
                    # Deep recessed red tunnel on upper-right, lit red satin folds on lower-left floor
                    if y <= 6 or (x >= 9 and y <= 8):
                        col = maple[0] if (x >= 8 and y <= 7) else maple[1]
                    elif y <= 8:
                        col = maple[2] if x <= 7 else maple[1]
                    else:
                        col = red[2] if x <= 8 else maple[2]
                put_px(img, x, y, col)

    # Sculpted highlights & quilted fold creases inside the deep red lining
    lining_details = [
        (8, 6, maple[0]), (9, 6, maple[0]), (9, 7, maple[0]), (10, 7, maple[0]),
        (6, 8, red[2]), (7, 8, maple[2]), (8, 8, maple[1]),
        (6, 9, red[3]), (7, 9, maple[1]), (8, 9, red[2]),
        (7, 10, red[3]), (8, 10, red[3]), (9, 10, maple[2]),
    ]
    for lx, ly, lcol in lining_details:
        put_px(img, lx, ly, lcol)

    # Broad crimson satin ribbon wrapped around the middle in 3D cylindrical curve
    for y in range(2, 13):
        curve_x = int(round(1.8 * math.sin(((y - 2) / 10.0) * math.pi)))
        rx0 = 15 + curve_x
        rx1 = 19 + curve_x
        for x in range(rx0, rx1 + 1):
            if not mask[y][x]:
                continue
            is_top_or_bot = (y == 2 or y == 12 or not mask[y - 1][x] or not mask[y + 1][x])
            if x == rx0 or x == rx1 or is_top_or_bot:
                col = red[0] if y <= 8 else maple[0]
            else:
                if y == 3:
                    col = red[5]
                elif y == 4:
                    col = red[4]
                elif y in (5, 6):
                    col = red[3]
                elif y == 7:
                    col = red[4]
                elif y in (8, 9):
                    col = red[2]
                else:
                    col = red[1]
            put_px(img, x, y, col)

    # Small tied satin ribbon bow resting on the upper-front of the broad ribbon
    bow_pixels = [
        # Left loop
        (15, 3, red[0]), (16, 3, red[0]), (17, 3, red[0]),
        (15, 4, red[0]), (16, 4, red[5]), (17, 4, maple[1]),
        (15, 5, red[0]), (16, 5, red[3]), (17, 5, red[0]),
        # Knot center
        (18, 3, red[5]), (19, 3, red[4]),
        (18, 4, red[4]), (19, 4, red[3]),
        (18, 5, red[0]), (19, 5, red[0]),
        # Right loop
        (20, 3, red[0]), (21, 3, red[0]), (22, 3, red[0]),
        (20, 4, maple[1]), (21, 4, red[4]), (22, 4, red[0]),
        (20, 5, red[0]), (21, 5, red[2]), (22, 5, red[0]),
    ]
    for bx, by, bcol in bow_pixels:
        if mask[by][bx]:
            put_px(img, bx, by, bcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ski-jump-snowboard", (32, 16), draw_ski_jump_snowboard()),
        ("fa-ice-lantern-bucket", (32, 32), draw_ice_lantern_bucket()),
        ("fa-fur-hand-muff", (32, 16), draw_fur_hand_muff()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()