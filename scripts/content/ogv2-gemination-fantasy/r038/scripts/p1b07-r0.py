import sys
import os
import math
import random
from pathlib import Path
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def draw_chestnut_writing_box():
    """32x32: Polished chestnut-shaped writing case open into two rounded halves:
    rear rounded shell holding cream stationery, front rounded shell folded forward
    as a sloping writing board, brass hinges/clasp, 3/4 top-down view."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    cha = PAL["cha"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]
    glass = PAL["glass"]
    foliage = PAL["foliage"]

    # 1. Soft opaque contact shadow on floor beneath both halves
    fill_ellipse(img, 16.0, 27.5, 13.5, 3.2, pave[0])
    fill_ellipse(img, 16.0, 21.5, 12.8, 4.0, pave[0])
    hline(img, 6, 26, 29, pave[1])
    hline(img, 9, 23, 30, pave[1])

    # 2. Rear half (upper rounded chestnut bowl holding cream stationery)
    # Chestnut silhouette: wide rounded lobes with subtle pointed apex at top-center (16, 2)
    # Draw outer chestnut shell volume first (from y=2 to y=17)
    rear_spans = {
        2: (15, 16),
        3: (12, 19),
        4: (9, 22),
        5: (7, 24),
        6: (6, 25),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (5, 26),
        13: (5, 26),
        14: (6, 25),
        15: (6, 25),
        16: (7, 24),
        17: (8, 23),
    }

    for y, (x0, x1) in rear_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 2
                or y == 17
                or (y - 1 in rear_spans and (x < rear_spans[y - 1][0] or x > rear_spans[y - 1][1]))
                or (y + 1 in rear_spans and (x < rear_spans[y + 1][0] or x > rear_spans[y + 1][1]))
            )
            if is_edge:
                put_px(img, x, y, wood[0])
            else:
                # Polished chestnut exterior / rim lighting from top-left
                if y <= 5 and x < 18:
                    c = cha[6] if (x < 14 and y <= 4) else cha[5]
                elif x < 11 and y < 12:
                    c = cha[5]
                elif x > 21 or y >= 14:
                    c = cha[2] if x > 23 else cha[3]
                else:
                    c = cha[4]
                put_px(img, x, y, c)

    # Chestnut apex tuft / carved elven finial highlight at top
    put_px(img, 15, 3, cha[7])
    put_px(img, 13, 4, cha[7])
    put_px(img, 10, 5, cha[6])
    put_px(img, 8, 6, cha[6])

    # Interior recessed tray of the rear half (y=5..14)
    tray_spans = {
        5: (10, 21),
        6: (8, 23),
        7: (7, 24),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
    }
    for y, (x0, x1) in tray_spans.items():
        for x in range(x0, x1 + 1):
            if y == 5 or x == x0:
                put_px(img, x, y, wood[1])  # inner shadow under top-left rim
            elif x == x1 or y == 14:
                put_px(img, x, y, cha[2])
            else:
                put_px(img, x, y, wood[2])

    # Cream stationery stacked neatly in the rear compartment (left & center-left)
    # Stack 1: large cream letter sheets (x=8..19, y=6..13)
    for y in range(6, 14):
        for x in range(8, 20):
            if y == 13 or x == 19:
                put_px(img, x, y, cream[2])  # paper stack edge thickness
            elif y == 12:
                put_px(img, x, y, cream[4])  # stepped sheets
            elif x == 8 or y == 6:
                put_px(img, x, y, cream[6])  # bright top-left highlight
            else:
                put_px(img, x, y, cream[5])

    # Subtle ruled/script lines & elven green wax seal / ribbon on stationery
    hline(img, 10, 16, 8, cream[3])
    hline(img, 10, 17, 10, cream[3])
    # Small folded envelope / second stationery card on right side of tray (x=20..23, y=7..12)
    for y in range(7, 13):
        for x in range(20, 24):
            if x == 23 or y == 12:
                put_px(img, x, y, cream[2])
            else:
                put_px(img, x, y, cream[4] if x > 21 else cream[5])
    # Tiny glass inkwell tucked in top-right corner of rear tray
    put_px(img, 21, 7, glass[1])
    put_px(img, 22, 7, glass[3])
    put_px(img, 21, 8, glass[4])
    put_px(img, 22, 8, glass[2])
    put_px(img, 21, 6, yellow[3])  # brass inkwell stopper

    # Rear bowl front thickness wall before hinge (y=14..16)
    hline(img, 8, 23, 14, cha[1])
    hline(img, 7, 24, 15, wood[0])

    # 3. Brass hinges connecting the two rounded chestnut halves (y=15..16)
    for hx in (10, 21):
        put_px(img, hx, 15, yellow[4])
        put_px(img, hx + 1, 15, yellow[2])
        put_px(img, hx, 16, yellow[3])
        put_px(img, hx + 1, 16, yellow[1])

    # 4. Front half folded forward as a sloping rounded chestnut writing board (y=16..29)
    # In 3/4 view, this front half opens toward the viewer:
    # - Sloping top plane: y=16..24 (broad rounded chestnut shape inverted, apex pointing forward at y=25)
    # - Front curved chestnut shell thickness / rim face: y=24..29 showing rich polished chestnut ribs & clasp
    front_top_spans = {
        16: (6, 25),
        17: (5, 26),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (6, 25),
        23: (8, 23),
        24: (11, 20),
        25: (14, 17),
    }

    # Draw front 3D thickness / lower chestnut shell wall first (extruded 3-4 px downward: y+1..y+4)
    for y in range(18, 26):
        x0, x1 = front_top_spans[y]
        for dy in range(1, 5):
            yy = y + dy
            for x in range(x0, x1 + 1):
                if dy == 4 or x == x0 or x == x1:
                    put_px(img, x, yy, wood[0])
                else:
                    # Curved polished chestnut front face with vertical chestnut ribbing & light from left
                    dist_center = x - 15.5
                    rib = ((x + 1) % 3 == 0)
                    if dist_center < -5:
                        c = cha[5] if not rib else cha[4]
                    elif dist_center < 1:
                        c = cha[4] if not rib else cha[3]
                    elif dist_center < 6:
                        c = cha[3] if not rib else cha[2]
                    else:
                        c = cha[1] if dy >= 3 else cha[2]
                    if dy == 1 and dist_center < 2:
                        c = cha[5]  # glossy rim highlight along curved front edge
                    put_px(img, x, yy, c)

    # Now draw the top surface of the sloping writing board (y=16..25)
    for y, (x0, x1) in front_top_spans.items():
        for x in range(x0, x1 + 1):
            is_side_outline = (x == x0 or x == x1)
            is_front_rim = (y == 25) or (y + 1 in front_top_spans and (x < front_top_spans[y + 1][0] or x > front_top_spans[y + 1][1]))
            if y == 16 and 8 <= x <= 23:
                put_px(img, x, y, wood[1])  # crease at hinge
            elif is_side_outline:
                put_px(img, x, y, wood[0])
            elif is_front_rim:
                # Polished wooden lip surrounding the writing slope
                put_px(img, x, y, cha[6] if x < 16 else cha[4])
            else:
                # Wooden frame border vs inlaid writing surface
                inner_margin = (
                    y >= 17
                    and y <= 23
                    and x >= x0 + 2
                    and x <= x1 - 2
                )
                if not inner_margin:
                    put_px(img, x, y, cha[5] if x < 16 else cha[3])
                else:
                    # Smooth warm cedar / velvet-lined elven writing slope
                    if x + y < 32:
                        put_px(img, x, y, cedar[4])
                    elif x + y < 39:
                        put_px(img, x, y, cedar[3])
                    else:
                        put_px(img, x, y, cedar[2])

    # Re-apply brass hinge tops cleanly over y=16
    for hx in (10, 21):
        put_px(img, hx, 16, yellow[4])
        put_px(img, hx + 1, 16, yellow[2])

    # A sheet of cream parchment resting angled on the sloping writing board (x=9..20, y=18..22)
    for y in range(18, 23):
        for x in range(10, 21):
            if y == 22 and (x < 11 or x > 19):
                continue
            if x == 20 or y == 22:
                put_px(img, x, y, cream[3])
            elif x == 10 or y == 18:
                put_px(img, x, y, cream[6])
            else:
                put_px(img, x, y, cream[5])

    # Faint elven writing lines on the active sheet + green feather quill resting across right side
    hline(img, 12, 17, 19, cream[2])
    hline(img, 12, 16, 21, cream[2])

    # Leaf-green elven quill resting diagonally on the board (from nib at (17,21) to plume at (23,17))
    put_px(img, 17, 21, yellow[3])  # gold nib
    put_px(img, 18, 20, cream[6])   # shaft
    put_px(img, 19, 19, foliage[5])
    put_px(img, 20, 19, foliage[4])
    put_px(img, 20, 18, foliage[6])
    put_px(img, 21, 18, foliage[5])
    put_px(img, 22, 17, foliage[6])
    put_px(img, 22, 18, foliage[4])

    # Front brass chestnut-tip clasp on the front face (x=15..16, y=26..28)
    put_px(img, 15, 26, yellow[5])
    put_px(img, 16, 26, yellow[3])
    put_px(img, 15, 27, yellow[4])
    put_px(img, 16, 27, yellow[2])
    put_px(img, 15, 28, yellow[1])
    put_px(img, 16, 28, yellow[1])

    return img


def draw_moonflower_mirror():
    """32x48: Round silver mirror fills the center of five broad white petals above
    a narrow green stem and a three-root floor stand. Strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    white = PAL["white"]
    cwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    glass = PAL["glass"]
    foliage = PAL["foliage"]
    midori = PAL["midori"]
    moss = PAL["moss"]
    pave = PAL["pavement"]

    # 1. Floor contact shadow under the three-root floor stand (y=40..46)
    fill_ellipse(img, 15.5, 43.2, 11.5, 3.0, pave[0])
    fill_ellipse(img, 7.5, 43.5, 4.0, 1.6, pave[0])
    fill_ellipse(img, 23.5, 43.5, 4.0, 1.6, pave[0])
    fill_ellipse(img, 15.5, 45.2, 3.5, 1.4, pave[0])
    hline(img, 8, 23, 46, pave[1])

    # 2. Three-root floor stand (y=36..45)
    # In 3/4 top-down perspective:
    # - Root 1 sweeps left-back/side: from hub (15,38) curving out to (4, 43)
    # - Root 2 sweeps right-back/side: from hub (16,38) curving out to (27, 43)
    # - Root 3 sweeps forward-center toward viewer: from hub (15..16, 39) curving to (15..16, 46)
    # Draw roots with foliage/midori organic woody-vine greens, foliage[0] outline, top-plane highlight

    def draw_thick_curve(pts, r_top, is_right=False):
        # First pass: dark outline foliage[0]
        for (px, py) in pts:
            for dy in range(-1, 3):
                for dx in range(-r_top - 1, r_top + 2):
                    if abs(dx) == r_top + 1 or dy == -1 or dy == 2:
                        put_px(img, px + dx, py + dy, foliage[0])
        # Second pass: body shading (top lit plane dy=0, front face dy=1)
        for idx, (px, py) in enumerate(pts):
            for dx in range(-r_top, r_top + 1):
                # Top surface of root
                if dx <= 0 and not is_right:
                    top_col = foliage[5] if idx < len(pts) - 1 else foliage[4]
                elif dx < 0 and is_right:
                    top_col = foliage[4]
                else:
                    top_col = foliage[3] if is_right else foliage[4]
                put_px(img, px + dx, py, top_col)
                # Front vertical face of root
                front_col = foliage[2] if (is_right or dx > 0) else foliage[3]
                if idx == len(pts) - 1:
                    front_col = foliage[2]
                put_px(img, px + dx, py + 1, front_col)

    left_root = [(14, 38), (12, 39), (10, 40), (8, 41), (6, 42), (5, 42)]
    right_root = [(17, 38), (19, 39), (21, 40), (23, 41), (25, 42), (26, 42)]
    front_root = [(15, 39), (15, 41), (16, 42), (16, 43), (15, 44)]

    draw_thick_curve(left_root, 1, is_right=False)
    draw_thick_curve(right_root, 1, is_right=True)
    draw_thick_curve(front_root, 1, is_right=False)

    # Extra curled root tips & root hub collar (y=36..40)
    put_px(img, 4, 42, foliage[4])
    put_px(img, 4, 43, foliage[0])
    put_px(img, 3, 42, foliage[0])

    put_px(img, 27, 42, foliage[3])
    put_px(img, 27, 43, foliage[0])
    put_px(img, 28, 42, foliage[0])

    put_px(img, 15, 45, foliage[4])
    put_px(img, 16, 45, foliage[2])
    put_px(img, 14, 45, foliage[0])
    put_px(img, 17, 45, foliage[0])
    put_px(img, 15, 46, foliage[0])
    put_px(img, 16, 46, foliage[0])

    # Central root junction node (x=13..18, y=37..39)
    for y in range(37, 40):
        for x in range(13, 19):
            if x == 13 or x == 18:
                put_px(img, x, y, foliage[0])
            elif x == 14:
                put_px(img, x, y, foliage[5])
            elif x <= 16:
                put_px(img, x, y, foliage[4])
            else:
                put_px(img, x, y, foliage[2])

    # 3. Narrow graceful green stem rising from root hub to flower calyx (y=26..37)
    # Slight organic S-curve centered around x=15..16
    for y in range(26, 38):
        sx = 15 if (30 <= y <= 34) else 15
        put_px(img, sx - 1, y, foliage[0])
        put_px(img, sx, y, foliage[5] if y % 4 != 0 else foliage[6])
        put_px(img, sx + 1, y, foliage[3])
        put_px(img, sx + 2, y, foliage[1] if y > 28 else foliage[0])
        if y > 28:
            put_px(img, sx + 3, y, foliage[0])

    # Two small elven calyx leaves cradling the bottom of the blossom & one mid-stem leaf
    # Mid-stem small leaf on left (y=32..34)
    put_px(img, 13, 32, foliage[0])
    put_px(img, 12, 32, foliage[0])
    put_px(img, 11, 31, foliage[0])
    put_px(img, 12, 33, foliage[5])
    put_px(img, 13, 33, foliage[4])
    put_px(img, 11, 32, foliage[6])
    put_px(img, 11, 33, foliage[0])
    put_px(img, 12, 34, foliage[0])
    put_px(img, 13, 34, foliage[0])

    # Mid-stem small leaf on right (y=30..32)
    put_px(img, 18, 30, foliage[0])
    put_px(img, 19, 30, foliage[0])
    put_px(img, 20, 29, foliage[0])
    put_px(img, 18, 31, foliage[4])
    put_px(img, 19, 31, foliage[3])
    put_px(img, 20, 30, foliage[4])
    put_px(img, 20, 31, foliage[0])
    put_px(img, 19, 32, foliage[0])
    put_px(img, 18, 32, foliage[0])

    # 4. Five broad white moonflower petals arranged radially around center (15.5, 14.5)
    # tilted slightly in 3/4 perspective (slightly wider horizontally than vertically, with
    # lower/front petals showing 2px thick sculpted underside rim!).
    cx, cy = 15.5, 14.5
    # Angles for 5 distinct broad petals: top (-90 deg), upper-left (-162), upper-right (-18),
    # lower-left (+126), lower-right (+54)
    petal_angles = [
        math.radians(-90),
        math.radians(-162),
        math.radians(-18),
        math.radians(126),
        math.radians(54),
    ]

    # Build a petal mask & petal-id buffer so petals overlap cleanly with crisp internal seams
    petal_owner = {}  # (x, y) -> petal_index
    petal_dist = {}   # (x, y) -> normalized distance inside petal

    # Draw back petals first (0: top, 1: upper-left, 2: upper-right), then front petals (3: lower-left, 4: lower-right)
    for p_idx in [0, 1, 2, 3, 4]:
        ang = petal_angles[p_idx]
        ux = math.cos(ang)
        uy = math.sin(ang) * 0.90  # subtle 3/4 foreshortening
        # Petal center offset from mirror hub
        pcx = cx + ux * 8.2
        pcy = cy + uy * 8.0
        # Rotated local axes (along petal length L, across petal width W)
        ca, sa = math.cos(ang), math.sin(ang)

        for y in range(1, 30):
            for x in range(1, 31):
                # Transform into petal-local coords relative to flower center
                dx = x - cx
                dy = (y - cy) / 0.90
                along = dx * ca + dy * sa       # distance outward from center (0..14.2)
                across = -dx * sa + dy * ca     # width across petal

                if 3.0 <= along <= 14.2:
                    # Broad heart/moonflower petal profile: widens smoothly, broad rounded outer lobe with tiny pointed tip
                    t = (along - 3.0) / 11.2  # 0 at base, 1 at tip
                    if t < 0.72:
                        half_w = 3.2 + 3.6 * math.sin((t / 0.72) * (math.pi * 0.5))
                    else:
                        # Taper gently to a soft moonflower cusp at t=1.0
                        u = (t - 0.72) / 0.28
                        half_w = 6.8 * (1.0 - 0.82 * (u ** 1.5))

                    norm_w = abs(across) / max(half_w, 0.01)
                    if norm_w <= 1.0:
                        petal_owner[(x, y)] = p_idx
                        petal_dist[(x, y)] = (t, across / max(half_w, 0.01))

    # Add 3/4 thickness underside below the petals (2px drop on bottom edges of petals)
    for (x, y), p_idx in list(petal_owner.items()):
        for dy in (1, 2):
            ny = y + dy
            if (x, ny) not in petal_owner:
                # Underside thickness of broad white petals
                if dy == 2:
                    put_px(img, x, ny, white[0])
                else:
                    # Check if left/right outer boundary of underside
                    if (x - 1, y) not in petal_owner or (x + 1, y) not in petal_owner:
                        put_px(img, x, ny, white[0])
                    else:
                        put_px(img, x, ny, cwhite[1] if x > 16 else white[2])

    # Render top surfaces and outlines of the 5 broad white petals
    for (x, y), p_idx in petal_owner.items():
        t, s = petal_dist[(x, y)]
        # Check neighbors for outline or inter-petal seam
        n_up = petal_owner.get((x, y - 1))
        n_dn = petal_owner.get((x, y + 1))
        n_lt = petal_owner.get((x - 1, y))
        n_rt = petal_owner.get((x + 1, y))

        is_outer = (n_up is None or n_dn is None or n_lt is None or n_rt is None)
        is_seam = (
            (n_lt is not None and n_lt != p_idx and p_idx in (3, 4))
            or (n_rt is not None and n_rt != p_idx and p_idx in (3, 4))
            or (n_up is not None and n_up != p_idx and p_idx in (3, 4))
        )

        if is_outer:
            # Darkest ramp outline white[0] (top-left outer edge slightly softer white[1] interior, strict white[0] boundary)
            put_px(img, x, y, white[0])
        elif is_seam:
            put_px(img, x, y, white[1])
        else:
            # Directional top-left lighting + delicate petal central vein & cup curvature
            light = -(x - cx) * 0.045 - (y - cy) * 0.055
            vein = abs(s) < 0.14 and 0.15 < t < 0.80
            if vein:
                col = cwhite[3] if light < 0 else white[4]
            elif light > 0.32:
                col = white[6]
            elif light > 0.05:
                col = white[5]
            elif light > -0.25:
                col = white[4]
            else:
                col = white[3] if x < 22 else cwhite[2]
            put_px(img, x, y, col)

    # Small green sepal tips peeking at lower notches between front petals and stem junction (y=25..27)
    put_px(img, 15, 26, foliage[4])
    put_px(img, 16, 26, foliage[3])
    put_px(img, 14, 26, foliage[0])
    put_px(img, 17, 26, foliage[0])

    # 5. Round silver mirror filling the center of the five petals (radius ~6.8 around cx=15.5, cy=14.5)
    # Silver frame outer ring (r <= 6.8) with 1px lower bezel thickness in 3/4 view, and reflective glass inside (r <= 4.9)
    for y in range(6, 24):
        for x in range(7, 25):
            dx = x - cx
            dy = (y - cy) / 0.94
            r = math.sqrt(dx * dx + dy * dy)

            # Lower silver bezel rim depth
            dy_up = (y - 1 - cy) / 0.94
            r_up = math.sqrt(dx * dx + dy_up * dy_up)

            if r <= 6.7:
                if r >= 5.7:
                    # Outer silver frame outline & sculpted silver bezel
                    if r >= 6.0:
                        put_px(img, x, y, steel[0])
                    else:
                        # Silver metallic sheen (bright top-left steel[6], mid steel[4], dark bottom-right steel[2])
                        ang_l = dx + dy
                        if ang_l < -4.0:
                            put_px(img, x, y, steel[6])
                        elif ang_l < 0.5:
                            put_px(img, x, y, steel[5])
                        elif ang_l < 4.5:
                            put_px(img, x, y, steel[3])
                        else:
                            put_px(img, x, y, steel[2])
                elif r >= 4.7:
                    # Inner silver bevel around mirror glass
                    ang_l = dx + dy
                    if ang_l < -2.0:
                        put_px(img, x, y, steel[2])  # recessed inner top-left shadow
                    elif ang_l > 2.5:
                        put_px(img, x, y, steel[6])  # bright inner bottom-right catchlight
                    else:
                        put_px(img, x, y, steel[4])
                else:
                    # Polished round silver-glass mirror face with diagonal moonlit sky reflection
                    diag = dx * 0.8 + dy * 1.0
                    band = dx + dy * 0.7
                    if -2.4 <= band <= -0.8:
                        # Crisp diagonal specular gleam across mirror
                        c = white[6] if dx < 0 else glass[6]
                    elif -4.2 <= band < -2.4:
                        c = glass[5]
                    elif 1.2 <= band <= 2.1:
                        # Secondary thin glint
                        c = glass[5]
                    elif diag < 0:
                        c = glass[4]
                    elif diag < 2.8:
                        c = glass[3]
                    else:
                        c = glass[2]
                    put_px(img, x, y, c)
            elif r_up <= 6.5 and y > cy + 2:
                # 1px 3/4 underside thickness of the silver mirror frame
                put_px(img, x, y, steel[0])

    # Tiny elven silver star-beads at the 4 cardinal points of the silver frame
    put_px(img, 15, 8, white[6])
    put_px(img, 9, 14, white[6])
    put_px(img, 22, 15, steel[5])
    put_px(img, 16, 20, steel[5])

    return img


