import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


VALID_RGBS = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def draw_bronze_pelican_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow under the square stone plinth
    hspan(img, 29, 3, 28, c("asphalt", 0))
    hspan(img, 30, 3, 29, c("ink", 0))
    hspan(img, 31, 5, 27, c("ink", 0))
    hspan(img, 31, 7, 25, c("asphalt", 0))

    # 3/4 top-down square ochre-stone plinth (top plane y=20..24, front face y=25..30)
    st_out = c("stone", 0)
    st_sh2 = c("stone", 1)
    cr0 = c("cream", 0)
    cr1 = c("cream", 1)
    cr2 = c("cream", 2)
    cr3 = c("cream", 3)
    cr4 = c("cream", 4)
    cr5 = c("cream", 5)

    # Top plane back edge (y=20)
    hspan(img, 20, 7, 24, st_out)

    # Top plane interior (y=21..23)
    put_px(img, 6, 21, st_out)
    hspan(img, 7, 14, 99 if False else 14, cr4)
    for x in range(7, 15):
        put_px(img, x, 21, cr4)
    for x in range(15, 21):
        put_px(img, x, 21, cr3)
    for x in range(21, 25):
        put_px(img, x, 21, cr2)
    put_px(img, 25, 21, st_out)

    put_px(img, 5, 22, st_out)
    hspan(img, 22, 6, 10, cr4)
    hspan(img, 22, 11, 20, cr1)  # Cast shadow from pelican body/feet
    hspan(img, 22, 12, 18, cr0)
    hspan(img, 22, 21, 24, cr3)
    put_px(img, 25, 22, cr2)
    put_px(img, 26, 22, st_out)

    put_px(img, 5, 23, st_out)
    hspan(img, 23, 6, 10, cr5)
    hspan(img, 23, 11, 13, cr4)
    hspan(img, 23, 14, 20, cr1)  # Cast shadow from front foot & pouch overhang
    put_px(img, 21, 23, cr2)
    hspan(img, 23, 22, 25, cr3)
    put_px(img, 26, 23, st_out)

    # Front-top bevel highlight ridge (y=24)
    put_px(img, 5, 24, st_out)
    hspan(img, 24, 6, 14, cr5)
    hspan(img, 24, 15, 21, cr4)
    hspan(img, 24, 22, 25, cr3)
    put_px(img, 26, 24, st_out)

    # Plinth upper front molding (y=25)
    put_px(img, 5, 25, st_out)
    hspan(img, 25, 6, 14, cr2)
    hspan(img, 25, 15, 21, cr1)
    hspan(img, 25, 22, 25, cr0)
    put_px(img, 26, 25, st_out)

    # Plinth main front face with recessed carved stone panel (y=26..27)
    for y in (26, 27):
        put_px(img, 5, y, st_out)
        put_px(img, 6, y, cr3)
        put_px(img, 7, y, cr3)
        put_px(img, 8, y, cr2)
        put_px(img, 23, y, cr1)
        put_px(img, 24, y, cr1)
        put_px(img, 25, y, st_sh2)
        put_px(img, 26, y, st_out)

    # Recessed panel detail
    hspan(img, 26, 9, 22, cr0)
    put_px(img, 9, 27, cr0)
    hspan(img, 27, 10, 16, cr2)
    hspan(img, 27, 17, 21, cr1)
    put_px(img, 22, 27, cr3)

    # Stepped wider plinth base lip (y=28..30)
    draw.line([(4, 28), (27, 28)], fill=st_out)
    hspan(img, 28, 5, 13, cr4)
    hspan(img, 28, 14, 20, cr3)
    hspan(img, 28, 21, 26, cr1)

    put_px(img, 4, 29, st_out)
    hspan(img, 29, 5, 12, cr2)
    hspan(img, 29, 13, 19, cr1)
    hspan(img, 29, 20, 26, st_sh2)
    put_px(img, 27, 29, st_out)

    hspan(img, 30, 4, 27, st_out)

    # Standing bronze pelican statue in side/3/4 profile with long hooked bill,
    # deep hanging throat pouch, and folded green-patina weathered bronze wing
    legend = {
        "O": c("cha", 0),       # Darkest bronze outline
        "o": c("yellow", 0),    # Deep bronze inner crease
        "d": c("cha", 2),       # Dark warm bronze shadow
        "m": c("yellow", 1),    # Bronze shadow
        "b": c("yellow", 2),    # Mid antique bronze
        "c": c("cha", 5),       # Warm copper-bronze pouch tone
        "B": c("yellow", 3),    # Bright lit bronze
        "H": c("yellow", 4),    # Sunlit golden bronze highlight
        "S": c("yellow", 5),    # Specular metallic gleam
        "E": c("ink", 0),       # Eye socket/pupil
        "P": c("midori", 1),    # Dark verdigris patina groove
        "p": c("midori", 2),    # Shaded green patina
        "g": c("midori", 3),    # Mid green patina
        "G": c("midori", 4),    # Lit green patina feather edge
        "V": c("midori", 5),    # Bright patina highlight
    }

    pelican_rows = [
        "................................",  # 00
        "...........OOOO.................",  # 01: head crown outline
        ".........OOOHHBO................",  # 02: backward crest & lit head
        "........OOHSHBBBO...............",  # 03: crest tip & crown gleam
        ".........OOBBBEBOOOOOOOOOOO.....",  # 04: eye & long upper bill top edge
        "..........OOHBbboHHHHHHHBBBO....",  # 05: bright golden upper bill
        "..........OOHBbboobbbbbbbBHBO...",  # 06: bill seam & hooked nail start
        ".........OOHBBbooccccccbbbBOOO..",  # 07: curved neck, pouch top, hooked tip
        "........OOHBBbboocccBBBccccmOO..",  # 08: full hanging throat pouch & beak hook
        ".......OOHHBBbboOocccBBcccbmO...",  # 09: S-neck & rounded sagging pouch
        "......OOHHHBBbbO.OocccccbmmO....",  # 10: 3/4 lit back ridge, throat notch, pouch
        ".....OOHHBGBBbbO..OOmmmmmOO.....",  # 11: wing shoulder & lower pouch curve
        "....OOHBBVGBBBbbO...OOOOOO......",  # 12: patina wing top & pouch bottom rim
        "....OOBBVGgBBHBbBO..............",  # 13: folded patina wing & plump breast
        "...OOBbVGgpGBBBbbO..............",  # 14: layered wing feathers & bronze chest
        "..OOBbbgpPggbBBbmO..............",  # 15: pointed tail tip & wing tiers
        "..OOBbbOOppgbbmmmO..............",  # 16: tail underside & bronze belly
        "...OOOO..OObbmmmmO..............",  # 17: tail outline & rounded underbelly
        "..........OObmObmO..............",  # 18: upper legs emerging from body
        "...........ObO.ObO..............",  # 19: two standing bronze legs
        "...........ObO.OBO..............",  # 20: legs crossing onto plinth top plane
        "...........OBbOOBO..............",  # 21: rear webbed foot on plinth top
        "...........OOOOOHBbO............",  # 22: front webbed foot staggered forward
        "...............OOOOO............",  # 23: front webbed foot outline
    ]

    for y, row in enumerate(pelican_rows):
        if len(row) != 32:
            raise RuntimeError(f"Row {y} width mismatch: {len(row)}")
        for x, ch in enumerate(row):
            if ch != ".":
                put_px(img, x, y, legend[ch])

    return img


