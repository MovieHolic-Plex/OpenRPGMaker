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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_brocade_drum_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    navy = PAL["navy"]
    blue = PAL["blue"]
    red = PAL["red"]
    yel = PAL["yellow"]
    wood = PAL["wood"]

    # 1. Opaque contact shadow beneath the drum seat (shifted bottom-right)
    hline(img, 7, 25, 28, ink[0])
    hline(img, 8, 25, 29, ink[0])
    px(img, 26, 29, pav[0])
    px(img, 7, 29, pav[0])
    hline(img, 11, 22, 30, ink[0])
    hline(img, 9, 10, 30, pav[0])
    hline(img, 23, 24, 30, pav[0])

    # Helper for cylindrical red lacquer shading from top-left light
    def red_cylinder_color(x, x1, x2, is_lip=False):
        if x == x1 or x == x2:
            return red[0]
        span = max(1, x2 - x1)
        t = (x - x1) / span
        if t < 0.14:
            idx = 2
        elif t < 0.28:
            idx = 4
        elif t < 0.38:
            idx = 5 if is_lip else 4
        elif t < 0.60:
            idx = 3
        elif t < 0.80:
            idx = 2
        else:
            idx = 1
        if is_lip and idx < 5 and 0.15 <= t <= 0.55:
            idx = min(5, idx + 1)
        return red[idx]

    # 2. Recessed dark waist core between the two flared wooden halves
    for y in range(17, 22):
        for x in range(10, 22):
            if x in (10, 21):
                px(img, x, y, wood[0])
            elif x < 16:
                px(img, x, y, red[0])
            else:
                px(img, x, y, wood[0])

    # 3. Lower flared red wooden half (y = 20..29)
    lower_spans = {
        20: (9, 22),
        21: (8, 23),
        22: (7, 24),
        23: (6, 25),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }
    for y, (x1, x2) in lower_spans.items():
        for x in range(x1, x2 + 1):
            if y == 20 and 12 <= x <= 19:
                continue
            if y == 20 and (x in (10, 11, 20, 21)):
                px(img, x, y, red[0])
                continue
            if y == 21 and 12 <= x <= 19:
                px(img, x, y, red[0])
                continue
            if y == 29:
                px(img, x, y, red[0])
            elif y == 28 and (x <= 10 or x >= 21):
                px(img, x, y, red[0])
            elif y == 27 and (x <= 7 or x >= 24):
                px(img, x, y, red[0])
            else:
                is_foot_rim = (y == 26 and 7 <= x <= 24) or (y == 27 and 9 <= x <= 22)
                c = red_cylinder_color(x, x1, x2, is_lip=is_foot_rim)
                if x in (9, 10) and 22 <= y <= 26:
                    c = red[5] if x == 9 else red[4]
                px(img, x, y, c)

    # 4. Upper flared red wooden half (y = 11..18)
    upper_spans = {
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
        17: (9, 22),
        18: (11, 20),
    }
    for y, (x1, x2) in upper_spans.items():
        for x in range(x1, x2 + 1):
            if y == 18:
                px(img, x, y, red[0])
            elif y == 17 and (x <= 10 or x >= 21):
                px(img, x, y, red[0])
            else:
                c = red_cylinder_color(x, x1, x2, is_lip=(y == 13))
                if x in (9, 10) and 13 <= y <= 16:
                    c = red[5] if x == 9 else red[4]
                px(img, x, y, c)

    # 5. Thick gold cords drawing the two flared red halves together across the front
    def gold_shade(x, bright_bias=0):
        if x <= 11:
            idx = 4 + bright_bias
        elif x <= 16:
            idx = 3 + bright_bias
        elif x <= 20:
            idx = 2 + bright_bias
        else:
            idx = 1 + bright_bias
        return yel[max(0, min(5, idx))]

    outer_l = [
        (7, 13), (7, 14), (8, 15), (8, 16), (9, 17), (9, 18), (9, 19),
        (9, 20), (8, 21), (8, 22), (7, 23), (7, 24), (7, 25),
    ]
    for cx, cy in outer_l:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, 0))
    px(img, 7, 12, yel[0])
    px(img, 8, 12, yel[1])
    px(img, 7, 26, yel[0])
    px(img, 8, 26, yel[0])

    inner_l = [
        (12, 13), (12, 14), (12, 15), (13, 16), (13, 17), (14, 18), (14, 19),
        (14, 20), (13, 21), (13, 22), (12, 23), (12, 24), (12, 25), (12, 26),
    ]
    for cx, cy in inner_l:
        px(img, cx, cy, yel[5] if cy in (14, 15, 22, 23) else gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, 0))
        if cy in (18, 19, 20):
            px(img, cx - 1, cy, yel[0])
    px(img, 12, 13, yel[1])
    px(img, 13, 13, yel[0])
    px(img, 12, 27, yel[0])
    px(img, 13, 27, yel[0])

    inner_r = [
        (18, 13), (18, 14), (18, 15), (17, 16), (17, 17), (16, 18), (16, 19),
        (16, 20), (17, 21), (17, 22), (18, 23), (18, 24), (18, 25), (18, 26),
    ]
    for cx, cy in inner_r:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, gold_shade(cx + 1, -1))
    px(img, 18, 13, yel[0])
    px(img, 19, 13, yel[0])
    px(img, 18, 27, yel[0])
    px(img, 19, 27, yel[0])

    outer_r = [
        (23, 13), (23, 14), (22, 15), (22, 16), (21, 17), (21, 18), (21, 19),
        (21, 20), (22, 21), (22, 22), (23, 23), (23, 24), (23, 25),
    ]
    for cx, cy in outer_r:
        px(img, cx, cy, gold_shade(cx, 1))
        px(img, cx + 1, cy, yel[1])
    px(img, 23, 12, yel[0])
    px(img, 24, 12, yel[0])
    px(img, 23, 26, yel[0])
    px(img, 24, 26, yel[0])

    # Horizontal waist cinch cord & central gold knot drawing the cords tight across the waist
    for x in range(9, 23):
        px(img, x, 18, yel[0] if x in (9, 22) else gold_shade(x, 1))
        px(img, x, 19, yel[0] if x in (9, 22) else gold_shade(x, 0))
        px(img, x, 20, yel[0])
    px(img, 14, 18, yel[5])
    px(img, 15, 18, yel[5])
    px(img, 16, 18, yel[4])
    px(img, 17, 18, yel[3])
    px(img, 14, 19, yel[4])
    px(img, 15, 19, yel[3])
    px(img, 16, 19, yel[4])
    px(img, 17, 19, yel[2])
    px(img, 15, 20, yel[1])
    px(img, 16, 20, yel[1])

    # 6. Broad Indigo Brocade Cushion on Top (3/4 top-down plane: y = 1..12, x = 4..27)
    cushion_spans = {
        1: (10, 21),
        2: (7, 24),
        3: (5, 26),
        4: (4, 27),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (4, 27),
        9: (5, 26),
        10: (6, 25),
        11: (8, 23),
        12: (11, 20),
    }
    for y, (x1, x2) in cushion_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                y == 1
                or y == 12
                or x == x1
                or x == x2
                or (y == 2 and (x <= 9 or x >= 22))
                or (y == 3 and (x <= 6 or x >= 25))
                or (y == 10 and (x <= 7 or x >= 24))
                or (y == 11 and (x <= 10 or x >= 21))
            )
            if is_edge:
                px(img, x, y, navy[0])
                continue

            dx = (x - 12.0) / 11.0
            dy = (y - 4.2) / 4.2
            dist = math.sqrt(dx * dx + dy * dy)

            if y <= 7 or (y == 8 and 8 <= x <= 23):
                if dist < 0.36:
                    c = navy[5]
                elif dist < 0.68:
                    c = navy[4]
                elif dist < 1.02:
                    c = navy[3]
                else:
                    c = navy[2]
            else:
                if x < 11:
                    c = navy[3] if y == 8 else navy[2]
                elif x < 18:
                    c = navy[2]
                else:
                    c = navy[1]
            px(img, x, y, c)

    # Gold brocade piping stitch along the cushion's lower seam
    for x in range(7, 25):
        if 11 <= x <= 20:
            py = 11
        elif 8 <= x <= 23:
            py = 10
        else:
            py = 9
        px(img, x, py, yel[4] if x < 14 else (yel[3] if x < 19 else yel[2]))

    # Woven brocade diamond/lotus motifs on the broad indigo top plane
    px(img, 15, 4, yel[4])
    px(img, 16, 4, yel[3])
    px(img, 14, 5, yel[4])
    px(img, 15, 5, blue[4])
    px(img, 16, 5, blue[3])
    px(img, 17, 5, yel[3])
    px(img, 15, 6, yel[3])
    px(img, 16, 6, yel[2])

    px(img, 9, 5, yel[4])
    px(img, 10, 4, blue[5])
    px(img, 10, 5, yel[5])
    px(img, 10, 6, blue[4])
    px(img, 11, 5, yel[3])

    px(img, 20, 5, yel[3])
    px(img, 21, 4, blue[4])
    px(img, 21, 5, yel[3])
    px(img, 21, 6, blue[3])
    px(img, 22, 5, yel[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    _ = pathlib.Path(out_dir)

    sprite_id = "fa-temple-brocade-drum-seat"
    expected_size = (32, 32)
    img = draw_brocade_drum_seat()
    validate_sprite(img, expected_size, sprite_id)
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()