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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_squat_wheel_6(img, x0, y0, S):
    # 6x6 squat flanged iron mine wheel (rear pair)
    for dy in range(6):
        for dx in range(6):
            if (dx in (0, 5)) and (dy in (0, 5)):
                continue
            x, y = x0 + dx, y0 + dy
            is_border = (
                dx == 0 or dx == 5 or dy == 0 or dy == 5
                or (dx in (1, 4) and dy in (1, 4) and False)
            )
            if is_border:
                px(img, x, y, S[0])
            else:
                if dx + dy <= 4:
                    px(img, x, y, S[3])
                else:
                    px(img, x, y, S[1])
    # Top-left flange gleam and center hub
    px(img, x0 + 1, y0 + 1, S[4])
    px(img, x0 + 2, y0 + 1, S[4])
    px(img, x0 + 2, y0 + 2, S[4])
    px(img, x0 + 3, y0 + 2, S[2])
    px(img, x0 + 2, y0 + 3, S[2])
    px(img, x0 + 3, y0 + 3, S[0])


def draw_squat_wheel_7(img, x0, y0, S):
    # 7x7 squat flanged iron mine wheel (front pair)
    clipped = {
        (0, 0), (1, 0), (5, 0), (6, 0),
        (0, 1), (6, 1),
        (0, 5), (6, 5),
        (0, 6), (1, 6), (5, 6), (6, 6),
    }
    inside = {(dx, dy) for dy in range(7) for dx in range(7) if (dx, dy) not in clipped}
    for dx, dy in inside:
        x, y = x0 + dx, y0 + dy
        neighbors = [(dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)]
        if any(n not in inside for n in neighbors):
            px(img, x, y, S[0])
        else:
            if dx + dy <= 5:
                px(img, x, y, S[4])
            elif dx + dy <= 7:
                px(img, x, y, S[2])
            else:
                px(img, x, y, S[1])
    # Flange highlight & heavy axle hub
    px(img, x0 + 2, y0 + 1, S[5])
    px(img, x0 + 1, y0 + 2, S[5])
    rect(img, x0 + 2, y0 + 2, x0 + 4, y0 + 4, S[1])
    px(img, x0 + 2, y0 + 2, S[3])
    px(img, x0 + 3, y0 + 3, S[5])
    px(img, x0 + 4, y0 + 4, S[0])


