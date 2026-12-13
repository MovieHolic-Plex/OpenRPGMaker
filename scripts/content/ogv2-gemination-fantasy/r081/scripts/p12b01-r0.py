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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode/size {img.mode} {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(f"{sprite_id}: color {(r, g, b)} not in locked palette at pixel {idx}")


def draw_stone_pinecone_cradle():
    """Low flat grey stone lying wide on the ground with a shallow dip on top,
    and one brown pinecone lying sideways in the dip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ibushi = RAMPS["ibushi"]
    asphalt = RAMPS["asphalt"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]

    # Column geometry for wide, low flat stone: x -> (y_top, y_front_rim, y_bot)
    stone_cols = {
        1: (16, 18, 21),
        2: (14, 18, 23),
        3: (13, 19, 24),
        4: (12, 19, 25),
        5: (11, 20, 25),
        6: (11, 20, 26),
        7: (10, 20, 26),
        8: (10, 20, 26),
        9: (10, 21, 27),
        10: (9, 21, 27),
        11: (9, 21, 27),
        12: (9, 21, 27),
        13: (10, 21, 27),
        14: (10, 22, 27),
        15: (10, 22, 27),
        16: (10, 22, 27),
        17: (10, 22, 27),
        18: (10, 22, 27),
        19: (9, 21, 27),
        20: (9, 21, 27),
        21: (9, 21, 27),
        22: (10, 21, 27),
        23: (10, 20, 26),
        24: (10, 20, 26),
        25: (11, 20, 26),
        26: (11, 19, 25),
        27: (12, 19, 25),
        28: (13, 18, 24),
        29: (14, 18, 22),
        30: (16, 18, 20),
    }

    stone_mask = set()
    for x, (yt, _, yb) in stone_cols.items():
        for y in range(yt, yb + 1):
            stone_mask.add((x, y))

    # Ground contact shadow beneath the stone (opaque dark ramp colors)
    for x, (_, _, yb) in stone_cols.items():
        if 3 <= x <= 30:
            put(img, x, yb + 1, asphalt[0])
        if 11 <= x <= 28:
            put(img, x, yb + 2, asphalt[1])
    put(img, 30, 21, asphalt[0])
    put(img, 31, 19, asphalt[1])
    put(img, 31, 20, asphalt[1])

    # Stone shading: wide top plane with shallow concave dip + thick front rock face
    dip_cx, dip_cy = 15.5, 15.3
    dip_rx, dip_ry = 8.8, 4.1

    for x, (yt, yrim, yb) in stone_cols.items():
        for y in range(yt, yb + 1):
            is_outline = (
                (x - 1, y) not in stone_mask
                or (x + 1, y) not in stone_mask
                or (x, y - 1) not in stone_mask
                or (x, y + 1) not in stone_mask
            )
            if is_outline:
                put(img, x, y, ibushi[0])
                continue

            if y <= yrim:
                # Top surface of stone
                d2 = ((x - dip_cx) / dip_rx) ** 2 + ((y - dip_cy) / dip_ry) ** 2
                if d2 <= 1.0:
                    # Shallow concave dip: inner top-left slope faces away from light,
                    # inner bottom-right slope faces toward top-left light
                    nx = (dip_cx - x) / dip_rx
                    ny = (dip_cy - y) / dip_ry
                    light = nx * (-0.72) + ny * (-0.68)
                    if light < -0.22:
                        col = ibushi[2]
                    elif light < 0.12:
                        col = ibushi[3]
                    elif light < 0.48:
                        col = ibushi[4]
                    else:
                        col = ibushi[5]
                    put(img, x, y, col)
                else:
                    # Flat stone top surrounding the dip
                    if x < 11:
                        col = ibushi[6]
                    elif x < 22:
                        col = ibushi[5]
                    elif x < 27:
                        col = ibushi[4]
                    else:
                        col = ibushi[3]

                    # Top-left rim highlights
                    if y == yt + 1 and 5 <= x <= 11:
                        col = ibushi[7]
                    # Upper-left lip edge right outside the dip
                    elif 1.0 < d2 <= 1.28 and x < 16 and y < 16:
                        col = ibushi[6]
                    # Front top bevel lip
                    elif y == yrim:
                        if x <= 12:
                            col = ibushi[6]
                        elif x <= 19:
                            col = ibushi[5]
                        elif x <= 25:
                            col = ibushi[4]
                        else:
                            col = ibushi[3]
                    put(img, x, y, col)
            else:
                # Rocky front face with 3 major facets shaded from top-left
                depth = y - yrim
                if x <= 11:
                    if depth <= 2:
                        col = ibushi[4]
                    elif y < yb - 1:
                        col = ibushi[3]
                    else:
                        col = ibushi[2]
                elif x <= 20:
                    if depth == 1:
                        col = ibushi[3]
                    elif y < yb - 1:
                        col = ibushi[2]
                    else:
                        col = ibushi[1]
                else:
                    if depth <= 2 and x <= 25:
                        col = ibushi[2]
                    else:
                        col = ibushi[1]
                put(img, x, y, col)

    # Subtle weathered rock cracks and stone chips on front face and rim
    rock_details = [
        (10, 22, ibushi[5]), (11, 23, ibushi[4]),
        (11, 22, ibushi[1]), (12, 23, ibushi[1]), (12, 24, ibushi[1]), (11, 25, ibushi[1]),
        (20, 22, ibushi[1]), (21, 23, ibushi[1]), (21, 24, ibushi[0]), (22, 25, ibushi[0]),
        (5, 21, ibushi[5]), (6, 21, ibushi[5]), (16, 24, ibushi[3]), (17, 24, ibushi[3]),
        (4, 15, ibushi[7]), (5, 14, ibushi[7]), (25, 15, ibushi[5]),
    ]
    for rx, ry, rcol in rock_details:
        if (rx, ry) in stone_mask:
            put(img, rx, ry, rcol)

    # Cast/contact shadow of the pinecone inside the shallow stone dip
    for x in range(8, 25):
        for y in range(15, 20):
            d2 = ((x - dip_cx) / dip_rx) ** 2 + ((y - dip_cy) / dip_ry) ** 2
            if d2 <= 1.05:
                pdist = ((x - 16.0) / 8.2) ** 2 + ((y - 16.8) / 2.6) ** 2
                if pdist <= 0.72:
                    put(img, x, y, ibushi[0])
                elif pdist <= 1.05:
                    put(img, x, y, ibushi[1])

    # Build sideways brown pinecone on a separate dictionary layer (x, y) -> color
    cone = {}

    # Core solid under-fill so scales interlock with zero gaps
    for x in range(8, 24):
        t = (x - 8) / 15.0
        half_h = 4.3 * math.sin(math.pi * (0.18 + 0.76 * t))
        cy = 13.6 + 0.4 * t
        y0 = int(math.ceil(cy - half_h))
        y1 = int(math.floor(cy + half_h))
        for y in range(y0, y1 + 1):
            cone[(x, y)] = wood[2]

    # Short woody stem nub on the left (blunt base of sideways pinecone)
    for sx, sy, scol in [
        (5, 13, wood[0]), (5, 14, wood[0]),
        (6, 12, wood[0]), (7, 12, wood[0]),
        (6, 13, wood[4]), (7, 13, wood[5]),
        (6, 14, wood[2]), (7, 14, wood[3]),
        (6, 15, wood[0]), (7, 15, wood[0]),
    ]:
        cone[(sx, sy)] = scol

    # Overlapping pinecone scales drawn from right (tapered tip) to left (fat base)
    # Each column staggers vertically so scales form clear diagonal diamond spirals
    scale_columns = [
        (22, [14]),
        (20, [13, 15]),
        (18, [12, 15]),
        (15, [11, 14, 16]),
        (12, [10, 13, 16]),
        (9, [11, 14, 16]),
    ]

    # Tip apex point at right end
    cone[(23, 13)] = wood[3]
    cone[(23, 14)] = cedar[4]
    cone[(23, 15)] = wood[2]
    cone[(24, 14)] = wood[0]

    for sx, sy_list in scale_columns:
        for sy in sy_list:
            # Dark crevice pocket framing the right/under side of this scale
            for dx, dy, ccol in [
                (2, 0, wood[0]),
                (1, -1, wood[1]),
                (1, 1, wood[0]),
                (0, -2, wood[1]),
                (0, 2, wood[0]),
                (-1, -2, wood[1]),
                (-1, 2, wood[1]),
            ]:
                cone[(sx + dx, sy + dy)] = ccol

            # Lighting level of this scale based on top-left light source
            if sy <= 11 and sx <= 18:
                # Top-left sunlit scales
                body = [
                    (-1, -1, wood[5]), (-1, 0, wood[5]), (-1, 1, wood[3]),
                    (0, -1, cedar[5]), (0, 0, cedar[4]), (0, 1, wood[4]),
                    (1, 0, cedar[6]),
                ]
            elif sy <= 14:
                # Mid-lit scales
                body = [
                    (-1, -1, wood[4]), (-1, 0, wood[4]), (-1, 1, wood[2]),
                    (0, -1, cedar[4]), (0, 0, wood[5]), (0, 1, wood[3]),
                    (1, 0, cedar[5]),
                ]
            else:
                # Lower shaded scales resting in the dip
                body = [
                    (-1, -1, wood[3]), (-1, 0, wood[3]), (-1, 1, wood[1]),
                    (0, -1, wood[4]), (0, 0, wood[3]), (0, 1, wood[2]),
                    (1, 0, wood[5]),
                ]
            for dx, dy, bcol in body:
                cone[(sx + dx, sy + dy)] = bcol

    # Enforce 1px darkest-brown (wood[0]) outer outline around the pinecone silhouette
    cone_coords = set(cone.keys())
    for (cx, cy), ccol in list(cone.items()):
        if (
            (cx - 1, cy) not in cone_coords
            or (cx + 1, cy) not in cone_coords
            or (cx, cy - 1) not in cone_coords
            or (cx, cy + 1) not in cone_coords
        ):
            put(img, cx, cy, wood[0])
        else:
            put(img, cx, cy, ccol)

    return img


def draw_giant_acorn_root():
    """Big acorn standing upright on the ground with its textured cap on top,
    and a few short thin cream roots spreading out at its base into a little soil."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    soil = RAMPS["soil"]
    asphalt = RAMPS["asphalt"]
    cha = RAMPS["cha"]
    darkwood = RAMPS["darkwood"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    cream = RAMPS["cream"]

    # 1. Little clumpy soil mound at the base (3/4 oval composed of overlapping clods)
    clods = [
        (15.5, 26.2, 10.5, 3.2),
        (7.5, 26.0, 4.2, 2.2),
        (23.5, 26.2, 4.2, 2.2),
        (11.5, 27.2, 4.5, 2.2),
        (19.5, 27.3, 4.5, 2.2),
        (15.5, 24.5, 7.5, 2.0),
    ]
    soil_mask = set()
    for y in range(21, 31):
        for x in range(2, 30):
            for cx, cy, rx, ry in clods:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    soil_mask.add((x, y))
                    break

    # Ground contact shadow beneath the soil patch
    for (sx, sy) in soil_mask:
        if (sx, sy + 1) not in soil_mask and sy + 1 < 32:
            put(img, sx, sy + 1, asphalt[0])
        if sx >= 16 and (sx + 1, sy + 1) not in soil_mask and sx + 1 < 32 and sy + 1 < 32:
            put(img, sx + 1, sy + 1, asphalt[0])

    # Shade the clumpy soil patch
    for (sx, sy) in soil_mask:
        is_outline = (
            (sx - 1, sy) not in soil_mask
            or (sx + 1, sy) not in soil_mask
            or (sx, sy - 1) not in soil_mask
            or (sx, sy + 1) not in soil_mask
        )
        if is_outline:
            put(img, sx, sy, soil[0])
            continue

        # Deep socket shadow right under the acorn base
        if 10 <= sx <= 21 and 23 <= sy <= 26:
            put(img, sx, sy, soil[0] if sy >= 24 else soil[1])
            continue

        # Top-left lit clods vs bottom-right shaded clods
        light_val = (16.0 - sx) * 0.08 + (26.2 - sy) * 0.35
        if light_val > 0.65:
            col = soil[3]
        elif light_val > 0.0:
            col = soil[2]
        else:
            col = soil[1]
        put(img, sx, sy, col)

    # Soil clod pebble highlights and dark clod crevices
    soil_accents = [
        (6, 25, soil[4]), (7, 25, soil[3]), (9, 24, soil[3]),
        (5, 26, soil[3]), (13, 27, soil[3]), (14, 27, soil[2]),
        (8, 27, soil[1]), (17, 28, soil[1]), (22, 25, soil[2]),
        (24, 27, soil[1]), (25, 26, soil[1]),
    ]
    for ax, ay, acol in soil_accents:
        if (ax, ay) in soil_mask:
            put(img, ax, ay, acol)

    # 2. Upright glossy acorn nut body (y = 10..25)
    # Row bounds (x_left, x_right) tapering naturally toward its base in the soil
    nut_rows = {
        10: (9, 22),
        11: (8, 23),
        12: (7, 24),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (7, 24),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (9, 22),
        21: (9, 22),
        22: (10, 21),
        23: (11, 20),
        24: (12, 19),
        25: (14, 17),
    }
    nut_mask = set()
    for y, (xl, xr) in nut_rows.items():
        for x in range(xl, xr + 1):
            nut_mask.add((x, y))

    # Helper for front rim y of the overhanging cap at column x
    def cap_front_rim(x):
        if x < 5 or x > 26:
            return 10
        u = (x - 15.5) / 10.8
        u = max(-1.0, min(1.0, u))
        return int(round(10.6 + 3.4 * math.sqrt(max(0.0, 1.0 - u * u))))

    for y, (xl, xr) in nut_rows.items():
        half_w = max(1.0, (xr - xl) / 2.0)
        mid_x = (xl + xr) / 2.0
        for x in range(xl, xr + 1):
            is_outline = (
                (x - 1, y) not in nut_mask
                or (x + 1, y) not in nut_mask
                or (x, y - 1) not in nut_mask
                or (x, y + 1) not in nut_mask
            )
            if is_outline:
                put(img, x, y, cha[0])
                continue

            # Cast shadow directly beneath the overhanging cap brim
            rim_y = cap_front_rim(x)
            if y == rim_y + 1:
                put(img, x, y, cha[1] if x >= 15 else cha[2])
                continue
            if y == rim_y + 2 and x >= 18:
                put(img, x, y, cha[2])
                continue

            # 3D rounded nut shading from top-left + subtle vertical oak grain
            nx = (x - mid_x) / half_w
            ny = (y - 16.5) / 8.5
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx * 0.85 + ny * ny * 0.35)))
            dot = nx * (-0.68) + ny * (-0.38) + nz * 0.62

            # Subtle longitudinal nut striation
            if x in (13, 17) and 15 <= y <= 22:
                dot -= 0.07

            if dot > 0.78:
                col = cha[6]
            elif dot > 0.56:
                col = cha[5]
            elif dot > 0.30:
                col = cha[4]
            elif dot > 0.04:
                col = cha[3]
            elif dot > -0.24:
                col = cha[2]
            else:
                # Slight reflected soil bounce light near far-right curve
                col = cha[2] if (x == xr - 1 and 15 <= y <= 20) else cha[1]

            put(img, x, y, col)

    # Crisp glossy specular highlight along the upper-left curve of the nut
    gloss_pixels = [
        (10, 15, cha[7]), (11, 15, cha[6]),
        (10, 16, cha[7]), (11, 16, cha[7]),
        (10, 17, cha[7]), (11, 17, cha[7]),
        (10, 18, cha[7]), (11, 18, cha[6]),
        (10, 19, cha[6]), (11, 19, cha[7]),
        (11, 21, cha[7]),
    ]
    for gx, gy, gcol in gloss_pixels:
        if (gx, gy) in nut_mask:
            put(img, gx, gy, gcol)

    # 3. Short, thin pale roots spreading radially from acorn base into the soil (no curling tail)
    # Darken 1px soil underside next to roots so thin 1px roots read unmistakably at 1x
    root_shadows = [
        (10, 24), (9, 25), (8, 25), (7, 26), (6, 27),
        (13, 25), (12, 26), (11, 27), (10, 28), (12, 28),
        (16, 26), (16, 28), (17, 28),
        (18, 25), (19, 26), (20, 27), (21, 28),
        (20, 24), (21, 25), (22, 25), (23, 26), (24, 27),
    ]
    for sx, sy in root_shadows:
        if (sx, sy) in soil_mask:
            put(img, sx, sy, soil[0])

    short_roots = [
        # Left short thin root (4-5 px)
        (10, 23, cream[5]), (9, 24, cream[4]), (8, 24, cream[4]), (7, 25, cream[3]), (6, 26, cream[2]),
        # Front-left short thin root with tiny 1px fork (4 px)
        (12, 24, cream[6]), (12, 25, cream[5]), (11, 26, cream[4]), (10, 27, cream[3]), (12, 27, cream[3]),
        # Center-front short thin rootlet (3.5 px)
        (15, 25, cream[5]), (15, 26, cream[4]), (16, 27, cream[3]), (16, 28, cream[2]),
        # Front-right short thin root (4 px)
        (18, 24, cream[4]), (19, 25, cream[4]), (20, 26, cream[3]), (21, 27, cream[2]),
        # Right short thin root (4-5 px)
        (20, 23, cream[4]), (21, 24, cream[3]), (22, 24, cream[3]), (23, 25, cream[2]), (24, 26, cream[1]),
    ]
    for rx, ry, rcol in short_roots:
        put(img, rx, ry, rcol)

    # 4. Textured 3/4 top-down acorn cap (cupule) overhanging the nut
    cap_mask = set()
    for x in range(5, 27):
        u = (x - 15.5) / 10.8
        u = max(-1.0, min(1.0, u))
        y_top = int(round(9.2 - 5.2 * math.sqrt(max(0.0, 1.0 - u * u))))
        y_bot = cap_front_rim(x)
        for y in range(y_top, y_bot + 1):
            cap_mask.add((x, y))

    for (cx, cy) in cap_mask:
        is_outline = (
            (cx - 1, cy) not in cap_mask
            or (cx + 1, cy) not in cap_mask
            or (cx, cy - 1) not in cap_mask
            or (cx, cy + 1) not in cap_mask
        )
        if is_outline:
            put(img, cx, cy, darkwood[0])
            continue

        rim_y = cap_front_rim(cx)
        # Rolled lower brim of the acorn cap
        if cy == rim_y - 1:
            if cx < 11:
                put(img, cx, cy, wood[4])
            elif cx < 19:
                put(img, cx, cy, darkwood[4])
            else:
                put(img, cx, cy, darkwood[2])
            continue

        # 3D cap dome normal + woven diamond cupule scale texture
        nx = (cx - 15.5) / 10.5
        ny = (cy - 8.8) / 5.5
        nz = math.sqrt(max(0.1, 1.0 - min(0.95, nx * nx * 0.75 + ny * ny * 0.75)))
        dot = nx * (-0.65) + ny * (-0.58) + nz * 0.50

        # Interlocking bumpy scale pattern across the cap dome
        scale_phase = (cx + (cy % 2) * 2) % 3
        if scale_phase == 0:
            bump = 0.18   # raised scale tip
        elif scale_phase == 1:
            bump = 0.0    # scale body
        else:
            bump = -0.20  # crevice between cap scales

        val = dot + bump
        if val > 0.62:
            col = wood[6]
        elif val > 0.38:
            col = wood[5]
        elif val > 0.16:
            col = wood[4]
        elif val > -0.04:
            col = darkwood[4]
        elif val > -0.24:
            col = darkwood[3]
        elif val > -0.44:
            col = darkwood[2]
        else:
            col = darkwood[1]
        put(img, cx, cy, col)

    # 5. Short woody stem stub centered on the upper dome of the cap (showing 3/4 top cut plane)
    stem_pixels = [
        # Dark seated crease where stem meets cap dome
        (14, 6, darkwood[1]), (15, 6, darkwood[0]), (16, 6, darkwood[0]), (17, 6, darkwood[0]), (18, 6, darkwood[1]),
        # Stem cylinder sides + outline
        (14, 5, darkwood[0]), (15, 5, wood[5]), (16, 5, wood[3]), (17, 5, darkwood[2]), (18, 5, darkwood[0]),
        (14, 4, darkwood[0]), (15, 4, wood[5]), (16, 4, wood[4]), (17, 4, darkwood[2]), (18, 4, darkwood[0]),
        (14, 3, darkwood[0]), (15, 3, wood[6]), (16, 3, wood[4]), (17, 3, darkwood[3]), (18, 3, darkwood[0]),
        # Visible flat top cut plane of stem + top outline
        (14, 2, darkwood[0]), (15, 2, cedar[5]), (16, 2, cedar[4]), (17, 2, wood[5]), (18, 2, darkwood[0]),
        (15, 1, darkwood[0]), (16, 1, darkwood[0]), (17, 1, darkwood[0]),
    ]
    for sx, sy, scol in stem_pixels:
        put(img, sx, sy, scol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-stone-pinecone-cradle": draw_stone_pinecone_cradle(),
        "fa-giant-acorn-root": draw_giant_acorn_root(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()