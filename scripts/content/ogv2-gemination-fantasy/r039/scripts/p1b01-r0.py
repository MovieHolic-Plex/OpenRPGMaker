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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def is_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_sandstone_ram_rest():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sand = PAL["cedar"]
    pad = PAL["red"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["ink"][0]

    # 1. Soft two-tone opaque contact shadow beneath oval foot
    for y in range(23, 31):
        for x in range(4, 28):
            d_out = ((x - 16.0) / 10.6) ** 2 + ((y - 27.3) / 3.0) ** 2
            d_in = ((x - 15.8) / 9.2) ** 2 + ((y - 27.1) / 2.3) ** 2
            if d_in <= 1.0:
                put_px(img, x, y, sh_inner)
            elif d_out <= 1.0:
                put_px(img, x, y, sh_outer)

    # 2. Oval 3/4 sandstone foot (top plane + 3px extruded front wall)
    foot_mask = [[False] * w for _ in range(h)]
    top_foot_mask = [[False] * w for _ in range(h)]
    for y in range(20, 30):
        for x in range(6, 26):
            d_top = ((x - 15.5) / 9.3) ** 2 + ((y - 23.4) / 2.8) ** 2
            d_bot = ((x - 15.5) / 9.3) ** 2 + ((y - 26.0) / 2.8) ** 2
            in_mid = (6.3 <= x <= 24.7) and (23.4 <= y <= 26.0)
            if d_top <= 1.0 or d_bot <= 1.0 or in_mid:
                foot_mask[y][x] = True
            if ((x - 15.5) / 8.3) ** 2 + ((y - 23.3) / 1.95) ** 2 <= 1.0:
                top_foot_mask[y][x] = True

    for y in range(20, 30):
        for x in range(6, 26):
            if not foot_mask[y][x]:
                continue
            if is_boundary(foot_mask, x, y, w, h):
                put_px(img, x, y, sand[0])
            elif top_foot_mask[y][x]:
                if x <= 12 and y <= 23:
                    c = sand[6] if (y == 22 and 9 <= x <= 12) else sand[5]
                elif x <= 17 and y <= 23:
                    c = sand[5]
                elif 18 <= x <= 22 and 23 <= y <= 25:
                    c = sand[2]
                elif x >= 18:
                    c = sand[3]
                else:
                    c = sand[4]
                put_px(img, x, y, c)
            else:
                # Front vertical thickness of oval foot
                is_rim_bevel = (y - 1 >= 0) and top_foot_mask[y - 1][x]
                if is_rim_bevel:
                    c = sand[5] if x <= 11 else (sand[4] if x <= 17 else sand[3])
                else:
                    if x <= 10:
                        c = sand[4]
                    elif x <= 15:
                        c = sand[3]
                    elif x <= 20:
                        c = sand[2]
                    else:
                        c = sand[1]
                put_px(img, x, y, c)

    # Subtle weathered stone clefts on oval foot front
    put_px(img, 12, 27, sand[4])
    put_px(img, 13, 27, sand[2])
    put_px(img, 19, 26, sand[1])

    # 3. Thick central sandstone stem with carved mid-collar
    for y in range(15, 24):
        put_px(img, 11, y, sand[0])
        put_px(img, 20, y, sand[0])
        col_shades = [sand[4], sand[5], sand[5], sand[4], sand[4], sand[3], sand[2], sand[1]]
        for idx, x in enumerate(range(12, 20)):
            c = col_shades[idx]
            if y == 15:
                c = sand[2] if x <= 15 else sand[1]
            elif y == 16:
                c = sand[3] if x <= 14 else (sand[2] if x <= 17 else sand[1])
            elif y == 21:
                c = sand[3] if x <= 14 else (sand[2] if x <= 16 else sand[1])
            put_px(img, x, y, c)

    # Curved stem-to-foot base seam
    for x in range(12, 20):
        put_px(img, x, 24, sand[0])
    put_px(img, 14, 23, sand[5])
    put_px(img, 17, 22, sand[2])

    # Carved sandstone collar ring at y=19..20 (flares 1px wider to x=10..21)
    for y in (19, 20):
        put_px(img, 10, y, sand[0])
        put_px(img, 21, y, sand[0])
    collar_top = [sand[4], sand[6], sand[6], sand[5], sand[5], sand[4], sand[3], sand[3], sand[2], sand[2]]
    collar_bot = [sand[3], sand[4], sand[4], sand[3], sand[3], sand[2], sand[2], sand[2], sand[1], sand[1]]
    for idx, x in enumerate(range(11, 21)):
        put_px(img, x, 19, collar_top[idx])
        put_px(img, x, 20, collar_bot[idx])

    # 4. Crescent-shaped sandstone headrest with ram-horn volute curls
    # Column spans (y_top, y_bot) symmetric around cx = 15.5
    col_bounds = {
        0: (7, 10),   # x=2, 29
        1: (6, 11),   # x=3, 28
        2: (5, 12),   # x=4, 27
        3: (4, 12),   # x=5, 26
        4: (3, 11),   # x=6, 25
        5: (3, 11),   # x=7, 24
        6: (4, 12),   # x=8, 23
        7: (5, 13),   # x=9, 22
        8: (6, 14),   # x=10, 21
        9: (6, 15),   # x=11, 20
        10: (7, 15),  # x=12, 19
        11: (7, 16),  # x=13, 18
        12: (8, 16),  # x=14, 17
        13: (8, 16),  # x=15, 16
    }
    cres_mask = [[False] * w for _ in range(h)]
    for i, (yt, yb) in col_bounds.items():
        xl = 2 + i
        xr = 29 - i
        for y in range(yt, yb + 1):
            cres_mask[y][xl] = True
            cres_mask[y][xr] = True

    for y in range(3, 18):
        for x in range(2, 30):
            if not cres_mask[y][x]:
                continue
            if is_boundary(cres_mask, x, y, w, h):
                put_px(img, x, y, sand[0])
                continue
            # Top plane of sandstone horns vs curved front belly
            i = x - 2 if x <= 15 else 29 - x
            yt, yb = col_bounds[i]
            rel_y = y - yt
            if rel_y <= 2:
                # Top surface of sandstone crescent arms
                if x <= 10:
                    c = sand[6] if rel_y == 1 else sand[5]
                elif x <= 20:
                    c = sand[5]
                else:
                    c = sand[5] if (rel_y == 1 and x <= 25) else sand[4]
            else:
                # Front carved sandstone cradle face
                if x <= 7:
                    c = sand[5] if rel_y <= 4 else sand[4]
                elif x <= 13:
                    c = sand[5] if rel_y <= 5 else sand[4]
                elif x <= 17:
                    c = sand[4] if rel_y <= 5 else sand[3]
                elif x <= 22:
                    c = sand[3] if rel_y <= 5 else sand[2]
                else:
                    c = sand[2] if rel_y <= 4 else sand[1]
            put_px(img, x, y, c)

    # Carved ram-horn volute spiral accents on outer curls
    put_px(img, 4, 9, sand[2])
    put_px(img, 5, 9, sand[2])
    put_px(img, 4, 10, sand[1])
    put_px(img, 5, 10, sand[5])

    put_px(img, 26, 9, sand[1])
    put_px(img, 27, 9, sand[1])
    put_px(img, 27, 10, sand[0])
    put_px(img, 26, 10, sand[3])

    # 5. Rust-red bolster pad tucked snugly into the upper curve (x=8..23)
    pad_bounds = {
        8: (5, 8),
        9: (5, 9),
        10: (6, 10),
        11: (6, 11),
        12: (7, 11),
        13: (7, 12),
        14: (8, 12),
        15: (8, 12),
        16: (8, 12),
        17: (8, 12),
        18: (7, 12),
        19: (7, 11),
        20: (6, 11),
        21: (6, 10),
        22: (5, 9),
        23: (5, 8),
    }
    pad_mask = [[False] * w for _ in range(h)]
    for x, (yt, yb) in pad_bounds.items():
        for y in range(yt, yb + 1):
            pad_mask[y][x] = True

    for y in range(4, 14):
        for x in range(8, 24):
            if not pad_mask[y][x]:
                continue
            if is_boundary(pad_mask, x, y, w, h):
                put_px(img, x, y, pad[0])
                continue
            yt, yb = pad_bounds[x]
            if y == yb - 1:
                # Tucked front lip of cushion inside sandstone channel
                c = pad[2] if x <= 17 else pad[1]
            elif y == yt + 1:
                # Plump top-plane highlight of rust-red bolster
                c = pad[5] if x <= 14 else (pad[4] if x <= 19 else pad[3])
            else:
                c = pad[4] if x <= 15 else pad[3]
            put_px(img, x, y, c)

    # Subtle tufted cushion dimples & sandstone front lip highlight just below pad
    put_px(img, 12, 9, pad[2])
    put_px(img, 19, 9, pad[2])
    for x in range(10, 16):
        yt, yb = pad_bounds[x]
        if yb + 1 < h and cres_mask[yb + 1][x]:
            put_px(img, x, yb + 1, sand[5])

    return img


def draw_oasis_banana_leaf_cot():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    ochre = PAL["yellow"]
    indigo = PAL["navy"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["ink"][0]

    # 1. Ground contact shadows under all 4 splayed legs + recessed floor shadow under cot
    foot_pads = [
        (3.2, 21.3, 2.5, 1.3),
        (44.2, 21.3, 2.5, 1.3),
        (3.6, 28.6, 3.3, 1.4),
        (43.8, 28.6, 3.3, 1.4),
    ]
    for cx, cy, rx, ry in foot_pads:
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 5), int(cx + 6)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 0.55:
                    put_px(img, x, y, sh_inner)
                elif d <= 1.0:
                    put_px(img, x, y, sh_outer)

    # Soft cast shadow puddle on floor beneath elevated cot (leaving y=22 open air gap under rail)
    fill_rect(draw, 8, 24, 39, 26, sh_outer)
    fill_rect(draw, 10, 25, 37, 25, sh_inner)

    # 2. Back pair of outward-leaning datewood legs (visible splaying past left & right sides)
    for y in range(11, 22):
        t = (y - 11) / 10.0
        xl = int(round(4.0 - 2.4 * t))
        # Back-left leg
        put_px(img, xl, y, wood[0])
        put_px(img, xl + 1, y, wood[5] if y < 20 else wood[4])
        put_px(img, xl + 2, y, wood[3] if y < 20 else wood[2])
        put_px(img, xl + 3, y, wood[0])
        if y == 21:
            for k in range(4):
                put_px(img, xl + k, y, wood[0])

        # Back-right leg
        xr = 47 - xl
        put_px(img, xr - 3, y, wood[0])
        put_px(img, xr - 2, y, wood[3] if y < 20 else wood[2])
        put_px(img, xr - 1, y, wood[1])
        put_px(img, xr, y, wood[0])
        if y == 21:
            for k in range(4):
                put_px(img, xr - k, y, wood[0])

    # 3. Datewood cot rectangular frame top plane (x=3..44, y=4..16)
    # Outer wood[0] outline
    fill_rect(draw, 4, 4, 43, 4, wood[0])
    fill_rect(draw, 3, 5, 3, 16, wood[0])
    fill_rect(draw, 44, 5, 44, 16, wood[0])

    # Back rail top plane (y=5) + inner outline (y=6)
    for x in range(4, 44):
        c_top = wood[6] if x < 20 else (wood[5] if x < 36 else wood[4])
        if x in (11, 25, 33):
            c_top = wood[4]
        put_px(img, x, 5, c_top)
    fill_rect(draw, 6, 6, 41, 6, wood[0])

    # Front rail inner outline (y=15) + top plane (y=16)
    fill_rect(draw, 6, 15, 41, 15, wood[0])
    for x in range(4, 44):
        c_top = wood[6] if x < 18 else (wood[5] if x < 34 else wood[4])
        if x in (14, 29):
            c_top = wood[4]
        put_px(img, x, 16, c_top)

    # Left & right side rail top planes (x=4..5 and x=42..43) + inner outlines (x=6 and x=41)
    for y in range(5, 16):
        put_px(img, 4, y, wood[6] if y < 12 else wood[5])
        put_px(img, 5, y, wood[5] if y < 12 else wood[4])
        put_px(img, 6, y, wood[0])

        put_px(img, 41, y, wood[0])
        put_px(img, 42, y, wood[4] if y < 12 else wood[3])
        put_px(img, 43, y, wood[3] if y < 12 else wood[2])

    # Raised corner post finials at back-left and back-right
    fill_rect(draw, 4, 3, 5, 3, wood[0])
    put_px(img, 3, 4, wood[0])
    put_px(img, 4, 4, wood[6])
    put_px(img, 5, 4, wood[5])
    put_px(img, 6, 4, wood[0])

    fill_rect(draw, 42, 3, 43, 3, wood[0])
    put_px(img, 41, 4, wood[0])
    put_px(img, 42, 4, wood[5])
    put_px(img, 43, 4, wood[4])
    put_px(img, 44, 4, wood[0])

    # 4. Broad ochre-and-indigo woven rope lattice across bare sleeping surface (x=7..40, y=7..14 -> 34x8)
    # 7 vertical 4px ochre straps separated by 6 1px gaps; 3 horizontal 2px indigo straps separated by 2 1px gaps
    for dy in range(8):
        y = 7 + dy
        is_gap_y = dy in (2, 5)
        row_idx = dy // 3
        sub_y = dy % 3

        for dx in range(34):
            x = 7 + dx
            is_gap_x = (dx % 5) == 4
            col_idx = dx // 5
            sub_x = dx % 5

            if is_gap_x and is_gap_y:
                # Tiny interstitial opening looking through bare lattice
                put_px(img, x, y, sh_inner)
            elif (not is_gap_x) and is_gap_y:
                # Broad vertical ochre strap spanning gap between indigo rows
                prev_row = (dy - 1) // 3
                next_row = (dy + 1) // 3
                dips_under = ((col_idx + prev_row) % 2 == 1) or ((col_idx + next_row) % 2 == 1)
                if sub_x == 0:
                    c = ochre[1] if dips_under else ochre[2]
                elif sub_x == 1:
                    c = ochre[2] if dips_under else ochre[3]
                elif sub_x == 2:
                    c = ochre[2]
                else:
                    c = ochre[0]
                put_px(img, x, y, c)
            elif is_gap_x and (not is_gap_y):
                # Broad horizontal indigo strap spanning gap between ochre columns
                c = indigo[3] if sub_y == 0 else indigo[1]
                put_px(img, x, y, c)
            else:
                # Over-under broad basketweave crossing
                ochre_over = ((col_idx + row_idx) % 2) == 0
                if ochre_over:
                    if sub_x == 0:
                        c = ochre[2]
                    elif sub_x == 1:
                        c = ochre[4] if sub_y == 0 else ochre[3]
                    elif sub_x == 2:
                        c = ochre[3] if sub_y == 0 else ochre[4]
                    else:
                        c = ochre[0]
                else:
                    if sub_y == 0:
                        if sub_x in (1, 2):
                            c = indigo[4] if x < 28 else indigo[3]
                        elif sub_x == 0:
                            c = indigo[3]
                        else:
                            c = indigo[2]
                    else:
                        if sub_x in (1, 2):
                            c = indigo[3] if sub_x == 1 else indigo[2]
                        else:
                            c = indigo[1] if sub_x == 3 else indigo[2]
                put_px(img, x, y, c)

    # 5. Front datewood beam face (y=17..21, x=3..44) with mortised corner blocks
    for y in range(17, 21):
        put_px(img, 3, y, wood[0])
        put_px(img, 44, y, wood[0])
        for x in range(4, 44):
            if y == 17:
                c = wood[5] if x < 20 else (wood[4] if x < 36 else wood[3])
            elif y in (18, 19):
                c = wood[4] if x < 22 else (wood[3] if x < 37 else wood[2])
                if (x + y * 5) % 9 == 0:
                    c = wood[3] if x < 25 else wood[2]
            else:
                c = wood[2] if x < 26 else wood[1]
            put_px(img, x, y, c)
    fill_rect(draw, 3, 21, 44, 21, wood[0])

    # Corner block seams & wooden pegs on front face
    for y in range(16, 21):
        put_px(img, 7, y, wood[0] if y >= 17 else wood[3])
        put_px(img, 40, y, wood[0] if y >= 17 else wood[2])
    put_px(img, 5, 18, wood[6])
    put_px(img, 5, 19, wood[2])
    put_px(img, 42, 18, wood[4])
    put_px(img, 42, 19, wood[1])

    # 6. Rope wraps looping cleanly over the datewood rails
    for col_idx in range(7):
        wx0 = 7 + col_idx * 5 + 1
        wx1 = wx0 + 1
        # Back rail ochre rope wrap
        put_px(img, wx0, 5, ochre[4])
        put_px(img, wx1, 5, ochre[3])
        put_px(img, wx0, 6, ochre[1])
        put_px(img, wx1, 6, ochre[0])
        # Front rail ochre rope wrap & front tie knot
        put_px(img, wx0, 15, ochre[2])
        put_px(img, wx1, 15, ochre[1])
        put_px(img, wx0, 16, ochre[4])
        put_px(img, wx1, 16, ochre[3])
        put_px(img, wx0, 17, ochre[3])
        put_px(img, wx1, 17, ochre[2])
        put_px(img, wx0, 18, ochre[2])
        put_px(img, wx1, 18, ochre[1])
        put_px(img, wx0, 19, ochre[0])
        put_px(img, wx1, 19, ochre[0])

    for row_idx in range(3):
        wy0 = 7 + row_idx * 3
        wy1 = wy0 + 1
        # Left side rail indigo wrap
        put_px(img, 4, wy0, indigo[4])
        put_px(img, 5, wy0, indigo[3])
        put_px(img, 4, wy1, indigo[2])
        put_px(img, 5, wy1, indigo[1])
        # Right side rail indigo wrap
        put_px(img, 42, wy0, indigo[3])
        put_px(img, 43, wy0, indigo[2])
        put_px(img, 42, wy1, indigo[1])
        put_px(img, 43, wy1, indigo[0])

    # 7. Front pair of outward-leaning datewood legs (y=21..29)
    for dy in range(0, 9):
        y = 21 + dy
        shift = int(round(2.1 * dy / 8.0))
        # Front-left outward-leaning leg
        xl = 3 - shift
        w_leg = 5 if dy < 5 else 4
        if y == 29:
            for k in range(w_leg):
                put_px(img, xl + k, y, wood[0])
        else:
            put_px(img, xl, y, wood[0])
            put_px(img, xl + w_leg - 1, y, wood[0])
            for k in range(1, w_leg - 1):
                if dy == 0:
                    c = wood[1]
                elif k == 1:
                    c = wood[5]
                elif k == 2:
                    c = wood[4] if w_leg == 5 else wood[2]
                else:
                    c = wood[2]
                put_px(img, xl + k, y, c)

        # Front-right outward-leaning leg
        xr = 44 + shift
        if y == 29:
            for k in range(w_leg):
                put_px(img, xr - k, y, wood[0])
        else:
            put_px(img, xr, y, wood[0])
            put_px(img, xr - w_leg + 1, y, wood[0])
            for k in range(1, w_leg - 1):
                if dy == 0:
                    c = wood[1]
                elif k == w_leg - 2:
                    c = wood[3]
                elif k == 2:
                    c = wood[2]
                else:
                    c = wood[1]
                put_px(img, xr - k, y, c)

    return img


def draw_striped_market_tambourine():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    rim = PAL["red"]
    hide = PAL["cream"]
    brass = PAL["yellow"]
    wood = PAL["wood"]
    teal = PAL["teal"]
    marigold = PAL["orange"]
    sh_outer = PAL["pavement"][0]
    sh_inner = PAL["ink"][0]

    # 1. Soft two-tone opaque contact shadow beneath forked wooden foot
    for y in range(25, 31):
        for x in range(5, 27):
            d_out = ((x - 16.0) / 10.3) ** 2 + ((y - 28.0) / 2.5) ** 2
            d_in = ((x - 15.8) / 8.5) ** 2 + ((y - 27.9) / 1.8) ** 2
            if d_in <= 1.0:
                put_px(img, x, y, sh_inner)
            elif d_out <= 1.0:
                put_px(img, x, y, sh_outer)

    # 2. Leaning tambourine 3D body: foreshortened 3/4 upper disc + 5px deep red cylindrical rim wall
    drum_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]
    hide_mask = [[False] * w for _ in range(h)]

    for y in range(3, 25):
        for x in range(4, 28):
            d_top = ((x - 15.5) / 11.1) ** 2 + ((y - 10.2) / 6.5) ** 2
            d_bot = ((x - 15.5) / 11.1) ** 2 + ((y - 15.4) / 6.5) ** 2
            in_mid = (4.4 <= x <= 26.6) and (10.2 <= y <= 15.4)
            if d_top <= 1.0 or d_bot <= 1.0 or in_mid:
                drum_mask[y][x] = True
            if d_top <= 1.0:
                top_mask[y][x] = True
            if ((x - 15.5) / 8.9) ** 2 + ((y - 10.2) / 4.9) ** 2 <= 1.0:
                hide_mask[y][x] = True

    for y in range(3, 25):
        for x in range(4, 28):
            if not drum_mask[y][x]:
                continue
            if is_boundary(drum_mask, x, y, w, h):
                put_px(img, x, y, rim[0])
                continue

            if top_mask[y][x]:
                if hide_mask[y][x]:
                    if is_boundary(hide_mask, x, y, w, h) and y <= 8:
                        # Subtle recessed inner hoop crease at top-back of pale hide disc
                        put_px(img, x, y, hide[0])
                    else:
                        # Pale stretched hide disc with 3 festive painted market stripes
                        s = (x - 15.5) + 0.22 * (y - 10.2)
                        lit = (x - 15.5) * 0.55 + (y - 10.2) * 0.85
                        if -4.6 <= s <= -3.1 or 3.1 <= s <= 4.6:
                            c = teal[4] if lit < -2.5 else (teal[3] if lit < 3.0 else teal[2])
                        elif -0.8 <= s <= 0.8:
                            c = marigold[4] if lit < -2.0 else (marigold[3] if lit < 3.5 else marigold[2])
                        else:
                            if lit < -3.8:
                                c = hide[6]
                            elif lit < 1.8:
                                c = hide[5]
                            elif lit < 5.5:
                                c = hide[4]
                            else:
                                c = hide[3]
                        put_px(img, x, y, c)
                else:
                    # Upper 3/4 red rim bezel framing the pale hide disc
                    on_front_lip = (y + 1 < h) and (not top_mask[y + 1][x]) and drum_mask[y + 1][x]
                    if on_front_lip:
                        c = rim[5] if x <= 11 else (rim[4] if x <= 17 else (rim[3] if x <= 22 else rim[2]))
                    elif x + y < 22:
                        c = rim[5] if (x <= 11 and y <= 7) else rim[4]
                    elif x <= 19:
                        c = rim[3]
                    else:
                        c = rim[2]
                    put_px(img, x, y, c)
            else:
                # 5px deep cylindrical front/lower wall of the red rim
                if x <= 8:
                    c = rim[3]
                elif x <= 12:
                    c = rim[4]
                elif x <= 16:
                    c = rim[3]
                elif x <= 21:
                    c = rim[2]
                else:
                    c = rim[1]
                put_px(img, x, y, c)

    # 3. Four pairs of brass jingles projecting from slots in the red rim
    # Rim jingle slots
    for sx, sy in ((6, 6), (5, 8), (25, 6), (26, 8), (5, 13), (5, 14), (5, 16), (26, 13), (26, 14), (26, 16)):
        put_px(img, sx, sy, rim[0])

    # Pair 1: Upper-left (two distinct paired brass discs projecting up-left)
    ul_pixels = [
        (4, 3, 0), (5, 3, 0), (3, 4, 0), (6, 4, 0),
        (4, 4, 5), (5, 4, 4), (4, 5, 4), (5, 5, 2),
        (3, 5, 0), (4, 6, 1),  # separation between upper and lower disc of pair
        (2, 5, 0), (1, 6, 0), (1, 7, 0), (2, 8, 0), (3, 8, 0),
        (2, 6, 5), (3, 6, 4), (2, 7, 4), (3, 7, 3),
    ]
    for px, py, si in ul_pixels:
        put_px(img, px, py, brass[si])

    # Pair 2: Upper-right (two distinct paired brass discs projecting up-right)
    ur_pixels = [
        (26, 3, 0), (27, 3, 0), (25, 4, 0), (28, 4, 0),
        (26, 4, 4), (27, 4, 3), (26, 5, 3), (27, 5, 2),
        (28, 5, 0), (27, 6, 1),  # separation crease
        (29, 5, 0), (30, 6, 0), (30, 7, 0), (29, 8, 0), (28, 8, 0),
        (28, 6, 4), (29, 6, 3), (28, 7, 3), (29, 7, 2),
    ]
    for px, py, si in ur_pixels:
        put_px(img, px, py, brass[si])

    # Pair 3: Mid-left (two stacked brass cymbal discs projecting left)
    for px in (2, 3, 4):
        put_px(img, px, 12, brass[0])
        put_px(img, px, 15, brass[0] if px < 4 else brass[1])  # pair separation
        put_px(img, px, 18, brass[0])
    for py in (13, 14, 16, 17):
        put_px(img, 1, py, brass[0])
    put_px(img, 2, 13, brass[5])
    put_px(img, 3, 13, brass[4])
    put_px(img, 4, 13, brass[3])
    put_px(img, 2, 14, brass[3])
    put_px(img, 3, 14, brass[2])
    put_px(img, 4, 14, brass[2])
    put_px(img, 2, 16, brass[5])
    put_px(img, 3, 16, brass[4])
    put_px(img, 4, 16, brass[3])
    put_px(img, 2, 17, brass[3])
    put_px(img, 3, 17, brass[2])
    put_px(img, 4, 17, brass[2])

    # Pair 4: Mid-right (two stacked brass cymbal discs projecting right)
    for px in (27, 28, 29):
        put_px(img, px, 12, brass[0])
        put_px(img, px, 15, brass[0] if px > 27 else brass[1])  # pair separation
        put_px(img, px, 18, brass[0])
    for py in (13, 14, 16, 17):
        put_px(img, 30, py, brass[0])
    put_px(img, 27, 13, brass[3])
    put_px(img, 28, 13, brass[4])
    put_px(img, 29, 13, brass[3])
    put_px(img, 27, 14, brass[2])
    put_px(img, 28, 14, brass[2])
    put_px(img, 29, 14, brass[1])
    put_px(img, 27, 16, brass[3])
    put_px(img, 28, 16, brass[4])
    put_px(img, 29, 16, brass[2])
    put_px(img, 27, 17, brass[2])
    put_px(img, 28, 17, brass[2])
    put_px(img, 29, 17, brass[1])

    # 4. Forked wooden foot cradling the lower red rim (x=6..25, y=18..29)
    # Left upward prong (x=7..11, y=18..24)
    fill_rect(draw, 8, 18, 10, 18, wood[0])
    put_px(img, 7, 19, wood[0])
    put_px(img, 8, 19, wood[6])
    put_px(img, 9, 19, wood[5])
    put_px(img, 10, 19, wood[5])
    put_px(img, 11, 19, wood[0])
    for y in range(20, 25):
        put_px(img, 7, y, wood[0])
        put_px(img, 8, y, wood[5])
        put_px(img, 9, y, wood[4])
        put_px(img, 10, y, wood[3])
        put_px(img, 11, y, wood[0])

    # Right upward prong (x=20..24, y=18..24)
    fill_rect(draw, 21, 18, 23, 18, wood[0])
    put_px(img, 20, 19, wood[0])
    put_px(img, 21, 19, wood[5])
    put_px(img, 22, 19, wood[4])
    put_px(img, 23, 19, wood[4])
    put_px(img, 24, 19, wood[0])
    for y in range(20, 25):
        put_px(img, 20, y, wood[0])
        put_px(img, 21, y, wood[3])
        put_px(img, 22, y, wood[2])
        put_px(img, 23, y, wood[1])
        put_px(img, 24, y, wood[0])

    # Saddle top plane in fork notch (x=12..19, y=23..24) where red rim rests
    for x in range(12, 20):
        if not drum_mask[23][x]:
            put_px(img, x, 23, wood[2])
        put_px(img, x, 24, wood[3] if x <= 14 else (wood[2] if x <= 17 else wood[1]))

    # Broad carved wooden foot base (x=6..25, y=24..29)
    put_px(img, 6, 24, wood[0])
    put_px(img, 25, 24, wood[0])
    for y in range(25, 29):
        put_px(img, 6, y, wood[0])
        put_px(img, 25, y, wood[0])
        for x in range(7, 25):
            if y == 25:
                if x == 7:
                    c = wood[6]
                elif x <= 13:
                    c = wood[5]
                elif x <= 18:
                    c = wood[4]
                elif x <= 23:
                    c = wood[3]
                else:
                    c = wood[2]
            elif y in (26, 27):
                if x <= 11:
                    c = wood[4]
                elif x <= 17:
                    c = wood[3]
                elif x <= 21:
                    c = wood[2]
                else:
                    c = wood[1]
                if y == 26 and x in (9, 10, 11):
                    c = wood[5]
            else:
                # y == 28: arched underside notch in center of foot
                if 13 <= x <= 18:
                    c = wood[0]
                elif x <= 12:
                    c = wood[2]
                else:
                    c = wood[1]
            put_px(img, x, y, c)

    # Bottom outline of wooden foot pads (y=29) with center arch revealing shadow
    fill_rect(draw, 7, 29, 12, 29, wood[0])
    fill_rect(draw, 19, 29, 24, 29, wood[0])
    for x in range(13, 19):
        put_px(img, x, 29, sh_inner)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sandstone-ram-rest", (32, 32), draw_sandstone_ram_rest()),
        ("fa-oasis-banana-leaf-cot", (48, 32), draw_oasis_banana_leaf_cot()),
        ("fa-striped-market-tambourine", (32, 32), draw_striped_market_tambourine()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()