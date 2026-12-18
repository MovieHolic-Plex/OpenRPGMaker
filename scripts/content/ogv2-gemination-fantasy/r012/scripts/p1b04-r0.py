import sys
import os
import math
import random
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
VALID_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(max(0, y0), min(img.height, y1 + 1)):
        for x in range(max(0, x0), min(img.width, x1 + 1)):
            img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    rect(img, min(x0, x1), y, max(x0, x1), y, col)


def vline(img, x, y0, y1, col):
    rect(img, x, min(y0, y1), x, max(y0, y1), col)


def validate_image(img, name):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_book_on_shelf(img, x, w, top_y, bot_y, ramp, band_col=None):
    """Draws a 3/4 view book sitting in a sloping tray with top thickness and front spine."""
    c_out = ramp[0]
    c_shd = ramp[1]
    c_mid = ramp[2]
    c_lit = ramp[3]
    c_hi = ramp[4]
    pg_dark = PAL["cream"][2]
    pg_mid = PAL["cream"][4]
    pg_hi = PAL["cream"][6]

    # Top plane (receding book top & page block, 3px deep)
    tp_y0 = top_y - 3
    hline(img, x, x + w - 1, tp_y0, c_out)
    px(img, x, tp_y0 + 1, c_out)
    px(img, x, tp_y0 + 2, c_out)
    px(img, x + w - 1, tp_y0 + 1, c_out)
    px(img, x + w - 1, tp_y0 + 2, c_out)
    if w >= 3:
        for xx in range(x + 1, x + w - 1):
            px(img, xx, tp_y0 + 1, pg_hi if xx == x + 1 else pg_mid)
            px(img, xx, tp_y0 + 2, pg_dark)
    elif w == 2:
        px(img, x + 1, tp_y0 + 1, pg_mid)
        px(img, x + 1, tp_y0 + 2, pg_dark)

    # Top spine crown edge
    hline(img, x, x + w - 1, top_y, c_hi if w <= 2 else c_out)
    if w >= 3:
        hline(img, x + 1, x + w - 2, top_y, c_hi)

    # Front spine body
    for y in range(top_y + 1, bot_y):
        for xx in range(x, x + w):
            if xx == x and w >= 3:
                col = c_lit
            elif xx == x + w - 1:
                col = c_out
            elif xx == x + 1 and w >= 4:
                col = c_hi if y < top_y + 3 else c_lit
            elif xx == x + w - 2 and w >= 4:
                col = c_shd
            else:
                col = c_mid if y < (top_y + bot_y) // 2 else c_shd
            if w == 2:
                col = c_lit if xx == x else c_out
            px(img, xx, y, col)

    # Decorative label/foil band on spine
    if band_col is not None and (bot_y - top_y) >= 6:
        by = top_y + 2
        bx0 = x if w == 2 else x + 1
        bx1 = x if w == 2 else x + w - 2
        hline(img, bx0, bx1, by, band_col)
        if (bot_y - top_y) >= 8 and by + 3 < bot_y - 1:
            hline(img, bx0, bx1, by + 3, band_col)

    hline(img, x, x + w - 1, bot_y, c_out)


