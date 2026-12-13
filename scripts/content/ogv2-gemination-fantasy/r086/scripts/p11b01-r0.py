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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def draw_wheel(img: Image.Image, cx: int, cy: int, foreground: bool) -> None:
    """Draw a 9x9 solid iron wheel centered at (cx, cy)."""
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    half_widths = {
        -4: 1,
        -3: 3,
        -2: 4,
        -1: 4,
        0: 4,
        1: 4,
        2: 4,
        3: 3,
        4: 1,
    }

    for dy, hw in half_widths.items():
        for dx in range(-hw, hw + 1):
            x = cx + dx
            y = cy + dy
            on_edge = (
                abs(dx) == hw
                or dy in (-4, 4)
                or (abs(dy) == 3 and abs(dx) >= 2)
                or (abs(dx) == 3 and abs(dy) >= 2)
            )
            dist_sq = dx * dx + dy * dy

            if foreground:
                if on_edge:
                    col = steel[0]
                elif dist_sq <= 2:
                    # Concave inner wheel dish
                    if dx == 0 and dy == 0:
                        col = steel[6]
                    elif dx <= 0 and dy <= 0:
                        col = steel[1]
                    else:
                        col = steel[3]
                else:
                    # Solid metallic tire ring lit from top-left
                    if dx + dy <= -3:
                        col = steel[6] if (dx == -2 and dy == -2) else steel[5]
                    elif dx + dy <= -1:
                        col = steel[4]
                    elif dx + dy <= 2:
                        col = steel[3]
                    else:
                        col = steel[2]
            else:
                # Far-side wheel recessed in shadow
                if on_edge:
                    col = kuro[0]
                elif dist_sq <= 2:
                    col = steel[3] if (dx == 0 and dy == 0) else kuro[1]
                else:
                    if dx + dy <= -1:
                        col = steel[2]
                    elif dx + dy <= 1:
                        col = kuro[3]
                    else:
                        col = kuro[2]
            px(img, x, y, col)


