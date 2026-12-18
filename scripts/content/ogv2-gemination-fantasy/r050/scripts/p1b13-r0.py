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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


P = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def px(img, x, y, c):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), c)


def hline(img, x1, x2, y, c):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, c)


def vline(img, x, y1, y2, c):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, c)


def rect(img, x1, y1, x2, y2, c):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, c)


def fill_ellipse(img, cx, cy, rx, ry, c):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_malt_sack(img, x_base, neck_cx, is_right=False):
    straw = P["straw"]
    brick = P["brick"]

    # Ruffled top mouth above tied neck (3/4 view showing gathered opening)
    # y = 1: flared pleated tips
    px(img, neck_cx - 2, 1, straw[0])
    px(img, neck_cx - 1, 1, straw[0])
    px(img, neck_cx + 1, 1, straw[0])
    px(img, neck_cx + 2, 1, straw[0])

    # y = 2: top ruffled lip showing pleated sack interior
    hline(img, neck_cx - 3, neck_cx + 3, 2, straw[0])
    px(img, neck_cx - 2, 2, straw[5])
    px(img, neck_cx - 1, 2, straw[4])
    px(img, neck_cx, 2, straw[1])
    px(img, neck_cx + 1, 2, straw[4])
    px(img, neck_cx + 2, 2, straw[3] if not is_right else straw[2])

    # y = 3: gathered pleats pinching into the rope tie
    hline(img, neck_cx - 2, neck_cx + 2, 3, straw[0])
    px(img, neck_cx - 1, 3, straw[4])
    px(img, neck_cx, 3, straw[2])
    px(img, neck_cx + 1, 3, straw[3])

    # Bulging sack body spans y = 6..16
    row_spans = {
        6: (x_base + 4, x_base + 12),
        7: (x_base + 2, x_base + 14),
        8: (x_base + 1, x_base + 15),
        9: (x_base + 0, x_base + 16),
        10: (x_base + 0, x_base + 17),
        11: (x_base + 0, x_base + 17),
        12: (x_base + 0, x_base + 17),
        13: (x_base + 0, x_base + 17),
        14: (x_base + 0, x_base + 17),
        15: (x_base + 1, x_base + 16),
        16: (x_base + 2, x_base + 15),
    }

    for y, (xl, xr) in row_spans.items():
        width = xr - xl
        for x in range(xl, xr + 1):
            # Outline boundary checks
            is_border = (x == xl or x == xr or y == 16)
            if y == 6 and (x <= xl + 1 or x >= xr - 1):
                is_border = True
            elif y > 6:
                prev_l, prev_r = row_spans[y - 1]
                if x < prev_l or x > prev_r:
                    is_border = True
            if y < 16:
                next_l, next_r = row_spans[y + 1]
                if x < next_l or x > next_r:
                    is_border = True

            if is_border:
                px(img, x, y, straw[0])
                continue

            u = (x - xl) / float(max(1, width))
            # Top-left 3/4 lighting across plump burlap volume
            if y <= 9:
                if u < 0.42:
                    col = straw[5] if not (is_right and u > 0.30) else straw[4]
                elif u < 0.72:
                    col = straw[4]
                else:
                    col = straw[3] if not is_right else straw[2]
            elif y <= 13:
                if u < 0.28:
                    col = straw[5] if (y <= 11 and not is_right) else straw[4]
                elif u < 0.65:
                    col = straw[3]
                elif u < 0.84:
                    col = straw[2]
                else:
                    col = straw[1]
            else:
                # Lower tucked belly resting on oak seat
                if u < 0.35:
                    col = straw[3]
                elif u < 0.72:
                    col = straw[2]
                else:
                    col = straw[1]

            # Subtle burlap weave texture
            if 8 <= y <= 14 and xl + 2 <= x <= xr - 3:
                if (x + y * 2) % 5 == 0 and col == straw[3]:
                    col = straw[4]
                elif (x * 3 + y) % 7 == 0 and col == straw[4]:
                    col = straw[3]

            px(img, x, y, col)

    # Gather folds radiating downward from the tied neck
    px(img, neck_cx - 2, 6, straw[2])
    px(img, neck_cx - 3, 7, straw[2])
    px(img, neck_cx, 6, straw[1])
    px(img, neck_cx, 7, straw[2])
    px(img, neck_cx, 8, straw[3])
    px(img, neck_cx + 2, 6, straw[1])
    px(img, neck_cx + 3, 7, straw[2])

    # Classic woven grain/malt sack stripe dashes across belly
    for dx in (-4, -2, 0, 2, 4):
        sx = x_base + 8 + dx
        shade = brick[4] if dx < 0 else (brick[3] if dx <= 2 else brick[2])
        px(img, sx, 12, shade)

    # Tied twine cord pinching the neck at y = 4..5
    hline(img, neck_cx - 2, neck_cx + 2, 4, brick[1])
    px(img, neck_cx - 1, 4, brick[5])
    px(img, neck_cx, 4, brick[4])
    px(img, neck_cx + 1, 4, brick[3])

    hline(img, neck_cx - 2, neck_cx + 2, 5, brick[0])
    px(img, neck_cx - 1, 5, brick[4])
    px(img, neck_cx, 5, brick[3])
    px(img, neck_cx + 1, 5, brick[2])

    # Small knotted twine tail
    knot_dir = -1 if not is_right else 1
    px(img, neck_cx + 2 * knot_dir, 5, brick[4])
    px(img, neck_cx + 3 * knot_dir, 6, brick[2])


