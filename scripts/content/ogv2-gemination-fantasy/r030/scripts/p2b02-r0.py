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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def draw_singing_saw():
    """
    fa-tavern-singing-saw (32x32):
    A broad silver musical saw curves upward from a low walnut cradle,
    with its amber loop handle resting against the front foot and its rounded tip bent back.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    cwhite = PAL["coolwhite"]
    amber = PAL["orange"]
    brass = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow on floor under walnut cradle & amber handle
    hline(img, 5, 27, 29, pave[0])
    hline(img, 4, 26, 28, ink[0])
    hline(img, 6, 25, 30, pave[0])
    hline(img, 7, 13, 30, ink[0])
    hline(img, 19, 24, 30, ink[0])
    hline(img, 9, 27, 25, ink[0])
    hline(img, 10, 28, 24, pave[0])

    # 2. Low walnut cradle: back bolster & side stretcher rails (3/4 top-down)
    # Back bolster (x: 9..28, y: 18..24)
    hline(img, 10, 27, 18, wood[0])
    hline(img, 10, 18, 19, wood[5])
    hline(img, 19, 27, 19, wood[4])
    px(img, 9, 19, wood[0])
    px(img, 28, 19, wood[0])

    hline(img, 10, 17, 20, wood[4])
    hline(img, 18, 27, 20, wood[3])
    px(img, 13, 19, wood[6])
    px(img, 14, 19, wood[6])
    px(img, 9, 20, wood[0])
    px(img, 28, 20, wood[0])

    # Back bolster front face + right foot pad
    for y in (21, 22):
        hline(img, 10, 24, y, wood[2])
        hline(img, 25, 27, y, wood[1])
        px(img, 9, y, wood[0])
        px(img, 28, y, wood[0])
    hline(img, 24, 27, 23, wood[1])
    px(img, 28, 23, wood[0])
    hline(img, 24, 28, 24, wood[0])

    # Left & right walnut side rails connecting back bolster to front foot
    for y in range(20, 25):
        # Left rail (x: 6..10)
        px(img, 6, y, wood[0])
        px(img, 7, y, wood[5])
        px(img, 8, y, wood[4])
        px(img, 9, y, wood[3])
        px(img, 10, y, wood[0])
        # Right rail (x: 21..25)
        px(img, 21, y, wood[0])
        px(img, 22, y, wood[4])
        px(img, 23, y, wood[3])
        px(img, 24, y, wood[2])
        px(img, 25, y, wood[0])

    # Recessed dark walnut cradle bed / saw trough
    rect(img, 11, 21, 20, 24, dwood[1])
    hline(img, 11, 20, 21, dwood[0])

    # 3. Broad silver musical saw blade curving upward + rounded tip bent back
    # Main rising curved blade span: y -> (x_left, x_right)
    blade_spans = {
        24: (10, 19),
        23: (10, 19),
        22: (11, 20),
        21: (11, 20),
        20: (12, 21),
        19: (13, 21),
        18: (14, 22),
        17: (15, 23),
        16: (16, 24),
        15: (16, 24),
        14: (17, 25),
        13: (18, 26),
        12: (18, 26),
        11: (18, 26),
        10: (18, 26),
        9: (18, 26),
        8: (18, 25),
        7: (17, 25),
        6: (17, 24),
        5: (16, 23),
        4: (15, 22),
        3: (13, 20),
        2: (11, 18),
    }

    # Draw bent-back rounded tip first (curling backward/down-left behind the top arch)
    # Rounded tip span: y -> (x0, x1)
    tip_spans = {
        3: (10, 13),
        4: (8, 14),
        5: (8, 15),
        6: (8, 14),
        7: (9, 13),
        8: (10, 12),
    }
    for y, (tx0, tx1) in tip_spans.items():
        for x in range(tx0, tx1 + 1):
            is_edge = (
                x == tx0
                or (y == 8)
                or (y == 7 and x in (9, 13))
                or (y == 3 and x == 10)
                or (y == 4 and x == 8)
            )
            if is_edge:
                px(img, x, y, steel[0])
            elif x == tx0 + 1 and y <= 6:
                px(img, x, y, steel[4])
            elif y <= 4:
                px(img, x, y, steel[5])
            elif x >= tx1 - 1:
                # Shaded inner fold under the rising blade
                px(img, x, y, steel[1])
            else:
                px(img, x, y, steel[2] if y >= 6 else steel[3])
    # Clean rounded outline under tip
    px(img, 9, 8, steel[0])
    px(img, 13, 8, steel[0])
    hline(img, 10, 12, 9, steel[0])

    # Draw main broad musical saw blade
    for y, (xl, xr) in blade_spans.items():
        w = xr - xl
        for x in range(xl, xr + 1):
            t = (x - xl) / max(1, w)
            if y == 2:
                if x in (xl, xr):
                    c = steel[0]
                else:
                    c = cwhite[5] if x <= xl + 3 else steel[6]
            elif x == xl:
                # Left/upper smooth bowed spine outline (merges smoothly into top crest at y=3..4)
                if y in (3, 4):
                    c = steel[6]
                else:
                    c = steel[0]
            elif x == xr:
                # Right/lower toothed edge: fine 1px musical saw serrations
                if 6 <= y <= 21 and (y % 2 == 1):
                    c = steel[3]
                else:
                    c = steel[0]
            else:
                # Broad curved silver face with top-left light + diagonal flexing sheen bands
                band = (x + y * 0.75)
                if y <= 5:
                    # Bright top arch catching top-left sun
                    c = cwhite[5] if t < 0.55 else steel[6]
                elif t < 0.22:
                    c = steel[6]
                elif 11.5 <= (band % 11.0) or (band % 9.0) < 2.2:
                    c = cwhite[5] if t < 0.5 else steel[6]
                elif t < 0.55:
                    c = steel[5]
                elif t < 0.80:
                    c = steel[4] if y < 18 else steel[3]
                else:
                    c = steel[2] if y > 16 else steel[3]
            px(img, x, y, c)

    # Extra crisp top arch outline above y=2..4
    hline(img, 11, 18, 1, steel[0])
    px(img, 10, 2, steel[0])
    px(img, 19, 2, steel[0])
    px(img, 20, 2, steel[0])
    px(img, 21, 3, steel[0])
    px(img, 22, 3, steel[0])
    px(img, 23, 4, steel[0])
    px(img, 9, 3, steel[0])
    # Subtle fold shadow line where main blade passes in front of bent-back tip
    px(img, 15, 5, steel[0])
    px(img, 16, 6, steel[0])
    px(img, 15, 6, steel[1])

    # 4. Low walnut cradle: front foot (x: 5..25, y: 23..29)
    # Top plane of front foot (y: 23..25) with notch for saw heel & handle
    hline(img, 6, 10, 23, wood[0])
    hline(img, 18, 24, 23, wood[0])
    hline(img, 6, 10, 24, wood[5])
    hline(img, 11, 17, 24, wood[0])  # front cradle lip holding blade
    hline(img, 18, 24, 24, wood[4])
    px(img, 7, 24, wood[6])
    px(img, 8, 24, wood[6])
    px(img, 5, 24, wood[0])
    px(img, 25, 24, wood[0])

    hline(img, 6, 15, 25, wood[5])
    hline(img, 16, 24, 25, wood[4])
    px(img, 5, 25, wood[0])
    px(img, 25, 25, wood[0])

    # Front vertical face of front foot (y: 26..28) with center arch cutout
    hline(img, 6, 15, 26, wood[3])
    hline(img, 16, 24, 26, wood[2])
    px(img, 5, 26, wood[0])
    px(img, 25, 26, wood[0])

    hline(img, 6, 14, 27, wood[2])
    hline(img, 15, 24, 27, wood[1])
    hline(img, 12, 18, 27, wood[0])
    px(img, 5, 27, wood[0])
    px(img, 25, 27, wood[0])

    # Two sturdy walnut foot pads on left (x: 5..11) and right (x: 19..25)
    hline(img, 6, 10, 28, wood[1])
    px(img, 5, 28, wood[0])
    px(img, 11, 28, wood[0])
    hline(img, 6, 10, 29, wood[0])

    hline(img, 20, 24, 28, wood[1])
    px(img, 19, 28, wood[0])
    px(img, 25, 28, wood[0])
    hline(img, 20, 24, 29, wood[0])

    # 5. Amber loop handle resting against the front foot (x: 3..15, y: 19..29)
    # Upper handle clamp collar gripping the broad saw heel (x: 8..15, y: 19..23)
    hline(img, 9, 13, 19, amber[0])
    hline(img, 8, 14, 20, amber[4])
    px(img, 8, 20, amber[0])
    px(img, 14, 20, amber[0])
    px(img, 10, 20, amber[5])
    px(img, 11, 20, amber[5])

    hline(img, 7, 15, 21, amber[3])
    px(img, 7, 21, amber[0])
    px(img, 15, 21, amber[0])
    px(img, 9, 21, amber[4])

    hline(img, 5, 15, 22, amber[3])
    px(img, 5, 22, amber[0])
    px(img, 15, 22, amber[0])
    hline(img, 6, 9, 22, amber[5])  # 3/4 top plane highlight on amber D-loop

    # D-shaped amber loop body (x: 3..13, y: 23..29)
    loop_rows = {
        23: (4, 14),
        24: (3, 13),
        25: (3, 13),
        26: (3, 13),
        27: (4, 12),
        28: (5, 11),
        29: (6, 10),
    }
    hole_coords = {
        (7, 24), (8, 24), (9, 24),
        (6, 25), (7, 25), (8, 25), (9, 25),
        (7, 26), (8, 26), (9, 26),
    }
    for y, (lx0, lx1) in loop_rows.items():
        for x in range(lx0, lx1 + 1):
            if (x, y) in hole_coords:
                # Walnut front foot visible through open loop hole
                if y == 24:
                    px(img, x, y, wood[4])
                elif y == 25:
                    px(img, x, y, wood[3])
                else:
                    px(img, x, y, wood[2])
                continue

            # Check adjacent to hole or outer boundary for amber outline
            is_outer = (
                x in (lx0, lx1)
                or y == 29
                or (y == 28 and x in (5, 11))
                or (y == 23 and x == 4)
            )
            adj_hole = any((x + dx, y + dy) in hole_coords for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_outer:
                px(img, x, y, amber[0])
            elif adj_hole and (x >= 9 or y >= 26):
                px(img, x, y, amber[1])
            elif y == 23 and x <= 9:
                px(img, x, y, amber[5])
            elif x <= 6 and y <= 26:
                px(img, x, y, amber[4])
            elif y <= 25:
                px(img, x, y, amber[3])
            else:
                px(img, x, y, amber[2] if x <= 8 else amber[1])

    # Two brass rivets securing blade heel into amber handle
    px(img, 11, 21, brass[5])
    px(img, 12, 21, brass[2])
    px(img, 13, 22, brass[4])
    px(img, 13, 23, brass[1])

    return img


def draw_prize_wheel():
    """
    fa-pub-prize-wheel (32x48):
    A painted wooden wheel stands on two splayed oak feet, with alternating red and cream wedges,
    a brass hub, and a tankard-shaped pointer touching its upper rim.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    oak = PAL["cedar"]
    red = PAL["red"]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    white = PAL["white"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow under splayed oak feet & wheel center
    hline(img, 2, 9, 46, ink[0])
    hline(img, 22, 29, 46, ink[0])
    hline(img, 3, 28, 45, pave[0])
    hline(img, 1, 10, 45, pave[0])
    hline(img, 21, 30, 45, pave[0])
    hline(img, 3, 9, 47, pave[0])
    hline(img, 22, 28, 47, pave[0])
    hline(img, 10, 21, 42, pave[0])
    hline(img, 11, 20, 41, ink[0])

    # 2. Oak stand frame: upper header beam, side uprights, cross-stretcher, and two splayed oak feet
    # Top oak header beam (3/4 top-down: top plane y=1..3, front face y=4..6)
    hline(img, 7, 24, 1, oak[0])
    for y in (2, 3):
        px(img, 6, y, oak[0])
        hline(img, 7, 15, y, oak[6] if y == 2 else oak[5])
        hline(img, 16, 24, y, oak[5] if y == 2 else oak[4])
        px(img, 25, y, oak[0])
    hline(img, 7, 24, 4, oak[3])
    px(img, 6, 4, oak[0])
    px(img, 25, 4, oak[0])
    hline(img, 7, 15, 5, oak[3])
    hline(img, 16, 24, 5, oak[2])
    px(img, 6, 5, oak[0])
    px(img, 25, 5, oak[0])
    hline(img, 6, 25, 6, oak[0])

    # Left & right vertical oak uprights behind the wheel (y: 6..38)
    for y in range(6, 38):
        # Left post (x: 5..8)
        px(img, 5, y, oak[0])
        px(img, 6, y, oak[4])
        px(img, 7, y, oak[3])
        px(img, 8, y, oak[0])
        # Right post (x: 23..26)
        px(img, 23, y, oak[0])
        px(img, 24, y, oak[3])
        px(img, 25, y, oak[2])
        px(img, 26, y, oak[0])

    # Lower oak cross-stretcher beam joining the two splayed feet (y: 37..41, x: 7..24)
    hline(img, 8, 23, 37, oak[0])
    hline(img, 8, 23, 38, oak[4])
    hline(img, 12, 19, 38, oak[2])  # shadow cast by wheel bottom
    hline(img, 8, 23, 39, oak[3])
    hline(img, 12, 19, 39, oak[1])
    hline(img, 8, 23, 40, oak[2])
    hline(img, 8, 23, 41, oak[0])

    # Two splayed oak feet (3/4 top-down: broad top runner planes y=36..42, thick front toe faces y=43..45)
    for y in range(36, 43):
        t = (y - 36) / 6.0
        # Left splayed foot splays outward from x=4..9 to x=2..8
        lx0 = int(round(4 - 2 * t))
        lx1 = int(round(9 - 1 * t))
        px(img, lx0, y, oak[0])
        for x in range(lx0 + 1, lx1):
            if x <= lx0 + 2:
                px(img, x, y, oak[5] if y < 40 else oak[6])
            else:
                px(img, x, y, oak[4])
        px(img, lx1, y, oak[0])

        # Right splayed foot splays outward from x=22..27 to x=23..29
        rx0 = int(round(22 + 1 * t))
        rx1 = int(round(27 + 2 * t))
        px(img, rx0, y, oak[0])
        for x in range(rx0 + 1, rx1):
            if x <= rx0 + 2:
                px(img, x, y, oak[4])
            else:
                px(img, x, y, oak[3])
        px(img, rx1, y, oak[0])

    # Front vertical end-grain toe faces of the two splayed oak feet (y: 43..45)
    hline(img, 2, 8, 42, oak[0])
    hline(img, 23, 29, 42, oak[0])
    for y in (43, 44):
        # Left foot front face
        px(img, 2, y, oak[0])
        hline(img, 3, 5, y, oak[3])
        hline(img, 6, 7, y, oak[2])
        px(img, 8, y, oak[0])
        # Right foot front face
        px(img, 23, y, oak[0])
        hline(img, 24, 26, y, oak[2])
        hline(img, 27, 28, y, oak[1])
        px(img, 29, y, oak[0])
    hline(img, 2, 8, 45, oak[0])
    hline(img, 23, 29, 45, oak[0])

    # 3. Painted Wooden Wheel (3/4 top-down drum depth + front rim + alternating red & cream wedges)
    cx, cy = 15.5, 25.5
    rx_out, ry_out = 12.6, 11.8
    barrel_depth = 3.2  # visible 3D wooden top plane above front wheel rim

    # Draw 3D top wooden barrel depth (shifted upward by 1..barrel_depth)
    for y in range(9, 39):
        for x in range(2, 30):
            dx = (x - cx) / rx_out
            dy_front = (y - cy) / ry_out
            d_front = math.hypot(dx, dy_front)
            if d_front <= 1.0:
                continue
            # Check if inside extruded upper drum cylinder
            in_drum = False
            min_d = 9.0
            for s in (1.0, 1.8, 2.5, barrel_depth):
                dy_b = (y - (cy - s)) / ry_out
                d_b = math.hypot(dx, dy_b)
                if d_b <= 1.0:
                    in_drum = True
                    if d_b < min_d:
                        min_d = d_b
            if in_drum:
                if min_d > 0.91:
                    px(img, x, y, oak[0])
                else:
                    # Top plane of wooden wheel barrel lit from top-left
                    if x < 11:
                        px(img, x, y, oak[6])
                    elif x < 17:
                        px(img, x, y, oak[5])
                    elif x < 22:
                        px(img, x, y, oak[4])
                    else:
                        px(img, x, y, oak[2])

    # Draw front wheel rim & 8 alternating Red and Cream wedges
    rx_in, ry_in = 10.1, 9.4
    for y in range(13, 39):
        for x in range(2, 30):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            d_o = math.hypot(dx_o, dy_o)
            if d_o > 1.0:
                continue

            dx_i = (x - cx) / rx_in
            dy_i = (y - cy) / ry_in
            d_i = math.hypot(dx_i, dy_i)

            if d_i > 1.0:
                # Front wooden wheel rim bezel
                if d_o > 0.91 or d_i < 1.09:
                    px(img, x, y, oak[0])
                else:
                    light = -0.65 * dx_o - 0.75 * dy_o
                    if light > 0.35:
                        c = oak[5]
                    elif light > -0.1:
                        c = oak[4]
                    elif light > -0.5:
                        c = oak[3]
                    else:
                        c = oak[1]
                    px(img, x, y, c)
            else:
                # Inside painted wedge area: 8 strictly alternating red & cream wedges
                ang = math.atan2(dy_i, dx_i)
                shifted = (ang + math.pi / 2.0 + math.pi / 8.0) % (2.0 * math.pi)
                sector_f = shifted / (math.pi / 4.0)
                wedge_idx = int(math.floor(sector_f)) % 8
                frac = sector_f - math.floor(sector_f)
                # Distance in pixels to nearest radial divider line
                r_px = d_i * 9.7
                arc_dist = min(frac, 1.0 - frac) * (math.pi / 4.0) * r_px

                is_red = (wedge_idx % 2 == 0)
                light = -0.6 * dx_i - 0.8 * dy_i
                recessed_top = (d_i > 0.87 and dy_i < -0.15)
                wood_grain = ((y % 4 == 0) and ((x + y) % 3 != 0))

                if is_red:
                    if arc_dist < 0.52 and r_px > 3.2:
                        c = red[1]
                    elif recessed_top:
                        c = red[2]
                    elif light > 0.35:
                        c = red[4] if wood_grain else red[5]
                    elif light > -0.15:
                        c = red[3] if wood_grain else red[4]
                    elif light > -0.55:
                        c = red[2] if wood_grain else red[3]
                    else:
                        c = red[1]
                else:
                    if arc_dist < 0.52 and r_px > 3.2:
                        c = cream[2]
                    elif recessed_top:
                        c = cream[3]
                    elif light > 0.35:
                        c = cream[5] if wood_grain else cream[6]
                    elif light > -0.15:
                        c = cream[4] if wood_grain else cream[5]
                    elif light > -0.55:
                        c = cream[3] if wood_grain else cream[4]
                    else:
                        c = cream[2]
                px(img, x, y, c)

    # 8 Brass rim pegs placed at the wedge boundaries on the front wooden bezel
    for k in range(8):
        a = -math.pi / 2.0 - math.pi / 8.0 + k * (math.pi / 4.0)
        px_x = int(round(cx + math.cos(a) * 11.2))
        px_y = int(round(cy + math.sin(a) * 10.5))
        px(img, px_x, px_y, brass[5] if px_y < cy else brass[4])
        if px_y + 1 < 38:
            px(img, px_x, px_y + 1, brass[1])

    # 4. Protruding 3/4 Brass Hub in center of wheel
    for y in range(21, 30):
        for x in range(11, 21):
            d_base = math.hypot(x - cx, (y - (cy - 0.3)) * 1.05)
            d_cap = math.hypot(x - cx, (y - (cy + 0.4)) * 1.05)
            if d_cap <= 2.3:
                if d_cap > 1.75:
                    px(img, x, y, brass[1])
                elif x <= 15 and y <= 25:
                    px(img, x, y, brass[5])
                elif x <= 16 and y <= 26:
                    px(img, x, y, brass[4])
                else:
                    px(img, x, y, brass[3])
            elif d_base <= 3.5:
                if d_base > 2.75:
                    px(img, x, y, brass[0])
                elif y <= 24 and x <= 16:
                    px(img, x, y, brass[5])
                elif x <= 16:
                    px(img, x, y, brass[3])
                else:
                    px(img, x, y, brass[1])

    # 5. Tankard-shaped pointer mounted at top, touching the wheel's upper rim (y: 4..14)
    # Frothy white foam head at top of tankard (x: 13..18, y: 4..5)
    hline(img, 14, 17, 3, white[0])
    px(img, 13, 4, white[0])
    px(img, 14, 4, white[6])
    px(img, 15, 4, white[6])
    px(img, 16, 4, white[5])
    px(img, 17, 4, white[3])
    px(img, 18, 4, white[0])

    px(img, 12, 5, white[0])
    px(img, 13, 5, white[6])  # foam drip on left lip
    px(img, 14, 5, white[5])
    px(img, 15, 5, white[5])
    px(img, 16, 5, white[4])
    px(img, 17, 5, white[2])
    px(img, 18, 5, white[0])

    # Cylindrical pewter & brass-banded tankard body (x: 13..18, y: 6..10)
    for y in range(6, 11):
        px(img, 13, y, steel[0])
        if y == 8:
            # Decorative brass hoop around tankard belly
            px(img, 14, y, brass[5])
            px(img, 15, y, brass[4])
            px(img, 16, y, brass[3])
            px(img, 17, y, brass[1])
        else:
            px(img, 14, y, steel[6])
            px(img, 15, y, steel[5])
            px(img, 16, y, steel[3])
            px(img, 17, y, steel[2])
        px(img, 18, y, steel[0])

    # Tankard C-handle on right side (x: 19..21, y: 6..10) with open grip hole at (19, 7..9)
    px(img, 19, 6, steel[4])
    px(img, 20, 6, steel[0])
    px(img, 20, 7, steel[5])
    px(img, 21, 7, steel[0])
    px(img, 20, 8, steel[4])
    px(img, 21, 8, steel[0])
    px(img, 20, 9, steel[3])
    px(img, 21, 9, steel[0])
    px(img, 19, 10, steel[2])
    px(img, 20, 10, steel[0])

    # Tapered brass pointer tip at tankard bottom touching the wheel's upper rim (y: 11..14)
    px(img, 13, 11, brass[0])
    px(img, 14, 11, brass[5])
    px(img, 15, 11, brass[4])
    px(img, 16, 11, brass[3])
    px(img, 17, 11, brass[1])
    px(img, 18, 11, brass[0])

    px(img, 14, 12, brass[0])
    px(img, 15, 12, brass[5])
    px(img, 16, 12, brass[3])
    px(img, 17, 12, brass[0])

    px(img, 14, 13, brass[0])
    px(img, 15, 13, brass[4])
    px(img, 16, 13, brass[2])
    px(img, 17, 13, brass[0])

    # Pointer tip touching upper rim edge at y=14
    px(img, 15, 14, brass[0])
    px(img, 16, 14, brass[0])

    return img


def draw_toast_slice(img, x0, x1, y_top, y_bot, is_nearest=False):
    """
    Helper to draw one thick upright twin-humped slice of brown toast in 3/4 top-down view:
    - 2-px thick brown roasted crust top plane
    - golden toasted crumb face
    """
    crust = PAL["floorwood"]
    gold = PAL["yellow"]
    toasted = PAL["orange"]
    cream = PAL["cream"]

    mid_l = (x0 + x1) // 2
    mid_r = mid_l + 1

    # Row y_top: dark crust back outline across twin bread humps (1-2px valley notch in middle)
    hline(img, x0 + 1, mid_l - 1, y_top, crust[0])
    hline(img, mid_r + 1, x1 - 1, y_top, crust[0])

    # Row y_top + 1: broad 3/4 top plane of thick brown crust
    y1 = y_top + 1
    px(img, x0, y1, crust[0])
    hline(img, x0 + 1, mid_l - 1, y1, crust[5] if is_nearest else crust[4])
    px(img, mid_l, y1, crust[0])
    px(img, mid_r, y1, crust[0])
    hline(img, mid_r + 1, x1 - 1, y1, crust[4] if is_nearest else crust[3])
    px(img, x1, y1, crust[0])
    # Top-left bright crust highlight
    px(img, x0 + 2, y1, crust[5])
    px(img, x0 + 3, y1, crust[5])

    # Row y_top + 2: front lip of thick top crust + upper golden crumb lobes
    y2 = y_top + 2
    px(img, x0, y2, crust[0])
    px(img, x0 + 1, y2, crust[3])
    hline(img, x0 + 2, mid_l - 1, y2, crust[3] if not is_nearest else gold[5])
    px(img, mid_l, y2, crust[2])
    px(img, mid_r, y2, crust[2])
    hline(img, mid_r + 1, x1 - 2, y2, crust[2] if not is_nearest else gold[4])
    px(img, x1 - 1, y2, crust[1])
    px(img, x1, y2, crust[0])

    if not is_nearest:
        # Visible toasted golden-brown crumb strip peeking above the next loop/slice
        y3 = y_top + 3
        if y3 <= y_bot:
            px(img, x0, y3, crust[0])
            px(img, x0 + 1, y3, crust[2])
            hline(img, x0 + 2, mid_l, y3, toasted[4] if y_top >= 2 else toasted[3])
            hline(img, mid_r, x1 - 2, y3, gold[3] if y_top >= 2 else toasted[2])
            px(img, x1 - 1, y3, crust[1])
            px(img, x1, y3, crust[0])
        return

    # Nearest golden slice: full golden toasted crumb face rising above the dark front rail
    for y in range(y_top + 3, y_bot + 1):
        # Classic bread-slice 1px waist indent below the crust muffin-top shoulders
        px(img, x0 + 1, y, crust[0])
        px(img, x0 + 2, y, crust[3] if y == y_top + 3 else crust[2])
        for x in range(x0 + 3, x1 - 1):
            # Golden buttered rim + warm fireside-toasted amber center
            dist_center = abs(x - (x0 + x1) / 2.0)
            if x <= x0 + 4 and y <= y_top + 4:
                c = gold[5]
            elif dist_center < 2.3 and y >= y_top + 3:
                c = toasted[3] if (x + y) % 2 == 0 else toasted[4]
            elif dist_center < 3.8:
                c = gold[4] if (x * 3 + y) % 4 != 0 else toasted[4]
            elif x < (x0 + x1) / 2.0:
                c = gold[4]
            else:
                c = gold[3]
            px(img, x, y, c)
        # Subtle crumb pore highlights
        if y == y_top + 3:
            px(img, x0 + 5, y, cream[5])
        px(img, x1 - 2, y, crust[1])
        px(img, x1 - 1, y, crust[0])
    # Outer overhang corners of top crust shoulders
    px(img, x0, y_top + 3, crust[0])
    px(img, x1, y_top + 3, crust[0])


def draw_iron_loop_shoulders(img, y_arch, x_left, x_right, rail_y):
    """
    Draws one squat wrought-iron divider loop arching out on both left and right sides
    of the toast slots with a hollow interior gap so each loop reads unmistakably at 1x.
    """
    iron = PAL["kuro"]

    # Left squat loop arch (x_left .. x_left + 4, y_arch .. rail_y)
    hline(img, x_left + 1, x_left + 4, y_arch, iron[0])
    hline(img, x_left + 1, x_left + 4, y_arch + 1, iron[5])
    px(img, x_left + 1, y_arch + 1, iron[6])
    px(img, x_left, y_arch + 1, iron[0])
    for y in range(y_arch + 2, rail_y + 1):
        px(img, x_left, y, iron[0])
        px(img, x_left + 1, y, iron[4] if y < rail_y else iron[2])
        px(img, x_left + 2, y, iron[0])

    # Right squat loop arch (x_right - 4 .. x_right, y_arch .. rail_y)
    hline(img, x_right - 4, x_right - 1, y_arch, iron[0])
    hline(img, x_right - 4, x_right - 1, y_arch + 1, iron[4])
    px(img, x_right, y_arch + 1, iron[0])
    for y in range(y_arch + 2, rail_y + 1):
        px(img, x_right - 2, y, iron[0])
        px(img, x_right - 1, y, iron[3] if y < rail_y else iron[1])
        px(img, x_right, y, iron[0])


def draw_toast_rack():
    """
    fa-fireside-toast-rack (32x16):
    Three thick slices of brown toast stand upright between squat iron loops on a footed rack,
    with the nearest golden slice rising above the dark front rail.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    iron = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on hearth/table under the footed rack (y: 13..15)
    hline(img, 3, 28, 15, asphalt[1])
    hline(img, 5, 26, 15, ink[0])
    hline(img, 2, 29, 14, asphalt[1])
    hline(img, 4, 27, 14, ink[0])
    hline(img, 3, 7, 12, asphalt[1])
    hline(img, 24, 28, 12, asphalt[1])

    # 2. Rear & side base rails + rear iron feet (3/4 top-down)
    # Rear splayed feet peeking out at (x: 3..4, y: 10..11) and (x: 27..28, y: 10..11)
    rect(img, 3, 10, 4, 11, iron[0])
    px(img, 4, 10, iron[3])
    rect(img, 27, 10, 28, 11, iron[0])
    px(img, 27, 10, iron[2])

    # Stepped side rails running back-to-front along left (x: 4..6) and right (x: 25..27)
    hline(img, 5, 26, 8, iron[1])
    for y in range(8, 13):
        px(img, 4, y, iron[0])
        px(img, 5, y, iron[3])
        px(img, 6, y, iron[1])
        px(img, 25, y, iron[1])
        px(img, 26, y, iron[2])
        px(img, 27, y, iron[0])

    # 3. Back squat iron loop (#1) behind Slice 1
    draw_iron_loop_shoulders(img, y_arch=2, x_left=5, x_right=26, rail_y=8)
    hline(img, 8, 23, 2, iron[0])
    hline(img, 9, 22, 3, iron[3])

    # 4. Slice 1 (Back thick slice of brown toast, y: 0..3)
    draw_toast_slice(img, x0=9, x1=22, y_top=0, y_bot=3, is_nearest=False)

    # 5. Squat iron divider loop (#2) between Slice 1 and Slice 2
    draw_iron_loop_shoulders(img, y_arch=4, x_left=4, x_right=27, rail_y=10)
    # Center iron wire glimpse in the bread valley between Slice 1 and Slice 2
    px(img, 15, 3, iron[0])
    px(img, 16, 3, iron[0])
    px(img, 15, 4, iron[5])
    px(img, 16, 4, iron[4])

    # 6. Slice 2 (Middle thick slice of brown toast, y: 3..6)
    draw_toast_slice(img, x0=9, x1=22, y_top=3, y_bot=6, is_nearest=False)

    # 7. Squat iron divider loop (#3) between Slice 2 and Nearest Slice 3
    draw_iron_loop_shoulders(img, y_arch=6, x_left=3, x_right=28, rail_y=11)
    px(img, 15, 6, iron[0])
    px(img, 16, 6, iron[0])
    px(img, 15, 7, iron[5])
    px(img, 16, 7, iron[4])

    # 8. Slice 3 (Nearest golden slice rising prominently above the dark front rail, y: 6..11)
    draw_toast_slice(img, x0=8, x1=23, y_top=6, y_bot=11, is_nearest=True)

    # 9. Front squat iron loop (#4) + sturdy dark front rail + front feet
    # Squat front iron loop shoulders flanking the lower corners of the nearest golden slice
    draw_iron_loop_shoulders(img, y_arch=8, x_left=2, x_right=29, rail_y=12)
    # Curved iron loop arms sweeping down to meet the dark front rail
    px(img, 7, 9, iron[5])
    px(img, 7, 10, iron[0])
    px(img, 8, 10, iron[4])
    px(img, 8, 11, iron[0])
    px(img, 9, 11, iron[4])

    px(img, 24, 9, iron[4])
    px(img, 24, 10, iron[0])
    px(img, 23, 10, iron[3])
    px(img, 23, 11, iron[0])
    px(img, 22, 11, iron[3])

    # Dark front rail running horizontally across the front (x: 2..29, y: 12..13)
    px(img, 2, 12, iron[0])
    hline(img, 3, 10, 12, iron[3])
    hline(img, 11, 20, 12, iron[2])  # dark front rail below golden toast face
    hline(img, 21, 28, 12, iron[2])
    px(img, 5, 12, iron[4])
    px(img, 6, 12, iron[4])
    px(img, 29, 12, iron[0])

    hline(img, 2, 29, 13, iron[0])
    hline(img, 4, 9, 13, iron[1])

    # Four front/inner squat iron feet on the footed rack (y: 13..14)
    # Front-left splayed foot
    px(img, 2, 13, iron[0])
    px(img, 3, 13, iron[4])
    px(img, 4, 13, iron[2])
    px(img, 5, 13, iron[0])
    hline(img, 2, 5, 14, iron[0])
    px(img, 3, 14, iron[2])

    # Front-right splayed foot
    px(img, 26, 13, iron[0])
    px(img, 27, 13, iron[3])
    px(img, 28, 13, iron[1])
    px(img, 29, 13, iron[0])
    hline(img, 26, 29, 14, iron[0])
    px(img, 27, 14, iron[1])

    # Two inner ball support feet under the front rail
    px(img, 10, 14, iron[1])
    px(img, 11, 14, iron[0])
    px(img, 20, 14, iron[1])
    px(img, 21, 14, iron[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-singing-saw", (32, 32), draw_singing_saw()),
        ("fa-pub-prize-wheel", (32, 48), draw_prize_wheel()),
        ("fa-fireside-toast-rack", (32, 16), draw_toast_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()