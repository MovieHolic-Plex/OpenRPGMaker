import sys
import os
import math
import random
from pathlib import Path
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
VALID_RGB = {(r, g, b) for ramp in PAL.values() for (r, g, b, _) in ramp}
TRANSPARENT = (0, 0, 0, 0)


def C(ramp, idx):
    return PAL[ramp][idx]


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


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_ice_chair():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)

    # 1. Soft opaque contact shadows under twin runners (top-left light -> slight bottom-right shift)
    hline(img, 5, 10, 46, C("tile", 1))
    hline(img, 5, 10, 45, C("tile", 0))
    hline(img, 8, 11, 43, C("tile", 1))
    hline(img, 9, 12, 41, C("tile", 1))

    hline(img, 23, 28, 46, C("tile", 1))
    hline(img, 23, 28, 45, C("tile", 0))
    hline(img, 22, 25, 43, C("tile", 1))
    hline(img, 21, 24, 41, C("tile", 1))

    # 2. Rear runner blades & back blue legs (3/4 depth)
    # Rear iron tie bar
    hline(img, 10, 21, 36, C("steel", 0))
    hline(img, 10, 15, 37, C("steel", 3))
    hline(img, 16, 21, 37, C("steel", 2))
    hline(img, 10, 21, 38, C("steel", 0))

    # Back blue chair legs resting on rear of runners
    fill_rect(img, 9, 34, 11, 38, C("blue", 0))
    vline(img, 10, 34, 37, C("blue", 1))
    fill_rect(img, 20, 34, 22, 38, C("blue", 0))
    vline(img, 21, 34, 37, C("blue", 1))

    # Left iron runner blade receding back-right (from front x=4..8,y=44 to back x=8..10,y=38)
    runner_left_rows = [
        (38, 8, 10, [0, 3, 0]),
        (39, 8, 10, [0, 4, 0]),
        (40, 7, 9, [0, 4, 0]),
        (41, 7, 9, [0, 5, 0]),
        (42, 6, 8, [0, 5, 0]),
        (43, 5, 8, [0, 5, 4, 0]),
        (44, 4, 8, [0, 6, 5, 4, 0]),
        (45, 4, 8, [0, 0, 0, 0, 0]),
    ]
    for y, x0, x1, shades in runner_left_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            px(img, x, y, C("steel", shades[i]))

    # Right iron runner blade receding back-left (from front x=23..27,y=44 to back x=21..23,y=38)
    runner_right_rows = [
        (38, 21, 23, [0, 2, 0]),
        (39, 21, 23, [0, 3, 0]),
        (40, 22, 24, [0, 3, 0]),
        (41, 22, 24, [0, 4, 0]),
        (42, 23, 25, [0, 4, 0]),
        (43, 23, 26, [0, 3, 4, 0]),
        (44, 23, 27, [0, 4, 5, 3, 0]),
        (45, 23, 27, [0, 0, 0, 0, 0]),
    ]
    for y, x0, x1, shades in runner_right_rows:
        for i, x in enumerate(range(x0, x1 + 1)):
            px(img, x, y, C("steel", shades[i]))

    # Front iron cross-tie between twin runners
    hline(img, 8, 23, 41, C("steel", 0))
    hline(img, 8, 15, 42, C("steel", 5))
    hline(img, 16, 23, 42, C("steel", 3))
    hline(img, 8, 23, 43, C("steel", 0))

    # Upturned front iron scroll on left runner (x=2..6, y=36..43)
    left_scroll = {
        (3, 43): 0, (4, 43): 5, (5, 43): 4,
        (2, 42): 0, (3, 42): 5, (4, 42): 3, (5, 42): 0,
        (2, 41): 0, (3, 41): 6, (4, 41): 3, (5, 41): 0,
        (2, 40): 0, (3, 40): 6, (4, 40): 4, (5, 40): 0,
        (2, 39): 0, (3, 39): 6, (4, 39): 2,
        (2, 38): 0, (3, 38): 5, (4, 38): 0, (5, 38): 4, (6, 38): 0,
        (3, 37): 0, (4, 37): 6, (5, 37): 5, (6, 37): 0,
        (4, 36): 0, (5, 36): 0,
        (5, 39): 0,
    }
    for (x, y), s in left_scroll.items():
        px(img, x, y, C("steel", s))

    # Upturned front iron scroll on right runner (x=25..29, y=36..43)
    right_scroll = {
        (26, 43): 3, (27, 43): 4, (28, 43): 0,
        (26, 42): 0, (27, 42): 4, (28, 42): 3, (29, 42): 0,
        (26, 41): 0, (27, 41): 5, (28, 41): 3, (29, 41): 0,
        (26, 40): 0, (27, 40): 5, (28, 40): 3, (29, 40): 0,
        (27, 39): 4, (28, 39): 3, (29, 39): 0,
        (25, 38): 0, (26, 38): 3, (27, 38): 0, (28, 38): 4, (29, 38): 0,
        (25, 37): 0, (26, 37): 5, (27, 37): 4, (28, 37): 0,
        (26, 36): 0, (27, 36): 0,
        (26, 39): 0,
    }
    for (x, y), s in right_scroll.items():
        px(img, x, y, C("steel", s))

    # 3. Narrow blue chair lower frame, footrest & front legs
    # Blue footrest bar with visible 1px top plane
    hline(img, 9, 22, 36, C("blue", 0))
    hline(img, 9, 16, 37, C("blue", 5))
    hline(img, 17, 22, 37, C("blue", 4))
    hline(img, 9, 16, 38, C("blue", 3))
    hline(img, 17, 22, 38, C("blue", 2))
    hline(img, 9, 22, 39, C("blue", 0))

    # Front-left blue leg (x=7..9, y=31..42)
    for y in range(31, 43):
        px(img, 7, y, C("blue", 0))
        px(img, 8, y, C("blue", 4 if y < 39 else 3))
        px(img, 9, y, C("blue", 0))
    px(img, 8, 42, C("blue", 0))

    # Front-right blue leg (x=22..24, y=31..42)
    for y in range(31, 43):
        px(img, 22, y, C("blue", 0))
        px(img, 23, y, C("blue", 3 if y < 39 else 2))
        px(img, 24, y, C("blue", 0))
    px(img, 23, 42, C("blue", 0))

    # Blue front seat apron (x=7..24, y=31..35)
    hline(img, 8, 23, 31, C("blue", 0))
    hline(img, 8, 16, 32, C("blue", 4))
    hline(img, 17, 23, 32, C("blue", 3))
    hline(img, 8, 16, 33, C("blue", 3))
    hline(img, 17, 23, 33, C("blue", 2))
    hline(img, 10, 18, 33, C("blue", 4))
    hline(img, 8, 23, 34, C("blue", 1))
    hline(img, 9, 22, 35, C("blue", 0))
    vline(img, 7, 31, 34, C("blue", 0))
    vline(img, 24, 31, 34, C("blue", 0))

    # 4. Plump red padded seat (3/4 top plane y=19..27, rounded front face y=28..31)
    hline(img, 10, 21, 19, C("red", 0))
    hline(img, 10, 21, 20, C("red", 2))
    for y in range(21, 27):
        for x in range(10, 22):
            if x <= 16 and y <= 25:
                col = C("red", 4)
            else:
                col = C("red", 3)
            px(img, x, y, col)
    # Top-left plump cushion highlight
    hline(img, 11, 15, 21, C("red", 5))
    hline(img, 11, 14, 22, C("red", 5))
    # Two tufted upholstery dimples on top plane
    px(img, 13, 23, C("red", 1))
    px(img, 12, 23, C("red", 2))
    px(img, 13, 24, C("red", 5))
    px(img, 18, 23, C("red", 1))
    px(img, 17, 23, C("red", 2))
    px(img, 18, 24, C("red", 4))

    # Front roll & plump front bolster of red seat
    hline(img, 10, 16, 27, C("red", 5))
    hline(img, 17, 21, 27, C("red", 4))
    hline(img, 10, 16, 28, C("red", 4))
    hline(img, 17, 21, 28, C("red", 3))
    hline(img, 10, 15, 29, C("red", 3))
    hline(img, 16, 21, 29, C("red", 2))
    hline(img, 10, 21, 30, C("red", 1))
    hline(img, 10, 21, 31, C("red", 0))

    # 5. Narrow blue armrests flanking the red seat (3/4 top planes y=17..26, front knuckles y=27..31)
    # Left armrest (x=6..9)
    hline(img, 6, 9, 17, C("blue", 0))
    for y in range(18, 27):
        px(img, 6, y, C("blue", 0))
        px(img, 7, y, C("blue", 5))
        px(img, 8, y, C("blue", 4))
        px(img, 9, y, C("blue", 0))
    px(img, 7, 26, C("blue", 5))
    px(img, 8, 26, C("blue", 5))
    for y in (27, 28):
        px(img, 6, y, C("blue", 0))
        px(img, 7, y, C("blue", 3))
        px(img, 8, y, C("blue", 2))
        px(img, 9, y, C("blue", 0))
    px(img, 6, 29, C("blue", 0))
    for y in range(29, 32):
        px(img, 7, y, C("blue", 0))
        px(img, 8, y, C("blue", 3))
        px(img, 9, y, C("blue", 0))

    # Right armrest (x=22..25)
    hline(img, 22, 25, 17, C("blue", 0))
    for y in range(18, 27):
        px(img, 22, y, C("blue", 0))
        px(img, 23, y, C("blue", 4))
        px(img, 24, y, C("blue", 3))
        px(img, 25, y, C("blue", 0))
    px(img, 23, 26, C("blue", 4))
    px(img, 24, 26, C("blue", 4))
    for y in (27, 28):
        px(img, 22, y, C("blue", 0))
        px(img, 23, y, C("blue", 2))
        px(img, 24, y, C("blue", 1))
        px(img, 25, y, C("blue", 0))
    px(img, 25, 29, C("blue", 0))
    for y in range(29, 32):
        px(img, 22, y, C("blue", 0))
        px(img, 23, y, C("blue", 2))
        px(img, 24, y, C("blue", 0))

    # 6. Tall wooden back (x=8..23, y=6..19)
    # Left & right tall wooden back stiles
    for y in range(6, 19):
        px(img, 8, y, C("wood", 0))
        px(img, 9, y, C("wood", 6 if y < 12 else 5))
        px(img, 10, y, C("wood", 4))
        px(img, 11, y, C("wood", 0))

        px(img, 20, y, C("wood", 0))
        px(img, 21, y, C("wood", 4 if y < 13 else 3))
        px(img, 22, y, C("wood", 2))
        px(img, 23, y, C("wood", 0))

    # Backrest upper cross-rail (y=8..11) leaving a crisp open hand-grip slot at y=6..7
    hline(img, 11, 20, 8, C("wood", 0))
    hline(img, 11, 16, 9, C("wood", 6))
    hline(img, 17, 20, 9, C("wood", 5))
    hline(img, 11, 16, 10, C("wood", 4))
    hline(img, 17, 20, 10, C("wood", 3))
    hline(img, 11, 20, 11, C("wood", 0))

    # Central carved wooden back splat (x=14..17, y=11..19) with 2px open slots at x=12..13 and x=18..19
    for y in range(11, 19):
        px(img, 14, y, C("wood", 0))
        px(img, 15, y, C("wood", 5))
        px(img, 16, y, C("wood", 4))
        px(img, 17, y, C("wood", 0))
    px(img, 15, 14, C("wood", 6))
    px(img, 15, 15, C("wood", 6))
    px(img, 16, 16, C("wood", 3))

    # Lower back rail (y=18..19) meeting seat back
    hline(img, 11, 20, 18, C("wood", 0))
    hline(img, 9, 15, 19, C("wood", 4))
    hline(img, 16, 22, 19, C("wood", 3))
    px(img, 8, 19, C("wood", 0))
    px(img, 23, 19, C("wood", 0))

    # 7. Broad wooden push handle at top of back (x=3..28, y=1..7, visible 3/4 top plane y=2..4)
    hline(img, 5, 26, 1, C("wood", 0))
    px(img, 4, 2, C("wood", 0))
    px(img, 27, 2, C("wood", 0))
    # Top plane of broad push handle bar
    hline(img, 5, 17, 2, C("cedar", 5))
    hline(img, 18, 26, 2, C("wood", 6))
    px(img, 3, 3, C("wood", 0))
    hline(img, 4, 15, 3, C("cedar", 5))
    hline(img, 16, 24, 3, C("wood", 6))
    hline(img, 25, 27, 3, C("wood", 5))
    px(img, 28, 3, C("wood", 0))

    px(img, 3, 4, C("wood", 0))
    hline(img, 4, 16, 4, C("wood", 5))
    hline(img, 17, 27, 4, C("wood", 4))
    px(img, 28, 4, C("wood", 0))

    # Front thickness & curved outer grip ends of push handle
    px(img, 3, 5, C("wood", 0))
    hline(img, 4, 15, 5, C("wood", 4))
    hline(img, 16, 27, 5, C("wood", 3))
    px(img, 28, 5, C("wood", 0))

    # Bottom contour of handle bar + ergonomic rounded end grips (x=3..7 and x=24..28)
    hline(img, 8, 23, 6, C("wood", 0))
    # Re-open seamless wood joint into the two back posts at x=9..10 and x=21..22
    px(img, 9, 6, C("wood", 5))
    px(img, 10, 6, C("wood", 4))
    px(img, 21, 6, C("wood", 3))
    px(img, 22, 6, C("wood", 2))

    # Outer grip knobs
    px(img, 3, 6, C("wood", 0))
    hline(img, 4, 6, 6, C("wood", 3))
    px(img, 7, 6, C("wood", 0))
    hline(img, 4, 6, 7, C("wood", 0))

    px(img, 24, 6, C("wood", 0))
    hline(img, 25, 27, 6, C("wood", 2))
    px(img, 28, 6, C("wood", 0))
    hline(img, 25, 27, 7, C("wood", 0))

    return img