def draw_bobbin_leg(img, xc, y_top, is_right_leg=False):
    wood = P["wood"]
    # 9-row triple-bobbin turned front oak leg: y_top .. y_top + 8 (width alternates 5 -> 7 -> 5 -> 7 -> 5 -> 7 -> 5)
    profile = [
        (0, 2, True),   # y+0: top neck under seat
        (1, 3, False),  # y+1: bobbin 1 upper
        (2, 3, False),  # y+2: bobbin 1 lower
        (3, 2, True),   # y+3: turned groove
        (4, 3, False),  # y+4: bobbin 2 upper
        (5, 3, False),  # y+5: bobbin 2 lower
        (6, 2, True),   # y+6: turned groove
        (7, 3, False),  # y+7: bun foot bead
        (8, 2, True),   # y+8: foot base
    ]
    for dy, half_w, is_neck in profile:
        y = y_top + dy
        for dx in range(-half_w, half_w + 1):
            x = xc + dx
            if dx == -half_w or dx == half_w or dy == 8:
                px(img, x, y, wood[0])
            elif is_neck:
                if dx < 0:
                    px(img, x, y, wood[2])
                elif dx == 0:
                    px(img, x, y, wood[1])
                else:
                    px(img, x, y, wood[0])
            else:
                # Fat turned bobbin bead with crisp top-left highlight
                is_upper_bead_row = dy in (1, 4, 7)
                if dx == -2:
                    px(img, x, y, wood[5] if is_upper_bead_row else wood[4])
                elif dx == -1:
                    hi = wood[6] if (is_upper_bead_row and not is_right_leg) else wood[5]
                    px(img, x, y, hi)
                elif dx == 0:
                    px(img, x, y, wood[4] if is_upper_bead_row else wood[3])
                elif dx == 1:
                    px(img, x, y, wood[3] if is_upper_bead_row else wood[2])
                else:
                    px(img, x, y, wood[1])


