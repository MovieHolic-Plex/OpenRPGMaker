import os
import random
import sys
from PIL import Image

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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for cols in RAMP.values() for (r, g, b, _) in cols}

HALF_H_21 = {0: 5, 1: 5, 2: 5, 3: 4, 4: 4, 5: 4, 6: 3, 7: 3, 8: 2, 9: 1, 10: 0}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def draw_tab(img, x_left, y_top_outline, ramp):
    # 3px-wide colored tab (with 1px dark ramp outline) clipped onto a card top at y_top_outline + 3
    for dx in range(3):
        put(img, x_left + dx, y_top_outline, ramp[0])
    for dy in (1, 2, 3):
        put(img, x_left - 1, y_top_outline + dy, ramp[0])
        put(img, x_left + 3, y_top_outline + dy, ramp[0])
    put(img, x_left, y_top_outline + 1, ramp[5])
    put(img, x_left + 1, y_top_outline + 1, ramp[4])
    put(img, x_left + 2, y_top_outline + 1, ramp[4])
    put(img, x_left, y_top_outline + 2, ramp[4])
    put(img, x_left + 1, y_top_outline + 2, ramp[3])
    put(img, x_left + 2, y_top_outline + 2, ramp[3])
    for dx in range(3):
        put(img, x_left + dx, y_top_outline + 3, ramp[2])


