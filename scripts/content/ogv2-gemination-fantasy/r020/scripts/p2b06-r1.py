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


def hex_to_rgba(h, a=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), a)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_upright_bass():
    """fa-tavern-upright-bass: 32x48 px.
    A honey-colored upright bass leans back in a low forked cradle,
    with a curled pegbox above its pinched waist and a dark tailpiece on the broad front.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    yl = PAL["yellow"]
    cr = PAL["cream"]
    rd = PAL["red"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under cradle skids and bass endpin
    hline(img, 5, 26, 42, ink[1])
    hline(img, 4, 27, 43, ink[1])
    hline(img, 6, 25, 43, ink[0])
    hline(img, 3, 10, 44, ink[1])
    hline(img, 4, 9, 44, ink[0])
    hline(img, 13, 18, 44, ink[1])
    hline(img, 14, 17, 44, ink[0])
    hline(img, 21, 28, 44, ink[1])
    hline(img, 22, 27, 44, ink[0])
    hline(img, 4, 9, 45, ink[1])
    hline(img, 14, 17, 45, ink[1])
    hline(img, 15, 16, 45, ink[0])
    hline(img, 22, 27, 45, ink[1])

    # 2. Low forked cradle - rear crossbar & rear yoke arc (3/4 top plane visible)
    fill_rect(img, 7, 35, 24, 38, dw[0])
    hline(img, 8, 23, 36, dw[4])  # 3/4 top plane of rear stretcher
    hline(img, 8, 23, 37, dw[2])  # front face of rear stretcher

    # Rear curved cradle backrest behind bass waist (y=23..27)
    fill_rect(img, 8, 23, 23, 27, dw[0])
    hline(img, 9, 22, 24, dw[5])  # bright 3/4 top rim of cradle yoke
    hline(img, 9, 22, 25, dw[3])

    # Left & right 3/4 base skids (extending forward y=35..44)
    # Left skid (x=3..8, y=35..44)
    fill_rect(img, 3, 35, 8, 44, dw[0])
    fill_rect(img, 4, 36, 7, 41, dw[4])  # 3/4 top plane of left skid
    vline(img, 4, 36, 41, dw[5])         # top-left highlight edge
    hline(img, 4, 7, 42, dw[3])          # front bevel
    hline(img, 4, 7, 43, dw[2])          # front vertical face

    # Right skid (x=23..28, y=35..44)
    fill_rect(img, 23, 35, 28, 44, dw[0])
    fill_rect(img, 24, 36, 27, 41, dw[3])  # 3/4 top plane of right skid
    vline(img, 24, 36, 41, dw[4])          # inner top highlight
    hline(img, 24, 27, 42, dw[2])          # front bevel
    hline(img, 24, 27, 43, dw[1])          # shaded front vertical face

    # Upright side posts rising to the forked yoke (y=26..37)
    # Left post
    fill_rect(img, 4, 26, 7, 36, dw[0])
    vline(img, 5, 27, 36, dw[4])
    vline(img, 6, 27, 36, dw[3])
    # Right post
    fill_rect(img, 24, 26, 27, 36, dw[0])
    vline(img, 25, 27, 36, dw[3])
    vline(img, 26, 27, 36, dw[2])

    # 3. Honey-colored upright bass body (leaning back so 3/4 top ribs/shoulders show)
    # Row specs: y -> (x_left, x_right)
    body_spans = {
        # Upper bout 3/4 top rib thickness (y=12..14)
        12: (12, 19),
        13: (10, 21),
        14: (9, 22),
        # Upper bout front & shoulders (y=15..21)
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (9, 22),
        # Pinched waist / C-bouts (y=21..25)
        21: (10, 21),
        22: (11, 20),
        23: (11, 20),
        24: (11, 20),
        25: (10, 21),
        # Broad lower bout flare & belly (y=26..42)
        26: (8, 23),
        27: (7, 24),
        28: (6, 25),
        29: (6, 25),
        30: (6, 25),
        31: (6, 25),
        32: (6, 25),
        33: (6, 25),
        34: (6, 25),
        35: (6, 25),
        36: (6, 25),
        37: (6, 25),
        38: (7, 24),
        39: (8, 23),
        40: (9, 22),
        41: (11, 20),
        42: (13, 18),
    }

    # Outline & base fill of bass body
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            is_edge = (
                x == xl
                or x == xr
                or y == 12
                or y == 42
                or (y - 1 in body_spans and (x < body_spans[y - 1][0] or x > body_spans[y - 1][1]))
                or (y + 1 in body_spans and (x < body_spans[y + 1][0] or x > body_spans[y + 1][1]))
            )
            if is_edge:
                pset(img, x, y, fw[0])
            else:
                # 3/4 top rib plane at top of upper bout (y=13..15)
                if y <= 14:
                    col = fw[5] if x <= 16 else fw[4]
                elif y == 15:
                    # Soundboard upper rim bevel separating top rib from soundboard
                    col = fw[5] if x <= 14 else (fw[4] if x <= 19 else fw[3])
                else:
                    # 3D side rib thickness visible along right edge (xr-1) due to lean/light
                    if x == xr - 1 and y >= 17:
                        col = fw[1]
                    elif x == xr - 2 and y >= 28:
                        col = fw[2]
                    else:
                        # Top-left lit arched honey soundboard
                        dx = (x - 14.0) / 8.0
                        dy = (y - 28.0) / 14.0
                        light = -0.65 * dx - 0.45 * dy + 0.25 * (1.0 - (dx * dx + dy * dy) * 0.5)
                        if light > 0.38:
                            col = fw[5]
                        elif light > 0.05:
                            col = fw[4]
                        elif light > -0.32:
                            col = fw[3]
                        else:
                            col = fw[2]
                pset(img, x, y, col)

    # Highlight 3/4 top plane flare on lower bout shoulders (y=26..28)
    pset(img, 9, 26, fw[5])
    pset(img, 10, 26, fw[5])
    pset(img, 8, 27, fw[5])
    pset(img, 9, 27, fw[5])
    pset(img, 7, 28, fw[5])
    pset(img, 21, 26, fw[4])
    pset(img, 22, 27, fw[4])

    # Subtle wood grain shimmer on honey belly
    for gx, gy in [(11, 18), (12, 19), (10, 30), (11, 31), (10, 35), (12, 37)]:
        pset(img, gx, gy, fw[5])
    for gx, gy in [(19, 36), (20, 38), (18, 39), (19, 40)]:
        pset(img, gx, gy, fw[2])

    # 4. Forked cradle front yoke prongs hooking around the pinched waist (y=23..28)
    # Left fork arm (x=4..11, y=23..27) with red felt cushion tip
    fill_rect(img, 4, 23, 10, 27, dw[0])
    hline(img, 5, 9, 24, dw[5])   # 3/4 top face of left fork arm
    hline(img, 5, 9, 25, dw[4])
    hline(img, 5, 9, 26, dw[2])   # front thickness of left fork arm
    pset(img, 10, 24, rd[3])      # red felt cradle pad gripping waist
    pset(img, 10, 25, rd[2])
    pset(img, 10, 26, rd[0])

    # Right fork arm (x=21..27, y=23..27) with red felt cushion tip
    fill_rect(img, 21, 23, 27, 27, dw[0])
    hline(img, 22, 26, 24, dw[4])  # 3/4 top face of right fork arm
    hline(img, 22, 26, 25, dw[3])
    hline(img, 22, 26, 26, dw[1])  # front thickness of right fork arm
    pset(img, 21, 24, rd[2])       # red felt cradle pad gripping waist
    pset(img, 21, 25, rd[1])
    pset(img, 21, 26, rd[0])

    # 5. Classic f-holes on the broad lower bout (flanking bridge)
    # Left f-hole
    for fx, fy in [(10, 28), (10, 29), (9, 30), (9, 31), (9, 32), (8, 33), (9, 33)]:
        pset(img, fx, fy, fw[0])
    pset(img, 8, 31, fw[1])  # inner f-hole nick
    # Right f-hole
    for fx, fy in [(21, 28), (21, 29), (22, 30), (22, 31), (22, 32), (22, 33), (23, 33)]:
        pset(img, fx, fy, fw[0])
    pset(img, 23, 31, fw[1])

    # 6. Curled pegbox (scroll) at top (y=1..8) + brass tuning pegs
    # Brass tuning keys sticking out left & right (y=4, y=6)
    for py in (4, 6):
        # Left pegs (x=11..13)
        pset(img, 11, py - 1, yl[0])
        pset(img, 11, py, yl[4])
        pset(img, 12, py, yl[3])
        pset(img, 13, py, yl[0])
        pset(img, 11, py + 1, yl[0])
        # Right pegs (x=18..20)
        pset(img, 20, py - 1, yl[0])
        pset(img, 18, py, yl[0])
        pset(img, 19, py, yl[3])
        pset(img, 20, py, yl[4])
        pset(img, 20, py + 1, yl[0])

    # Curled honey scroll volute (y=1..4, curling forward/right to show curled profile + 3/4 top)
    hline(img, 14, 18, 1, fw[0])
    pset(img, 13, 2, fw[0])
    pset(img, 14, 2, fw[5])  # bright top plane of scroll curl
    pset(img, 15, 2, fw[5])
    pset(img, 16, 2, fw[4])
    pset(img, 17, 2, fw[5])
    pset(img, 18, 2, fw[4])
    pset(img, 19, 2, fw[0])  # curled volute tip protruding right
    pset(img, 13, 3, fw[0])
    pset(img, 14, 3, fw[4])
    pset(img, 15, 3, fw[3])
    pset(img, 16, 3, fw[4])
    pset(img, 17, 3, fw[0])  # dark spiral eye of curled scroll
    pset(img, 18, 3, fw[3])
    pset(img, 19, 3, fw[0])

    # Pegbox cheeks & hollow peg slot (y=4..7, x=13..18)
    for y in range(4, 8):
        pset(img, 13, y, fw[0])
        pset(img, 14, y, fw[4])      # lit left pegbox cheek
        pset(img, 15, y, dw[0])      # hollow dark pegbox cavity
        pset(img, 16, y, dw[1])
        pset(img, 17, y, fw[2])      # shaded right pegbox cheek
        pset(img, 18, y, fw[0])

    # 7. Neck & dark ebony fingerboard extending past upper bout into waist (y=8..24)
    hline(img, 14, 17, 8, cr[4])  # bone nut at top of fingerboard
    pset(img, 13, 8, kr[0])
    pset(img, 18, 8, kr[0])
    for y in range(9, 25):
        pset(img, 13, y, kr[0])
        pset(img, 14, y, kr[3] if y < 17 else kr[2])  # left ebony bevel
        pset(img, 15, y, kr[2])
        pset(img, 16, y, kr[1])
        pset(img, 17, y, kr[1])
        pset(img, 18, y, kr[0])
        if y >= 15:
            pset(img, 19, y, fw[1])  # subtle drop shadow of raised fingerboard on belly
    hline(img, 14, 17, 24, kr[0])

    # 8. Carved maple bridge (y=30..32, x=13..18) with 3/4 top edge
    hline(img, 13, 18, 30, cr[5])  # bright top edge of bridge
    hline(img, 13, 18, 31, cr[3])  # carved front face of bridge
    pset(img, 13, 32, cr[2])       # left bridge foot
    pset(img, 14, 32, cr[2])
    pset(img, 15, 32, fw[1])       # bridge arch shadow beneath
    pset(img, 16, 32, fw[1])
    pset(img, 17, 32, cr[1])       # right bridge foot
    pset(img, 18, 32, cr[1])

    # 9. Dark ebony tailpiece on the broad front (y=34..41) + steel endpin (y=42..45)
    # Flared top of tailpiece (y=34..35, x=13..18) tapering down to (x=14..17)
    hline(img, 13, 18, 34, kr[0])
    pset(img, 14, 34, kr[4])  # 3/4 top bevel of dark tailpiece
    pset(img, 15, 34, kr[3])
    pset(img, 16, 34, kr[3])
    pset(img, 17, 34, kr[2])
    for y in range(35, 38):
        pset(img, 13, y, kr[0])
        pset(img, 14, y, kr[2])
        pset(img, 15, y, kr[1])
        pset(img, 16, y, kr[1])
        pset(img, 17, y, kr[0])
        pset(img, 18, y, fw[1])  # tailpiece drop shadow on honey belly
    for y in range(38, 42):
        pset(img, 14, y, kr[0])
        pset(img, 15, y, kr[2] if y < 40 else kr[1])
        pset(img, 16, y, kr[1])
        pset(img, 17, y, kr[0])

    # Steel endpin resting on floor (y=42..45)
    for y in range(42, 45):
        pset(img, 14, y, st[0])
        pset(img, 15, y, st[5])
        pset(img, 16, y, st[3])
        pset(img, 17, y, st[0])
    hline(img, 15, 16, 45, st[0])

    # 10. Strings running from nut down fingerboard, over bridge, into tailpiece
    for y in range(9, 34):
        if y == 30:
            pset(img, 15, y, st[6])
            pset(img, 16, y, st[5])
        elif y % 2 == 0 or y >= 25:
            pset(img, 15, y, st[5])
            pset(img, 16, y, st[4])

    return img


def draw_bar_stool_stack():
    """fa-bar-stool-stack: 32x32 px.
    Three square red stools nest together, with one worn seat visible on top
    and three staggered rows of splayed oak legs at the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rd = PAL["red"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on the floor (y=28..30)
    hline(img, 6, 25, 28, ink[1])
    hline(img, 5, 26, 29, ink[1])
    hline(img, 7, 24, 29, ink[0])
    hline(img, 6, 11, 30, ink[1])
    hline(img, 7, 10, 30, ink[0])
    hline(img, 20, 25, 30, ink[1])
    hline(img, 21, 24, 30, ink[0])

    # 2. Receding rear oak legs of the bottom stool peeking behind (x=11..13, x=18..20, y=24..28)
    fill_rect(img, 11, 24, 13, 28, wd[0])
    vline(img, 12, 24, 27, wd[2])
    fill_rect(img, 18, 24, 20, 28, wd[0])
    vline(img, 19, 24, 27, wd[1])

    # 3. Bottom Stool (#3): peeking red seat skirt (y=18..21) + 3rd (lowest) splayed oak legs
    fill_rect(img, 9, 18, 22, 21, rd[0])
    hline(img, 10, 16, 19, rd[3])
    hline(img, 17, 21, 19, rd[2])
    hline(img, 10, 15, 20, rd[2])
    hline(img, 16, 21, 20, rd[1])
    pset(img, 12, 19, yl[3])  # brass tack
    pset(img, 19, 19, yl[2])

    # Row 3 splayed oak legs (standing on floor y=21..29) + Row 3 oak footrest rung (y=25..27)
    hline(img, 8, 23, 25, wd[0])
    hline(img, 9, 16, 26, wd[4])
    hline(img, 17, 22, 26, wd[3])
    hline(img, 8, 23, 27, wd[0])

    for i, y in enumerate(range(21, 30)):
        shift = i // 4
        lx = 9 - shift
        rx = 20 + shift
        # Left leg #3
        pset(img, lx - 1, y, wd[0])
        pset(img, lx, y, wd[5] if y < 27 else wd[4])
        pset(img, lx + 1, y, wd[3])
        pset(img, lx + 2, y, wd[0])
        # Right leg #3
        pset(img, rx - 1, y, wd[0])
        pset(img, rx, y, wd[4] if y < 27 else wd[3])
        pset(img, rx + 1, y, wd[2])
        pset(img, rx + 2, y, wd[0])
    hline(img, 7, 9, 30, wd[0])
    hline(img, 22, 24, 30, wd[0])

    # 4. Middle Stool (#2): peeking red seat skirt (y=14..17) + 2nd (middle) splayed oak legs
    fill_rect(img, 7, 14, 24, 17, rd[0])
    hline(img, 8, 16, 15, rd[3])
    hline(img, 17, 23, 15, rd[2])
    hline(img, 8, 15, 16, rd[2])
    hline(img, 16, 23, 16, rd[1])
    for tx in (10, 15, 21):
        pset(img, tx, 15, yl[3])

    # Row 2 horizontal oak footrest rung (y=21..23, connecting middle legs cleanly above Row 3 rung)
    hline(img, 6, 25, 21, wd[0])
    hline(img, 7, 17, 22, wd[5])
    hline(img, 18, 24, 22, wd[4])
    hline(img, 6, 25, 23, wd[0])

    # Row 2 splayed oak legs (y=17..26, staggered outward & ending 3px above floor)
    for i, y in enumerate(range(17, 27)):
        shift = (i + 1) // 4
        lx = 6 - shift
        rx = 23 + shift
        # Left leg #2
        pset(img, lx - 1, y, wd[0])
        pset(img, lx, y, wd[5])
        pset(img, lx + 1, y, wd[4])
        pset(img, lx + 2, y, wd[0])
        # Right leg #2
        pset(img, rx - 1, y, wd[0])
        pset(img, rx, y, wd[4])
        pset(img, rx + 1, y, wd[2])
        pset(img, rx + 2, y, wd[0])
    hline(img, 4, 6, 27, wd[0])
    hline(img, 25, 27, 27, wd[0])

    # 5. Top Stool (#1): Row 1 (highest/outermost) splayed oak legs + one worn square red seat on top
    # Row 1 horizontal oak footrest rung (y=17..19)
    hline(img, 4, 27, 17, wd[0])
    hline(img, 5, 17, 18, wd[6])
    hline(img, 18, 26, 18, wd[5])
    hline(img, 4, 27, 19, wd[0])

    # Re-expose peeking Red Seat #2 above Row 1 rung at y=15..16 so all 3 seats remain crisp
    hline(img, 8, 16, 15, rd[3])
    hline(img, 17, 23, 15, rd[2])
    hline(img, 8, 15, 16, rd[2])
    hline(img, 16, 23, 16, rd[1])
    pset(img, 10, 15, yl[3])
    pset(img, 16, 15, yl[3])
    pset(img, 21, 15, yl[2])

    # Row 1 splayed oak legs (y=13..23, outermost staggered pair)
    for i, y in enumerate(range(13, 24)):
        shift = (i + 1) // 4
        lx = 4 - shift
        rx = 25 + shift
        # Left leg #1 (brightest top-left oak)
        pset(img, lx - 1, y, wd[0])
        pset(img, lx, y, wd[6])
        pset(img, lx + 1, y, wd[5] if y < 19 else wd[4])
        pset(img, lx + 2, y, wd[0])
        # Right leg #1
        pset(img, rx - 1, y, wd[0])
        pset(img, rx, y, wd[5] if y < 18 else wd[4])
        pset(img, rx + 1, y, wd[3])
        pset(img, rx + 2, y, wd[0])
    hline(img, 2, 4, 24, wd[0])
    hline(img, 27, 29, 24, wd[0])

    # 6. Top Stool (#1) square red seat: 3/4 top plane (y=1..10, ~33% of height) + front skirt (y=11..13)
    # Foreshortened square trapezoid widening gently from back (x=7..24 at y=1) to front (x=5..26 at y=10)
    for y in range(1, 11):
        if y <= 2:
            xl, xr = 7, 24
        elif y <= 6:
            xl, xr = 6, 25
        else:
            xl, xr = 5, 26

        for x in range(xl, xr + 1):
            if y == 1 or x == xl or x == xr:
                pset(img, x, y, rd[0])
            elif y == 2:
                pset(img, x, y, rd[4] if x < 21 else rd[3])
            elif y == 10:
                # Front top bevel ridge of padded seat
                pset(img, x, y, rd[4] if x <= 17 else rd[3])
            else:
                # Main seat top plane with gentle center sitting hollow
                if x == xl + 1:
                    col = rd[4]
                elif x >= xr - 2:
                    col = rd[2]
                elif 11 <= x <= 20 and 5 <= y <= 8:
                    col = rd[2]  # subtle sunken center from tavern use
                else:
                    col = rd[3]
                pset(img, x, y, col)

    # Worn seat details: scuffed/faded leather patches & creases on the top plane
    for wx, wy in [
        (8, 3), (9, 3), (10, 3), (8, 4), (9, 4),
        (8, 7), (9, 7), (10, 8), (11, 8), (9, 8), (8, 8),
        (19, 8), (20, 8), (21, 9), (12, 9), (13, 9),
    ]:
        pset(img, wx, wy, rd[5])  # pale scuffed worn leather highlights
    for wx, wy in [(11, 4), (10, 7), (12, 8), (18, 8), (20, 9), (14, 9)]:
        pset(img, wx, wy, rd[4])
    # Worn crease lines in center depression
    for cx, cy in [(13, 6), (14, 6), (15, 7), (17, 5), (18, 6)]:
        pset(img, cx, cy, rd[1])

    # Top seat front padded skirt (y=11..13, x=5..26) with brass upholstery tacks
    hline(img, 5, 26, 11, rd[0])
    hline(img, 6, 17, 11, rd[3])
    hline(img, 18, 25, 11, rd[2])
    hline(img, 5, 26, 12, rd[0])
    hline(img, 6, 16, 12, rd[2])
    hline(img, 17, 25, 12, rd[1])
    hline(img, 5, 26, 13, rd[0])
    for tx in (8, 13, 18, 23):
        pset(img, tx, 11, yl[4] if tx < 18 else yl[3])

    return img


def draw_bread_kneading_trough():
    """fa-bread-kneading-trough: 48x32 px.
    A deep oval kneading trough stands on two short feet, with a single domed mound
    of dough above the rim and flour streaks down the dark oak front.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    wh = PAL["white"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the two short feet & deep trough belly
    for y, xl, xr, col in [
        (27, 10, 37, ink[1]),
        (28, 7, 40, ink[1]),
        (28, 9, 38, ink[0]),
        (29, 7, 17, ink[1]),
        (29, 8, 16, ink[0]),
        (29, 18, 29, ink[1]),
        (29, 30, 40, ink[1]),
        (29, 31, 39, ink[0]),
        (30, 8, 16, ink[1]),
        (30, 31, 39, ink[1]),
    ]:
        hline(img, xl, xr, y, col)

    # 2. Two short carved dark-oak feet (left x=9..15, right x=32..38, y=24..29)
    # Left short foot (with 3/4 inner side plane on x=14)
    fill_rect(img, 9, 24, 15, 29, dw[0])
    fill_rect(img, 10, 25, 13, 28, dw[4])
    vline(img, 10, 25, 28, dw[5])  # top-left highlight edge
    vline(img, 13, 25, 28, dw[3])
    vline(img, 14, 25, 28, dw[1])  # 3/4 inner side thickness of left foot

    # Right short foot (with 3/4 inner side plane on x=33)
    fill_rect(img, 32, 24, 38, 29, dw[0])
    vline(img, 33, 25, 28, dw[2])  # 3/4 inner side thickness facing top-left light
    fill_rect(img, 34, 25, 37, 28, dw[2])
    vline(img, 36, 25, 28, dw[1])
    vline(img, 37, 25, 28, dw[1])

    # 3. Deep oval dark-oak trough body (front bowl + back/side profile)
    cx, rim_cy = 23.5, 10.5
    rim_rx, rim_ry = 21.5, 5.2

    # Compute lower silhouette of the deep carved oval trough for each x in 2..45
    for x in range(2, 46):
        nx = (x - cx) / rim_rx
        if abs(nx) > 1.0:
            continue
        rim_half_h = rim_ry * math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(rim_cy - rim_half_h))
        y_rim_front = int(round(rim_cy + rim_half_h))

        # Deep rounded trough belly depth below the front rim
        belly_depth = 10.5 * math.pow(max(0.0, 1.0 - nx * nx), 0.72)
        y_bot = int(round(y_rim_front + belly_depth))

        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 2 or x == 45:
                pset(img, x, y, dw[0])
            elif y > y_rim_front:
                # Front vertical/curved dark-oak face of the deep trough
                if y == y_rim_front + 1:
                    # Overhanging carved rim cast shadow
                    col = dw[1] if x > 10 else dw[2]
                elif y == y_bot - 1:
                    col = dw[1]
                else:
                    # Smooth 3D top-left lighting across oval front + horizontal oak stave grain
                    grain = ((y * 3 + x // 5) % 4 == 0)
                    if nx < -0.45:
                        col = dw[5] if not grain else dw[4]
                    elif nx < 0.15:
                        col = dw[4] if not grain else dw[3]
                    elif nx < 0.62:
                        col = dw[3] if not grain else dw[2]
                    else:
                        col = dw[2] if y < y_bot - 2 else dw[1]
                pset(img, x, y, col)

    # Clean continuous darkwood[0] outer silhouette on curved left/right walls
    for y in range(6, 27):
        row_xs = [x for x in range(2, 46) if img.getpixel((x, y))[3] == 255 and y < 26]
        if row_xs:
            pset(img, min(row_xs), y, dw[0])
            pset(img, max(row_xs), y, dw[0])

    # 4. Oval top rim plane & deep hollow trough interior (3/4 top-down view: y=5..16)
    in_rx, in_ry = 18.2, 3.4
    for y in range(5, 17):
        for x in range(2, 46):
            od = ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            if od <= 1.0:
                idist = ((x - cx) / in_rx) ** 2 + ((y - (rim_cy + 0.2)) / in_ry) ** 2
                if od >= 0.88:
                    pset(img, x, y, dw[0])  # outer rim outline
                elif idist > 1.0:
                    # Thick carved wooden rim top plane (lit from top-left)
                    if x < 18 and y <= 12:
                        pset(img, x, y, dw[5])
                    elif x < 32:
                        pset(img, x, y, dw[4])
                    else:
                        pset(img, x, y, dw[3])
                elif idist >= 0.84:
                    pset(img, x, y, dw[0])  # inner rim edge outline
                else:
                    # Hollow interior cavity: left inside wall in shadow, right inside wall catches light
                    if x < 16:
                        pset(img, x, y, dw[1] if y < 11 else dw[2])
                    elif x > 32:
                        pset(img, x, y, dw[3] if y < 11 else dw[2])
                    else:
                        pset(img, x, y, dw[1])

    # Loose flour bed dusted inside the hollow trough flanking the dough mound
    for fx, fy, fcol in [
        (9, 11, wh[3]), (10, 11, wh[4]), (11, 11, wh[5]), (12, 12, wh[4]), (13, 12, wh[5]),
        (10, 12, wh[3]), (11, 12, wh[4]),
        (33, 12, wh[4]), (34, 12, wh[5]), (35, 11, wh[4]), (36, 11, wh[3]), (37, 11, wh[2]),
        (35, 12, wh[3]),
    ]:
        pset(img, fx, fy, fcol)

    # 5. Single domed mound of dough rising well above the back rim (y=2..13, x=12..34)
    dough_cx, dough_cy = 23.0, 9.5
    dough_rx, dough_ry = 10.2, 7.6
    for y in range(2, 14):
        for x in range(12, 35):
            dx = (x - dough_cx) / dough_rx
            dy = (y - dough_cy) / dough_ry
            # Plump flat-bottomed baker's dough dome shape
            d2 = dx * dx + (dy * dy * (0.92 if dy < 0 else 1.55))
            if d2 <= 1.0:
                if d2 >= 0.82 and y <= 11:
                    # Own-ramp dark outline where exposed above rim & upper cavity
                    pset(img, x, y, cr[0])
                elif y == 13:
                    pset(img, x, y, cr[1])
                else:
                    # Top-left soft pillowy dough lighting
                    light = -0.6 * dx - 0.65 * dy + 0.25 * (1.0 - d2)
                    if light > 0.52:
                        col = cr[6]
                    elif light > 0.26:
                        col = cr[5]
                    elif light > -0.04:
                        col = cr[4]
                    elif light > -0.32:
                        col = cr[3]
                    else:
                        col = cr[2]
                    pset(img, x, y, col)

    # Soft kneaded fold crease & flour dusting on top of the dough dome
    for kx, ky, kcol in [
        (25, 8, cr[2]), (26, 8, cr[2]), (27, 9, cr[1]), (28, 9, cr[2]),
        (18, 9, cr[3]), (19, 10, cr[3]),
        (19, 4, wh[6]), (20, 4, wh[6]), (21, 4, cr[6]), (18, 5, wh[6]),
    ]:
        pset(img, kx, ky, kcol)

    # 6. Re-draw the front rim arc of the trough in front of the dough's tucked base (y=12..16)
    for y in range(12, 17):
        for x in range(6, 42):
            if y < 12 + int(2.2 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 19.0) ** 2))):
                continue
            od = ((x - cx) / rim_rx) ** 2 + ((y - rim_cy) / rim_ry) ** 2
            idist = ((x - cx) / in_rx) ** 2 + ((y - (rim_cy + 0.2)) / in_ry) ** 2
            if idist >= 0.90 and od <= 1.0:
                if od >= 0.88 or idist <= 1.02:
                    pset(img, x, y, dw[0])
                else:
                    pset(img, x, y, dw[5] if x < 18 else (dw[4] if x < 31 else dw[3]))

    # 7. Crisp white flour spills over the front rim & flour streaks down the dark oak front
    rim_spills = [
        (11, 14, wh[4]), (12, 14, wh[5]), (12, 15, wh[3]),
        (16, 14, wh[5]), (17, 14, wh[6]), (18, 15, wh[5]), (17, 15, wh[6]),
        (21, 14, wh[6]), (22, 14, wh[6]), (23, 15, wh[6]), (21, 15, wh[5]), (22, 15, wh[6]), (24, 15, wh[5]),
        (27, 14, wh[5]), (28, 14, wh[6]), (28, 15, wh[5]), (29, 15, wh[4]),
        (34, 13, wh[4]), (35, 14, wh[3]),
    ]
    for fx, fy, fcol in rim_spills:
        pset(img, fx, fy, fcol)

    # Vertical & slightly angled flour streaks running down the dark oak front (y=15..24)
    streaks = [
        # Left short dusty streak (x=12)
        (12, 16, wh[3]), (12, 17, wh[2]), (12, 18, wh[1]),
        # Mid-left flour streak (x=16..17, down to y=22)
        (16, 16, wh[4]), (17, 16, wh[5]),
        (16, 17, wh[3]), (17, 17, wh[5]),
        (17, 18, wh[4]), (16, 18, wh[2]),
        (17, 19, wh[4]),
        (17, 20, wh[3]),
        (17, 21, wh[2]),
        (17, 22, wh[1]),
        # Center double flour streak directly below dough mound (x=21..24, down to y=24)
        (21, 16, wh[5]), (22, 16, wh[6]), (23, 16, wh[4]),
        (21, 17, wh[4]), (22, 17, wh[5]), (24, 17, wh[4]),
        (21, 18, wh[4]), (22, 18, wh[3]), (24, 18, wh[3]),
        (21, 19, wh[5]), (24, 19, wh[2]),
        (21, 20, wh[4]), (22, 20, wh[2]), (24, 20, wh[1]),
        (21, 21, wh[3]),
        (21, 22, wh[3]),
        (21, 23, wh[2]),
        (21, 24, wh[1]),
        # Mid-right flour streak (x=28..29, down to y=22)
        (28, 16, wh[5]), (29, 16, wh[3]),
        (28, 17, wh[4]), (29, 17, wh[3]),
        (28, 18, wh[4]),
        (28, 19, wh[3]), (29, 19, wh[2]),
        (29, 20, wh[3]),
        (29, 21, wh[2]),
        (29, 22, wh[1]),
        # Right small smudge (x=34..35)
        (34, 15, wh[3]), (34, 16, wh[2]), (35, 16, wh[1]),
    ]
    for fx, fy, fcol in streaks:
        pset(img, fx, fy, fcol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-upright-bass", (32, 48), draw_upright_bass()),
        ("fa-bar-stool-stack", (32, 32), draw_bar_stool_stack()),
        ("fa-bread-kneading-trough", (48, 32), draw_bread_kneading_trough()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()