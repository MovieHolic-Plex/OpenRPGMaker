import math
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
VALID_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def draw_hanging_ballet_shoe(px, x0, y0):
    P = RAMP["pink"]
    C = RAMP["cedar"]
    W = RAMP["wood"]

    # Ribbon loop over peg shaft, 3D wooden peg knob poking forward,
    # taut hanging satin ribbon, and side-profile ballet slipper (sole left, open arch right).
    rows = {
        -4: [(2, P[0]), (3, P[5]), (4, P[4]), (5, P[0])],
        -3: [(2, P[1]), (3, P[4]), (4, C[6]), (5, C[5]), (6, C[0])],
        -2: [(2, P[1]), (3, P[5]), (4, C[4]), (5, C[2]), (6, C[0])],
        -1: [(2, P[1]), (3, P[4]), (4, P[0]), (5, C[0])],
        0: [(1, P[0]), (2, P[4]), (3, P[5]), (4, P[0])],
        1: [(0, P[0]), (1, P[4]), (2, P[3]), (3, P[4]), (4, P[0])],
        2: [(0, W[1]), (1, W[5]), (2, P[4]), (3, P[3]), (4, P[0])],
        3: [(1, W[1]), (2, W[5]), (3, P[3]), (4, P[1])],
        4: [(1, W[1]), (2, W[4]), (3, P[3]), (4, P[0])],
        5: [(0, W[1]), (1, W[5]), (2, P[5]), (3, P[4]), (4, P[3]), (5, P[0])],
        6: [(0, W[1]), (1, W[4]), (2, P[5]), (3, P[4]), (4, P[2]), (5, P[0])],
        7: [(1, W[0]), (2, P[4]), (3, P[3]), (4, P[2]), (5, P[0])],
        8: [(1, W[0]), (2, P[3]), (3, P[2]), (4, P[1]), (5, P[0])],
        9: [(2, P[0]), (3, P[1]), (4, P[0])],
    }

    for dy, entries in rows.items():
        y = y0 + dy
        for dx, col in entries:
            put(px, x0 + dx, y, col)