def make_tavern_bobbin_leg_settle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = P["wood"]
    darkwood = P["darkwood"]
    asphalt = P["asphalt"]

    # 1. Soft opaque contact shadows on floor
    hline(img, 6, 11, 26, asphalt[1])
    hline(img, 36, 41, 26, asphalt[1])
    rect(img, 10, 28, 37, 29, asphalt[1])
    hline(img, 13, 34, 28, asphalt[0])

    # Front leg contact shadows
    rect(img, 4, 29, 10, 31, asphalt[1])
    hline(img, 5, 9, 30, asphalt[0])
    rect(img, 37, 29, 43, 31, asphalt[1])
    hline(img, 38, 42, 30, asphalt[0])

    # 2. Rear oak feet peeking behind in 3/4 depth
    for rx in (7, 37):
        rect(img, rx, 23, rx + 3, 25, darkwood[0])
        px(img, rx + 1, 23, darkwood[3])
        px(img, rx + 2, 23, darkwood[2])
        px(img, rx + 1, 24, darkwood[2])
        px(img, rx + 2, 24, darkwood[1])

    # 3. Low oak settle backrest rail & corner posts behind cushions
    rect(img, 3, 4, 44, 14, wood[0])
    # Top plane of low oak back rail (y = 5..6)
    hline(img, 4, 43, 5, wood[5])
    hline(img, 4, 43, 6, wood[4])
    # Left & right back corner post caps (3/4 top surface)
    rect(img, 4, 4, 6, 5, wood[6])
    px(img, 3, 4, wood[0])
    px(img, 7, 4, wood[0])
    rect(img, 41, 4, 43, 5, wood[5])
    px(img, 40, 4, wood[0])
    px(img, 44, 4, wood[0])
    # Shaded backboard behind sacks
    rect(img, 5, 7, 42, 14, wood[2])
    vline(img, 4, 6, 14, wood[4])
    vline(img, 43, 6, 14, wood[1])

    # 4. Deep plank oak seat (clear 3/4 top plane: y = 14..21)
    rect(img, 4, 14, 43, 21, wood[0])
    for y in range(15, 21):
        for x in range(5, 43):
            u = (x - 5) / 37.0
            base = wood[5] if u < 0.35 else (wood[4] if u < 0.78 else wood[3])
            # Wood grain variations
            if (x * 5 + y * 3) % 11 == 0:
                base = wood[3] if base == wood[4] else wood[4]
            px(img, x, y, base)

    # Distinct deep seat plank seams running horizontally across top plane
    hline(img, 5, 42, 17, wood[2])
    hline(img, 5, 32, 18, wood[5])
    hline(img, 5, 42, 19, wood[2])
    hline(img, 6, 35, 20, wood[6])
    hline(img, 36, 42, 20, wood[5])

    # Cast shadow on deep plank seat directly beneath & forward-right of the malt sacks
    hline(img, 7, 41, 16, wood[1])
    hline(img, 8, 22, 17, wood[1])
    hline(img, 25, 41, 17, wood[1])
    px(img, 23, 17, wood[2])
    px(img, 24, 17, wood[2])

    # Oak dowel pegs near plank ends
    for py in (16, 18, 20):
        px(img, 8, py, wood[2])
        px(img, 39, py, wood[1])

    # Front bullnose seat edge & apron rail (y = 21..23)
    hline(img, 4, 43, 21, wood[0])
    hline(img, 5, 28, 21, wood[5])
    hline(img, 29, 42, 21, wood[4])

    rect(img, 4, 22, 43, 23, wood[0])
    hline(img, 5, 26, 22, wood[3])
    hline(img, 27, 42, 22, wood[2])
    # Subtle scalloped under-apron detail between front legs
    hline(img, 12, 35, 23, wood[0])
    px(img, 11, 23, (0, 0, 0, 0))
    px(img, 36, 23, (0, 0, 0, 0))
    px(img, 23, 23, (0, 0, 0, 0))
    px(img, 24, 23, (0, 0, 0, 0))

    # 5. Two bulging malt sacks tied at the neck forming the back cushions
    draw_malt_sack(img, x_base=6, neck_cx=14, is_right=False)
    draw_malt_sack(img, x_base=24, neck_cx=33, is_right=True)
    # Deep cleft accent between the two pressed cushions
    vline(img, 23, 10, 15, P["straw"][0])
    vline(img, 24, 10, 15, P["straw"][0])

    # 6. Low oak side armrests & turned bobbin arm supports framing the deep seat
    # Left armrest (3/4 perspective stepping forward from back post to front seat corner)
    rect(img, 2, 10, 6, 15, wood[0])
    rect(img, 3, 11, 5, 14, wood[5])
    vline(img, 3, 11, 14, wood[6])
    # Turned bobbin front support post under left armrest (y = 15..20)
    for ay, aw, ashade in ((15, 1, wood[2]), (16, 2, wood[5]), (17, 2, wood[4]), (18, 1, wood[2]), (19, 2, wood[5]), (20, 1, wood[2])):
        hline(img, 4 - aw, 4 + aw, ay, wood[0])
        hline(img, 4 - aw + 1, 4 + aw - 1, ay, ashade)
        if aw == 2:
            px(img, 3, ay, wood[6] if ay in (16, 19) else wood[5])

    # Right armrest
    rect(img, 41, 10, 45, 15, wood[0])
    rect(img, 42, 11, 44, 14, wood[4])
    vline(img, 44, 11, 14, wood[2])
    # Turned bobbin front support post under right armrest (y = 15..20)
    for ay, aw, ashade in ((15, 1, wood[1]), (16, 2, wood[4]), (17, 2, wood[3]), (18, 1, wood[1]), (19, 2, wood[4]), (20, 1, wood[1])):
        hline(img, 43 - aw, 43 + aw, ay, wood[0])
        hline(img, 43 - aw + 1, 43 + aw - 1, ay, ashade)
        if aw == 2:
            px(img, 42, ay, wood[5] if ay in (16, 19) else wood[4])

    # 7. Thick turned bobbin front legs (7px wide, triple-beaded turnings)
    draw_bobbin_leg(img, xc=7, y_top=22, is_right_leg=False)
    draw_bobbin_leg(img, xc=40, y_top=22, is_right_leg=True)

    return img