def draw_temple_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft grounded contact shadow beneath the low stand feet
    hspan(img, 26, 3, 9, c("ink", 0))
    hspan(img, 27, 4, 10, c("asphalt", 0))
    hspan(img, 29, 8, 28, c("asphalt", 0))
    hspan(img, 30, 8, 14, c("ink", 0))
    hspan(img, 30, 23, 29, c("ink", 0))
    hspan(img, 31, 9, 13, c("ink", 0))
    hspan(img, 31, 24, 28, c("ink", 0))

    dw0 = c("darkwood", 0)
    wd1 = c("wood", 1)
    wd2 = c("wood", 2)
    wd3 = c("wood", 3)
    wd4 = c("wood", 4)
    wd5 = c("wood", 5)

    # 2. Rear-left cradle leg & diagonal side stretcher (behind barrel)
    hspan(img, 18, 5, 7, dw0)
    put_px(img, 4, 19, dw0)
    hspan(img, 19, 5, 7, wd5)
    put_px(img, 8, 19, dw0)
    for y in range(20, 26):
        put_px(img, 4, y, dw0)
        put_px(img, 5, y, wd4)
        put_px(img, 6, y, wd3)
        put_px(img, 7, y, wd1)
        put_px(img, 8, y, dw0)
    hspan(img, 26, 4, 8, dw0)

    # Side rail connecting rear-left leg to front-left cradle post
    for i in range(5):
        rx = 6 + i
        ry = 23 + (i // 2)
        put_px(img, rx, ry, dw0)
        put_px(img, rx, ry + 1, wd4)
        put_px(img, rx, ry + 2, wd2)
        put_px(img, rx, ry + 3, dw0)

    # 3. Red lacquered barrel drum body (3/4 top-down cylinder with barrel swell)
    # Axis runs from back-left (10.5, 11.0) to front-right (19.0, 17.4)
    cx0, cy0 = 10.5, 11.0
    cx1, cy1 = 19.0, 17.4
    dx_axis = cx1 - cx0
    dy_axis = cy1 - cy0
    axis_len_sq = dx_axis * dx_axis + dy_axis * dy_axis

    barrel_mask = set()
    steps = 60
    for s in range(steps + 1):
        t = (s / steps) * 0.96
        cx = cx0 + dx_axis * t
        cy = cy0 + dy_axis * t
        swell = 1.45 * math.sin(math.pi * (s / steps))
        rx = 6.2 + (8.1 - 6.2) * t + swell
        ry = 6.5 + (7.8 - 6.5) * t + swell
        for y in range(32):
            for x in range(32):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    barrel_mask.add((x, y))

    # Forward-facing circular/oval drumhead mask centered at (19.0, 17.4)
    fx_c, fy_c = 19.0, 17.4
    frx, fry = 8.1, 7.8
    front_mask = set()
    for y in range(32):
        for x in range(32):
            nx = (x - fx_c) / frx
            ny = (y - fy_c) / fry
            if nx * nx + ny * ny <= 1.0:
                front_mask.add((x, y))

    # Render red lacquered barrel body with curved staves, lacquer shine, and rear gold band
    for x, y in barrel_mask:
        if (x, y) in front_mask:
            continue
        is_edge = any(
            (x + ox, y + oy) not in barrel_mask and (x + ox, y + oy) not in front_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )

        t_proj = ((x - cx0) * dx_axis + (y - cy0) * dy_axis) / axis_len_sq
        t_clamped = max(0.0, min(1.0, t_proj))
        scx = cx0 + dx_axis * t_clamped
        scy = cy0 + dy_axis * t_clamped
        swell = 1.45 * math.sin(math.pi * t_clamped)
        srx = 6.2 + (8.1 - 6.2) * t_clamped + swell
        sry = 6.5 + (7.8 - 6.5) * t_clamped + swell

        rel_x = (x - scx) / srx
        rel_y = (y - scy) / sry
        light = -0.68 * rel_y - 0.42 * rel_x

        # Rear decorative gold hoop near the back cap
        is_rear_gold = 0.05 <= t_proj <= 0.16

        if is_edge:
            if is_rear_gold and light > -0.2:
                put_px(img, x, y, c("yellow", 0))
            else:
                put_px(img, x, y, c("maple", 0))
            continue

        if is_rear_gold:
            if light > 0.45:
                col = c("yellow", 4)
            elif light > 0.10:
                col = c("yellow", 3)
            elif light > -0.25:
                col = c("yellow", 2)
            else:
                col = c("yellow", 1)
            put_px(img, x, y, col)
            continue

        # Cylindrical coordinate across barrel staves for subtle stave seams
        perp = ((x - scx) * (-0.56) + (y - scy) * 0.83) / ((srx + sry) * 0.5)
        is_stave_groove = (
            abs(perp + 0.42) < 0.07
            or abs(perp + 0.02) < 0.07
            or abs(perp - 0.38) < 0.07
        ) and (0.18 < t_proj < 0.90)

        if light > 0.58 and 0.22 < t_proj < 0.82 and not is_stave_groove:
            idx = 5  # Glossy lacquer specular streak
        elif light > 0.36:
            idx = 4
        elif light > 0.06:
            idx = 3
        elif light > -0.28:
            idx = 2
        elif light > -0.56:
            idx = 1
        else:
            idx = 0

        if is_stave_groove and idx > 1:
            idx -= 1

        if idx == 0:
            put_px(img, x, y, c("maple", 1))
        else:
            put_px(img, x, y, c("red", idx))

    # 4. Front wooden low cradle stand (hugging the bottom of the barrel & front head)
    # Left front cradle post & foot (x=9..13, y=21..30)
    hspan(img, 21, 9, 11, dw0)
    put_px(img, 8, 22, dw0)
    hspan(img, 22, 9, 11, wd5)  # 3/4 lit top notch of left cradle arm
    put_px(img, 12, 22, dw0)
    for y in range(23, 30):
        put_px(img, 9, y, dw0)
        put_px(img, 10, y, wd4 if y < 26 else wd3)
        put_px(img, 11, y, wd3 if y < 27 else wd2)
        put_px(img, 12, y, wd1)
        put_px(img, 13, y, dw0)
    hspan(img, 30, 9, 13, dw0)

    # Right front cradle post & foot (x=24..28, y=21..30)
    hspan(img, 21, 26, 28, dw0)
    put_px(img, 25, 22, dw0)
    hspan(img, 22, 26, 27, wd4)  # 3/4 lit top cap of right cradle arm
    put_px(img, 28, 22, dw0)
    for y in range(23, 30):
        put_px(img, 24, y, dw0)
        put_px(img, 25, y, wd3 if y < 26 else wd2)
        put_px(img, 26, y, wd2)
        put_px(img, 27, y, wd1)
        put_px(img, 28, y, dw0)
    hspan(img, 30, 24, 28, dw0)

    # Arched low horizontal crossbeam connecting left & right front feet (x=13..24, y=25..28)
    hspan(img, 25, 13, 24, dw0)
    hspan(img, 26, 13, 18, wd4)
    hspan(img, 26, 19, 24, wd3)
    hspan(img, 27, 13, 18, wd2)
    hspan(img, 27, 19, 24, wd1)
    hspan(img, 28, 13, 24, dw0)

    # 5. Forward-facing pale hide drumhead with thick gold rim & tack studs
    for x, y in front_mask:
        is_edge = any(
            (x + ox, y + oy) not in front_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        nx = (x - fx_c) / frx
        ny = (y - fy_c) / fry
        dist = math.sqrt(nx * nx + ny * ny)
        rim_light = -0.55 * nx - 0.65 * ny

        if is_edge:
            if rim_light > -0.1:
                put_px(img, x, y, c("yellow", 0))
            else:
                put_px(img, x, y, c("cha", 0))
            continue

        # Thick metallic gold rim around the hide head
        if dist >= 0.69:
            if rim_light > 0.55:
                col = c("yellow", 5)
            elif rim_light > 0.22:
                col = c("yellow", 4)
            elif rim_light > -0.15:
                col = c("yellow", 3)
            elif rim_light > -0.45:
                col = c("yellow", 2)
            else:
                col = c("yellow", 1)
            put_px(img, x, y, col)
        else:
            # Pale stretched hide face toward the viewer
            if dist >= 0.57 and (nx + ny < -0.25):
                # Subtle inner bevel shadow cast by the thick gold rim
                put_px(img, x, y, c("cream", 2))
            else:
                hide_r = dist / 0.69
                is_center_ring = 0.34 <= hide_r <= 0.46
                if rim_light > 0.32 and not is_center_ring:
                    col = c("white", 6)
                elif rim_light > 0.10:
                    col = c("cream", 5) if is_center_ring else c("cream", 6)
                elif rim_light > -0.18:
                    col = c("cream", 4) if is_center_ring else c("cream", 5)
                elif rim_light > -0.42:
                    col = c("cream", 3) if is_center_ring else c("cream", 4)
                else:
                    col = c("cream", 3)
                put_px(img, x, y, col)

    # 8 dark metal drum tacks evenly spaced around the thick gold rim
    for k in range(8):
        ang = k * (math.pi / 4.0)
        tx = int(round(fx_c + frx * 0.77 * math.cos(ang)))
        ty = int(round(fy_c + fry * 0.77 * math.sin(ang)))
        put_px(img, tx, ty, c("cha", 0))

    # 6. Pair of wooden drumsticks (bachi) crossed in a 3/4 foreshortened 'X' on top
    stick_legend = {
        "w": c("cedar", 0),   # Dark wood outline
        "c": c("cedar", 3),   # Shaded tan wood
        "L": c("cedar", 5),   # Warm light wood shaft
        "H": c("cedar", 6),   # Sunlit pale wood highlight
        "s": c("maple", 0),   # Contact shadow cast onto red lacquer barrel
    }

    sticks_rows = [
        ".www......www.",  # y=3
        "wHHHLw..wHHHLw",  # y=4
        "wcLLHHwwLLccw.",  # y=5
        "..wwcHHLcww...",  # y=6 (top stick crossing cleanly over bottom stick)
        ".wHHLwccHHHLw.",  # y=7
        "wHLccw..wcHHLw",  # y=8
        ".wwws....swww.",  # y=9
    ]

    ox_s, oy_s = 5, 3
    for ry, row in enumerate(sticks_rows):
        if len(row) != 14:
            raise RuntimeError(f"Stick row {ry} width mismatch: {len(row)}")
        for rx, ch in enumerate(row):
            if ch == ".":
                continue
            px, py = ox_s + rx, oy_s + ry
            if ch == "s":
                if (px, py) in barrel_mask and (px, py) not in front_mask:
                    put_px(img, px, py, stick_legend["s"])
            else:
                put_px(img, px, py, stick_legend[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-bronze-pelican-statue": (draw_bronze_pelican_statue(), (32, 32)),
        "fa-temple-rice-paddle-drum": (draw_temple_drum(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()