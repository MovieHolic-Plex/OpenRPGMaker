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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(px, x, y, color)


def draw_bread_oven():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    asphalt = RAMPS["asphalt"]
    pavement = RAMPS["pavement"]
    stone = RAMPS["stone"]
    cream = RAMPS["cream"]
    cha = RAMPS["cha"]
    brick = RAMPS["brick"]
    darkwood = RAMPS["darkwood"]
    ink = RAMPS["ink"]
    red = RAMPS["red"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    kuro = RAMPS["kuro"]

    # 1. Ground contact shadow (shifted slightly down-right from top-left light)
    hline(px, 10, 22, 30, asphalt[0])
    for x in (8, 9, 23, 24):
        put(px, x, 30, pavement[0])
    put(px, 6, 29, pavement[0])
    put(px, 7, 29, pavement[0])
    hline(px, 23, 26, 29, asphalt[0])
    put(px, 27, 29, pavement[0])
    hline(px, 26, 28, 28, asphalt[0])
    put(px, 29, 28, pavement[0])
    hline(px, 28, 29, 27, asphalt[0])
    put(px, 30, 27, pavement[0])
    put(px, 29, 26, asphalt[0])
    put(px, 30, 26, pavement[0])
    for y in range(22, 26):
        put(px, 30, y, pavement[0])

    # 2. Stone hearth plinth / masonry base in 3/4 top-down view
    for x in range(2, 30):
        dx = abs(x - 15.5)
        if dx >= 13.0:
            top_y, ledge_y, front_y, bot_y = 20, 22, 24, 25
        elif dx >= 12.0:
            top_y, ledge_y, front_y, bot_y = 19, 23, 25, 26
        elif dx >= 10.0:
            top_y, ledge_y, front_y, bot_y = 19, 24, 26, 27
        elif dx >= 7.0:
            top_y, ledge_y, front_y, bot_y = 19, 25, 27, 28
        else:
            top_y, ledge_y, front_y, bot_y = 19, 25, 28, 29

        if x in (2, 29):
            for y in range(top_y, bot_y + 1):
                put(px, x, y, stone[0])
            continue

        put(px, x, top_y, stone[0])
        put(px, x, bot_y, stone[0])

        # Horizontal top plane of stone hearth
        for y in range(top_y + 1, ledge_y):
            if x < 10:
                col = stone[5] if x < 6 else stone[4]
            elif x <= 20:
                col = stone[4]
            elif x <= 25:
                col = stone[3]
            else:
                col = stone[2]
            put(px, x, y, col)

        # Front bevel edge of hearth shelf
        if x < 11:
            bevel_col = stone[6] if 5 <= x <= 8 else stone[5]
        elif x <= 19:
            bevel_col = cream[3] if 13 <= x <= 18 else cream[2]
        elif x <= 24:
            bevel_col = stone[3]
        else:
            bevel_col = stone[2]
        put(px, x, ledge_y, bevel_col)

        # Warm firelight spill onto front hearth apron
        if 12 <= x <= 19 and ledge_y - 1 >= top_y + 1:
            put(px, x, ledge_y - 1, cream[3] if 14 <= x <= 17 else cream[2])

        # Vertical front face of cut stone blocks
        for y in range(ledge_y + 1, front_y + 1):
            if x < 10:
                col = stone[3]
            elif x <= 18:
                col = stone[3] if y == ledge_y + 1 else stone[2]
            elif x <= 23:
                col = stone[2]
            else:
                col = stone[1]
            put(px, x, y, col)

        # Chiseled mortar joints between stone blocks
        if x in (6, 11, 16, 21, 25):
            seam_col = stone[1] if x < 21 else stone[0]
            for y in range(ledge_y + 1, front_y + 1):
                put(px, x, y, seam_col)
        elif x in (7, 12, 17, 22) and ledge_y + 1 <= front_y:
            put(px, x, ledge_y + 1, stone[4] if x < 18 else stone[3])

    # 3. Squat clay dome body (cha ramp, 3/4 top-down volume & earthen texture)
    dome_spans = {
        6: (11, 20),
        7: (9, 22),
        8: (7, 24),
        9: (6, 25),
        10: (5, 26),
        11: (4, 27),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (5, 26),
        22: (7, 24),
        23: (9, 22),
    }

    dome_cells = set()
    for y, (x1, x2) in dome_spans.items():
        for x in range(x1, x2 + 1):
            dome_cells.add((x, y))

    interior_shades = {}
    for (x, y) in sorted(dome_cells):
        is_top_or_side_edge = (
            (x - 1, y) not in dome_cells
            or (x + 1, y) not in dome_cells
            or (x, y - 1) not in dome_cells
        )
        is_bottom_edge = (x, y + 1) not in dome_cells

        if is_top_or_side_edge and y <= 19:
            put(px, x, y, cha[0])
        elif is_bottom_edge and y >= 19:
            put(px, x, y, cha[1] if x <= 13 else cha[0])
        else:
            ux = (x - 10.5) / 13.5
            uy = (y - 10.0) / 10.2
            d = math.hypot(ux, uy)
            if d < 0.19:
                idx = 7
            elif d < 0.42:
                idx = 6
            elif d < 0.68:
                idx = 5
            elif d < 0.92:
                idx = 4
            elif d < 1.15:
                idx = 3
            elif d < 1.38:
                idx = 2
            else:
                idx = 1

            # Subtle reflected bounce light from stone rim on far lower-right
            if x == 27 and 16 <= y <= 18:
                idx = 2

            interior_shades[(x, y)] = idx
            put(px, x, y, cha[idx])

    # Curved 3/4 earthen clay trowel seams and handmade cob texture
    for x in range(5, 27):
        norm = max(0.0, 1.0 - ((x - 15.5) / 12.5) ** 2)
        yc1 = int(round(10.2 + 2.2 * math.sqrt(norm)))
        if (x, yc1) in interior_shades and x not in (11, 12, 18, 19):
            base = interior_shades[(x, yc1)]
            put(px, x, yc1, cha[max(2 if x < 18 else 1, base - 1)])
            if x < 16 and (x, yc1 + 1) in interior_shades:
                b2 = interior_shades[(x, yc1 + 1)]
                put(px, x, yc1 + 1, cha[min(7, b2 + 1)])

        yc2 = int(round(15.0 + 2.6 * math.sqrt(norm)))
        if (x, yc2) in interior_shades and x not in (8, 15, 22):
            base = interior_shades[(x, yc2)]
            put(px, x, yc2, cha[max(2 if x < 18 else 1, base - 1)])

    # Small cob surface dimples
    for (tx, ty, delta) in [(7, 14, -1), (8, 15, 1), (22, 11, -1), (24, 15, -1), (6, 18, -1)]:
        if (tx, ty) in interior_shades:
            b = interior_shades[(tx, ty)]
            put(px, tx, ty, cha[max(1, min(7, b + delta))])

    # 4. Projecting front clay/brick arch portal & dark arched opening with orange fire
    # Crease & 3/4 top surface of projecting arch hood
    hline(px, 12, 15, 12, cha[3])
    hline(px, 16, 19, 12, cha[2])

    put(px, 10, 13, cha[2])
    hline(px, 11, 13, 13, cha[6])
    hline(px, 14, 16, 13, cha[5])
    hline(px, 17, 19, 13, cha[4])
    put(px, 20, 13, cha[2])
    put(px, 21, 13, cha[1])

    # Upper brick voussoir arch brow (y = 14)
    row14 = {
        9: brick[2], 10: brick[5], 11: brick[5], 12: brick[2],
        13: brick[6], 14: brick[6], 15: brick[5], 16: brick[4],
        17: brick[1], 18: brick[4], 19: brick[3], 20: brick[3],
        21: brick[2], 22: brick[0],
    }
    for x, col in row14.items():
        put(px, x, 14, col)

    # Row 15: arch shoulders + dark arch crown (14..17)
    row15 = {
        9: brick[1], 10: brick[5], 11: brick[5], 12: brick[4], 13: brick[3],
        14: darkwood[0], 15: darkwood[0], 16: darkwood[0], 17: darkwood[0],
        18: brick[2], 19: brick[3], 20: brick[3], 21: brick[2], 22: brick[0],
        23: cha[1],
    }
    for x, col in row15.items():
        put(px, x, 15, col)

    # Row 16: wider dark arch vault (12..19)
    row16 = {
        8: brick[1], 9: brick[5], 10: brick[2], 11: brick[3],
        20: brick[1], 21: brick[1], 22: brick[2], 23: brick[0],
        24: cha[1],
    }
    for x, col in row16.items():
        put(px, x, 16, col)
    hline(px, 12, 19, 16, darkwood[0])

    # Row 17: full-width dark arch vault (11..20)
    row17 = {
        8: brick[1], 9: brick[5], 10: brick[4],
        20: brick[0], 21: brick[3], 22: brick[2], 23: brick[0],
        24: cha[1],
    }
    for x, col in row17.items():
        put(px, x, 17, col)
    hline(px, 11, 19, 17, darkwood[0])

    # Rows 18..24: left & right brick arch jambs + cast shadow on right dome wall
    for y in range(18, 25):
        put(px, 8, y, brick[0] if y == 24 else brick[1])
        put(px, 23, y, brick[0])
        if y <= 21:
            put(px, 24, y, cha[1])

        if y in (18, 21):
            put(px, 9, y, brick[2])
            put(px, 10, y, brick[2])
            put(px, 21, y, brick[1])
            put(px, 22, y, brick[1])
        elif y == 24:
            put(px, 9, y, brick[1])
            put(px, 10, y, brick[1])
            put(px, 21, y, brick[0])
            put(px, 22, y, brick[0])
        else:
            put(px, 9, y, brick[5] if y in (19, 22) else brick[4])
            put(px, 10, y, brick[5] if y >= 22 else brick[4])
            put(px, 21, y, brick[4] if y >= 22 else brick[2])
            put(px, 22, y, brick[3] if y in (19, 22) else brick[2])

        # Default dark interior fill before drawing flames
        hline(px, 11, 19, y, darkwood[0] if y <= 19 else ink[0])
        # 3/4 inner right brick jamb catching firelight
        if y in (18, 19):
            put(px, 20, y, brick[0] if y == 18 else orange[0])
        elif y in (20, 21):
            put(px, 20, y, orange[1])
        elif y in (22, 23):
            put(px, 20, y, orange[2])
        else:
            put(px, 20, y, brick[1])

    # Vivid orange fire & glowing coals inside the dark arched chamber
    fire_pixels = {
        18: {15: orange[1]},
        19: {13: orange[0], 15: orange[3], 16: red[2]},
        20: {
            13: red[3], 14: orange[2], 15: orange[4],
            16: orange[3], 17: orange[2], 18: orange[0],
        },
        21: {
            12: orange[0], 13: orange[3], 14: orange[4],
            15: orange[5], 16: orange[4], 17: orange[3], 18: red[2],
        },
        22: {
            12: orange[1], 13: orange[3], 14: orange[5],
            15: yellow[5], 16: yellow[4], 17: orange[4],
            18: orange[3], 19: orange[0],
        },
        23: {
            12: red[1], 13: orange[2], 14: orange[4],
            15: yellow[4], 16: orange[5], 17: orange[4],
            18: orange[2], 19: red[1],
        },
        24: {
            11: darkwood[1], 12: orange[0], 13: red[2],
            14: orange[2], 15: orange[3], 16: red[2],
            17: orange[2], 18: red[1], 19: orange[0],
        },
    }
    for y, cols in fire_pixels.items():
        for x, col in cols.items():
            put(px, x, y, col)

    # 5. Short iron chimney pipe centered on top of the dome (no smoke plume)
    # Molded clay collar seating the pipe into the upper dome (y = 8..9)
    collar = {
        (12, 8): cha[5], (13, 8): cha[6], (18, 8): cha[2], (19, 8): cha[1],
        (13, 9): cha[6], (14, 9): cha[5], (15, 9): cha[5],
        (16, 9): cha[3], (17, 9): cha[3], (18, 9): cha[2],
        (19, 7): cha[2], (20, 8): cha[2], (19, 9): cha[2],
    }
    for (x, y), col in collar.items():
        put(px, x, y, col)

    # Top elliptical rim & dark hollow bore of pipe (y = 2..4)
    hline(px, 14, 17, 2, kuro[0])

    put(px, 13, 3, kuro[0])
    put(px, 14, 3, kuro[4])
    put(px, 15, 3, darkwood[0])
    put(px, 16, 3, darkwood[0])
    put(px, 17, 3, kuro[2])
    put(px, 18, 3, kuro[0])

    put(px, 13, 4, kuro[0])
    put(px, 14, 4, kuro[6])
    put(px, 15, 4, kuro[5])
    put(px, 16, 4, kuro[4])
    put(px, 17, 4, kuro[2])
    put(px, 18, 4, kuro[0])

    # Short vertical pipe shaft (y = 5..7) + curved base seam (y = 8)
    for y in range(5, 8):
        put(px, 13, y, kuro[0])
        put(px, 14, y, kuro[5] if y < 7 else kuro[4])
        put(px, 15, y, kuro[4] if y == 5 else kuro[3])
        put(px, 16, y, kuro[2])
        put(px, 17, y, kuro[1])
        put(px, 18, y, kuro[0])

    put(px, 14, 8, kuro[3])
    put(px, 15, 8, kuro[2])
    put(px, 16, 8, kuro[1])
    put(px, 17, 8, kuro[0])

    return img


def validate_image(img, expected_size=(32, 32)):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Output directory must be passed as sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite_id = "fa-camp-horseshoe-bread-oven"
    img = draw_bread_oven()
    validate_image(img, (32, 32))
    out_path = os.path.join(out_dir, f"{sprite_id}.png")
    img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()