def make_book_truck():
    """fa-library-book-truck: 48x32 px"""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    oak = PAL["cedar"]
    wd = PAL["wood"]
    kr = PAL["kuro"]
    st = PAL["steel"]
    shd = PAL["ink"][0]
    shd2 = PAL["pavement"][0]

    # Contact shadow on floor (opaque dark shades)
    hline(img, 5, 43, 29, shd2)
    hline(img, 6, 42, 30, shd)
    hline(img, 8, 14, 31, shd)
    hline(img, 34, 40, 31, shd)

    # Back wheels (partially visible depth cue behind base)
    for wx in (13, 35):
        rect(img, wx, 26, wx + 3, 28, kr[0])
        rect(img, wx + 1, 26, wx + 2, 27, kr[2])

    # High push handle on left end (curved oak handle + steel brackets in 3/4 view)
    # Far post (upper-right offset for 3/4 depth)
    vline(img, 7, 3, 10, oak[0])
    vline(img, 8, 3, 10, oak[3])
    vline(img, 9, 3, 10, oak[0])
    # Crossbar connecting near post (x=3..5, y=5) to far post (x=7..9, y=2)
    hline(img, 4, 8, 2, oak[0])
    hline(img, 3, 8, 3, oak[5])
    px(img, 3, 3, oak[0])
    px(img, 9, 3, oak[0])
    hline(img, 3, 7, 4, oak[4])
    hline(img, 3, 6, 5, oak[2])
    # Near handle post & bracket joining left gable
    rect(img, 2, 4, 5, 13, oak[0])
    vline(img, 3, 4, 12, oak[5])
    vline(img, 4, 5, 12, oak[3])
    # Steel handle collar bolts
    rect(img, 3, 9, 5, 10, st[2])
    px(img, 3, 9, st[5])
    rect(img, 7, 7, 9, 8, st[1])
    px(img, 8, 7, st[4])

    # Main Oak Cart Body (3/4 top-down: visible top rails, recessed upper sloped tray, front face)
    # Left end panel (top thickness + side edge)
    rect(img, 5, 6, 9, 25, oak[0])
    rect(img, 6, 7, 8, 9, oak[5])   # Top edge of left gable
    px(img, 6, 7, oak[6])
    rect(img, 6, 10, 8, 24, oak[4]) # Left side lit face
    vline(img, 8, 10, 24, oak[2])

    # Back top rail of the book truck (y=5..8, x=9..42)
    hline(img, 9, 42, 5, oak[0])
    hline(img, 9, 42, 6, oak[6])
    hline(img, 9, 42, 7, oak[4])
    hline(img, 9, 42, 8, oak[1])

    # Sloping upper oak tray interior (recessed dark oak cavity before books go in)
    rect(img, 9, 9, 41, 16, wd[1])
    hline(img, 9, 41, 9, wd[3])
    hline(img, 9, 41, 10, wd[2])

    # Stepped row of upright colored books in upper sloping tray!
    # Varied heights and rich palette bookbinding ramps
    upper_books = [
        (10, 3, 7, PAL["red"], PAL["yellow"][4]),
        (13, 3, 6, PAL["blue"], PAL["cream"][5]),
        (16, 2, 8, PAL["green"], None),
        (18, 4, 5, PAL["cha"], PAL["yellow"][4]),
        (22, 3, 7, PAL["navy"], PAL["coolwhite"][4]),
        (25, 2, 9, PAL["yellow"], PAL["red"][2]),
        (27, 3, 6, PAL["teal"], PAL["yellow"][4]),
        (30, 3, 8, PAL["maple"], PAL["cream"][5]),
        (33, 4, 6, PAL["kawara"], PAL["yellow"][4]),
        (37, 2, 7, PAL["aka"], None),
        (39, 3, 9, PAL["midori"], PAL["cream"][4]),
    ]
    for bx, bw, btop, bramp, bband in upper_books:
        draw_book_on_shelf(img, bx, bw, btop, 15, bramp, bband)

    # Upper tray front lip / middle shelf divider (3/4 top bevel + front face, y=15..18)
    hline(img, 8, 42, 15, oak[0])
    hline(img, 8, 42, 16, oak[6])  # Top plane of middle divider lip
    hline(img, 8, 42, 17, oak[4])  # Front face of middle shelf
    hline(img, 9, 41, 17, oak[3])
    hline(img, 8, 42, 18, wd[0])   # Underside shadow over lower tray

    # Lower sloping oak tray interior (y=19..24)
    rect(img, 9, 19, 41, 24, wd[1])
    hline(img, 9, 41, 19, wd[0])

    # Lower shelf upright books (tucked into lower sloping tray, stepped tops visible under shadow)
    lower_books = [
        (10, 3, 19, PAL["navy"], PAL["yellow"][3]),
        (13, 4, 20, PAL["brick"], PAL["cream"][4]),
        (17, 3, 19, PAL["midori"], None),
        (20, 3, 20, PAL["yellow"], PAL["cha"][2]),
        (23, 4, 19, PAL["red"], PAL["yellow"][4]),
        (27, 3, 19, PAL["blue"], None),
        (30, 3, 20, PAL["cha"], PAL["cream"][4]),
        (33, 3, 19, PAL["teal"], None),
        (36, 3, 20, PAL["pink"], PAL["cream"][5]),
        (39, 3, 19, PAL["kawara"], None),
    ]
    for bx, bw, btop, bramp, bband in lower_books:
        c0, c1, c2, c3 = bramp[0], bramp[1], bramp[2], bramp[3]
        hline(img, bx, bx + bw - 1, btop, c0)
        for yy in range(btop + 1, 24):
            for xx in range(bx, bx + bw):
                if xx == bx + bw - 1:
                    col = c0
                elif xx == bx:
                    col = c3 if yy > 19 else c2
                else:
                    col = c2 if yy > 19 else c1
                px(img, xx, yy, col)
        if bband and 21 < 24:
            hline(img, bx, bx + bw - 2, 21, bband)

    # Bottom oak tray lip & heavy base skirt (y=24..26)
    hline(img, 6, 43, 24, oak[0])
    hline(img, 6, 43, 25, oak[5])  # Sloped tray front ledge top
    hline(img, 6, 43, 26, oak[3])  # Base front face
    hline(img, 6, 44, 27, wd[0])   # Bottom oak outline

    # Right end oak gable panel (3/4 right end showing thickness & darker shading)
    rect(img, 41, 6, 45, 26, oak[0])
    # Top thickness of right gable
    rect(img, 42, 7, 44, 9, oak[4])
    px(img, 42, 7, oak[5])
    # Front-facing column edge of right gable
    vline(img, 42, 10, 25, oak[3])
    # Shaded right outer face
    vline(img, 43, 10, 25, oak[2])
    vline(img, 44, 10, 25, oak[1])
    # Subtle wood grain knots/streaks
    px(img, 7, 14, oak[3])
    px(img, 7, 20, oak[3])
    px(img, 18, 16, oak[5])
    px(img, 31, 16, oak[5])
    px(img, 24, 25, oak[4])
    px(img, 43, 15, wd[2])
    px(img, 43, 21, wd[2])
    # Rubber corner bumpers
    rect(img, 5, 25, 6, 26, kr[1])
    rect(img, 44, 25, 45, 26, kr[1])

    # Squat black caster wheels in front (left and right)
    for wx in (8, 37):
        # Steel caster fork
        rect(img, wx + 1, 26, wx + 4, 27, st[1])
        hline(img, wx + 1, wx + 3, 26, st[4])
        # Squat black wheel (5px wide, 4px tall)
        rect(img, wx, 27, wx + 4, 30, kr[0])
        px(img, wx, 27, st[1])
        rect(img, wx + 1, 28, wx + 3, 29, kr[2])
        px(img, wx + 1, 28, kr[4])  # Top-left rubber sheen
        px(img, wx + 2, 29, st[4])  # Axle pin

    return img