def draw_iron_roller_skate() -> Image.Image:
    """Draw fa-iron-roller-skate at 48x32 in 3/4 top-down side view."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    kuro = PAL["kuro"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under front and rear wheel pairs (leaving open middle arch)
    hline(img, 8, 19, 28, asphalt[1])
    hline(img, 9, 18, 29, asphalt[0])
    px(img, 8, 29, asphalt[1])
    px(img, 19, 29, asphalt[1])

    hline(img, 29, 40, 28, asphalt[1])
    hline(img, 30, 39, 29, asphalt[0])
    px(img, 29, 29, asphalt[1])
    px(img, 40, 29, asphalt[1])

    # 2. Far-row iron wheels (offset +5x, -2y in 3/4 perspective)
    draw_wheel(img, 17, 22, foreground=False)
    draw_wheel(img, 38, 22, foreground=False)

    # 3. Compact iron axle hangers tucked directly under front and rear of plate
    draw.rectangle([10, 18, 14, 20], fill=kuro[1], outline=kuro[0])
    px(img, 11, 19, steel[2])
    draw.rectangle([31, 18, 35, 20], fill=kuro[1], outline=kuro[0])
    px(img, 32, 19, steel[2])

    # 4. Near-row solid iron wheels (crisp unobstructed foreground circles)
    draw_wheel(img, 12, 24, foreground=True)
    draw_wheel(img, 33, 24, foreground=True)

    # 5. Open iron heel cup - far/inner curved back wall (drawn behind footplate edge)
    far_cup_top = {
        5: 6,
        6: 5,
        7: 4,
        8: 4,
        9: 4,
        10: 4,
        11: 4,
        12: 5,
        13: 6,
        14: 8,
    }
    for x, yt in far_cup_top.items():
        px(img, x, yt, steel[0])
        if x == 14:
            vline(img, x, yt, 10, steel[0])
            continue
        px(img, x, yt + 1, steel[5] if x <= 12 else steel[4])
        for y in range(yt + 2, 11):
            if x <= 8:
                col = steel[1]
            elif x <= 11:
                col = steel[2]
            else:
                col = steel[3]
            px(img, x, y, col)

    # 6. Broad flat iron footplate in 3/4 top-down perspective (sole contour + 2px front lip)
    plate_bounds: dict[int, tuple[int, int]] = {}
    for x in range(5, 45):
        if x == 5:
            plate_bounds[x] = (12, 15)
        elif x == 6:
            plate_bounds[x] = (11, 16)
        elif 7 <= x <= 17:
            plate_bounds[x] = (10, 16)
        elif 18 <= x <= 24:
            plate_bounds[x] = (11, 15)  # slight waist arch pinch
        elif 25 <= x <= 27:
            plate_bounds[x] = (10, 16)
        elif 28 <= x <= 38:
            plate_bounds[x] = (9, 16)   # wide forefoot platform
        elif 39 <= x <= 40:
            plate_bounds[x] = (10, 16)
        elif 41 <= x <= 42:
            plate_bounds[x] = (10, 15)
        elif x == 43:
            plate_bounds[x] = (11, 14)
        else:
            plate_bounds[x] = (12, 13)

    for x, (yt, yb) in plate_bounds.items():
        # Far outline (keep heel interior open where cup rises)
        if x >= 14:
            px(img, x, yt, steel[0])
        else:
            px(img, x, yt, steel[1])

        # Top plane of footplate
        for y in range(yt + 1, yb):
            if y == yt + 1 and x >= 14:
                col = steel[6] if 25 <= x <= 37 else steel[5]
            elif x <= 13:
                # Shaded inside floor of heel cup
                col = steel[2] if y <= 13 else steel[3]
            elif x + y <= 38:
                col = steel[4]
            else:
                col = steel[3]
            px(img, x, y, col)

        # Crisp top-front bevel highlight separating top plane from front edge
        if x == 44:
            px(img, x, yb, steel[0])
        elif x >= 41:
            px(img, x, yb, steel[4])
        else:
            px(img, x, yb, steel[5])

        # Front vertical thickness wall (1px metal face + 1px dark steel bottom outline)
        if x == 44:
            px(img, x, yb + 1, steel[0])
        else:
            edge_col = steel[1] if x >= 39 else steel[2]
            px(img, x, yb + 1, edge_col)
            px(img, x, yb + 2, steel[0])

    # Toe-tip outline cap and stamped center adjustment slot on plate
    vline(img, 44, 12, 14, steel[0])
    hline(img, 20, 25, 13, steel[1])
    hline(img, 20, 25, 14, steel[5])

    # Small metal side toe-clamps gripping the forefoot edges
    for cx in (36, 37):
        px(img, cx, 8, steel[0])
        px(img, cx, 9, steel[5])
        px(img, cx, 15, steel[5])
        px(img, cx, 16, steel[3])

    # 7. Open iron heel cup - near wall & left curved back spine wrapping around heel
    vline(img, 4, 7, 15, steel[0])
    px(img, 5, 6, steel[0])
    vline(img, 5, 7, 11, steel[5])
    vline(img, 5, 12, 15, steel[4])
    px(img, 5, 16, steel[2])
    px(img, 5, 17, steel[0])

    near_cup_rim = {
        6: 9,
        7: 10,
        8: 10,
        9: 10,
        10: 11,
        11: 11,
        12: 12,
    }
    for x, yr in near_cup_rim.items():
        # Bright top rim of near heel wall (leaves dark concave cup interior visible above!)
        px(img, x, yr, steel[6] if x <= 9 else steel[5])
        yb = plate_bounds[x][1]
        for y in range(yr + 1, yb + 2):
            if x == 12:
                col = steel[1]
            elif y <= yr + 2:
                col = steel[4] if x <= 9 else steel[3]
            else:
                col = steel[3] if x <= 8 else steel[2]
            px(img, x, y, col)
        px(img, x, yb + 2, steel[0])

    # Rivets on outer heel cup wall
    px(img, 7, 13, steel[6])
    px(img, 7, 14, steel[1])
    px(img, 10, 14, steel[5])
    px(img, 10, 15, steel[1])

    # 8. Two thick copper-leather straps crossing the footplate with bright brass buckles
    # Strap 1: Rear instep/ankle strap (x=14..18)
    for y in range(8, 19):
        x_shift = 1 if y >= 14 else 0
        xs = 13 + x_shift
        xe = 18 + x_shift
        if y == 8:
            hline(img, xs + 1, xe - 1, y, orange[0])
            continue
        if y == 18:
            hline(img, xs, xe, y, orange[0])
            continue
        px(img, xs, y, orange[0])
        px(img, xe, y, orange[0])
        for x in range(xs + 1, xe):
            if y <= 10:
                col = orange[5] if x <= xs + 2 else orange[4]
            elif y <= 15:
                col = orange[4] if x <= xs + 2 else orange[3]
            else:
                col = orange[2] if x <= xs + 2 else orange[1]
            px(img, x, y, col)

    # Brass buckle on Strap 1 (x=15..18, y=12..15)
    hline(img, 15, 18, 12, yellow[5])
    hline(img, 15, 18, 15, yellow[2])
    vline(img, 15, 12, 15, yellow[4])
    vline(img, 18, 13, 15, yellow[2])
    px(img, 16, 13, orange[1])
    px(img, 17, 13, yellow[5])  # buckle prong
    px(img, 16, 14, orange[2])
    px(img, 17, 14, orange[1])

    # Strap 2: Broad forefoot/toe strap (x=28..34)
    for y in range(8, 19):
        x_shift = 1 if y >= 13 else 0
        xs = 28 + x_shift
        xe = 33 + x_shift
        if y == 8:
            hline(img, xs + 1, xe - 1, y, orange[0])
            continue
        if y == 18:
            hline(img, xs, xe, y, orange[0])
            continue
        px(img, xs, y, orange[0])
        px(img, xe, y, orange[0])
        for x in range(xs + 1, xe):
            if y <= 10:
                col = orange[5] if x <= xs + 2 else orange[4]
            elif y <= 15:
                col = orange[4] if x <= xs + 2 else orange[3]
            else:
                col = orange[2] if x <= xs + 2 else orange[1]
            px(img, x, y, col)

    # Brass buckle on Strap 2 (x=30..33, y=12..15)
    hline(img, 30, 33, 12, yellow[5])
    hline(img, 30, 33, 15, yellow[2])
    vline(img, 30, 12, 15, yellow[4])
    vline(img, 33, 13, 15, yellow[2])
    px(img, 31, 13, orange[1])
    px(img, 32, 13, yellow[5])  # buckle prong
    px(img, 31, 14, orange[2])
    px(img, 32, 14, orange[1])

    return img


def draw_smiths_fan_footstool() -> Image.Image:
    """Draw fa-smiths-fan-footstool at 32x16: fan-shaped oak seat + 3 straight iron legs."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Tight opaque contact shadows beneath the three straight iron legs
    hline(img, 4, 7, 14, asphalt[0])
    px(img, 8, 14, asphalt[1])

    hline(img, 24, 27, 14, asphalt[0])
    px(img, 28, 14, asphalt[1])

    hline(img, 14, 17, 15, asphalt[0])
    px(img, 18, 15, asphalt[1])

    # 2. Three straight vertical iron legs (left wing, front center, right wing - zero flaring toes)
    # Left leg (x=4..7, y=6..13)
    for y in range(6, 13):
        px(img, 4, y, steel[0])
        px(img, 5, y, steel[4])
        px(img, 6, y, steel[2])
        px(img, 7, y, steel[0])
    hline(img, 4, 7, 13, steel[0])

    # Right leg (x=24..27, y=6..13) - slightly darker on right shaded side
    for y in range(6, 13):
        px(img, 24, y, steel[0])
        px(img, 25, y, steel[3])
        px(img, 26, y, steel[1])
        px(img, 27, y, steel[0])
    hline(img, 24, 27, 13, steel[0])

    # Center-front leg (x=14..17, y=8..14) - 1px lower in foreground 3/4 view
    for y in range(8, 14):
        px(img, 14, y, steel[0])
        px(img, 15, y, steel[5] if y <= 10 else steel[4])
        px(img, 16, y, steel[2])
        px(img, 17, y, steel[0])
    hline(img, 14, 17, 14, steel[0])

    # 3. Fan-shaped oak wooden seat in 3/4 top-down view (top plane y=1..6, 43% of height)
    top_spans = {
        1: (9, 22),
        2: (5, 26),
        3: (2, 29),
        4: (4, 27),
        5: (7, 24),
        6: (11, 20),
    }

    col_top_min: dict[int, int] = {}
    col_top_max: dict[int, int] = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x not in col_top_min:
                col_top_min[x] = y
            col_top_max[x] = y

    # Paint top surface and 3px front/side oak slab thickness
    for x in range(2, 30):
        yt = col_top_min[x]
        yb = col_top_max[x]

        # Outer side outlines at far left/right tips of the fan
        if x in (2, 29):
            vline(img, x, yt, yb + 3, wood[0])
            continue

        # Top arc silhouette outline
        px(img, x, yt, wood[0])

        # Interior oak top surface
        for y in range(yt + 1, yb + 1):
            if y == yt + 1 and x <= 20:
                col = cedar[6] if x <= 13 else cedar[5]
            elif x + y <= 17:
                col = cedar[5]
            elif x + y <= 25:
                col = cedar[4]
            else:
                col = cedar[3]
            px(img, x, y, col)

        # Bright bevel ridge along front-facing radial & center edges of top plane
        if x <= 11:
            px(img, x, yb, cedar[5])
        elif x <= 20:
            px(img, x, yb, cedar[4])
        else:
            px(img, x, yb, cedar[3])

        # 2px vertical oak apron thickness + 1px wood[0] bottom outline
        if x <= 10:
            # Left angled radial facet (faces front-left toward light)
            c1, c2 = wood[5], wood[4]
        elif x <= 20:
            # Center front facet
            c1, c2 = wood[4], wood[3]
        else:
            # Right angled radial facet (shaded away from top-left light)
            c1, c2 = wood[3], wood[2]

        px(img, x, yb + 1, c1)
        px(img, x, yb + 2, c2)
        px(img, x, yb + 3, wood[0])

    # Radial fan wood-plank seams fanning outward from front base toward wide upper arc
    fan_ribs = [
        [(12, 5), (10, 4), (8, 3)],
        [(14, 5), (13, 4), (12, 3), (11, 2)],
        [(17, 5), (18, 4), (19, 3), (20, 2)],
        [(19, 5), (21, 4), (23, 3)],
    ]
    for rib in fan_ribs:
        for rx, ry in rib:
            px(img, rx, ry, cedar[2])

    # Subtle smithy heat/scorch mark on the oak top (keeps fan silhouette & grain clear)
    px(img, 16, 3, wood[3])
    px(img, 17, 3, wood[1])
    px(img, 18, 3, wood[2])
    px(img, 15, 4, wood[3])
    px(img, 16, 4, wood[2])
    px(img, 17, 4, wood[1])
    px(img, 18, 4, wood[3])

    # Small riveted iron corner clasps anchoring the 3 straight legs into the oak apron
    for lx, ly, rivet_c, body_c in [
        (5, 6, steel[5], steel[2]),
        (15, 8, steel[6], steel[3]),
        (25, 6, steel[4], steel[1]),
    ]:
        px(img, lx, ly, rivet_c)
        px(img, lx + 1, ly, body_c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-iron-roller-skate", (48, 32), draw_iron_roller_skate()),
        ("fa-smiths-fan-footstool", (32, 16), draw_smiths_fan_footstool()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()