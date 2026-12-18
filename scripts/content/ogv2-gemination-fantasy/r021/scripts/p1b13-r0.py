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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = set()
RGBA_RAMPS = {}
for ramp_name, shades in PALETTE.items():
    rgba_list = []
    for hx in shades:
        rgb = hex_to_rgb(hx)
        ALLOWED_RGB.add(rgb)
        rgba_list.append((rgb[0], rgb[1], rgb[2], 255))
    RGBA_RAMPS[ramp_name] = rgba_list


def C(ramp, idx):
    return RGBA_RAMPS[ramp][idx]


def put_px(img, x, y, color):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), color)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)


def draw_quad_bezier(img, p0, p1, p2, color, steps=32):
    prev = None
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        x = int(round(mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]))
        y = int(round(mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]))
        if (x, y) != prev:
            put_px(img, x, y, color)
            prev = (x, y)


def is_mask_boundary(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    opaque_pixels = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def draw_cotton_grass():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the broad straw skirt
    fill_ellipse(img, 16.0, 28.5, 12.2, 2.1, C("asphalt", 1))
    fill_ellipse(img, 16.3, 28.6, 10.0, 1.4, C("asphalt", 0))

    # 2. Broad straw-colored skirt at ground level (y=20..29, x=3..28)
    skirt_mask = [[False] * w for _ in range(h)]
    fringe_offsets = [0.0, 0.7, -0.3, 0.6, 0.0, -0.4, 0.7, 0.2, -0.3, 0.6]
    for y in range(20, 30):
        t = max(0.0, (y - 20.0) / 8.0)
        hw = 7.6 + 5.0 * (t ** 0.85)
        for x in range(3, 29):
            if abs(x - 15.5) <= hw:
                dx_norm = min(1.0, abs(x - 15.5) / 12.6)
                y_bot = 26.2 + 2.3 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
                y_bot += fringe_offsets[x % len(fringe_offsets)]
                if y <= int(round(y_bot)):
                    skirt_mask[y][x] = True

    for y in range(20, 30):
        for x in range(w):
            if not skirt_mask[y][x]:
                continue
            if is_mask_boundary(skirt_mask, x, y, w, h) and y >= 21:
                put_px(img, x, y, C("straw", 0))
                continue
            fan_scale = 0.65 + 0.06 * (y - 18)
            strand_pos = (x - 15.5) / fan_scale
            strand_id = int(math.floor(strand_pos))
            frac = strand_pos - math.floor(strand_pos)
            is_groove = frac < 0.24

            if x < 12:
                col = C("straw", 2) if is_groove else (C("straw", 5) if y < 25 and strand_id % 2 == 0 else C("straw", 4))
            elif x <= 19:
                if is_groove:
                    col = C("straw", 1) if y >= 26 else C("straw", 2)
                else:
                    col = C("straw", 4) if (y < 25 and strand_id % 2 == 0) else C("straw", 3)
            else:
                col = C("straw", 0) if (is_groove and y >= 26) else (C("straw", 1) if is_groove else C("straw", 2))
            put_px(img, x, y, col)

    # Notched straw splits along lower skirt edge for fibrous thatch texture
    for sx, sy in ((7, 27), (11, 28), (15, 28), (19, 28), (23, 27)):
        put_px(img, sx, sy, C("straw", 0))
        put_px(img, sx, sy - 1, C("straw", 1))

    # 3. Compact dark olive tussock crown & gathering blades (y=15..23)
    tussock_mask = [[False] * w for _ in range(h)]
    crown_bumps = {10: 1, 11: 1, 14: 1, 15: 1, 18: 1, 19: 1, 21: 1}
    for y in range(14, 24):
        for x in range(7, 25):
            dx = (x - 15.5) / 8.3
            dy = (y - 19.2) / 4.2
            bump = crown_bumps.get(x, 0) * 0.16 if y < 19 else 0.0
            if dx * dx + dy * dy <= 1.0 + bump:
                if y == 23 and (x % 3 == 1):
                    continue
                tussock_mask[y][x] = True

    for y in range(14, 24):
        for x in range(w):
            if not tussock_mask[y][x]:
                continue
            if is_mask_boundary(tussock_mask, x, y, w, h):
                if y >= 22 and (x % 2 == 0) and 9 <= x <= 22:
                    put_px(img, x, y, C("moss", 1))
                else:
                    put_px(img, x, y, C("moss", 0))
                continue

            # 3/4 top plane of tussock (y=15..18) vs front gathering blades (y=19..22)
            if y <= 18:
                if (x + y) % 4 == 0:
                    col = C("foliage", 0)
                elif x < 14:
                    col = C("moss", 4) if (x + y) % 2 == 0 else C("moss", 3)
                elif x <= 18:
                    col = C("moss", 3) if y <= 16 else C("moss", 2)
                else:
                    col = C("moss", 2) if y <= 16 else C("moss", 1)
            else:
                blade_mod = (x + (y // 2)) % 3
                if blade_mod == 0:
                    col = C("moss", 0) if x >= 17 else C("moss", 1)
                elif x < 13:
                    col = C("moss", 3)
                elif x <= 18:
                    col = C("moss", 2)
                else:
                    col = C("moss", 1)
            put_px(img, x, y, col)

    # Interleaving dark olive blades gathering downward into the straw skirt collar
    for bx in (9, 11, 13, 15, 17, 19, 21, 22):
        tip_y = 23 + (bx % 2)
        put_px(img, bx, tip_y - 1, C("moss", 2) if bx < 15 else C("moss", 1))
        put_px(img, bx, tip_y, C("moss", 0))

    # Arching outer dark olive blades for organic tussock silhouette
    left_blades = [
        ((9, 21), (6, 18), (4, 20)),
        ((9, 19), (6, 15), (4, 16)),
        ((11, 17), (8, 13), (6, 14)),
        ((13, 17), (11, 13), (10, 13)),
    ]
    for p0, p1, p2 in left_blades:
        draw_quad_bezier(img, (p0[0], p0[1] + 1), (p1[0], p1[1] + 1), (p2[0], p2[1] + 1), C("moss", 0))
        draw_quad_bezier(img, p0, p1, p2, C("moss", 3))
        put_px(img, p1[0], p1[1], C("moss", 4))
        put_px(img, p2[0], p2[1], C("moss", 0))

    right_blades = [
        ((22, 21), (25, 18), (27, 20)),
        ((22, 19), (25, 15), (27, 16)),
        ((20, 17), (23, 13), (25, 14)),
        ((18, 17), (20, 13), (21, 13)),
    ]
    for p0, p1, p2 in right_blades:
        draw_quad_bezier(img, (p0[0], p0[1] + 1), (p1[0], p1[1] + 1), (p2[0], p2[1] + 1), C("moss", 0))
        draw_quad_bezier(img, p0, p1, p2, C("moss", 2))
        put_px(img, p1[0], p1[1], C("moss", 3))
        put_px(img, p2[0], p2[1], C("moss", 0))

    # 4. Five slender nodding stems rising from the tussock top plane
    stems = [
        ((13, 17), (12, 8), (9, 3), True),    # to upper-left puff
        ((16, 16), (16, 7), (18, 2), False),  # to top-center-right puff
        ((11, 18), (9, 13), (7, 11), True),   # to mid-left puff
        ((20, 18), (22, 12), (24, 10), False),# to mid-right puff
        ((15, 17), (13, 12), (14, 10), False),# to front-center foreground puff
    ]
    for p0, p1, p2, lean_left in stems:
        sx_off = 1 if lean_left else -1
        draw_quad_bezier(img, (p0[0] + sx_off, p0[1]), (p1[0] + sx_off, p1[1]), p2, C("moss", 0))
        draw_quad_bezier(img, p0, p1, p2, C("moss", 2))
        put_px(img, p0[0], p0[1] - 1, C("moss", 3))

    # 5. Five nodding ivory cotton puffs (strict top-left lighting & ramp[0] outlines)
    puff_palette = {
        "O": C("cream", 0),
        "H": C("white", 6),
        "F": C("cream", 6),
        "L": C("cream", 5),
        "M": C("cream", 4),
        "D": C("cream", 3),
        "S": C("cream", 2),
        "B": C("straw", 0),
        "K": C("straw", 1),
    }

    puff_left = [
        "..OOOO..",
        ".OHHHLB.",
        "OHHFLKDB",
        "OHFLMMSO",
        "OFLMSMSO",
        ".OLOODO.",
        "..O..O..",
    ]

    puff_right = [
        "..OOOO..",
        ".BHHFLO.",
        "BKHFLMMO",
        "OHFLMSDO",
        "OLMSMSDO",
        ".OLOODO.",
        "..O..O..",
    ]

    def stamp_puff(ox, oy, grid):
        for dy, row in enumerate(grid):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put_px(img, ox + dx, oy + dy, puff_palette[ch])

    # Render back-to-front so 3/4 spatial layering reads cleanly
    stamp_puff(17, 1, puff_right)   # Puff 2: top-back-right
    stamp_puff(3, 2, puff_left)     # Puff 1: upper-left
    stamp_puff(23, 9, puff_right)   # Puff 4: mid-right
    stamp_puff(1, 10, puff_left)    # Puff 3: mid-left
    stamp_puff(13, 9, puff_right)   # Puff 5: front-center nodding above tussock

    # Subtle draw rectangle highlight touch on brightest tussock blade tip
    draw.point([(12, 16), (14, 15)], fill=C("moss", 4))

    return img


def draw_split_geode():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Soft contact shadow under the upright geode's broken heel
    fill_ellipse(img, 16.2, 28.6, 11.2, 2.0, C("asphalt", 1))
    fill_ellipse(img, 16.5, 28.7, 9.0, 1.3, C("asphalt", 0))

    # 2. Rough brown geode half: low uneven crown (y=3..9), 3D side rind, and broken heel (y=25..29)
    outer_spans = {
        3: [(15, 19)],
        4: [(9, 12), (14, 21)],
        5: [(8, 23)],
        6: [(7, 24)],
        7: [(6, 25)],
        8: [(5, 26)],
        9: [(5, 26)],
        10: [(4, 27)],
        11: [(4, 27)],
        12: [(4, 27)],
        13: [(4, 27)],
        14: [(4, 27)],
        15: [(4, 26)],
        16: [(4, 26)],
        17: [(4, 27)],
        18: [(4, 27)],
        19: [(5, 26)],
        20: [(5, 26)],
        21: [(5, 26)],
        22: [(5, 26)],
        23: [(5, 26)],
        24: [(5, 25)],
        25: [(5, 26)],
        26: [(4, 26)],
        27: [(5, 26)],
        28: [(6, 25)],
        29: [(8, 23)],
    }

    outer_mask = [[False] * w for _ in range(h)]
    for y, spans in outer_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                outer_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not outer_mask[y][x]:
                continue
            if is_mask_boundary(outer_mask, x, y, w, h):
                put_px(img, x, y, C("soil", 0))
                continue

            # Top plane: low uneven brown rocky crown (y=4..9)
            if y <= 9:
                if y <= 5 and x <= 18:
                    col = C("soil", 5)
                elif x <= 15:
                    col = C("soil", 4) if (x + y) % 4 != 0 else C("soil", 5)
                elif x <= 20:
                    col = C("soil", 3) if y >= 7 else C("soil", 4)
                else:
                    col = C("soil", 2) if y >= 7 else C("soil", 3)
            # Broken heel base (y=25..28)
            elif y >= 25:
                if y == 25 and x <= 13:
                    col = C("soil", 4)
                elif x <= 12:
                    col = C("soil", 3) if y <= 27 else C("soil", 2)
                elif x <= 18:
                    col = C("soil", 2) if (x + y) % 3 != 0 else C("soil", 1)
                else:
                    col = C("soil", 1)
            # Left & right rough rocky rind walls
            else:
                if x <= 7:
                    col = C("soil", 4) if y <= 15 else C("soil", 3)
                elif x >= 24:
                    if y in (15, 16) or x == 26:
                        col = C("soil", 1)
                    else:
                        col = C("soil", 2) if (x + y) % 3 != 0 else C("soil", 3)
                else:
                    col = C("soil", 2)
            put_px(img, x, y, col)

    # Rocky crag creases on uneven crown and angular fracture lines on the broken heel
    for cx, cy, s_idx in (
        (13, 5, 2), (13, 6, 2), (14, 7, 2),
        (19, 5, 2), (20, 6, 1), (24, 12, 1), (25, 19, 1),
        (13, 26, 1), (14, 27, 0), (19, 25, 1), (20, 26, 0), (9, 27, 2),
    ):
        put_px(img, cx, cy, C("soil", s_idx))

    # 3. Thick white rim (3px chalcedony/quartz band facing forward on cut plane)
    rim_spans = {
        9: (9, 19),
        10: (7, 21),
        11: (6, 22),
        12: (6, 23),
        13: (6, 23),
        14: (6, 23),
        15: (6, 23),
        16: (6, 23),
        17: (6, 23),
        18: (6, 23),
        19: (6, 23),
        20: (6, 22),
        21: (6, 22),
        22: (7, 21),
        23: (8, 20),
        24: (10, 18),
    }

    rim_mask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            rim_mask[y][x] = True

    for y in range(9, 25):
        for x in range(6, 24):
            if not rim_mask[y][x]:
                continue
            if is_mask_boundary(rim_mask, x, y, w, h):
                # Material-own dark outline transition against the brown rind
                if x + y <= 24:
                    put_px(img, x, y, C("white", 1))
                else:
                    put_px(img, x, y, C("white", 0))
            else:
                # Thick white agate/quartz band with subtle concentric zoning & top-left light
                bias = (x - 14.5) + (y - 16.5)
                if bias < -3.0:
                    col = C("white", 6)
                elif bias < 2.5:
                    col = C("white", 6) if (x + y) % 3 != 0 else C("white", 5)
                elif bias < 6.5:
                    col = C("white", 5) if (x + y) % 2 == 0 else C("white", 4)
                else:
                    col = C("white", 3)
                put_px(img, x, y, col)

    # Inner agate accent pixels along the 3px thick white rim
    for wx, wy in ((8, 11), (7, 13), (7, 16), (11, 10), (15, 10), (21, 13), (14, 23)):
        put_px(img, wx, wy, C("white", 4))
    for wx, wy in ((9, 10), (10, 10), (12, 10), (7, 12), (7, 14), (8, 12)):
        put_px(img, wx, wy, C("white", 6))

    # 4. Deep purple crystal hollow (x=9..20, y=12..21) recessed inside the thick white rim
    hollow_palette = {
        "0": C("ink", 0),
        "1": C("ink", 1),
        "2": C("ink", 2),
        "P": C("pink", 0),
        "R": C("rooftile", 1),
        "A": C("pink", 1),
        "V": C("pink", 2),
        "L": C("pink", 3),
        "N": C("navy", 4),
        "B": C("navy", 5),
        "G": C("white", 6),
    }

    hollow_grid = [
        "..00000000..",
        ".0010P10R00.",
        "001201P0RA10",
        "012R101RAV20",
        "01P01R2AVLG0",
        "0P21RAV1NVA0",
        "01RAVG2AVL10",
        "002AV1RVLB0.",
        ".001AVNV200.",
        "..0000000...",
    ]

    for dy, row in enumerate(hollow_grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, 9 + dx, 12 + dy, hollow_palette[ch])

    return img


def draw_shelf_fungus_log():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground contact shadow under diagonal log (near end front-left to far end back-right)
    steps = 160
    for i in range(steps + 1):
        t = i / float(steps)
        bend = 0.55 * math.sin(t * math.pi)
        cx = 9.8 + 31.7 * t
        cy = 21.2 - 11.0 * t + bend
        rx = 5.2 - 0.9 * t
        ry = 6.6 - 1.1 * t
        fill_ellipse(img, cx + 0.6, cy + ry + 0.5, rx * 0.95, 1.5, C("asphalt", 1))
        fill_ellipse(img, cx + 0.7, cy + ry + 0.4, rx * 0.72, 0.9, C("asphalt", 0))

    # 2. Diagonal fallen gray log cylinder mask
    log_mask = [[False] * w for _ in range(h)]
    for i in range(steps + 1):
        t = i / float(steps)
        bend = 0.55 * math.sin(t * math.pi)
        cx = 9.8 + 31.7 * t
        cy = 21.2 - 11.0 * t + bend
        rx = 5.2 - 0.9 * t
        ry = 6.6 - 1.1 * t
        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    log_mask[y][x] = True

    # Jagged broken splinters on far back-right end
    for sx, sy in ((45, 7), (45, 8), (46, 8), (45, 11), (46, 11), (44, 14)):
        log_mask[sy][sx] = True
    for sx, sy in ((45, 9), (45, 13)):
        log_mask[sy][sx] = False

    # Render weathered gray bark across top plane & shaded lower-right flank
    for y in range(h):
        for x in range(w):
            if not log_mask[y][x]:
                continue
            if is_mask_boundary(log_mask, x, y, w, h):
                put_px(img, x, y, C("ibushi", 0))
                continue

            t_est = max(0.0, min(1.0, (x - 9.8) / 31.7))
            cy_est = 21.2 - 11.0 * t_est + 0.55 * math.sin(t_est * math.pi)
            ry_est = 6.6 - 1.1 * t_est
            v = (y - cy_est) / ry_est

            # Longitudinal grain coordinates parallel to log axis
            grain_along = (x - 9.8) + 0.34 * (21.2 - y)
            grain_across = (y - cy_est) * 2.1 + 0.3 * math.sin(x * 0.6)
            fissure = (int(round(grain_across * 1.4)) % 3 == 0) and (int(grain_along) % 5 != 0)
            ridge_hi = (int(grain_along) % 7 in (1, 2, 3))

            if x >= 43 and abs(v) < 0.55:
                # Weathered splintered wood hint at far broken tip
                col = C("stone", 2) if v > 0.0 else C("stone", 3)
            elif v < -0.58:
                col = C("ibushi", 5) if not ridge_hi else C("ibushi", 6)
            elif v < -0.14:
                # Clearly visible 3/4 top plane of gray bark log catching top-left light
                if fissure:
                    col = C("ibushi", 4)
                elif ridge_hi and v < -0.28:
                    col = C("ibushi", 7)
                else:
                    col = C("ibushi", 6)
            elif v < 0.26:
                col = C("ibushi", 3) if fissure else (C("ibushi", 5) if ridge_hi else C("ibushi", 4))
            elif v < 0.62:
                col = C("ibushi", 1) if fissure else (C("ibushi", 3) if ridge_hi else C("ibushi", 2))
            else:
                col = C("ibushi", 1) if not ridge_hi else C("ibushi", 2)
            put_px(img, x, y, col)

    # Extra bark knot & crevice details on visible gray trunk segments
    for kx, ky, k_idx in (
        (17, 22, 1), (18, 22, 1), (19, 21, 2),
        (36, 15, 1), (37, 15, 1), (38, 14, 2),
        (40, 8, 7), (41, 8, 6), (18, 13, 7), (19, 13, 6),
    ):
        if log_mask[ky][kx] and not is_mask_boundary(log_mask, kx, ky, w, h):
            put_px(img, kx, ky, C("ibushi", k_idx))

    # 3. Broken near end (front-left, x=4..15, y=14..28) with concentric pale growth rings
    end_mask = [[False] * w for _ in range(h)]
    cx_e, cy_e = 9.5, 21.3
    rx_e, ry_e = 5.3, 6.7
    for y in range(14, 29):
        for x in range(3, 16):
            dx = (x - cx_e) / rx_e
            dy = (y - cy_e) / ry_e
            # Irregular broken splinters on left rim
            jag = 0.12 if (x <= 5 and y in (19, 22, 23)) else (-0.08 if (x <= 5 and y == 20) else 0.0)
            if dx * dx + dy * dy <= 1.0 + jag:
                end_mask[y][x] = True

    for y in range(14, 29):
        for x in range(3, 16):
            if not end_mask[y][x]:
                continue
            if is_mask_boundary(end_mask, x, y, w, h):
                # Outer left silhouette uses bark[0]; inner trunk collar uses dark bark steps
                if x >= 11 and log_mask[y][min(w - 1, x + 1)]:
                    put_px(img, x, y, C("ibushi", 2) if y < 20 else C("ibushi", 1))
                else:
                    put_px(img, x, y, C("ibushi", 0))
                continue

            # Normalized elliptical distance from pith for crisp concentric pale growth rings
            rx_w, ry_w = 4.3, 5.6
            r = math.sqrt(((x - 9.5) / rx_w) ** 2 + ((y - 21.3) / ry_w) ** 2)
            top_left_lit = ((x - 9.5) + (y - 21.3)) <= 0.5

            if r > 1.0:
                col = C("ibushi", 3) if top_left_lit else C("ibushi", 1)
            elif r < 0.20:
                # Heartwood pith center
                col = C("cream", 1)
            elif r < 0.43:
                # Inner pale wood ring
                col = C("cream", 6) if top_left_lit else C("cream", 5)
            elif r < 0.58:
                # First darker annual growth ring
                col = C("cream", 2) if top_left_lit else C("cream", 1)
            elif r < 0.80:
                # Second pale wood ring
                col = C("cream", 6) if top_left_lit else C("cream", 4)
            elif r < 0.91:
                # Second darker annual growth ring
                col = C("cream", 3) if top_left_lit else C("cream", 2)
            else:
                # Outer pale sapwood margin
                col = C("cream", 5) if top_left_lit else C("cream", 4)
            put_px(img, x, y, col)

    # Radial split crack in the broken near-end wood face
    put_px(img, 10, 22, C("cream", 0))
    put_px(img, 11, 24, C("cream", 0))
    put_px(img, 12, 25, C("cream", 1))

    # 4. Three broad rust-orange bracket fungi jutting sideways horizontally from the top
    def render_bracket_shelf(cx, cy, rx, ry, root_x, root_y, jut_front):
        shelf_mask = [[False] * w for _ in range(h)]
        for y in range(max(0, int(cy - ry - 2)), min(h, int(cy + ry + 3))):
            for x in range(max(0, int(cx - rx - 2)), min(w, int(cx + rx + 3))):
                # Broad scalloped fan ellipse tilted gently with the 3/4 ground plane
                u = (x - cx) * 0.96 + (y - cy) * (-0.26)
                v = (x - cx) * 0.26 + (y - cy) * 0.96
                lobe = 0.07 * math.cos((x - cx) * 0.9)
                if (u / rx) ** 2 + (v / ry) ** 2 <= 1.0 + lobe:
                    # Flatten the rooted side where the bracket grows out of the log top
                    if jut_front:
                        attach_line = root_y - 0.32 * (x - root_x)
                        if y >= attach_line - 0.8:
                            shelf_mask[y][x] = True
                    else:
                        attach_line = root_y - 0.32 * (x - root_x)
                        if y <= attach_line + 0.8:
                            shelf_mask[y][x] = True

        # Cast shadow onto the gray log bark directly beneath the jutting shelf
        for y in range(h):
            for x in range(w):
                if shelf_mask[y][x]:
                    for sy in (y + 1, y + 2):
                        if sy < h and not shelf_mask[sy][x] and log_mask[sy][x]:
                            if not is_mask_boundary(log_mask, x, sy, w, h):
                                sh = C("ibushi", 0) if sy == y + 1 else C("ibushi", 1)
                                put_px(img, x, sy, sh)

        # Render bracket shelf top plane (concentric rust-orange bands), front pore lip, & orange[0] outline
        for y in range(h):
            for x in range(w):
                if not shelf_mask[y][x]:
                    continue
                if is_mask_boundary(shelf_mask, x, y, w, h):
                    put_px(img, x, y, C("orange", 0))
                    continue

                # Check if pixel sits on the 1px front-bottom thickness lip
                is_front_lip = (y + 1 < h) and is_mask_boundary(shelf_mask, x, y + 1, w, h)
                if is_front_lip and jut_front:
                    col = C("orange", 4) if x < cx else C("orange", 2)
                    put_px(img, x, y, col)
                    continue

                # Distance from root attachment point for concentric polypore growth bands
                d_root = math.sqrt(((x - root_x) / (rx * 1.15)) ** 2 + ((y - root_y) / (ry * 1.35)) ** 2)
                lit_left = (x - cx) <= 1.5

                if d_root < 0.28:
                    col = C("orange", 1)
                elif d_root < 0.48:
                    col = C("orange", 2) if lit_left else C("rooftile", 3)
                elif d_root < 0.66:
                    col = C("orange", 3)
                elif d_root < 0.78:
                    col = C("orange", 2)
                elif d_root < 0.92:
                    col = C("orange", 4) if lit_left else C("orange", 3)
                else:
                    col = C("orange", 5) if lit_left else C("orange", 4)
                put_px(img, x, y, col)

    # Shelf 1 (back-upper): rooted on top of log, jutting sideways up-left
    render_bracket_shelf(cx=29.5, cy=6.2, rx=6.4, ry=3.3, root_x=30.5, root_y=8.2, jut_front=False)
    # Shelf 2 (mid-upper): rooted on top crest, jutting broadly sideways front-right over bark
    render_bracket_shelf(cx=32.2, cy=11.5, rx=6.8, ry=3.6, root_x=31.0, root_y=9.2, jut_front=True)
    # Shelf 3 (near-top): rooted on top crest behind near end, jutting broadly sideways front-right
    render_bracket_shelf(cx=22.2, cy=15.3, rx=6.5, ry=3.5, root_x=21.0, root_y=12.8, jut_front=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cotton-grass", 32, 32, draw_cotton_grass()),
        ("fa-split-geode", 32, 32, draw_split_geode()),
        ("fa-shelf-fungus-log", 48, 32, draw_shelf_fungus_log()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()