import math
import os
import pathlib
import random
import sys
from PIL import Image

random.seed(42)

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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def c(ramp, idx):
    return RAMPS[ramp][idx]


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def draw_snowbound_butterfly_net():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque soft contact shadow beneath snow drift
    for x in range(3, 28):
        shade = c("tile", 1) if 5 <= x <= 25 else c("tile", 2)
        put(img, x, 30, shade)
    put(img, 3, 29, c("tile", 2))
    put(img, 27, 29, c("tile", 2))

    # 2. 3/4 Top-down packed snow drift base (top plane + shaded front face)
    snow_spans = {
        2: (25, 27),
        3: (23, 28),
        4: (22, 29),
        5: (21, 29),
        6: (21, 29),
        7: (20, 29),
        8: (20, 29),
        9: (20, 29),
        10: (20, 29),
        11: (20, 29),
        12: (20, 29),
        13: (20, 29),
        14: (21, 29),
        15: (21, 29),
        16: (21, 29),
        17: (21, 29),
        18: (21, 29),
        19: (22, 29),
        20: (22, 29),
        21: (22, 29),
        22: (22, 29),
        23: (22, 29),
        24: (22, 29),
        25: (23, 29),
        26: (23, 28),
        27: (24, 28),
        28: (25, 27),
    }
    snow_mask = set()
    for x, (y0, y1) in snow_spans.items():
        for y in range(y0, y1 + 1):
            snow_mask.add((x, y))

    for (x, y) in snow_mask:
        if is_boundary(snow_mask, x, y):
            put(img, x, y, c("coolwhite", 0))
            continue
        y0, y1 = snow_spans[x]
        crest = y0 + 4  # top plane ~44% of drift height
        if y <= crest:
            # Top plane of snow mound, lit from top-left
            if x <= 14 and y <= y0 + 2:
                col = c("white", 6)
            elif x <= 21 and y <= y0 + 3:
                col = c("coolwhite", 5)
            else:
                col = c("coolwhite", 4)
            # Cast shadow from handle and hanging net cone onto snow top plane
            if 9 <= x <= 13 and y in (22, 23):
                col = c("coolwhite", 2)
            elif 14 <= x <= 24 and y in (y0 + 2, y0 + 3):
                col = c("coolwhite", 2) if 15 <= x <= 21 and y == y0 + 2 else c("coolwhite", 3)
            put(img, x, y, col)
        else:
            # Shaded front face of snow drift
            if y == crest + 1 and x < 18:
                col = c("coolwhite", 4)
            elif y >= y1 - 1 and x >= 15:
                col = c("coolwhite", 1)
            elif x >= 20 or y == y1 - 1:
                col = c("coolwhite", 2)
            else:
                col = c("coolwhite", 3)
            put(img, x, y, col)

    # Crisp snow ridge highlight along front crest of the top plane
    for x in range(5, 19):
        y_crest = snow_spans[x][0] + 4
        if (x, y_crest) in snow_mask and not (10 <= x <= 22 and y_crest == snow_spans[x][0] + 2):
            if x < 13:
                put(img, x, y_crest, c("white", 6))

    # 3. Long tilted wooden butterfly-net handle planted upright in snow drift
    # Rises cleanly from y=24 (planted inside snow top plane) to y=14, ferrule at y=12..13
    handle_rows = {
        24: 6,
        23: 6,
        22: 6,
        21: 7,
        20: 7,
        19: 7,
        18: 8,
        17: 8,
        16: 8,
        15: 9,
        14: 9,
    }
    for y, x0 in handle_rows.items():
        put(img, x0, y, c("wood", 0))
        put(img, x0 + 1, y, c("wood", 6) if y % 3 != 0 else c("cedar", 5))
        put(img, x0 + 2, y, c("wood", 4) if y < 20 else c("wood", 3))
        put(img, x0 + 3, y, c("wood", 0))

    # Packed snow collar hugging the base of the handle where it enters the snow
    put(img, 5, 24, c("coolwhite", 3))
    put(img, 6, 24, c("white", 6))
    put(img, 7, 24, c("white", 6))
    put(img, 8, 24, c("coolwhite", 5))
    put(img, 9, 24, c("coolwhite", 3))
    put(img, 10, 24, c("coolwhite", 2))

    # Steel ferrule joining handle to wooden hoop (y=12..13)
    put(img, 9, 13, c("steel", 0))
    put(img, 10, 13, c("steel", 5))
    put(img, 11, 13, c("steel", 3))
    put(img, 12, 13, c("steel", 0))

    put(img, 10, 12, c("steel", 0))
    put(img, 11, 12, c("steel", 6))
    put(img, 12, 12, c("steel", 4))
    put(img, 13, 12, c("steel", 0))

    # 4. Soft conical blue mesh bag hanging sideways/downward from the hoop (x=11..29)
    cone_spans = {
        11: (3, 10),
        12: (3, 10),
        13: (2, 11),
        14: (2, 12),
        15: (3, 12),
        16: (4, 13),
        17: (4, 13),
        18: (5, 13),
        19: (6, 14),
        20: (7, 14),
        21: (7, 14),
        22: (8, 14),
        23: (9, 15),
        24: (10, 15),
        25: (11, 15),
        26: (12, 16),
        27: (13, 16),
        28: (13, 16),
        29: (14, 15),
    }
    cone_mask = set()
    for x, (y0, y1) in cone_spans.items():
        for y in range(y0, y1 + 1):
            cone_mask.add((x, y))

    for (x, y) in cone_mask:
        if x >= 14 and is_boundary(cone_mask, x, y):
            put(img, x, y, c("blue", 0))
            continue
        y0, y1 = cone_spans[x]
        is_thread = ((x + y) % 2 == 0)
        if x <= 13:
            # Recessed mouth of the mesh pocket seen inside the hoop
            if y <= y0 + 1:
                col = c("blue", 1)
            else:
                col = c("blue", 3) if is_thread else c("blue", 1)
            put(img, x, y, col)
        else:
            denom = max(1, (y1 - 1) - (y0 + 1))
            t = (y - (y0 + 1)) / denom
            # 3/4 top-lit plane of the soft hanging cone vs woven mid-body vs shaded belly
            if t <= 0.32:
                if y == y0 + 1 and x in (15, 17, 19, 21) and is_thread:
                    col = c("coolwhite", 4)
                else:
                    col = c("blue", 5) if is_thread else c("blue", 4)
            elif t <= 0.68:
                col = c("blue", 4) if is_thread else c("blue", 2)
            else:
                col = c("blue", 2) if is_thread else c("blue", 1)
            put(img, x, y, col)

    # 5. Round/oval wooden hoop seen in 3/4 side perspective (x=8..15, y=1..11)
    hoop_pixels = [
        # Top cap
        (11, 1, c("wood", 0)), (12, 1, c("wood", 0)), (13, 1, c("wood", 0)),
        (10, 2, c("wood", 0)), (11, 2, c("cedar", 6)), (12, 2, c("cedar", 5)), (13, 2, c("wood", 5)), (14, 2, c("wood", 0)),
        # Row 3
        (9, 3, c("wood", 0)), (10, 3, c("cedar", 6)), (11, 3, c("wood", 5)),
        (13, 3, c("wood", 5)), (14, 3, c("wood", 4)), (15, 3, c("wood", 0)),
        # Far-left rim & near-right rim (rows 4..9) leaving narrow 3/4 opening at x=10..12
        (9, 4, c("wood", 0)), (10, 4, c("cedar", 5)),
        (13, 4, c("wood", 1)), (14, 4, c("wood", 5)), (15, 4, c("wood", 0)),

        (8, 5, c("wood", 0)), (9, 5, c("wood", 6)),
        (13, 5, c("wood", 1)), (14, 5, c("wood", 5)), (15, 5, c("wood", 0)),

        (8, 6, c("wood", 0)), (9, 6, c("wood", 6)),
        (13, 6, c("wood", 1)), (14, 6, c("wood", 5)), (15, 6, c("wood", 0)),

        (8, 7, c("wood", 0)), (9, 7, c("wood", 6)),
        (13, 7, c("wood", 1)), (14, 7, c("wood", 4)), (15, 7, c("wood", 0)),

        (8, 8, c("wood", 0)), (9, 8, c("wood", 5)),
        (12, 8, c("wood", 1)), (13, 8, c("wood", 5)), (14, 8, c("wood", 3)), (15, 8, c("wood", 0)),

        (8, 9, c("wood", 0)), (9, 9, c("wood", 5)),
        (12, 9, c("wood", 1)), (13, 9, c("wood", 4)), (14, 9, c("wood", 0)),

        (8, 10, c("wood", 0)), (9, 10, c("wood", 5)),
        (12, 10, c("wood", 1)), (13, 10, c("wood", 4)), (14, 10, c("wood", 0)),

        # Bottom cradle joining ferrule
        (9, 11, c("wood", 0)), (10, 11, c("wood", 5)), (11, 11, c("wood", 4)),
        (12, 11, c("wood", 3)), (13, 11, c("wood", 0)),
    ]
    for x, y, col in hoop_pixels:
        put(img, x, y, col)

    # 6. White snow ridge weighing down the lower inner/outer rim of the hoop
    snow_rim = [
        (10, 9, c("white", 6)), (11, 9, c("coolwhite", 5)),
        (10, 10, c("coolwhite", 5)), (11, 10, c("coolwhite", 3)),
        (14, 11, c("white", 6)), (15, 11, c("coolwhite", 5)),
        (14, 12, c("coolwhite", 3)), (15, 12, c("coolwhite", 4)), (16, 12, c("coolwhite", 3)),
    ]
    for x, y, col in snow_rim:
        put(img, x, y, col)

    return img