def draw_orange_slice(img, cx, cy):
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    maple = P["maple"]

    # Wet dark cider meniscus ring around slice
    for dy in (-2, -1, 0, 1, 2):
        hw = 2 if abs(dy) == 2 else (3 if abs(dy) == 1 else 4)
        for dx in range(-hw, hw + 1):
            px(img, cx + dx, cy + dy, maple[0])

    # 7x5 foreshortened broad orange wheel
    # Row cy - 2 (top bright orange rind)
    px(img, cx - 1, cy - 2, orange[4])
    px(img, cx, cy - 2, orange[5])
    px(img, cx + 1, cy - 2, orange[4])

    # Row cy - 1 (rind, pith spoke, juicy flesh segments)
    px(img, cx - 2, cy - 1, orange[5])
    px(img, cx - 1, cy - 1, orange[3])
    px(img, cx, cy - 1, yellow[5])
    px(img, cx + 1, cy - 1, red[3])
    px(img, cx + 2, cy - 1, orange[4])

    # Row cy (widest equator with cream pith hub & juicy flesh pockets)
    px(img, cx - 3, cy, orange[5])
    px(img, cx - 2, cy, yellow[4])
    px(img, cx - 1, cy, red[3])
    px(img, cx, cy, cream[6])
    px(img, cx + 1, cy, orange[3])
    px(img, cx + 2, cy, yellow[4])
    px(img, cx + 3, cy, orange[3])

    # Row cy + 1
    px(img, cx - 2, cy + 1, orange[4])
    px(img, cx - 1, cy + 1, red[3])
    px(img, cx, cy + 1, yellow[4])
    px(img, cx + 1, cy + 1, orange[2])
    px(img, cx + 2, cy + 1, orange[3])

    # Row cy + 2 (bottom orange rind submerged slightly in cider)
    px(img, cx - 1, cy + 2, orange[3])
    px(img, cx, cy + 2, orange[4])
    px(img, cx + 1, cy + 2, orange[2])


