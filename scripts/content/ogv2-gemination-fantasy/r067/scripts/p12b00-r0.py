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
ALLOWED_RGB = {(r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols}


def set_px(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        set_px(px, x, y, color)


def draw_scroll(px, x0, y0, ribbon_x, has_top_bow=False, has_front_tails=False):
    cream = RAMPS["cream"]
    blue = RAMPS["blue"]
    x1 = x0 + 14  # 15 px wide scroll (x0 .. x0+14), 6 px tall (y0 .. y0+5)

    # Top and bottom parchment outlines
    hline(px, x0 + 1, x1 - 1, y0, cream[0])
    hline(px, x0 + 1, x1 - 1, y0 + 5, cream[0])

    # Right rounded cap outline
    for dy in range(1, 5):
        set_px(px, x1, y0 + dy, cream[0])

    # Cylindrical parchment body shading (top-left lit)
    for x in range(x0 + 4, x1):
        is_right_curve = x == x1 - 1
        set_px(px, x, y0 + 1, cream[5] if (x > ribbon_x or is_right_curve) else cream[6])
        set_px(px, x, y0 + 2, cream[4] if is_right_curve else cream[5])
        set_px(px, x, y0 + 3, cream[3] if is_right_curve else cream[4])
        set_px(px, x, y0 + 4, cream[1] if is_right_curve else cream[2])

    # Subtle outer sheet overlap line along lower-front of parchment roll
    set_px(px, x0 + 5, y0 + 3, cream[3])
    set_px(px, x0 + 6, y0 + 3, cream[3])
    set_px(px, x1 - 4, y0 + 3, cream[3])
    set_px(px, x1 - 3, y0 + 3, cream[3])

    # Left rolled spiral end cap (4x6 oval at x0..x0+3, y0..y0+5)
    for dy in range(1, 5):
        set_px(px, x0, y0 + dy, cream[0])
    set_px(px, x0 + 1, y0 + 1, cream[6])
    set_px(px, x0 + 2, y0 + 1, cream[5])
    set_px(px, x0 + 3, y0 + 1, cream[2])

    set_px(px, x0 + 1, y0 + 2, cream[5])
    set_px(px, x0 + 2, y0 + 2, cream[0])  # dark spiral core
    set_px(px, x0 + 3, y0 + 2, cream[5])

    set_px(px, x0 + 1, y0 + 3, cream[1])  # spiral inner turn
    set_px(px, x0 + 2, y0 + 3, cream[4])
    set_px(px, x0 + 3, y0 + 3, cream[2])

    set_px(px, x0 + 1, y0 + 4, cream[3])
    set_px(px, x0 + 2, y0 + 4, cream[2])
    set_px(px, x0 + 3, y0 + 4, cream[1])

    # Royal blue silk ribbon wrapped around middle (2 px wide at ribbon_x, ribbon_x+1)
    rx = ribbon_x
    set_px(px, rx, y0, blue[0])
    set_px(px, rx + 1, y0, blue[0])
    set_px(px, rx, y0 + 1, blue[5])
    set_px(px, rx + 1, y0 + 1, blue[4])
    set_px(px, rx, y0 + 2, blue[4])
    set_px(px, rx + 1, y0 + 2, blue[3])
    set_px(px, rx, y0 + 3, blue[3])
    set_px(px, rx + 1, y0 + 3, blue[2])
    set_px(px, rx, y0 + 4, blue[2])
    set_px(px, rx + 1, y0 + 4, blue[1])
    set_px(px, rx, y0 + 5, blue[0])
    set_px(px, rx + 1, y0 + 5, blue[0])

    if has_top_bow:
        # Small tied ribbon bow loops peeking above back scroll
        hline(px, rx - 1, rx + 2, y0 - 1, blue[0])
        set_px(px, rx - 2, y0, blue[0])
        set_px(px, rx - 1, y0, blue[4])
        set_px(px, rx, y0, blue[5])
        set_px(px, rx + 1, y0, blue[3])
        set_px(px, rx + 2, y0, blue[0])

    if has_front_tails:
        # Tied knot on front scroll with two flaring diagonal ribbon tails
        set_px(px, rx, y0 + 2, blue[5])
        set_px(px, rx + 1, y0 + 2, blue[3])
        set_px(px, rx - 1, y0 + 3, blue[3])
        set_px(px, rx, y0 + 3, blue[4])
        set_px(px, rx + 1, y0 + 3, blue[1])

        set_px(px, rx - 1, y0 + 4, blue[4])
        set_px(px, rx, y0 + 4, blue[0])
        set_px(px, rx + 1, y0 + 4, blue[3])
        set_px(px, rx + 2, y0 + 4, blue[2])

        set_px(px, rx - 2, y0 + 5, blue[0])
        set_px(px, rx - 1, y0 + 5, blue[3])
        set_px(px, rx, y0 + 5, blue[0])
        set_px(px, rx + 1, y0 + 5, blue[0])
        set_px(px, rx + 2, y0 + 5, blue[2])
        set_px(px, rx + 3, y0 + 5, blue[0])

        set_px(px, rx - 2, y0 + 6, blue[0])
        set_px(px, rx - 1, y0 + 6, blue[0])
        set_px(px, rx + 2, y0 + 6, blue[0])
        set_px(px, rx + 3, y0 + 6, blue[0])


def build_manuscript_drum_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    maple = RAMPS["maple"]
    wood = RAMPS["wood"]
    yellow = RAMPS["yellow"]
    ink = RAMPS["ink"]
    pavement = RAMPS["pavement"]

    # 1. Opaque ground contact shadow (shifted 1 px right for top-left lighting)
    set_px(px, 11, 29, ink[0])
    set_px(px, 20, 29, ink[0])
    set_px(px, 3, 30, pavement[0])
    hline(px, 11, 20, 30, ink[0])
    set_px(px, 28, 30, pavement[0])

    set_px(px, 5, 31, pavement[0])
    hline(px, 6, 11, 31, ink[1])
    hline(px, 12, 19, 31, pavement[0])
    hline(px, 20, 26, 31, ink[1])
    hline(px, 27, 28, 31, pavement[0])

    # 2. Two flat wooden cradle feet supporting the round drum (y = 25..30)
    # Left flat foot (x = 4..11)
    set_px(px, 5, 25, wood[0])
    set_px(px, 4, 26, wood[0])
    set_px(px, 5, 26, wood[6])
    for y in range(27, 30):
        set_px(px, 4, y, wood[0])
    set_px(px, 5, 27, wood[5])
    set_px(px, 6, 27, wood[4])
    set_px(px, 5, 28, wood[5])
    set_px(px, 6, 28, wood[4])
    set_px(px, 7, 28, wood[3])
    set_px(px, 8, 28, wood[2])
    set_px(px, 5, 29, wood[4])
    set_px(px, 6, 29, wood[4])
    set_px(px, 7, 29, wood[3])
    set_px(px, 8, 29, wood[3])
    set_px(px, 9, 29, wood[2])
    set_px(px, 10, 29, wood[1])
    set_px(px, 11, 29, wood[0])
    hline(px, 4, 11, 30, wood[0])

    # Right flat foot (x = 20..27)
    set_px(px, 26, 25, wood[0])
    set_px(px, 26, 26, wood[4])
    set_px(px, 27, 26, wood[0])
    for y in range(27, 30):
        set_px(px, 27, y, wood[0])
    set_px(px, 25, 27, wood[3])
    set_px(px, 26, 27, wood[2])
    set_px(px, 23, 28, wood[3])
    set_px(px, 24, 28, wood[3])
    set_px(px, 25, 28, wood[2])
    set_px(px, 26, 28, wood[1])
    set_px(px, 20, 29, wood[0])
    set_px(px, 21, 29, wood[3])
    set_px(px, 22, 29, wood[3])
    set_px(px, 23, 29, wood[2])
    set_px(px, 24, 29, wood[2])
    set_px(px, 25, 29, wood[1])
    set_px(px, 26, 29, wood[1])
    hline(px, 20, 27, 30, wood[0])

    # Symmetric hand-tuned circular drum profile (24x17 px, centered at x=15.5)
    circle_offsets = [
        (-8, 12, 19),
        (-7, 9, 22),
        (-6, 7, 24),
        (-5, 6, 25),
        (-4, 5, 26),
        (-3, 5, 26),
        (-2, 4, 27),
        (-1, 4, 27),
        (0, 4, 27),
        (1, 4, 27),
        (2, 4, 27),
        (3, 5, 26),
        (4, 5, 26),
        (5, 6, 25),
        (6, 7, 24),
        (7, 9, 22),
        (8, 12, 19),
    ]

    cy_back = 14
    cy_front = 21

    # 3. Receding 3/4 top cylindrical plane of the burgundy wooden drum (swept cy = 14..21)
    top_hull = set()
    for cy in range(cy_back, cy_front + 1):
        for dy, x0, x1 in circle_offsets:
            y = cy + dy
            for x in range(x0, x1 + 1):
                top_hull.add((x, y))

    front_face = set()
    for dy, x0, x1 in circle_offsets:
        y = cy_front + dy
        for x in range(x0, x1 + 1):
            front_face.add((x, y))

    # Top boundary y per column on back rim and front rim
    y_back_top = {}
    y_front_top = {}
    for x in range(4, 28):
        ys_hull = [y for (hx, y) in top_hull if hx == x]
        if ys_hull:
            y_back_top[x] = min(ys_hull)
        ys_front = [y for (fx, y) in front_face if fx == x]
        if ys_front:
            y_front_top[x] = min(ys_front)

    for x, y in sorted(top_hull):
        if (x, y) in front_face:
            continue
        is_outline = (
            (x - 1, y) not in top_hull
            or (x + 1, y) not in top_hull
            or (x, y - 1) not in top_hull
            or (x, y + 1) not in top_hull
        )
        if is_outline:
            set_px(px, x, y, maple[0])
            continue

        # Cylindrical cross-section shading from top-left light
        if x <= 5:
            idx = 3
        elif x <= 7:
            idx = 4
        elif x <= 10:
            idx = 5 if y > y_back_top[x] + 1 else 4
        elif x <= 14:
            idx = 4
        elif x <= 18:
            idx = 3
        elif x <= 22:
            idx = 2
        else:
            idx = 1

        # Back hoop groove & front hoop groove
        if y == y_back_top[x] + 2:
            idx = max(1, idx - 1)
        elif y == y_front_top[x] - 1:
            idx = 1 if x <= 19 else 0
        elif x in (7, 12, 17, 22) and (y_back_top[x] + 2 < y < y_front_top[x] - 1):
            # Receding wooden drum stave seams
            idx = max(1, idx - 1) if x < 22 else 0

        set_px(px, x, y, maple[idx])

    # 4. Closed circular front face (outer wooden hoop rim + closed hinged circular door)
    for x, y in sorted(front_face):
        is_outer_silhouette = (
            (x - 1, y) not in top_hull
            or (x + 1, y) not in top_hull
            or (x, y - 1) not in top_hull
            or (x, y + 1) not in top_hull
        )
        is_front_crest = (x, y - 1) not in front_face or (x - 1, y) not in front_face or (x + 1, y) not in front_face

        if is_outer_silhouette:
            set_px(px, x, y, maple[0])
        elif is_front_crest and y < 19:
            # Crisp 3D bevel along upper circular front hoop rim
            if x <= 7:
                set_px(px, x, y, maple[3])
            elif x <= 13:
                set_px(px, x, y, maple[5])
            elif x <= 18:
                set_px(px, x, y, maple[4])
            elif x <= 23:
                set_px(px, x, y, maple[3])
            else:
                set_px(px, x, y, maple[2])
        else:
            # Outer wooden rim shading
            d = (x - 8) * 0.5 + (y - 14) * 0.7
            if d < 5.0:
                set_px(px, x, y, maple[4])
            elif d < 9.5:
                set_px(px, x, y, maple[3])
            elif d < 14.0:
                set_px(px, x, y, maple[2])
            else:
                set_px(px, x, y, maple[1])

    # Recessed closed circular front door (20x13 px circle centered at x=15.5, y=21)
    door_offsets = [
        (-6, 12, 19),
        (-5, 9, 22),
        (-4, 8, 23),
        (-3, 7, 24),
        (-2, 6, 25),
        (-1, 6, 25),
        (0, 6, 25),
        (1, 6, 25),
        (2, 6, 25),
        (3, 7, 24),
        (4, 8, 23),
        (5, 9, 22),
        (6, 12, 19),
    ]
    door_set = set()
    for dy, x0, x1 in door_offsets:
        y = cy_front + dy
        for x in range(x0, x1 + 1):
            door_set.add((x, y))

    for x, y in sorted(door_set):
        is_seam = (
            (x - 1, y) not in door_set
            or (x + 1, y) not in door_set
            or (x, y - 1) not in door_set
            or (x, y + 1) not in door_set
        )
        if is_seam:
            set_px(px, x, y, maple[0])
            continue

        # Smooth burgundy wood panel shading
        d = (x - 9) * 0.55 + (y - 16) * 0.75
        if d < 4.2:
            idx = 3
        elif d < 8.6:
            idx = 2
        else:
            idx = 1

        # Top-left inner bevel highlight inside closed lid
        if ((x, y - 1) not in door_set or (x - 1, y) not in door_set or (
            (x - 1, y - 1) not in door_set
        )) and x <= 16 and y <= 21:
            idx = 4

        set_px(px, x, y, maple[idx])

    # Specular wood sheen on top-left inner bevel of door
    set_px(px, 9, 17, maple[5])
    set_px(px, 10, 16, maple[5])
    set_px(px, 11, 16, maple[5])

    # Subtle horizontal wood plank grain streaks across the closed circular lid
    hline(px, 9, 13, 19, maple[2])
    hline(px, 15, 18, 19, maple[1])
    hline(px, 10, 12, 20, maple[4])

    hline(px, 9, 11, 23, maple[2])
    hline(px, 13, 17, 23, maple[1])
    hline(px, 11, 13, 24, maple[3])

    # 5. Brass hardware: two left brass strap hinges + prominent right brass latch clasp
    for hy in (18, 22):
        set_px(px, 5, hy, yellow[0])
        set_px(px, 6, hy, yellow[4])
        set_px(px, 7, hy, yellow[3])
        set_px(px, 8, hy, yellow[0])
        set_px(px, 5, hy + 1, yellow[0])
        set_px(px, 6, hy + 1, yellow[2])
        set_px(px, 7, hy + 1, yellow[1])
        set_px(px, 8, hy + 1, yellow[0])

    # Prominent gleaming brass latch & lock escutcheon on right side of closed lid (x=19..26, y=18..23)
    hline(px, 19, 23, 18, yellow[0])
    hline(px, 19, 23, 23, yellow[0])
    for ly in range(19, 23):
        set_px(px, 19, ly, yellow[0])

    set_px(px, 20, 19, yellow[5])
    set_px(px, 21, 19, yellow[4])
    set_px(px, 22, 19, yellow[4])
    set_px(px, 23, 19, yellow[2])
    hline(px, 24, 26, 19, yellow[0])

    set_px(px, 20, 20, yellow[4])
    set_px(px, 21, 20, yellow[0])  # dark keyhole / latch pin
    set_px(px, 22, 20, yellow[5])  # raised brass hasp tip
    set_px(px, 23, 20, yellow[4])
    set_px(px, 24, 20, yellow[4])
    set_px(px, 25, 20, yellow[3])
    set_px(px, 26, 20, yellow[0])

    set_px(px, 20, 21, yellow[3])
    set_px(px, 21, 21, yellow[0])  # lower keyhole slot
    set_px(px, 22, 21, yellow[3])
    set_px(px, 23, 21, yellow[3])
    set_px(px, 24, 21, yellow[2])
    set_px(px, 25, 21, yellow[1])
    set_px(px, 26, 21, yellow[0])

    set_px(px, 20, 22, yellow[2])
    set_px(px, 21, 22, yellow[2])
    set_px(px, 22, 22, yellow[1])
    set_px(px, 23, 22, yellow[1])
    hline(px, 24, 26, 22, yellow[0])

    # 1 px drop shadow under brass latch plate
    hline(px, 20, 23, 24, maple[0])

    # 6. Two rolled cream manuscripts tied with ribbon resting on top of the drum
    # Contact shadows cast by the scrolls onto the curved top of the drum
    hline(px, 7, 9, 8, maple[1])
    hline(px, 11, 14, 12, maple[1])
    hline(px, 15, 23, 12, maple[0])

    # Back-left rolled manuscript (x = 6..20, y = 2..7), ribbon at x = 13..14
    draw_scroll(px, x0=6, y0=2, ribbon_x=13, has_top_bow=True, has_front_tails=False)

    # Front-right rolled manuscript (x = 10..24, y = 6..11), ribbon at x = 17..18
    draw_scroll(px, x0=10, y0=6, ribbon_x=17, has_top_bow=False, has_front_tails=True)

    return img


def verify_sprite(img, expected_size=(32, 32)):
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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = build_manuscript_drum_case()
    verify_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-manuscript-drum-case.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()