def draw_tilted_folio(img, poly_pts, ramp, page_thick=2, badge=True):
    """Draws an oversized landscape folio leaning in 3/4 perspective with cover border & page edge."""
    draw = ImageDraw.Draw(img)
    # Page block behind/above top edge for 3/4 depth
    top_pts = [(x, y - page_thick) for (x, y) in poly_pts]
    draw.polygon(top_pts, fill=PAL["cream"][5], outline=ramp[0])
    if page_thick >= 2:
        mid_pts = [(x, y - 1) for (x, y) in poly_pts]
        draw.line([mid_pts[0], mid_pts[1]], fill=PAL["cream"][3])

    # Main folio board face
    draw.polygon(poly_pts, fill=ramp[3], outline=ramp[0])

    # Shade right side & highlight top-left edge inside polygon
    xs = [p[0] for p in poly_pts]
    ys = [p[1] for p in poly_pts]
    min_x, max_x = min(xs), max(xs)
    min_y, max_y = min(ys), max(ys)

    for y in range(max(0, min_y), min(img.height, max_y + 1)):
        for x in range(max(0, min_x), min(img.width, max_x + 1)):
            cur = img.getpixel((x, y))
            if cur == ramp[3]:
                # Directional top-left light shading
                rel_x = (x - min_x) / max(1, (max_x - min_x))
                rel_y = (y - min_y) / max(1, (max_y - min_y))
                if rel_x + rel_y < 0.42:
                    img.putpixel((x, y), ramp[4])
                elif rel_x + rel_y > 1.15:
                    img.putpixel((x, y), ramp[1])
                elif rel_x > 0.72 or rel_y > 0.75:
                    img.putpixel((x, y), ramp[2])

    # Crisp top cover highlight line just inside top border
    x0, y0 = poly_pts[0]
    x1, y1 = poly_pts[1]
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(1, steps):
        lx = round(x0 + (x1 - x0) * i / steps)
        ly = round(y0 + (y1 - y0) * i / steps) + 1
        if 0 <= lx < img.width and 0 <= ly < img.height:
            if img.getpixel((lx, ly)) in (ramp[2], ramp[3], ramp[4]):
                px(img, lx, ly, ramp[5] if len(ramp) > 5 else ramp[4])

    # Ornate leather/cloth corner triangle & center title label on visible upper portion
    cx = (poly_pts[0][0] + poly_pts[1][0]) // 2
    cy = (poly_pts[0][1] + poly_pts[1][1]) // 2 + 4
    if badge and 2 <= cx < img.width - 3 and 2 <= cy < img.height - 3:
        rect(img, cx - 2, cy, cx + 2, cy + 2, PAL["cream"][5])
        hline(img, cx - 1, cx + 1, cy + 1, PAL["cha"][3])


