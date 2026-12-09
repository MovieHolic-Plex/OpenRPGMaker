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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(col) for col in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(col.lstrip("#")[0:2], 16), int(col.lstrip("#")[2:4], 16), int(col.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for col in cols
}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hline(px, x1, x2, y, col):
    for x in range(x1, x2 + 1):
        put(px, x, y, col)


def vline(px, x, y1, y2, col):
    for y in range(y1, y2 + 1):
        put(px, x, y, col)


def draw_contact_shadow(px, cx, cy, rx, ry):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.80:
                put(px, x, y, C["asphalt"][0])
            elif d <= 1.0:
                put(px, x, y, C["pavement"][0])


def draw_acid_carboy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    straw = C["straw"]
    moss = C["moss"]
    cedar = C["cedar"]
    orange = C["orange"]
    yellow = C["yellow"]
    midori = C["midori"]

    # 1. Contact shadow
    draw_contact_shadow(px, 15.8, 28.4, 10.2, 2.2)

    # 2. Woven wicker side handles (ears)
    # Left handle (x=3..5, y=14..19)
    put(px, 4, 14, straw[0])
    put(px, 5, 14, straw[0])
    put(px, 3, 15, straw[0])
    put(px, 4, 15, straw[4])
    put(px, 5, 15, straw[3])
    put(px, 3, 16, straw[0])
    put(px, 4, 16, straw[4])
    put(px, 5, 16, straw[0])
    put(px, 3, 17, straw[0])
    put(px, 4, 17, straw[3])
    put(px, 5, 17, straw[0])
    put(px, 3, 18, straw[0])
    put(px, 4, 18, straw[2])
    put(px, 5, 18, straw[1])
    put(px, 4, 19, straw[0])
    put(px, 5, 19, straw[0])

    # Right handle (x=26..28, y=14..19)
    put(px, 26, 14, straw[0])
    put(px, 27, 14, straw[0])
    put(px, 26, 15, straw[2])
    put(px, 27, 15, straw[3])
    put(px, 28, 15, straw[0])
    put(px, 26, 16, straw[0])
    put(px, 27, 16, straw[2])
    put(px, 28, 16, straw[0])
    put(px, 26, 17, straw[0])
    put(px, 27, 17, straw[1])
    put(px, 28, 17, straw[0])
    put(px, 26, 18, straw[1])
    put(px, 27, 18, straw[1])
    put(px, 28, 18, straw[0])
    put(px, 26, 19, straw[0])
    put(px, 27, 19, straw[0])

    # 3. Main thick wicker jacket body (y=13..29)
    def in_basket(x, y):
        if 13 <= y <= 25:
            return abs(x - 15.5) <= 10.5
        if 25 < y <= 29:
            return ((x - 15.5) / 10.5) ** 2 + ((y - 25.0) / 4.2) ** 2 <= 1.0
        return False

    for y in range(13, 30):
        for x in range(5, 27):
            if not in_basket(x, y):
                continue
            is_edge = (
                not in_basket(x - 1, y)
                or not in_basket(x + 1, y)
                or (y >= 25 and not in_basket(x, y + 1))
            )
            if is_edge:
                put(px, x, y, straw[0])
                continue

            if x <= 7:
                base = 2
            elif x <= 11:
                base = 4
            elif x <= 15:
                base = 3
            elif x <= 19:
                base = 2
            else:
                base = 1

            # Thick braided bottom foot band
            if y >= 26:
                if (x + y) % 3 == 0:
                    idx = max(1, base - 1)
                else:
                    idx = min(5, base + (1 if y == 26 and x <= 15 else 0))
                put(px, x, y, straw[idx])
            else:
                # Woven basket reed texture
                if y % 2 == 0:
                    block = ((x + (y // 2) * 2) // 2) % 2
                    idx = min(5, base + 1) if block == 0 else max(1, base - 1)
                else:
                    warp = (x + (y // 2) * 2) % 4 == 3
                    idx = max(1, base - 1) if warp else base
                put(px, x, y, straw[idx])

    # 4. Braided wicker top collar (3/4 ellipse rim framing the glass shoulders)
    def in_collar(x, y):
        return ((x - 15.5) / 10.6) ** 2 + ((y - 12.6) / 3.9) ** 2 <= 1.0

    for y in range(8, 18):
        for x in range(5, 27):
            if not in_collar(x, y):
                continue
            is_outer = (
                not in_collar(x - 1, y)
                or not in_collar(x + 1, y)
                or not in_collar(x, y - 1)
                or not in_collar(x, y + 1)
            )
            if is_outer:
                # Cast overhang shadow below front collar onto wicker body
                put(px, x, y, straw[0])
                continue

            if x <= 12:
                cbase = 4
            elif x <= 17:
                cbase = 3
            elif x <= 21:
                cbase = 2
            else:
                cbase = 1

            twist = (x + y) % 3 == 0
            idx = max(1, cbase - 1) if twist else min(5, cbase + (1 if y <= 14 and x <= 14 else 0))
            put(px, x, y, straw[idx])

    # 5. Olive glass carboy shoulders (3/4 upper dome rising out of wicker collar)
    def in_glass_dome(x, y):
        if y < 6 or y > 15:
            return False
        if y <= 12:
            return ((x - 15.5) / 8.2) ** 2 + ((y - 12.2) / 6.2) ** 2 <= 1.0
        return ((x - 15.5) / 8.2) ** 2 + ((y - 12.2) / 2.7) ** 2 <= 1.0

    for y in range(6, 16):
        for x in range(7, 25):
            if not in_glass_dome(x, y):
                continue
            is_edge = (
                not in_glass_dome(x - 1, y)
                or not in_glass_dome(x + 1, y)
                or not in_glass_dome(x, y - 1)
                or not in_glass_dome(x, y + 1)
            )
            if is_edge:
                put(px, x, y, moss[0])
                continue

            # Glossy 3/4 dome shading
            if x >= 21 or (x >= 19 and y >= 12):
                put(px, x, y, moss[1])
            elif x >= 17 or y >= 13:
                put(px, x, y, moss[2])
            elif 9 <= x <= 14 and 8 <= y <= 12:
                put(px, x, y, moss[4])
            elif x <= 16:
                put(px, x, y, moss[3])
            else:
                put(px, x, y, moss[2])

    # Specular shoulder highlights on olive glass dome
    for gx, gy in [(10, 9), (10, 10), (11, 8), (11, 9), (12, 8)]:
        put(px, gx, gy, moss[5])
    put(px, 11, 9, midori[7])

    # 6. Short olive glass neck and cork stopper
    # Neck base collar (y=7..8, x=13..18)
    hline(px, 13, 18, 8, moss[0])
    put(px, 13, 7, moss[0])
    put(px, 14, 7, moss[4])
    put(px, 15, 7, moss[3])
    put(px, 16, 7, moss[2])
    put(px, 17, 7, moss[1])
    put(px, 18, 7, moss[0])

    # Flared glass neck lip (y=5..6, x=12..19)
    put(px, 12, 5, moss[0])
    put(px, 19, 5, moss[0])
    put(px, 12, 6, moss[0])
    put(px, 13, 6, moss[5])
    put(px, 14, 6, moss[4])
    put(px, 15, 6, moss[3])
    put(px, 16, 6, moss[2])
    put(px, 17, 6, moss[1])
    put(px, 18, 6, moss[1])
    put(px, 19, 6, moss[0])

    # Short cork rising from neck (y=2..5, x=13..18)
    hline(px, 14, 17, 2, cedar[0])
    put(px, 13, 3, cedar[0])
    put(px, 14, 3, cedar[6])
    put(px, 15, 3, cedar[6])
    put(px, 16, 3, cedar[5])
    put(px, 17, 3, cedar[4])
    put(px, 18, 3, cedar[0])

    put(px, 13, 4, cedar[0])
    put(px, 14, 4, cedar[5])
    put(px, 15, 4, cedar[4])
    put(px, 16, 4, cedar[3])
    put(px, 17, 4, cedar[2])
    put(px, 18, 4, cedar[0])

    put(px, 13, 5, moss[4])
    put(px, 14, 5, cedar[4])
    put(px, 15, 5, cedar[3])
    put(px, 16, 5, cedar[2])
    put(px, 17, 5, cedar[1])
    put(px, 18, 5, moss[2])

    # 7. Open diamond cutout in front of wicker jacket showing amber liquid level
    for y in range(15, 28):
        for x in range(9, 23):
            d = abs(x - 15.5) + abs(y - 21.0)
            if d == 6.5 and y > 21:
                put(px, x, y, straw[0])
            elif d == 5.5:
                if y <= 21:
                    put(px, x, y, straw[0])
                else:
                    # Lit upward-facing inner thickness of wicker cutout
                    put(px, x, y, straw[4] if x > 15.5 else straw[2])
            elif d <= 4.5:
                if y <= 19:
                    # Olive glass headspace above the liquid
                    put(px, x, y, moss[1] if x <= 16 else moss[0])
                elif y == 20:
                    # Back rim of 3/4 amber liquid surface
                    if x <= 12:
                        put(px, x, y, moss[2])
                    elif x <= 18:
                        put(px, x, y, orange[4])
                    else:
                        put(px, x, y, orange[2])
                elif y == 21:
                    # Bright front meniscus level across diamond center
                    if x == 11:
                        put(px, x, y, orange[3])
                    elif x == 12:
                        put(px, x, y, orange[5])
                    elif x in (13, 14):
                        put(px, x, y, yellow[5] if x == 13 else yellow[4])
                    elif x in (15, 16):
                        put(px, x, y, orange[5])
                    elif x in (17, 18):
                        put(px, x, y, orange[4])
                    elif x == 19:
                        put(px, x, y, orange[3])
                    else:
                        put(px, x, y, orange[2])
                else:
                    # Glowing amber acid body below the meniscus
                    if x <= 13:
                        put(px, x, y, orange[3])
                    elif x <= 16 and y <= 23:
                        put(px, x, y, orange[4])
                    elif x <= 17:
                        put(px, x, y, orange[3] if y <= 23 else orange[2])
                    else:
                        put(px, x, y, orange[1])

    # Crisp glass glint inside upper-left and lower-left of diamond window
    put(px, 14, 18, moss[4])
    put(px, 13, 19, moss[5])
    put(px, 13, 22, yellow[4])

    return img


def draw_pellet_roller():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    blue = C["blue"]
    cream = C["cream"]
    steel = C["steel"]
    pink = C["pink"]
    rooftile = C["rooftile"]

    # 1. Contact shadow under iron base and projecting front tray
    draw_contact_shadow(px, 15.8, 28.5, 10.4, 2.1)
    hline(px, 4, 27, 24, C["pavement"][0])
    hline(px, 5, 26, 25, C["asphalt"][0])

    # 2. Right side steel hand-wheel / drive hub (x=27..29, y=8..14)
    put(px, 28, 8, steel[0])
    put(px, 29, 8, steel[0])
    put(px, 28, 9, steel[4])
    put(px, 29, 9, steel[0])
    put(px, 27, 10, steel[4])
    put(px, 28, 10, steel[5])
    put(px, 29, 10, steel[1])
    put(px, 27, 11, steel[2])
    put(px, 28, 11, steel[6])
    put(px, 29, 11, steel[1])
    put(px, 27, 12, steel[0])
    put(px, 28, 12, steel[3])
    put(px, 29, 12, steel[0])
    put(px, 28, 13, steel[2])
    put(px, 29, 13, steel[0])
    put(px, 28, 14, steel[0])

    # 3. Blue cast-iron frame (x=4..27, y=3..24)
    # Outer dark outline box for upper housing
    hline(px, 5, 26, 3, blue[0])
    vline(px, 4, 4, 23, blue[0])
    vline(px, 27, 4, 23, blue[0])

    # Rear top crossbar plane (y=4..5)
    for x in range(5, 27):
        put(px, x, 4, blue[4] if x <= 17 else blue[3])
    hline(px, 5, 7, 5, blue[5])
    hline(px, 8, 23, 5, blue[0])  # Inner back wall edge above rollers
    hline(px, 24, 26, 5, blue[3])

    # Left & right iron side cheeks (3/4 top planes y=5..16)
    for y in range(6, 17):
        # Left cheek
        put(px, 5, y, blue[5] if y <= 11 else blue[4])
        put(px, 6, y, blue[4] if y <= 13 else blue[3])
        put(px, 7, y, blue[0])
        # Right cheek
        put(px, 24, y, blue[0])
        put(px, 25, y, blue[3] if y <= 12 else blue[2])
        put(px, 26, y, blue[2] if y <= 12 else blue[1])

    # Corner iron rivets on top frame
    put(px, 5, 7, steel[5])
    put(px, 6, 7, steel[2])
    put(px, 5, 14, steel[5])
    put(px, 6, 14, steel[2])
    put(px, 25, 7, steel[4])
    put(px, 25, 14, steel[4])

    # Pre-fill roller cradle recess
    for y in range(6, 18):
        hline(px, 8, 23, y, blue[0])

    # 4. Two grooved ivory rollers sitting side by side (left x=8..15, right x=16..23)
    def draw_ivory_roller(x0, is_left):
        land_shades = [cream[1], cream[5], cream[6], cream[5], cream[4], cream[3], cream[2], cream[0]]
        groove_shades = [cream[0], cream[2], cream[3], cream[2], cream[1], cream[1], cream[0], cream[0]]

        for y in range(6, 17):
            for dx in range(8):
                x = x0 + dx
                # Rounded back corners at y=6
                if y == 6:
                    if dx in (0, 7):
                        put(px, x, y, cream[0])
                    else:
                        idx = max(1, min(5, 6 - dx))
                        put(px, x, y, cream[idx])
                    continue

                # Rounded front bevel at y=16
                if y == 16:
                    if dx in (0, 7):
                        put(px, x, y, cream[0])
                    elif dx in (1, 2, 3):
                        put(px, x, y, cream[4] if dx in (2, 3) else cream[3])
                    else:
                        put(px, x, y, cream[3] if dx == 4 else cream[2] if dx == 5 else cream[1])
                    continue

                # Circumferential 3D curved pill grooves (dipping +1px at center dx=2..5)
                in_center = 2 <= dx <= 5
                is_groove = (
                    (not in_center and y in (7, 10, 13))
                    or (in_center and y in (8, 11, 14))
                )
                is_post_groove = (
                    (not in_center and y in (8, 11, 14))
                    or (in_center and y in (9, 12, 15))
                )

                if is_groove:
                    if dx in (0, 7):
                        put(px, x, y, blue[0])
                    else:
                        put(px, x, y, groove_shades[dx])
                else:
                    col = land_shades[dx]
                    # Center nip contrast between left and right rollers
                    if is_left and dx == 7:
                        col = cream[0]
                    elif not is_left and dx == 0:
                        col = cream[1]
                    elif is_post_groove and dx in (2, 3):
                        col = cream[6]
                    elif is_post_groove and dx == 4:
                        col = cream[5]
                    put(px, x, y, col)

    draw_ivory_roller(8, True)
    draw_ivory_roller(16, False)

    # 5. Front blue iron bearing bridge & frame legs (y=17..24)
    for x in range(5, 27):
        put(px, x, 17, blue[4] if x <= 15 else blue[3])
        put(px, x, 18, blue[3] if x <= 14 else blue[2])
        put(px, x, 19, blue[2] if x <= 14 else blue[1])
        put(px, x, 20, blue[1] if x <= 15 else blue[0])

    # Exposed steel roller axle pins in front bearing housing
    for ax in (11, 19):
        put(px, ax, 18, steel[5])
        put(px, ax + 1, 18, steel[3])
        put(px, ax, 19, steel[2])
        put(px, ax + 1, 19, steel[0])

    # Central pellet discharge chute opening under roller nip
    for y in range(19, 21):
        hline(px, 14, 17, y, blue[0])

    # Left & right cast-iron legs flanking the tray
    for y in range(21, 24):
        put(px, 4, y, blue[0])
        put(px, 5, y, blue[3] if y == 21 else blue[2])
        put(px, 6, y, blue[0])
        put(px, 25, y, blue[0])
        put(px, 26, y, blue[1])
        put(px, 27, y, blue[0])
    hline(px, 4, 6, 24, blue[0])
    hline(px, 25, 27, 24, blue[0])

    # 6. Projecting front tray (x=6..25, y=20..29)
    for y in range(20, 26):
        put(px, 6, y, blue[0])
        put(px, 7, y, blue[4] if y <= 23 else blue[5])
        put(px, 24, y, blue[3] if y <= 23 else blue[2])
        put(px, 25, y, blue[0])

    # Recessed tray interior catch-pan floor (x=8..23, y=21..25)
    hline(px, 8, 23, 21, blue[0])
    for y in range(22, 26):
        for x in range(8, 24):
            put(px, x, y, blue[2] if (9 <= x <= 17 and y >= 23) else blue[1])

    # Thick front lip and front face of projecting tray (y=26..29)
    put(px, 6, 26, blue[0])
    for x in range(7, 25):
        put(px, x, 26, blue[5] if x <= 15 else blue[4] if x <= 21 else blue[3])
    put(px, 25, 26, blue[0])

    for y in (27, 28):
        put(px, 6, y, blue[0])
        for x in range(7, 25):
            if y == 27:
                put(px, x, y, blue[3] if x <= 15 else blue[2])
            else:
                put(px, x, y, blue[2] if x <= 13 else blue[1])
        put(px, 25, y, blue[0])
    hline(px, 7, 24, 29, blue[0])

    # 7. Short row of 4 glossy plum-colored pellets inside projecting front tray
    for px0 in (8, 12, 16, 20):
        put(px, px0, 22, pink[3])
        put(px, px0 + 1, 22, pink[2])
        put(px, px0 + 2, 22, pink[0])

        put(px, px0, 23, pink[2])
        put(px, px0 + 1, 23, pink[1])
        put(px, px0 + 2, 23, rooftile[1])

        put(px, px0, 24, pink[0])
        put(px, px0 + 1, 24, rooftile[1])
        put(px, px0 + 2, 24, pink[0])

        # Tray bed contact shadow under each pellet
        put(px, px0 + 1, 25, blue[0])
        put(px, px0 + 2, 25, blue[0])

    return img


def draw_herb_forcing_bell():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    aka = C["aka"]
    soil = C["soil"]
    glass = C["glass"]
    midori = C["midori"]
    coolwhite = C["coolwhite"]

    # 1. Contact shadow under terracotta saucer
    draw_contact_shadow(px, 15.8, 28.5, 12.0, 2.3)

    # 2. Thick terracotta saucer (x=3..28, y=18..29)
    def in_top_saucer(x, y):
        return ((x - 15.5) / 12.5) ** 2 + ((y - 21.8) / 3.6) ** 2 <= 1.0

    def in_saucer(x, y):
        if in_top_saucer(x, y):
            return True
        if ((x - 15.5) / 11.5) ** 2 + ((y - 25.4) / 3.6) ** 2 <= 1.0:
            return True
        if 21.8 <= y <= 25.4:
            rx = 12.5 - 1.0 * (y - 21.8) / 3.6
            return abs(x - 15.5) <= rx
        return False

    for y in range(18, 30):
        for x in range(3, 29):
            if not in_saucer(x, y):
                continue
            is_edge = (
                not in_saucer(x - 1, y)
                or not in_saucer(x + 1, y)
                or not in_saucer(x, y - 1)
                or not in_saucer(x, y + 1)
            )
            if is_edge:
                put(px, x, y, aka[0])
                continue

            if in_top_saucer(x, y):
                # Top rolled terracotta rim
                if x <= 12 and y >= 23:
                    put(px, x, y, aka[7] if 7 <= x <= 11 else aka[6])
                elif x <= 16:
                    put(px, x, y, aka[6])
                elif x <= 21:
                    put(px, x, y, aka[5])
                else:
                    put(px, x, y, aka[4] if x <= 24 else aka[3])
            else:
                # Thick vertical front terracotta wall across the front
                if x <= 6:
                    idx = 4
                elif x <= 13:
                    idx = 5 if y <= 27 else 4
                elif x <= 19:
                    idx = 4 if y <= 27 else 3
                elif x <= 23:
                    idx = 3 if y <= 27 else 2
                else:
                    idx = 2 if y <= 27 else 1
                put(px, x, y, aka[idx])

    # Inner saucer potting soil bed
    for y in range(19, 25):
        for x in range(5, 27):
            d_soil = ((x - 15.5) / 10.3) ** 2 + ((y - 22.0) / 2.5) ** 2
            if d_soil <= 1.0:
                if y <= 20:
                    put(px, x, y, aka[2] if d_soil > 0.72 else soil[1])
                else:
                    if (x * 3 + y * 5) % 7 == 0 and x <= 16:
                        put(px, x, y, soil[3])
                    elif x <= 15:
                        put(px, x, y, soil[2])
                    else:
                        put(px, x, y, soil[1] if x <= 21 else soil[0])

    # 3. Knobbed glass bell body & top knob (x=6..25, y=2..24)
    def in_bell_main(x, y):
        if y < 6 or y > 24:
            return False
        if y <= 14:
            return ((x - 15.5) / 9.5) ** 2 + ((y - 14.0) / 8.2) ** 2 <= 1.0
        if y <= 22:
            return abs(x - 15.5) <= 9.5
        return ((x - 15.5) / 9.5) ** 2 + ((y - 22.0) / 2.3) ** 2 <= 1.0

    for y in range(6, 25):
        for x in range(6, 26):
            if not in_bell_main(x, y):
                continue
            is_edge = (
                not in_bell_main(x - 1, y)
                or not in_bell_main(x + 1, y)
                or not in_bell_main(x, y - 1)
                or not in_bell_main(x, y + 1)
            )
            if is_edge:
                put(px, x, y, glass[0])
                continue

            # Deep glass interior tones + glass-tinted inner soil bed
            d_inner_soil = ((x - 15.5) / 8.5) ** 2 + ((y - 22.0) / 1.9) ** 2
            if y >= 20 and d_inner_soil <= 1.0:
                if y == 20:
                    put(px, x, y, glass[2] if x <= 15 else glass[1])
                else:
                    put(px, x, y, soil[1] if (x <= 15 and (x + y) % 3 == 0) else soil[0])
            elif y <= 12 and x <= 16:
                put(px, x, y, glass[2])
            else:
                put(px, x, y, glass[1])

    # Pinched round glass finial knob at apex (y=2..6, x=13..18)
    hline(px, 14, 17, 2, glass[0])
    put(px, 13, 3, glass[0])
    put(px, 14, 3, coolwhite[5])
    put(px, 15, 3, glass[6])
    put(px, 16, 3, glass[4])
    put(px, 17, 3, glass[2])
    put(px, 18, 3, glass[0])

    put(px, 13, 4, glass[0])
    put(px, 14, 4, glass[5])
    put(px, 15, 4, glass[4])
    put(px, 16, 4, glass[3])
    put(px, 17, 4, glass[1])
    put(px, 18, 4, glass[0])

    # Neck constriction at y=5
    put(px, 14, 5, glass[0])
    put(px, 15, 5, glass[4])
    put(px, 16, 5, glass[2])
    put(px, 17, 5, glass[0])

    put(px, 13, 6, glass[0])
    put(px, 14, 6, glass[4])
    put(px, 15, 6, glass[3])
    put(px, 16, 6, glass[2])
    put(px, 17, 6, glass[1])
    put(px, 18, 6, glass[0])

    # 4. One fat silver-leaved sprout inside the bell (x=11..21, y=11..21)
    # Plump stem base rising from soil
    put(px, 15, 21, midori[4])
    put(px, 16, 21, midori[3])
    put(px, 17, 21, midori[0])
    put(px, 15, 20, midori[6])
    put(px, 16, 20, midori[5])
    put(px, 17, 20, midori[2])
    put(px, 14, 19, midori[5])
    put(px, 15, 19, midori[6])
    put(px, 16, 19, midori[5])
    put(px, 17, 19, midori[2])

    # Fat left silver leaf (x=11..15, y=13..18)
    left_leaf = [
        (12, 13, coolwhite[4]), (13, 13, coolwhite[3]),
        (11, 14, coolwhite[4]), (12, 14, coolwhite[5]), (13, 14, coolwhite[4]),
        (11, 15, coolwhite[5]), (12, 15, coolwhite[4]), (13, 15, coolwhite[2]),
        (11, 16, midori[5]), (12, 16, coolwhite[3]), (13, 16, coolwhite[4]), (14, 16, midori[6]),
        (11, 17, midori[1]), (12, 17, midori[5]), (13, 17, midori[6]), (14, 17, coolwhite[3]),
        (12, 18, midori[0]), (13, 18, midori[3]), (14, 18, midori[5]), (15, 18, midori[6]),
    ]
    for lx, ly, lcol in left_leaf:
        put(px, lx, ly, lcol)

    # Fat right silver leaf (x=17..21, y=14..18)
    right_leaf = [
        (19, 14, coolwhite[3]), (20, 14, coolwhite[4]),
        (18, 15, midori[6]), (19, 15, coolwhite[4]), (20, 15, coolwhite[3]), (21, 15, coolwhite[2]),
        (18, 16, coolwhite[3]), (19, 16, midori[6]), (20, 16, coolwhite[3]), (21, 16, midori[4]),
        (17, 17, midori[6]), (18, 17, coolwhite[2]), (19, 17, midori[5]), (20, 17, midori[4]), (21, 17, midori[1]),
        (17, 18, midori[4]), (18, 18, midori[3]), (19, 18, midori[2]), (20, 18, midori[0]),
    ]
    for rx, ry, rcol in right_leaf:
        put(px, rx, ry, rcol)

    # Fat central plump crown bud (x=14..18, y=11..17)
    center_bud = [
        (15, 11, coolwhite[4]), (16, 11, coolwhite[3]),
        (14, 12, coolwhite[4]), (15, 12, coolwhite[5]), (16, 12, coolwhite[4]), (17, 12, coolwhite[2]),
        (14, 13, midori[6]), (15, 13, coolwhite[5]), (16, 13, coolwhite[3]), (17, 13, midori[5]),
        (14, 14, midori[2]), (15, 14, coolwhite[4]), (16, 14, coolwhite[3]), (17, 14, midori[4]), (18, 14, midori[1]),
        (14, 15, midori[1]), (15, 15, midori[7]), (16, 15, midori[6]), (17, 15, midori[2]),
        (15, 16, midori[6]), (16, 16, midori[5]), (17, 16, midori[2]),
        (15, 17, midori[5]), (16, 17, midori[4]),
    ]
    for bx, by, bcol in center_bud:
        put(px, bx, by, bcol)

    # 5. Pale highlight sweeping down one shoulder of the glass bell (left shoulder & wall)
    shoulder_highlight = [
        (11, 7, glass[5]), (12, 7, glass[6]),
        (9, 8, glass[4]), (10, 8, glass[6]), (11, 8, coolwhite[5]),
        (8, 9, glass[4]), (9, 9, coolwhite[5]), (10, 9, glass[6]),
        (8, 10, glass[6]), (9, 10, coolwhite[5]), (10, 10, glass[4]),
        (7, 11, glass[4]), (8, 11, coolwhite[5]), (9, 11, glass[6]),
        (7, 12, glass[5]), (8, 12, coolwhite[5]), (9, 12, glass[5]),
        (7, 13, glass[5]), (8, 13, coolwhite[5]), (9, 13, glass[4]),
    ]
    for hx, hy, hcol in shoulder_highlight:
        put(px, hx, hy, hcol)

    for y in range(14, 19):
        put(px, 7, y, glass[4])
        put(px, 8, y, coolwhite[5] if y <= 16 else glass[6])
        put(px, 9, y, glass[3])
    for y in range(19, 22):
        put(px, 7, y, glass[4])
        put(px, 8, y, glass[5])

    # Subtle secondary glass rim reflection on right wall
    put(px, 22, 9, glass[4])
    put(px, 23, 10, glass[4])
    put(px, 23, 11, glass[4])
    for y in range(12, 21):
        put(px, 23, y, glass[3])

    # Blown-glass bottom lip ring resting inside the saucer
    for x in range(7, 25):
        for y in range(21, 25):
            if in_bell_main(x, y) and not in_bell_main(x, y + 1):
                # Outer contact edge stays glass[0], inner rim catches bright glass lip reflection
                put(px, x, y, glass[0])
                if x <= 14:
                    put(px, x, y - 1, glass[6])
                elif x <= 19:
                    put(px, x, y - 1, glass[5])
                else:
                    put(px, x, y - 1, glass[3])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-acid-carboy": draw_acid_carboy(),
        "fa-pellet-roller": draw_pellet_roller(),
        "fa-herb-forcing-bell": draw_herb_forcing_bell(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()