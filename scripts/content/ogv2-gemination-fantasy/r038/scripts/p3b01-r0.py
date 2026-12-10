import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_DICT = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_DICT.items()}
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, col)


def draw_stone_club(img, cx, top_y, st, cw):
    """Draws a bottle-shaped stone exercise club centered around [cx-3..cx+3] (width 7/8)."""
    # Pommel knob (top_y .. top_y+3) - 4px wide (cx-1 .. cx+2)
    hline(img, cx - 1, cx + 2, top_y, st[0])
    put(img, cx - 2, top_y + 1, st[0])
    put(img, cx - 1, top_y + 1, st[6])
    put(img, cx, top_y + 1, st[5])
    put(img, cx + 1, top_y + 1, st[4])
    put(img, cx + 2, top_y + 1, st[2])
    put(img, cx + 3, top_y + 1, st[0])

    put(img, cx - 2, top_y + 2, st[0])
    put(img, cx - 1, top_y + 2, st[5])
    put(img, cx, top_y + 2, st[4])
    put(img, cx + 1, top_y + 2, st[3])
    put(img, cx + 2, top_y + 2, st[1])
    put(img, cx + 3, top_y + 2, st[0])

    # Neck handle (top_y+3 .. top_y+6) - 4px wide (cx-1 .. cx+2)
    for dy, (c0, c1) in enumerate([(st[5], st[3]), (st[6], st[4]), (st[5], st[3]), (st[4], st[2])]):
        y = top_y + 3 + dy
        put(img, cx - 1, y, st[0])
        put(img, cx, y, c0)
        put(img, cx + 1, y, c1)
        put(img, cx + 2, y, st[0])

    # Brass/copper grip collar ring just above shoulder (top_y+7)
    cp = PAL["orange"]
    put(img, cx - 2, top_y + 7, cp[0])
    put(img, cx - 1, top_y + 7, cp[4])
    put(img, cx, top_y + 7, cp[3])
    put(img, cx + 1, top_y + 7, cp[2])
    put(img, cx + 2, top_y + 7, cp[1])
    put(img, cx + 3, top_y + 7, cp[0])

    # Bottle shoulder flare (top_y+8 .. top_y+10) -> widens to cx-3..cx+4 (8px wide)
    # y = top_y+8 (6px: cx-2..cx+3)
    y = top_y + 8
    row6 = [st[0], st[5], st[6], st[4], st[2], st[0]]
    for i, col in enumerate(row6):
        put(img, cx - 2 + i, y, col)

    # y = top_y+9 (8px: cx-3..cx+4) - upper 3/4 top-shoulder plane catching top-left light
    y = top_y + 9
    row8_top = [st[0], st[5], st[6], st[6], st[5], st[4], st[2], st[0]]
    for i, col in enumerate(row8_top):
        put(img, cx - 3 + i, y, col)

    # Heavy belly cylinder (top_y+10 .. top_y+21)
    for dy in range(12):
        y = top_y + 10 + dy
        if dy < 3:
            body = [st[0], st[5], st[6], st[5], st[4], st[3], st[1], st[0]]
        elif dy < 9:
            body = [st[0], st[4], st[5], st[4], st[3], st[2], st[1], st[0]]
        else:
            body = [st[0], st[3], st[4], st[3], st[2], st[1], st[1], st[0]]
        # Subtle carved dwarven groove & stone speckle
        if dy == 4:
            body = [st[0], st[2], st[3], st[2], st[1], st[1], st[0], st[0]]
        elif dy == 5:
            body = [st[0], st[5], st[6], st[5], st[4], st[3], st[2], st[0]]
        for i, col in enumerate(body):
            put(img, cx - 3 + i, y, col)

    # Tapered bottom base resting in tray (top_y+22 .. top_y+23)
    y = top_y + 22
    bot6 = [st[0], st[2], st[3], st[2], st[1], st[0]]
    for i, col in enumerate(bot6):
        put(img, cx - 2 + i, y, col)
    hline(img, cx - 1, cx + 2, top_y + 23, st[0])