def make_cider_mulling_orange():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    orange = P["orange"]
    brick = P["brick"]
    maple = P["maple"]
    darkwood = P["darkwood"]
    kuro = P["kuro"]
    steel = P["steel"]
    asphalt = P["asphalt"]

    # 1. Soft contact shadow on ground beneath pot and 3 feet
    fill_ellipse(img, 15.5, 28.5, 11.5, 2.1, asphalt[1])
    fill_ellipse(img, 15.5, 28.5, 8.5, 1.3, asphalt[0])
    rect(img, 4, 28, 7, 29, asphalt[0])
    rect(img, 24, 28, 27, 29, asphalt[0])
    rect(img, 14, 30, 17, 30, asphalt[0])

    # 2. Left & right black cast-iron feet beneath the belly
    # Left foot (x = 4..7, y = 24..28)
    rect(img, 4, 25, 7, 28, kuro[0])
    px(img, 5, 24, kuro[0])
    px(img, 6, 24, kuro[0])
    px(img, 5, 25, kuro[3])
    px(img, 6, 25, kuro[2])
    px(img, 5, 26, kuro[3])
    px(img, 6, 26, kuro[1])
    px(img, 4, 27, kuro[3])
    px(img, 5, 27, kuro[2])
    px(img, 6, 27, kuro[1])

    # Right foot (x = 24..27, y = 24..28)
    rect(img, 24, 25, 27, 28, kuro[0])
    px(img, 25, 24, kuro[0])
    px(img, 26, 24, kuro[0])
    px(img, 25, 25, kuro[2])
    px(img, 26, 25, kuro[1])
    px(img, 25, 26, kuro[2])
    px(img, 26, 26, kuro[1])
    px(img, 25, 27, kuro[2])
    px(img, 26, 27, kuro[1])

    # 3. Low hammered copper pot belly (y = 13..26)
    belly_spans = {
        13: (3, 28),
        14: (3, 28),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (3, 28),
        23: (4, 27),
        24: (5, 26),
        25: (7, 24),
        26: (10, 21),
    }

    for y, (xl, xr) in belly_spans.items():
        w = xr - xl
        for x in range(xl, xr + 1):
            is_border = (x == xl or x == xr or y == 26)
            if y < 26:
                nl, nr = belly_spans[y + 1]
                if x < nl or x > nr:
                    is_border = True
            if is_border:
                px(img, x, y, orange[0])
                continue

            u = (x - xl) / float(max(1, w))
            # Burnished copper cylindrical + spherical belly shading
            if y == 25:
                col = orange[2] if (0.18 <= u <= 0.42) else orange[1]
            else:
                if u < 0.11:
                    col = orange[2]
                elif u < 0.22:
                    col = orange[4]
                elif u < 0.34:
                    col = orange[5] if (18 <= y <= 22) else orange[4]
                elif u < 0.60:
                    col = orange[3]
                elif u < 0.78:
                    col = orange[2]
                elif u < 0.90:
                    col = orange[1]
                else:
                    col = brick[2] if (18 <= y <= 22) else brick[1]

                # Subtle hammered copper dimple facets
                if 18 <= y <= 23 and 0.34 <= u < 0.74:
                    if (x * 2 + y * 3) % 7 == 0 and col == orange[3]:
                        col = orange[4] if u < 0.50 else orange[2]

            px(img, x, y, col)

    # 4. Front-center black cast-iron foot emerging beneath front belly (x = 14..17, y = 26..30)
    rect(img, 14, 26, 17, 30, kuro[0])
    px(img, 15, 26, kuro[2])
    px(img, 16, 26, kuro[1])
    px(img, 15, 27, kuro[3])
    px(img, 16, 27, kuro[2])
    px(img, 15, 28, kuro[3])
    px(img, 16, 28, kuro[1])
    px(img, 15, 29, kuro[2])
    px(img, 16, 29, kuro[1])

    # 5. Rolled copper rim & wide 3/4 pot opening (cx = 15.5, cy = 13.5, rx = 13.0, ry = 5.8)
    rcx, rcy = 15.5, 13.5
    orx, ory = 13.0, 5.8
    irx, iry = 11.1, 4.4

    # Under-lip shadow just beneath the front rolled copper rim
    for y in range(15, 21):
        for x in range(3, 29):
            od = ((x - rcx) / orx) ** 2 + ((y - rcy) / ory) ** 2
            od_above = ((x - rcx) / orx) ** 2 + ((y - 1 - rcy) / ory) ** 2
            if od > 1.0 and od_above <= 1.0 and y > rcy:
                if xl <= x <= xr:
                    px(img, x, y, orange[1] if x < 22 else brick[1])

    for y in range(7, 21):
        for x in range(2, 30):
            od = ((x - rcx) / orx) ** 2 + ((y - rcy) / ory) ** 2
            idist = ((x - rcx) / irx) ** 2 + ((y - (rcy + 0.2)) / iry) ** 2
            if od <= 1.0 and idist > 1.0:
                # Check if outer edge of rolled rim
                is_outer = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - rcx) / orx) ** 2 + ((ny - rcy) / ory) ** 2 > 1.0:
                        is_outer = True
                        break
                if is_outer:
                    px(img, x, y, orange[0])
                else:
                    u = (x - 3) / 25.0
                    if u < 0.35:
                        px(img, x, y, orange[5] if y >= rcy else orange[4])
                    elif u < 0.72:
                        px(img, x, y, orange[4] if y >= rcy else orange[3])
                    else:
                        px(img, x, y, orange[2] if y >= rcy else orange[1])
            elif idist <= 1.0:
                # Inside pot opening: upper inner copper wall + dark spiced cider surface
                cider_d = ((x - rcx) / (irx - 0.3)) ** 2 + ((y - (rcy + 0.9)) / (iry - 0.5)) ** 2
                if y <= 10 or cider_d > 1.0:
                    # Inner copper wall (top-left light hits inner RIGHT wall)
                    u = (x - 5) / 21.0
                    if u < 0.30:
                        px(img, x, y, orange[1])
                    elif u < 0.65:
                        px(img, x, y, orange[2])
                    else:
                        px(img, x, y, orange[4] if y == 10 else orange[3])
                else:
                    # Rich dark mulled cider liquid
                    if (x + y) % 7 == 0:
                        px(img, x, y, brick[1])
                    elif y >= 17:
                        px(img, x, y, maple[1])
                    elif x <= 7 or y == 11:
                        px(img, x, y, darkwood[1])
                    else:
                        px(img, x, y, maple[0])

    # 6. Three broad orange slices floating clearly on the dark cider
    draw_orange_slice(img, cx=10, cy=12)
    draw_orange_slice(img, cx=21, cy=12)
    draw_orange_slice(img, cx=15, cy=15)

    # Tiny floating clove/spice specks & warm cider shimmer
    px(img, 15, 11, darkwood[0])
    px(img, 16, 11, orange[2])
    px(img, 8, 16, orange[1])
    px(img, 22, 16, brick[2])

    # 7. Side handle lugs & high arched iron handle over the opening
    # Left handle ear/lug
    rect(img, 1, 12, 3, 15, kuro[0])
    px(img, 2, 13, kuro[3])
    px(img, 2, 14, kuro[2])
    px(img, 3, 14, orange[5])

    # Right handle ear/lug
    rect(img, 28, 12, 30, 15, kuro[0])
    px(img, 29, 13, kuro[2])
    px(img, 29, 14, kuro[1])
    px(img, 28, 14, orange[3])

    # High wrought-iron bail arch rising cleanly from y = 12 up to y = 1..2
    arch_cols = {
        2: (8, 12),
        3: (6, 9),
        4: (4, 6),
        5: (3, 5),
        6: (3, 4),
        7: (2, 4),
        8: (2, 3),
        9: (1, 3),
        10: (1, 3),
        11: (1, 2),
        12: (1, 2),
        19: (1, 2),
        20: (1, 2),
        21: (1, 3),
        22: (1, 3),
        23: (2, 3),
        24: (2, 4),
        25: (3, 4),
        26: (3, 5),
        27: (4, 6),
        28: (6, 9),
        29: (8, 12),
    }
    for x, (yt, yb) in arch_cols.items():
        for y in range(yt, yb + 1):
            if y == yt and x < 26:
                px(img, x, y, steel[3] if x < 16 else kuro[3])
            elif y == yb:
                px(img, x, y, kuro[0])
            else:
                px(img, x, y, kuro[2] if x < 20 else kuro[1])

    # Thickened forged grip collar at top center of arch (x = 13..18, y = 1..3)
    rect(img, 13, 1, 18, 3, kuro[0])
    hline(img, 14, 17, 1, steel[4])
    hline(img, 13, 18, 2, kuro[3])
    px(img, 13, 1, kuro[2])
    px(img, 18, 2, kuro[1])

    return img