def build_sprite():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    C = RAMP["cedar"]
    INK = RAMP["ink"]

    # 1. 3/4 Top-down low oval wooden base (top plane + 2px front vertical rim + contact shadow)
    in_base_top = [[False] * 32 for _ in range(32)]
    in_base_rim = [[False] * 32 for _ in range(32)]

    cx_b, cy_b = 15.5, 24.6
    rx_b, ry_b = 12.6, 3.1

    for y in range(20, 31):
        for x in range(2, 30):
            d = ((x - cx_b) / rx_b) ** 2 + ((y - cy_b) / ry_b) ** 2
            if d <= 1.0:
                in_base_top[y][x] = True

    for y in range(22, 31):
        for x in range(2, 30):
            if not in_base_top[y][x]:
                if (y - 1 >= 24 and in_base_top[y - 1][x]) or (y - 2 >= 24 and in_base_top[y - 2][x]):
                    in_base_rim[y][x] = True

    def in_base(x, y):
        return 0 <= x < 32 and 0 <= y < 32 and (in_base_top[y][x] or in_base_rim[y][x])

    # Soft opaque contact shadow hugging the lower-right and bottom rim of the base
    for y in range(26, 31):
        for x in range(4, 29):
            if not in_base(x, y) and in_base(x, y - 1) and y >= 27:
                if 8 <= x <= 24:
                    put(px, x, y, INK[0])
                elif 6 <= x <= 26:
                    put(px, x, y, INK[1])

    # Paint oval base top plane and vertical front rim
    for y in range(20, 31):
        for x in range(2, 30):
            if not in_base(x, y):
                continue

            is_outer = (
                not in_base(x - 1, y)
                or not in_base(x + 1, y)
                or not in_base(x, y - 1)
                or not in_base(x, y + 1)
            )

            if in_base_rim[y][x]:
                if not in_base(x, y + 1) or not in_base(x - 1, y) or not in_base(x + 1, y):
                    put(px, x, y, C[0])
                else:
                    if x < 10:
                        put(px, x, y, C[3])
                    elif x < 19:
                        put(px, x, y, C[2])
                    else:
                        put(px, x, y, C[1])
            else:
                if is_outer and not in_base_rim[y + 1][x]:
                    put(px, x, y, C[0])
                elif in_base_rim[y + 1][x]:
                    # Crisp front bevel of the 3/4 oval top plane
                    if 6 <= x <= 14:
                        put(px, x, y, C[6])
                    elif x < 20:
                        put(px, x, y, C[5])
                    else:
                        put(px, x, y, C[4])
                else:
                    # Lit maple-cedar top surface with wood grain and cast shadows under shoes
                    if x < 12 and y <= 24:
                        col = C[5]
                    elif x < 20:
                        col = C[4]
                    else:
                        col = C[3]

                    # Subtle horizontal wood grain streaks
                    if (y == 24 and 8 <= x <= 13) or (y == 26 and 15 <= x <= 21):
                        col = C[3] if col == C[4] else C[4]

                    # Cast shadows directly beneath the two hanging ballet shoes
                    if (12 <= x <= 16 and 24 <= y <= 26) or (20 <= x <= 24 and 24 <= y <= 26):
                        col = C[2]
                        if (13 <= x <= 15 or 21 <= x <= 23) and y == 25:
                            col = C[1]

                    put(px, x, y, col)

    # 2. 3D Wooden Crescent Moon Stand (3/4 top-down extrusion: visible top plane + carved front face)
    in_front = [[False] * 32 for _ in range(32)]
    in_top = [[False] * 32 for _ in range(32)]

    for y in range(3, 27):
        for x in range(1, 30):
            od = ((x - 15.7) / 14.0) ** 2 + ((y - 14.3) / 10.8) ** 2
            if y < 14.3:
                ry_in = 7.3
            else:
                ry_in = 9.0 - 0.32 * max(0.0, x - 21.0)
            idist = ((x - 19.0) / 11.8) ** 2 + ((y - 14.3) / ry_in) ** 2
            if od <= 1.0 and idist > 1.0:
                in_front[y][x] = True

    # Ensure crisp, graceful 1px crescent horn tips on upper and lower right
    in_front[8][27] = True
    in_front[8][28] = False
    in_front[20][27] = True
    in_front[19][28] = False

    # Extrude upward in 3/4 view to expose the 3px upper top plane and 2px lower inner top plane
    for y in range(1, 26):
        for x in range(1, 30):
            if not in_front[y][x]:
                depth = 3 if y < 15 else 2
                for dz in range(1, depth + 1):
                    if y + dz < 32 and in_front[y + dz][x]:
                        # Keep horn tips sharp rather than vertically blunted at extreme x >= 27
                        if x >= 27 and dz > 1:
                            continue
                        in_top[y][x] = True
                        break

    def in_cresc(x, y):
        return 0 <= x < 32 and 0 <= y < 32 and (in_front[y][x] or in_top[y][x])

    for y in range(1, 27):
        for x in range(1, 30):
            if not in_cresc(x, y):
                continue

            # Seamless mortise joint where lower crescent merges into the oval wooden base
            if y >= 25 and in_base_top[y][x] and not in_cresc(x, y + 1):
                put(px, x, y, C[1] if 7 <= x <= 18 else C[0])
                continue

            is_outline = (
                not in_cresc(x - 1, y)
                or not in_cresc(x + 1, y)
                or not in_cresc(x, y - 1)
                or not in_cresc(x, y + 1)
            )

            if is_outline:
                # Softer dark-wood joint inside base top, crisp dark ramp outline everywhere else
                if y >= 24 and in_base_top[y][x] and in_cresc(x, y - 1):
                    put(px, x, y, C[1])
                else:
                    put(px, x, y, C[0])
                continue

            if in_top[y][x] and not in_front[y][x]:
                # Upward-facing 3/4 top plane of the wooden crescent moon
                if y < 14:
                    if x <= 13:
                        col = C[6] if in_front[y + 1][x] else C[5]
                    elif x <= 21:
                        col = C[5]
                    else:
                        col = C[4]
                    # Subtle curved grain on top plane
                    if y == 2 and x in (11, 12, 17, 18):
                        col = C[4]
                else:
                    # Inner upward-facing bowl plane of lower crescent curve
                    if x <= 11 or x >= 24:
                        col = C[5]
                    else:
                        col = C[4]
                    # Soft cast shadow from hanging shoes onto lower crescent inner top plane
                    if (12 <= x <= 16) or (20 <= x <= 23):
                        col = C[2] if col == C[4] else C[3]
                put(px, x, y, col)
            else:
                # Front face of the wooden crescent moon
                is_top_bevel = in_top[y - 1][x] and not in_front[y - 1][x]
                is_left_bevel = not in_cresc(x - 2, y) and x <= 7 and 5 <= y <= 21

                if is_top_bevel:
                    if y < 14:
                        col = C[6] if x <= 15 else (C[5] if x <= 22 else C[4])
                    else:
                        if (12 <= x <= 16) or (20 <= x <= 23):
                            col = C[3]
                        else:
                            col = C[5] if x <= 15 else C[4]
                elif is_left_bevel:
                    col = C[5] if y <= 14 else C[4]
                else:
                    # Carved front face volume + wood grain texture
                    if y <= 12 and x <= 13:
                        col = C[4]
                    elif y <= 18 and x <= 9:
                        col = C[3] if (x + y) % 5 != 0 else C[4]
                    elif y < 10:
                        col = C[3] if x <= 21 else C[2]
                    else:
                        col = C[2] if x >= 16 or y >= 23 else C[3]

                    # Subtle vertical/curved wood grain lines on the crescent spine
                    if x == 5 and 9 <= y <= 17 and y % 3 == 0:
                        col = C[2]
                    if not in_cresc(x, y + 2) and y >= 22:
                        col = C[1]

                put(px, x, y, col)

    # Highlight tips inside the two sharp crescent moon horns so they read crisply at 1x
    put(px, 26, 7, C[4])
    put(px, 26, 20, C[4])

    # 3. Two wooden pegs on the upper crescent arch with a pair of pink ballet shoes
    # hanging by their satin ribbons, seen clearly from the side (staggered along the arch)
    draw_hanging_ballet_shoe(px, 11, 9)
    draw_hanging_ballet_shoe(px, 19, 10)

    return img


def verify_sprite(img):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"Expected 32x32 RGBA image, got {img.size} {img.mode}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_sprite()
    verify_sprite(sprite)

    out_path = os.path.join(out_dir, "fa-elven-crescent-clothes-brush-stand.png")
    sprite.save(out_path, "PNG")


if __name__ == "__main__":
    main()