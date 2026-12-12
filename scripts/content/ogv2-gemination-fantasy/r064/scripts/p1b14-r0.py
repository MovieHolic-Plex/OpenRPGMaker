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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def stamp_part(img, pixels, outline_fn_or_col, skip_outline=None):
    """Stamp a dict of (x, y) -> RGBA onto img with a 4-connected material outline."""
    w, h = img.size
    for (x, y) in pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in pixels:
                if skip_outline is not None and (nx, ny) in skip_outline:
                    continue
                if callable(outline_fn_or_col):
                    ocol = outline_fn_or_col(nx, ny, pixels)
                else:
                    ocol = outline_fn_or_col
                if ocol is not None:
                    img.putpixel((nx, ny), ocol)
    for (x, y), col in pixels.items():
        if 0 <= x < w and 0 <= y < h:
            img.putpixel((x, y), col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_frosted_bell_pepper():
    """32x32: Two heavy red peppers hang from a low fork of dark leaves,
    with white frost along the upper lobes and one pepper resting against the snow.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    fol = PAL["foliage"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tile = PAL["tile"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    draw.ellipse([5, 27, 13, 29], fill=tile[1])
    draw.rectangle([6, 27, 12, 28], fill=tile[0])
    draw.ellipse([12, 27, 29, 30], fill=tile[1])
    draw.ellipse([14, 27, 27, 29], fill=tile[0])

    # 2. Background snow mound (right/center-right) and low dusted ground edge
    back_snow = {}
    for y in range(20, 28):
        for x in range(13, 29):
            in_shape = False
            if y == 20 and 23 <= x <= 26:
                in_shape = True
            elif y == 21 and 20 <= x <= 27:
                in_shape = True
            elif y == 22 and 17 <= x <= 28:
                in_shape = True
            elif 23 <= y <= 26 and 14 <= x <= 28:
                in_shape = True
            elif y == 27 and 15 <= x <= 27:
                in_shape = True
            if in_shape:
                if y <= 22 and x <= 25:
                    col = wh[6] if x <= 23 else cw[5]
                elif y <= 24:
                    col = cw[4] if x <= 24 else cw[3]
                else:
                    col = cw[3] if x <= 22 else cw[2]
                back_snow[(x, y)] = col
    stamp_part(img, back_snow, cw[0])

    # Small low snow tuft on the left ground below the hanging left pepper
    left_tuft = {
        (7, 27): cw[3], (8, 27): cw[2], (9, 27): cw[1],
        (10, 27): cw[1], (11, 27): cw[2], (12, 27): cw[3],
    }
    for (x, y), c in left_tuft.items():
        put_px(img, x, y, c)
    for x in (6, 13):
        put_px(img, x, 27, cw[0])
    for x in range(7, 13):
        put_px(img, x, 26, tile[0])
        put_px(img, x, 28, cw[0])

    # 3. Back dark leaves behind the stem fork
    back_leaves = {}
    # Top-center broad back leaf (3/4 top blade visible)
    for y in range(2, 7):
        x0 = 11 + (1 if y in (2, 6) else 0)
        x1 = 19 - (1 if y in (2, 6) else 0)
        for x in range(x0, x1 + 1):
            if y <= 3 and x <= 16:
                back_leaves[(x, y)] = fol[3]
            elif y == 4 and 13 <= x <= 16:
                back_leaves[(x, y)] = fol[3]
            elif x >= 17 or y >= 5:
                back_leaves[(x, y)] = fol[1]
            else:
                back_leaves[(x, y)] = fol[2]
    # Left overarching dark leaf
    left_leaf_rows = {
        4: (5, 10),
        5: (4, 11),
        6: (3, 11),
        7: (3, 10),
        8: (2, 8),
        9: (3, 5),
    }
    for y, (x0, x1) in left_leaf_rows.items():
        for x in range(x0, x1 + 1):
            if y == 4 and 5 <= x <= 7:
                back_leaves[(x, y)] = cw[4] if x == 6 else cw[3]
            elif y <= 6 and x <= 7:
                back_leaves[(x, y)] = fol[3] if (x + y) != 10 else fol[4]
            elif y >= 8 or x >= 9:
                back_leaves[(x, y)] = fol[1]
            else:
                back_leaves[(x, y)] = fol[2]

    # Right overarching dark leaf
    right_leaf_rows = {
        4: (20, 25),
        5: (19, 27),
        6: (20, 28),
        7: (21, 28),
        8: (23, 29),
        9: (26, 29),
    }
    for y, (x0, x1) in right_leaf_rows.items():
        for x in range(x0, x1 + 1):
            if y == 4 and 21 <= x <= 22:
                back_leaves[(x, y)] = cw[3]
            elif y <= 6 and x <= 24:
                back_leaves[(x, y)] = fol[2] if x > 22 else fol[3]
            else:
                back_leaves[(x, y)] = fol[1]

    def leaf_outline_fn(nx, ny, px_map):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c = px_map.get((nx + dx, ny + dy))
            if c in (cw[3], cw[4], cw[5], wh[6]):
                return cw[0]
        return fol[0]

    stamp_part(img, back_leaves, leaf_outline_fn)

    # Helper to build a 3/4 bell pepper with frosted upper lobes
    def build_pepper(ox, oy, resting=False):
        px_map = {}
        frost_coords = set()
        rows = {
            0: [1, 2, 3, 8, 9, 10],
            1: list(range(1, 11)),
            2: list(range(0, 12)),
            3: list(range(0, 12)),
            4: list(range(0, 12)),
            5: list(range(0, 12)),
            6: list(range(0, 12)),
            7: list(range(0, 12)),
            8: list(range(0, 12)),
            9: list(range(0, 12)),
            10: list(range(0, 12)),
            11: list(range(1, 11)),
            12: list(range(1, 11)),
            13: [1, 2, 4, 5, 6, 7, 9, 10] if not resting else list(range(1, 11)),
            14: [4, 5, 6, 7],
        }
        for ry, xs in rows.items():
            for rx in xs:
                x, y = ox + rx, oy + ry
                # Determine if pixel belongs to white frost along the upper lobes
                is_frost = False
                if ry <= 2:
                    is_frost = True
                elif ry == 3 and rx in (0, 1, 2, 4, 5, 6, 7, 9, 10):
                    is_frost = True
                elif ry == 4 and rx in (1, 2, 5, 6, 9):
                    is_frost = True
                elif ry == 5 and rx == 5:
                    is_frost = True

                # Sunken top calyx basin stays unfrosted dark red/green base
                if ry in (1, 2) and 4 <= rx <= 7:
                    is_frost = False
                    px_map[(x, y)] = fol[1] if ry == 1 else red[1]
                    continue

                if is_frost:
                    frost_coords.add((x, y))
                    if rx <= 3:
                        col = wh[6] if ry <= 2 else cw[5]
                    elif rx <= 7:
                        col = cw[5] if ry <= 3 else cw[4]
                    else:
                        col = cw[3] if ry <= 2 else cw[2]
                    px_map[(x, y)] = col
                else:
                    # 3 vertical bell pepper lobes with creases at rx == 3 and rx == 8
                    if rx == 3:
                        col = red[2] if ry <= 9 else red[1]
                    elif rx == 8:
                        col = red[1]
                    elif rx < 3:
                        # Left lit lobe
                        if rx == 1 and 5 <= ry <= 8:
                            col = red[5]
                        elif ry <= 10:
                            col = red[4]
                        else:
                            col = red[3]
                    elif 4 <= rx <= 7:
                        # Center prominent front lobe
                        if rx == 5 and 6 <= ry <= 8:
                            col = red[5]
                        elif rx in (4, 5) and ry <= 10:
                            col = red[4]
                        elif ry <= 11:
                            col = red[3]
                        elif ry == 12:
                            col = red[2]
                        else:
                            col = red[1]
                    else:
                        # Right shaded receding lobe
                        if rx == 9 and ry <= 9:
                            col = red[2]
                        else:
                            col = red[1]
                    px_map[(x, y)] = col

        def pepper_outline(nx, ny, pmap):
            touches_red = False
            touches_frost = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = (nx + dx, ny + dy)
                if nb in pmap:
                    if nb in frost_coords:
                        touches_frost = True
                    else:
                        touches_red = True
            if touches_frost and not touches_red:
                return cw[0]
            if ny <= oy + 2 and touches_frost:
                return cw[0]
            return red[0]

        return px_map, pepper_outline

    # 4. Left hanging pepper (higher, clear of ground)
    p1_map, p1_out = build_pepper(4, 10, resting=False)
    stamp_part(img, p1_map, p1_out)

    # 5. Right heavy pepper (lower, resting into snow mound)
    p2_map, p2_out = build_pepper(16, 12, resting=True)
    stamp_part(img, p2_map, p2_out)

    # 6. Foreground snow cushion wrapping around the resting right pepper's base
    front_snow = {}
    snow_rows = {
        24: [(26, cw[5]), (27, cw[4]), (28, cw[3])],
        25: [
            (17, wh[6]), (18, cw[5]), (19, cw[2]), (20, cw[1]), (21, cw[2]),
            (22, cw[2]), (23, cw[1]), (24, cw[3]), (25, cw[4]), (26, cw[4]),
            (27, cw[3]), (28, cw[2]),
        ],
        26: [
            (15, wh[6]), (16, wh[6]), (17, cw[5]), (18, cw[5]), (19, cw[4]),
            (20, cw[4]), (21, cw[4]), (22, cw[3]), (23, cw[3]), (24, cw[3]),
            (25, cw[3]), (26, cw[2]), (27, cw[2]),
        ],
        27: [
            (16, cw[4]), (17, cw[4]), (18, cw[3]), (19, cw[3]), (20, cw[3]),
            (21, cw[2]), (22, cw[2]), (23, cw[2]), (24, cw[2]), (25, cw[1]),
        ],
    }
    skip_snow_top = {(x, 24) for x in range(16, 26)} | {(15, 25), (16, 25)}
    for y, entries in snow_rows.items():
        for x, col in entries:
            front_snow[(x, y)] = col
    stamp_part(img, front_snow, cw[0], skip_outline=skip_snow_top)

    # 7. Low stem fork, green calyx caps, and small front leaf
    fork_px = {
        # Main low stem trunk
        (15, 3): fol[4], (16, 3): fol[2],
        (15, 4): fol[3], (16, 4): fol[2],
        (15, 5): fol[3], (16, 5): fol[1],
        (14, 6): fol[4], (15, 6): fol[3], (16, 6): fol[2], (17, 6): fol[1],
        # Left fork branch to left pepper calyx
        (13, 7): fol[4], (14, 7): fol[2],
        (11, 8): fol[3], (12, 8): fol[2], (13, 8): fol[1],
        (10, 9): fol[3], (11, 9): fol[2],
        (8, 10): fol[3], (9, 10): fol[4], (10, 10): fol[3], (11, 10): fol[2],
        (9, 11): fol[3], (10, 11): fol[2],
        # Right fork branch to right pepper calyx
        (17, 7): fol[3], (18, 7): fol[2],
        (18, 8): fol[3], (19, 8): fol[1],
        (19, 9): fol[3], (20, 9): fol[2],
        (20, 10): fol[3], (21, 10): fol[1],
        (21, 11): fol[3], (22, 11): fol[2],
        (20, 12): fol[3], (21, 12): fol[4], (22, 12): fol[2], (23, 12): fol[1],
        (21, 13): fol[2], (22, 13): fol[1],
    }
    calyx_skip = {
        (7, 10), (12, 10), (8, 11), (11, 11), (9, 12), (10, 12),
        (19, 12), (24, 12), (20, 13), (23, 13), (21, 14), (22, 14),
    }
    stamp_part(img, fork_px, fol[0], skip_outline=calyx_skip)

    # Small front dark leaf overlapping the fork junction
    front_leaf = {
        (14, 5): cw[4], (15, 5): fol[3],
        (13, 6): fol[3], (14, 6): fol[4], (15, 6): fol[2], (16, 6): fol[1],
        (14, 7): fol[2], (15, 7): fol[2], (16, 7): fol[1],
        (15, 8): fol[1],
    }
    stamp_part(img, front_leaf, fol[0])

    return img


def draw_toboggan_quilt_rack():
    """48x32: Two upright curled toboggan noses hold a thick navy blanket
    between them, with a broad white hem folded over the top rail.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    navy = PAL["navy"]
    wh = PAL["white"]
    pav = PAL["pavement"]

    # 1. Opaque ground contact shadow underneath feet and blanket
    draw.rectangle([4, 28, 43, 30], fill=pav[1])
    draw.rectangle([5, 28, 12, 29], fill=pav[0])
    draw.rectangle([35, 28, 42, 29], fill=pav[0])
    draw.rectangle([15, 28, 32, 29], fill=pav[0])
    put_px(img, 4, 30, (0, 0, 0, 0))
    put_px(img, 43, 30, (0, 0, 0, 0))

    # 2. Horizontal wooden top rail and low stretcher rail between toboggans
    rails = {}
    for x in range(11, 37):
        # Top rail (visible at ends x=12..13 and x=34..35)
        rails[(x, 6)] = wood[6] if x < 24 else wood[5]
        rails[(x, 7)] = wood[4] if x < 24 else wood[3]
        # Bottom stretcher rail
        rails[(x, 25)] = wood[4] if x < 24 else wood[3]
        rails[(x, 26)] = wood[2]
    stamp_part(img, rails, wood[0])

    # 3. Left upright curled toboggan (x: 2..12, y: 1..29)
    left_tob = {}
    # Upright 3-slat board (interior x: 7..11, y: 4..27)
    for y in range(4, 28):
        for x in range(7, 12):
            if x in (8, 10):
                # Slat grooves
                left_tob[(x, y)] = wood[2] if y < 22 else wood[1]
            elif x == 7:
                left_tob[(x, y)] = wood[5]
            elif x == 9:
                left_tob[(x, y)] = wood[4]
            else:
                left_tob[(x, y)] = wood[3]

    # Protruding horizontal cross-cleats across the upright toboggan slats
    for cy in (14, 21):
        for x in range(6, 12):
            left_tob[(x, cy)] = wood[6] if x <= 9 else wood[5]
            left_tob[(x, cy + 1)] = wood[3] if x <= 9 else wood[2]

    # Sturdy 3/4 wooden floor foot skid (y: 26..28, x: 5..12)
    for x in range(5, 13):
        left_tob[(x, 26)] = wood[5] if x <= 9 else wood[4]
        left_tob[(x, 27)] = wood[4] if x <= 8 else wood[3]
        left_tob[(x, 28)] = wood[2]

    # Top 3/4 steam-bent arch and outward spiral curled nose (x: 3..11, y: 2..9)
    # Broad top plane of bent slats (y: 2..3)
    for x in range(5, 11):
        left_tob[(x, 2)] = wood[3] if x in (7, 9) else wood[6]
    for x in range(4, 12):
        left_tob[(x, 3)] = wood[4] if x in (6, 9) else (wood[6] if x <= 7 else wood[5])
    # Outer left curl descending, rounding bottom, and spiraling inward
    curl_left_px = {
        (3, 4): wood[6], (4, 4): wood[5], (5, 4): wood[2], (6, 4): wood[1],
        (3, 5): wood[5], (4, 5): wood[4], (5, 5): wood[0], (6, 5): wood[1],
        (3, 6): wood[5], (4, 6): wood[3], (5, 6): wood[0], (6, 6): wood[5],
        (3, 7): wood[4], (4, 7): wood[3], (5, 7): wood[2], (6, 7): wood[4],
        (4, 8): wood[4], (5, 8): wood[3], (6, 8): wood[3],
        (5, 9): wood[2], (6, 9): wood[2],
    }
    left_tob.update(curl_left_px)
    stamp_part(img, left_tob, wood[0])

    # 4. Right upright curled toboggan (x: 35..45, y: 1..29) - shaded for top-left light
    right_tob = {}
    for y in range(4, 28):
        for x in range(36, 41):
            if x in (37, 39):
                right_tob[(x, y)] = wood[2] if x == 37 else wood[1]
            elif x == 36:
                right_tob[(x, y)] = wood[5]
            elif x == 38:
                right_tob[(x, y)] = wood[4]
            else:
                right_tob[(x, y)] = wood[3]

    for cy in (14, 21):
        for x in range(36, 42):
            right_tob[(x, cy)] = wood[5] if x <= 39 else wood[4]
            right_tob[(x, cy + 1)] = wood[3] if x <= 38 else wood[2]

    for x in range(35, 43):
        right_tob[(x, 26)] = wood[5] if x <= 38 else wood[4]
        right_tob[(x, 27)] = wood[3] if x <= 38 else wood[2]
        right_tob[(x, 28)] = wood[2] if x <= 38 else wood[1]

    for x in range(37, 43):
        right_tob[(x, 2)] = wood[3] if x in (38, 40) else (wood[6] if x <= 39 else wood[5])
    for x in range(36, 44):
        right_tob[(x, 3)] = wood[3] if x in (38, 41) else (wood[5] if x <= 40 else wood[4])

    curl_right_px = {
        (41, 4): wood[1], (42, 4): wood[2], (43, 4): wood[4], (44, 4): wood[3],
        (41, 5): wood[1], (42, 5): wood[0], (43, 5): wood[3], (44, 5): wood[2],
        (41, 6): wood[4], (42, 6): wood[0], (43, 6): wood[3], (44, 6): wood[2],
        (41, 7): wood[3], (42, 7): wood[2], (43, 7): wood[2], (44, 7): wood[1],
        (41, 8): wood[3], (42, 8): wood[2], (43, 8): wood[1],
        (41, 9): wood[2], (42, 9): wood[1],
    }
    right_tob.update(curl_right_px)
    stamp_part(img, right_tob, wood[0])

    # 5. Back layer peek of double-hung navy blanket at bottom fold valleys
    for x in range(16, 32):
        put_px(img, x, 27, navy[1])
        put_px(img, x, 28, navy[0])

    # 6. Thick navy quilted blanket hanging between the posts (x: 14..33, y: 14..27)
    blanket = {}
    valleys = {19, 24, 29}
    ridges_bright = {16, 17, 21, 22}
    ridges_mid = {26, 27, 30}
    for x in range(15, 33):
        max_y = 25 if x in valleys else 26
        for y in range(14, max_y + 1):
            if y == 14:
                # Cast shadow directly beneath the folded-over broad white hem
                col = navy[1]
            elif x == 15:
                # Left 3/4 thick rolled edge catching top-left light
                col = navy[5] if y <= 20 else navy[4]
            elif x == 32:
                # Far right shaded edge
                col = navy[1]
            elif x in valleys:
                col = navy[1] if y >= 20 or y in (17, 21) else navy[2]
            elif y in (18, 22):
                # Quilted horizontal stitch lines
                col = navy[2] if x < 26 else navy[1]
            elif x in ridges_bright:
                if y in (15, 16, 19, 20) and x in (16, 21):
                    col = navy[5]
                else:
                    col = navy[4]
            elif x in ridges_mid:
                col = navy[4] if (x == 26 and y in (15, 19)) else navy[3]
            else:
                col = navy[3] if x < 28 else navy[2]

            if y == max_y and x > 15:
                # Subtle thick bottom border shading
                col = navy[2] if col in (navy[4], navy[5]) else navy[1]
            blanket[(x, y)] = col

    stamp_part(img, blanket, navy[0])

    # 7. Broad white hem folded over the top rail (x: 14..33, y: 4..14)
    # Top plane: y=5..8 (~35% top surface of the upper fold), front flap: y=9..13
    hem = {}
    for x in range(15, 33):
        for y in range(5, 14):
            is_valley = x in valleys
            if y <= 7:
                # 3/4 top plane wrapped over the top rail
                if x == 15:
                    col = wh[6]
                elif x >= 31:
                    col = wh[4]
                elif is_valley:
                    col = wh[4]
                elif x <= 23:
                    col = wh[6] if y >= 6 else wh[5]
                else:
                    col = wh[5]
            elif y == 8:
                # Rounded front-top fold crest catching top-left light
                col = wh[5] if (is_valley or x >= 30) else wh[6]
            elif y == 12:
                # Woven decorative stripe along the broad white hem
                col = wh[2] if (is_valley or x >= 28) else wh[3]
            else:
                # Front hanging face of the folded white hem (y=9..11, 13)
                if x == 15:
                    col = wh[6] if y <= 10 else wh[5]
                elif x == 32:
                    col = wh[2]
                elif is_valley:
                    col = wh[3] if x < 28 else wh[2]
                elif x in ridges_bright:
                    col = wh[5] if y <= 11 else wh[4]
                elif x in ridges_mid:
                    col = wh[4]
                else:
                    col = wh[4] if x < 27 else wh[3]
            hem[(x, y)] = col

    stamp_part(img, hem, wh[0])

    return img


def draw_ice_festival_kettle():
    """32x32: A kettle carved from solid blue ice has a thick loop above
    its lid and a short upturned spout, all joined to a low frosted pedestal.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blue = PAL["blue"]
    glass = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tile = PAL["tile"]

    # 1. Ground contact shadow under pedestal (opaque dark ramp shades)
    draw.ellipse([6, 27, 29, 30], fill=tile[1])
    draw.ellipse([8, 28, 27, 29], fill=tile[0])

    # 2. Low frosted pedestal (x: 7..29, y: 21..28)
    ped = {}
    ped_rows = {
        22: (9, 27),
        23: (8, 28),
        24: (8, 28),
        25: (8, 28),
        26: (8, 28),
        27: (10, 26),
    }
    for y, (x0, x1) in ped_rows.items():
        for x in range(x0, x1 + 1):
            if y <= 23:
                # 3/4 visible frosted top ledge of the pedestal
                if x <= 14:
                    col = wh[6] if y == 22 else cw[5]
                elif x <= 21:
                    col = cw[5] if y == 22 else cw[4]
                else:
                    col = cw[3]
            else:
                # Chiseled low front facets of the frosted pedestal
                if x <= 12:
                    col = cw[4] if y <= 25 else cw[3]
                elif x <= 18:
                    col = cw[4] if y == 24 else cw[3]
                elif x <= 23:
                    col = cw[2]
                else:
                    col = cw[1]
            ped[(x, y)] = col
    stamp_part(img, ped, cw[0])

    # 3. Solid blue ice kettle body, lid, thick loop handle, and upturned spout
    ice = {}

    # 3a. Kettle globular chiseled body (centered at cx = 18, x: 9..27, y: 9..21)
    body_rows = {
        9: (13, 23),
        10: (11, 25),
        11: (10, 26),
        12: (9, 27),
        13: (9, 27),
        14: (9, 27),
        15: (9, 27),
        16: (9, 27),
        17: (9, 27),
        18: (9, 27),
        19: (10, 26),
        20: (11, 25),
        21: (12, 24),
    }
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            if y <= 14:
                # 3/4 top plane of kettle shoulder (~40% of kettle body height)
                if x <= 13:
                    col = wh[6] if (x <= 11 and y >= 11) else glass[6]
                elif x <= 18:
                    col = glass[5] if y <= 12 else blue[4]
                elif x <= 22:
                    col = blue[5] if y <= 11 else glass[4]
                else:
                    col = blue[4] if y <= 11 else blue[3]
            else:
                # Chiseled solid blue ice front belly with specular highlight & subsurface bounce
                if (x, y) in ((11, 15), (11, 16), (12, 16), (12, 17)):
                    col = wh[6]
                elif (x, y) in ((10, 15), (12, 15), (11, 17), (12, 18), (13, 18)):
                    col = glass[6]
                elif x <= 13:
                    col = glass[5] if y <= 18 else blue[4]
                elif x <= 18:
                    col = glass[4] if 16 <= y <= 18 else (blue[4] if y <= 17 else blue[3])
                elif x <= 22:
                    col = blue[3] if y <= 18 else blue[2]
                else:
                    # Deep sapphire right shadow with internal ice refraction glow inside rim
                    if x in (23, 24) and 17 <= y <= 19:
                        col = glass[4]
                    elif y <= 16 and x == 23:
                        col = blue[2]
                    else:
                        col = blue[1]
            ice[(x, y)] = col

    # 3b. Carved circular ice lid & central knob on the 3/4 top plane (x: 13..23, y: 9..13)
    for y in range(9, 14):
        for x in range(13, 24):
            dx = (x - 18.0) / 5.2
            dy = (y - 11.2) / 2.3
            d2 = dx * dx + dy * dy
            if 0.72 <= d2 <= 1.08:
                # Chiseled lid seam groove
                ice[(x, y)] = blue[2] if (x + y) <= 29 else blue[1]
            elif d2 < 0.72:
                # Domed icy lid surface
                if x <= 16:
                    ice[(x, y)] = glass[6] if y <= 11 else glass[5]
                elif x <= 20:
                    ice[(x, y)] = blue[5] if y <= 10 else glass[4]
                else:
                    ice[(x, y)] = blue[3]

    # Faceted ice knob on center of lid (x: 17..19, y: 9..11)
    ice[(17, 9)] = wh[6]
    ice[(18, 9)] = glass[6]
    ice[(19, 9)] = blue[4]
    ice[(17, 10)] = glass[5]
    ice[(18, 10)] = blue[4]
    ice[(19, 10)] = blue[2]
    ice[(18, 11)] = blue[1]

    # 3c. Thick carved ice loop handle arching above the lid (x: 12..24, y: 2..9)
    # Left pillar (x: 12..14, y: 3..9)
    for y in range(3, 10):
        ice[(12, y)] = wh[6] if y <= 5 else glass[6]
        ice[(13, y)] = glass[5] if y <= 6 else blue[4]
        ice[(14, y)] = blue[3] if y <= 6 else blue[2]
    # Right pillar (x: 22..24, y: 3..9)
    for y in range(3, 10):
        ice[(22, y)] = glass[5] if y <= 5 else blue[4]
        ice[(23, y)] = blue[3]
        ice[(24, y)] = blue[2] if y <= 5 else blue[1]
    # Thick top arch (x: 13..23, y: 2..3) leaving open window x: 16..20, y: 5..7 above lid
    for x in range(13, 24):
        # y=2: 3/4 top plane of thick ice loop
        if x <= 17:
            ice[(x, 2)] = wh[6] if x <= 15 else glass[6]
        elif x <= 20:
            ice[(x, 2)] = glass[5]
        else:
            ice[(x, 2)] = blue[4]
        # y=3: chiseled front face of thick ice loop
        if x <= 16:
            ice[(x, 3)] = glass[5]
        elif x <= 20:
            ice[(x, 3)] = blue[4]
        else:
            ice[(x, 3)] = blue[2]

    # Small inner arch corner fillets for smooth solid-carved curve
    ice[(15, 4)] = blue[3]
    ice[(21, 4)] = blue[2]

    # 3d. Short upturned spout carved on the left side (x: 4..9, y: 12..18)
    spout_px = {
        # Upturned top rim & dark bore at spout mouth (y=12..13)
        (4, 12): wh[6], (5, 12): glass[6], (6, 12): glass[5],
        (4, 13): glass[6], (5, 13): blue[1], (6, 13): blue[2],
        # Upturned neck curving smoothly into left kettle wall
        (4, 14): glass[5], (5, 14): blue[4], (6, 14): blue[3], (7, 14): blue[2],
        (4, 15): glass[5], (5, 15): blue[4], (6, 15): glass[4], (7, 15): blue[3], (8, 15): blue[2],
        (5, 16): blue[4], (6, 16): blue[3], (7, 16): blue[3], (8, 16): blue[2],
        (6, 17): blue[3], (7, 17): blue[2], (8, 17): blue[1],
        (7, 18): blue[2], (8, 18): blue[1],
    }
    ice.update(spout_px)

    # Seamless frosted join at bottom where solid blue ice merges into frosted pedestal
    ped_join_skip = {(x, 22) for x in range(11, 26)}
    stamp_part(img, ice, blue[0], skip_outline=ped_join_skip)

    # 4. Frost weld crystals fusing the kettle's lower waist to the frosted pedestal
    frost_weld = {
        (11, 21): wh[6], (12, 21): cw[5], (13, 21): cw[4], (14, 21): cw[5],
        (15, 21): cw[4], (16, 21): cw[3], (17, 21): cw[4], (18, 21): cw[3],
        (19, 21): cw[3], (20, 21): cw[2], (21, 21): cw[3], (22, 21): cw[2],
        (23, 21): cw[2], (24, 21): cw[1],
        (12, 20): cw[5], (15, 20): cw[4], (21, 20): cw[3],
        (12, 22): wh[6], (13, 22): cw[5], (14, 22): cw[5], (15, 22): cw[4],
        (16, 22): cw[4], (17, 22): cw[4], (18, 22): cw[3], (19, 22): cw[3],
        (20, 22): cw[3], (21, 22): cw[2], (22, 22): cw[2], (23, 22): cw[2],
    }
    for (x, y), col in frost_weld.items():
        put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-frosted-bell-pepper", (32, 32), draw_frosted_bell_pepper()),
        ("fa-toboggan-quilt-rack", (48, 32), draw_toboggan_quilt_rack()),
        ("fa-ice-festival-kettle", (32, 32), draw_ice_festival_kettle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()