def draw_birch_quilt_roll():
    """32x16: A thick moss-green quilt lies rolled inside a curved white birch-bark sleeve,
    with a broad leather strap crossing its middle and the spiral end exposed.
    Strict 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    moss = PAL["moss"]
    foliage = PAL["foliage"]
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    pave = PAL["pavement"]

    # Orientation & Layout (fills 30x14 of the 32x16 canvas):
    # - Horizontal cylinder lying slightly angled/foreshortened in 3/4 top-down view:
    #   Left end (x=2..8, y=2..13): rounded end of the moss-green quilt protruding slightly from left rim of birch sleeve.
    #   Main cylinder body (x=5..24, y=1..14): thick moss-green quilt wrapped in a C-shaped curved white birch-bark sleeve
    #     that covers the top plane (y=1..6) and curves down the front face (y=7..12), leaving a narrow horizontal gap or
    #     peeking moss-green quilt edge at the left/right ends and along the lower-front tuck so the sleeve clearly reads
    #     as a curved bark wrap around the thick quilt.
    #   Broad leather strap + gold/brass elven buckle crossing the middle (x=13..17, y=1..14).
    #   Right end (x=22..29, y=2..14): clearly exposed 3/4 elliptical cross-section showing the tight spiral roll of the
    #     thick moss-green quilt inside the outer birch-bark rim!

    # 1. Soft opaque contact shadow along the bottom (y=13..15)
    hline(img, 4, 28, 14, pave[0])
    hline(img, 6, 26, 15, pave[0])
    put_px(img, 3, 13, pave[0])
    put_px(img, 29, 13, pave[0])
    put_px(img, 5, 15, pave[1])
    put_px(img, 27, 15, pave[1])

    # Cylinder vertical profile at each x:
    # Top y=1 (or 2 at extreme left), bottom y=13, height = 13px -> top plane y=2..6 (~40%), front face y=7..12 (~60%).

    # 2. Left protruding moss-green quilt end (x=2..6, y=2..13)
    left_heights = {
        2: (5, 10),
        3: (3, 12),
        4: (2, 13),
        5: (2, 13),
        6: (2, 13),
    }
    for x, (y0, y1) in left_heights.items():
        for y in range(y0, y1 + 1):
            if x == 2 or y == y0 or y == y1 or (x == 3 and (y == 3 or y == 12)):
                put_px(img, x, y, moss[0])
            else:
                # Quilted puff texture & top-left lighting on protruding moss quilt
                if y <= 4:
                    c = moss[5] if x <= 4 else moss[4]
                elif y <= 7:
                    c = moss[4] if (x + y) % 3 != 0 else moss[3]
                elif y <= 10:
                    c = moss[2] if (x + y) % 3 == 0 else moss[3]
                else:
                    c = moss[1]
                put_px(img, x, y, c)

    # 3. Curved white birch-bark sleeve wrapping around the quilt cylinder (x=6..24, y=1..13)
    # The bark sleeve wraps over the top and curves down the front to y=11, where its curved lower lip sits over
    # the lower front of the moss-green quilt (y=11..13 shows moss quilt tucked underneath, making the curved sleeve unmistakable!)
    for x in range(6, 25):
        # Upper outline of birch sleeve
        put_px(img, x, 1, white[0])

        # Left edge collar of birch sleeve at x=6 (curved C-edge wrapping around quilt)
        if x == 6:
            put_px(img, 6, 2, white[0])
            for y in range(3, 11):
                put_px(img, 6, y, white[0] if y in (10,) else white[2])
            put_px(img, 5, 3, white[0])
            put_px(img, 5, 4, white[5])
            put_px(img, 5, 5, white[5])
            put_px(img, 5, 6, white[4])
            put_px(img, 5, 7, white[3])
            put_px(img, 5, 8, white[2])
            put_px(img, 5, 9, white[0])

        # Top plane of birch-bark sleeve (y=2..5): bright sunlit papery white
        for y in range(2, 6):
            if y == 2:
                c = white[6] if x < 21 else white[5]
            elif y == 3:
                c = white[6]
            elif y == 4:
                c = white[5]
            else:
                c = white[4]
            put_px(img, x, y, c)

        # Front curved face of birch-bark sleeve (y=6..10)
        for y in range(6, 11):
            if y == 6:
                c = white[4]
            elif y == 7:
                c = white[3]
            elif y == 8:
                c = white[2]
            elif y == 9:
                c = cream[2] if (x % 5 == 0) else white[1]  # warm papery birch inner tone near lower lip
            else:
                c = white[0]  # lower edge outline of the curved bark flap at y=10
            put_px(img, x, y, c)

        # Lower front of the thick moss-green quilt visible beneath the curved bark flap (y=11..13)
        put_px(img, x, 11, moss[2] if x % 3 != 0 else moss[1])
        put_px(img, x, 12, moss[1])
        put_px(img, x, 13, moss[0])

    # Authentic dark horizontal birch-bark lenticels (striations/notches) across the white sleeve
    lenticels = [
        (8, 3, 2, white[2]),
        (7, 6, 3, wood[2]),
        (10, 4, 2, white[2]),
        (9, 8, 2, wood[1]),
        (11, 2, 2, white[3]),
        (19, 3, 3, white[2]),
        (18, 6, 2, wood[2]),
        (20, 5, 2, wood[3]),
        (19, 8, 3, wood[1]),
        (22, 4, 2, white[2]),
    ]
    for lx, ly, lw, lcol in lenticels:
        for dx in range(lw):
            if 6 < lx + dx < 24:
                put_px(img, lx + dx, ly, lcol)
    # Subtle peeling birch-bark curl highlight near top-left
    put_px(img, 9, 2, cream[5])
    put_px(img, 10, 2, cream[6])
    put_px(img, 21, 2, cream[5])

    # 4. Broad leather strap crossing the middle of the sleeve & quilt (x=13..17, y=1..13)
    for y in range(1, 14):
        # Dark leather side outlines at x=13 and x=17
        put_px(img, 13, y, wood[0])
        put_px(img, 17, y, wood[0])

        if y == 1 or y == 13:
            for x in range(13, 18):
                put_px(img, x, y, wood[0])
        else:
            # Top plane of leather strap (y=2..5) vs front face (y=6..12)
            if y <= 3:
                c_mid = cha[6]
                c_side = cha[5]
            elif y <= 5:
                c_mid = cha[5]
                c_side = cha[4]
            elif y <= 9:
                c_mid = cha[4]
                c_side = cha[3]
            elif y <= 11:
                c_mid = cha[3]
                c_side = cha[2]
            else:
                c_mid = cha[1]
                c_side = cha[1]
            put_px(img, 14, y, c_side)
            put_px(img, 15, y, c_mid)
            put_px(img, 16, y, c_side if y <= 5 else cha[2])

    # Brass / gold buckle on the front-top curve of the broad leather strap (x=13..17, y=5..9)
    for x in range(13, 18):
        put_px(img, x, 5, yellow[4] if x < 16 else yellow[3])
        put_px(img, x, 9, yellow[1] if x > 14 else yellow[2])
    for y in range(5, 10):
        put_px(img, 13, y, yellow[3] if y < 8 else yellow[1])
        put_px(img, 17, y, yellow[1])
    put_px(img, 13, 5, yellow[5])  # top-left glint on buckle
    put_px(img, 14, 5, yellow[5])
    # Buckle prong in center
    put_px(img, 15, 7, yellow[5])
    put_px(img, 15, 8, yellow[3])
    # Cast shadow 1px to the right of the strap onto the birch sleeve
    for y in range(2, 10):
        put_px(img, 18, y, white[2] if y < 6 else white[1])

    # 5. Exposed spiral end on the right (x=22..29, y=1..13)
    # Drawn as a clear 3/4 tilted elliptical cross-section centered at (25.5, 7.2), rx=3.6, ry=5.8
    ecx, ecy = 25.5, 7.2
    erx, ery = 3.6, 5.8

    # First fill the outer birch-bark cuff rim around the top/back/front arc of the ellipse,
    # and moss-green quilt base inside the cross-section
    end_pixels = set()
    for y in range(1, 14):
        for x in range(22, 30):
            dx = (x - ecx) / erx
            dy = (y - ecy) / ery
            d2 = dx * dx + dy * dy
            if d2 <= 1.05:
                end_pixels.add((x, y))

    for (x, y) in end_pixels:
        is_border = any(
            (x + ox, y + oy) not in end_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            # Top/left arc of right end belongs to the birch-bark sleeve cuff (y <= 10 and x <= 27)
            if y <= 9 and x <= 26:
                put_px(img, x, y, white[0])
            elif y <= 4:
                put_px(img, x, y, white[0])
            else:
                put_px(img, x, y, moss[0])
        else:
            # Base moss-green fill of the rolled quilt face (lit slightly top-left to bottom-right)
            if y + (x - 25) < 6:
                put_px(img, x, y, moss[4])
            elif y + (x - 25) < 9:
                put_px(img, x, y, moss[3])
            else:
                put_px(img, x, y, moss[2])

    # Crisp white birch-bark cuff thickness ring along the upper-left / top / upper-right rim of the spiral end
    birch_rim_pts = [
        (24, 2, white[5]), (25, 2, white[5]), (26, 2, white[4]), (27, 3, white[3]),
        (23, 3, white[5]), (23, 4, white[4]), (22, 5, white[4]), (22, 6, white[3]),
        (22, 7, white[3]), (22, 8, white[2]), (23, 9, white[2]),
    ]
    for bx, by, bcol in birch_rim_pts:
        if (bx, by) in end_pixels:
            put_px(img, bx, by, bcol)

    # Unmistakable dark-and-light spiral coil of the rolled moss quilt inside the exposed right end!
    # Trace an Archimedean spiral from center (26, 7) outward for 1.75 turns using moss[0]/foliage[0] dark crease
    # paired with moss[5] plush quilt fold highlights right beside the crease.
    # Explicit pixel coordinates tuned at 1x for ultra-clean spiral readability:
    spiral_dark = [
        (26, 7),                # inner core center
        (26, 6), (25, 6),       # curving up-left
        (24, 7), (24, 8),       # curving down-left
        (25, 9), (26, 9),       # curving bottom
        (27, 8), (27, 7),       # curving right-up
        (27, 5), (26, 4),       # outer upper-right turn
        (25, 4), (24, 5),       # outer upper-left turn
        (23, 7), (24, 10),      # outer lower-left sweep
        (25, 11), (26, 11), (27, 10),  # outer bottom tuck
    ]
    spiral_light = [
        (25, 7), (25, 8),       # plush lit fold around core
        (26, 8),
        (26, 5), (25, 5),       # upper lit quilt layer
        (23, 6), (23, 8),       # left plush fold
        (25, 10), (26, 10),     # lower plush fold
        (28, 7), (28, 6),       # right plush fold
    ]

    for sx, sy in spiral_light:
        if (sx, sy) in end_pixels:
            put_px(img, sx, sy, moss[5] if sy <= 7 else moss[4])

    for sx, sy in spiral_dark:
        if (sx, sy) in end_pixels:
            put_px(img, sx, sy, moss[0])

    # Ensure outer right outline of the spiral end stays intact and crisp
    for (x, y) in end_pixels:
        is_right_border = (x + 1, y) not in end_pixels or (x, y + 1) not in end_pixels or (x, y - 1) not in end_pixels
        if is_right_border and x >= 27:
            put_px(img, x, y, moss[0])

    return img


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-chestnut-writing-box", (32, 32), draw_chestnut_writing_box()),
        ("fa-elven-moonflower-mirror", (32, 48), draw_moonflower_mirror()),
        ("fa-elven-birch-quilt-roll", (32, 16), draw_birch_quilt_roll()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()