def draw_ice_harp_seal():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the rectangular ice plinth
    for x in range(3, 29):
        put(img, x, 30, c("tile", 0) if 5 <= x <= 26 else c("tile", 1))
    put(img, 2, 29, c("tile", 1))
    put(img, 29, 29, c("tile", 1))

    # 2. Rectangular 3/4 top-down ice block plinth (x=2..29, y=17..29)
    # Top plane: y=17..21 (~39% of plinth height), Turquoise bevel: y=22..24, Front face: y=25..28
    plinth_mask = set()
    for x in range(2, 30):
        for y in range(17, 30):
            if (x in (2, 29)) and (y in (17, 29)):
                continue
            plinth_mask.add((x, y))

    for (x, y) in plinth_mask:
        if is_boundary(plinth_mask, x, y):
            # Deep turquoise/glass outline matching material sections
            if 22 <= y <= 24:
                put(img, x, y, c("teal", 0))
            else:
                put(img, x, y, c("glass", 0))
            continue

        if y <= 21:
            # 3/4 Top plane of ice block
            if x <= 10 or y == 18:
                col = c("glass", 6)
            elif x <= 22:
                col = c("coolwhite", 4) if (x + y) % 7 == 0 else c("glass", 6)
            else:
                col = c("glass", 5)
            # Specular left-top glint streaks on ice top plane
            if (x in (4, 5) and y in (19, 20)) or (x + y == 25 and 5 <= x <= 8):
                col = c("white", 6)
            put(img, x, y, col)
        elif y == 22:
            # Crisp upper ridge of the front turquoise bevel
            if x <= 15:
                col = c("white", 6)
            elif x <= 24:
                col = c("teal", 5)
            else:
                col = c("teal", 4)
            put(img, x, y, col)
        elif y == 23:
            # Deep turquoise front bevel (upper facet)
            if (x in (7, 8, 17)):
                col = c("teal", 5)
            elif x <= 14:
                col = c("teal", 4)
            elif x <= 23:
                col = c("teal", 3)
            else:
                col = c("teal", 2)
            put(img, x, y, col)
        elif y == 24:
            # Deep turquoise front bevel (lower deep facet)
            if x <= 11:
                col = c("teal", 2)
            elif x <= 22:
                col = c("teal", 1)
            else:
                col = c("teal", 0)
            if x in (6, 16):
                col = c("teal", 3)
            put(img, x, y, col)
        else:
            # Vertical translucent crystal front face (y=25..28)
            if x <= 9:
                col = c("glass", 4)
            elif x <= 19:
                col = c("glass", 3)
            elif x <= 25:
                col = c("glass", 2)
            else:
                col = c("glass", 1)

            # Diagonal crystalline refraction streaks across front face
            diag = x + y
            if diag in (32, 33, 42):
                col = c("glass", 5) if x < 20 else c("glass", 4)
            elif diag == 31:
                col = c("glass", 6)
            elif diag in (36, 46):
                col = c("teal", 2)

            # Subtle inner turquoise bottom bounce at y=28
            if y == 28 and 4 <= x <= 24:
                col = c("teal", 2) if x <= 14 else c("teal", 1)
            put(img, x, y, col)

    # Ambient occlusion / translucent cast shadow of seal on the ice plinth top plane
    for x in range(8, 27):
        for y in (19, 20):
            if (x, y) in plinth_mask and not is_boundary(plinth_mask, x, y):
                put(img, x, y, c("teal", 2) if y == 19 else c("glass", 4))

    # 3. Far-side front flipper resting forward-left on the ice plinth top plane
    far_front = {
        (4, 18), (5, 17), (5, 18), (5, 19),
        (6, 17), (6, 18), (6, 19),
        (7, 17), (7, 18), (7, 19),
        (8, 17), (8, 18), (8, 19),
        (9, 17), (9, 18),
    }
    for (x, y) in far_front:
        if is_boundary(far_front, x, y) and x < 9:
            put(img, x, y, c("glass", 0))
        else:
            put(img, x, y, c("glass", 5) if y == 18 and x <= 6 else c("glass", 4))

    # 4. Far (upper) hind flipper fanning out behind the tail
    far_hind = {
        (24, 12), (24, 13), (24, 14),
        (25, 11), (25, 12), (25, 13), (25, 14),
        (26, 11), (26, 12), (26, 13), (26, 14),
        (27, 11), (27, 12), (27, 13), (27, 14),
        (28, 12), (28, 13),
    }
    for (x, y) in far_hind:
        if is_boundary(far_hind, x, y) and x > 24:
            put(img, x, y, c("glass", 0))
        else:
            put(img, x, y, c("glass", 5) if y <= 12 else c("glass", 4))

    # 5. Main Clear Blue Ice Harp Seal Sculpture (lying on belly, head raised left, rounded torso)
    seal_spans = {
        4: (7, 9),     # protruding snout tip
        5: (6, 10),    # short seal muzzle
        6: (5, 10),    # forehead step & tucked chin
        7: (4, 11),    # cranium & jaw
        8: (3, 14),    # raised head crown & throat
        9: (3, 16),    # head crown & chest curve
        10: (3, 18),   # back of crown & lower chest on ice
        11: (4, 19),   # back of head & belly on ice
        12: (6, 19),   # nape of neck
        13: (8, 19),   # arched neck saddle
        14: (8, 19),   # front shoulder
        15: (7, 19),   # plump rounded seal back
        16: (7, 19),
        17: (7, 19),
        18: (8, 19),
        19: (8, 19),
        20: (9, 19),
        21: (10, 19),
        22: (11, 18),  # tapering hindquarters
        23: (12, 18),
        24: (13, 17),  # tail base
        25: (14, 17),
    }
    seal_mask = set()
    for x, (y0, y1) in seal_spans.items():
        for y in range(y0, y1 + 1):
            seal_mask.add((x, y))

    for (x, y) in seal_mask:
        if is_boundary(seal_mask, x, y):
            put(img, x, y, c("glass", 0))
            continue

        y0, y1 = seal_spans[x]
        denom = max(1, (y1 - 1) - (y0 + 1))
        t = (y - (y0 + 1)) / denom

        # 3/4 Dorsal top-lit ice plane, translucent mid-body facets, & plinth turquoise bounce light
        if y <= y0 + 1 and x <= 20:
            col = c("white", 6) if x in (6, 8, 9, 10, 15, 16, 17) else c("glass", 6)
        elif t <= 0.34:
            col = c("glass", 6) if x <= 19 else c("glass", 5)
        elif t <= 0.65:
            if (x + y) in (24, 29) and x >= 11:
                col = c("glass", 6)  # internal carved crystal highlight facet
            else:
                col = c("glass", 5) if x <= 16 else c("glass", 4)
        elif y == y1 - 1 and 11 <= x <= 21:
            # Subsurface turquoise reflection bouncing up from the ice block into the seal's belly
            col = c("teal", 3) if x <= 17 else c("glass", 4)
        else:
            col = c("glass", 3) if x <= 19 else c("glass", 2)

        put(img, x, y, col)

    # Carved ice facial details on the raised seal head (nose, eye with glint, muzzle crease)
    put(img, 4, 7, c("glass", 0))
    put(img, 5, 7, c("glass", 1))
    put(img, 7, 6, c("glass", 0))
    put(img, 7, 7, c("glass", 0))
    put(img, 8, 7, c("glass", 1))
    put(img, 8, 6, c("white", 6))  # icy eye sparkle
    put(img, 6, 8, c("glass", 3))  # subtle carved muzzle dimple

    # 6. Near (foreground) front flipper resting clearly forward-downward on the ice block
    near_front = {
        (13, 15), (14, 15), (15, 15),
        (11, 16), (12, 16), (13, 16), (14, 16), (15, 16),
        (10, 17), (11, 17), (12, 17), (13, 17), (14, 17), (15, 17),
        (9, 18), (10, 18), (11, 18), (12, 18), (13, 18), (14, 18),
        (9, 19), (10, 19), (11, 19), (12, 19), (13, 19),
        (10, 20), (11, 20), (12, 20),
    }
    for (x, y) in near_front:
        if is_boundary(near_front, x, y):
            # Crisp dark-ice separation crease along upper shoulder & outer flipper edge
            if y <= 16 and x >= 13:
                put(img, x, y, c("glass", 2))
            elif y <= 16:
                put(img, x, y, c("glass", 1))
            else:
                put(img, x, y, c("glass", 0))
        else:
            if (x, y) in ((11, 17), (12, 17)):
                put(img, x, y, c("white", 6))
            elif y <= 17:
                put(img, x, y, c("glass", 6))
            elif y == 18:
                put(img, x, y, c("glass", 5))
            else:
                put(img, x, y, c("glass", 3))

    # 7. Near (lower) hind flipper splayed clearly on the right end of the ice plinth
    near_hind = {
        (24, 15), (25, 15), (26, 15), (27, 15),
        (24, 16), (25, 16), (26, 16), (27, 16), (28, 16),
        (24, 17), (25, 17), (26, 17), (27, 17), (28, 17),
        (25, 18), (26, 18), (27, 18), (28, 18),
        (26, 19), (27, 19),
    }
    for (x, y) in near_hind:
        if is_boundary(near_hind, x, y):
            if x == 24 and 15 <= y <= 16:
                put(img, x, y, c("glass", 2))
            elif y == 15 and x <= 26:
                put(img, x, y, c("glass", 1))
            else:
                put(img, x, y, c("glass", 0))
        else:
            if y == 16 and x <= 26:
                put(img, x, y, c("glass", 6))
            elif y <= 17:
                put(img, x, y, c("glass", 5))
            else:
                put(img, x, y, c("glass", 3))

    return img


def validate_image(sprite_id, img, expected_size=(32, 32)):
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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-snowbound-butterfly-net": draw_snowbound_butterfly_net(),
        "fa-ice-harp-seal": draw_ice_harp_seal(),
    }

    for sprite_id, img in sprites.items():
        validate_image(sprite_id, img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()