def draw_scoring_ball(img, x0, y0, ramp6, has_upper_ball=False):
    r0, r1, r2, r3, r4, r5 = ramp6
    # Crisp 10x6 3D sphere template (0..5 indices into 6-shade ramp)
    rows = [
        "..000000..",
        ".04543320.",
        "0455433210",
        "0344332110",
        ".02322110.",
        "..000000..",
    ]
    shades = {"0": r0, "1": r1, "2": r2, "3": r3, "4": r4, "5": r5}
    for dy, row_str in enumerate(rows):
        for dx, ch in enumerate(row_str):
            if ch != ".":
                col = shades[ch]
                # Subtle contact shadow directly beneath an upper stacked ball
                if has_upper_ball and dy == 1 and 3 <= dx <= 6:
                    col = r2 if dx <= 4 else r1
                px(img, x0 + dx, y0 + dy, col)


def draw_peg_rod_segment(img, x_left, y_top, y_bot, ball_outline_col, ring_ys=()):
    cedar = P["cedar"]
    for y in range(y_top, y_bot + 1):
        if y == y_bot:
            # Rounded cylinder base entering the drilled top hole of the ball
            px(img, x_left, y, ball_outline_col)
            px(img, x_left + 1, y, cedar[4])
            px(img, x_left + 2, y, cedar[2])
            px(img, x_left + 3, y, ball_outline_col)
        elif y in ring_ys:
            # Subtle turned score-mark ring on bare wooden dowel
            px(img, x_left, y, cedar[0])
            px(img, x_left + 1, y, cedar[3])
            px(img, x_left + 2, y, cedar[1])
            px(img, x_left + 3, y, cedar[0])
        else:
            px(img, x_left, y, cedar[0])
            px(img, x_left + 1, y, cedar[5])
            px(img, x_left + 2, y, cedar[3])
            px(img, x_left + 3, y, cedar[0])