def build_iron_club_rack():
    """fa-dwarven-iron-club-rack: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ir = PAL["steel"]
    st = PAL["stone"]
    sh = PAL["asphalt"]

    # Soft opaque contact shadow on floor (y=28..30)
    hline(img, 3, 28, 29, sh[1])
    hline(img, 2, 29, 28, sh[0])
    hline(img, 5, 26, 30, sh[1])

    # Back iron retaining rail (3/4 top-down depth behind clubs, y=13..16)
    hline(img, 3, 28, 13, ir[0])
    hline(img, 3, 28, 14, ir[4])  # top-lit edge of back rail
    hline(img, 3, 28, 15, ir[2])  # face of back rail
    hline(img, 3, 28, 16, ir[0])

    # Bottom iron trough / tray back & recessed floor (y=22..26)
    rect(img, 3, 22, 28, 26, ir[1])
    hline(img, 3, 28, 22, ir[3])  # inner back lip of base tray

    # Side iron A-frame posts back edge (left x=2..4, right x=27..29)
    rect(img, 2, 13, 4, 28, ir[0])
    rect(img, 27, 13, 29, 28, ir[0])

    # Three heavy bottle-shaped stone exercise clubs standing side-by-side
    # Centers shifted slightly so 8px wide clubs sit cleanly at x=4..11, 12..19, 20..27
    for cx in (7, 15, 23):
        draw_stone_club(img, cx, 3, st, ir)

    # Front iron retaining rail passing IN FRONT of the clubs' upper bellies (y=16..19)
    # Shows 3/4 top plane (y=17) + front face (y=18) + rivets
    hline(img, 2, 29, 16, ir[0])
    hline(img, 2, 29, 17, ir[5])  # bright top plane of front iron bar
    hline(img, 2, 29, 18, ir[3])  # front vertical face of bar
    hline(img, 2, 29, 19, ir[0])
    # Divider loops / collars wrapping between clubs on the rail (x=11, 19)
    for dx in (11, 19):
        put(img, dx, 15, ir[0])
        put(img, dx, 16, ir[4])
        put(img, dx, 17, ir[6])
        put(img, dx, 18, ir[2])
        put(img, dx + 1, 16, ir[3])
        put(img, dx + 1, 17, ir[4])
        put(img, dx + 1, 18, ir[1])

    # Left & Right iron rack side standards in 3/4 view (y=13..29)
    # Left upright post (x=2..4): top face + front face
    put(img, 2, 13, ir[0])
    put(img, 3, 13, ir[0])
    put(img, 4, 13, ir[0])
    put(img, 3, 14, ir[6])  # post top plane highlight
    put(img, 4, 14, ir[4])
    for y in range(15, 29):
        put(img, 2, y, ir[0])
        put(img, 3, y, ir[4] if y < 22 else ir[3])
        put(img, 4, y, ir[2] if y < 22 else ir[1])
        put(img, 5, y, ir[0])
    # Flared iron foot left (x=1..5, y=27..29)
    rect(img, 1, 27, 5, 29, ir[0])
    hline(img, 2, 4, 27, ir[4])
    hline(img, 2, 4, 28, ir[2])

    # Right upright post (x=26..29): shaded slightly darker on right
    put(img, 27, 13, ir[0])
    put(img, 28, 13, ir[0])
    put(img, 29, 13, ir[0])
    put(img, 27, 14, ir[5])
    put(img, 28, 14, ir[3])
    for y in range(15, 29):
        put(img, 26, y, ir[0])
        put(img, 27, y, ir[3] if y < 22 else ir[2])
        put(img, 28, y, ir[1])
        put(img, 29, y, ir[0])
    # Flared iron foot right (x=26..30, y=27..29)
    rect(img, 26, 27, 30, 29, ir[0])
    hline(img, 27, 29, 27, ir[3])
    hline(img, 27, 29, 28, ir[1])

    # Front lower iron tray lip holding the heavy club bottoms (y=24..28, x=4..27)
    hline(img, 5, 26, 24, ir[0])
    hline(img, 5, 26, 25, ir[5])  # top thickness of front tray rim
    hline(img, 5, 26, 26, ir[3])  # front face of tray rim
    hline(img, 5, 26, 27, ir[1])  # shaded lower bevel
    hline(img, 5, 26, 28, ir[0])

    # Forged iron rivets along front rail and lower tray
    for rx in (3, 8, 15, 23, 28):
        if 5 < rx < 26:
            put(img, rx, 26, ir[5])
            put(img, rx + 1, 26, ir[1])
        else:
            put(img, rx, 17, ir[6])
            put(img, rx, 25, ir[5])

    return img


def build_slate_domino_table():
    """fa-dwarven-slate-domino-table: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    sl = PAL["kawara"]    # rich dark blue-grey slate ramp (8 shades)
    cp = PAL["rooftile"]  # warm hammered copper/bronze ramp
    cp2 = PAL["orange"]   # bright copper highlights
    iv = PAL["cream"]     # chunky ivory dominoes
    sh = PAL["asphalt"]   # contact shadow

    # Soft contact shadow beneath square copper foot (y=26..30)
    rect(img, 7, 28, 24, 29, sh[1])
    hline(img, 9, 22, 30, sh[2])
    hline(img, 6, 25, 27, sh[0])

    # Square copper foot & central pedestal (y=19..29)
    # Pedestal column (x=11..20, y=19..24)
    rect(img, 11, 19, 20, 24, cp[0])
    for y in range(20, 25):
        put(img, 12, y, cp[4])
        put(img, 13, y, cp2[3])
        put(img, 14, y, cp[4])
        put(img, 15, y, cp[3])
        put(img, 16, y, cp[3])
        put(img, 17, y, cp[2])
        put(img, 18, y, cp[1])
        put(img, 19, y, cp[1])
    # Under-table shadow cast onto top of copper column
    hline(img, 12, 19, 20, cp[1])
    hline(img, 12, 19, 21, cp[2])

    # Square copper foot base in 3/4 top-down (top shelf y=23..25, front vertical plinth y=26..28)
    # Foot spans x=8..23 (16px wide square perspective)
    rect(img, 8, 23, 23, 28, cp[0])
    # Visible 3/4 top ledge of the square copper foot around pedestal
    hline(img, 9, 22, 24, cp2[4])
    hline(img, 9, 11, 25, cp2[4])
    hline(img, 12, 19, 25, cp[4])  # pedestal junction crease
    hline(img, 20, 22, 25, cp[3])
    # Stepped front vertical face of square copper foot (y=26..27)
    for x in range(9, 23):
        if x < 14:
            put(img, x, 26, cp2[3])
            put(img, x, 27, cp[4])
        elif x < 19:
            put(img, x, 26, cp[4])
            put(img, x, 27, cp[2])
        else:
            put(img, x, 26, cp[2])
            put(img, x, 27, cp[1])
    # Corner copper rivets on foot
    put(img, 10, 26, cp2[5])
    put(img, 21, 26, cp2[4])

    # Thick Octagonal Slate Tabletop:
    # Top octagonal plane: y=3..15 (13px tall -> ~42% of total height, clear 3/4 view)
    # Width spans x=2..29 (28px wide)
    # Octagon scanline bounds (x_left, x_right) for y=3..15:
    oct_bounds = {
        3: (9, 22),
        4: (7, 24),
        5: (5, 26),
        6: (3, 28),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
        13: (5, 26),
        14: (7, 24),
        15: (9, 22),
    }

    # Draw thick vertical front slab faces first (slab thickness = 5px: y_top + 1 .. y_top + 5)
    # Three visible front facets of the octagon:
    #   Left-front diagonal facet: x=2..8
    #   Center-front flat facet:   x=9..22
    #   Right-front diagonal facet: x=23..29
    slab_h = 5
    for y_top in range(9, 16):
        xl, xr = oct_bounds[y_top]
        for x in range(xl, xr + 1):
            for dy in range(1, slab_h + 1):
                yy = y_top + dy
                if x in (2, 29) or dy == slab_h:
                    put(img, x, yy, sl[0])
                else:
                    if x < 9:
                        # Left-front bevel catches top-left light
                        col = sl[4] if dy <= 2 else sl[3]
                    elif x <= 22:
                        # Center-front vertical slate face
                        col = sl[3] if dy <= 2 else sl[2]
                    else:
                        # Right-front bevel in shadow
                        col = sl[2] if dy <= 2 else sl[1]
                    put(img, x, yy, col)

    # Vertical facet seam lines on the thick octagonal edge (at x=9 and x=22)
    for yy in range(16, 20):
        put(img, 9, yy, sl[4])
        put(img, 22, yy, sl[1])
    # Clean dark outline along bottom of octagonal slab
    for x in range(2, 30):
        max_y = -1
        for y_top in range(9, 16):
            xl, xr = oct_bounds[y_top]
            if xl <= x <= xr:
                max_y = max(max_y, y_top + slab_h)
        if max_y > 0:
            put(img, x, max_y, sl[0])

    # Draw the dark octagonal slate top plane (y=3..15)
    for y, (xl, xr) in oct_bounds.items():
        for x in range(xl, xr + 1):
            # Outline boundary checks
            is_top_edge = (y == 3) or (x < oct_bounds[y - 1][0]) or (x > oct_bounds[y - 1][1])
            is_bot_edge = (y == 15) or (x < oct_bounds[y + 1][0]) or (x > oct_bounds[y + 1][1])
            is_side_edge = (x == xl) or (x == xr)

            if y == 3 or (is_top_edge and x > 22) or (is_side_edge and y <= 7):
                put(img, x, y, sl[0])
            elif is_top_edge and x <= 22:
                put(img, x, y, sl[0])
            elif is_bot_edge:
                # Front upper bevel highlight separating dark top from front thickness
                if x < 9:
                    put(img, x, y, sl[6])
                elif x <= 22:
                    put(img, x, y, sl[5])
                else:
                    put(img, x, y, sl[3])
            else:
                # Dark slate interior surface with subtle top-left lighting & cleaved slate grain
                base = sl[3] if (x + y < 20) else sl[2]
                if (x + y) > 30:
                    base = sl[1]
                put(img, x, y, base)

    # Inner top-left rim highlight & engraved dwarven table border inset
    hline(img, 9, 21, 4, sl[5])
    put(img, 7, 5, sl[5])
    put(img, 8, 5, sl[5])
    put(img, 5, 6, sl[5])
    put(img, 6, 6, sl[5])
    vline(img, 3, 7, 11, sl[5])
    # Subtle chipped slate texture lines
    hline(img, 6, 9, 11, sl[4])
    hline(img, 20, 24, 7, sl[1])
    hline(img, 13, 17, 13, sl[1])

    # Short zigzag of 4 chunky ivory dominoes across the dark slate top!
    # Each domino is chunky (5x3 or 3x5 with 1px dark thickness/shadow underneath + cream top + dark pips)
    def domino_h(dx, dy, pip_l=True, pip_r=True):
        # 5px wide x 3px deep chunky tile + 1px front thickness at dy+2
        # Drop shadow on slate
        hline(img, dx, dx + 5, dy + 3, sl[0])
        put(img, dx + 5, dy + 1, sl[0])
        put(img, dx + 5, dy + 2, sl[0])
        # Front thickness of chunky ivory tile
        hline(img, dx, dx + 4, dy + 2, iv[2])
        put(img, dx + 4, dy + 2, iv[1])
        # Bright ivory top face (5x2: dy..dy+1)
        hline(img, dx, dx + 4, dy, iv[6])
        hline(img, dx, dx + 4, dy + 1, iv[5])
        # Center divider bar
        put(img, dx + 2, dy, iv[2])
        put(img, dx + 2, dy + 1, iv[1])
        # Pips
        if pip_l:
            put(img, dx + 1, dy, iv[0])
        if pip_r:
            put(img, dx + 3, dy + 1, iv[0])

    def domino_v(dx, dy):
        # 3px wide x 4px deep vertical tile connecting the zigzag
        hline(img, dx, dx + 3, dy + 4, sl[0])
        vline(img, dx + 3, dy + 1, dy + 3, sl[0])
        # Front thickness
        hline(img, dx, dx + 2, dy + 3, iv[2])
        # Bright ivory top (3x3: dy..dy+2)
        rect(img, dx, dy, dx + 2, dy + 2, iv[5])
        hline(img, dx, dx + 2, dy, iv[6])
        # Divider line
        hline(img, dx, dx + 2, dy + 1, iv[2])
        # Pips
        put(img, dx + 1, dy, iv[0])
        put(img, dx + 1, dy + 2, iv[0])

    # Zigzag chain across slate top:
    # Tile 1 (horizontal left-upper): x=6..10, y=7..9
    domino_h(6, 7, True, True)
    # Tile 2 (vertical step down): x=11..13, y=7..10
    domino_v(11, 7)
    # Tile 3 (horizontal middle-lower): x=14..18, y=9..11
    domino_h(14, 9, True, True)
    # Tile 4 (vertical step up): x=19..21, y=6..9
    domino_v(19, 6)
    # Tile 5 (horizontal right-upper): x=22..26, y=6..8
    domino_h(22, 6, True, False)

    return img