def draw_hatbox_index():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    cha = RAMP["cha"]
    cream = RAMP["cream"]
    blue = RAMP["blue"]
    red = RAMP["red"]
    yellow = RAMP["yellow"]
    green = RAMP["green"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadows under hatbox (top-left) and removed lid (bottom-right)
    hb_cx = 11
    for x in range(3, 13):
        dx = abs(x - hb_cx)
        y_base = 12 + HALF_H_21[dx] + 8
        col = pavement[1] if x in (3, 12) else pavement[0]
        put(img, x, y_base + 1, col)

    lid_cx = 20
    for x in range(13, 30):
        dx = abs(x - lid_cx)
        y_lid_base = 21 + HALF_H_21[dx] + 3
        col = pavement[1] if x in (13, 14, 28, 29) else pavement[0]
        put(img, x, y_lid_base + 1, col)

    # 2. Hatbox interior cavity & back cardboard rim (cx=11, x=1..21)
    for x in range(1, 22):
        dx = abs(x - hb_cx)
        hh = HALF_H_21[dx]
        y_top = 11 - hh
        y_bot = 12 + hh

        for y in range(y_top + 1, y_bot):
            inner_col = cha[1] if x <= 11 else cha[2]
            put(img, x, y, inner_col)

        put(img, x, y_top, cha[0])
        if dx <= 9:
            if x <= 9:
                rim_back = cha[6]
            elif x <= 15:
                rim_back = cha[5]
            else:
                rim_back = cha[4]
            put(img, x, y_top + 1, rim_back)

    # 3. Four stepped upright rows of cream index cards + staggered colored tabs
    # Tier 1 (back row, x=7..15, borders at 6 and 16) + Red tab at x=7..9
    for x in range(7, 16):
        put(img, x, 4, cream[0])
    for y in (5, 6, 7):
        put(img, 6, y, cream[0])
        put(img, 16, y, cream[0])
        for x in range(7, 16):
            if y == 5:
                c = cream[6] if x <= 11 else cream[5]
            else:
                c = cream[5] if x <= 11 else cream[4]
            put(img, x, y, c)
    put(img, 9, 6, cream[2])
    put(img, 11, 6, cream[2])
    draw_tab(img, 7, 1, red)

    # Tier 2 (upper-middle row, x=5..17, borders at 4 and 18) + Yellow tab at x=13..15
    for x in range(5, 18):
        put(img, x, 7, cream[0])
    for y in (8, 9, 10):
        put(img, 4, y, cream[0])
        put(img, 18, y, cream[0])
        for x in range(5, 18):
            if y == 8:
                c = cream[6] if x <= 12 else cream[5]
            else:
                c = cream[5] if x <= 12 else cream[4]
            put(img, x, y, c)
    for tx in (8, 9, 11, 14, 15):
        put(img, tx, 9, cream[2])
    draw_tab(img, 13, 4, yellow)

    # Tier 3 (widest middle row, x=3..19) + Green tab at x=5..7
    for x in range(3, 20):
        put(img, x, 10, cream[0])
    for y in (11, 12, 13, 14):
        for x in range(3, 20):
            if y == 11:
                c = cream[6] if x <= 12 else (cream[5] if x <= 17 else cream[4])
            else:
                c = cream[5] if x <= 12 else (cream[4] if x <= 17 else cream[3])
            put(img, x, y, c)
    for tx in (5, 6, 7, 15, 16):
        put(img, tx, 12, cream[2])
    draw_tab(img, 5, 7, green)

    # Tier 4 (front row, x=5..17, borders at 4 and 18) + Blue tab at x=10..12
    for x in range(4, 19):
        put(img, x, 13, cream[0])
    for y in (14, 15, 16):
        put(img, 4, y, cream[0])
        put(img, 18, y, cream[0])
        for x in range(5, 18):
            if y == 14:
                c = cream[6] if x <= 12 else cream[5]
            else:
                c = cream[5] if x <= 12 else cream[4]
            put(img, x, y, c)
    put(img, 8, 15, cream[2])
    put(img, 11, 15, cream[2])
    put(img, 14, 15, cream[2])
    draw_tab(img, 10, 10, blue)

    # 4. Hatbox front cardboard rim & shaded cylindrical body (overlapping front card bases)
    wall_shade_map = {
        2: 4, 3: 5, 4: 6, 5: 6, 6: 6, 7: 5, 8: 5, 9: 5, 10: 5,
        11: 4, 12: 4, 13: 4, 14: 3, 15: 3, 16: 3, 17: 2, 18: 2, 19: 1, 20: 1,
    }
    for x in range(1, 22):
        dx = abs(x - hb_cx)
        hh = HALF_H_21[dx]
        y_top = 11 - hh
        y_bot = 12 + hh
        y_base = y_bot + 8

        if dx == 10:
            for y in range(y_top, y_base + 1):
                put(img, x, y, cha[0])
            continue

        if dx == 9:
            side_rim = cha[6] if x < hb_cx else cha[4]
            for y in range(y_top + 1, y_bot):
                put(img, x, y, side_rim)
        else:
            put(img, x, y_bot - 1, cha[1])

        if x <= 7:
            lip_col = cha[7]
        elif x <= 12:
            lip_col = cha[6]
        elif x <= 16:
            lip_col = cha[5]
        elif x <= 19:
            lip_col = cha[4]
        else:
            lip_col = cha[3]
        put(img, x, y_bot, lip_col)

        base_idx = wall_shade_map[x]
        for y in range(y_bot + 1, y_base):
            idx = base_idx
            if y == y_bot + 1:
                idx = max(1, idx - 1)
            elif y == y_base - 1:
                idx = max(1, idx - 1)
            elif x in (4, 5) and y in (y_bot + 2, y_bot + 3):
                idx = 7
            put(img, x, y, cha[idx])

        put(img, x, y_base, cha[0])

    # Subtle cardboard fiber grain on hatbox cylinder
    put(img, 10, 19, cha[6])
    put(img, 13, 21, cha[3])
    put(img, 16, 19, cha[2])

    # Curved brass-framed library index label plate on front-left of hatbox (x=4..8)
    put(img, 4, 18, yellow[3])
    put(img, 4, 19, yellow[2])
    put(img, 4, 20, yellow[2])
    put(img, 4, 21, yellow[0])

    put(img, 5, 18, yellow[4])
    put(img, 5, 19, cream[5])
    put(img, 5, 20, cream[1])
    put(img, 5, 21, yellow[0])

    for lx in (6, 7):
        put(img, lx, 19, yellow[3])
        put(img, lx, 20, cream[5])
        put(img, lx, 21, cream[1] if lx == 6 else cream[4])
        put(img, lx, 22, yellow[0])

    put(img, 8, 19, yellow[2])
    put(img, 8, 20, yellow[1])
    put(img, 8, 21, yellow[1])
    put(img, 8, 22, yellow[0])

    # 5. Removed upside-down round cardboard lid with empty blue interior lining (cx=20, x=10..30)
    lid_wall_map = {
        11: 4, 12: 5, 13: 6, 14: 6, 15: 6, 16: 5, 17: 5, 18: 5, 19: 4, 20: 4,
        21: 4, 22: 3, 23: 3, 24: 3, 25: 2, 26: 2, 27: 2, 28: 1, 29: 1,
    }
    for x in range(10, 31):
        dx = abs(x - lid_cx)
        hh = HALF_H_21[dx]
        y_top = 21 - hh
        y_bot = 21 + hh
        y_base = y_bot + 3

        if dx == 10:
            for y in range(y_top, y_base + 1):
                put(img, x, y, cha[0])
            continue

        put(img, x, y_top, cha[0])

        # Back cardboard rim thickness (slightly shaded at back-left near the taller hatbox)
        if x <= 14:
            back_rim = cha[5]
        elif x <= 19:
            back_rim = cha[6]
        elif x <= 25:
            back_rim = cha[5]
        else:
            back_rim = cha[4]
        put(img, x, y_top + 1, back_rim)

        # Concave blue interior lining (inner vertical wall + crease + open floor)
        if dx <= 8:
            for y in range(y_top + 2, y_bot):
                rel = y - (y_top + 2)
                if y == y_bot - 1:
                    bcol = blue[1] if x <= 22 else blue[2]
                elif rel == 0:
                    if x <= 15:
                        bcol = blue[0]
                    elif x <= 20:
                        bcol = blue[1]
                    elif x <= 24:
                        bcol = blue[2]
                    else:
                        bcol = blue[3]
                elif rel == 1:
                    if x <= 19:
                        bcol = blue[1]
                    elif x <= 23:
                        bcol = blue[2]
                    else:
                        bcol = blue[3]
                elif rel == 2:
                    if x <= 17:
                        bcol = blue[1]
                    elif x <= 22:
                        bcol = blue[2]
                    else:
                        bcol = blue[3]
                else:
                    lit = (x - 13) + (y - 20)
                    if lit <= 4:
                        bcol = blue[2]
                    elif lit <= 8:
                        bcol = blue[3]
                    else:
                        bcol = blue[4]
                put(img, x, y, bcol)

        # Front cardboard rim lip of lid
        if x <= 16:
            front_lip = cha[7] if x >= 13 else cha[6]
        elif x <= 22:
            front_lip = cha[5]
        elif x <= 26:
            front_lip = cha[4]
        else:
            front_lip = cha[3]
        put(img, x, y_bot, front_lip)

        # Shallow exterior cardboard wall of lid (2px wall + 1px dark bottom outline)
        w_idx = lid_wall_map[x]
        put(img, x, y_bot + 1, cha[w_idx])
        put(img, x, y_bot + 2, cha[max(1, w_idx - 1)])
        put(img, x, y_base, cha[0])

    # Soft sheen highlight on bottom-right floor of the blue-lined lid
    put(img, 22, 24, blue[5])
    put(img, 23, 24, blue[5])
    put(img, 24, 23, blue[5])

    return img


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_hatbox_index()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-library-hatbox-index.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()