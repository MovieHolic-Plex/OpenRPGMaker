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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, col)


def line_px(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(px, py, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def fill_poly(img, pts, fill_fn):
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    min_x, max_x = max(0, int(math.floor(min(xs)))), min(img.width - 1, int(math.ceil(max(xs))))
    min_y, max_y = max(0, int(math.floor(min(ys)))), min(img.height - 1, int(math.ceil(max(ys))))
    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            if point_in_poly(x + 0.5, y + 0.5, pts) or point_in_poly(x + 0.1, y + 0.1, pts):
                put(img, x, y, fill_fn(x, y))


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_paper_reams():
    """32x16: Three offset reams of cream paper on a low blue wrapper,
    broad red band crossing the top, rough pale edges stepping down the front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cr = PAL["cream"]
    bl = PAL["blue"]
    rd = PAL["red"]
    ink = PAL["ink"]
    pv = PAL["pavement"]
    wh = PAL["white"]

    # Soft opaque contact shadow under wrapper
    hline(img, 3, 28, 15, ink[0])
    put(img, 2, 15, pv[0])
    put(img, 29, 15, pv[0])
    hline(img, 2, 29, 14, ink[0])

    # Low blue wrapper sheet cradling the bottom ream (left & right folded flaps + front tray lip)
    # Left wrapper wing (x=1..5, y=9..14)
    fill_rect(img, 2, 9, 5, 13, bl[3])
    hline(img, 2, 4, 8, bl[0])
    vline(img, 1, 9, 13, bl[0])
    put(img, 2, 9, bl[5])
    put(img, 3, 9, bl[4])
    put(img, 2, 10, bl[4])
    put(img, 2, 13, bl[1])
    put(img, 2, 14, bl[0])

    # Right wrapper wing (x=26..30, y=10..14)
    fill_rect(img, 26, 10, 29, 13, bl[2])
    hline(img, 27, 29, 9, bl[0])
    vline(img, 30, 10, 13, bl[0])
    put(img, 28, 10, bl[4])
    put(img, 29, 10, bl[3])
    put(img, 29, 12, bl[1])
    put(img, 29, 13, bl[1])
    put(img, 29, 14, bl[0])

    # Bottom ream (Ream 1): x=3..26, exposed left top plane y=7..9, front stepped face y=10..12
    # Exposed left top ledge of bottom ream
    fill_rect(img, 4, 7, 7, 9, cr[5])
    hline(img, 4, 7, 6, cr[0])
    vline(img, 3, 7, 12, cr[0])
    put(img, 4, 7, cr[6])
    put(img, 5, 7, cr[6])
    put(img, 6, 9, cr[3])

    # Front stepped face of bottom ream (x=4..26, y=10..12)
    vline(img, 27, 10, 12, cr[0])
    for x in range(4, 27):
        # y=10: stepped forward crease with rough deckle highlights
        if x < 7:
            put(img, x, 10, cr[6] if x % 2 == 0 else cr[5])
        else:
            put(img, x, 10, cr[1] if x % 5 == 0 else (cr[5] if x < 19 else cr[4]))
        # y=11: rough pale paper edge striations
        deckle1 = [cr[6], cr[5], wh[6], cr[4], cr[6], cr[3], cr[5]]
        put(img, x, 11, deckle1[x % len(deckle1)] if x < 22 else cr[4 - (x % 2)])
        # y=12: lower sheets tucked into blue wrapper
        deckle2 = [cr[4], cr[5], cr[3], cr[6], cr[4], cr[2]]
        put(img, x, 12, deckle2[(x + 2) % len(deckle2)] if x < 23 else cr[3 - (x % 2)])

    # Middle ream (Ream 2): offset right (x=7..28), exposed right top plane y=4..7, front face y=8..9
    fill_rect(img, 25, 4, 27, 7, cr[4])
    hline(img, 25, 27, 3, cr[0])
    vline(img, 28, 4, 9, cr[0])
    vline(img, 6, 7, 9, cr[0])
    put(img, 26, 4, cr[5])
    put(img, 25, 5, cr[3])
    put(img, 25, 6, cr[2])
    put(img, 27, 7, cr[3])

    # Middle ream exposed front ledge & rough pale stepped edges (x=7..27, y=8..9)
    for x in range(7, 28):
        # y=8: 1px stepped ledge protruding forward below top ream
        if x <= 24:
            put(img, x, 8, cr[6] if (x % 3 != 0 and x < 20) else (cr[5] if x < 22 else cr[3]))
        else:
            put(img, x, 8, cr[5] if x == 26 else cr[4])
        # y=9: rough pale sheet layers + shadow crease above bottom ream
        mid_edge = [cr[5], cr[3], wh[6], cr[4], cr[6], cr[2], cr[5], cr[4]]
        put(img, x, 9, mid_edge[(x + 1) % len(mid_edge)] if x < 23 else cr[3 - (x % 2)])
    # Tuck shadow under middle ream onto bottom ream back crease
    for x in range(7, 26):
        if x % 4 == 1:
            put(img, x, 10, cr[2])

    # Top ream (Ream 3): offset slightly left (x=4..25), top plane y=1..5 (36% of height), front face y=6..7
    hline(img, 5, 24, 1, cr[0])
    vline(img, 4, 2, 7, cr[0])
    vline(img, 25, 2, 7, cr[0])

    # Fill top plane of top ream (x=5..24, y=2..5)
    for y in range(2, 6):
        for x in range(5, 25):
            if x < 11 and y <= 3:
                col = cr[6]
            elif x < 20 and y <= 4:
                col = cr[5]
            elif x >= 22:
                col = cr[4]
            else:
                col = cr[5]
            put(img, x, y, col)
    put(img, 5, 2, wh[6])
    put(img, 6, 2, wh[6])
    put(img, 7, 2, wh[6])

    # Top ream front rough pale edges (x=5..24, y=6..7)
    for x in range(5, 25):
        top_lip = [wh[6], cr[6], cr[5], cr[6], cr[4], cr[6]]
        put(img, x, 6, top_lip[x % len(top_lip)] if x < 21 else cr[4])
        top_sheets = [cr[4], cr[6], cr[3], cr[5], cr[2], cr[5], cr[4]]
        put(img, x, 7, top_sheets[(x + 3) % len(top_sheets)] if x < 21 else cr[3 - (x % 2)])
    # Cast shadow at base of top ream onto middle ream ledge
    put(img, 5, 8, cr[0])
    put(img, 6, 8, cr[0])
    for x in range(7, 25):
        if x % 4 == 2:
            put(img, x, 7, cr[1])

    # Broad red band crossing the top (x=11..16, y=1..5) and wrapping cleanly over front lip (y=6..7)
    hline(img, 11, 16, 1, rd[0])
    for y in range(2, 6):
        put(img, 11, y, rd[1] if y > 2 else rd[2])
        put(img, 12, y, rd[5] if y <= 3 else rd[4])
        put(img, 13, y, rd[4])
        put(img, 14, y, rd[3])
        put(img, 15, y, rd[3] if y <= 3 else rd[2])
        put(img, 16, y, rd[0])
        # Subtle contact shadow on cream paper to the right of the band
        put(img, 17, y, cr[4])
    # Front fold of broad red band over top ream front edge (y=6..7)
    put(img, 11, 6, rd[0])
    put(img, 12, 6, rd[4])
    put(img, 13, 6, rd[3])
    put(img, 14, 6, rd[3])
    put(img, 15, 6, rd[2])
    put(img, 16, 6, rd[0])

    put(img, 11, 7, rd[0])
    put(img, 12, 7, rd[2])
    put(img, 13, 7, rd[2])
    put(img, 14, 7, rd[1])
    put(img, 15, 7, rd[1])
    put(img, 16, 7, rd[0])

    # Front low blue wrapper lip overlapping the bottom edge (y=12..14, with small triangular corner folds at y=11)
    hline(img, 3, 28, 14, bl[0])
    for x in range(3, 29):
        # Front body of low blue wrapper at y=13
        if x < 10:
            put(img, x, 13, bl[3])
        elif x < 21:
            put(img, x, 13, bl[2])
        else:
            put(img, x, 13, bl[1])
    # Crisp top fold edge of low blue wrapper across front (y=12 on wings and base lip, dipping slightly in middle to show paper)
    for x in range(3, 10):
        put(img, x, 12, bl[4] if x < 8 else bl[3])
    for x in range(10, 22):
        put(img, x, 12, bl[3] if x < 16 else bl[2])
    for x in range(22, 29):
        put(img, x, 12, bl[3] if x < 25 else bl[2])
    # Folded wrapper corners rising 1px on left and right of front lip
    put(img, 4, 11, bl[5])
    put(img, 5, 11, bl[4])
    put(img, 6, 11, bl[0])
    put(img, 25, 11, bl[0])
    put(img, 26, 11, bl[3])
    put(img, 27, 11, bl[2])
    # Dark wrapper crease outline where paper meets blue wrapper
    hline(img, 7, 24, 12, bl[3])
    put(img, 10, 12, bl[4])
    put(img, 11, 12, bl[4])

    return img


def draw_brass_pull(img, cx_left, y_top, bright=False):
    """6px wide library brass label-holder with white index card insert & pull shadow."""
    yl = PAL["yellow"]
    cr = PAL["cream"]
    wd = PAL["wood"]
    c_hi = yl[5] if bright else yl[4]
    c_mid = yl[4] if bright else yl[3]
    c_dk = yl[2]
    # Top row of brass label frame + tiny white index label inside
    put(img, cx_left, y_top, c_hi)
    put(img, cx_left + 1, y_top, cr[6])
    put(img, cx_left + 2, y_top, cr[6])
    put(img, cx_left + 3, y_top, cr[5])
    put(img, cx_left + 4, y_top, cr[5])
    put(img, cx_left + 5, y_top, c_dk)
    # Bottom row of brass frame & handle lip
    put(img, cx_left, y_top + 1, yl[2])
    put(img, cx_left + 1, y_top + 1, c_mid)
    put(img, cx_left + 2, y_top + 1, yl[0])
    put(img, cx_left + 3, y_top + 1, yl[0])
    put(img, cx_left + 4, y_top + 1, c_dk)
    put(img, cx_left + 5, y_top + 1, wd[0])


def draw_closed_drawer(img, x0, x1, y0, top_shadow=False):
    """4px tall broad oak drawer from x0..x1 at y0..y0+3."""
    wd = PAL["wood"]
    cd = PAL["cedar"]
    for x in range(x0, x1 + 1):
        is_left = x < (x0 + x1) // 2
        if top_shadow:
            c0 = wd[1] if x > x0 + 3 else wd[2]
        else:
            c0 = cd[5] if is_left else wd[6]
        c1 = wd[6] if is_left else wd[5]
        c2 = wd[5] if is_left else wd[4]
        c3 = wd[3] if is_left else wd[2]
        put(img, x, y0, c0)
        put(img, x, y0 + 1, c1)
        put(img, x, y0 + 2, c2)
        put(img, x, y0 + 3, c3)
    # Vertical inner bevel edges of drawer front
    vline(img, x0, y0, y0 + 3, wd[3] if not top_shadow else wd[1])
    vline(img, x1, y0, y0 + 3, wd[2])
    draw_brass_pull(img, 13, y0 + 1, bright=False)


def draw_card_catalog():
    """32x48: Narrow oak cabinet, flat overhanging top, six broad drawers,
    one upper drawer pulled out to expose a row of upright ivory index cards."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    wh = PAL["white"]
    ink = PAL["ink"]
    pv = PAL["pavement"]
    yl = PAL["yellow"]

    # Contact shadow on floor (y=46..47)
    hline(img, 5, 27, 47, ink[0])
    put(img, 4, 47, pv[0])
    put(img, 28, 47, pv[0])
    hline(img, 6, 26, 46, ink[0])

    # Flat overhanging oak top plane: x=3..28, y=1..12 (12px deep ~27% of cabinet height)
    hline(img, 4, 27, 1, wd[0])
    vline(img, 3, 2, 14, wd[0])
    vline(img, 28, 2, 14, wd[0])

    for y in range(2, 13):
        for x in range(4, 28):
            if y == 2 and x < 24:
                col = cd[6]
            elif x == 4 and y < 12:
                col = cd[6]
            elif y == 12:
                col = cd[6] if x < 18 else cd[5]
            else:
                if x + y * 2 < 24:
                    col = cd[5]
                elif x > 23 or y > 10:
                    col = wd[5]
                else:
                    col = wd[6]
            put(img, x, y, col)

    # Subtle oak wood grain streaks across flat top
    hline(img, 7, 15, 4, wd[6])
    hline(img, 17, 24, 5, wd[5])
    hline(img, 6, 13, 7, wd[5])
    hline(img, 15, 25, 8, wd[5])
    hline(img, 9, 19, 10, wd[5])
    put(img, 14, 7, wd[4])
    put(img, 21, 8, wd[4])

    # Front overhanging lip thickness (y=13..14, x=3..28)
    for x in range(4, 28):
        put(img, x, 13, wd[5] if x < 17 else wd[4])
        put(img, x, 14, wd[0])

    # Narrow cabinet body: x=5..26, y=15..45 + sturdy corner legs y=45..47
    vline(img, 5, 15, 46, wd[0])
    vline(img, 26, 15, 46, wd[0])

    # Left and right oak frame stiles (x=6 and x=25)
    for y in range(15, 46):
        put(img, 6, y, wd[3] if y == 15 else wd[5])
        put(img, 25, y, wd[1] if y == 15 else wd[3])

    # Cabinet base rail & short corner legs (y=45..47)
    hline(img, 6, 25, 45, wd[3])
    hline(img, 9, 22, 46, wd[0])
    # Left foot (x=5..8, y=45..47)
    fill_rect(img, 6, 45, 7, 46, wd[4])
    vline(img, 8, 46, 46, wd[0])
    hline(img, 5, 8, 47, wd[0])
    # Right foot (x=23..26, y=45..47)
    fill_rect(img, 24, 45, 25, 46, wd[2])
    vline(img, 23, 46, 46, wd[0])
    hline(img, 23, 26, 47, wd[0])

    # Six broad drawers in x=7..24:
    # Drawer 1 (topmost, closed, shadowed at top under overhanging cornice): y=15..18
    draw_closed_drawer(img, 7, 24, 15, top_shadow=True)

    # Drawer 3 (closed, top edge receives cast shadow from pulled-out Drawer 2 above): y=27..30
    draw_closed_drawer(img, 7, 24, 27, top_shadow=True)
    hline(img, 7, 24, 31, wd[0])

    # Drawer 4 (closed): y=32..35
    draw_closed_drawer(img, 7, 24, 32, top_shadow=False)
    hline(img, 7, 24, 36, wd[0])

    # Drawer 5 (closed): y=37..40
    draw_closed_drawer(img, 7, 24, 37, top_shadow=False)
    hline(img, 7, 24, 41, wd[0])

    # Drawer 6 (bottom closed): y=42..45
    draw_closed_drawer(img, 7, 24, 42, top_shadow=False)
    hline(img, 6, 25, 46, wd[0])
    # Restore foot interiors after base line
    put(img, 6, 46, wd[4])
    put(img, 7, 46, wd[3])
    put(img, 24, 46, wd[2])
    put(img, 25, 46, wd[1])

    # Pulled-out Drawer 2 (upper drawer pulled forward!):
    # Dark interior recess at y=19..22, protruding wooden side walls at x=6..7 and x=24..25
    fill_rect(img, 7, 19, 24, 22, wd[0])
    # Protruding drawer box side rails (y=20..22)
    vline(img, 6, 20, 26, wd[0])
    vline(img, 7, 20, 22, cd[5])
    vline(img, 24, 20, 22, wd[4])
    vline(img, 25, 20, 26, wd[0])
    # Cast shadow on right cabinet stile beside pulled-out drawer
    vline(img, 26, 21, 27, wd[0])
    vline(img, 25, 27, 27, wd[1])

    # Row of upright ivory index cards standing across the broad open drawer (x=8..23, y=19..22)
    # Four distinct tabbed upright card groups standing side-by-side with layered secondary cards behind
    card_groups = [
        (8, 10, (8, 9)),     # Card stack 1, left index tab
        (12, 14, (13, 14)),  # Card stack 2, right index tab
        (16, 18, (16, 17)),  # Card stack 3, left index tab
        (20, 22, (21, 22)),  # Card stack 4, right index tab
    ]
    # Back card layers & small wooden tray dividers between card stacks
    for sep_x in (11, 15, 19, 23):
        put(img, sep_x, 19, wd[0])
        put(img, sep_x, 20, cr[2])
        put(img, sep_x, 21, cr[3])
        put(img, sep_x, 22, cr[1])

    for x_start, x_end, tab_xs in card_groups:
        for x in range(x_start, x_end + 1):
            # y=19: staggered index guide tabs poking up, with recessed back cards visible beside tabs
            if x in tab_xs:
                put(img, x, 19, yl[5] if x == 16 else wh[6])
            else:
                put(img, x, 19, cr[3])
            # y=20..22: bright upright ivory index card fronts with subtle ruled header dot
            put(img, x, 20, wh[6] if x < x_end else cr[6])
            put(img, x, 21, cr[4] if x == x_start + 1 else cr[6])
            put(img, x, 22, cr[5] if x < x_end else cr[4])

    # Protruding Drawer 2 front face (x=7..24, y=23..26, outlined at x=6, x=25, y=26)
    for x in range(7, 25):
        is_left = x < 16
        put(img, x, 23, cd[6] if is_left else cd[5])
        put(img, x, 24, wd[6] if is_left else wd[5])
        put(img, x, 25, wd[5] if is_left else wd[4])
        put(img, x, 26, wd[0])
    draw_brass_pull(img, 13, 24, bright=True)

    return img


def interp_y(p0, p1, x):
    x0, y0 = p0
    x1, y1 = p1
    if x1 == x0:
        return y0
    return int(round(y0 + (y1 - y0) * (x - x0) / (x1 - x0)))


def draw_book_front_edge(img, p_left, p_right, height, is_spine, spine_ramp, board_ramp, seed_offset=0):
    """Draw shallow-sloped front face of an atlas (either dark spine or thick cream page block)."""
    cr = PAL["cream"]
    wh = PAL["white"]
    yl = PAL["yellow"]
    rd = PAL["red"]

    x0 = min(p_left[0], p_right[0])
    x1 = max(p_left[0], p_right[0])
    for x in range(x0, x1 + 1):
        yt = interp_y(p_left, p_right, x)
        is_end = (x == x0 or x == x1)
        t = (x - x0) / max(1, (x1 - x0))
        if is_spine:
            # Dark spine with raised vertical bands & gilt accents
            rel_x = x - x0
            is_band = rel_x in (4, 10, 16) and not is_end
            is_band_shadow = rel_x in (5, 11, 17) and not is_end
            is_label = 7 <= rel_x <= 8 and seed_offset == 4
            for dy in range(height + 1):
                y = yt + dy
                if is_end or dy == height:
                    col = spine_ramp[0]
                elif dy == 0:
                    col = yl[4] if is_band else (spine_ramp[4] if t < 0.6 else spine_ramp[3])
                elif dy == 1:
                    if is_band:
                        col = yl[3]
                    elif is_label:
                        col = rd[3]
                    elif is_band_shadow:
                        col = spine_ramp[1]
                    else:
                        col = spine_ramp[3] if t < 0.55 else spine_ramp[2]
                elif dy == 2:
                    if is_band:
                        col = spine_ramp[3]
                    elif is_label:
                        col = rd[2]
                    elif is_band_shadow:
                        col = spine_ramp[0]
                    else:
                        col = spine_ramp[2] if t < 0.65 else spine_ramp[1]
                else:
                    col = yl[2] if is_band else spine_ramp[1]
                put(img, x, y, col)
        else:
            # Thick cream page block sandwiched between dark board rims
            for dy in range(height + 1):
                y = yt + dy
                if dy == 0:
                    col = board_ramp[0] if is_end else (board_ramp[3] if t < 0.5 else board_ramp[2])
                elif dy == height:
                    col = board_ramp[0]
                elif is_end:
                    col = cr[0]
                elif dy == 1:
                    # Shadowed upper page edge directly under top cover overhang
                    col = cr[4] if ((x + seed_offset) % 3 != 0 and t < 0.7) else cr[3]
                elif dy == 2:
                    # Bright middle cream page striations
                    pat = [wh[6], cr[6], cr[5], cr[6], cr[4], cr[5]]
                    col = pat[(x + seed_offset) % len(pat)] if t < 0.78 else cr[4]
                else:
                    # Lower layered pages
                    pat2 = [cr[5], cr[4], cr[6], cr[3], cr[5], cr[4]]
                    col = pat2[(x + seed_offset + 2) % len(pat2)] if t < 0.75 else cr[3]
                put(img, x, y, col)


def draw_book_side_edge(img, p_back, p_front, height, is_spine, spine_ramp, board_ramp, is_left_side):
    """Draw steep foreshortened side edge of an atlas (dx=+-3, dy=9)."""
    cr = PAL["cream"]
    yl = PAL["yellow"]

    quad = [
        p_back,
        p_front,
        (p_front[0], p_front[1] + height),
        (p_back[0], p_back[1] + height),
    ]
    xs = [p[0] for p in quad]
    ys = [p[1] for p in quad]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    for x in range(min_x, max_x + 1):
        # Compute top edge y along p_back -> p_front at column x
        if p_front[0] != p_back[0]:
            t_x = (x - p_back[0]) / (p_front[0] - p_back[0])
            t_x = max(0.0, min(1.0, t_x))
            yt = int(round(p_back[1] + (p_front[1] - p_back[1]) * t_x))
        else:
            yt = min(p_back[1], p_front[1])

        for dy in range(height + 1):
            y = yt + dy
            if y < min_y or y > max_y:
                continue
            is_outer_x = (x == min_x if is_left_side else x == max_x)
            if is_spine:
                is_gold = (y - min_y) in (3, 7) and not is_outer_x and 0 < dy < height
                if is_outer_x or dy == height:
                    col = spine_ramp[0]
                elif dy == 0:
                    col = spine_ramp[3] if is_left_side else spine_ramp[2]
                elif is_gold:
                    col = yl[3] if is_left_side else yl[2]
                elif dy <= 2:
                    col = spine_ramp[3] if is_left_side else spine_ramp[2]
                else:
                    col = spine_ramp[2] if is_left_side else spine_ramp[1]
                put(img, x, y, col)
            else:
                # Shaded right-facing thick cream page block
                if dy == 0:
                    col = board_ramp[0] if is_outer_x else board_ramp[2]
                elif dy == height:
                    col = board_ramp[0]
                elif is_outer_x:
                    col = cr[0]
                elif dy == 1:
                    col = cr[2]
                elif dy == 2:
                    col = cr[4] if (y % 2 == 0) else cr[3]
                else:
                    col = cr[3] if (y % 2 == 1) else cr[2]
                put(img, x, y, col)

    # Reinforce crisp top & bottom diagonal outlines of side face
    line_px(img, p_back[0], p_back[1], p_front[0], p_front[1], board_ramp[0] if not is_spine else spine_ramp[0])
    line_px(
        img,
        p_back[0],
        p_back[1] + height,
        p_front[0],
        p_front[1] + height,
        board_ramp[0] if not is_spine else spine_ramp[0],
    )


def draw_atlas_top_plane(img, bl, br, fr, fl, cover_ramp, cast_shadow_under=False):
    """Fill and self-outline a book's top cover polygon."""
    pts = [bl, br, fr, fl]
    fill_poly(
        img,
        pts,
        lambda x, y: (
            cover_ramp[1]
            if cast_shadow_under
            else (cover_ramp[4] if x + y < 18 else (cover_ramp[3] if x < 20 else cover_ramp[2]))
        ),
    )
    line_px(img, bl[0], bl[1], br[0], br[1], cover_ramp[0])
    line_px(img, br[0], br[1], fr[0], fr[1], cover_ramp[0])
    line_px(img, fr[0], fr[1], fl[0], fl[1], cover_ramp[0])
    line_px(img, fl[0], fl[1], bl[0], bl[1], cover_ramp[0])


def draw_atlas_stack():
    """32x32: Four enormous atlases lying directly on the floor at alternating angles,
    brass corners on the green top cover, thick cream page blocks interrupting dark spines."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pv = PAL["pavement"]
    gr = PAL["green"]
    md = PAL["midori"]
    yl = PAL["yellow"]
    dw = PAL["darkwood"]
    kr = PAL["kuro"]
    ch = PAL["cha"]
    br = PAL["brick"]
    nv = PAL["navy"]

    # Floor contact shadow hugging the base of Atlas 1 (no table/pedestal, directly on floor)
    shadow_pts = [(3, 21), (25, 19), (30, 28), (6, 30)]
    fill_poly(img, shadow_pts, lambda x, y: pv[0] if (x >= 29 or y >= 30 or x <= 3) else ink[0])
    hline(img, 6, 15, 30, ink[0])
    hline(img, 16, 25, 29, ink[0])
    hline(img, 24, 29, 28, ink[0])

    # --- ATLAS 1 (Bottom on floor, CCW tilt: dark spine on left, thick cream page block across front) ---
    a1_bl, a1_br, a1_fr, a1_fl = (3, 16), (25, 14), (28, 23), (6, 25)
    draw_atlas_top_plane(img, a1_bl, a1_br, a1_fr, a1_fl, br, cast_shadow_under=True)
    # Small brass corner glint on protruding front-right corner of Atlas 1
    put(img, 27, 22, yl[3])
    put(img, 27, 23, yl[2])
    draw_book_side_edge(img, a1_bl, a1_fl, 4, is_spine=True, spine_ramp=dw, board_ramp=br, is_left_side=True)
    draw_book_front_edge(img, a1_fl, a1_fr, 4, is_spine=False, spine_ramp=dw, board_ramp=br, seed_offset=1)

    # --- ATLAS 2 (2nd from bottom, CW tilt: dark spine across front, thick cream page block on right) ---
    a2_bl, a2_br, a2_fr, a2_fl = (6, 10), (27, 12), (24, 21), (3, 19)
    # Cast shadow from Atlas 2 onto Atlas 1's exposed edges
    line_px(img, 6, 25, 24, 26, dw[0])
    draw_atlas_top_plane(img, a2_bl, a2_br, a2_fr, a2_fl, nv, cast_shadow_under=True)
    # Peeking left cover highlight & brass corner on Atlas 2
    put(img, 4, 18, yl[4])
    put(img, 4, 19, yl[3])
    put(img, 5, 18, nv[3])
    draw_book_side_edge(img, a2_br, a2_fr, 4, is_spine=False, spine_ramp=kr, board_ramp=nv, is_left_side=False)
    draw_book_front_edge(img, a2_fl, a2_fr, 4, is_spine=True, spine_ramp=kr, board_ramp=nv, seed_offset=2)

    # --- ATLAS 3 (3rd from bottom, CCW tilt: dark spine on left, thick cream page block across front) ---
    # Its thick cream page block cuts right across the middle between Atlas 4's and Atlas 2's dark spines!
    a3_bl, a3_br, a3_fr, a3_fl = (4, 8), (25, 6), (28, 15), (7, 17)
    draw_atlas_top_plane(img, a3_bl, a3_br, a3_fr, a3_fl, ch, cast_shadow_under=True)
    put(img, 27, 14, yl[3])
    put(img, 27, 15, yl[2])
    put(img, 26, 14, ch[4])
    draw_book_side_edge(img, a3_bl, a3_fl, 4, is_spine=True, spine_ramp=ch, board_ramp=ch, is_left_side=True)
    draw_book_front_edge(img, a3_fl, a3_fr, 4, is_spine=False, spine_ramp=ch, board_ramp=ch, seed_offset=3)

    # --- ATLAS 4 (Topmost, CW tilt: rich green top cover with brass corners, dark spine front, cream pages right) ---
    a4_bl, a4_br, a4_fr, a4_fl = (7, 2), (27, 4), (24, 13), (4, 11)
    draw_book_side_edge(img, a4_br, a4_fr, 4, is_spine=False, spine_ramp=dw, board_ramp=gr, is_left_side=False)
    draw_book_front_edge(img, a4_fl, a4_fr, 4, is_spine=True, spine_ramp=dw, board_ramp=gr, seed_offset=4)

    # Fill rich green top cover of Atlas 4 (y=2..13 -> ~42% of object height)
    top_pts = [a4_bl, a4_br, a4_fr, a4_fl]

    def green_top_shader(x, y):
        d = (x - 7) + (y - 2) * 1.8
        if d < 7:
            return gr[4]
        elif d < 16:
            return gr[3]
        elif d < 25:
            return gr[2]
        else:
            return gr[1]

    fill_poly(img, top_pts, green_top_shader)

    # Subtle recessed blind-tooled rectangular border & gilt globe emblem in center of green cover
    line_px(img, 9, 4, 24, 5, gr[1])
    line_px(img, 7, 10, 22, 11, gr[3])
    # Embossed brass/gold globe medallion around (15..17, 7..8)
    put(img, 14, 7, gr[1])
    put(img, 15, 6, yl[3])
    put(img, 16, 6, yl[2])
    put(img, 15, 7, yl[5])
    put(img, 16, 7, yl[4])
    put(img, 17, 7, yl[3])
    put(img, 14, 8, yl[3])
    put(img, 15, 8, yl[4])
    put(img, 16, 8, yl[2])
    put(img, 17, 8, gr[1])
    put(img, 15, 9, gr[1])
    put(img, 16, 9, md[4])

    # Crisp green[0] self-outline around green top cover
    line_px(img, a4_bl[0], a4_bl[1], a4_br[0], a4_br[1], gr[0])
    line_px(img, a4_br[0], a4_br[1], a4_fr[0], a4_fr[1], gr[0])
    line_px(img, a4_fr[0], a4_fr[1], a4_fl[0], a4_fl[1], gr[0])
    line_px(img, a4_fl[0], a4_fl[1], a4_bl[0], a4_bl[1], gr[0])

    # Four gleaming triangular brass corner mounts fitted onto all 4 corners of the green top cover:
    # 1. Top-Left Brass Corner around (7, 2)
    for px_x, px_y, col in [
        (7, 2, yl[0]), (8, 2, yl[0]), (9, 2, yl[0]), (10, 2, yl[0]),
        (7, 3, yl[0]), (8, 3, yl[5]), (9, 3, yl[4]), (10, 3, yl[1]),
        (6, 4, yl[0]), (7, 4, yl[4]), (8, 4, yl[2]),
        (6, 5, yl[0]), (7, 5, yl[1]),
    ]:
        put(img, px_x, px_y, col)

    # 2. Top-Right Brass Corner around (27, 4)
    for px_x, px_y, col in [
        (24, 4, yl[0]), (25, 4, yl[0]), (26, 4, yl[0]), (27, 4, yl[0]),
        (24, 5, yl[1]), (25, 5, yl[4]), (26, 5, yl[3]), (27, 5, yl[0]),
        (25, 6, yl[2]), (26, 6, yl[3]), (27, 6, yl[0]),
        (26, 7, yl[1]),
    ]:
        put(img, px_x, px_y, col)

    # 3. Front-Left Brass Corner around (4, 11)
    for px_x, px_y, col in [
        (5, 8, yl[0]),
        (5, 9, yl[4]), (6, 9, yl[1]),
        (4, 10, yl[0]), (5, 10, yl[5]), (6, 10, yl[3]), (7, 10, yl[1]),
        (4, 11, yl[0]), (5, 11, yl[4]), (6, 11, yl[3]), (7, 11, yl[2]),
        (4, 12, yl[0]), (5, 12, yl[2]), (6, 12, yl[0]),
    ]:
        put(img, px_x, px_y, col)

    # 4. Front-Right Brass Corner around (24, 13)
    for px_x, px_y, col in [
        (24, 10, yl[1]), (25, 10, yl[0]),
        (23, 11, yl[2]), (24, 11, yl[3]), (25, 11, yl[0]),
        (21, 12, yl[1]), (22, 12, yl[4]), (23, 12, yl[3]), (24, 12, yl[0]),
        (21, 13, yl[0]), (22, 13, yl[3]), (23, 13, yl[2]), (24, 13, yl[0]),
        (23, 14, yl[1]), (24, 14, yl[0]),
    ]:
        put(img, px_x, px_y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-paper-reams", (32, 16), draw_paper_reams()),
        ("fa-library-card-catalog", (32, 48), draw_card_catalog()),
        ("fa-library-atlas-stack", (32, 32), draw_atlas_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()