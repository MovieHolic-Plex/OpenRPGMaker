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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_wheelwright_tyres():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    steel = RAMPS["steel"]
    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    # Four nested ellipse regions in 3/4 top-down perspective:
    # Step down cy by +1 and shrink radii by -3 so upper arcs display 4px broad
    # top cylindrical planes while sides show 3px nested rings.
    ellipses = [
        (15.0, 13.85, 14.35),  # Tyre 1 outer boundary
        (16.0, 10.85, 11.35),  # Tyre 1 / Tyre 2 crease
        (17.0, 7.85, 8.35),    # Tyre 2 / Tyre 3 crease
        (18.0, 4.85, 5.35),    # Tyre 3 inner arch framing open center
    ]

    def in_region(idx, x, y):
        if x < 0 or x >= 32 or y < 0 or y >= 32:
            return False
        cy, rx, ry = ellipses[idx]
        return math.hypot((x - 15.5) / rx, (y - cy) / ry) <= 1.0

    regions = [set() for _ in range(4)]
    for idx in range(4):
        for y in range(32):
            for x in range(32):
                if in_region(idx, x, y):
                    regions[idx].add((x, y))

    outlines = [set() for _ in range(4)]
    for idx in range(4):
        reg = regions[idx]
        for (x, y) in reg:
            if (
                (x - 1, y) not in reg
                or (x + 1, y) not in reg
                or (x, y - 1) not in reg
                or (x, y + 1) not in reg
            ):
                outlines[idx].add((x, y))

    # Render the three nested broad iron tyres down to y=24 (before timber foot)
    for y in range(1, 25):
        for x in range(2, 30):
            pt = (x, y)
            if pt not in regions[0]:
                continue

            # Determine which tyre or outline owns this pixel
            if pt in outlines[0]:
                px(img, x, y, steel[0])
                continue

            if pt in regions[3]:
                if pt in outlines[3]:
                    px(img, x, y, steel[0])
                elif y >= 19:
                    # Concave lower inner iron band behind the front wedge
                    px(img, x, y, steel[2] if x < 16 else steel[1])
                # else: y <= 18 inside open center remains transparent (0,0,0,0)
                continue

            if pt in regions[2]:
                tyre_idx = 2
            elif pt in regions[1]:
                tyre_idx = 1
            else:
                tyre_idx = 0

            if pt in outlines[tyre_idx]:
                px(img, x, y, steel[0])
                continue

            cy_k = ellipses[tyre_idx][0]
            next_outline = outlines[tyre_idx + 1]
            next_reg = regions[tyre_idx + 1]

            # Upper half of each tyre: broad silver top cylindrical plane + front rim
            if y < cy_k - 1.5:
                is_front_rim = ((x, y + 1) in next_outline) or ((x, y + 1) in next_reg)
                if is_front_rim:
                    if x <= 12:
                        col = steel[4]
                    elif x <= 19:
                        col = steel[3]
                    else:
                        col = steel[2]
                else:
                    # Top-facing curved cylindrical silver band lit from top-left
                    is_crest = ((x, y - 1) not in outlines[tyre_idx])
                    if x <= 8:
                        col = steel[5] if is_crest else steel[4]
                    elif x <= 15:
                        col = steel[6] if is_crest else steel[5]
                    elif x <= 18:
                        col = steel[5]
                    elif x <= 22:
                        col = steel[4]
                    else:
                        col = steel[3] if is_crest else steel[2]
                px(img, x, y, col)
            else:
                # Side walls curving down into the notched timber foot
                if x < 15.5:
                    # Left side: outer curved iron catches top-left light, inner front rim mid
                    is_outer_col = ((x - 1, y) in outlines[tyre_idx])
                    if is_outer_col:
                        col = steel[5] if y <= 18 else steel[4]
                    else:
                        col = steel[4] if y <= 16 else steel[3]
                else:
                    # Right side: front rim mid-shaded, outer curve shaded darker right
                    is_outer_col = ((x + 1, y) in outlines[tyre_idx])
                    if is_outer_col:
                        col = steel[2] if y <= 18 else steel[1]
                    else:
                        col = steel[3] if y <= 17 else steel[2]
                px(img, x, y, col)

    # Subtle hand-forged weld/rivet marks across the three broad iron bands
    px(img, 9, 4, steel[3])
    px(img, 8, 4, steel[6])
    px(img, 19, 7, steel[3])
    px(img, 18, 7, steel[6])
    px(img, 10, 14, steel[2])
    px(img, 10, 13, steel[5])

    # Notched timber foot cradling the nested tyres on left (x=2..10) and right (x=21..29)
    # y=21: outer cheek tops and wooden teeth outlines between the nested iron bands
    for x in (2, 3, 5, 8, 23, 26, 28, 29):
        px(img, x, 21, wood[0])

    # y=22: iron bands sit inside notches while wooden teeth rise between them
    px(img, 2, 22, wood[0])
    px(img, 3, 22, wood[6])
    px(img, 5, 22, wood[6])
    px(img, 8, 22, wood[5])

    px(img, 23, 22, wood[4])
    px(img, 26, 22, wood[4])
    px(img, 28, 22, wood[5])
    px(img, 29, 22, wood[0])

    # y=23: dark notch slot bases around each iron tyre + timber top plane
    left_y23 = [wood[0], wood[6], wood[1], wood[5], wood[1], wood[1], wood[5], wood[1], wood[1]]
    for i, c in enumerate(left_y23):
        px(img, 2 + i, 23, c)

    right_y23 = [wood[1], wood[1], wood[4], wood[1], wood[1], wood[4], wood[1], wood[4], wood[0]]
    for i, c in enumerate(right_y23):
        px(img, 21 + i, 23, c)

    # y=24: continuous front-top bevel lip of the notched timber foot
    left_y24 = [wood[0], wood[6], wood[6], wood[5], wood[6], wood[5], wood[5], wood[4]]
    for i, c in enumerate(left_y24):
        px(img, 2 + i, 24, c)

    right_y24 = [wood[4], wood[5], wood[4], wood[4], wood[5], wood[4], wood[3], wood[0]]
    for i, c in enumerate(right_y24):
        px(img, 22 + i, 24, c)

    # y=25..27: front vertical face of left & right timber cheeks with grain
    left_front = [
        [wood[0], wood[4], wood[4], wood[3], wood[4], wood[3], wood[3], wood[2]],
        [wood[0], wood[3], wood[2], wood[2], wood[3], wood[3], wood[2], wood[2]],
        [wood[0], wood[3], wood[3], wood[2], wood[2], wood[1], wood[2], wood[1]],
    ]
    right_front = [
        [wood[3], wood[3], wood[2], wood[3], wood[3], wood[2], wood[2], wood[0]],
        [wood[2], wood[2], wood[1], wood[2], wood[1], wood[1], wood[1], wood[0]],
        [wood[2], wood[1], wood[2], wood[1], wood[1], wood[1], wood[1], wood[0]],
    ]
    for dy in range(3):
        for i, c in enumerate(left_front[dy]):
            px(img, 2 + i, 25 + dy, c)
        for i, c in enumerate(right_front[dy]):
            px(img, 22 + i, 25 + dy, c)

    # y=28: bottom outline of side timber cheeks
    hline(img, 2, 9, 28, wood[0])
    hline(img, 22, 29, 28, wood[0])

    # Dark front wedge (center x=9..22, y=19..29) directly below the open center
    hline(img, 12, 19, 19, dwood[0])

    # Top sloped bevel plane of the dark front wedge (y=20..21)
    wedge_y20 = [dwood[0], dwood[5], dwood[5], dwood[5], dwood[4], dwood[4], dwood[4], dwood[3], dwood[3], dwood[0]]
    wedge_y21 = [dwood[0], dwood[5], dwood[4], dwood[4], dwood[4], dwood[3], dwood[3], dwood[3], dwood[2], dwood[0]]
    for i, c in enumerate(wedge_y20):
        px(img, 11 + i, 20, c)
    for i, c in enumerate(wedge_y21):
        px(img, 11 + i, 21, c)

    # Front ridge edge of wedge (y=22, widening to x=10..21)
    wedge_y22 = [
        dwood[0], dwood[4], dwood[4], dwood[3], dwood[3], dwood[3],
        dwood[3], dwood[2], dwood[2], dwood[2], dwood[1], dwood[0],
    ]
    for i, c in enumerate(wedge_y22):
        px(img, 10 + i, 22, c)

    # Dark sloped front face of wedge (y=23..25 at x=10..21, y=26..28 at x=9..22)
    wedge_mid = [
        [dwood[0], dwood[3], dwood[2], dwood[2], dwood[2], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
        [dwood[0], dwood[3], dwood[2], dwood[2], dwood[1], dwood[2], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
        [dwood[0], dwood[2], dwood[2], dwood[1], dwood[1], dwood[1], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
    ]
    for dy in range(3):
        for i, c in enumerate(wedge_mid[dy]):
            px(img, 10 + i, 23 + dy, c)

    wedge_low = [
        [dwood[0], dwood[3], dwood[2], dwood[2], dwood[2], dwood[1], dwood[1], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
        [dwood[0], dwood[2], dwood[2], dwood[1], dwood[1], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
        [dwood[0], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]],
    ]
    for dy in range(3):
        for i, c in enumerate(wedge_low[dy]):
            px(img, 9 + i, 26 + dy, c)

    hline(img, 9, 22, 29, dwood[0])

    # Opaque floor contact shadow beneath timber cheeks (y=29) and projecting wedge (y=30)
    px(img, 2, 29, asphalt[0])
    hline(img, 3, 8, 29, ink[0])
    hline(img, 23, 28, 29, ink[0])
    px(img, 29, 29, asphalt[0])

    px(img, 9, 30, asphalt[0])
    hline(img, 10, 21, 30, ink[0])
    px(img, 22, 30, asphalt[0])

    # Keep draw referenced cleanly
    _ = draw
    return img


def draw_sheet_metal_stack():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    aka = RAMPS["aka"]
    ink = RAMPS["ink"]
    asphalt = RAMPS["asphalt"]

    # 1. Flat left & center portion of top copper sheet (x=2..31, y=2..6)
    hline(img, 3, 31, 2, aka[0])  # back outline
    for y in range(3, 7):
        px(img, 2, y, aka[0])  # left outline
        for x in range(3, 32):
            if x == 3:
                col = aka[7] if y <= 4 else aka[6]
            elif y == 3:
                if x <= 14:
                    col = aka[7]
                elif x <= 26:
                    col = aka[6]
                else:
                    col = aka[5]
            else:
                # Diagonal metallic sheen across flat copper top surface
                diag = x + 2 * y
                if 16 <= diag <= 18:
                    col = aka[7]
                elif 14 <= diag <= 22:
                    col = aka[6]
                elif x >= 26:
                    col = aka[4]
                else:
                    col = aka[5]
            px(img, x, y, col)

    # Subtle hammer/sheen accents on flat top plane
    px(img, 7, 5, aka[6])
    px(img, 22, 4, aka[6])
    px(img, 23, 4, aka[6])

    # 2. Front alternating bright and dark copper sheet edges (y=7..14)
    # Row y=7: Sheet 1 bright front edge (x=2..32; lifts into curl at x=33+)
    px(img, 2, 7, aka[0])
    for x in range(3, 33):
        if x <= 15:
            col = aka[7] if (x % 5 != 0) else aka[6]
        elif x <= 27:
            col = aka[6] if (x % 6 != 2) else aka[7]
        else:
            col = aka[6]
        px(img, x, 7, col)

    # Row y=8: Dark recessed edge shadow under Sheet 1 (Sheet 2 steps out 1px left at x=1..2)
    px(img, 1, 8, aka[0])
    px(img, 2, 8, aka[5])
    for x in range(3, 35):
        col = aka[0] if (x >= 22 or x in (7, 8, 16, 17)) else aka[1]
        if x in (4, 12):
            col = aka[2]
        px(img, x, 8, col)

    # Row y=9: Sheet 2 continuous bright copper front edge (x=1..46)
    px(img, 1, 9, aka[0])
    for x in range(2, 46):
        if x <= 13:
            col = aka[7] if (x % 4 != 3) else aka[6]
        elif x <= 29:
            col = aka[6] if (x not in (18, 19, 25)) else aka[7]
        elif x <= 40:
            col = aka[5] if (x not in (33, 37)) else aka[6]
        else:
            col = aka[4] if x >= 43 else aka[5]
        px(img, x, 9, col)
    px(img, 46, 9, aka[0])

    # Row y=10: Dark shadow gap between Sheet 2 and Sheet 3
    px(img, 1, 10, aka[0])
    for x in range(2, 46):
        col = aka[0] if (x >= 28 or x in (6, 14, 15, 23)) else aka[1]
        if x in (5, 10):
            col = aka[2]
        px(img, x, 10, col)
    px(img, 46, 10, aka[0])

    # Row y=11: Sheet 3 bright copper front edge (recessed 1px to x=2..45 for organic sheet stagger)
    px(img, 2, 11, aka[0])
    for x in range(3, 45):
        if x <= 14:
            col = aka[6] if (x not in (5, 6, 11)) else aka[7]
        elif x <= 31:
            col = aka[5] if (x not in (17, 22, 23, 28)) else aka[6]
        else:
            col = aka[4] if x >= 40 else aka[5]
        px(img, x, 11, col)
    px(img, 45, 11, aka[0])

    # Row y=12: Dark shadow gap under Sheet 3 (Sheet 4 steps back out to x=1..46)
    px(img, 1, 12, aka[0])
    px(img, 2, 12, aka[5])
    for x in range(3, 45):
        col = aka[0] if (x >= 24 or x in (8, 9, 18)) else aka[1]
        px(img, x, 12, col)
    px(img, 45, 12, aka[3])
    px(img, 46, 12, aka[0])

    # Row y=13: Sheet 4 (bottom sheet) bright/warm copper front edge (x=1..46)
    px(img, 1, 13, aka[0])
    for x in range(2, 46):
        if x <= 12:
            col = aka[6] if (x != 4) else aka[7]
        elif x <= 28:
            col = aka[5] if (x not in (16, 21)) else aka[6]
        elif x <= 39:
            col = aka[4] if (x != 34) else aka[5]
        else:
            col = aka[3] if x >= 44 else aka[4]
        px(img, x, 13, col)
    px(img, 46, 13, aka[0])

    # Row y=14: Crisp dark copper bottom outline + corner ground shadows
    px(img, 1, 14, asphalt[0])
    hline(img, 2, 45, 14, aka[0])
    px(img, 46, 14, asphalt[0])

    # Row y=15: Soft opaque floor contact shadow
    px(img, 2, 15, asphalt[0])
    hline(img, 3, 44, 15, ink[0])
    px(img, 45, 15, asphalt[0])

    # 3. Curled-back front-right corner of the top sheet + exposed Sheet 2 corner (x=30..46, y=0..8)
    # Each row maps "." -> leave untouched, "0".."7" -> aka[0..7] starting at x=30
    curl_rows = [
        # x = 30..46 (17 columns)
        "....000000.......",  # y=0: raised curl arch outline peaking above y=2 back edge
        "...067655500.....",  # y=1: upper rim of curled corner
        "..064445566500...",  # y=2: concave curled flap curving into right roll
        "4307544567765000.",  # y=3: cut edge glint (33), underside, gleaming roll ridge, Sheet 2 back outline
        "32075456776002450",  # y=4: shadow on Sheet 1, curled flap & roll ridge, exposed Sheet 2 corner
        ".2076567600124550",  # y=5: lifted front edge curving into roll + cast shadow on Sheet 2
        "..377760011245540",  # y=6: Sheet 1 front edge bending smoothly upward + exposed Sheet 2
        "...76001124555440",  # y=7: smooth lift off y=7 row + cast shadow + exposed Sheet 2 top
        ".....123455554440",  # y=8: shadow tapering across Sheet 2 top plane above y=9 edge
    ]
    for y, row_str in enumerate(curl_rows):
        for dx, ch in enumerate(row_str):
            if ch != ".":
                px(img, 30 + dx, y, aka[int(ch)])

    _ = draw
    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wheelwright-tyres", (32, 32), draw_wheelwright_tyres()),
        ("fa-sheet-metal-stack", (48, 16), draw_sheet_metal_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()