def draw_snow_bent_fir():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Soft opaque contact shadows under root/sweeping boughs and under dipping crown
    hline(img, 4, 16, 30, C("tile", 1))
    hline(img, 3, 17, 29, C("tile", 1))
    hline(img, 6, 15, 29, C("tile", 0))
    hline(img, 5, 15, 28, C("tile", 0))

    hline(img, 24, 29, 30, C("tile", 1))
    hline(img, 24, 30, 29, C("tile", 1))
    hline(img, 26, 29, 29, C("tile", 0))

    # 2. Young fir trunk base peek & inner bent arch bark
    for y in range(24, 29):
        px(img, 9, y, C("wood", 0))
        px(img, 10, y, C("wood", 4))
        px(img, 11, y, C("wood", 2))
        px(img, 12, y, C("wood", 1))
        px(img, 13, y, C("wood", 0))
    hline(img, 9, 13, 28, C("wood", 0))

    # Inner arch bent stem peek under the snow hollow
    hline(img, 15, 20, 14, C("wood", 2))
    hline(img, 15, 19, 15, C("wood", 1))
    hline(img, 15, 19, 16, C("wood", 0))

    # Helper to paint an outlined green fir bough layer from row spans
    def paint_bough(spans, lit_rows, bright_tips):
        coords = set()
        for y, x0, x1 in spans:
            for x in range(x0, x1 + 1):
                coords.add((x, y))
        for (x, y) in coords:
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                if (x + dx, y + dy) not in coords:
                    is_edge = True
                    break
            if is_edge:
                px(img, x, y, C("green", 0))
            else:
                if (x, y) in bright_tips:
                    px(img, x, y, C("green", 5))
                elif y in lit_rows and x < 12:
                    px(img, x, y, C("green", 4))
                elif (x, y - 1) not in coords or (x, y - 2) not in coords:
                    px(img, x, y, C("green", 3))
                elif (x, y + 1) not in coords or (x, y + 2) not in coords:
                    px(img, x, y, C("green", 1))
                else:
                    px(img, x, y, C("green", 2))

    # 3. Green lower boughs sweeping strongly to the left side (3 overlapping lush tiers)
    # Tier A (lowest sweeping skirt, y=22..28, sweeping left to x=2)
    bough_low = [
        (22, 6, 15),
        (23, 4, 16),
        (24, 2, 16),
        (25, 2, 15),
        (26, 3, 14),
        (27, 5, 11),
        (28, 6, 9),
    ]
    paint_bough(bough_low, {23, 24}, {(4, 24), (5, 24), (6, 23)})
    px(img, 12, 27, C("green", 0))
    px(img, 13, 26, C("green", 1))
    px(img, 4, 25, C("green", 4))
    px(img, 7, 25, C("green", 3))

    # Tier B (longest mid-lower bough sweeping all the way to x=1, y=17..23)
    bough_mid = [
        (17, 6, 16),
        (18, 4, 17),
        (19, 1, 16),
        (20, 1, 15),
        (21, 2, 14),
        (22, 4, 12),
        (23, 6, 9),
    ]
    paint_bough(bough_mid, {18, 19, 20}, {(3, 19), (4, 19), (5, 19), (6, 18), (7, 18)})
    px(img, 2, 20, C("green", 4))
    px(img, 11, 22, C("green", 0))
    px(img, 8, 21, C("green", 2))

    # Tier C (upper-lower bough emerging right from under the snow cap, sweeping left to x=2, y=13..18)
    bough_high = [
        (13, 5, 16),
        (14, 4, 16),
        (15, 2, 15),
        (16, 2, 14),
        (17, 4, 12),
        (18, 6, 10),
    ]
    paint_bough(bough_high, {15, 16}, {(4, 15), (5, 15), (6, 15)})
    hline(img, 9, 15, 14, C("green", 1))
    hline(img, 11, 14, 15, C("green", 1))

    # Inner arch shaded needle tufts under the bent trunk (x=15..23, y=13..18)
    arch_needles = [
        (13, 16, 22),
        (14, 17, 23),
        (15, 18, 23),
        (16, 19, 23),
        (17, 20, 24),
    ]
    paint_bough(arch_needles, set(), set())
    hline(img, 18, 21, 14, C("green", 1))
    hline(img, 19, 22, 15, C("green", 1))

    # 4. Pointed evergreen crown dipping steeply toward the ground on the right (x=21..30, y=17..28)
    crown_spans = [
        (17, 21, 27),
        (18, 21, 28),
        (19, 21, 29),
        (20, 22, 29),
        (21, 22, 30),
        (22, 23, 30),
        (23, 23, 30),
        (24, 24, 30),
        (25, 24, 29),
        (26, 25, 29),
        (27, 26, 28),
        (28, 27, 28),
    ]
    paint_bough(crown_spans, set(), set())
    px(img, 23, 20, C("green", 2))
    px(img, 24, 22, C("green", 2))
    px(img, 25, 24, C("green", 3))
    px(img, 26, 25, C("green", 4))
    px(img, 27, 25, C("green", 3))
    px(img, 28, 25, C("green", 2))
    px(img, 26, 26, C("green", 3))
    px(img, 27, 26, C("green", 4))
    px(img, 28, 26, C("green", 2))
    px(img, 27, 27, C("green", 3))
    px(img, 22, 22, C("green", 0))
    px(img, 24, 26, C("green", 0))

    # 5. ONE thick white snow cap bending almost double across the entire arch & upper crown
    snow_spans = [
        (2, [(10, 19)]),
        (3, [(8, 21)]),
        (4, [(6, 23)]),
        (5, [(5, 25)]),
        (6, [(5, 26)]),
        (7, [(4, 27)]),
        (8, [(4, 27)]),
        (9, [(4, 28)]),
        (10, [(4, 28)]),
        (11, [(4, 28)]),
        (12, [(4, 29)]),
        (13, [(5, 15), (19, 29)]),
        (14, [(6, 14), (20, 29)]),
        (15, [(8, 12), (21, 29)]),
        (16, [(21, 29)]),
        (17, [(22, 29)]),
        (18, [(22, 29)]),
        (19, [(23, 29)]),
        (20, [(23, 29)]),
        (21, [(24, 29)]),
        (22, [(25, 29)]),
        (23, [(26, 28)]),
        (24, [(27, 28)]),
    ]

    snow_coords = set()
    for y, segs in snow_spans:
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                snow_coords.add((x, y))

    for (x, y) in snow_coords:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in snow_coords:
                is_border = True
                break
        if is_border:
            px(img, x, y, C("coolwhite", 0))
        else:
            below_2 = (x, y + 2) not in snow_coords
            below_3 = (x, y + 3) not in snow_coords
            right_2 = (x + 2, y) not in snow_coords

            if below_2:
                px(img, x, y, C("coolwhite", 1))
            elif below_3 and y >= 11:
                px(img, x, y, C("coolwhite", 2))
            elif y <= 8 and 6 <= x <= 20 and not right_2:
                if y <= 6 and 8 <= x <= 17:
                    px(img, x, y, C("white", 6))
                else:
                    px(img, x, y, C("coolwhite", 5))
            elif y <= 11 and x <= 23 and not right_2:
                px(img, x, y, C("coolwhite", 5) if x <= 17 else C("coolwhite", 4))
            elif x >= 24 or y >= 17:
                if right_2 or y >= 20:
                    px(img, x, y, C("coolwhite", 2))
                else:
                    px(img, x, y, C("coolwhite", 3))
            else:
                px(img, x, y, C("coolwhite", 4))

    # Refine organic snow highlights & pillowy drift contours on the 3/4 top plane
    hline(img, 10, 17, 3, C("white", 6))
    hline(img, 8, 19, 4, C("white", 6))
    hline(img, 7, 18, 5, C("white", 6))
    hline(img, 6, 15, 6, C("white", 6))
    hline(img, 6, 12, 7, C("white", 6))
    hline(img, 18, 22, 6, C("coolwhite", 5))
    hline(img, 20, 24, 7, C("coolwhite", 5))
    hline(img, 22, 25, 8, C("coolwhite", 5))
    vline(img, 25, 9, 13, C("coolwhite", 4))
    vline(img, 26, 11, 16, C("coolwhite", 4))
    vline(img, 26, 17, 20, C("coolwhite", 3))
    px(img, 27, 21, C("coolwhite", 3))
    px(img, 27, 22, C("coolwhite", 2))
    px(img, 27, 23, C("coolwhite", 1))

    # Pillowy snow dimple highlight on left lobe
    hline(img, 6, 11, 9, C("coolwhite", 5))
    hline(img, 6, 10, 10, C("coolwhite", 4))
    hline(img, 7, 13, 12, C("coolwhite", 2))
    hline(img, 7, 13, 13, C("coolwhite", 1))

    return img