def make_folio_bin():
    """fa-library-folio-bin: 32x32 px"""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    oak = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    shd = PAL["ink"][0]
    shd2 = PAL["pavement"][0]

    # Floor contact shadow
    hline(img, 3, 29, 29, shd2)
    hline(img, 4, 28, 30, shd)

    # Back wall of floor bin (high wooden backboard & side gables sloping forward)
    # Back top rail (y=7..9, x=4..27)
    rect(img, 4, 7, 27, 20, wd[0])
    hline(img, 5, 26, 8, oak[5])   # Top plane of back wall
    hline(img, 5, 26, 9, wd[1])    # Inner shadow top
    rect(img, 5, 10, 26, 22, dw[1])  # Deep dark interior cavity of bin

    # Left side wall receding in 3/4 perspective (back-top y=8 down to front-low y=17)
    for step, y in enumerate(range(8, 18)):
        x_in = 4
        px(img, 3, y, oak[0])
        px(img, 4, y, oak[5] if step < 3 else oak[4])
        px(img, 5, y, oak[0])

    # Right side wall receding in 3/4 perspective (shaded right side)
    for step, y in enumerate(range(8, 18)):
        px(img, 26, y, oak[0])
        px(img, 27, y, oak[3] if step < 3 else oak[2])
        px(img, 28, y, wd[1])
        px(img, 29, y, oak[0])

    # --- THREE OVERSIZED LANDSCAPE FOLIOS LEANING AT DIFFERENT ANGLES ---
    # Folio 1 (Back-left, tilting left-upward: deep crimson/red portfolio)
    folio1_pts = [
        (5, 5),    # High top-left corner rising clearly above bin!
        (22, 8),   # Sloping down toward right
        (21, 24),
        (5, 24),
    ]
    draw_tilted_folio(img, folio1_pts, PAL["red"], page_thick=2, badge=True)
    # Gold corner tip on Folio 1 top-left
    px(img, 6, 6, PAL["yellow"][4])
    px(img, 7, 6, PAL["yellow"][3])
    px(img, 6, 7, PAL["yellow"][3])

    # Folio 2 (Middle-right, tilting right-upward: rich teal/emerald atlas folio)
    folio2_pts = [
        (10, 9),   # Left shoulder
        (26, 4),   # High top-right corner rising prominently on right!
        (26, 24),
        (10, 24),
    ]
    draw_tilted_folio(img, folio2_pts, PAL["teal"], page_thick=2, badge=True)
    # Gold/brass corner tip on Folio 2 top-right
    px(img, 25, 5, PAL["yellow"][4])
    px(img, 24, 5, PAL["yellow"][3])
    px(img, 25, 6, PAL["yellow"][3])

    # Folio 3 (Front-center, slight opposite tilt / wide landscape mustard-ochre/navy folio)
    folio3_pts = [
        (7, 11),   # Left top corner
        (24, 9),   # Right top corner (gentle angle distinct from 1 and 2)
        (24, 26),
        (7, 26),
    ]
    draw_tilted_folio(img, folio3_pts, PAL["blue"], page_thick=2, badge=True)
    # Warm tan leather corner tabs on Folio 3
    px(img, 8, 12, PAL["yellow"][4])
    px(img, 9, 12, PAL["yellow"][3])
    px(img, 8, 13, PAL["yellow"][3])
    px(img, 23, 10, PAL["yellow"][4])
    px(img, 22, 10, PAL["yellow"][3])
    px(img, 23, 11, PAL["yellow"][3])

    # --- LOW SLATTED FRONT & LOWER BIN FRAME (y=16..28) ---
    # Left & Right front corner posts
    rect(img, 3, 16, 5, 29, oak[0])
    vline(img, 4, 17, 28, oak[4])
    px(img, 4, 16, oak[6])

    rect(img, 26, 16, 29, 29, oak[0])
    vline(img, 27, 17, 28, oak[3])
    vline(img, 28, 17, 28, wd[2])
    px(img, 27, 16, oak[5])

    # Note on low slatted front: horizontal slats with gaps showing the colored folio covers behind!
    # Slat 1 (Top front rail, y=17..19)
    hline(img, 5, 26, 17, oak[0])
    hline(img, 5, 26, 18, oak[6])  # Top 3/4 edge of slat
    hline(img, 5, 26, 19, oak[4])  # Front face of slat
    hline(img, 20, 26, 19, oak[3]) # Right side slightly shaded
    hline(img, 5, 26, 20, wd[0])   # Bottom edge of slat 1

    # Gap at y=21..22! Darken folio pixels slightly inside the gap so they read as recessed behind slats
    for gx in range(6, 26):
        for gy in (21, 22):
            r, g, b, a = img.getpixel((gx, gy))
            if (r, g, b) in (PAL["blue"][3][:3], PAL["blue"][4][:3], PAL["blue"][2][:3]):
                px(img, gx, gy, PAL["blue"][1] if gy == 21 else PAL["blue"][2])
            elif (r, g, b) in (PAL["cream"][5][:3], PAL["cha"][3][:3]):
                px(img, gx, gy, PAL["cream"][2])
    # Vertical center divider stile behind/joining slats (x=15..16)
    vline(img, 15, 18, 27, oak[4])
    vline(img, 16, 18, 27, oak[2])
    px(img, 14, 21, wd[0])
    px(img, 14, 22, wd[0])
    px(img, 17, 21, wd[0])
    px(img, 17, 22, wd[0])

    # Slat 2 (Middle low slat, y=23..24)
    hline(img, 5, 26, 23, oak[5])
    hline(img, 18, 26, 23, oak[4])
    hline(img, 5, 26, 24, oak[3])
    hline(img, 5, 26, 25, wd[0])

    # Narrow gap at y=26 showing folio bottom edges & bin shadow
    for gx in range(6, 26):
        if gx not in (15, 16):
            px(img, gx, 26, PAL["blue"][0] if 7 <= gx <= 24 else dw[0])

    # Solid bottom plinth rail & stub feet (y=27..29)
    hline(img, 4, 27, 27, oak[4])
    hline(img, 19, 27, 27, oak[2])
    hline(img, 3, 29, 28, wd[1])
    hline(img, 4, 25, 28, wd[2])
    # Feet cutouts in middle
    hline(img, 7, 24, 29, shd)
    rect(img, 3, 28, 6, 29, wd[0])
    px(img, 4, 28, oak[3])
    rect(img, 25, 28, 29, 29, wd[0])
    px(img, 26, 28, oak[2])

    return img