def make_tipping_skip():
    # 48x32 px: Empty iron mine cart on four squat wheels, bucket tipped forward,
    # exposing broad black interior above a red triangular chassis.
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    S = PAL["steel"]
    K = PAL["kuro"]
    R = PAL["red"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow on ground
    hline(img, 6, 41, 28, SH1)
    hline(img, 5, 42, 29, SH1)
    hline(img, 8, 17, 29, SH0)
    hline(img, 30, 39, 29, SH0)
    hline(img, 10, 37, 30, SH1)
    hline(img, 10, 15, 30, SH0)
    hline(img, 32, 37, 30, SH0)

    # 2. Rear chassis tie-bar & two rear squat wheels (clearly visible at outer rear corners)
    rect(img, 8, 22, 39, 24, S[1])
    hline(img, 8, 39, 22, S[0])
    hline(img, 8, 39, 24, S[0])
    draw_squat_wheel_6(img, 4, 20, S)
    draw_squat_wheel_6(img, 38, 20, S)

    # 3. Red triangular end A-frames (trunnion supports rising from wheelbase to side pivots)
    # Left red triangular A-frame
    for y in range(12, 24):
        dy = y - 12
        xl = 5
        xr = min(10, 6 + dy // 2)
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 23 or y == 12:
                px(img, x, y, R[0])
            elif x == xl + 1:
                px(img, x, y, R[4])
            else:
                px(img, x, y, R[3])
    # Right red triangular A-frame
    for y in range(12, 24):
        dy = y - 12
        xl = max(37, 41 - dy // 2)
        xr = 42
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 23 or y == 12:
                px(img, x, y, R[0])
            elif x == xl + 1:
                px(img, x, y, R[3])
            else:
                px(img, x, y, R[2])

    # 4. Prominent front red triangular chassis beneath the tipped bucket
    # Horizontal lower red chassis rail spanning between wheel axles
    hline(img, 9, 38, 24, R[0])
    hline(img, 10, 24, 25, R[4])
    hline(img, 25, 37, 25, R[3])
    hline(img, 10, 23, 26, R[3])
    hline(img, 24, 37, 26, R[2])
    hline(img, 9, 38, 27, R[0])
    # Diagonal chassis tie bars to rear wheels
    px(img, 8, 23, R[3])
    px(img, 9, 24, R[3])
    px(img, 38, 24, R[2])
    px(img, 39, 23, R[2])

    # Central red triangular A-frame cradle rising from y=25 up to bucket saddle y=19
    for y in range(19, 26):
        dy = y - 19  # 0..6
        xl = 20 - int(round(dy * 1.15))  # 20 down to 13
        xr = 27 + int(round(dy * 1.15))  # 27 up to 34
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, R[0])
            elif x <= xl + 2:
                # Sunlit left diagonal red strut
                px(img, x, y, R[5] if x == xl + 1 else R[4])
            elif x >= xr - 2:
                # Shaded right diagonal red strut
                px(img, x, y, R[3] if x == xr - 2 else R[2])
            elif x in (23, 24):
                # Central red vertical king-post
                px(img, x, y, R[4] if x == 23 else R[2])
            else:
                # Recessed red triangular web gusset
                px(img, x, y, R[1] if y > 20 else R[0])
    # Chassis rivets
    for rx in (16, 20, 27, 31):
        px(img, rx, 25, R[5] if rx < 25 else R[4])

    # 5. Front pair of squat iron wheels
    draw_squat_wheel_7(img, 9, 23, S)
    draw_squat_wheel_7(img, 32, 23, S)

    # 6. Tipped-forward iron skip bucket (y=2..19)
    # Top/back tilted iron exterior wall (visible top plane in 3/4 view: y=2..6)
    hline(img, 9, 38, 2, S[0])
    for y, (xl, xr) in enumerate([(8, 39), (7, 40), (6, 41)], start=3):
        px(img, xl, y, S[0])
        px(img, xr, y, S[0])
        for x in range(xl + 1, xr):
            if y == 3:
                px(img, x, y, S[5] if x < 26 else S[4])
            elif y == 4:
                px(img, x, y, S[4] if x < 26 else S[3])
            else:
                # Rolled top rim catching top-left light
                px(img, x, y, S[6] if x < 22 else (S[5] if x < 34 else S[4]))
        # Central welded seam & rivets on top plate
        px(img, 23, y, S[5])
        px(img, 24, y, S[2])
    for rx in (11, 16, 20, 27, 31, 36):
        px(img, rx, 3, S[6] if rx < 25 else S[5])

    # Upper inner rim overhang at y=6
    px(img, 6, 6, S[0])
    px(img, 7, 6, S[5])
    hline(img, 8, 39, 6, S[0])
    px(img, 40, 6, S[3])
    px(img, 41, 6, S[0])

    # Open mouth exposing broad black interior (y=7..17), tapering slightly toward front lip
    for y in range(7, 18):
        taper = 0 if y <= 11 else (1 if y <= 14 else 2)
        xl = 6 + taper
        xr = 41 - taper

        # Left thick iron bucket wall
        px(img, xl, y, S[0])
        px(img, xl + 1, y, S[5] if y <= 12 else S[4])
        px(img, xl + 2, y, S[3] if y <= 11 else S[2])
        px(img, xl + 3, y, S[0])

        # Right thick iron bucket wall
        px(img, xr - 3, y, S[0])
        px(img, xr - 2, y, S[3] if y <= 11 else S[2])
        px(img, xr - 1, y, S[2] if y <= 12 else S[1])
        px(img, xr, y, S[0])

        # Rivets along tilted side rims
        if y in (8, 12, 16):
            px(img, xl + 1, y, S[6])
            px(img, xr - 1, y, S[4])

        # Broad black interior (empty blackened sheet-iron hopper)
        ix0, ix1 = xl + 4, xr - 4
        for x in range(ix0, ix1 + 1):
            if y <= 11:
                # Deep interior back shadow
                if x == ix0 and y >= 9:
                    px(img, x, y, K[1])
                else:
                    px(img, x, y, K[0])
            elif y == 12:
                # Subtle inner hopper crease line
                px(img, x, y, K[1] if (ix0 + 1 <= x <= ix1 - 1 and x % 4 != 0) else K[0])
            elif y <= 16:
                # Tilted empty black bottom plate with faint scraped metal ribs
                if x in (17, 30) and y >= 14:
                    px(img, x, y, K[2] if x == 17 else K[1])
                elif x <= ix0 + 2 or (y >= 15 and x < 24):
                    px(img, x, y, K[1])
                else:
                    px(img, x, y, K[0])
            else:
                # Worn dark edge just inside pouring lip
                px(img, x, y, K[2] if x < 25 else K[1])

    # Trunnion pivot hubs locking bucket sides to red end A-frames
    rect(img, 4, 11, 6, 13, S[0])
    px(img, 5, 12, S[5])
    rect(img, 41, 11, 43, 13, S[0])
    px(img, 42, 12, S[4])

    # Lower tipped-forward iron pouring lip (y=18..19) resting above red triangular chassis
    hline(img, 8, 39, 18, S[0])
    hline(img, 9, 24, 18, S[5])
    hline(img, 25, 38, 18, S[4])
    for rx in (11, 17, 23, 24, 30, 36):
        px(img, rx, 18, S[6] if rx < 25 else S[5])
    hline(img, 9, 38, 19, S[0])
    hline(img, 10, 19, 19, S[2])
    hline(img, 28, 37, 19, S[1])
    # Center iron pivot latch clasping apex of red triangular chassis
    rect(img, 22, 19, 25, 20, S[0])
    px(img, 23, 19, S[4])
    px(img, 24, 19, S[3])

    return img


def draw_square_brass_pull(img, x0, y0, B, S, K):
    # 5x5 large square brass pull centered at x0..x0+4, y0..y0+4
    # Cast drop-shadow on iron drawer front right/below pull
    hline(img, x0 + 1, x0 + 5, y0 + 5, S[0])
    vline(img, x0 + 5, y0 + 1, y0 + 4, S[1])

    # Outer 5x5 brass square ring
    px(img, x0, y0, B[4])
    hline(img, x0 + 1, x0 + 3, y0, B[5])
    px(img, x0 + 4, y0, B[3])

    vline(img, x0, y0 + 1, y0 + 3, B[4])
    vline(img, x0 + 4, y0 + 1, y0 + 3, B[1])

    px(img, x0, y0 + 4, B[3])
    hline(img, x0 + 1, x0 + 3, y0 + 4, B[2])
    px(img, x0 + 4, y0 + 4, B[0])

    # Recessed center grip inside the square pull (3x3)
    hline(img, x0 + 1, x0 + 3, y0 + 1, B[0])
    px(img, x0 + 1, y0 + 2, K[0])
    px(img, x0 + 2, y0 + 2, K[0])
    px(img, x0 + 3, y0 + 2, B[1])
    px(img, x0 + 1, y0 + 3, B[4])
    px(img, x0 + 2, y0 + 3, B[3])
    px(img, x0 + 3, y0 + 3, B[2])


def make_strongbox_drawers():
    # 32x32 px: Squat iron strongbox, two thick drawers pulled out to different depths,
    # large square brass pull centered on each projecting front.
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    S = PAL["steel"]
    K = PAL["kuro"]
    B = PAL["yellow"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    # 1. Ground contact shadows (under squat box feet and projecting lower drawer)
    rect(img, 3, 23, 5, 24, SH0)
    rect(img, 25, 23, 29, 24, SH0)
    px(img, 29, 22, SH1)
    hline(img, 6, 26, 30, SH0)
    px(img, 5, 30, SH1)
    px(img, 26, 29, SH1)
    px(img, 27, 29, SH1)

    # 2. Squat iron strongbox outer body (x=2..28, width=27, center x=15; y=2..23)
    # Top plane (y=2..9 -> 8px deep 3/4 top surface)
    hline(img, 3, 27, 2, S[0])
    for y in range(3, 9):
        px(img, 2, y, S[0])
        px(img, 28, y, S[0])
        for x in range(3, 28):
            if y == 3:
                px(img, x, y, S[5] if x < 21 else S[4])
            elif y == 8:
                # Front-top edge bevel highlight
                px(img, x, y, S[6] if x < 18 else (S[5] if x < 25 else S[4]))
            else:
                # Recessed iron top panel + heavy side & center iron bands
                if x in (3, 4):
                    px(img, x, y, S[5] if x == 3 else S[4])
                elif x in (26, 27):
                    px(img, x, y, S[3] if x == 26 else S[2])
                elif x in (14, 15, 16):
                    px(img, x, y, S[4] if x < 16 else S[3])
                elif y == 4:
                    px(img, x, y, S[2])
                else:
                    px(img, x, y, S[4] if (x + y < 22) else S[3])
    # Top corner & strap rivets
    for rx, ry in [(3, 4), (3, 7), (15, 4), (15, 7), (27, 4), (27, 7)]:
        px(img, rx, ry, S[6] if rx < 20 else S[5])
    hline(img, 2, 28, 9, S[0])

    # Left & right heavy iron casing pillars + squat corner feet (y=10..23)
    for y in range(10, 23):
        # Left pillar (x=2..4)
        px(img, 2, y, S[0])
        px(img, 3, y, S[4] if y < 19 else S[3])
        px(img, 4, y, S[2])
        # Right pillar (x=26..28)
        px(img, 26, y, S[1])
        px(img, 27, y, S[2] if y < 19 else S[1])
        px(img, 28, y, S[0])
        if y in (11, 16, 20):
            px(img, 3, y, S[5])
            px(img, 27, y, S[4])
    # Squat iron feet at base of casing (y=22..23)
    hline(img, 2, 5, 22, S[0])
    px(img, 3, 22, S[3])
    px(img, 4, 22, S[2])
    hline(img, 2, 5, 23, S[0])
    hline(img, 25, 28, 22, S[0])
    px(img, 26, 22, S[2])
    px(img, 27, 22, S[1])
    hline(img, 25, 28, 23, S[0])

    # 3. LOWER DRAWER: pulled out deeply (top/interior y=19..22, thick front face y=23..29)
    for y in range(19, 23):
        # Left drawer sidewall rail
        px(img, 5, y, S[0])
        px(img, 6, y, S[2] if y == 19 else S[4])
        px(img, 7, y, S[0])
        # Right drawer sidewall rail
        px(img, 23, y, S[0])
        px(img, 24, y, S[1] if y == 19 else S[3])
        px(img, 25, y, S[0])
        # Pulled-out dark compartment interior
        for x in range(8, 23):
            if y == 19:
                # Overhang shadow cast by upper drawer
                px(img, x, y, K[0])
            elif x in (12, 18):
                # Iron drawer dividers inside
                px(img, x, y, S[2] if y > 20 else S[1])
            else:
                px(img, x, y, K[1] if (y == 22 and x < 18) else K[0])

    # Lower drawer thick projecting front (x=5..25, y=23..29 -> 21x7 px)
    for y in range(23, 30):
        px(img, 5, y, S[0])
        px(img, 25, y, S[0])
        if y == 23:
            for x in range(6, 25):
                px(img, x, y, S[5] if x < 19 else S[4])
        elif y == 29:
            hline(img, 5, 25, y, S[0])
        else:
            for x in range(6, 25):
                if x == 6:
                    px(img, x, y, S[4])
                elif x == 24:
                    px(img, x, y, S[1])
                elif y == 28:
                    px(img, x, y, S[1] if x > 14 else S[2])
                else:
                    px(img, x, y, S[3] if x < 16 else S[2])
    for rx, ry in [(7, 24), (23, 24), (7, 27), (23, 27)]:
        px(img, rx, ry, S[5] if rx < 15 else S[4])
    draw_square_brass_pull(img, 13, 24, B, S, K)

    # 4. UPPER DRAWER: pulled out shallowly (top/interior y=10..11, thick front face y=12..18)
    for y in range(10, 12):
        px(img, 5, y, S[0])
        px(img, 6, y, S[3] if y == 10 else S[4])
        px(img, 7, y, S[0])
        px(img, 23, y, S[0])
        px(img, 24, y, S[2] if y == 10 else S[3])
        px(img, 25, y, S[0])
        for x in range(8, 23):
            if y == 10:
                px(img, x, y, K[0])
            elif x == 15:
                px(img, x, y, S[2])
            else:
                px(img, x, y, K[1])

    # Upper drawer thick projecting front (x=5..25, y=12..18 -> 21x7 px)
    for y in range(12, 19):
        px(img, 5, y, S[0])
        px(img, 25, y, S[0])
        if y == 12:
            for x in range(6, 25):
                px(img, x, y, S[5] if x < 19 else S[4])
        elif y == 18:
            hline(img, 5, 25, y, S[0])
        else:
            for x in range(6, 25):
                if x == 6:
                    px(img, x, y, S[4])
                elif x == 24:
                    px(img, x, y, S[1])
                elif y == 17:
                    px(img, x, y, S[1] if x > 14 else S[2])
                else:
                    px(img, x, y, S[3] if x < 16 else S[2])
    for rx, ry in [(7, 13), (23, 13), (7, 16), (23, 16)]:
        px(img, rx, ry, S[5] if rx < 15 else S[4])
    draw_square_brass_pull(img, 13, 13, B, S, K)

    return img


def make_granite_bathtub():
    # 48x32 px: Low octagonal granite tub, deep blue opening, two broad handles cut
    # through the ends, and a copper band around its faceted front.
    rng = random.Random(42)
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    G = PAL["pavement"]
    W = PAL["blue"]
    C = PAL["aka"]
    SH0 = PAL["asphalt"][0]
    SH1 = PAL["pavement"][0]

    def oct_shift(x):
        if x < 15:
            return (15 - x + 1) // 2  # 1..4 for x=14..7
        elif x > 32:
            return (x - 32 + 1) // 2  # 1..4 for x=33..40
        return 0

    # 1. Ground contact shadow following the octagonal base
    for x in range(7, 42):
        cx = min(40, max(7, x))
        s = oct_shift(cx)
        yb = 28 - s
        if 8 <= x <= 40:
            px(img, x, yb + 1, SH0)
        if 12 <= x <= 41:
            px(img, x, min(30, yb + 2), SH1)

    # 2. Faceted vertical front granite wall (x=7..40) + copper band around faceted front
    for x in range(7, 41):
        s = oct_shift(x)
        y_top = 15 - s
        y_bot = 28 - s

        if x in (7, 40):
            vline(img, x, y_top, y_bot, G[0])
            # Copper band outer edge outline
            vline(img, x, y_top + 4, y_top + 8, C[0])
            continue

        px(img, x, y_top, G[0])
        px(img, x, y_bot, G[0])

        for dy in range(1, 13):  # dy = 1..12 between y_top and y_bot
            y = y_top + dy

            # Copper band spans dy = 4..8 across all three front facets
            if 4 <= dy <= 8:
                if dy in (4, 8):
                    px(img, x, y, C[0])
                else:
                    if x < 15:  # Sunlit front-left angled facet
                        base = C[6] if dy == 5 else (C[5] if dy == 6 else C[4])
                        if dy == 6 and x in (10, 13):
                            base = C[7]
                        px(img, x, y, base)
                    elif x == 15:  # Left facet ridge highlight
                        px(img, x, y, C[7] if dy == 5 else (C[6] if dy == 6 else C[5]))
                    elif x <= 31:  # Front-center flat facet
                        if dy == 5:
                            base = C[6] if x < 24 else C[5]
                        elif dy == 6:
                            base = C[4] if x < 26 else C[3]
                            if x in (18, 22, 26, 29):
                                base = C[6]
                            elif x in (19, 23, 27, 30):
                                base = C[2]
                        else:
                            base = C[3] if x < 24 else C[2]
                        px(img, x, y, base)
                    elif x == 32:  # Right facet ridge turn
                        px(img, x, y, C[4] if dy == 5 else (C[3] if dy == 6 else C[2]))
                    else:  # Shaded front-right angled facet
                        base = C[4] if dy == 5 else (C[3] if dy == 6 else C[1])
                        if dy == 6 and x in (35, 38):
                            base = C[5]
                        px(img, x, y, base)
            else:
                # Carved speckled granite facets above and below copper band
                speck = rng.randint(0, 6)
                if x < 15:  # Front-left facet (brightest)
                    idx = 5 if dy < 4 else (4 if dy < 11 else 3)
                    if speck == 0:
                        idx = min(6, idx + 1)
                    elif speck == 1:
                        idx = max(3, idx - 1)
                    px(img, x, y, G[idx])
                elif x == 15:  # Highlighted left facet edge
                    px(img, x, y, G[6] if dy < 4 else G[5])
                elif x <= 31:  # Front-center flat facet (medium)
                    idx = 4 if dy < 3 else (3 if dy < 11 else 2)
                    if speck == 0:
                        idx = min(5, idx + 1)
                    elif speck == 1:
                        idx = max(2, idx - 1)
                    px(img, x, y, G[idx])
                elif x == 32:  # Shaded right facet edge
                    px(img, x, y, G[2] if dy < 4 else G[1])
                else:  # Front-right facet (darkest)
                    idx = 2 if dy < 4 else 1
                    if speck == 0:
                        idx = 3 if dy < 4 else 2
                    px(img, x, y, G[idx])

    # 3. Octagonal granite top plane (x=7..40, y=3..15)
    for x in range(7, 41):
        s = oct_shift(x)
        yt = 3 + s
        yb = 15 - s
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x in (7, 40):
                px(img, x, y, G[0])
            else:
                # Top-left lit horizontal granite rim with subtle speckles
                base = 5 if (x + y < 34) else 4
                if y == yb - 1 and 15 <= x <= 31:
                    base = 6  # Crisp top-front rim highlight
                elif rng.randint(0, 7) == 0:
                    base = min(6, base + 1)
                elif rng.randint(0, 8) == 0:
                    base = max(3, base - 1)
                px(img, x, y, G[base])

    # 4. Two broad handles cut through the left (x=1..7) and right (x=40..46) ends
    # Left broad granite handle (y=5..14) seamlessly extending from left octagonal end
    for y in range(5, 15):
        for x in range(1, 8):
            if (x == 1 and y in (5, 14)):
                continue
            if y == 5 or y == 14 or x == 1 or (x == 2 and y in (5, 14)):
                px(img, x, y, G[0])
            elif y == 13:
                # 3D front vertical thickness of broad handle lug
                px(img, x, y, G[4] if x < 5 else G[3])
            elif y == 12:
                px(img, x, y, G[6] if x < 5 else G[5])
            else:
                # Smooth continuous granite top surface across x=2..7
                px(img, x, y, G[5] if (x + y) % 5 != 0 else G[6])
    # Cut-through aperture in left broad handle (x=4..5, y=7..11 with G[0] inner rim)
    rect(img, 3, 7, 6, 11, G[0])
    hline(img, 4, 5, 8, G[2])       # 1px inner stone wall thickness inside cut-out
    rect(img, 4, 9, 5, 10, TRANSPARENT)  # True binary transparent cut-through!

    # Right broad granite handle (y=5..14) seamlessly extending from right octagonal end
    for y in range(5, 15):
        for x in range(40, 47):
            if (x == 46 and y in (5, 14)):
                continue
            if y == 5 or y == 14 or x == 46 or (x == 45 and y in (5, 14)):
                px(img, x, y, G[0])
            elif y == 13:
                px(img, x, y, G[2])
            elif y == 12:
                px(img, x, y, G[4])
            else:
                px(img, x, y, G[4] if (x + y) % 5 != 0 else G[5])
    # Cut-through aperture in right broad handle (x=42..43, y=7..11)
    rect(img, 41, 7, 44, 11, G[0])
    hline(img, 42, 43, 8, G[1])     # 1px shaded inner stone thickness inside cut-out
    rect(img, 42, 9, 43, 10, TRANSPARENT)  # True binary transparent cut-through!

    # 5. Deep blue octagonal opening inside the granite rim (x=10..37, y=5..13)
    def inner_bounds(x):
        if 15 <= x <= 32:
            return 6, 12
        elif x in (13, 14, 33, 34):
            return 7, 11
        elif x in (11, 12, 35, 36):
            return 8, 10
        return None

    # Dark granite inner rim outline around opening
    px(img, 10, 8, G[0])
    px(img, 10, 9, G[0])
    px(img, 10, 10, G[0])
    px(img, 37, 8, G[0])
    px(img, 37, 9, G[0])
    px(img, 37, 10, G[0])

    for x in range(11, 37):
        yt, yb = inner_bounds(x)
        px(img, x, yt - 1, G[0])
        px(img, x, yb + 1, G[0])

        for y in range(yt, yb + 1):
            if y == yt:
                # 1px inner back granite basin wall descending to water
                px(img, x, y, G[1] if x < 27 else G[2])
            elif y == yt + 1:
                # Deep shadow where water meets inner stone wall
                px(img, x, y, W[0] if x < 28 else W[1])
            else:
                # Deep blue water filling the octagonal basin
                if x <= 13 or (y == yt + 2 and x < 20):
                    col = W[1]
                elif y == yb and 17 <= x <= 31:
                    col = W[3]
                elif x >= 31 and y >= yt + 2:
                    col = W[3]
                else:
                    col = W[2]
                px(img, x, y, col)

    # Subtle water surface ripples/glints in deep blue basin
    hline(img, 19, 23, 9, W[4])
    px(img, 21, 9, W[5])
    hline(img, 26, 29, 10, W[4])
    px(img, 16, 11, W[3])

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-tipping-skip", (48, 32), make_tipping_skip()),
        ("fa-dwarven-strongbox-drawers", (32, 32), make_strongbox_drawers()),
        ("fa-dwarven-granite-bathtub", (48, 32), make_granite_bathtub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()