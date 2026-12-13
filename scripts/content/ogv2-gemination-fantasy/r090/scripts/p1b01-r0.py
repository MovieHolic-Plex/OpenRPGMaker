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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((int(x), int(y)), hex_to_rgba(hex_color))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_contact_shadow(img, cx, cy, rx, ry):
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.68:
                put_px(img, x, y, PALETTE["ink"][0])
            elif d <= 1.0:
                put_px(img, x, y, PALETTE["pavement"][0])


def make_copper_dipping_wheel():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper = PALETTE["orange"]
    wood = PALETTE["wood"]
    steel = PALETTE["steel"]
    cream = PALETTE["cream"]
    blue = PALETTE["blue"]
    navy = PALETTE["navy"]

    # 1. Soft opaque contact shadow under oval copper tub
    draw_contact_shadow(img, 22.5, 28.0, 17.2, 2.8)

    # 2. Back rising side of the broad cream cloth loop (behind tub back rim & roller)
    for y in range(7, 14):
        for x in range(13, 25):
            if x == 13 or x == 24:
                put_px(img, x, y, cream[0])
            elif x in (17, 21):
                put_px(img, x, y, cream[1])
            else:
                put_px(img, x, y, cream[2] if y < 10 else cream[1])

    # 3. Oval copper tub body (3/4 top-down flared copper vat)
    cx = 22.5
    tub_mask = set()
    for step in range(25):
        t = step / 24.0
        cy_s = 16.5 + 7.4 * t
        rx_s = 18.2 - 2.6 * t
        ry_s = 5.2 - 0.3 * t
        for y in range(10, 31):
            for x in range(3, 43):
                if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    tub_mask.add((x, y))

    def front_rim_y(x_val):
        val = 1.0 - ((x_val - cx) / 18.2) ** 2
        if val <= 0.0:
            return 16.5
        return 16.5 + 5.2 * math.sqrt(val)

    for (x, y) in tub_mask:
        is_border = any(
            (nx, ny) not in tub_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, copper[0])
        else:
            nx = (x - cx) / 17.5
            fy = front_rim_y(x)
            dy_wall = y - fy
            if -0.82 <= nx < -0.50:
                col = copper[5] if (y < 24 and (x + y) % 3 != 0) else copper[4]
            elif -1.0 <= nx < -0.82:
                col = copper[3]
            elif -0.50 <= nx < -0.08:
                col = copper[4] if (x + y) % 4 != 0 else copper[3]
            elif -0.08 <= nx < 0.35:
                col = copper[3] if dy_wall < 5.0 else copper[2]
            elif 0.35 <= nx < 0.70:
                col = copper[2]
            else:
                col = copper[1]

            # Raised riveted horizontal copper band across front wall
            if 3.0 <= dy_wall < 4.2:
                if nx < -0.15:
                    col = copper[5] if nx < -0.45 else copper[4]
                elif nx < 0.45:
                    col = copper[3]
                else:
                    col = copper[2]
            elif 4.2 <= dy_wall < 5.1:
                col = copper[1] if nx < 0.55 else copper[0]

            put_px(img, x, y, col)

    # Copper rivets along the front hoop
    for rx_pos in (8, 13, 18, 35, 38):
        ry_pos = int(round(front_rim_y(rx_pos) + 3.4))
        if (rx_pos, ry_pos) in tub_mask:
            put_px(img, rx_pos, ry_pos, copper[5] if rx_pos < 22 else copper[3])
            if (rx_pos, ry_pos + 1) in tub_mask:
                put_px(img, rx_pos, ry_pos + 1, copper[0])

    # 4. Rolled oval copper top rim and indigo dye bath
    rim_mask = set()
    bath_mask = set()
    for y in range(10, 24):
        for x in range(3, 43):
            d_out = ((x - cx) / 18.2) ** 2 + ((y - 16.5) / 5.2) ** 2
            d_in = ((x - cx) / 15.2) ** 2 + ((y - 16.9) / 3.5) ** 2
            if d_out <= 1.0:
                rim_mask.add((x, y))
            if d_in <= 1.0:
                bath_mask.add((x, y))

    for (x, y) in rim_mask:
        if (x, y) in bath_mask:
            continue
        out_edge = any(
            (nx, ny) not in rim_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        in_edge = any(
            (nx, ny) in bath_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if out_edge:
            put_px(img, x, y, copper[0])
        elif in_edge and y >= 17:
            put_px(img, x, y, copper[1] if x < 24 else copper[0])
        else:
            nx = (x - cx) / 18.0
            if nx < -0.25 and y <= 20:
                put_px(img, x, y, copper[5] if y in (12, 13, 19, 20) else copper[4])
            elif nx < 0.30:
                put_px(img, x, y, copper[4] if y >= 19 else copper[3])
            elif nx < 0.72:
                put_px(img, x, y, copper[3] if y >= 19 else copper[2])
            else:
                put_px(img, x, y, copper[2] if y >= 18 else copper[1])

    # Inner copper back-wall lip and deep indigo dye pool
    for (x, y) in bath_mask:
        top_inner = (x, y - 1) not in bath_mask
        if top_inner:
            put_px(img, x, y, copper[0])
        elif (x, y - 2) not in bath_mask and y <= 15:
            put_px(img, x, y, navy[0] if x >= 22 else blue[0])
        else:
            nx = (x - cx) / 15.0
            if y <= 15:
                col = blue[0] if nx > 0.2 else blue[1]
            elif nx < -0.15:
                col = blue[2]
            elif nx < 0.45:
                col = blue[1] if y == 16 else blue[2]
            else:
                col = blue[1]
            put_px(img, x, y, col)

    # Liquid surface sheen ripples in the dye bath
    for x in range(9, 13):
        put_px(img, x, 17, blue[3])
    put_px(img, 10, 17, blue[4])
    for x in range(34, 37):
        put_px(img, x, 17, blue[3])

    # 5. Raised wooden upright posts & iron rim brackets
    # Left upright post (x=7..10, y=2..16)
    for y in range(3, 16):
        put_px(img, 7, y, wood[0])
        put_px(img, 8, y, wood[5] if y < 12 else wood[4])
        put_px(img, 9, y, wood[3] if y < 12 else wood[2])
        put_px(img, 10, y, wood[0])
    put_px(img, 8, 2, wood[0])
    put_px(img, 9, 2, wood[0])
    # Left steel clamp at copper rim
    draw.rectangle([7, 14, 10, 16], outline=hex_to_rgba(steel[0]), fill=hex_to_rgba(steel[3]))
    put_px(img, 8, 15, steel[5])

    # Right upright post (x=35..38, y=2..16)
    for y in range(3, 16):
        put_px(img, 35, y, wood[0])
        put_px(img, 36, y, wood[4] if y < 12 else wood[3])
        put_px(img, 37, y, wood[2] if y < 12 else wood[1])
        put_px(img, 38, y, wood[0])
    put_px(img, 36, 2, wood[0])
    put_px(img, 37, 2, wood[0])
    # Right steel clamp at copper rim
    draw.rectangle([35, 14, 38, 16], outline=hex_to_rgba(steel[0]), fill=hex_to_rgba(steel[2]))
    put_px(img, 36, 15, steel[4])

    # 6. Raised cylindrical wooden roller (x=10..35, y=3..9)
    for x in range(10, 36):
        if x in (10, 35):
            for y in range(3, 10):
                put_px(img, x, y, wood[0])
            continue
        put_px(img, x, 3, wood[0])
        put_px(img, x, 4, wood[6] if x % 5 != 0 else wood[5])
        put_px(img, x, 5, wood[5] if x < 31 else wood[4])
        put_px(img, x, 6, wood[3] if x % 4 == 0 else wood[4])
        put_px(img, x, 7, wood[3] if x < 30 else wood[2])
        put_px(img, x, 8, wood[1])
        put_px(img, x, 9, wood[0])

    # Left steel axle pin
    put_px(img, 6, 5, steel[0])
    put_px(img, 6, 6, steel[4])
    put_px(img, 6, 7, steel[0])

    # 7. Spoked wooden dipping wheel on right axle (x=39..45, y=1..11)
    put_px(img, 39, 6, steel[3])
    wheel_outer = set()
    wheel_inner = set()
    wcx, wcy = 42.2, 6.0
    for y in range(1, 12):
        for x in range(39, 46):
            do = ((x - wcx) / 3.1) ** 2 + ((y - wcy) / 5.1) ** 2
            di = ((x - wcx) / 1.7) ** 2 + ((y - wcy) / 3.1) ** 2
            if do <= 1.0:
                wheel_outer.add((x, y))
            if di <= 1.0:
                wheel_inner.add((x, y))

    # Wheel spokes inside inner opening
    for (x, y) in wheel_inner:
        if x == 42 or y == 6:
            put_px(img, x, y, wood[3] if y <= 6 else wood[1])

    # Wheel wooden rim
    for (x, y) in wheel_outer:
        if (x, y) in wheel_inner:
            continue
        out_b = any(
            (nx, ny) not in wheel_outer
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if out_b:
            put_px(img, x, y, wood[0])
        else:
            if y <= 4 and x <= 43:
                put_px(img, x, y, wood[5])
            elif y <= 7:
                put_px(img, x, y, wood[4] if x <= 42 else wood[3])
            else:
                put_px(img, x, y, wood[2])

    # Steel wheel axle hub
    put_px(img, 42, 5, steel[0])
    put_px(img, 41, 6, steel[0])
    put_px(img, 42, 6, steel[5])
    put_px(img, 43, 6, steel[2])
    put_px(img, 42, 7, steel[0])

    # 8. Broad loop of cream cloth running over the wooden roller into the dye bath (x=13..24)
    for y in range(2, 18):
        for x in range(13, 25):
            if y == 2:
                if 14 <= x <= 23:
                    put_px(img, x, y, cream[0])
                continue
            if x in (13, 24):
                if y <= 15:
                    put_px(img, x, y, cream[0])
                elif y == 16:
                    put_px(img, x, y, blue[0])
                continue

            fold_valley = x in (17, 21)
            fold_crest = x in (15, 19)

            if y in (3, 4):
                # Sunlit top plane arching over the roller
                col = cream[4] if fold_valley else (cream[6] if fold_crest or y == 3 else cream[5])
            elif y in (5, 6):
                col = cream[3] if fold_valley else (cream[5] if x < 21 else cream[4])
            elif y <= 14:
                # Descending broad cream sheet into the tub
                if fold_valley:
                    col = cream[2] if y > 9 else cream[3]
                elif fold_crest:
                    col = cream[5] if y < 11 else cream[4]
                elif x >= 22:
                    col = cream[3]
                else:
                    col = cream[4]
            elif y == 15:
                # Capillary dye wicking boundary right above bath
                col = blue[5] if (x + y) % 2 == 0 else cream[3]
            elif y == 16:
                col = blue[4] if fold_valley else blue[5]
            else:
                col = blue[1] if fold_valley else blue[2]
            put_px(img, x, y, col)

    # Liquid entry ripple around plunging cloth
    for x in range(13, 22):
        if x % 2 == 1:
            put_px(img, x, 18, blue[4])
        else:
            put_px(img, x, 18, blue[2])

    # 9. Cloth emerging dyed blue across the near copper rim (x=21..33, y=17..29)
    for x in range(21, 34):
        rim_crest_y = int(round(front_rim_y(x)))
        lobe_extra = 1 if x in (23, 24, 25, 28, 29, 30) else 0
        bot_y = 27 + lobe_extra

        for y in range(17, bot_y + 1):
            if x in (21, 33):
                if y >= 18:
                    put_px(img, x, y, blue[0])
                continue
            if y == bot_y:
                put_px(img, x, y, blue[0])
                continue

            fold_v = x in (26, 31)
            fold_c = x in (23, 24, 28, 29)

            if y <= 18:
                # Rising wet out of the indigo dye bath
                col = blue[1] if fold_v else blue[2]
            elif y < rim_crest_y - 1:
                col = blue[2] if fold_v else blue[3]
            elif rim_crest_y - 1 <= y <= rim_crest_y + 1:
                # Folding across the rounded near copper rim (catches top-left wet highlight)
                if fold_v:
                    col = blue[3]
                elif fold_c and y == rim_crest_y:
                    col = blue[5]
                else:
                    col = blue[4]
            else:
                # Draping down over the front wall of the copper tub
                depth = y - (rim_crest_y + 1)
                if fold_v or x == 32:
                    col = blue[1] if depth >= 2 else blue[2]
                elif fold_c:
                    col = blue[3] if depth <= 3 else blue[2]
                else:
                    col = blue[2] if depth <= 3 else blue[1]
            put_px(img, x, y, col)

        # Cast shadow on copper tub wall right beside & under hanging blue cloth
        if (34, rim_crest_y + 2) in tub_mask:
            for sy in range(rim_crest_y + 1, 28):
                if (34, sy) in tub_mask:
                    put_px(img, 34, sy, copper[0])
        if (x, bot_y + 1) in tub_mask:
            put_px(img, x, bot_y + 1, copper[0])

    return img


def make_peppermint_salve_slab():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    green = PALETTE["green"]
    teal = PALETTE["teal"]
    cwhite = PALETTE["coolwhite"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    cmap = {
        ".": None,
        "s": ink[0],
        "z": pave[0],
        "O": green[0],
        "T": teal[0],
        "W": cwhite[5],
        "M": teal[5],
        "P": green[5],
        "m": teal[4],
        "c": teal[3],
        "d": teal[2],
        "k": teal[1],
        "G": green[4],
        "g": green[3],
        "v": green[2],
        "u": green[1],
    }

    rows = [
        "................",
        "......OOO.......",
        ".....OWMMOO.....",
        "....OWMMPmMO....",
        "..OOOMMPmdTOOO..",
        ".OWMMMPmmcmPMPO.",
        ".OMMPPMkkkMPPMO.",
        ".OMPMWkdcmkMPmO.",
        ".OGGWMkdmMkGMmO.",
        ".OggMMkcMWkgmmO.",
        ".OggMmvukuvgmcO.",
        ".OvvmmvvmmvvccO.",
        ".OuumcuuccuuccO.",
        "..OOOOOOOOOOOO..",
        "..zssssssssssz..",
        "................",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                put_px(img, x, y, col)

    return img


def draw_hibiscus_bloom(img, cx, cy, petals_spec, fold_lip_fn=None, yellow_center=False, shadow_targets=None):
    maple = PALETTE["maple"]
    red = PALETTE["red"]
    yellow = PALETTE["yellow"]

    all_bloom_pixels = set()

    for angle_deg, length, half_w, squash_y in petals_spec:
        rad = math.radians(angle_deg)
        ux = math.cos(rad)
        uy = math.sin(rad) * squash_y
        norm = math.hypot(ux, uy)
        ux /= norm
        uy /= norm

        petal_mask = set()
        for py in range(max(0, int(cy - length - 3)), min(img.height, int(cy + length + 4))):
            for px in range(max(0, int(cx - length - 3)), min(img.width, int(cx + length + 4))):
                vx = px - cx
                vy = py - cy
                along = vx * ux + vy * uy
                perp = abs(-vx * uy + vy * ux)
                if along < 0.2:
                    continue
                ruffle = 1.0 + 0.05 * math.cos(perp * 1.7)
                t = along / (length * ruffle)
                if 0.03 <= t <= 1.0:
                    w_here = half_w * math.sin(math.pi * (t ** 1.30))
                    if perp <= w_here:
                        petal_mask.add((px, py))

        all_bloom_pixels.update(petal_mask)

        for (px, py) in petal_mask:
            is_edge = any(
                (nx, ny) not in petal_mask
                for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1))
            )
            if is_edge:
                put_px(img, px, py, maple[0])
                continue

            vx = px - cx
            vy = py - cy
            along = vx * ux + vy * uy
            perp = abs(-vx * uy + vy * ux)
            t = max(0.0, min(1.0, along / length))

            # Top-left directional light
            light = -(vx * 0.65 + vy * 0.76) / max(1.0, length)

            if fold_lip_fn is not None and uy > 0.35:
                lip_y = fold_lip_fn(px)
                if lip_y - 1.4 <= py <= lip_y + 0.4:
                    # Convex fold crest bending right over the front basket lip
                    col = red[5] if (px <= cx and perp < 1.2) else red[4]
                    put_px(img, px, py, col)
                    continue
                elif py > lip_y + 0.4:
                    # Draped petal flap hanging vertically down the front of the basket
                    drop = py - lip_y
                    if perp < 0.6 and drop < 3.2:
                        col = maple[2]
                    elif drop < 2.2:
                        col = red[3] if px < cx else red[2]
                    elif drop < 4.2:
                        col = red[2] if px < cx else maple[2]
                    else:
                        col = maple[1]
                    put_px(img, px, py, col)
                    continue

            if t < 0.30:
                col = maple[1]
            elif perp < 0.55 and t < 0.62:
                col = red[1] if light < 0.0 else red[2]
            else:
                score = light + (t - 0.4) * 0.35
                if score > 0.48:
                    col = red[5] if t > 0.78 else red[4]
                elif score > 0.14:
                    col = red[4] if t > 0.62 else red[3]
                elif score > -0.22:
                    col = red[3] if light >= -0.05 else red[2]
                else:
                    col = maple[2] if score > -0.52 else red[1]
            put_px(img, px, py, col)

    # Cast shadow onto woven straw front right below folded petals
    if shadow_targets is not None and fold_lip_fn is not None:
        for (px, py) in all_bloom_pixels:
            if py >= fold_lip_fn(px) + 0.5:
                below = (px, py + 1)
                if below not in all_bloom_pixels and below in shadow_targets:
                    put_px(img, px, py + 1, PALETTE["straw"][0])

    # Deep velvet crimson cupped throat uniting the 5 petals
    for py in range(int(cy - 3), int(cy + 4)):
        for px in range(int(cx - 3), int(cx + 4)):
            d = math.hypot(px - cx, (py - cy) * 1.15)
            if d <= 1.4:
                put_px(img, px, py, maple[0])
            elif d <= 2.4 and (px, py) in all_bloom_pixels:
                put_px(img, px, py, maple[1])

    if yellow_center:
        # Prominent golden-yellow hibiscus stamen center on the front folded bloom
        icx, icy = int(round(cx)), int(round(cy))
        put_px(img, icx - 1, icy - 1, yellow[5])
        put_px(img, icx, icy - 1, yellow[5])
        put_px(img, icx - 1, icy, yellow[4])
        put_px(img, icx, icy, yellow[4])
        put_px(img, icx + 1, icy - 1, yellow[4])
        put_px(img, icx + 1, icy, yellow[3])
        put_px(img, icx, icy + 1, yellow[3])
        put_px(img, icx + 1, icy + 1, yellow[2])
        put_px(img, icx - 2, icy - 1, yellow[4])
    else:
        # Subtle crimson-coral hibiscus pistil tip inside deep crimson throat
        icx, icy = int(round(cx)), int(round(cy))
        put_px(img, icx, icy, red[3])
        put_px(img, icx - 1, icy - 1, red[5])
        put_px(img, icx, icy - 1, red[4])


def make_hibiscus_dye_basket():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    straw = PALETTE["straw"]
    foliage = PALETTE["foliage"]

    # 1. Soft opaque contact shadow under the low straw basket
    draw_contact_shadow(img, 15.5, 28.0, 11.4, 2.5)

    # 2. Low woven straw basket body (cx=15.5, wide rim at y=15.8, tapered base at y=25.2)
    cx = 15.5
    basket_mask = set()
    for step in range(22):
        t = step / 21.0
        cy_s = 15.8 + 9.4 * t
        rx_s = 13.5 - 3.6 * t
        ry_s = 5.2 - 1.7 * t
        for y in range(9, 30):
            for x in range(1, 31):
                if ((x - cx) / rx_s) ** 2 + ((y - cy_s) / ry_s) ** 2 <= 1.0:
                    basket_mask.add((x, y))

    for (x, y) in basket_mask:
        is_border = any(
            (nx, ny) not in basket_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_border:
            put_px(img, x, y, straw[0])
        elif y <= 17:
            # Dark interior hollow before blooms are placed
            put_px(img, x, y, straw[0])
        else:
            nx = (x - cx) / 13.0
            # Woven horizontal & vertical straw plait texture
            rib = (y % 2 == 0)
            plait = ((x + (y // 2) * 2) % 4 == 0)
            if nx < -0.32:
                base_idx = 4 if rib else 3
                if plait:
                    base_idx = 5
            elif nx < 0.25:
                base_idx = 3 if rib else 2
                if plait:
                    base_idx = 4
            else:
                base_idx = 2 if rib else 1
                if plait:
                    base_idx = 3
            if y >= 27:
                base_idx = max(1, base_idx - 1)
            put_px(img, x, y, straw[base_idx])

    # Back rim of straw basket (visible behind upper petals)
    for y in range(10, 17):
        for x in range(2, 30):
            d_out = ((x - cx) / 13.5) ** 2 + ((y - 15.8) / 5.2) ** 2
            d_in = ((x - cx) / 11.5) ** 2 + ((y - 16.0) / 3.6) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                out_e = any(
                    ((nx - cx) / 13.5) ** 2 + ((ny - 15.8) / 5.2) ** 2 > 1.0
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                in_e = any(
                    ((nx - cx) / 11.5) ** 2 + ((ny - 16.0) / 3.6) ** 2 <= 1.0
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                )
                if out_e or in_e:
                    put_px(img, x, y, straw[0])
                else:
                    put_px(img, x, y, straw[4] if x < 16 else straw[2])

    # 3. Tucked dark-green hibiscus calyx leaves at basket corners
    leaf_clusters = [
        # Left pocket leaf
        [(3, 14, 0), (4, 13, 0), (5, 13, 0), (3, 15, 0), (4, 14, 4), (5, 14, 3), (6, 14, 2),
         (4, 15, 3), (5, 15, 2), (6, 15, 1), (4, 16, 0), (5, 16, 1)],
        # Top center tucked leaf between the two upper blooms
        [(15, 4, 0), (16, 4, 0), (14, 5, 0), (15, 5, 4), (16, 5, 3), (17, 5, 0),
         (15, 6, 3), (16, 6, 2), (15, 7, 2), (16, 7, 1)],
        # Right pocket leaf
        [(26, 13, 0), (27, 13, 0), (28, 14, 0), (25, 14, 2), (26, 14, 3), (27, 14, 2),
         (25, 15, 1), (26, 15, 2), (27, 15, 1), (28, 15, 0), (26, 16, 1), (27, 16, 0)],
    ]
    for cluster in leaf_clusters:
        for lx, ly, s_idx in cluster:
            put_px(img, lx, ly, foliage[s_idx])

    # 4. Bloom 1 (Upper-Left broad crimson hibiscus) & Bloom 2 (Upper-Right broad crimson hibiscus)
    bloom1_petals = [
        (-146, 6.7, 3.4, 0.85),
        (-74, 6.8, 3.5, 0.85),
        (-4, 6.5, 3.3, 0.85),
        (134, 6.6, 3.4, 0.85),
        (64, 6.5, 3.4, 0.85),
    ]
    draw_hibiscus_bloom(img, 9.6, 10.8, bloom1_petals, yellow_center=False)

    bloom2_petals = [
        (-32, 6.6, 3.4, 0.85),
        (-104, 6.8, 3.5, 0.85),
        (-174, 6.4, 3.3, 0.85),
        (42, 6.7, 3.4, 0.85),
        (114, 6.5, 3.4, 0.85),
    ]
    draw_hibiscus_bloom(img, 21.5, 10.8, bloom2_petals, yellow_center=False)

    # 5. Braided front straw lip wrapping in front of the upper blooms' bases
    def front_lip_center_y(x_val):
        val = 1.0 - ((x_val - cx) / 12.6) ** 2
        if val <= 0.0:
            return 16.0
        return 15.9 + 4.4 * math.sqrt(val)

    front_rim_pixels = set()
    for y in range(16, 23):
        for x in range(2, 30):
            d_out = ((x - cx) / 13.5) ** 2 + ((y - 15.8) / 5.2) ** 2
            d_in = ((x - cx) / 11.4) ** 2 + ((y - 15.7) / 3.4) ** 2
            if d_out <= 1.0 and d_in > 1.0 and y >= 16:
                front_rim_pixels.add((x, y))

    for (x, y) in front_rim_pixels:
        upper_in = (x, y - 1) not in front_rim_pixels and y <= 20
        lower_out = (x, y + 1) not in front_rim_pixels
        side_out = (x - 1, y) not in front_rim_pixels or (x + 1, y) not in front_rim_pixels
        if upper_in or lower_out or (side_out and (x <= 3 or x >= 28)):
            put_px(img, x, y, straw[0])
        else:
            twist = (x + y) % 3
            if x < 14:
                col = straw[5] if twist == 0 else (straw[4] if twist == 1 else straw[3])
            elif x < 21:
                col = straw[4] if twist == 0 else (straw[3] if twist == 1 else straw[2])
            else:
                col = straw[3] if twist == 0 else (straw[2] if twist == 1 else straw[1])
            put_px(img, x, y, col)

    # 6. Bloom 3: Yellow-centered broad crimson hibiscus folded over the front lip
    bloom3_petals = [
        (-132, 6.6, 3.4, 0.84),
        (-48, 6.6, 3.4, 0.84),
        (148, 7.2, 3.5, 0.92),
        (32, 7.2, 3.5, 0.92),
        (90, 8.6, 3.9, 1.00),
    ]
    draw_hibiscus_bloom(
        img,
        15.5,
        17.2,
        bloom3_petals,
        fold_lip_fn=front_lip_center_y,
        yellow_center=True,
        shadow_targets=basket_mask,
    )

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-copper-dipping-wheel", (48, 32), make_copper_dipping_wheel()),
        ("fa-peppermint-salve-slab", (16, 16), make_peppermint_salve_slab()),
        ("fa-hibiscus-dye-basket", (32, 32), make_hibiscus_dye_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()