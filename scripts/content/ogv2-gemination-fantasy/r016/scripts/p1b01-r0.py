import math
import os
from pathlib import Path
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
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0) or (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: illegal RGB {(r, g, b)} at ({x},{y})"
                    )


def draw_sand_mold():
    """fa-forge-sand-mold: 32x32 px.
    Square redwood flask holds level ochre sand with a deep cogwheel impression
    on top and two black clamps gripping its front board.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    aka = PAL["aka"]
    yel = PAL["yellow"]
    kuro = PAL["kuro"]
    shadow = PAL["asphalt"][0]

    # Soft opaque ground contact shadow under the flask
    draw.rectangle([4, 30, 28, 30], fill=shadow)
    put(img, 29, 29, shadow)

    # Side flask lifting lugs / alignment handles (left x=1..2, right x=29..30)
    for lx in (1, 2):
        put(img, lx, 18, aka[0])
        put(img, lx, 19, aka[5] if lx == 1 else aka[4])
        put(img, lx, 20, aka[3])
        put(img, lx, 21, aka[0])  # cope/drag seam
        put(img, lx, 22, aka[3])
        put(img, lx, 23, aka[1])
        put(img, lx, 24, aka[0])
    put(img, 0, 19, aka[0])
    put(img, 0, 20, aka[0])
    put(img, 0, 22, aka[0])
    put(img, 0, 23, aka[0])

    for rx in (29, 30):
        put(img, rx, 18, aka[0])
        put(img, rx, 19, aka[3])
        put(img, rx, 20, aka[2])
        put(img, rx, 21, aka[0])
        put(img, rx, 22, aka[2])
        put(img, rx, 23, aka[1])
        put(img, rx, 24, aka[0])
    put(img, 31, 19, aka[0])
    put(img, 31, 20, aka[0])
    put(img, 31, 22, aka[0])
    put(img, 31, 23, aka[0])

    # Main square redwood flask silhouette: x=3..28, y=2..29
    # Top plane: y=2..13 (12 px out of 28 px height -> 42.8% strict 3/4 view)
    draw.rectangle([4, 2, 27, 2], fill=aka[0])
    for y in range(3, 29):
        put(img, 3, y, aka[0])
        put(img, 28, y, aka[0])
    draw.rectangle([4, 29, 27, 29], fill=aka[0])

    # Back redwood rim (y=3)
    for x in range(4, 28):
        put(img, x, 3, aka[5] if x < 21 else aka[4])
    put(img, 4, 3, aka[6])
    put(img, 5, 3, aka[6])

    # Left & right redwood top walls (y=4..12)
    for y in range(4, 13):
        put(img, 4, y, aka[5] if y < 10 else aka[4])
        put(img, 5, y, aka[2])  # crisp inner wood lip
        put(img, 26, y, aka[2])
        put(img, 27, y, aka[4] if y < 8 else aka[3])

    # Front redwood rim top edge (y=13) & top-front highlight bevel (y=14)
    for x in range(4, 28):
        put(img, x, 13, aka[4] if x < 23 else aka[3])
        put(img, x, 14, aka[5] if x < 22 else aka[4])
    put(img, 4, 14, aka[6])
    put(img, 5, 14, aka[6])

    # Front redwood board (cope y=15..20, parting seam y=21, drag y=22..28)
    for y in range(15, 29):
        for x in range(4, 28):
            if y == 21:
                col = aka[0]
            elif y == 22:
                col = aka[4] if x < 22 else aka[3]
            else:
                if x == 4:
                    col = aka[4]
                elif x == 27:
                    col = aka[1]
                elif x >= 24:
                    col = aka[2] if y < 25 else aka[1]
                elif y in (18, 26):
                    col = aka[2]
                else:
                    col = aka[3]
            put(img, x, y, col)

    # Subtle wood grain & corner box-joint tenons on front board
    for gx, gy in [(6, 16), (7, 16), (13, 17), (14, 17), (15, 17), (12, 24), (13, 24), (17, 27), (18, 27)]:
        put(img, gx, gy, aka[4])
    for gx, gy in [(16, 19), (17, 19), (18, 19), (14, 25), (15, 25)]:
        put(img, gx, gy, aka[2])
    for jy in (16, 19, 24, 27):
        put(img, 4, jy, aka[2])
        put(img, 5, jy, aka[2])
        put(img, 26, jy, aka[1])
        put(img, 27, jy, aka[1])

    # Level ochre sand bed (x=6..25, y=4..12)
    for y in range(4, 13):
        for x in range(6, 26):
            base = yel[3]
            if x + y <= 13:
                base = yel[4]
            elif x >= 24 and y >= 10:
                base = yel[2]
            put(img, x, y, base)

    # Sparse deterministic sand grain texture around outer level sand
    for _ in range(14):
        sx = rng.randint(6, 25)
        sy = rng.randint(4, 12)
        put(img, sx, sy, yel[4] if (sx + sy) % 2 == 0 else yel[2])

    # Deep 8-tooth cogwheel impression centered at (15.5, 8.0)
    gear_rows = {
        5: [15, 16],
        6: [11, 12, 14, 15, 16, 17, 19, 20],
        7: list(range(12, 20)),
        8: [9, 10, 11, 12, 13, 14, 17, 18, 19, 20, 21, 22],  # 15,16 = central hub pin
        9: list(range(12, 20)),
        10: [11, 12, 14, 15, 16, 17, 19, 20],
        11: [15, 16],
    }
    gear_mask = {(x, y) for y, xs in gear_rows.items() for x in xs}

    for (x, y) in gear_mask:
        top_cliff = (x, y - 1) not in gear_mask
        left_cliff = (x - 1, y) not in gear_mask
        bot_wall = (x, y + 1) not in gear_mask
        right_wall = (x + 1, y) not in gear_mask

        if top_cliff:
            col = yel[0]
        elif left_cliff:
            col = yel[0] if y <= 8 else yel[1]
        elif bot_wall or right_wall:
            col = yel[2]
        else:
            col = yel[1]
        put(img, x, y, col)

    # Raised central axle sand core inside the cogwheel cavity
    put(img, 15, 8, yel[4])
    put(img, 16, 8, yel[3])

    # Crisp sunlit catchlights on the bottom-right sand rim around the cavity
    for y in range(4, 13):
        for x in range(6, 26):
            if (x, y) in gear_mask or (x, y) in ((15, 8), (16, 8)):
                continue
            if (x, y - 1) in gear_mask or (x - 1, y) in gear_mask:
                put(img, x, y, yel[4])
    put(img, 15, 12, yel[5])
    put(img, 16, 12, yel[5])
    put(img, 23, 8, yel[5])

    # Two black iron forge clamps gripping the front board (x=7..10 and x=21..24)
    for cx in (7, 21):
        # Cast shadow on redwood board just to the right of each clamp
        for sy in range(15, 29):
            put(img, cx + 4, sy, aka[1])

        # Upper jaw hooking onto top edge of front board (y=12..14)
        for dx, col in enumerate([kuro[0], kuro[4], kuro[3], kuro[0]]):
            put(img, cx + dx, 12, col)
        for dx, col in enumerate([kuro[0], kuro[5], kuro[4], kuro[0]]):
            put(img, cx + dx, 13, col)
        for dx, col in enumerate([kuro[0], kuro[4], kuro[3], kuro[0]]):
            put(img, cx + dx, 14, col)

        # Vertical black iron bar across front board (y=15..28)
        for cy in range(15, 29):
            put(img, cx, cy, kuro[0])
            put(img, cx + 1, cy, kuro[3] if cy < 20 else kuro[2])
            put(img, cx + 2, cy, kuro[1])
            put(img, cx + 3, cy, kuro[0])

        # Clamp screw bolster block near bottom (y=24..26)
        for by in (24, 25, 26):
            put(img, cx - 1, by, kuro[0])
            put(img, cx + 4, by, kuro[0])
            if by == 25:
                put(img, cx, by, kuro[3])
                put(img, cx + 1, by, kuro[5])  # screw head highlight
                put(img, cx + 2, by, kuro[2])
                put(img, cx + 3, by, kuro[1])

        # Lower jaw hooking under bottom edge of front board (y=29)
        for dx, col in enumerate([kuro[0], kuro[2], kuro[1], kuro[0]]):
            put(img, cx + dx, 29, col)

    return img


def draw_hoop_bundle():
    """fa-forge-hoop-bundle: 32x32 px.
    Four broad iron hoops stand upright between wedge-shaped oak chocks,
    with a tan binding across their upper rims and open ground visible
    through the front hoop.
    """
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    steel = PAL["steel"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    shadow = PAL["asphalt"][0]

    # Ground contact shadow ONLY under base of chocks and bottom contact of hoops
    # (leaving center y=14..18 completely transparent open ground)
    for x in range(2, 30):
        put(img, x, 30, shadow)
    for x in range(3, 11):
        put(img, x, 29, shadow)
    for x in range(21, 29):
        put(img, x, 29, shadow)

    # Four broad upright iron hoops receding in 3/4 view (back-to-front)
    cx = 15.5
    rx_out, ry_out = 11.2, 9.6
    rx_in, ry_in = 8.2, 6.8

    hoop_bands = [
        (12.3, 14.1),  # Hoop 4 (backmost)
        (14.6, 16.4),  # Hoop 3
        (16.9, 18.7),  # Hoop 2
        (19.2, 20.0),  # Hoop 1 (frontmost)
    ]

    hoop_occupied = set()

    for h_idx, (cy0, cy1) in enumerate(hoop_bands):
        band_mask = set()
        front_ring_mask = set()
        steps = 7
        for s in range(steps + 1):
            cys = cy0 + (cy1 - cy0) * (s / steps)
            for y in range(1, 31):
                for x in range(1, 31):
                    px = x + 0.0
                    py = y + 0.0
                    d_out = ((px - cx) / rx_out) ** 2 + ((py - cys) / ry_out) ** 2
                    d_in = ((px - cx) / rx_in) ** 2 + ((py - cys) / ry_in) ** 2
                    if d_out <= 1.0 and d_in >= 1.0:
                        band_mask.add((x, y))
                        if s == steps:
                            front_ring_mask.add((x, y))

        for (x, y) in band_mask:
            hoop_occupied.add((x, y))
            is_border = any(
                (x + dx, y + dy) not in band_mask
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                put(img, x, y, steel[0])
                continue

            # Distinguish upper/outer broad cylinder surface vs inner lower arch vs front face
            rel_x = x - cx
            rel_y = y - cy1
            if y >= 18 and h_idx < 3:
                # Inner bottom bands visible inside the lower opening of the front hoop
                col = steel[2] if rel_x < -1 else steel[1]
            elif h_idx == 3 and (x, y) in front_ring_mask and y >= 12:
                # Front circular iron face of frontmost hoop
                if rel_x < -3 and rel_y < 1:
                    col = steel[5]
                elif rel_x < 2 and rel_y < 4:
                    col = steel[4]
                elif rel_x < 4 and rel_y < 7:
                    col = steel[3]
                else:
                    col = steel[2]
            else:
                # Broad curved upper/side cylindrical surface of each hoop
                if -7 <= rel_x <= -3 and y <= cy1 - 3:
                    col = steel[6] if -5.5 <= rel_x <= -4.0 else steel[5]
                elif rel_x < 2 and y <= cy1 - 1:
                    col = steel[4]
                elif rel_x < 6:
                    col = steel[3]
                else:
                    col = steel[2] if y < cy1 + 2 else steel[1]
            put(img, x, y, col)

    # Lap-joint rivets on the front hoop face for crisp forge detail
    put(img, 6, 18, steel[6])
    put(img, 6, 19, steel[1])
    put(img, 25, 20, steel[5])
    put(img, 25, 21, steel[1])

    # Wedge-shaped oak chocks on left (x=1..10) and right (x=21..30) cradling all 4 hoops
    # Left chock: 3/4 sloped top wedge plane (y=17..26) + front triangular wedge face (y=23..29)
    left_chock = set()
    for y in range(17, 30):
        x_outer = 2 if y < 22 else 1
        # Inner boundary tucks right under the lower curve of the iron hoops
        for x in range(x_outer, 11):
            if (x, y) in hoop_occupied:
                break
            # Top back slope cut so it looks like a 3D wedge block
            if y < 19 and x < 3:
                continue
            if y == 17 and x < 4:
                continue
            left_chock.add((x, y))

    for (x, y) in left_chock:
        # Outline outer/top/bottom boundaries; keep flush contact against steel[0]
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in left_chock and (nx, ny) not in hoop_occupied:
                is_edge = True
                break
        if is_edge or y == 29 or x == 1:
            put(img, x, y, wood[0])
        else:
            # Diagonal ridge separating 3/4 sloped top plane from front triangular wedge face
            ridge_y = 27 - int((x - 1) * 0.75)
            if y < ridge_y:
                # Top sloped oak wedge surface lit from top-left
                col = wood[5] if (x + y) % 4 != 0 else wood[4]
                if y == ridge_y - 1:
                    col = wood[6]
            elif y == ridge_y:
                col = wood[6] if x <= 4 else wood[5]
            else:
                # Front triangular oak wedge face
                col = wood[3] if y < 27 else wood[2]
                if x >= 7:
                    col = wood[2]
            put(img, x, y, col)

    # Right chock: mirror wedge on x=21..30, shaded darker on right side
    right_chock = set()
    for y in range(17, 30):
        x_outer = 29 if y < 22 else 30
        for x in range(x_outer, 20, -1):
            if (x, y) in hoop_occupied:
                break
            if y < 19 and x > 28:
                continue
            if y == 17 and x > 27:
                continue
            right_chock.add((x, y))

    for (x, y) in right_chock:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in right_chock and (nx, ny) not in hoop_occupied:
                is_edge = True
                break
        if is_edge or y == 29 or x == 30:
            put(img, x, y, wood[0])
        else:
            mx = 31 - x
            ridge_y = 27 - int((mx - 1) * 0.75)
            if y < ridge_y:
                col = wood[4] if (x + y) % 4 != 0 else wood[3]
            elif y == ridge_y:
                col = wood[5] if mx >= 4 else wood[4]
            else:
                col = wood[2] if y < 27 else wood[1]
            put(img, x, y, col)

    # Tan binding lashing tightly across all four upper rims (x=13..18, y=2..13)
    # Leaves open ground window y=14..18 completely unobstructed!
    for y in range(2, 14):
        for x in range(13, 19):
            if y == 2 and x in (13, 18):
                continue
            if y == 13 and x in (13, 18):
                continue
            if x in (13, 18) or y in (2, 13):
                put(img, x, y, cream[0])
            elif y in (6, 7):
                # Horizontal cross-cinch knot binding the vertical wraps
                if x == 14:
                    put(img, x, y, cream[5])
                elif x in (15, 16):
                    put(img, x, y, cream[4] if y == 6 else cream[3])
                else:
                    put(img, x, y, cream[2])
            else:
                # Parallel rope strands wrapping front-to-back over the 4 hoops
                if x == 14:
                    col = cream[4] if y < 10 else cream[3]
                elif x == 15:
                    col = cream[2] if y % 2 == 0 else cream[4]
                elif x == 16:
                    col = cream[4] if y < 9 else cream[3]
                else:
                    col = cream[2] if y < 11 else cream[1]
                if y == 12:
                    col = cream[1]
                put(img, x, y, col)

    return img


def draw_coil_link(img, cx, cy, rx, ry):
    """Draws one heavy 3/4 charcoal iron chain link with silver upper edges."""
    kuro = PAL["kuro"]
    silver_peak = PAL["steel"][6]

    mask = set()
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(img.size[0] - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(img.size[1] - 1, int(math.ceil(cy + ry + 1)))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                mask.add((x, y))

    for (x, y) in mask:
        is_border = any(
            (x + dx, y + dy) not in mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, kuro[0])
            continue

        dx = x - cx
        dy = y - cy

        # Dark recessed link slot in center of coiled link
        if abs(dx) <= rx - 2.4 and -0.45 <= dy <= 0.35:
            put(img, x, y, kuro[0])
        # Silver upper edge of back bar
        elif dy < -0.45:
            if dx < -0.5:
                put(img, x, y, silver_peak if dx > -2.5 else kuro[7])
            elif dx < 1.8:
                put(img, x, y, kuro[6])
            else:
                put(img, x, y, kuro[5])
        # Silver upper edge of front bar (just below center slot)
        elif 0.35 < dy <= 1.15 and abs(dx) <= rx - 1.7:
            put(img, x, y, kuro[6] if dx < 0.8 else kuro[5])
        # Left outer shoulder highlight
        elif dx < -rx + 2.3 and dy <= 0.6:
            put(img, x, y, kuro[6] if dy < 0 else kuro[4])
        # Heavy charcoal vertical front thickness & shaded right curve
        else:
            put(img, x, y, kuro[2] if dx < 0.5 else kuro[1])


def draw_chain_coil():
    """fa-forge-chain-coil: 32x16 px.
    Oversized charcoal iron links form a low oval coil on the ground,
    with silver upper edges and one open-centered end link jutting out in front.
    """
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    kuro = PAL["kuro"]
    silver_peak = PAL["steel"][6]
    shadow = PAL["asphalt"][0]

    # Coiled oversized links in strict back-to-front painter's order
    coil_links = [
        (14.5, 3.3, 4.9, 2.4),  # Back-center crest
        (8.5, 4.2, 4.7, 2.4),   # Back-left
        (20.5, 4.3, 4.8, 2.4),  # Back-right
        (23.8, 6.8, 4.3, 2.5),  # Right bend turning inward
        (18.0, 6.8, 4.7, 2.4),  # Inner coiled turn (right-center)
        (12.0, 6.8, 4.7, 2.4),  # Inner coiled turn (left-center)
        (5.8, 7.6, 4.3, 2.6),   # Left bend turning forward
        (10.0, 9.8, 4.9, 2.6),  # Front-left link resting on ground
        (15.6, 10.0, 4.7, 2.5), # Front-center connector link
    ]

    for cx, cy, rx, ry in coil_links:
        draw_coil_link(img, cx, cy, rx, ry)

    # Hand-sculpted oversized front end link jutting out in front (x=18..29, y=7..14)
    # with an open transparent center at x=21..25, y=10
    # Clear destination zone so the open center stays 100% transparent
    for y in range(8, 15):
        for x in range(19, 30):
            if x == 19 and y in (8, 14):
                continue
            put(img, x, y, TRANSPARENT)

    # Top outline & silver upper edge of back bar (y=7..9)
    for x in range(20, 28):
        put(img, x, 7, kuro[0])

    put(img, 19, 8, kuro[0])
    for x, col in [
        (20, silver_peak),
        (21, kuro[7]),
        (22, kuro[7]),
        (23, kuro[6]),
        (24, kuro[6]),
        (25, kuro[5]),
        (26, kuro[5]),
        (27, kuro[3]),
    ]:
        put(img, x, 8, col)
    put(img, 28, 8, kuro[0])

    put(img, 18, 9, kuro[0])
    put(img, 19, 9, kuro[6])
    put(img, 20, 9, kuro[2])
    for x in range(21, 26):
        put(img, x, 9, kuro[0])  # inner upper outline above open center
    put(img, 26, 9, kuro[6])
    put(img, 27, 9, kuro[4])
    put(img, 28, 9, kuro[2])
    put(img, 29, 9, kuro[0])

    # Open center row (y=10): x=21..25 remains TRANSPARENT (alpha=0)
    put(img, 18, 10, kuro[0])
    put(img, 19, 10, kuro[4])
    put(img, 20, 10, kuro[0])
    for x in range(21, 26):
        put(img, x, 10, TRANSPARENT)
    put(img, 26, 10, kuro[0])
    put(img, 27, 10, kuro[5])
    put(img, 28, 10, kuro[2])
    put(img, 29, 10, kuro[0])

    # Inner lower outline below open center (y=11)
    put(img, 18, 11, kuro[0])
    put(img, 19, 11, kuro[5])
    put(img, 20, 11, kuro[3])
    for x in range(21, 26):
        put(img, x, 11, kuro[0])
    put(img, 26, 11, kuro[6])
    put(img, 27, 11, kuro[3])
    put(img, 28, 11, kuro[1])
    put(img, 29, 11, kuro[0])

    # Silver upper edge of front bar (y=12)
    put(img, 19, 12, kuro[0])
    for x, col in [
        (20, kuro[6]),
        (21, silver_peak),
        (22, kuro[7]),
        (23, kuro[7]),
        (24, kuro[6]),
        (25, kuro[5]),
        (26, kuro[5]),
        (27, kuro[3]),
        (28, kuro[1]),
    ]:
        put(img, x, 12, col)
    put(img, 29, 12, kuro[0])

    # Thick charcoal iron front face (y=13) & bottom outline (y=14)
    put(img, 19, 13, kuro[0])
    for x, col in [
        (20, kuro[3]),
        (21, kuro[3]),
        (22, kuro[2]),
        (23, kuro[2]),
        (24, kuro[2]),
        (25, kuro[1]),
        (26, kuro[1]),
        (27, kuro[1]),
    ]:
        put(img, x, 13, col)
    put(img, 28, 13, kuro[0])

    for x in range(20, 28):
        put(img, x, 14, kuro[0])

    # Over-under chain interlock: right nose of front-center link loops over x=18..19
    put(img, 18, 10, kuro[5])
    put(img, 19, 10, kuro[3])
    put(img, 20, 10, kuro[0])

    # Soft opaque contact shadow directly underneath bottom edges of coil & jutting link
    for x in range(3, 29):
        for y in range(9, 15):
            if y == 10 and 21 <= x <= 25:
                continue
            if img.getpixel((x, y))[3] == 255 and img.getpixel((x, y + 1))[3] == 0:
                if y >= 10 and not (y + 1 == 10 and 21 <= x <= 25):
                    put(img, x, y + 1, shadow)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-forge-sand-mold", (32, 32), draw_sand_mold()),
        ("fa-forge-hoop-bundle", (32, 32), draw_hoop_bundle()),
        ("fa-forge-chain-coil", (32, 16), draw_chain_coil()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()