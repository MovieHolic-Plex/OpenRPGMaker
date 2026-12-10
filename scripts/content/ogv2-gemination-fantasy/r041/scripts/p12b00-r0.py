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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hspan(px, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def draw_iron_tripod_stack():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    _ = ImageDraw.Draw(img)

    kuro = RAMPS["kuro"]
    steel = RAMPS["steel"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    # 1. Soft opaque contact shadows on ground (shifted slightly down-right for top-left light)
    # Central drop shadow under the pot and ring
    hspan(px, 24, 12, 21, pave[1])
    hspan(px, 25, 10, 23, pave[1])
    hspan(px, 25, 12, 21, pave[0])
    hspan(px, 26, 10, 23, pave[1])
    hspan(px, 26, 11, 22, pave[0])
    hspan(px, 26, 14, 19, ink[1])
    hspan(px, 27, 12, 21, pave[1])
    hspan(px, 27, 14, 19, pave[0])

    # Left foot contact shadow pad
    hspan(px, 24, 2, 5, pave[0])
    hspan(px, 25, 1, 6, pave[1])
    hspan(px, 25, 2, 5, ink[0])
    hspan(px, 26, 2, 5, pave[0])

    # Right foot contact shadow pad
    hspan(px, 23, 27, 30, pave[0])
    hspan(px, 24, 27, 30, pave[1])
    hspan(px, 24, 28, 30, ink[0])
    hspan(px, 25, 28, 30, pave[0])

    # Front foot contact shadow pad
    hspan(px, 28, 16, 20, pave[1])
    hspan(px, 29, 15, 21, pave[0])
    hspan(px, 29, 16, 20, ink[0])
    hspan(px, 30, 16, 20, pave[0])
    hspan(px, 30, 17, 19, ink[1])

    # 2. Trivet Left & Right short straight splayed wrought-iron legs (2:1 clean diagonal)
    # Left leg: emerges from left underside of ring and splays straight down-left
    left_leg_rows = [
        (19, [(4, steel[0]), (5, steel[4]), (6, steel[2]), (7, steel[0])]),
        (20, [(3, steel[0]), (4, steel[4]), (5, steel[2]), (6, steel[0])]),
        (21, [(3, steel[0]), (4, steel[3]), (5, steel[1]), (6, steel[0])]),
        (22, [(2, steel[0]), (3, steel[3]), (4, steel[2]), (5, steel[0])]),
        (23, [(2, steel[0]), (3, steel[3]), (4, steel[1]), (5, steel[0])]),
        (24, [(1, steel[0]), (2, steel[2]), (3, steel[1]), (4, steel[0])]),
        (25, [(1, steel[0]), (2, steel[0]), (3, steel[0])]),
    ]
    for y, cols in left_leg_rows:
        for x, c in cols:
            put(px, x, y, c)

    # Right leg: emerges from right underside of ring and splays straight down-right
    right_leg_rows = [
        (18, [(24, steel[0]), (25, steel[2]), (26, steel[3]), (27, steel[0])]),
        (19, [(25, steel[0]), (26, steel[1]), (27, steel[2]), (28, steel[0])]),
        (20, [(25, steel[0]), (26, steel[1]), (27, steel[3]), (28, steel[0])]),
        (21, [(26, steel[0]), (27, steel[1]), (28, steel[2]), (29, steel[0])]),
        (22, [(26, steel[0]), (27, steel[1]), (28, steel[2]), (29, steel[0])]),
        (23, [(27, steel[0]), (28, steel[1]), (29, steel[2]), (30, steel[0])]),
        (24, [(28, steel[0]), (29, steel[0]), (30, steel[0])]),
    ]
    for y, cols in right_leg_rows:
        for x, c in cols:
            put(px, x, y, c)

    # 3. Trivet flat round iron ring (x = 4..27, top flat plane + 2px vertical front rim)
    # Top plane outer horizontal extents per scanline y = 15..22
    ring_top_spans = {
        15: (8, 23),
        16: (6, 25),
        17: (4, 27),
        18: (4, 27),
        19: (5, 26),
        20: (6, 25),
        21: (8, 23),
        22: (11, 20),
    }

    # Fill top flat surface of the iron ring with directional top-left lighting
    for y, (x0, x1) in ring_top_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 13:
                col = steel[4]
            elif x <= 18:
                col = steel[3]
            else:
                col = steel[2]
            # Pot casts a diagonal shadow across the right side of the flat ring top
            if 17 <= y <= 20 and 20 <= x <= 25:
                col = steel[1] if x <= 23 else steel[2]
            put(px, x, y, col)

    # Crisp specular bevel highlights along the front-left / left flat top surface
    for x in range(5, 8):
        put(px, x, 18, steel[5])
    put(px, 6, 19, steel[5])
    put(px, 7, 20, steel[5])
    for x in range(9, 14):
        put(px, x, 21, steel[5])
    for x in range(11, 15):
        put(px, x, 22, steel[4])
    put(px, 12, 22, steel[5])
    put(px, 13, 22, steel[5])

    # Back-outer dark steel[0] outline along the upper visible side arcs of the ring
    put(px, 8, 15, steel[0])
    put(px, 23, 15, steel[0])
    for x in (6, 7, 24, 25):
        put(px, x, 16, steel[0])
    for x in (4, 5, 26, 27):
        put(px, x, 17, steel[0])
    put(px, 4, 18, steel[0])
    put(px, 27, 18, steel[0])

    # Front vertical band edge (1px vertical face + 1px steel[0] bottom outline)
    # Monotonic bottom profile y_bot across x = 4..27: 1,1,2,3,10,3,2,1,1
    front_bot_y = {}
    front_bot_y[4] = 20
    front_bot_y[27] = 20
    front_bot_y[5] = 21
    front_bot_y[26] = 21
    for x in (6, 7):
        front_bot_y[x] = 22
    for x in (24, 25):
        front_bot_y[x] = 22
    for x in (8, 9, 10):
        front_bot_y[x] = 23
    for x in (21, 22, 23):
        front_bot_y[x] = 23
    for x in range(11, 21):
        front_bot_y[x] = 24

    for x, yb in front_bot_y.items():
        # Vertical edge row just above bottom outline
        yv = yb - 1
        if x in (4, 27):
            put(px, x, yv, steel[2] if x < 16 else steel[1])
            put(px, x, yb, steel[0])
        else:
            if x <= 13:
                vcol = steel[2]
            elif x <= 17:
                vcol = steel[2] if x <= 15 else steel[1]
            else:
                vcol = steel[1]
            put(px, x, yv, vcol)
            put(px, x, yb, steel[0])

    # Smooth weld junctions where left & right splayed legs join the ring underside
    put(px, 4, 20, steel[3])
    put(px, 5, 20, steel[2])
    put(px, 27, 20, steel[2])

    # 4. Trivet Front short straight splayed leg (welded cleanly to front edge of ring)
    front_leg_rows = [
        (23, [(15, steel[2]), (16, steel[3]), (17, steel[1]), (18, steel[1])]),
        (24, [(15, steel[0]), (16, steel[3]), (17, steel[2]), (18, steel[0])]),
        (25, [(15, steel[0]), (16, steel[3]), (17, steel[1]), (18, steel[0])]),
        (26, [(15, steel[0]), (16, steel[3]), (17, steel[1]), (18, steel[0])]),
        (27, [(16, steel[0]), (17, steel[3]), (18, steel[1]), (19, steel[0])]),
        (28, [(16, steel[0]), (17, steel[2]), (18, steel[1]), (19, steel[0])]),
        (29, [(16, steel[0]), (17, steel[0]), (18, steel[0]), (19, steel[0])]),
    ]
    for y, cols in front_leg_rows:
        for x, c in cols:
            put(px, x, y, c)

    # 5. Small Black Cast-Iron Cooking Pot sitting squarely on top of the trivet ring
    # 5a. Two side D-loop ear handles (y = 9..13)
    left_handle = [
        (9, [(6, kuro[0]), (7, kuro[0])]),
        (10, [(5, kuro[0]), (6, kuro[5]), (7, kuro[4])]),
        (11, [(5, kuro[0]), (6, kuro[4]), (7, kuro[0])]),
        (12, [(5, kuro[0]), (6, kuro[2]), (7, kuro[1])]),
        (13, [(6, kuro[0]), (7, kuro[0])]),
    ]
    for y, cols in left_handle:
        for x, c in cols:
            put(px, x, y, c)

    right_handle = [
        (9, [(24, kuro[0]), (25, kuro[0])]),
        (10, [(24, kuro[2]), (25, kuro[3]), (26, kuro[0])]),
        (11, [(24, kuro[0]), (25, kuro[2]), (26, kuro[0])]),
        (12, [(24, kuro[1]), (25, kuro[1]), (26, kuro[0])]),
        (13, [(24, kuro[0]), (25, kuro[0])]),
    ]
    for y, cols in right_handle:
        for x, c in cols:
            put(px, x, y, c)

    # 5b. Plump rounded cast-iron pot neck & belly (y = 7..20), sitting down onto ring
    belly_spans = {
        7: (9, 22),
        8: (9, 22),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (9, 22),
        17: (9, 22),
        18: (10, 21),
        19: (11, 20),
        20: (13, 18),
    }

    for y, (x0, x1) in belly_spans.items():
        for x in range(x0, x1 + 1):
            # Material-matched dark cast-iron outline along outer contour & base contact
            if x == x0 or x == x1 or y == 20:
                put(px, x, y, kuro[0])
                continue
            if y == 19 and (x <= 12 or x >= 19):
                put(px, x, y, kuro[0])
                continue
            if y == 18 and (x == 10 or x == 21):
                put(px, x, y, kuro[0])
                continue

            # Spherical/cylindrical shading with top-left light source
            # Distance to specular spot centered near (11.5, 11.5)
            dx = (x - 11.5) / 3.2
            dy = (y - 11.5) / 3.8
            d2 = dx * dx + dy * dy

            if y == 8:
                # Overhang shadow directly below the rolled front rim
                col = kuro[2] if x <= 11 else (kuro[1] if x <= 19 else kuro[0])
            elif d2 <= 0.32:
                col = kuro[5]
            elif d2 <= 1.05:
                col = kuro[4]
            elif x <= 9:
                # Subtle round turn-away near left edge
                col = kuro[2]
            elif x <= 14 and y <= 16:
                col = kuro[3]
            elif x <= 17 and y <= 17:
                col = kuro[2]
            elif y >= 18:
                col = kuro[1] if x >= 15 else kuro[2]
            else:
                col = kuro[1]

            # Deepest core shadow pocket on bottom-right belly
            if x >= 20 and 14 <= y <= 18:
                col = kuro[0] if (x == 21 and y >= 16) else kuro[1]

            put(px, x, y, col)

    # 5c. Open circular rolled cast-iron rim & concave hollow pot interior (y = 1..7)
    # Row 1: top crown outline
    hspan(px, 1, 12, 19, kuro[0])

    # Row 2: back rim top plane
    put(px, 10, 2, kuro[0])
    put(px, 11, 2, kuro[0])
    hspan(px, 2, 12, 14, kuro[5])
    hspan(px, 2, 15, 17, kuro[4])
    hspan(px, 2, 18, 19, kuro[3])
    put(px, 20, 2, kuro[0])
    put(px, 21, 2, kuro[0])

    # Row 3: side rims + inner back rim drop-off edge
    put(px, 9, 3, kuro[0])
    put(px, 10, 3, kuro[5])
    put(px, 11, 3, kuro[4])
    hspan(px, 3, 12, 19, kuro[0])
    put(px, 20, 3, kuro[3])
    put(px, 21, 3, kuro[3])
    put(px, 22, 3, kuro[0])

    # Row 4: hollow interior (dark overhang shadow on inner-left, lit inner-right curve)
    put(px, 8, 4, kuro[0])
    put(px, 9, 4, kuro[6])
    put(px, 10, 4, kuro[4])
    put(px, 11, 4, kuro[0])
    hspan(px, 4, 12, 14, kuro[0])
    hspan(px, 4, 15, 16, kuro[1])
    hspan(px, 4, 17, 19, kuro[2])
    put(px, 20, 4, kuro[3])
    put(px, 21, 4, kuro[0])
    put(px, 22, 4, kuro[3])
    put(px, 23, 4, kuro[0])

    # Row 5: lower half of hollow interior + rolled side rims
    put(px, 8, 5, kuro[0])
    put(px, 9, 5, kuro[5])
    put(px, 10, 5, kuro[4])
    hspan(px, 5, 11, 13, kuro[1])
    hspan(px, 5, 14, 16, kuro[2])
    hspan(px, 5, 17, 18, kuro[2])
    hspan(px, 5, 19, 20, kuro[3])
    put(px, 21, 5, kuro[2])
    put(px, 22, 5, kuro[3])
    put(px, 23, 5, kuro[0])

    # Row 6: upward-facing front rolled rim lip
    put(px, 9, 6, kuro[0])
    put(px, 10, 6, kuro[5])
    put(px, 11, 6, kuro[5])
    put(px, 12, 6, kuro[6])
    put(px, 13, 6, kuro[6])
    put(px, 14, 6, kuro[5])
    hspan(px, 6, 15, 17, kuro[4])
    hspan(px, 6, 18, 20, kuro[3])
    put(px, 21, 6, kuro[2])
    put(px, 22, 6, kuro[0])

    # Row 7: front vertical bevel of rolled lip above the y=8 neck crease
    put(px, 9, 7, kuro[0])
    put(px, 10, 7, kuro[3])
    put(px, 11, 7, kuro[3])
    hspan(px, 7, 12, 15, kuro[3])
    hspan(px, 7, 16, 19, kuro[2])
    put(px, 20, 7, kuro[1])
    put(px, 21, 7, kuro[1])
    put(px, 22, 7, kuro[0])

    return img


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA image, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-iron-tripod-stack": (draw_iron_tripod_stack(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, expected_size=size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()