def make_letterpress():
    """fa-library-letterpress: 48x48 px"""
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kr = PAL["kuro"]       # Black cast-iron ramp (8 shades: dark #14121f to #b9bdbc)
    st = PAL["steel"]      # Polished steel shafts, tie-rods & chase
    br = PAL["yellow"]     # Brass oil cups / pinstripes / fittings
    wd = PAL["wood"]       # Wooden lever grip / feed board trim
    iv = PAL["cream"]      # Blank ivory paper sheet
    wh = PAL["white"]      # Bright ivory/white highlight
    shd = PAL["ink"][0]
    shd2 = PAL["pavement"][0]

    # --- 1. CONTACT SHADOW ON FLOOR ---
    draw.ellipse([5, 41, 43, 46], fill=shd2)
    draw.ellipse([7, 42, 41, 45], fill=shd)

    # --- 2. CAST-IRON SPLAYED LEGS & HEAVY PEDESTAL BASE (3/4 top-down) ---
    # Rear feet (higher Y for 3/4 depth)
    rect(img, 11, 36, 15, 41, kr[0])
    rect(img, 12, 37, 14, 40, kr[2])
    rect(img, 31, 36, 35, 41, kr[0])
    rect(img, 32, 37, 34, 40, kr[1])

    # Lower cast-iron stretcher shelf / oil drip pan between legs (y=35..39)
    draw.polygon([(11, 36), (34, 36), (36, 40), (9, 40)], fill=kr[2], outline=kr[0])
    hline(img, 12, 33, 37, kr[3])
    hline(img, 11, 34, 39, kr[1])

    # Front splayed cabriole cast-iron legs (left lit, right shaded)
    # Front-left leg
    draw.polygon([(11, 29), (16, 29), (13, 44), (8, 44)], fill=kr[2], outline=kr[0])
    vline(img, 11, 31, 42, kr[4])  # Left cast-iron specular ridge
    vline(img, 12, 30, 43, kr[3])
    rect(img, 7, 43, 13, 44, kr[0])
    hline(img, 8, 12, 43, kr[3])   # Left foot pad

    # Front-right leg
    draw.polygon([(29, 29), (34, 29), (37, 44), (32, 44)], fill=kr[1], outline=kr[0])
    vline(img, 32, 31, 42, kr[3])
    vline(img, 34, 31, 43, kr[1])
    rect(img, 32, 43, 38, 44, kr[0])
    hline(img, 33, 37, 43, kr[2])  # Right foot pad

    # Foot treadle bar & pedal at bottom center
    hline(img, 13, 32, 41, st[1])
    hline(img, 14, 31, 40, st[3])
    draw.polygon([(19, 40), (25, 40), (26, 44), (18, 44)], fill=kr[2], outline=kr[0])
    hline(img, 20, 24, 41, kr[4])
    hline(img, 19, 25, 42, kr[3])

    # --- 3. CENTRAL WAIST / MAIN BED CASTING (3/4 top surface + front skirt) ---
    # Top plane of main press bed table (y=22..27)
    draw.polygon([(10, 25), (14, 21), (33, 21), (35, 25)], fill=kr[3], outline=kr[0])
    hline(img, 14, 32, 22, kr[4])
    hline(img, 12, 33, 24, kr[3])
    # Front apron of main bed (y=25..31)
    rect(img, 10, 25, 35, 31, kr[0])
    rect(img, 11, 26, 34, 30, kr[2])
    hline(img, 11, 33, 26, kr[4])  # Top-left front edge catchlight
    rect(img, 13, 27, 32, 29, kr[1])  # Recessed panel on front apron
    # Gold/brass maker nameplate in center of apron
    hline(img, 20, 25, 28, br[3])
    px(img, 20, 28, br[4])

    # --- 4. HIGH ARCHED CAST-IRON BODY & INK DISK AT TOP (3/4 top-down) ---
    # Left & right side frames curving up into high arch (y=4..25)
    # Far/top depth of arch bridge (y=4..9)
    draw.polygon([(13, 12), (16, 5), (30, 5), (33, 12)], fill=kr[3], outline=kr[0])
    # Top plane of the high arch crown (3/4 top view clearly visible!)
    hline(img, 17, 29, 5, kr[0])
    hline(img, 16, 29, 6, kr[5])  # Bright top-left lit crown of cast-iron arch
    hline(img, 15, 30, 7, kr[4])
    hline(img, 15, 30, 8, kr[2])

    # Circular angled ink disk mounted atop the arch (classic platen press feature, 3/4 ellipse)
    draw.ellipse([16, 2, 30, 9], fill=kr[2], outline=kr[0])
    draw.ellipse([17, 3, 29, 7], fill=kr[4])
    hline(img, 19, 26, 3, kr[6])  # Metallic sheen on top-left of ink plate
    hline(img, 18, 27, 4, kr[5])
    px(img, 23, 5, br[4])         # Brass center spindle nut on ink disk

    # Arch pillars descending down to bed (left pillar & right pillar with hollow arched window)
    # Left arched cheek/column (x=11..16, y=9..25)
    rect(img, 11, 10, 16, 25, kr[0])
    rect(img, 12, 10, 15, 24, kr[3])
    vline(img, 12, 10, 24, kr[5])  # Strong left rim highlight
    vline(img, 15, 11, 24, kr[1])

    # Right arched cheek/column (x=29..34, y=9..25)
    rect(img, 29, 10, 34, 25, kr[0])
    rect(img, 30, 10, 33, 24, kr[2])
    vline(img, 30, 11, 24, kr[3])
    vline(img, 33, 10, 24, kr[1])

    # High arched cross-head beam under ink disk (y=8..12)
    rect(img, 14, 8, 31, 12, kr[0])
    hline(img, 15, 30, 9, kr[4])
    hline(img, 15, 30, 10, kr[2])
    hline(img, 16, 29, 11, kr[1])
    # Brass finial / oil cups on arch shoulders
    px(img, 13, 8, br[4])
    px(img, 13, 9, br[2])
    px(img, 32, 8, br[3])
    px(img, 32, 9, br[1])

    # Vertical type-bed & steel ink rollers visible inside the arch opening (x=17..28, y=12..22)
    rect(img, 17, 12, 28, 22, kr[1])
    # Type chase frame (steel inner rectangle)
    rect(img, 18, 13, 27, 20, st[1])
    rect(img, 19, 14, 26, 19, kr[0])  # Dark inked type form
    # Horizontal steel ink roller crossing the form
    hline(img, 16, 29, 15, st[0])
    hline(img, 16, 29, 16, st[5])
    hline(img, 16, 29, 17, st[2])

    # --- 5. TILTED FRONT PLATEN HOLDING ONE BLANK IVORY SHEET ---
    # Steel side connecting arms (drawbars) pulling the platen from rear axle to front
    draw.line([(9, 18), (13, 15)], fill=st[4])
    draw.line([(9, 19), (13, 16)], fill=st[1])
    draw.line([(32, 16), (35, 19)], fill=st[2])
    draw.line([(32, 17), (35, 20)], fill=st[0])

    # Tilted front platen plate (angled open toward the viewer in 3/4 top-down, y=17..28, x=9..33)
    # Cast-iron platen backing & thick top edge bevel
    platen_outer = [(11, 17), (32, 17), (34, 26), (9, 26)]
    draw.polygon(platen_outer, fill=kr[3], outline=kr[0])
    # Thick metal bevel along top edge of tilted platen
    hline(img, 12, 31, 18, st[5])
    # Underneath platen ribs & counterweight boss (y=26..29)
    draw.polygon([(11, 26), (32, 26), (30, 29), (13, 29)], fill=kr[1], outline=kr[0])
    vline(img, 17, 26, 28, kr[3])
    vline(img, 26, 26, 28, kr[3])

    # ONE BLANK IVORY SHEET resting flat on the tilted front platen!
    # Perspective trapezoid: slightly narrower at top (14..29), wider at bottom (12..31)
    sheet_pts = [(14, 19), (29, 19), (31, 25), (12, 25)]
    draw.polygon(sheet_pts, fill=iv[6], outline=iv[2])
    # Crisp top-left light gradient across the blank ivory paper
    hline(img, 15, 28, 19, wh[6])
    hline(img, 14, 28, 20, wh[6])
    hline(img, 14, 29, 21, iv[6])
    hline(img, 13, 29, 22, iv[6])
    hline(img, 13, 30, 23, iv[5])
    hline(img, 13, 30, 24, iv[4])
    # Subtle right-side paper edge shade
    px(img, 29, 20, iv[5])
    px(img, 29, 21, iv[4])
    px(img, 30, 22, iv[4])
    px(img, 30, 23, iv[3])

    # Thin steel frisket fingers / gauge pins gripping left & right margins of ivory sheet
    vline(img, 15, 20, 24, st[2])
    px(img, 15, 20, st[4])
    vline(img, 28, 20, 24, st[1])
    px(img, 28, 20, st[3])

    # Left wooden delivery/feed side wing (small oak tablet mounted left of platen, x=3..9, y=18..23)
    draw.polygon([(3, 20), (6, 17), (10, 17), (8, 21)], fill=wd[5], outline=wd[0])
    hline(img, 4, 8, 21, wd[3])
    hline(img, 3, 8, 22, wd[0])
    # Impression throw-off lever with brass/wood handle on left side (x=6..9, y=10..17)
    draw.line([(8, 17), (6, 11)], fill=st[4])
    draw.line([(9, 17), (7, 11)], fill=st[1])
    rect(img, 5, 9, 7, 11, wd[4])
    px(img, 5, 9, wd[6])
    px(img, 7, 11, wd[0])

    # --- 6. LARGE SIDE FLYWHEEL ON THE RIGHT (3/4 foreshortened vertical cast-iron wheel) ---
    # Axle shaft extending from right frame at (33, 22) out to wheel hub at (40, 22)
    rect(img, 33, 21, 40, 24, st[0])
    hline(img, 33, 40, 22, st[4])
    hline(img, 33, 40, 23, st[2])

    # Large side flywheel: foreshortened ellipse centered at (40, 23), spanning x=35..45, y=10..36 (27px tall!)
    cx, cy = 40.0, 23.0
    rx_out, ry_out = 5.2, 13.0
    rx_in, ry_in = 3.1, 9.6

    # First draw spokes behind/inside the wheel opening from hub (40, 23)
    spokes = [
        (40, 12),  # Top spoke
        (40, 34),  # Bottom spoke
        (37, 17),  # Upper-left spoke
        (43, 29),  # Lower-right spoke
        (43, 17),  # Upper-right spoke
        (37, 29),  # Lower-left spoke
    ]
    for sx, sy in spokes:
        draw.line([(40, 23), (sx, sy)], fill=kr[0], width=2)
        draw.line([(40, 23), (sx, sy)], fill=kr[3], width=1)

    # Draw thick 3D cast-iron flywheel rim (with 2px lateral rim thickness in x for 3/4 depth)
    for y in range(9, 38):
        for x in range(34, 47):
            # Check outer rim and inner rim for front face (centered at cx=40.5) and inner depth face (cx=39.2)
            d_front_out = ((x - 40.6) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            d_front_in = ((x - 40.6) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2
            d_back_out = ((x - 39.0) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            d_back_in = ((x - 39.0) / rx_in) ** 2 + ((y - cy) / ry_in) ** 2

            in_front_ring = (d_front_out <= 1.0) and (d_front_in >= 1.0)
            in_back_ring = (d_back_out <= 1.0) and (d_back_in >= 1.0)

            if in_front_ring or in_back_ring:
                # Outline detection
                d_max = min(d_front_out, d_back_out)
                if d_front_out > 0.80 and d_back_out > 0.80:
                    col = kr[0]
                elif in_front_ring and d_front_in < 1.25:
                    col = kr[0]
                elif not in_front_ring and in_back_ring:
                    # Outer tread thickness visible on left curve of rim!
                    if y < 18:
                        col = st[4]  # Machined iron rim edge highlight at top-left
                    elif y < 27:
                        col = kr[4]
                    else:
                        col = kr[1]
                else:
                    # Front face of flywheel rim shaded from top-left to bottom-right
                    if y < 15 and x <= 42:
                        col = kr[6] if y < 12 else kr[5]
                    elif y < 23 and x <= 39:
                        col = kr[4]
                    elif y > 30 or x >= 44:
                        col = kr[1]
                    else:
                        col = kr[3]
                px(img, x, y, col)

    # Central flywheel hub & brass/steel cap (centered at 40..42, 21..25)
    rect(img, 39, 21, 42, 25, kr[0])
    rect(img, 40, 22, 41, 24, st[3])
    px(img, 40, 22, st[6])
    px(img, 41, 23, br[4])

    # Projecting hand-crank knob on outer lower-right of flywheel
    rect(img, 43, 25, 46, 27, kr[0])
    hline(img, 43, 45, 26, st[4])
    px(img, 46, 26, wd[5])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    random.seed(42)

    sprites = {
        "fa-library-book-truck": (make_book_truck(), (48, 32)),
        "fa-library-folio-bin": (make_folio_bin(), (32, 32)),
        "fa-library-letterpress": (make_letterpress(), (48, 48)),
    }

    for sprite_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA":
            raise ValueError(f"{sprite_id}: Expected RGBA mode, got {img.mode}")
        if img.size != expected_size:
            raise ValueError(f"{sprite_id}: Expected size {expected_size}, got {img.size}")
        validate_image(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()