import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def draw_pedal_boat() -> Image.Image:
    random.seed(42)
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    y_off = -1

    def put(x: int, y: int, color: tuple[int, int, int, int]) -> None:
        yy = y + y_off
        if 0 <= x < w and 0 <= yy < h:
            img.putpixel((x, yy), color)

    def hline(x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            put(x, y, color)

    def vline(x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            put(x, y, color)

    ink = PAL["ink"]
    pavement = PAL["pavement"]
    blue = PAL["blue"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    red = PAL["red"]

    # 1. Ground contact shadow under flat boat hull and rear paddle wheel
    hline(7, 35, 27, pavement[0])
    hline(9, 33, 27, ink[0])
    hline(8, 34, 28, pavement[0])
    hline(11, 31, 28, ink[0])
    hline(14, 29, 29, pavement[0])

    hline(36, 42, 26, pavement[0])
    hline(36, 43, 27, pavement[0])
    hline(37, 41, 27, ink[0])
    hline(37, 41, 28, pavement[0])

    # 2. Far stern outrigger beam and 3D wheel drum depth (behind hull/wheel foreground)
    hline(30, 36, 9, wood[0])
    hline(30, 36, 10, cedar[3])
    hline(30, 36, 11, wood[2])

    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if dx * dx + dy * dy <= 16:
                put(37 + dx, 14 + dy, darkwood[1])
                put(38 + dx, 15 + dy, darkwood[1])

    # 3. Hull contour tables (x = 2..33)
    # y_far: far gunwale top; y_near: near gunwale rail top; y_bot: keel / bottom outline
    hull_geom = {
        2: (13, 14, 15),
        3: (12, 15, 17),
        4: (11, 15, 19),
        5: (10, 16, 21),
        6: (9, 16, 23),
        7: (9, 17, 24),
        8: (8, 17, 25),
        9: (8, 17, 26),
        10: (8, 17, 26),
        11: (8, 17, 26),
        12: (8, 18, 26),
        13: (8, 18, 26),
        14: (8, 18, 26),
        15: (8, 18, 26),
        16: (8, 18, 26),
        17: (8, 18, 26),
        18: (8, 18, 26),
        19: (8, 18, 26),
        20: (8, 18, 26),
        21: (8, 18, 26),
        22: (8, 18, 26),
        23: (8, 18, 26),
        24: (8, 18, 26),
        25: (8, 18, 26),
        26: (8, 18, 26),
        27: (8, 18, 26),
        28: (8, 18, 26),
        29: (8, 17, 26),
        30: (8, 17, 26),
        31: (8, 17, 26),
        32: (9, 17, 25),
        33: (9, 17, 19),
    }

    # Draw far gunwale, foredeck, open recessed cockpit floor, and stern deck
    for x, (yf, yn, _yb) in hull_geom.items():
        put(x, yf, wood[0])
        if x >= 3:
            rail_col = cedar[5] if x < 14 else (cedar[4] if x < 28 else cedar[3])
            put(x, yf + 1, rail_col)

        # Interior / deck span between yf+2 and yn-1
        for y in range(yf + 2, yn):
            # Foredeck bulkhead diagonal: x_bulk = 10 + (y - 10) // 3
            x_bulk = 10 + max(0, (y - 9)) // 3
            if x < x_bulk:
                # Blue painted wooden foredeck (top-left lit)
                if y in (11, 12) and 4 <= x <= 8:
                    put(x, y, blue[5])
                elif y == 13:
                    put(x, y, blue[3])
                elif x <= 8:
                    put(x, y, blue[4])
                else:
                    put(x, y, blue[3])
            elif x == x_bulk:
                # Wooden foredeck coaming edge
                put(x, y, cedar[4] if y < 14 else cedar[3])
            elif x == x_bulk + 1 and x < 29:
                # Drop shadow of foredeck bulkhead into footwell
                put(x, y, blue[1] if y < 13 else wood[0])
            elif x >= 29:
                # Stern housing deck behind backrest
                if x == 29:
                    put(x, y, cedar[3])
                elif y == yf + 2:
                    put(x, y, blue[2])
                elif y == 13:
                    put(x, y, blue[2])
                else:
                    put(x, y, blue[3] if x < 32 else blue[2])
            else:
                # Open cockpit: inner far hull wall (y=10..11) + slatted wooden floor (y=12..17)
                if y == 10:
                    put(x, y, blue[1])
                elif y == 11:
                    put(x, y, blue[2])
                elif y == 12:
                    put(x, y, wood[0])
                elif y == 13:
                    put(x, y, wood[2])
                elif y == 14:
                    put(x, y, wood[1] if x in (15, 20, 25) else wood[3])
                elif y == 15:
                    put(x, y, wood[1])
                elif y == 16:
                    put(x, y, wood[1] if x in (13, 18, 23) else wood[3])
                else:
                    put(x, y, wood[2])

    # Small mooring cleat on the foredeck
    put(6, 12, steel[5])
    put(7, 12, steel[2])
    put(6, 13, steel[1])

    # 4. Pedals, Z-crank, and drive rod in front of the bench seat (x = 13..21, y = 11..17)
    # Drive rod connecting crank axle aft under the bench seat
    hline(16, 22, 15, steel[2])
    hline(17, 22, 16, steel[0])

    # Crank support post
    put(16, 17, steel[0])
    put(16, 16, steel[2])
    put(16, 15, steel[4])
    put(16, 14, steel[5])  # Center crank hub

    # Upper-left (far) crank arm and wooden-tread pedal block
    put(15, 13, steel[6])
    put(15, 14, steel[0])
    put(13, 11, cedar[6])
    put(14, 11, cedar[5])
    put(15, 11, cedar[4])
    put(13, 12, wood[0])
    put(14, 12, cedar[2])
    put(15, 12, steel[5])

    # Lower-right (near) crank arm and wooden-tread pedal block
    put(17, 15, steel[6])
    put(18, 15, cedar[6])
    put(19, 15, cedar[5])
    put(20, 15, cedar[4])
    put(18, 16, wood[0])
    put(19, 16, cedar[2])
    put(20, 16, wood[0])

    # 5. Cream bench seat & backrest in 3/4 top-down view (x = 21..30, y = 5..17)
    # Horizontal bench cushion spanning across cockpit width
    seat_rows = {
        10: [(21, cream[0]), (22, cream[5]), (23, cream[5]), (24, cream[5]), (25, cream[4]), (26, cream[3])],
        11: [(21, cream[0]), (22, cream[6]), (23, cream[5]), (24, cream[5]), (25, cream[4]), (26, cream[3])],
        12: [(21, cream[0]), (22, cream[5]), (23, cream[4]), (24, cream[4]), (25, cream[4]), (26, cream[3])],
        # Two-seater quilted divider seam at y=13
        13: [(22, cream[0]), (23, cream[3]), (24, cream[2]), (25, cream[2]), (26, cream[2]), (27, cream[1])],
        14: [(22, cream[0]), (23, cream[6]), (24, cream[5]), (25, cream[5]), (26, cream[4]), (27, cream[3])],
        15: [(22, cream[0]), (23, cream[5]), (24, cream[4]), (25, cream[4]), (26, cream[3]), (27, cream[2])],
        16: [(23, cream[0]), (24, cream[2]), (25, cream[2]), (26, cream[2]), (27, cream[1]), (28, cream[1])],
        17: [(23, wood[0]), (24, wood[2]), (25, wood[2]), (26, wood[2]), (27, wood[1]), (28, wood[0])],
    }
    for y, pixels in seat_rows.items():
        for x, col in pixels:
            put(x, y, col)

    # Upright slightly-reclined cream backrest rising above far gunwale
    backrest_rows = {
        5: [(26, cream[0]), (27, cream[0]), (28, cream[0])],
        6: [(26, cream[0]), (27, cream[6]), (28, cream[6]), (29, cream[0])],
        7: [(26, cream[0]), (27, cream[5]), (28, cream[6]), (29, cream[0])],
        8: [(26, cream[0]), (27, cream[5]), (28, cream[5]), (29, cream[5]), (30, cream[0])],
        9: [(26, cream[0]), (27, cream[3]), (28, cream[3]), (29, cream[3]), (30, cream[0])],
        10: [(26, cream[2]), (27, cream[5]), (28, cream[5]), (29, cream[2]), (30, cream[0])],
        11: [(27, cream[4]), (28, cream[5]), (29, cream[2]), (30, cream[0])],
        12: [(27, cream[4]), (28, cream[4]), (29, cream[2]), (30, cream[0])],
        13: [(27, cream[3]), (28, cream[3]), (29, cream[1]), (30, cream[0])],
        14: [(28, cream[3]), (29, cream[1]), (30, cream[0])],
        15: [(28, cream[2]), (29, cream[1]), (30, cream[0])],
        16: [(28, cream[1]), (29, cream[1]), (30, cream[0])],
    }
    for y, pixels in backrest_rows.items():
        for x, col in pixels:
            put(x, y, col)

    # 6. Near wooden gunwale rub-rail, raked wooden stem post, and blue wooden hull planks
    for x, (_yf, yn, yb) in hull_geom.items():
        # Near cedar gunwale rail top and under-edge
        if x == 2:
            put(x, 13, wood[0])
            put(x, 14, cedar[4])
            put(x, 15, wood[0])
            continue

        rail_top = cedar[6] if x <= 7 else (cedar[5] if x <= 14 else (cedar[4] if x <= 27 else cedar[3]))
        put(x, yn, rail_top)
        if yn + 1 < yb:
            put(x, yn + 1, cedar[1] if x <= 18 else wood[2])

        # Exterior blue painted wooden planks
        for y in range(yn + 2, yb):
            if x >= 32:
                # Recessed stern transom shaded under the paddle wheel
                put(x, y, blue[0] if x == 33 else blue[1])
            elif y <= 20:
                col = blue[4] if x <= 14 else (blue[3] if x <= 27 else blue[2])
                put(x, y, col)
            elif y == 21:
                col = blue[4] if x <= 9 else (blue[3] if x <= 24 else blue[2])
                put(x, y, col)
            elif y == 22:
                # Clinker plank lap seam
                put(x, y, blue[2] if x <= 9 else blue[1])
            elif y == 23:
                if x in (14, 23, 30):
                    put(x, y, blue[1])  # Vertical plank butt joint
                else:
                    put(x, y, blue[3] if x <= 21 else blue[2])
            elif y == 24:
                put(x, y, blue[2] if x <= 18 else blue[1])
            else:
                put(x, y, blue[1])

        # Hull bottom outline (darkest blue ramp shade)
        put(x, yb, blue[0])

    # Raked wooden stem post reinforcing the bow prow (x = 2..8)
    stem_pixels = [
        (2, 13, wood[0]), (2, 14, cedar[4]), (2, 15, wood[0]),
        (3, 15, cedar[5]), (3, 16, cedar[3]), (3, 17, wood[0]),
        (4, 17, cedar[4]), (4, 18, wood[4]), (4, 19, wood[0]),
        (5, 19, wood[4]), (5, 20, wood[3]), (5, 21, wood[0]),
        (6, 21, wood[3]), (6, 22, wood[2]), (6, 23, wood[0]),
        (7, 23, wood[2]), (7, 24, wood[0]),
        (8, 25, blue[0]),
    ]
    for x, y, col in stem_pixels:
        put(x, y, col)

    # 7. Stern paddle wheel at the back (centered at near face cx=39, cy=16) with 8 broad red paddles
    cx, cy = 39, 16

    # Near wheel drum core & steel spokes
    for dx in range(-4, 5):
        for dy in range(-4, 5):
            if dx * dx + dy * dy <= 15:
                put(cx + dx, cy + dy, darkwood[1])

    # Orthogonal & diagonal wheel spokes inside the drum
    for dy in range(-4, 5):
        put(cx, cy + dy, steel[4] if dy < 0 else steel[2])
    for dx in range(-4, 5):
        put(cx + dx, cy, steel[4] if dx < 0 else steel[3])
    for s in (-3, -2, 2, 3):
        put(cx + s, cy + s, steel[2])
        put(cx + s, cy - s, steel[3])

    # Near circular steel wheel rim (radius 5 around (39, 16))
    rim_top_left = [
        (38, 11), (39, 11), (40, 11),
        (36, 12), (37, 12),
        (35, 13), (35, 14),
        (34, 15), (34, 16),
    ]
    rim_mid = [
        (41, 12), (42, 12),
        (43, 13), (43, 14),
        (34, 17), (35, 18),
    ]
    rim_bot_right = [
        (44, 15), (44, 16), (44, 17),
        (43, 18), (43, 19),
        (35, 19), (36, 20), (37, 20),
        (41, 20), (42, 20),
        (38, 21), (39, 21), (40, 21),
    ]
    for x, y in rim_top_left:
        put(x, y, steel[5])
    for x, y in rim_mid:
        put(x, y, steel[4])
    for x, y in rim_bot_right:
        put(x, y, steel[2])

    # 8 broad 3D red paddle blades radiating around the wheel with clear gaps between blades
    paddles = [
        # Blade N (top, brightly lit)
        (36, 5, red[0]), (37, 5, red[0]),
        (35, 6, red[0]), (36, 6, red[5]), (37, 6, red[5]), (38, 6, red[0]),
        (35, 7, red[0]), (36, 7, red[4]), (37, 7, red[5]), (38, 7, red[5]), (39, 7, red[0]),
        (36, 8, red[0]), (37, 8, red[3]), (38, 8, red[4]), (39, 8, red[5]), (40, 8, red[0]),
        (37, 9, red[0]), (38, 9, red[3]), (39, 9, red[4]), (40, 9, red[0]),
        (38, 10, red[2]), (39, 10, red[3]), (40, 10, red[0]),

        # Blade NW (top-left, brightly lit)
        (31, 8, red[0]), (32, 8, red[0]),
        (31, 9, red[0]), (32, 9, red[5]), (33, 9, red[5]), (34, 9, red[0]),
        (31, 10, red[0]), (32, 10, red[4]), (33, 10, red[5]), (34, 10, red[4]), (35, 10, red[0]),
        (32, 11, red[0]), (33, 11, red[2]), (34, 11, red[4]), (35, 11, red[3]),
        (33, 12, red[0]), (34, 12, red[2]), (35, 12, red[3]),

        # Blade NE (top-right)
        (41, 7, red[0]), (42, 7, red[0]),
        (41, 8, red[0]), (42, 8, red[4]), (43, 8, red[5]), (44, 8, red[0]),
        (41, 9, red[0]), (42, 9, red[3]), (43, 9, red[4]), (44, 9, red[4]), (45, 9, red[0]),
        (41, 10, red[2]), (42, 10, red[3]), (43, 10, red[3]), (44, 10, red[2]), (45, 10, red[0]),
        (42, 11, red[2]), (43, 11, red[1]), (44, 11, red[0]),

        # Blade E (rear horizontal blade)
        (44, 13, red[0]), (45, 13, red[0]),
        (43, 14, red[3]), (44, 14, red[4]), (45, 14, red[4]), (46, 14, red[0]),
        (44, 15, red[3]), (45, 15, red[3]), (46, 15, red[0]),
        (44, 16, red[2]), (45, 16, red[1]), (46, 16, red[0]),
        (44, 17, red[0]), (45, 17, red[0]),

        # Blade SE (bottom-right, shaded)
        (43, 19, red[2]), (44, 19, red[0]),
        (42, 20, red[2]), (43, 20, red[3]), (44, 20, red[2]), (45, 20, red[0]),
        (42, 21, red[1]), (43, 21, red[2]), (44, 21, red[1]), (45, 21, red[0]),
        (42, 22, red[0]), (43, 22, red[1]), (44, 22, red[0]),

        # Blade S (bottom, deep shade)
        (36, 21, red[0]), (37, 21, red[2]),
        (36, 22, red[0]), (37, 22, red[2]), (38, 22, red[3]), (39, 22, red[2]), (40, 22, red[0]),
        (36, 23, red[0]), (37, 23, red[1]), (38, 23, red[2]), (39, 23, red[2]), (40, 23, red[0]),
        (37, 24, red[0]), (38, 24, red[1]), (39, 24, red[1]), (40, 24, red[0]),
        (38, 25, red[0]), (39, 25, red[0]),

        # Blade SW (bottom-left inside wheel well)
        (34, 20, red[2]), (35, 20, red[3]),
        (33, 21, red[0]), (34, 21, red[2]), (35, 21, red[1]),
        (33, 22, red[0]), (34, 22, red[1]), (35, 22, red[0]),

        # Blade W (left paddle peeking above stern outrigger arm)
        (32, 13, red[0]), (33, 13, red[0]),
        (31, 14, red[0]), (32, 14, red[4]), (33, 14, red[4]), (34, 14, red[3]),
        (31, 15, red[0]), (32, 15, red[2]), (33, 15, red[3]), (34, 15, red[2]),
    ]
    for x, y, col in paddles:
        put(x, y, col)

    # Near wooden stern outrigger arm clamping the wheel axle hub at (39, 16)
    hline(32, 37, 16, cedar[4])
    hline(32, 37, 17, wood[2])
    hline(33, 37, 18, wood[0])

    # 3x3 steel axle bearing cap at wheel center (39, 16)
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            put(cx + dx, cy + dy, steel[0])
    put(cx, cy - 1, steel[4])
    put(cx - 1, cy, steel[5])
    put(cx + 1, cy, steel[2])
    put(cx, cy + 1, steel[1])
    put(cx, cy, steel[6])

    return img


def verify_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"Non-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_pedal_boat()
    verify_sprite(sprite, (48, 32))
    sprite.save(os.path.join(out_dir, "fa-quayside-pedal-boat.png"), format="PNG")


if __name__ == "__main__":
    main()