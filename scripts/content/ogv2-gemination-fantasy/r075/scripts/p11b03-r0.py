import os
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA = {
    name: [(*hex_to_rgb(h), 255) for h in shades]
    for name, shades in PALETTE.items()
}
ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def col(ramp, idx):
    return RAMP_RGBA[ramp][idx]


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def draw_buckle_bed():
    """
    fa-giants-upturned-buckle-bed (48x32):
    Long low camp cot in strict 3/4 top-down view with wooden frame,
    taut cream canvas bed, plain folded slate-blue wool blanket at left end,
    and oversized rectangular brass-buckled leather strap across center-right.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow under low cot and leg bases
    rect(img, 4, 24, 43, 28, col("asphalt", 1))
    rect(img, 2, 25, 45, 27, col("asphalt", 1))
    rect(img, 5, 25, 42, 27, col("asphalt", 0))
    for fx in (4, 20, 35):
        rect(img, fx, 27, fx + 8, 29, col("asphalt", 1))
        rect(img, fx + 1, 27, fx + 7, 28, col("asphalt", 0))

    # 2. Rear legs glimpsed beneath the cot frame for 3/4 depth
    for bx in (7, 23, 38):
        rect(img, bx, 19, bx + 2, 23, col("wood", 0))
        vline(img, bx + 1, 19, 22, col("wood", 1))

    # 3. Wooden cot frame: back horizontal pole + protruding pole ends
    hline(img, 2, 45, 5, col("wood", 0))
    hline(img, 2, 19, 6, col("wood", 6))
    hline(img, 20, 35, 6, col("wood", 5))
    hline(img, 36, 45, 6, col("wood", 4))
    hline(img, 2, 22, 7, col("wood", 4))
    hline(img, 23, 45, 7, col("wood", 3))
    hline(img, 2, 45, 8, col("wood", 0))
    # Left & right protruding back pole handles
    vline(img, 1, 6, 7, col("wood", 0))
    put(img, 2, 6, col("cedar", 5))
    put(img, 2, 7, col("wood", 4))
    vline(img, 46, 6, 7, col("wood", 0))
    put(img, 45, 6, col("wood", 3))
    put(img, 45, 7, col("wood", 2))

    # Left & right wooden spreader end-bars
    vline(img, 4, 6, 15, col("wood", 0))
    vline(img, 5, 6, 15, col("wood", 5))
    vline(img, 5, 7, 10, col("wood", 6))
    vline(img, 6, 6, 15, col("wood", 3))

    vline(img, 41, 6, 15, col("wood", 2))
    vline(img, 42, 6, 15, col("wood", 4))
    vline(img, 42, 12, 15, col("wood", 3))
    vline(img, 43, 6, 15, col("wood", 0))

    # Steel corner hinge brackets on back corners
    rect(img, 5, 6, 6, 7, col("steel", 2))
    put(img, 5, 6, col("steel", 5))
    put(img, 6, 7, col("steel", 0))
    rect(img, 41, 6, 42, 7, col("steel", 2))
    put(img, 42, 6, col("steel", 4))
    put(img, 41, 7, col("steel", 0))

    # 4. Taut cream canvas bed + stitched sleeve over back rail
    hline(img, 8, 39, 5, col("cream", 0))
    hline(img, 8, 25, 6, col("cream", 5))
    hline(img, 17, 23, 6, col("cream", 6))
    hline(img, 26, 39, 6, col("cream", 4))
    hline(img, 8, 39, 7, col("cream", 3))
    for sx in range(9, 39, 2):
        put(img, sx, 7, col("cream", 2))
    vline(img, 8, 5, 7, col("cream", 0))
    vline(img, 39, 5, 7, col("cream", 0))

    # Main top plane of stretched canvas (y=8..14)
    vline(img, 7, 8, 14, col("cream", 0))
    vline(img, 40, 8, 14, col("cream", 0))
    for y in range(8, 15):
        for x in range(8, 40):
            val = x + y * 2
            if val < 41:
                c = col("cream", 5)
            elif val < 53:
                c = col("cream", 4)
            else:
                c = col("cream", 3)
            put(img, x, y, c)

    # Top-left canvas sheen & taut tension creases
    hline(img, 18, 23, 8, col("cream", 6))
    hline(img, 18, 21, 9, col("cream", 6))
    for cx, cy in ((19, 11), (20, 12), (21, 12), (35, 9), (36, 10), (37, 11)):
        put(img, cx, cy, col("cream", 3))
    for cx, cy in ((19, 10), (20, 11), (35, 8), (36, 9)):
        put(img, cx, cy, col("cream", 5))

    # Stitched side hems & recessed crease behind front rail
    for y in range(8, 15):
        put(img, 8, y, col("cream", 3 if y % 2 == 0 else 4))
        put(img, 39, y, col("cream", 2 if y % 2 == 0 else 3))
    hline(img, 8, 39, 14, col("cream", 2))

    # 5. Front horizontal wooden rail + protruding pole ends + steel brackets
    hline(img, 2, 45, 15, col("wood", 0))
    hline(img, 8, 39, 15, col("cream", 0))
    hline(img, 2, 19, 16, col("wood", 6))
    hline(img, 20, 35, 16, col("wood", 5))
    hline(img, 36, 45, 16, col("wood", 4))
    hline(img, 2, 16, 17, col("wood", 5))
    hline(img, 17, 33, 17, col("wood", 4))
    hline(img, 34, 45, 17, col("wood", 3))
    hline(img, 2, 20, 18, col("wood", 3))
    hline(img, 21, 38, 18, col("wood", 2))
    hline(img, 39, 45, 18, col("wood", 1))
    # Subtle wood grain streaks on front rail
    hline(img, 18, 21, 17, col("wood", 3))
    hline(img, 35, 39, 17, col("wood", 2))
    hline(img, 19, 22, 18, col("wood", 4))
    hline(img, 2, 45, 19, col("wood", 0))

    # Front pole tips
    vline(img, 1, 16, 18, col("wood", 0))
    put(img, 2, 16, col("cedar", 5))
    put(img, 2, 17, col("wood", 5))
    put(img, 2, 18, col("wood", 3))
    vline(img, 46, 16, 18, col("wood", 0))
    put(img, 45, 16, col("wood", 3))
    put(img, 45, 17, col("wood", 2))
    put(img, 45, 18, col("wood", 1))

    # Front steel corner hinge brackets & canvas tacks
    rect(img, 5, 16, 6, 18, col("steel", 2))
    put(img, 5, 16, col("steel", 5))
    put(img, 6, 18, col("steel", 0))
    rect(img, 41, 16, 42, 18, col("steel", 2))
    put(img, 41, 16, col("steel", 4))
    put(img, 42, 18, col("steel", 0))
    for tx in (19, 36):
        put(img, tx, 16, col("steel", 4))

    # 6. Three low scissor-crossed wooden camp-cot leg assemblies
    for lx in (5, 21, 36):
        # Rear-slanting strut (\)
        for step in range(8):
            cx = lx + 1 + (step * 4) // 7
            cy = 20 + step
            put(img, cx - 1, cy, col("wood", 0))
            put(img, cx, cy, col("wood", 3 if step < 6 else 2))
            put(img, cx + 1, cy, col("wood", 0))
        put(img, lx + 5, 28, col("wood", 0))
        # Front-slanting lit strut (/)
        for step in range(8):
            cx = lx + 5 - (step * 4) // 7
            cy = 20 + step
            put(img, cx - 1, cy, col("wood", 0))
            put(img, cx, cy, col("wood", 5 if step < 5 else 4))
            put(img, cx + 1, cy, col("wood", 2 if step < 6 else 0))
        put(img, lx + 1, 28, col("wood", 0))
        # Center steel pivot pin
        put(img, lx + 3, 23, col("steel", 5))
        put(img, lx + 3, 24, col("steel", 1))

    # 7. Plain folded wool blanket at left end (slate-blue tile ramp; zero face features)
    vline(img, 17, 6, 14, col("cream", 1))
    vline(img, 18, 7, 14, col("cream", 2))
    vline(img, 17, 16, 18, col("wood", 1))

    rect(img, 7, 5, 16, 19, col("tile", 0))
    # Plain top plane of folded blanket
    rect(img, 8, 6, 15, 14, col("tile", 4))
    rect(img, 8, 6, 13, 10, col("tile", 5))
    hline(img, 8, 12, 6, col("tile", 6))
    vline(img, 8, 6, 10, col("tile", 6))
    vline(img, 15, 6, 14, col("tile", 3))
    hline(img, 8, 14, 14, col("tile", 5))
    # Front overhanging stacked fold layers
    hline(img, 8, 13, 15, col("tile", 4))
    hline(img, 14, 15, 15, col("tile", 3))
    hline(img, 8, 14, 16, col("tile", 1))
    put(img, 15, 16, col("tile", 0))
    hline(img, 8, 13, 17, col("tile", 4))
    hline(img, 14, 15, 17, col("tile", 3))
    hline(img, 8, 13, 18, col("tile", 2))
    hline(img, 14, 15, 18, col("tile", 1))

    # 8. Oversized brass-buckled leather strap cinching across center-right
    # Contact shadows cast onto canvas and front wooden rail
    vline(img, 32, 6, 8, col("cream", 1))
    vline(img, 34, 10, 14, col("cream", 1))
    vline(img, 34, 16, 18, col("wood", 1))

    # Upper leather strap wrapping from back rail into buckle
    rect(img, 25, 5, 31, 9, col("darkwood", 0))
    vline(img, 26, 6, 9, col("cha", 5))
    vline(img, 27, 6, 9, col("cha", 4))
    vline(img, 28, 6, 9, col("cha", 4))
    vline(img, 29, 6, 9, col("cha", 3))
    vline(img, 30, 6, 9, col("cha", 2))
    put(img, 26, 7, col("cha", 6))
    put(img, 30, 7, col("cha", 4))

    # Hanging leather strap tail below buckle with punched holes
    rect(img, 25, 17, 31, 21, col("darkwood", 0))
    vline(img, 26, 17, 21, col("cha", 4))
    vline(img, 27, 17, 21, col("cha", 3))
    vline(img, 28, 17, 21, col("cha", 3))
    vline(img, 29, 17, 21, col("cha", 2))
    vline(img, 30, 17, 21, col("cha", 1))
    # Tapered belt tip
    hline(img, 26, 30, 22, col("darkwood", 0))
    hline(img, 27, 29, 22, col("cha", 3))
    put(img, 29, 22, col("cha", 2))
    hline(img, 27, 29, 23, col("darkwood", 0))
    put(img, 28, 23, col("cha", 2))
    put(img, 28, 24, col("darkwood", 0))
    # Punched belt holes (single center column)
    put(img, 28, 19, col("darkwood", 0))
    put(img, 28, 20, col("cha", 4))
    put(img, 28, 21, col("darkwood", 0))

    # Big rectangular forged brass buckle (11x9 px: x=23..33, y=9..17)
    rect(img, 23, 9, 33, 17, col("yellow", 0))
    rect(img, 24, 10, 32, 16, col("yellow", 3))
    # Top bar highlights
    hline(img, 24, 28, 10, col("yellow", 5))
    hline(img, 29, 31, 10, col("yellow", 4))
    put(img, 32, 10, col("yellow", 3))
    hline(img, 24, 27, 11, col("yellow", 4))
    hline(img, 28, 31, 11, col("yellow", 3))
    put(img, 32, 11, col("yellow", 2))
    # Left & right bars
    vline(img, 24, 10, 14, col("yellow", 5))
    vline(img, 24, 15, 16, col("yellow", 4))
    vline(img, 25, 11, 15, col("yellow", 4))
    vline(img, 31, 11, 15, col("yellow", 2))
    vline(img, 32, 11, 16, col("yellow", 1))
    # Bottom bar bevel
    hline(img, 25, 30, 15, col("yellow", 3))
    hline(img, 24, 27, 16, col("yellow", 2))
    hline(img, 28, 32, 16, col("yellow", 1))
    # Inner buckle window showing dark leather & center brass prong
    rect(img, 26, 12, 30, 14, col("cha", 3))
    hline(img, 26, 30, 12, col("darkwood", 1))
    vline(img, 26, 13, 14, col("cha", 4))
    vline(img, 30, 13, 14, col("cha", 2))
    put(img, 28, 12, col("darkwood", 0))
    put(img, 28, 13, col("yellow", 5))
    put(img, 28, 14, col("yellow", 4))
    put(img, 28, 15, col("yellow", 5))

    return img


def draw_tin_pail(img, x0, y0, variant=0):
    """
    Draws a 6x11 px 3/4 top-down tin lunch pail with fitted lid, lid knob,
    wire bail handle, and cylindrical metallic sheen at (x0..x0+5, y0..y0+10).
    """
    hi_top = col("steel", 6 if variant != 2 else 5)
    hi_body = col("steel", 6 if variant != 2 else 5)
    mid_hi = col("steel", 5 if variant != 2 else 4)

    # Rounded top lid outline (y0)
    hline(img, x0 + 1, x0 + 4, y0, col("steel", 0))

    # 3/4 top lid plane (y0+1 .. y0+3)
    for dy in (1, 2, 3):
        put(img, x0, y0 + dy, col("steel", 0))
        put(img, x0 + 5, y0 + dy, col("steel", 0))

    put(img, x0 + 1, y0 + 1, hi_top)
    put(img, x0 + 2, y0 + 1, col("steel", 6))
    put(img, x0 + 3, y0 + 1, mid_hi)
    put(img, x0 + 4, y0 + 1, col("steel", 4))

    # Lid knob / top handle detail on y0+2
    put(img, x0 + 1, y0 + 2, mid_hi)
    put(img, x0 + 2, y0 + 2, col("steel", 1))
    put(img, x0 + 3, y0 + 2, col("steel", 6))
    put(img, x0 + 4, y0 + 2, col("steel", 3))

    # Bright front rim of overlapping lid (y0+3)
    put(img, x0 + 1, y0 + 3, hi_top)
    put(img, x0 + 2, y0 + 3, hi_top)
    put(img, x0 + 3, y0 + 3, mid_hi)
    put(img, x0 + 4, y0 + 3, col("steel", 3))

    # Stepped lid overhang shadow + tiny brass clasp (y0+4)
    put(img, x0, y0 + 4, col("steel", 0))
    put(img, x0 + 1, y0 + 4, col("steel", 3))
    put(img, x0 + 2, y0 + 4, col("steel", 4))
    put(img, x0 + 3, y0 + 4, col("yellow", 4) if variant != 1 else col("steel", 2))
    put(img, x0 + 4, y0 + 4, col("steel", 1))
    put(img, x0 + 5, y0 + 4, col("steel", 0))

    # Cylindrical tin body (y0+5 .. y0+9)
    for dy in range(5, 10):
        put(img, x0, y0 + dy, col("steel", 0))
        put(img, x0 + 1, y0 + dy, mid_hi)
        put(img, x0 + 2, y0 + dy, hi_body if dy < 9 else mid_hi)
        put(img, x0 + 3, y0 + dy, col("steel", 4 if dy < 9 else 3))
        put(img, x0 + 4, y0 + dy, col("steel", 2 if dy < 9 else 1))
        put(img, x0 + 5, y0 + dy, col("steel", 0))

    if variant == 1:
        # Subtle stamped tin seam band & brass clasp on middle variant
        put(img, x0 + 2, y0 + 5, col("yellow", 3))
        put(img, x0 + 1, y0 + 8, col("steel", 3))
        put(img, x0 + 2, y0 + 8, col("steel", 4))
        put(img, x0 + 3, y0 + 8, col("steel", 2))
    else:
        # Drooping wire bail handle arc across front with dark wood grip
        put(img, x0 + 1, y0 + 6, col("steel", 1))
        put(img, x0 + 2, y0 + 7, col("wood", 2))
        put(img, x0 + 3, y0 + 7, col("wood", 1))
        put(img, x0 + 4, y0 + 6, col("steel", 1))

    # Rounded bottom rim resting on wooden shelf (y0+10)
    hline(img, x0 + 1, x0 + 4, y0 + 10, col("steel", 0))


def draw_lunch_rack():
    """
    fa-dwarven-slate-lunch-rack (32x48):
    Wooden A-frame rack in strict 3/4 top-down view with two deep wooden shelves,
    each holding a row of 3 lidded tin lunch pails, and a small wood-framed
    slate board with white chalk marks hanging on the front lower rail.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow under splayed A-frame legs
    rect(img, 4, 40, 27, 45, col("asphalt", 1))
    rect(img, 2, 43, 29, 46, col("asphalt", 1))
    rect(img, 1, 44, 4, 45, col("asphalt", 0))
    rect(img, 27, 44, 30, 45, col("asphalt", 0))
    rect(img, 5, 41, 26, 44, col("asphalt", 0))
    rect(img, 4, 40, 7, 41, col("asphalt", 0))
    rect(img, 24, 40, 27, 41, col("asphalt", 0))

    # 2. Rear A-frame legs & side depth stretchers (receding in 3/4 view)
    hline(img, 6, 25, 35, col("wood", 0))
    hline(img, 6, 25, 36, col("wood", 2))
    hline(img, 6, 25, 37, col("wood", 0))

    # Left rear leg + side diagonal brace connecting rear to front leg
    rect(img, 5, 31, 7, 40, col("wood", 0))
    vline(img, 6, 31, 39, col("wood", 2))
    put(img, 4, 37, col("wood", 0))
    put(img, 4, 38, col("wood", 2))
    put(img, 4, 39, col("wood", 0))

    # Right rear leg + side diagonal brace
    rect(img, 24, 31, 26, 40, col("wood", 0))
    vline(img, 25, 31, 39, col("wood", 1))
    put(img, 27, 37, col("wood", 0))
    put(img, 27, 38, col("wood", 1))
    put(img, 27, 39, col("wood", 0))

    # 3. Top oak ridge beam & deep upper tray-shelf (3/4 top plane clearly visible)
    hline(img, 5, 26, 2, col("wood", 0))
    hline(img, 5, 18, 3, col("wood", 6))
    hline(img, 19, 26, 3, col("wood", 5))
    hline(img, 5, 16, 4, col("wood", 5))
    hline(img, 17, 26, 4, col("wood", 4))
    hline(img, 5, 26, 5, col("wood", 3))
    hline(img, 5, 26, 6, col("wood", 1))

    # Upper wooden shelf floor (x=6..25, y=7..15)
    rect(img, 6, 7, 25, 15, col("floorwood", 3))
    rect(img, 6, 10, 18, 15, col("floorwood", 4))
    hline(img, 6, 25, 7, col("wood", 1))
    hline(img, 6, 25, 15, col("wood", 1))

    # Row of 3 tin lunch pails on upper shelf (x=7..12, 13..18, 19..24; y=5..15)
    draw_tin_pail(img, 7, 5, variant=0)
    draw_tin_pail(img, 13, 5, variant=1)
    draw_tin_pail(img, 19, 5, variant=2)

    # Upper shelf front oak rail (y=16..18)
    hline(img, 5, 18, 16, col("wood", 5))
    hline(img, 19, 26, 16, col("wood", 4))
    hline(img, 5, 17, 17, col("wood", 3))
    hline(img, 18, 26, 17, col("wood", 2))
    hline(img, 5, 26, 18, col("wood", 0))

    # 4. Lower wider stepped wooden shelf (x=5..26, y=19..32)
    rect(img, 5, 19, 26, 29, col("floorwood", 3))
    rect(img, 5, 19, 26, 21, col("wood", 1))
    hline(img, 5, 26, 22, col("floorwood", 2))
    rect(img, 5, 25, 18, 29, col("floorwood", 4))
    hline(img, 5, 26, 29, col("wood", 1))

    # Row of 3 tin lunch pails on lower shelf (x=6..11, 13..18, 20..25; y=19..29)
    draw_tin_pail(img, 6, 19, variant=1)
    draw_tin_pail(img, 13, 19, variant=0)
    draw_tin_pail(img, 20, 19, variant=2)

    # Lower shelf front oak rail (y=30..32)
    hline(img, 4, 18, 30, col("wood", 5))
    hline(img, 19, 27, 30, col("wood", 4))
    hline(img, 4, 17, 31, col("wood", 3))
    hline(img, 18, 27, 31, col("wood", 2))
    hline(img, 4, 27, 32, col("wood", 0))

    # Front lower cross-stretcher bar behind bottom of hanging slate (y=38..40)
    hline(img, 4, 27, 38, col("wood", 0))
    hline(img, 4, 16, 39, col("wood", 4))
    hline(img, 17, 27, 39, col("wood", 3))
    put(img, 7, 39, col("wood", 1))
    put(img, 24, 39, col("wood", 1))
    hline(img, 4, 27, 40, col("wood", 0))

    # 5. Sturdy splayed foreground oak A-frame side timbers (4px wide, tapering outward)
    for y in range(2, 46):
        if y <= 14:
            lx, rx = 3, 25
        elif y <= 29:
            lx, rx = 2, 26
        else:
            lx, rx = 1, 27

        if y == 2:
            hline(img, lx, lx + 3, y, col("wood", 0))
            hline(img, rx, rx + 3, y, col("wood", 0))
        elif y == 3:
            # Top end-grain planes of the two A-frame side posts
            put(img, lx, y, col("wood", 0))
            put(img, lx + 1, y, col("cedar", 5))
            put(img, lx + 2, y, col("wood", 6))
            put(img, lx + 3, y, col("wood", 0))

            put(img, rx, y, col("wood", 0))
            put(img, rx + 1, y, col("wood", 5))
            put(img, rx + 2, y, col("wood", 4))
            put(img, rx + 3, y, col("wood", 0))
        elif y == 45:
            hline(img, lx, lx + 3, y, col("wood", 0))
            hline(img, rx, rx + 3, y, col("wood", 0))
        else:
            l_hi = col("wood", 6 if y < 18 else (5 if y < 34 else 4))
            l_sh = col("wood", 4 if y < 18 else (3 if y < 34 else 2))
            put(img, lx, y, col("wood", 0))
            put(img, lx + 1, y, l_hi)
            put(img, lx + 2, y, l_sh)
            put(img, lx + 3, y, col("wood", 0))

            r_hi = col("wood", 5 if y < 18 else (4 if y < 34 else 3))
            r_sh = col("wood", 3 if y < 18 else (2 if y < 34 else 1))
            put(img, rx, y, col("wood", 0))
            put(img, rx + 1, y, r_hi)
            put(img, rx + 2, y, r_sh)
            put(img, rx + 3, y, col("wood", 0))

    # Seal 1px outward step transitions & add steel joinery bolts on A-frame posts
    for sy, lx, rx in ((15, 3, 25), (30, 2, 26)):
        put(img, lx + 3, sy - 1, col("wood", 0))
        put(img, rx, sy - 1, col("wood", 0))
    for by, lx, rx in ((16, 2, 26), (30, 1, 27)):
        put(img, lx + 1, by, col("steel", 5))
        put(img, lx + 2, by, col("steel", 2))
        put(img, rx + 1, by, col("steel", 4))
        put(img, rx + 2, by, col("steel", 1))

    # 6. Small wood-framed slate board with chalk marks hanging on front (x=8..23, y=32..43)
    # Iron hanging loops attached to lower shelf front rail
    for hx, hi_idx in ((11, 5), (20, 4)):
        put(img, hx, 30, col("steel", 0))
        put(img, hx, 31, col("steel", hi_idx))
        put(img, hx, 32, col("steel", 3))

    # Outer frame outline & bevelled oak/cedar slate frame
    rect(img, 8, 32, 23, 43, col("darkwood", 0))
    put(img, 11, 32, col("steel", 4))
    put(img, 20, 32, col("steel", 3))

    hline(img, 9, 17, 33, col("cedar", 5))
    hline(img, 18, 22, 33, col("wood", 5))
    vline(img, 9, 33, 41, col("wood", 5))
    vline(img, 22, 34, 42, col("wood", 2))
    hline(img, 9, 17, 42, col("wood", 4))
    hline(img, 18, 22, 42, col("wood", 3))

    # Recessed dark blue-grey slate surface (x=10..21, y=34..41)
    rect(img, 10, 34, 21, 41, col("kawara", 1))
    hline(img, 10, 21, 34, col("kawara", 0))
    vline(img, 10, 34, 41, col("kawara", 0))
    rect(img, 11, 35, 16, 37, col("kawara", 2))
    put(img, 17, 38, col("kawara", 2))
    put(img, 14, 39, col("kawara", 2))

    # Crisp white chalk tally marks & menu lines
    for tx, shade in ((12, 6), (14, 5), (16, 6)):
        put(img, tx, 35, col("white", shade))
        put(img, tx, 36, col("coolwhite", 5))
        put(img, tx, 37, col("coolwhite", 4))
    hline(img, 18, 20, 36, col("coolwhite", 5))

    hline(img, 12, 15, 39, col("coolwhite", 5))
    put(img, 13, 40, col("coolwhite", 3))
    hline(img, 17, 19, 39, col("white", 6))
    put(img, 20, 40, col("coolwhite", 4))

    # Small white chalk stub resting on bottom wooden frame ledge
    put(img, 18, 42, col("white", 6))
    put(img, 19, 42, col("coolwhite", 4))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-upturned-buckle-bed", (48, 32), draw_buckle_bed()),
        ("fa-dwarven-slate-lunch-rack", (32, 48), draw_lunch_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()