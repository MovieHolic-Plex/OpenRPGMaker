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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_temple_clapper_bench():
    """48x32 low red lacquered bench in 3/4 top-down view with a wooden bell
    clapper striker resting across its seat and a short braided rope tied to it."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    red = PAL["red"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow puddles beneath left and right bench legs
    rect(img, 4, 28, 12, 29, pave[0])
    hline(img, 5, 10, 30, pave[0])
    rect(img, 8, 26, 13, 27, pave[0])
    rect(img, 5, 29, 9, 29, asph[0])
    rect(img, 9, 27, 12, 27, asph[0])

    rect(img, 35, 28, 43, 29, pave[0])
    hline(img, 37, 42, 30, pave[0])
    rect(img, 34, 26, 39, 27, pave[0])
    rect(img, 38, 29, 42, 29, asph[0])
    rect(img, 35, 27, 38, 27, asph[0])

    # Small shadow hint below the dangling rope tassel
    hline(img, 23, 25, 28, pave[0])

    # 2. Recessed back legs and side stretcher bars (shows 3D 3/4 depth)
    # Back-left leg
    rect(img, 10, 21, 12, 26, maple[0])
    vline(img, 11, 22, 25, maple[1])
    px(img, 11, 25, yellow[1])
    # Left side stretcher bar connecting front-left and back-left legs
    hline(img, 8, 10, 24, maple[0])
    hline(img, 8, 10, 25, red[1])
    hline(img, 8, 10, 26, maple[0])

    # Back-right leg
    rect(img, 35, 21, 37, 26, maple[0])
    vline(img, 36, 22, 25, maple[1])
    px(img, 36, 25, yellow[1])
    # Right side stretcher bar connecting front-right and back-right legs
    hline(img, 37, 39, 24, maple[0])
    hline(img, 37, 39, 25, maple[1])
    hline(img, 37, 39, 26, maple[0])

    # 3. Carved front red lacquered apron beneath seat (stepped arch opening)
    hline(img, 8, 39, 21, red[1])
    hline(img, 9, 20, 21, red[2])
    # Left & right decorative apron brackets
    hline(img, 8, 14, 22, red[1])
    hline(img, 8, 13, 23, maple[0])
    px(img, 14, 22, maple[0])
    hline(img, 33, 39, 22, maple[1])
    hline(img, 34, 39, 23, maple[0])
    px(img, 33, 22, maple[0])
    # Central arched underside outline of apron
    hline(img, 14, 33, 22, maple[0])

    # 4. Sturdy front legs with gold-painted foot caps
    # Front-left leg
    rect(img, 5, 21, 8, 29, maple[0])
    vline(img, 6, 21, 26, red[3])
    vline(img, 7, 21, 26, red[1])
    px(img, 6, 21, red[2])
    # Gold cap on front-left leg
    px(img, 6, 27, yellow[4])
    px(img, 7, 27, yellow[2])
    px(img, 6, 28, yellow[3])
    px(img, 7, 28, yellow[1])

    # Front-right leg
    rect(img, 39, 21, 42, 29, maple[0])
    vline(img, 40, 21, 26, red[2])
    vline(img, 41, 21, 26, maple[1])
    # Gold cap on front-right leg
    px(img, 40, 27, yellow[3])
    px(img, 41, 27, yellow[1])
    px(img, 40, 28, yellow[2])
    px(img, 41, 28, yellow[1])

    # 5. Red lacquered bench seat (top plane y=10..17, front rim y=18..20)
    # Outer dark lacquer outline
    hline(img, 4, 43, 10, maple[0])
    vline(img, 3, 11, 19, maple[0])
    vline(img, 44, 11, 19, maple[0])
    hline(img, 4, 43, 20, maple[0])

    # Top plane of seat: 3 lengthwise lacquered planks (seams at y=13 and y=16)
    for y in range(11, 18):
        for x in range(4, 44):
            if x < 14:
                c = red[4] if y in (11, 14, 17) else red[3]
            elif x < 33:
                c = red[3]
            elif x < 41:
                c = red[2]
            else:
                c = red[1]
            px(img, x, y, c)

    # Plank joinery grooves across top seat
    hline(img, 4, 24, 13, red[2])
    hline(img, 25, 43, 13, red[1])
    hline(img, 4, 24, 16, red[2])
    hline(img, 25, 43, 16, red[1])

    # Glossy top-left lacquer highlights on seat planks
    hline(img, 5, 11, 11, red[5])
    hline(img, 4, 7, 14, red[5])
    hline(img, 5, 9, 17, red[5])
    vline(img, 4, 11, 12, red[5])

    # Front vertical edge of bench seat slab (y=18..19)
    hline(img, 4, 16, 18, red[4])
    hline(img, 17, 34, 18, red[3])
    hline(img, 35, 43, 18, red[2])
    hline(img, 5, 10, 18, red[5])

    hline(img, 4, 22, 19, red[2])
    hline(img, 23, 38, 19, red[1])
    hline(img, 39, 43, 19, maple[1])

    # Gold-painted corner hardware fittings (kanagu) on bench seat ends
    px(img, 4, 18, yellow[4])
    px(img, 5, 18, yellow[3])
    px(img, 4, 19, yellow[3])
    px(img, 5, 19, yellow[2])
    px(img, 6, 18, yellow[2])

    px(img, 41, 18, yellow[2])
    px(img, 42, 18, yellow[3])
    px(img, 43, 18, yellow[2])
    px(img, 42, 19, yellow[2])
    px(img, 43, 19, yellow[1])

    # 6. Cast shadow of striker on red seat + two low gold cradle cleats on seat
    hline(img, 9, 41, 14, red[0])
    hline(img, 10, 41, 15, maple[1])
    hline(img, 33, 41, 15, red[0])

    # Low gold-painted cradle chocks resting on the bench seat under the striker
    for cx in (13, 30):
        rect(img, cx, 13, cx + 2, 15, yellow[0])
        px(img, cx, 14, yellow[4])
        px(img, cx + 1, 14, yellow[3])
        px(img, cx + 2, 14, yellow[2])

    # 7. Wooden bell clapper striker log (shumoku) resting across the bench seat
    # Main cylindrical hardwood beam (x=8..32, y=8..13)
    hline(img, 9, 32, 8, wood[0])
    hline(img, 9, 32, 13, wood[0])
    vline(img, 8, 9, 12, wood[0])

    hline(img, 9, 25, 9, cedar[5])
    hline(img, 26, 32, 9, cedar[4])
    hline(img, 10, 17, 9, cedar[6])

    hline(img, 9, 27, 10, cedar[4])
    hline(img, 28, 32, 10, cedar[3])
    # Subtle wood grain streaks
    hline(img, 14, 18, 10, cedar[5])
    hline(img, 25, 28, 10, wood[4])

    hline(img, 9, 26, 11, cedar[3])
    hline(img, 27, 32, 11, wood[4])
    hline(img, 15, 19, 11, wood[4])

    hline(img, 9, 32, 12, wood[2])
    hline(img, 9, 16, 12, cedar[1])

    # Left iron binding hoop near tail of striker (x=11..12)
    for ix in (11, 12):
        px(img, ix, 8, steel[0])
        px(img, ix, 9, steel[5] if ix == 11 else steel[4])
        px(img, ix, 10, steel[3])
        px(img, ix, 11, steel[2])
        px(img, ix, 12, steel[1])
        px(img, ix, 13, steel[0])

    # Slightly thicker cylindrical wooden striking ram head on the right (x=33..42, y=7..14)
    hline(img, 33, 41, 7, wood[0])
    hline(img, 33, 41, 14, wood[0])
    vline(img, 42, 8, 13, wood[0])

    # Iron reinforcing band around neck of striking head (x=33..34)
    for ix in (33, 34):
        px(img, ix, 7, steel[0])
        px(img, ix, 8, steel[5] if ix == 33 else steel[4])
        px(img, ix, 9, steel[4])
        px(img, ix, 10, steel[3])
        px(img, ix, 11, steel[2])
        px(img, ix, 12, steel[1])
        px(img, ix, 13, steel[1])
        px(img, ix, 14, steel[0])

    # Solid hardwood striking head body (x=35..39)
    hline(img, 35, 39, 8, cedar[5])
    px(img, 35, 8, cedar[6])
    hline(img, 35, 39, 9, cedar[4])
    hline(img, 35, 39, 10, cedar[4])
    px(img, 37, 10, cedar[5])
    hline(img, 35, 39, 11, cedar[3])
    hline(img, 35, 39, 12, wood[3])
    hline(img, 35, 39, 13, wood[2])

    # Flat circular end-grain striking face in 3/4 view (x=40..41, y=8..13)
    vline(img, 39, 8, 13, wood[3])
    vline(img, 40, 8, 13, cedar[5])
    vline(img, 41, 8, 13, cedar[4])
    px(img, 40, 8, cedar[6])
    px(img, 41, 13, wood[3])
    # Tree-ring heartwood pith in center of end-grain face
    px(img, 40, 10, wood[4])
    px(img, 41, 11, wood[3])

    # 8. Short braided hemp rope tied around the striker and hanging over seat front
    # Rope coils wrapped around the middle of the wooden striker (x=20..23, y=7..14)
    hline(img, 20, 23, 7, straw[0])
    vline(img, 19, 8, 13, straw[0])
    vline(img, 24, 8, 13, straw[0])
    # Two twisted rope turns
    px(img, 20, 8, cream[5])
    px(img, 21, 8, straw[4])
    px(img, 22, 8, cream[5])
    px(img, 23, 8, straw[4])

    px(img, 20, 9, straw[5])
    px(img, 21, 9, straw[2])
    px(img, 22, 9, straw[5])
    px(img, 23, 9, straw[3])

    px(img, 20, 10, straw[4])
    px(img, 21, 10, straw[3])
    px(img, 22, 10, straw[4])
    px(img, 23, 10, straw[2])

    px(img, 20, 11, straw[3])
    px(img, 21, 11, straw[1])
    px(img, 22, 11, straw[3])
    px(img, 23, 11, straw[1])

    # Chunky front knot (x=21..24, y=12..15)
    rect(img, 20, 12, 25, 15, straw[0])
    px(img, 21, 12, straw[5])
    px(img, 22, 12, cream[5])
    px(img, 23, 12, straw[4])
    px(img, 24, 12, straw[2])

    px(img, 21, 13, straw[4])
    px(img, 22, 13, straw[3])
    px(img, 23, 13, straw[5])
    px(img, 24, 13, straw[2])

    px(img, 21, 14, straw[2])
    px(img, 22, 14, straw[4])
    px(img, 23, 14, straw[3])
    px(img, 24, 14, straw[1])

    # Rope tail draping forward across front plank of seat (y=15..17)
    for ry, rx in ((15, 22), (16, 22), (17, 23)):
        px(img, rx - 1, ry, straw[0])
        px(img, rx, ry, straw[5] if ry % 2 == 1 else straw[4])
        px(img, rx + 1, ry, straw[3] if ry % 2 == 1 else straw[2])
        px(img, rx + 2, ry, straw[0])
        px(img, rx + 3, ry, red[0])

    # Rope hanging vertically down over the front rim and apron (y=18..22)
    for ry in range(18, 23):
        px(img, 22, ry, straw[0])
        px(img, 23, ry, cream[5] if ry % 2 == 0 else straw[4])
        px(img, 24, ry, straw[2] if ry % 2 == 0 else straw[3])
        px(img, 25, ry, straw[0])
        if ry <= 21:
            px(img, 26, ry, maple[0])

    # Tied hemp tassel tip dangling just below bench apron (y=23..25)
    hline(img, 22, 25, 23, straw[0])
    px(img, 23, 23, straw[4])
    px(img, 24, 23, straw[2])

    px(img, 21, 24, straw[0])
    px(img, 22, 24, straw[5])
    px(img, 23, 24, straw[3])
    px(img, 24, 24, straw[4])
    px(img, 25, 24, straw[0])

    hline(img, 22, 24, 25, straw[0])

    return img


def draw_rice_scoop_font():
    """32x32 square wooden measuring box (masu) standing on short corner feet,
    filled with turquoise water, with a long wooden ladle resting across its rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    teal = PAL["teal"]
    coolwhite = PAL["coolwhite"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the short corner feet
    rect(img, 3, 28, 9, 29, pave[0])
    hline(img, 4, 8, 30, pave[0])
    hline(img, 4, 7, 29, asph[0])

    rect(img, 18, 28, 24, 29, pave[0])
    hline(img, 19, 23, 30, pave[0])
    hline(img, 20, 23, 29, asph[0])

    # Subtle ambient ground shadow under the raised belly of the wooden box
    hline(img, 10, 17, 28, pave[0])

    # 2. Four short wooden corner feet (front pair + recessed back-foot hints)
    # Recessed back-left and back-right foot corners
    rect(img, 8, 26, 9, 27, wood[0])
    px(img, 8, 26, wood[1])
    rect(img, 18, 26, 19, 27, wood[0])
    px(img, 18, 26, wood[1])

    # Front-left short foot (x=4..7, y=26..28)
    rect(img, 4, 26, 7, 28, wood[0])
    vline(img, 5, 26, 27, cedar[3])
    vline(img, 6, 26, 27, wood[3])

    # Front-right short foot (x=20..23, y=26..28)
    rect(img, 20, 26, 23, 28, wood[0])
    vline(img, 21, 26, 27, wood[3])
    vline(img, 22, 26, 27, wood[1])

    # 3. Front face of square wooden measuring box (x=3..24, y=16..25)
    vline(img, 3, 16, 25, wood[0])
    vline(img, 24, 16, 25, wood[0])
    hline(img, 3, 24, 25, wood[0])

    # Warm cedar wood planks on front wall (top-left lit, right/bottom shaded)
    for y in range(16, 25):
        for x in range(4, 24):
            if x < 14:
                c = cedar[4] if y < 20 else cedar[3]
            elif x < 20:
                c = cedar[3] if y < 21 else cedar[2]
            else:
                c = cedar[2] if y < 21 else wood[3]
            px(img, x, y, c)

    # Horizontal plank joinery seam and natural cypress wood grain streaks
    hline(img, 6, 16, 17, cedar[5])
    hline(img, 10, 15, 18, cedar[5])
    hline(img, 6, 17, 20, cedar[2])
    hline(img, 18, 21, 20, wood[3])
    hline(img, 7, 13, 21, cedar[4])
    hline(img, 6, 21, 24, wood[3])
    hline(img, 17, 21, 24, wood[2])

    # Authentic masu interlocking box-joint (finger-joint) corners on front face
    for tab_y in (16, 17, 20, 21, 24):
        # Left corner end-grain tabs
        px(img, 4, tab_y, wood[4])
        px(img, 5, tab_y, wood[3])
        px(img, 6, tab_y, wood[2])
        # Right corner end-grain tabs
        px(img, 21, tab_y, wood[2])
        px(img, 22, tab_y, wood[2])
        px(img, 23, tab_y, wood[1])

    for finger_y in (18, 19, 22, 23):
        px(img, 6, finger_y, cedar[3])
        px(img, 21, finger_y, wood[3])

    # 4. Top plane of wooden measuring box: thick square rim + turquoise water (y=6..15)
    hline(img, 4, 23, 6, wood[0])
    vline(img, 3, 7, 15, wood[0])
    vline(img, 24, 7, 15, wood[0])

    # Back wooden rim top face (y=7)
    hline(img, 4, 16, 7, cedar[5])
    hline(img, 17, 23, 7, cedar[4])
    hline(img, 6, 12, 7, cedar[6])

    # Left wooden rim top face (x=4..5, y=7..14)
    rect(img, 4, 7, 5, 14, cedar[5])
    vline(img, 4, 8, 13, cedar[6])

    # Right wooden rim top face (x=22..23, y=7..14)
    rect(img, 22, 7, 23, 14, cedar[4])
    vline(img, 23, 8, 14, cedar[3])

    # Front wooden rim top face (y=14) and front-top edge bevel (y=15)
    hline(img, 4, 16, 14, cedar[5])
    hline(img, 17, 23, 14, cedar[4])
    hline(img, 4, 13, 15, cedar[6])
    hline(img, 14, 20, 15, cedar[5])
    hline(img, 21, 23, 15, cedar[3])

    # Corner box-joint seams on the 4 corners of the top wooden rim
    hline(img, 4, 5, 8, cedar[3])
    hline(img, 22, 23, 8, cedar[2])
    hline(img, 4, 5, 13, cedar[3])
    hline(img, 22, 23, 13, cedar[2])

    # Inner basin cavity (x=6..21, y=8..13)
    # 1px inner wooden back wall visible above the water surface
    hline(img, 6, 8, 8, wood[1])
    hline(img, 9, 15, 8, wood[2])
    hline(img, 16, 21, 8, cedar[2])

    # Turquoise water filling the box near the brim (x=6..21, y=9..13)
    for y in range(9, 14):
        for x in range(6, 22):
            if x == 6:
                c = teal[1] if y < 12 else teal[2]
            elif y == 9:
                c = teal[2]
            elif y in (10, 11):
                c = teal[3]
            elif y == 12:
                c = teal[4] if x > 8 else teal[3]
            else:
                c = teal[4]
            px(img, x, y, c)

    # Luminous water ripples and meniscus highlights
    hline(img, 14, 19, 12, teal[5])
    px(img, 16, 12, coolwhite[5])
    px(img, 17, 12, coolwhite[5])
    hline(img, 8, 11, 13, teal[5])
    px(img, 9, 13, coolwhite[5])
    hline(img, 18, 20, 13, teal[5])

    # 5. Cast shadow from the ladle onto the turquoise water and right wooden rim
    hline(img, 7, 13, 11, teal[1])
    hline(img, 8, 11, 11, teal[0])
    hline(img, 14, 21, 10, teal[1])
    hline(img, 22, 23, 11, cedar[1])

    # 6. Long wooden ladle (hishaku) resting across the rim (x=7..30, y=4..10)
    # Cylindrical wooden scoop cup on the left (x=7..13, y=4..10)
    hline(img, 8, 12, 4, straw[0])
    vline(img, 7, 5, 9, straw[0])
    vline(img, 13, 5, 9, straw[0])
    hline(img, 8, 12, 10, straw[0])

    # Open top mouth of the scoop cup with a glinting drop of turquoise water inside
    px(img, 8, 5, cream[5])
    hline(img, 9, 11, 5, straw[1])
    px(img, 12, 5, straw[3])

    px(img, 8, 6, cream[5])
    px(img, 9, 6, teal[3])
    px(img, 10, 6, teal[5])
    px(img, 11, 6, teal[4])
    px(img, 12, 6, straw[4])

    # Front upper rim lip of the ladle cup
    hline(img, 8, 10, 7, cream[5])
    hline(img, 11, 12, 7, straw[5])

    # Cylindrical outer wooden wall of the ladle cup (y=8..9)
    for cy in (8, 9):
        px(img, 8, cy, straw[5])
        px(img, 9, cy, straw[4])
        px(img, 10, cy, straw[4] if cy == 8 else straw[3])
        px(img, 11, cy, straw[3])
        px(img, 12, cy, straw[2])

    # Long slender wooden/bamboo handle extending right across rim (x=13..30)
    # Inner span over water (x=13..21, y=7..9)
    hline(img, 14, 21, 7, straw[0])
    hline(img, 13, 17, 8, cream[5])
    hline(img, 18, 20, 8, straw[5])
    px(img, 21, 8, straw[3])  # Bamboo node ring
    px(img, 13, 8, straw[2])  # Handle socket join at cup wall
    hline(img, 14, 21, 9, straw[0])

    # Outer span resting on right box rim and projecting past it (x=22..30, y=8..10)
    hline(img, 22, 29, 8, straw[0])
    hline(img, 22, 26, 9, straw[5])
    px(img, 27, 9, straw[2])  # Second bamboo node ring
    px(img, 28, 9, straw[4])
    px(img, 29, 9, straw[3])
    hline(img, 22, 29, 10, straw[0])
    vline(img, 30, 8, 10, straw[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-clapper-bench", (48, 32), draw_temple_clapper_bench()),
        ("fa-rice-scoop-font", (32, 32), draw_rice_scoop_font()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()