def build_keg_bass():
    """fa-dwarven-keg-bass: 48x32 px.
    A squat oak keg lies sideways on two iron runners with a cream drumhead
    stretched across the near end and a large padded beater tucked underneath.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ok = PAL["wood"]       # rich oak staves (7 shades)
    ir = PAL["steel"]      # forged iron hoops & runners (7 shades)
    cr = PAL["cream"]      # stretched cream rawhide drumhead (7 shades)
    fl = PAL["white"]      # thick wool/felt padded beater head
    hd = PAL["cedar"]      # turned wooden beater shaft
    rp = PAL["straw"]      # tension rope / brass lugs
    sh = PAL["asphalt"]    # ground contact shadow

    # 1. Soft opaque contact shadow on floor under runners & beater (y=26..30)
    rect(img, 7, 27, 41, 29, sh[1])
    hline(img, 5, 43, 28, sh[1])
    hline(img, 9, 39, 30, sh[0])
    hline(img, 13, 35, 26, sh[0])

    # 2. Rear parts of the two iron cradle runners (skids running front-left to back-right / under barrel)
    # Keg axis runs slightly angled in 3/4 view or front-to-back?
    # "lies sideways on two iron runners with a cream drumhead stretched across the near end"
    # Let's angle the squat cylinder cleanly in 3/4 foreshortened view:
    # Near end (cream drumhead): large prominent ellipse on the front-right/center-front (cx=28, cy=16, rx=11, ry=9)
    # OR near end facing front-left (cx=18, cy=16) with oak barrel body extending back-right to (cx=33, cy=11)!
    # Facing front-left or front-right shows BOTH the full stretched cream drumhead on the near end AND
    # the squat oak keg staves + iron hoops + top curvature in unmistakable 3/4 top-down perspective!
    # Let's place the near drumhead at front-left (cx=17, cy=16, rx=10, ry=9) and the far oak end at back-right (cx=33, cy=11, rx=9, ry=8).
    # Wait: light comes from TOP-LEFT! If the near drumhead is on the front-left (cx=17, cy=16), top-left light illuminates
    # both the top of the oak barrel AND the cream drumhead brightly, while the right/bottom side shades naturally!

    # Back portions of the two iron runners (cradle skids under front & rear of the keg)
    # Runner 1 (rear skid under back-right of keg: around x=23..43, y=19..24)
    # Runner 2 (front skid under near end of keg: around x=6..28, y=23..28)

    def draw_runner(x_left, x_right, y_base):
        # Forged iron runner bar with upturned scrolled horns at both ends
        # Main horizontal skid bar (3px tall: top highlight, mid face, dark bottom outline)
        hline(img, x_left + 2, x_right - 2, y_base - 2, ir[0])
        hline(img, x_left + 2, x_right - 2, y_base - 1, ir[5])
        hline(img, x_left + 2, x_right - 2, y_base, ir[3])
        hline(img, x_left + 2, x_right - 2, y_base + 1, ir[0])
        # Left curled horn
        rect(img, x_left, y_base - 4, x_left + 2, y_base, ir[0])
        put(img, x_left + 1, y_base - 4, ir[6])
        put(img, x_left + 1, y_base - 3, ir[4])
        put(img, x_left + 1, y_base - 2, ir[3])
        put(img, x_left + 2, y_base - 3, ir[2])
        # Right curled horn
        rect(img, x_right - 2, y_base - 4, x_right, y_base, ir[0])
        put(img, x_right - 1, y_base - 4, ir[4])
        put(img, x_right - 1, y_base - 3, ir[3])
        put(img, x_right - 1, y_base - 2, ir[1])
        # Feet pads under runner
        rect(img, x_left + 3, y_base + 1, x_left + 6, y_base + 2, ir[0])
        hline(img, x_left + 4, x_left + 5, y_base + 1, ir[2])
        rect(img, x_right - 6, y_base + 1, x_right - 3, y_base + 2, ir[0])
        hline(img, x_right - 5, x_right - 4, y_base + 1, ir[1])

    # Draw rear iron runner first (partially behind keg)
    draw_runner(22, 44, 22)

    # 3. Squat Oak Keg Body (3/4 foreshortened bulged barrel from t=1.0 back-right to t=0.0 front-left)
    # Centerline from far end (33.5, 11.5) to near end (17.5, 15.5)
    # Barrel bulge in the middle (sin(pi * t)) makes it unmistakably barrel/keg-shaped!
    steps = 36
    # Precompute pixel ownership & barrel surface coordinates (t along axis, angle theta around cylinder)
    keg_pixels = {}
    for s in range(steps, -1, -1):
        t = s / steps  # 1.0 = far back-right end, 0.0 = near front-left drumhead
        cx = 17.5 + t * 16.0
        cy = 15.5 - t * 4.0
        bulge = 1.15 * math.sin(math.pi * t)
        rx = 10.2 - t * 1.0 + bulge
        ry = 9.2 - t * 0.8 + bulge

        x_min = int(math.floor(cx - rx - 1))
        x_max = int(math.ceil(cx + rx + 1))
        y_min = int(math.floor(cy - ry - 1))
        y_max = int(math.ceil(cy + ry + 1))

        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    theta = math.atan2(dy, dx)  # -pi..pi; -pi/2 is straight up, 0 is right, pi/2 is bottom
                    keg_pixels[(x, y)] = (t, theta, d2, dx, dy)

    # Render oak staves & forged iron hoops across the barrel body
    for (x, y), (t, theta, d2, dx, dy) in keg_pixels.items():
        # Check if on outer silhouette of barrel body
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in keg_pixels:
                is_outline = True
                break

        # Iron hoops at rear chime (t > 0.88), mid-back hoop (0.54..0.64), mid-front hoop (0.24..0.34)
        is_hoop = (t > 0.87) or (0.55 <= t <= 0.65) or (0.23 <= t <= 0.33)

        # Lighting normal along cylinder periphery: top-left is brightest (theta around -2.0 rad / -115 deg)
        light = math.cos(theta + 1.85)  # +1 at top-left, -1 at bottom-right

        if is_outline:
            put(img, x, y, ir[0] if is_hoop else ok[0])
            continue

        if is_hoop:
            if light > 0.65:
                col = ir[5]
            elif light > 0.25:
                col = ir[4]
            elif light > -0.25:
                col = ir[3]
            elif light > -0.65:
                col = ir[2]
            else:
                col = ir[1]
            # Rivets on iron hoops
            if abs(theta + 1.1) < 0.14 or abs(theta + 0.1) < 0.14:
                if 0.26 <= t <= 0.30 or 0.58 <= t <= 0.62:
                    col = ir[6]
            put(img, x, y, col)
        else:
            # Oak wood staves with distinct plank seam grooves at fixed angles
            stave_idx = int(round((theta + math.pi) / (math.pi / 5.5)))
            stave_seam = abs((theta + math.pi) - stave_idx * (math.pi / 5.5)) < 0.09

            if stave_seam:
                col = ok[2] if light > 0.3 else ok[1]
            else:
                if light > 0.72:
                    col = ok[6]
                elif light > 0.35:
                    col = ok[5]
                elif light > -0.10:
                    col = ok[4]
                elif light > -0.55:
                    col = ok[3]
                else:
                    col = ok[1]
            put(img, x, y, col)

    # Top oak bung plug on top plane of barrel (around x=25..27, y=5..6)
    rect(img, 25, 5, 27, 6, ok[1])
    put(img, 25, 5, ok[6])
    put(img, 26, 5, ok[5])

    # 4. Front iron cradle runner supporting the near end of the keg (y_base = 25, x=5..28)
    # Draw lower cradle strap & runner skids underneath the barrel
    draw_runner(5, 29, 25)
    # Vertical iron cradle brackets rising from front runner to grip barrel belly
    rect(img, 8, 20, 10, 23, ir[0])
    put(img, 9, 20, ir[5])
    put(img, 9, 21, ir[4])
    put(img, 9, 22, ir[3])
    rect(img, 24, 21, 26, 23, ir[0])
    put(img, 25, 21, ir[3])
    put(img, 25, 22, ir[2])

    # 5. Near-end Stretched Cream Drumhead & Iron Tension Rim (centered at cx=17.5, cy=15.5, rx=10.0, ry=9.0)
    dcx, dcy, drx, dry = 17.5, 15.5, 9.8, 8.8
    for y in range(int(dcy - dry - 2), int(dcy + dry + 2)):
        for x in range(int(dcx - drx - 2), int(dcx + drx + 2)):
            dx = (x - dcx) / drx
            dy = (y - dcy) / dry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.04:
                theta = math.atan2(dy, dx)
                light = math.cos(theta + 1.9)
                if d > 0.91:
                    # Outer dark iron counter-hoop outline
                    put(img, x, y, ir[0])
                elif d > 0.78:
                    # Rolled iron drum counter-hoop / tension collar
                    col = ir[5] if light > 0.4 else (ir[3] if light > -0.3 else ir[1])
                    put(img, x, y, col)
                elif d > 0.70:
                    # Recessed shadow crease just inside counter-hoop rim
                    col = cr[1] if (dx < 0 and dy < 0) else cr[2]
                    put(img, x, y, col)
                else:
                    # Taut cream skin drumhead surface (top-left lit, faint center beater wear mark)
                    center_d = math.sqrt(dx * dx + dy * dy)
                    if center_d < 0.24:
                        # Subtle warm double-ply impact patch / tonal ring in center of bass head
                        col = cr[4] if (dx + dy < 0) else cr[3]
                    elif dx + dy < -0.35:
                        col = cr[6]
                    elif dx + dy < 0.25:
                        col = cr[5]
                    else:
                        col = cr[4]
                    put(img, x, y, col)

    # Iron tension claws / brass lugs clamping the cream drumhead around the front hoop
    lug_angles = [-2.4, -1.55, -0.7, 0.15, 0.95, 1.85, 2.7]
    for ang in lug_angles:
        lx = int(round(dcx + math.cos(ang) * (drx * 0.88)))
        ly = int(round(dcy + math.sin(ang) * (dry * 0.88)))
        bx = int(round(dcx + math.cos(ang) * (drx * 0.88) + 1.8))
        by = int(round(dcy + math.sin(ang) * (dry * 0.88) - 0.5))
        put(img, lx, ly, rp[4] if ang < 0.5 else rp[2])
        put(img, bx, by, rp[3] if ang < 0.5 else rp[1])

    # 6. Large Padded Bass Beater Tucked Underneath (y=24..30, x=15..41)
    # Turned cedar handle extending from under rear runner (x=16..31) to a big round wool/felt padded mallet head (x=32..40)
    # Wooden shaft (angled slightly: y=27..28 on left -> y=26..27 towards head on right)
    for x in range(16, 33):
        yy = 27 if x < 24 else 26
        put(img, x, yy - 1, hd[0])
        put(img, x, yy, hd[5] if x < 28 else hd[4])
        put(img, x, yy + 1, hd[2])
        put(img, x, yy + 2, hd[0])
    # Grip pommel wrap at left tip of beater shaft (x=15..17)
    rect(img, 15, 26, 17, 29, hd[0])
    put(img, 16, 27, rp[4])
    put(img, 16, 28, rp[2])

    # Leather collar binding behind padded head (x=31..32, y=25..28)
    vline(img, 32, 25, 28, rp[0])
    put(img, 32, 26, rp[4])
    put(img, 32, 27, rp[2])

    # Large chunky padded felt/lambswool beater head tucked right under the keg overhang (cx=36.5, cy=26.5, rx=4.2, ry=3.4)
    bcx, bcy, brx, bry = 36.5, 26.5, 4.3, 3.4
    for y in range(22, 31):
        for x in range(32, 42):
            dx = (x - bcx) / brx
            dy = (y - bcy) / bry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.05:
                if d > 0.82:
                    put(img, x, y, fl[0])  # white[0] (#6e6a84) own-ramp dark outline!
                else:
                    # Shaded under keg top, bright top-left puff highlight
                    if dx + dy < -0.35:
                        col = fl[6]
                    elif dx + dy < 0.15:
                        col = fl[5]
                    elif dx + dy < 0.55:
                        col = fl[3]
                    else:
                        col = fl[1]
                    put(img, x, y, col)
    # Cross-stitched leather seam detail on the padded beater head
    put(img, 36, 25, fl[2])
    put(img, 38, 26, fl[2])

    return img


def validate_sprite(name, img, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{name}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-iron-club-rack", (32, 32), build_iron_club_rack()),
        ("fa-dwarven-slate-domino-table", (32, 32), build_slate_domino_table()),
        ("fa-dwarven-keg-bass", (48, 32), build_keg_bass()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()