def draw_quilt_chest():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)

    # 1. Soft opaque contact shadow under freestanding legs & raised chest base
    hline(img, 4, 28, 46, C("pavement", 1))
    hline(img, 3, 29, 45, C("pavement", 1))
    hline(img, 4, 8, 45, C("pavement", 0))
    hline(img, 24, 28, 45, C("pavement", 0))
    hline(img, 8, 24, 44, C("pavement", 0))

    # 2. Upper 3/4 oak press frame: heavy bridge crossbeam & side top rails (y=6..14)
    # Visible 3/4 top plane of oak bridge frame (x=3..28, y=6..11)
    hline(img, 4, 27, 6, C("wood", 0))
    for y in range(7, 12):
        px(img, 3, y, C("wood", 0))
        for x in range(4, 28):
            if x <= 14 and y <= 9:
                col = C("wood", 6)
            elif x <= 21:
                col = C("wood", 5)
            else:
                col = C("wood", 4)
            px(img, x, y, col)
        px(img, 28, y, C("wood", 0))
    hline(img, 5, 11, 7, C("cedar", 5))
    hline(img, 6, 10, 8, C("cedar", 5))
    hline(img, 19, 25, 9, C("wood", 4))
    hline(img, 7, 24, 11, C("wood", 5))

    # Front face of heavy top oak crossbeam (x=3..28, y=12..14)
    hline(img, 4, 27, 12, C("wood", 3))
    hline(img, 4, 16, 12, C("wood", 4))
    for y in (12, 13):
        px(img, 3, y, C("wood", 0))
        px(img, 28, y, C("wood", 0))
    hline(img, 4, 15, 13, C("wood", 3))
    hline(img, 16, 27, 13, C("wood", 2))
    px(img, 5, 12, C("wood", 6))
    px(img, 26, 12, C("wood", 5))
    hline(img, 3, 28, 14, C("wood", 0))

    # 3. Oak pressing platen (upper press board) inside frame with deep 3/4 top plane (y=15..22)
    hline(img, 7, 24, 15, C("wood", 2))
    for y in range(16, 21):
        for x in range(7, 25):
            if x <= 15 and y >= 17:
                col = C("wood", 6) if y == 20 and x <= 12 else C("wood", 5)
            else:
                col = C("wood", 4)
            px(img, x, y, col)
    hline(img, 8, 11, 18, C("cedar", 5))
    hline(img, 19, 23, 18, C("wood", 3))

    # Front clamping edge of oak pressing platen (x=7..24, y=21..22)
    hline(img, 7, 16, 21, C("wood", 4))
    hline(img, 17, 24, 21, C("wood", 3))
    hline(img, 7, 24, 22, C("wood", 0))

    # Wooden thrust bearing collar on center of pressing platen (x=11..20, y=17..20)
    hline(img, 12, 19, 17, C("wood", 0))
    px(img, 11, 18, C("wood", 0))
    hline(img, 12, 16, 18, C("cedar", 5))
    hline(img, 17, 19, 18, C("wood", 5))
    px(img, 20, 18, C("wood", 0))
    px(img, 11, 19, C("wood", 0))
    hline(img, 12, 16, 19, C("wood", 4))
    hline(img, 17, 19, 19, C("wood", 2))
    px(img, 20, 19, C("wood", 0))
    hline(img, 12, 19, 20, C("wood", 0))

    # 4. Thick central oak screw, nut collar & turn-handle (y=1..18)
    lower_screw = [
        (14, 13, [0, 3, 2, 1, 1, 0]),
        (15, 12, [0, 7, 6, 5, 4, 3, 2, 0]),
        (16, 13, [0, 3, 2, 2, 1, 0]),
        (17, 12, [0, 7, 6, 5, 4, 3, 2, 0]),
        (18, 13, [0, 4, 3, 2, 1, 0]),
    ]
    for y, x0, shades in lower_screw:
        for i, s in enumerate(shades):
            col = C("cedar", 5) if s == 7 else C("wood", s)
            px(img, x0 + i, y, col)

    # Raised wooden nut collar on top plane of bridge beam (x=11..20, y=7..10)
    hline(img, 12, 19, 7, C("wood", 0))
    px(img, 11, 8, C("wood", 0))
    hline(img, 12, 16, 8, C("cedar", 5))
    hline(img, 17, 19, 8, C("wood", 5))
    px(img, 20, 8, C("wood", 0))
    px(img, 11, 9, C("wood", 0))
    hline(img, 12, 16, 9, C("wood", 4))
    hline(img, 17, 19, 9, C("wood", 3))
    px(img, 20, 9, C("wood", 0))
    hline(img, 12, 19, 10, C("wood", 1))

    # Upper threaded screw shaft above nut collar (y=5..8)
    upper_screw = [
        (5, 13, [0, 5, 4, 3, 2, 0]),
        (6, 12, [0, 7, 6, 5, 4, 3, 2, 0]),
        (7, 13, [0, 4, 3, 2, 1, 0]),
        (8, 13, [0, 6, 5, 4, 2, 0]),
    ]
    for y, x0, shades in upper_screw:
        for i, s in enumerate(shades):
            col = C("cedar", 5) if s == 7 else C("wood", s)
            px(img, x0 + i, y, col)

    # Horizontal turn-bar handle & thick screw head at top (x=5..26, y=1..5)
    hline(img, 6, 25, 2, C("wood", 0))
    px(img, 5, 3, C("wood", 0))
    px(img, 5, 4, C("wood", 0))
    hline(img, 6, 12, 3, C("cedar", 5))
    hline(img, 6, 12, 4, C("wood", 4))
    hline(img, 6, 12, 5, C("wood", 0))

    px(img, 26, 3, C("wood", 0))
    px(img, 26, 4, C("wood", 0))
    hline(img, 19, 25, 3, C("wood", 5))
    hline(img, 19, 25, 4, C("wood", 3))
    hline(img, 19, 25, 5, C("wood", 0))

    # Thick central screw hub cap overlapping handle center (x=12..19, y=1..5)
    hline(img, 13, 18, 1, C("wood", 0))
    px(img, 12, 2, C("wood", 0))
    hline(img, 13, 16, 2, C("cedar", 5))
    hline(img, 17, 18, 2, C("wood", 6))
    px(img, 19, 2, C("wood", 0))
    for y in (3, 4):
        px(img, 12, y, C("wood", 0))
        px(img, 13, y, C("cedar", 5) if y == 3 else C("wood", 5))
        px(img, 14, y, C("wood", 6) if y == 3 else C("wood", 5))
        px(img, 15, y, C("wood", 5) if y == 3 else C("wood", 4))
        px(img, 16, y, C("wood", 4))
        px(img, 17, y, C("wood", 3))
        px(img, 18, y, C("wood", 2))
        px(img, 19, y, C("wood", 0))
    hline(img, 13, 18, 5, C("wood", 0))

    # 5. Freestanding oak front uprights, lower press bed, drawer apron & legs (y=14..45)
    for y in range(14, 45):
        px(img, 3, y, C("wood", 0))
        px(img, 4, y, C("wood", 5 if y < 39 else 4))
        px(img, 5, y, C("wood", 4 if y < 39 else 3))
        px(img, 6, y, C("wood", 0))
    vline(img, 4, 16, 22, C("wood", 6))
    vline(img, 4, 28, 33, C("wood", 6))

    for y in range(14, 45):
        px(img, 25, y, C("wood", 0))
        px(img, 26, y, C("wood", 4 if y < 36 else 3))
        px(img, 27, y, C("wood", 2))
        px(img, 28, y, C("wood", 0))
    vline(img, 26, 16, 23, C("wood", 5))

    # Lower oak press bed ledge & freestanding chest drawer apron (y=38..43)
    hline(img, 4, 17, 38, C("wood", 6))
    hline(img, 18, 27, 38, C("wood", 5))
    hline(img, 4, 17, 39, C("wood", 4))
    hline(img, 18, 27, 39, C("wood", 3))
    hline(img, 7, 24, 40, C("wood", 0))

    # Recessed oak base drawer panel (x=7..24, y=41..42)
    hline(img, 7, 16, 41, C("wood", 4))
    hline(img, 17, 24, 41, C("wood", 3))
    hline(img, 7, 16, 42, C("wood", 3))
    hline(img, 17, 24, 42, C("wood", 2))
    px(img, 11, 41, C("steel", 5))
    px(img, 11, 42, C("steel", 0))
    px(img, 20, 41, C("steel", 4))
    px(img, 20, 42, C("steel", 0))
    hline(img, 7, 24, 43, C("wood", 0))

    # Stout freestanding oak feet (x=3..7 and x=24..28, y=43..45)
    px(img, 6, 43, C("wood", 3))
    px(img, 7, 43, C("wood", 0))
    px(img, 6, 44, C("wood", 2))
    px(img, 7, 44, C("wood", 0))
    hline(img, 3, 7, 45, C("wood", 0))

    px(img, 24, 43, C("wood", 0))
    px(img, 25, 43, C("wood", 2))
    px(img, 24, 44, C("wood", 0))
    px(img, 25, 44, C("wood", 1))
    hline(img, 24, 28, 45, C("wood", 0))

    # 6. Three plump folded edges of blue-and-cream quilts bulging between the front uprights (y=23..37)
    # --- Fold 1 (y=23..27): Blue-and-cream patchwork quilt ---
    def fold1_is_cream(x):
        return (11 <= x <= 13) or (18 <= x <= 20)

    for x in range(7, 25):
        ramp = "cream" if fold1_is_cream(x) else "blue"
        px(img, x, 23, C(ramp, 2 if x <= 16 else 1))
        px(img, x, 27, C(ramp, 0))

    for y, b_left, b_mid, b_right, c_left, c_mid, c_right in [
        (24, 5, 4, 3, 6, 5, 4),
        (25, 4, 3, 2, 5, 4, 3),
        (26, 2, 2, 1, 3, 2, 1),
    ]:
        px(img, 5, y, C("blue", 0))
        px(img, 26, y, C("blue", 0))
        for x in range(6, 26):
            is_c = fold1_is_cream(x)
            if x <= 15:
                shade = c_left if is_c else b_left
            elif x <= 21:
                shade = c_mid if is_c else b_mid
            else:
                shade = c_right if is_c else b_right
            px(img, x, y, C("cream" if is_c else "blue", shade))
    px(img, 8, 25, C("blue", 2))
    px(img, 12, 25, C("cream", 3))
    px(img, 15, 25, C("blue", 2))
    px(img, 19, 25, C("cream", 2))
    px(img, 23, 25, C("blue", 1))

    # --- Fold 2 (y=28..32): Plump cream quilt with blue quilted bands ---
    def fold2_is_blue(x):
        return (9 <= x <= 10) or (15 <= x <= 16) or (21 <= x <= 22)

    for x in range(7, 25):
        is_b = fold2_is_blue(x)
        ramp = "blue" if is_b else "cream"
        px(img, x, 28, C(ramp, 2 if is_b else (3 if x <= 16 else 2)))
        px(img, x, 32, C(ramp, 0))

    for y, c_left, c_mid, c_right, b_left, b_mid, b_right in [
        (29, 6, 5, 4, 5, 4, 3),
        (30, 5, 4, 3, 4, 3, 2),
        (31, 2, 2, 1, 2, 1, 1),
    ]:
        px(img, 5, y, C("cream", 0))
        px(img, 26, y, C("cream", 0))
        for x in range(6, 26):
            is_b = fold2_is_blue(x)
            if x <= 15:
                shade = b_left if is_b else c_left
            elif x <= 21:
                shade = b_mid if is_b else c_mid
            else:
                shade = b_right if is_b else c_right
            px(img, x, y, C("blue" if is_b else "cream", shade))
    px(img, 7, 30, C("cream", 3))
    px(img, 12, 30, C("cream", 3))
    px(img, 18, 30, C("cream", 2))
    px(img, 24, 30, C("cream", 2))

    # --- Fold 3 (y=33..37): Deep blue quilt with cream patchwork diamonds ---
    def fold3_is_cream(x, y):
        if y == 35:
            return x in (8, 9, 13, 14, 18, 19, 23)
        if y in (34, 36):
            return x in (9, 14, 19, 23)
        return False

    for x in range(7, 25):
        px(img, x, 33, C("blue", 2 if x <= 16 else 1))
        px(img, x, 37, C("blue", 0))

    for y, b_left, b_mid, b_right, c_left, c_mid, c_right in [
        (34, 5, 4, 3, 6, 5, 4),
        (35, 4, 3, 2, 5, 4, 3),
        (36, 2, 1, 1, 3, 2, 1),
    ]:
        px(img, 5, y, C("blue", 0))
        px(img, 26, y, C("blue", 0))
        for x in range(6, 26):
            is_c = fold3_is_cream(x, y)
            if x <= 15:
                shade = c_left if is_c else b_left
            elif x <= 21:
                shade = c_mid if is_c else b_mid
            else:
                shade = c_right if is_c else b_right
            px(img, x, y, C("cream" if is_c else "blue", shade))
    px(img, 11, 35, C("blue", 2))
    px(img, 16, 35, C("blue", 2))
    px(img, 21, 35, C("blue", 1))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-winter-ice-chair", (32, 48), draw_ice_chair()),
        ("fa-winter-snow-bent-fir", (32, 32), draw_snow_bent_fir()),
        ("fa-winter-quilt-chest", (32, 48), draw_quilt_chest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()