def draw_rod_finial(img, x_left, is_right=False):
    cedar = P["cedar"]
    # Turned wooden finial knob at y = 1..3 (6px wide: x_left - 1 .. x_left + 4)
    # y = 1: visible 3/4 top cap
    px(img, x_left, 1, cedar[0])
    px(img, x_left + 1, 1, cedar[6] if not is_right else cedar[5])
    px(img, x_left + 2, 1, cedar[5] if not is_right else cedar[4])
    px(img, x_left + 3, 1, cedar[0])

    # y = 2: widest turned knob equator
    px(img, x_left - 1, 2, cedar[0])
    px(img, x_left, 2, cedar[6] if not is_right else cedar[5])
    px(img, x_left + 1, 2, cedar[5])
    px(img, x_left + 2, 2, cedar[3])
    px(img, x_left + 3, 2, cedar[2])
    px(img, x_left + 4, 2, cedar[0])

    # y = 3: neck collar above shaft
    px(img, x_left, 3, cedar[0])
    px(img, x_left + 1, 3, cedar[3])
    px(img, x_left + 2, 3, cedar[1])
    px(img, x_left + 3, 3, cedar[0])


def make_innkeepers_peg_scoreboard():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    red = P["red"]
    cream = P["cream"]
    yellow = P["yellow"]
    asphalt = P["asphalt"]

    # 1. Soft contact shadow on table/bar surface
    rect(img, 3, 29, 28, 30, asphalt[1])
    hline(img, 2, 29, 29, asphalt[1])
    hline(img, 4, 27, 29, asphalt[0])

    # 2. Broad oak foot in 3/4 top-down perspective (top plane y = 18..25, front face y = 25..29)
    # Back outline & subtle perspective splay
    hline(img, 4, 27, 18, wood[0])
    for y in range(19, 25):
        xl = 3 if y <= 20 else 2
        xr = 28 if y <= 20 else 29
        px(img, xl, y, wood[0])
        px(img, xr, y, wood[0])
        for x in range(xl + 1, xr):
            u = (x - 3) / 25.0
            if y == 19:
                col = wood[6] if u < 0.55 else wood[5]
            else:
                col = wood[5] if u < 0.45 else wood[4]
                if (x * 3 + y * 5) % 9 == 0:
                    col = wood[4] if col == wood[5] else wood[3]
            px(img, x, y, col)

    # Cast shadows from both ball stacks onto the broad oak foot top plane
    rect(img, 6, 21, 15, 23, wood[2])
    rect(img, 7, 21, 14, 22, wood[1])
    rect(img, 18, 21, 27, 23, wood[2])
    rect(img, 19, 21, 26, 22, wood[1])

    # Chamfered front bevel of oak foot (y = 25)
    px(img, 2, 25, wood[0])
    px(img, 29, 25, wood[0])
    hline(img, 3, 18, 25, wood[6])
    hline(img, 19, 28, 25, wood[5])
    # Carved tally notches on front bevel below each rod
    for nx in (8, 11, 20, 23):
        px(img, nx, 25, wood[3])

    # Thick oak front face (y = 26..28) and bottom outline (y = 29)
    for y in range(26, 29):
        px(img, 2, y, wood[0])
        px(img, 29, y, wood[0])
        for x in range(3, 29):
            u = (x - 3) / 25.0
            if x == 3:
                col = wood[4]
            elif x == 28:
                col = wood[1]
            else:
                col = wood[3] if u < 0.58 else wood[2]
                if y == 27 and (x + y) % 6 == 0:
                    col = wood[2] if col == wood[3] else wood[1]
            px(img, x, y, col)

    # Small brass corner tacks on front slab
    px(img, 5, 27, yellow[4])
    px(img, 26, 27, yellow[3])
    hline(img, 3, 28, 29, wood[0])

    # 3. Left rod threaded with three fist-sized red scoring balls
    red_ramp6 = [red[0], red[1], red[2], red[3], red[4], red[5]]
    draw_scoring_ball(img, x0=5, y0=16, ramp6=red_ramp6, has_upper_ball=True)
    draw_scoring_ball(img, x0=5, y0=11, ramp6=red_ramp6, has_upper_ball=True)
    draw_scoring_ball(img, x0=5, y0=6, ramp6=red_ramp6, has_upper_ball=False)

    # Left wooden rod emerging out of top red ball's center hole up to finial
    draw_peg_rod_segment(img, x_left=8, y_top=4, y_bot=7, ball_outline_col=red[0])
    draw_rod_finial(img, x_left=8, is_right=False)

    # 4. Right rod threaded with a single cream scoring ball
    cream_ramp6 = [cream[0], cream[1], cream[2], cream[4], cream[5], cream[6]]
    draw_scoring_ball(img, x0=17, y0=16, ramp6=cream_ramp6, has_upper_ball=False)
    # Small cast shadow of the tall rod across right side of cream ball's top hole
    px(img, 24, 17, cream[2])
    px(img, 24, 18, cream[3])

    # Tall bare right wooden rod emerging from cream ball's center hole (y = 17) up to finial
    draw_peg_rod_segment(
        img, x_left=20, y_top=4, y_bot=17, ball_outline_col=cream[0], ring_ys=(8, 13)
    )
    draw_rod_finial(img, x_left=20, is_right=True)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm Pillow drawing support per environment
    _ = ImageDraw

    sprites = [
        ("fa-tavern-bobbin-leg-settle", (48, 32), make_tavern_bobbin_leg_settle()),
        ("fa-cider-mulling-orange", (32, 32), make_cider_mulling_orange()),
        ("fa-innkeepers-peg-scoreboard", (32, 32), make_innkeepers_peg_scoreboard()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()