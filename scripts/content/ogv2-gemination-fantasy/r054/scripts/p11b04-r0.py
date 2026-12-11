import math
import os
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def draw_coconut_bongo():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    fwood = PAL["floorwood"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the low wooden foot
    hline(px, 14, 18, 28, pave[0])
    put(px, 4, 29, pave[1])
    hline(px, 5, 13, 29, pave[0])
    hline(px, 14, 18, 29, pave[1])
    hline(px, 19, 27, 29, pave[0])
    put(px, 28, 29, pave[1])

    # 2. Shared low wooden foot (3/4 top-down carved cradle plinth, y=22..28)
    hline(px, 4, 27, 22, fwood[0])

    # y=23: top plane back strip
    put(px, 3, 23, fwood[0])
    put(px, 28, 23, fwood[0])
    for x in range(4, 28):
        if x <= 10:
            c = fwood[5]
        elif x <= 21:
            c = fwood[4]
        else:
            c = fwood[3]
        if x in (13, 14, 19, 20):
            c = fwood[3]
        elif x == 26:
            c = fwood[2]
        put(px, x, 23, c)

    # y=24: top plane front strip
    put(px, 3, 24, fwood[0])
    put(px, 28, 24, fwood[0])
    for x in range(4, 28):
        if x <= 16:
            c = fwood[5]
        elif x <= 24:
            c = fwood[4]
        else:
            c = fwood[3]
        if x in (13, 20):
            c = fwood[3]
        put(px, x, 24, c)

    # y=25: front top bevel edge of wooden foot
    put(px, 3, 25, fwood[0])
    put(px, 28, 25, fwood[0])
    for x in range(4, 28):
        if x <= 16:
            c = fwood[5]
        elif x <= 26:
            c = fwood[4]
        else:
            c = fwood[3]
        put(px, x, 25, c)

    # y=26: upper front vertical face of wooden foot (with overhang shadows under shells)
    put(px, 3, 26, fwood[0])
    put(px, 28, 26, fwood[0])
    for x in range(4, 28):
        if x <= 6:
            c = fwood[4]
        elif x <= 8:
            c = fwood[3]
        elif x <= 11:
            c = fwood[2]
        elif x <= 14:
            c = fwood[4]
        elif x <= 21:
            c = fwood[3]
        elif x == 22:
            c = fwood[2]
        elif x <= 24:
            c = fwood[1]
        else:
            c = fwood[2]
        put(px, x, 26, c)

    # y=27: lower front face with carved shallow center arch
    put(px, 3, 27, fwood[0])
    put(px, 28, 27, fwood[0])
    for x in range(4, 14):
        if x <= 7:
            c = fwood[3]
        elif x <= 12:
            c = fwood[2]
        else:
            c = fwood[1]
        put(px, x, 27, c)
    hline(px, 14, 18, 27, fwood[0])
    for x in range(19, 28):
        if x <= 22:
            c = fwood[2]
        else:
            c = fwood[1]
        put(px, x, 27, c)

    # y=28: bottom outline of left and right foot pads
    hline(px, 4, 13, 28, fwood[0])
    hline(px, 19, 27, 28, fwood[0])

    # 3. Left Coconut Shell Body (larger/taller drum, plain brown rounded coconut shell)
    left_shell_spans = {
        8: (2, 16),
        9: (2, 16),
        10: (2, 16),
        11: (2, 16),
        12: (2, 16),
        13: (2, 16),
        14: (2, 16),
        15: (2, 16),
        16: (2, 16),
        17: (3, 15),
        18: (3, 15),
        19: (3, 15),
        20: (4, 14),
        21: (4, 14),
        22: (5, 13),
        23: (5, 13),
        24: (6, 12),
        25: (7, 11),
    }

    for y, (xL, xR) in left_shell_spans.items():
        if y == 25:
            hline(px, xL, xR, y, wood[0])
            continue
        put(px, xL, y, wood[0])
        put(px, xR, y, wood[1] if y in (13, 14) else wood[0])
        for x in range(xL + 1, xR):
            u = (x - 9.0) / 7.0
            v = (y - 14.5) / 10.5
            d = math.hypot((u + 0.45) * 1.15, (v - 0.05) * 0.85)
            if d < 0.16:
                c = wood[6]
            elif d < 0.38:
                c = wood[5]
            elif d < 0.65:
                c = wood[4]
            elif d < 0.95:
                c = wood[3]
            elif d < 1.25:
                c = wood[2]
            else:
                c = wood[1]
            put(px, x, y, c)

    # 4. Right Coconut Shell Body (smaller/shorter drum, plain brown rounded coconut shell)
    right_shell_spans = {
        11: (17, 29),
        12: (17, 29),
        13: (17, 29),
        14: (17, 29),
        15: (17, 29),
        16: (17, 29),
        17: (17, 29),
        18: (18, 28),
        19: (18, 28),
        20: (19, 27),
        21: (19, 27),
        22: (20, 26),
        23: (20, 26),
        24: (21, 25),
        25: (22, 24),
    }

    for y, (xL, xR) in right_shell_spans.items():
        if y == 25:
            hline(px, xL, xR, y, wood[0])
            continue
        put(px, xL, y, wood[0])
        put(px, xR, y, wood[0])
        for x in range(xL + 1, xR):
            u = (x - 23.0) / 6.0
            v = (y - 17.5) / 8.0
            d = math.hypot((u + 0.42) * 1.15, (v - 0.05) * 0.85)
            if d < 0.16:
                idx = 6
            elif d < 0.38:
                idx = 5
            elif d < 0.65:
                idx = 4
            elif d < 0.95:
                idx = 3
            elif d < 1.25:
                idx = 2
            else:
                idx = 1
            if x == 18 and idx > 3:
                idx = 3
            put(px, x, y, wood[idx])

    # 5. Center wooden bridge block joining the two bongo shells side-by-side (y=15..21)
    hline(px, 15, 18, 15, fwood[0])
    put(px, 15, 16, fwood[0])
    put(px, 16, 16, fwood[5])
    put(px, 17, 16, fwood[4])
    put(px, 18, 16, fwood[0])

    put(px, 15, 17, fwood[0])
    put(px, 16, 17, fwood[4])
    put(px, 17, 17, fwood[3])
    put(px, 18, 17, fwood[0])

    for y in (18, 19, 20):
        put(px, 15, y, fwood[0])
        put(px, 16, y, fwood[3])
        put(px, 17, y, fwood[2])
        put(px, 18, y, fwood[0])

    hline(px, 15, 18, 21, fwood[0])

    # 6. Left Drum Hide Collar, Rattan Hoop & Pale Hide Drumhead (y=2..13)
    left_head_spans = {
        2: (6, 12),
        3: (4, 14),
        4: (3, 15),
        5: (2, 16),
        6: (2, 16),
        7: (2, 16),
        8: (3, 15),
        9: (4, 14),
        10: (6, 12),
    }
    y_front1 = {
        2: 7, 3: 8, 4: 9, 5: 9,
        6: 10, 7: 10, 8: 10, 9: 10, 10: 10, 11: 10, 12: 10,
        13: 9, 14: 9, 15: 8, 16: 7,
    }

    for x in (2, 16):
        put(px, x, 8, cream[0])
        put(px, x, 9, cedar[0])

    for x in range(3, 16):
        yf = y_front1[x]
        # Rolled rawhide collar
        if x <= 5:
            c_col = cream[4]
        elif x <= 9:
            c_col = cream[3]
        elif x <= 12:
            c_col = cream[2]
        else:
            c_col = cream[1]
        put(px, x, yf + 1, c_col)

        # Rattan cinch ring around collar base
        if 4 <= x <= 7:
            c_ring = cedar[5]
        elif x == 3 or 8 <= x <= 10:
            c_ring = cedar[4]
        elif x <= 13:
            c_ring = cedar[3]
        else:
            c_ring = cedar[2]
        put(px, x, yf + 2, c_ring)

        # 1px collar cast shadow onto brown shell
        put(px, x, yf + 3, wood[2] if x <= 8 else wood[1])

    left_head_pts = {
        (x, y)
        for y, (xL, xR) in left_head_spans.items()
        for x in range(xL, xR + 1)
    }
    for y, (xL, xR) in left_head_spans.items():
        for x in range(xL, xR + 1):
            is_upper_outline = (y <= 7) and (
                (x, y - 1) not in left_head_pts or x == xL or x == xR
            )
            if is_upper_outline:
                put(px, x, y, cream[0])
            elif y == y_front1[x]:
                if x <= 8:
                    put(px, x, y, cream[6])
                elif x <= 12:
                    put(px, x, y, cream[5])
                else:
                    put(px, x, y, cream[4])
            else:
                s = (x - 9.0) / 7.0 + (y - 6.0) / 4.5
                if (y == 3 and x <= 9) or (x == 3 and y <= 6):
                    put(px, x, y, cream[5])
                elif s < -0.15:
                    put(px, x, y, cream[6])
                elif s < 0.55:
                    put(px, x, y, cream[5])
                elif s < 1.05:
                    put(px, x, y, cream[4])
                else:
                    put(px, x, y, cream[3])

    # 7. Right Drum Hide Collar, Rattan Hoop & Pale Hide Drumhead (y=6..16)
    right_head_spans = {
        6: (20, 26),
        7: (19, 27),
        8: (18, 28),
        9: (17, 29),
        10: (17, 29),
        11: (18, 28),
        12: (19, 27),
        13: (20, 26),
    }
    y_front2 = {
        17: 10, 18: 11, 19: 12,
        20: 13, 21: 13, 22: 13, 23: 13, 24: 13, 25: 13, 26: 13,
        27: 12, 28: 11, 29: 10,
    }

    for x in (17, 29):
        put(px, x, 11, cream[0])
        put(px, x, 12, cedar[0])

    for x in range(18, 29):
        yf = y_front2[x]
        # Rolled rawhide collar
        if x <= 20:
            c_col = cream[4]
        elif x <= 23:
            c_col = cream[3]
        elif x <= 26:
            c_col = cream[2]
        else:
            c_col = cream[1]
        put(px, x, yf + 1, c_col)

        # Rattan cinch ring around collar base
        if 19 <= x <= 21:
            c_ring = cedar[5]
        elif x == 18 or 22 <= x <= 24:
            c_ring = cedar[4]
        elif x <= 26:
            c_ring = cedar[3]
        else:
            c_ring = cedar[2]
        put(px, x, yf + 2, c_ring)

        # 1px collar cast shadow onto brown shell
        put(px, x, yf + 3, wood[2] if x <= 22 else wood[1])

    right_head_pts = {
        (x, y)
        for y, (xL, xR) in right_head_spans.items()
        for x in range(xL, xR + 1)
    }
    for y, (xL, xR) in right_head_spans.items():
        for x in range(xL, xR + 1):
            is_upper_outline = (y <= 10) and (
                (x, y - 1) not in right_head_pts or x == xL or x == xR
            )
            if is_upper_outline:
                put(px, x, y, cream[0])
            elif y == y_front2[x]:
                if x <= 22:
                    put(px, x, y, cream[6])
                elif x <= 25:
                    put(px, x, y, cream[5])
                else:
                    put(px, x, y, cream[4])
            else:
                s = (x - 23.0) / 6.0 + (y - 9.5) / 3.8
                if (y == 7 and x <= 23) or (x == 18 and y <= 9):
                    put(px, x, y, cream[5])
                elif s < -0.15:
                    put(px, x, y, cream[6])
                elif s < 0.55:
                    put(px, x, y, cream[5])
                elif s < 1.05:
                    put(px, x, y, cream[4])
                else:
                    put(px, x, y, cream[3])

    return img


def verify_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_coconut_bongo()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-pirate-coconut-bongo.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()