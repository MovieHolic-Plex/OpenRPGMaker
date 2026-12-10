import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect_fill(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def draw_ellipse_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, col)


def draw_tilted_dictionary():
    """
    fa-library-tilted-dictionary: 32x32 px.
    A single thick blue dictionary leans against the wall on its lower edge,
    with three broad thumb notches cut into the cream fore-edge.
    Strict 3/4 top-down view: top page block + upper tilted front cover visible,
    thick cream fore-edge on right with 3 distinct scooped thumb notches,
    contact shadow along bottom floor edge.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blue = PAL["blue"]
    navy = PAL["navy"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Contact shadow on the floor beneath the leaning lower edge & thick block
    draw_ellipse_fill(img, 16, 28, 12, 2.5, pavement[1])
    draw_ellipse_fill(img, 16, 28, 10, 1.6, asphalt[0])
    hline(img, 5, 27, 29, pavement[0])
    hline(img, 7, 25, 30, pavement[1])

    # Back board (rear blue cover slightly visible at top-right and bottom-right behind pages)
    # Tilted leaning geometry: top rests back against the invisible upper wall (y=3..9),
    # bottom edge pushes forward onto floor (y=26..28), thickness spans ~8px on right fore-edge.
    # Back cover corner peeking out on right/bottom
    draw.polygon([(11, 3), (26, 4), (28, 23), (23, 28), (8, 27)], fill=blue[0])
    draw.polygon([(12, 4), (25, 5), (27, 22), (23, 27), (9, 26)], fill=blue[1])

    # Top plane: visible upper edge of book (head of page block + spine cap + top cover thickness)
    # Spanning y=3..11 (about 30% of the object's 26px height -> clear 3/4 top-down plane)
    # Spine rounded top cap on left (x=4..9, y=3..10)
    draw.polygon([(6, 3), (11, 3), (9, 10), (4, 9)], fill=blue[0])
    draw.polygon([(6, 4), (10, 4), (8, 9), (5, 8)], fill=blue[3])
    hline(img, 6, 9, 4, blue[4])
    px(img, 7, 4, blue[5])

    # Top page-block plane (head edge of pages, tilted backward toward wall)
    top_pages = [(10, 4), (25, 5), (22, 10), (7, 9)]
    draw.polygon(top_pages, fill=cream[5])
    # Page striations on top plane
    hline(img, 10, 24, 5, cream[6])
    hline(img, 9, 23, 6, cream[4])
    hline(img, 9, 23, 7, cream[5])
    hline(img, 8, 22, 8, cream[3])
    # Top cover board rim framing the top page block
    draw.line([(9, 3), (25, 4)], fill=blue[0])
    draw.line([(10, 4), (25, 4)], fill=blue[2])
    draw.line([(25, 4), (26, 5)], fill=blue[0])

    # Right fore-edge plane (thick cream page block showing depth from x=20..27, y=6..27)
    fore_poly = [(22, 10), (26, 5), (28, 22), (23, 28)]
    draw.polygon(fore_poly, fill=cream[3])

    # Shade vertical page layers across fore-edge
    for y in range(6, 28):
        # Compute left boundary (front cover edge) and right boundary (back cover edge)
        t = (y - 10) / 18.0
        lx = int(round(22 + t * 1.0)) if y >= 10 else int(round(22 + (10 - y) * 0.6))
        t2 = (y - 5) / 17.0
        rx = int(round(26 + min(1.0, max(0.0, t2)) * 2.0))
        if y > 22:
            rx = int(round(28 - (y - 22) * 0.85))
        for x in range(lx, rx + 1):
            if (x + y) % 3 == 0:
                px(img, x, y, cream[4])
            elif x >= rx - 1:
                px(img, x, y, cream[1])
            else:
                px(img, x, y, cream[3])

    # Outline back cover edge along right side of fore-edge
    draw.line([(26, 5), (28, 22)], fill=blue[0])
    draw.line([(27, 22), (23, 28)], fill=blue[0])
    vline(img, 27, 7, 21, blue[1])

    # Front cover + thick rounded spine leaning back at an angle!
    # Because the dictionary leans against the back wall on its lower edge:
    # Top edge of front cover is pushed back (x=6..22, y=9..10)
    # Bottom edge of front cover rests forward on floor (x=4..23, y=27..28)
    cover_poly = [(5, 9), (22, 10), (23, 28), (4, 27)]
    draw.polygon(cover_poly, fill=blue[2])

    # Spine curvature along the left side (x=4..8, y=4..27)
    spine_poly = [(6, 4), (9, 9), (8, 27), (4, 26), (4, 8)]
    draw.polygon(spine_poly, fill=blue[2])

    # Spine shading: top-left highlight, deep crease at hinge
    for y in range(5, 27):
        px(img, 4, y, blue[0])       # outer left outline
        px(img, 5, y, blue[3])       # lit rounded spine curve
        px(img, 6, y, blue[4] if y < 19 else blue[3])  # specular spine ridge
        px(img, 7, y, blue[2])
        px(img, 8, y, blue[1])       # French joint hinge groove
    for y in range(7, 16):
        px(img, 6, y, blue[5])

    # Raised spine hubs / gold dictionary bands wrapping the spine
    for by in (8, 13, 19, 24):
        px(img, 5, by, yellow[3])
        px(img, 6, by, yellow[4])
        px(img, 7, by, yellow[2])
        px(img, 5, by + 1, blue[1])
        px(img, 6, by + 1, blue[1])

    # Front cover surface detail (x=9..22, y=10..27)
    # Top-left lit bevel, rich royal blue cloth field, gold embossed dictionary frame & plaque
    for y in range(10, 28):
        for x in range(9, 23):
            if y == 10:
                px(img, x, y, blue[4] if x < 19 else blue[3])
            elif y == 27 or (y == 28 and x >= 14):
                px(img, x, y, blue[0])
            elif x == 22 and y < 25:
                px(img, x, y, blue[1])
            else:
                # Subtle diagonal top-left lighting gradient across tilted cover
                d = (x - 9) + (y - 10)
                if d < 9:
                    col = blue[3]
                elif d < 21:
                    col = blue[2]
                else:
                    col = blue[1]
                px(img, x, y, col)

    # Front cover outer borders (material outline in blue[0])
    draw.line([(5, 9), (22, 10)], fill=blue[0])
    draw.line([(6, 10), (21, 11)], fill=blue[4])  # strong top bevel highlight on leaning board
    draw.line([(4, 27), (23, 28)], fill=blue[0])
    draw.line([(5, 26), (22, 27)], fill=blue[1])
    draw.line([(4, 8), (6, 3)], fill=blue[0])

    # Embossed gold border & title cartouche on dictionary front cover
    # Outer blind/gold rule box
    hline(img, 11, 19, 13, yellow[3])
    hline(img, 11, 19, 14, yellow[4])
    hline(img, 11, 19, 16, yellow[2])
    rect_fill(img, 11, 14, 19, 15, yellow[3])
    px(img, 12, 14, yellow[5])
    px(img, 14, 14, yellow[5])
    px(img, 17, 14, yellow[4])
    # Debossed shadow under title plaque
    hline(img, 11, 19, 17, blue[0])

    # Center decorative dictionary emblem / lexicon crest
    rect_fill(img, 13, 19, 17, 22, blue[1])
    hline(img, 13, 17, 19, yellow[3])
    hline(img, 13, 17, 22, yellow[2])
    vline(img, 13, 19, 22, yellow[3])
    vline(img, 17, 19, 22, yellow[2])
    px(img, 15, 20, yellow[4])
    px(img, 14, 21, yellow[3])
    px(img, 16, 21, yellow[2])

    # Corner gold flourishes at bottom-left and top-left
    px(img, 10, 12, yellow[4])
    px(img, 10, 24, yellow[3])
    px(img, 11, 24, yellow[2])

    # Right edge of front cover along the fore-edge (with crisp board lip)
    for y in range(10, 28):
        cx = 22 if y < 19 else 23
        px(img, cx, y, blue[0])
        px(img, cx - 1, y, blue[1])

    # THREE BROAD THUMB NOTCHES cut deeply into the cream fore-edge!
    # Placed evenly down the right fore-edge: y=11..13, y=16..18, y=21..23
    # Each broad thumb-index scoop indents the fore-edge inward, showing a dark crescent shadow
    # at the upper scoop wall, warm golden/cream interior hollow, and bright lit lower rim!
    notch_centers = [12, 17, 22]
    for ny in notch_centers:
        cx_edge = 22 if ny < 19 else 23
        # Notch bites 1px into cover edge / right margin of fore-edge and scoops across page block
        # Upper shadow arch of thumb cut
        px(img, cx_edge + 1, ny - 1, cream[0])
        px(img, cx_edge + 2, ny - 1, cream[0])
        px(img, cx_edge + 3, ny - 1, cream[1])

        # Broad middle hollow of thumb notch (3px tall, 4px wide)
        px(img, cx_edge, ny, blue[0])
        px(img, cx_edge + 1, ny, cream[0])
        px(img, cx_edge + 2, ny, cream[1])
        px(img, cx_edge + 3, ny, cream[2])
        px(img, cx_edge + 4, ny, cream[1])

        # Lower lit scoop shelf of thumb notch catching top-left light
        px(img, cx_edge + 1, ny + 1, cream[2])
        px(img, cx_edge + 2, ny + 1, cream[5])
        px(img, cx_edge + 3, ny + 1, cream[6])
        px(img, cx_edge + 4, ny + 1, cream[4])

        # Crisp page ridge right below the scoop
        px(img, cx_edge + 2, ny + 2, cream[4])
        px(img, cx_edge + 3, ny + 2, cream[5])

    # Crisp highlight along top-right page corner where top plane meets fore-edge
    px(img, 23, 9, cream[6])
    px(img, 24, 8, cream[6])
    px(img, 24, 7, cream[5])
    px(img, 22, 10, blue[0])

    return img


def draw_owl_half(img, side, book_left, book_right):
    """
    Draws one squat basalt owl statue on an L-shaped stone foot facing inward,
    bracing the central red volume with its blunt ear tuft.
    side == 'left'  -> faces right (inward toward book_left)
    side == 'right' -> faces left  (inward toward book_right)
    """
    kuro = PAL["kuro"]         # dark basalt ramp: 0..7
    asphalt = PAL["asphalt"]   # basalt secondary tones
    pavement = PAL["pavement"] # L-shaped stone foot tones
    yellow = PAL["yellow"]     # carved amber/stone owl eyes

    if side == "left":
        # L-shaped stone plinth foot:
        # Horizontal base slab (x=3..18, y=24..29) + vertical inner buttress rising up (x=15..18, y=13..28)
        # 1. Top plane of horizontal foot slab (y=23..25)
        for y in range(23, 26):
            for x in range(3, 16):
                px(img, x, y, pavement[4] if y == 23 else pavement[3])
        hline(img, 3, 15, 22, pavement[0])
        hline(img, 4, 15, 23, pavement[5])
        # Front face of horizontal foot slab (y=26..29)
        rect_fill(img, 3, 26, 18, 28, pavement[2])
        hline(img, 3, 18, 26, pavement[4])
        hline(img, 3, 18, 28, pavement[1])
        hline(img, 3, 18, 29, pavement[0])
        vline(img, 3, 23, 29, pavement[0])
        vline(img, 4, 24, 28, pavement[3])

        # Vertical upright leg of the L-shaped stone foot bracing against the book (x=15..18, y=12..28)
        # Top plane of upright L-pillar (y=12..14)
        rect_fill(img, 15, 12, 18, 14, pavement[4])
        hline(img, 15, 18, 11, pavement[0])
        hline(img, 15, 17, 12, pavement[5])
        # Front face of upright L-pillar (y=15..28)
        rect_fill(img, 15, 15, 18, 27, pavement[2])
        vline(img, 15, 12, 24, pavement[0])
        vline(img, 16, 14, 26, pavement[3])
        vline(img, 18, 12, 29, pavement[0])
        # Inner corner shadow where L-foot meets owl claws
        hline(img, 5, 15, 25, pavement[1])

        # Squat basalt owl statue perched on the L-foot, facing RIGHT (inward)!
        # Body footprint x=4..16, y=8..25. Blunt ear tufts at top: inner tuft presses right against book (x=15..18, y=8..11)!
        # Outer silhouette & top head dome (3/4 top-down crown visible y=8..12)
        # Outer left blunt ear tuft (x=5..8, y=8..11)
        rect_fill(img, 5, 8, 8, 11, kuro[3])
        hline(img, 5, 8, 7, kuro[0])
        px(img, 6, 8, kuro[5])
        px(img, 7, 8, kuro[4])
        vline(img, 4, 8, 12, kuro[0])

        # Inner right blunt ear tuft reaching inward to brace the tall red book! (x=13..18, y=8..11)
        rect_fill(img, 13, 8, 18, 11, kuro[3])
        hline(img, 13, 18, 7, kuro[0])
        hline(img, 14, 17, 8, kuro[5])
        hline(img, 14, 17, 9, kuro[4])
        vline(img, 18, 8, 11, kuro[0])  # pressed flush against book's left cover at x=19!

        # Top plane of squat basalt owl skull between blunt ear tufts (x=5..17, y=8..12)
        rect_fill(img, 6, 9, 16, 12, kuro[4])
        hline(img, 8, 13, 8, kuro[0])
        hline(img, 8, 14, 9, kuro[5])
        px(img, 9, 9, kuro[6])
        px(img, 10, 9, kuro[6])
        hline(img, 7, 15, 10, kuro[4])
        hline(img, 6, 16, 11, kuro[3])

        # Squat owl torso & folded heavy basalt wings (x=4..16, y=12..24)
        rect_fill(img, 5, 12, 15, 24, kuro[2])
        vline(img, 4, 11, 23, kuro[0])
        px(img, 5, 24, kuro[0])
        hline(img, 6, 14, 25, kuro[0])

        # Top-left lit outer folded wing (x=5..10, y=14..23)
        rect_fill(img, 5, 14, 10, 22, kuro[3])
        vline(img, 5, 13, 21, kuro[4])
        vline(img, 6, 14, 19, kuro[5])  # top-left basalt sheen
        vline(img, 10, 15, 23, kuro[1]) # carved wing seam
        # Carved basalt feather scallops on wing
        for wy in (16, 19, 22):
            px(img, 6, wy, kuro[2])
            px(img, 7, wy, kuro[1])
            px(img, 8, wy, kuro[2])
            px(img, 7, wy - 1, kuro[4])

        # Owl face turned INWARD (facing right toward the book, x=10..16, y=11..17)
        # Heavy basalt brow ridge overhanging eyes
        hline(img, 10, 16, 11, kuro[5])
        hline(img, 10, 16, 12, kuro[1])
        # Prominent inward-facing owl eye disks (front-right 3/4 view: near eye at x=11..12, far inner eye at x=15)
        # Near eye
        rect_fill(img, 11, 13, 12, 14, kuro[0])
        px(img, 11, 13, yellow[4])
        px(img, 12, 13, yellow[2])
        px(img, 12, 14, kuro[0])
        # Hooked basalt beak pointing right (inward) at x=14..16, y=14..16
        px(img, 14, 14, kuro[5])
        px(img, 15, 14, kuro[4])
        px(img, 15, 15, kuro[3])
        px(img, 14, 15, kuro[2])
        px(img, 16, 13, yellow[3])  # inner eye peeking beside beak

        # Carved breast plumage chevrons (x=11..15, y=17..23)
        for by in (18, 20, 22):
            px(img, 12, by, kuro[3])
            px(img, 13, by, kuro[4])
            px(img, 14, by, kuro[1])

        # Squat basalt talons gripping top of L-foot slab (y=24..25)
        for tx in (7, 9, 12, 14):
            px(img, tx, 24, kuro[4])
            px(img, tx, 25, kuro[0])

    else:
        # RIGHT OWL: faces LEFT (inward toward book_right)
        # L-shaped stone plinth foot:
        # Vertical inner buttress (x=29..32, y=12..28) + horizontal base slab extending right (x=29..44, y=23..29)
        for y in range(23, 26):
            for x in range(32, 45):
                px(img, x, y, pavement[3] if y == 23 else pavement[2])
        hline(img, 32, 44, 22, pavement[0])
        hline(img, 33, 43, 23, pavement[4])
        # Front face of horizontal foot slab (y=26..29)
        rect_fill(img, 29, 26, 44, 28, pavement[2])
        hline(img, 29, 44, 26, pavement[3])
        hline(img, 29, 44, 28, pavement[1])
        hline(img, 29, 44, 29, pavement[0])
        vline(img, 44, 23, 29, pavement[0])
        vline(img, 43, 24, 28, pavement[1])

        # Vertical upright leg of the L-shaped stone foot bracing right side of book (x=29..32, y=12..28)
        rect_fill(img, 29, 12, 32, 14, pavement[4])
        hline(img, 29, 32, 11, pavement[0])
        hline(img, 30, 31, 12, pavement[5])
        rect_fill(img, 29, 15, 32, 27, pavement[2])
        vline(img, 29, 12, 29, pavement[0])
        vline(img, 30, 13, 27, pavement[3])
        vline(img, 32, 12, 24, pavement[0])
        hline(img, 32, 42, 25, pavement[1])

        # Squat basalt owl statue on right L-foot, facing LEFT (inward)!
        # Inner left blunt ear tuft pressing directly against the tall red volume's right cover! (x=29..34, y=8..11)
        rect_fill(img, 29, 8, 34, 11, kuro[3])
        hline(img, 29, 34, 7, kuro[0])
        hline(img, 30, 33, 8, kuro[5])
        hline(img, 30, 33, 9, kuro[4])
        vline(img, 29, 8, 11, kuro[0])  # braces flush against book's right side at x=28!

        # Outer right blunt ear tuft (x=39..42, y=8..11)
        rect_fill(img, 39, 8, 42, 11, kuro[2])
        hline(img, 39, 42, 7, kuro[0])
        px(img, 40, 8, kuro[4])
        px(img, 41, 8, kuro[3])
        vline(img, 43, 8, 12, kuro[0])

        # Top plane of squat basalt owl skull (x=31..42, y=8..12)
        rect_fill(img, 31, 9, 41, 12, kuro[3])
        hline(img, 34, 39, 8, kuro[0])
        hline(img, 33, 39, 9, kuro[4])
        px(img, 34, 9, kuro[5])
        px(img, 35, 9, kuro[5])
        hline(img, 32, 40, 10, kuro[3])
        hline(img, 31, 41, 11, kuro[2])

        # Squat owl torso & heavy folded wing on right (shaded darker on right side per top-left light)
        rect_fill(img, 32, 12, 42, 24, kuro[2])
        vline(img, 43, 11, 23, kuro[0])
        px(img, 42, 24, kuro[0])
        hline(img, 33, 41, 25, kuro[0])

        # Folded right wing (x=37..42, y=14..23)
        rect_fill(img, 37, 14, 42, 22, kuro[1])
        vline(img, 37, 15, 23, kuro[0]) # wing seam
        vline(img, 38, 14, 21, kuro[3]) # slight top-left rim light on wing ridge
        vline(img, 42, 14, 22, kuro[1])
        for wy in (16, 19, 22):
            px(img, 39, wy, kuro[2])
            px(img, 40, wy, kuro[0])
            px(img, 41, wy, kuro[1])
            px(img, 39, wy - 1, kuro[3])

        # Owl face turned INWARD (facing left toward book, x=31..37, y=11..17)
        hline(img, 31, 37, 11, kuro[4])
        hline(img, 31, 37, 12, kuro[1])
        # Near eye (x=35..36, y=13..14)
        rect_fill(img, 35, 13, 36, 14, kuro[0])
        px(img, 35, 13, yellow[4])
        px(img, 36, 13, yellow[2])
        # Hooked basalt beak pointing left (inward) at x=31..33, y=14..15
        px(img, 32, 14, kuro[4])
        px(img, 33, 14, kuro[3])
        px(img, 32, 15, kuro[2])
        px(img, 33, 15, kuro[1])
        px(img, 31, 13, yellow[3])  # inner eye peeking near book

        # Carved breast plumage chevrons (x=32..36, y=17..23)
        for by in (18, 20, 22):
            px(img, 33, by, kuro[3])
            px(img, 34, by, kuro[4])
            px(img, 35, by, kuro[1])

        # Squat basalt talons gripping right L-foot slab (y=24..25)
        for tx in (33, 35, 38, 40):
            px(img, tx, 24, kuro[3])
            px(img, tx, 25, kuro[0])


def draw_owl_bookends():
    """
    fa-library-owl-bookends: 48x32 px.
    Two squat basalt owl statues face inward from L-shaped stone feet,
    bracing one tall red volume between their blunt ear tufts.
    """
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    red = PAL["red"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Unified soft contact shadow beneath both L-shaped stone feet and central tall red book
    rect_fill(img, 3, 29, 44, 30, pavement[1])
    hline(img, 2, 45, 29, pavement[1])
    hline(img, 4, 43, 30, asphalt[0])
    hline(img, 6, 41, 31, pavement[1])

    # Draw left and right squat basalt owl statues on L-shaped stone feet
    draw_owl_half(img, "left", 19, 28)
    draw_owl_half(img, "right", 19, 28)

    # Central tall red volume standing upright between x=19..28, braced tightly between
    # the upright L-stone feet (y=12..29) and the owls' inward-reaching blunt ear tufts (y=7..11)!
    # Tall volume spans y=2..29 (taller than the squat owls!).
    # 1. Top plane of the tall red book (3/4 top-down head edge visible at y=2..9, ~26% of book height)
    # Left & right red cover boards framing cream top page block
    rect_fill(img, 19, 2, 28, 9, red[0])

    # Left red cover board top edge (x=19..20, y=2..9)
    vline(img, 19, 2, 9, red[0])
    vline(img, 20, 3, 8, red[4])
    px(img, 20, 2, red[3])

    # Right red cover board top edge (x=27..28, y=2..9)
    vline(img, 28, 2, 9, red[0])
    vline(img, 27, 3, 8, red[3])

    # Back edge & cream top page block (head of pages visible from 3/4 overhead, x=21..26, y=3..7)
    hline(img, 20, 27, 2, red[0])
    rect_fill(img, 21, 3, 26, 7, cream[4])
    vline(img, 21, 3, 7, cream[5])
    vline(img, 22, 3, 7, cream[3])
    vline(img, 23, 3, 7, cream[5])
    vline(img, 24, 3, 7, cream[4])
    vline(img, 25, 3, 7, cream[3])
    vline(img, 26, 3, 7, cream[2])
    hline(img, 21, 26, 3, cream[6])

    # Spine crown curving across the front of the top plane (x=19..28, y=8..9)
    hline(img, 20, 27, 8, red[4])
    px(img, 21, 8, red[5])
    px(img, 22, 8, red[5])
    hline(img, 20, 27, 9, red[0])

    # 2. Front vertical spine of the tall red volume (x=19..28, y=10..29)
    for y in range(10, 29):
        px(img, 19, y, red[0])   # left joint braced against left owl's ear tuft & L-foot
        px(img, 20, y, red[3])   # left rounded spine shoulder
        px(img, 21, y, red[4])   # top-left lit crimson highlight down spine
        px(img, 22, y, red[4] if y < 20 else red[3])
        px(img, 23, y, red[3])
        px(img, 24, y, red[2])
        px(img, 25, y, red[2])
        px(img, 26, y, red[1])   # shaded right side of rounded spine
        px(img, 27, y, red[1])
        px(img, 28, y, red[0])   # right joint braced against right owl's ear tuft & L-foot

    # Bottom edge of tall red book resting on table between the two L-shaped feet
    hline(img, 19, 28, 29, red[0])
    hline(img, 20, 27, 28, red[1])

    # Raised spine cords & gilt gold tooling on the tall red volume
    for ry in (12, 16, 21, 25):
        hline(img, 20, 27, ry, yellow[3])
        px(img, 21, ry, yellow[5])
        px(img, 22, ry, yellow[4])
        px(img, 26, ry, yellow[2])
        px(img, 27, ry, yellow[1])
        hline(img, 20, 27, ry + 1, red[0])

    # Gilt leather spine label panel between top cords (y=13..15)
    rect_fill(img, 21, 13, 26, 15, red[1])
    hline(img, 22, 25, 14, yellow[4])
    px(img, 22, 14, yellow[5])

    # Small gold rosette stamped in middle compartment (y=18..19)
    px(img, 23, 18, yellow[4])
    px(img, 24, 18, yellow[3])
    px(img, 23, 19, yellow[3])
    px(img, 24, 19, yellow[2])

    # Reinforce snug contact shadow where the blunt ear tufts clamp the red volume (y=8..11)
    for cy in range(8, 12):
        px(img, 18, cy, PAL["kuro"][0])
        px(img, 29, cy, PAL["kuro"][0])

    return img


def draw_feather_vane(img, x0, y0, x1, y1, width_left, width_right, notch_ts, white_ramp, shaft_ramp):
    """
    Draws a broad white goose quill feather from lower calamus/vane start (x0, y0)
    to rounded tip (x1, y1), with top-left light shading, outline in white_ramp[0],
    barb notches, and central dark rachis tapering up through the vane.
    """
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 3
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    # Normal vector pointing roughly upper-left / perpendicular to shaft
    nx = dy / length   # since dy < 0, ny_perp: let's ensure left/right orientation explicitly
    ny = -dx / length
    # Guarantee (nx, ny) points to screen-left (nx < 0)
    if nx > 0:
        nx, ny = -nx, -ny

    vane_pixels = {}
    shaft_pts = []

    for i in range(steps + 1):
        t = i / float(steps)
        cx = x0 + dx * t
        cy = y0 + dy * t
        shaft_pts.append((int(round(cx)), int(round(cy)), t))

        # Broad goose-quill profile: swells rapidly at base, stays broad through middle, rounds smoothly at tip
        if t < 0.15:
            profile = math.sin((t / 0.15) * (math.pi / 2.0))
        elif t < 0.78:
            profile = 1.0
        else:
            u = (t - 0.78) / 0.22
            profile = math.sqrt(max(0.0, 1.0 - u * u))

        # Barb split notch indenting one side
        l_mult = 1.0
        r_mult = 1.0
        for side_n, nt in notch_ts:
            if abs(t - nt) < 0.055:
                if side_n == "L":
                    l_mult = 0.45
                else:
                    r_mult = 0.45

        wl = width_left * profile * l_mult
        wr = width_right * profile * r_mult

        # Sample across perpendicular vane width from -wr (right side) to +wl (left side)
        s_min = -int(math.ceil(wr)) - 1
        s_max = int(math.ceil(wl)) + 1
        for s_idx in range(s_min * 2, s_max * 2 + 1):
            s = s_idx * 0.5
            if -wr <= s <= wl:
                px_x = int(round(cx + nx * s))
                px_y = int(round(cy + ny * s))
                # Determine border vs interior shading (top-left lit -> s > 0 is left/lit side, tip is bright)
                is_edge = (s >= wl - 0.75) or (s <= -wr + 0.75) or (t > 0.94) or (t < 0.05)
                prev = vane_pixels.get((px_x, px_y))
                if not is_edge:
                    # Interior pixel overrides edge pixel
                    if s >= 0.6:
                        shade = 6 if t > 0.35 else 5
                    elif s >= -0.5:
                        shade = 5
                    elif s >= -wr + 1.6:
                        shade = 4
                    else:
                        shade = 3
                    vane_pixels[(px_x, px_y)] = ("fill", shade)
                else:
                    if prev is None:
                        edge_shade = 1 if (s > 0 and t > 0.5) else 0
                        vane_pixels[(px_x, px_y)] = ("edge", edge_shade)

    # Render vane pixels
    for (vx, vy), (kind, sh) in vane_pixels.items():
        px(img, vx, vy, white_ramp[sh])

    # Ensure crisp closed outline around every interior vane pixel using white_ramp[0] / [1]
    interior_coords = {pos for pos, (kind, _) in vane_pixels.items() if kind == "fill"}
    for (vx, vy) in interior_coords:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (vx + ox, vy + oy)
            if nb not in interior_coords:
                # Top-left rim gets white_ramp[1], bottom-right rim gets white_ramp[0]
                rim_col = white_ramp[1] if (ox <= 0 and oy <= 0 and vy < 10) else white_ramp[0]
                px(img, nb[0], nb[1], rim_col)

    # Draw central spine/rachis extending from dark lower shaft into pale upper midrib
    for sx, sy, t in shaft_pts:
        if t < 0.32:
            px(img, sx, sy, shaft_ramp[1])
        elif t < 0.62:
            px(img, sx, sy, white_ramp[2])
        elif t < 0.86:
            px(img, sx, sy, white_ramp[4])


def draw_quill_quiver():
    """
    fa-library-quill-quiver: 32x32 px.
    Three broad white goose quills fan from a low cobalt floor pot,
    with dark shafts crossing just above its wide oval mouth.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blue = PAL["blue"]       # cobalt ceramic pot: [0..5]
    navy = PAL["navy"]       # deep cobalt interior & rim shading
    white = PAL["white"]     # broad white goose quill vanes: [0..6]
    kuro = PAL["kuro"]       # dark quill shafts crossing above mouth
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low squat cobalt floor pot
    draw_ellipse_fill(img, 16, 29, 10.5, 2.2, pavement[1])
    draw_ellipse_fill(img, 16, 29, 8.5, 1.4, asphalt[0])
    hline(img, 8, 24, 30, pavement[1])

    # 2. Low cobalt floor pot (y=17..29, x=5..26):
    # Squat wide ceramic silhouette with wide 3/4 top-down oval mouth at y=17..22
    # (~40% of the pot's 13px height is the clearly visible top oval mouth plane!)
    # Pot belly contour per row y=19..29:
    pot_rows = {
        19: (6, 25),
        20: (5, 26),
        21: (5, 26),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (10, 21),
    }

    for y, (lx, rx) in pot_rows.items():
        width = rx - lx
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 29:
                px(img, x, y, blue[0])
            elif y == 28 and (x <= lx + 1 or x >= rx - 1):
                px(img, x, y, blue[0])
            else:
                # Glazed round cobalt belly shading: bright specular band on upper-left
                rel = (x - lx) / float(max(1, width))
                if rel < 0.14:
                    col = blue[2]
                elif rel < 0.38:
                    col = blue[4] if y <= 25 else blue[3]
                elif rel < 0.68:
                    col = blue[2]
                elif rel < 0.86:
                    col = blue[1]
                else:
                    col = navy[1]
                px(img, x, y, col)

    # Glazed cobalt ceramic specular shine & subtle horizontal potter's rib band on pot belly
    rect_fill(img, 8, 23, 11, 25, blue[4])
    px(img, 9, 23, blue[5])
    px(img, 10, 23, blue[5])
    px(img, 9, 24, blue[5])
    # Subtle lighter cobalt shoulder band around y=23
    for x in range(12, 20):
        px(img, x, 23, blue[3])
    # Subtle glazed rim reflex on far right edge so pot looks round, not flat
    vline(img, 25, 22, 25, blue[2])
    # Foot ring groove at y=28
    hline(img, 9, 15, 28, blue[2])
    hline(img, 16, 22, 28, blue[1])

    # Back rim & dark hollow interior of the wide oval mouth (cx=15.5, cy=19.5, rx=10.5, ry=2.8)
    # Outer rolled lip ellipse
    draw_ellipse_fill(img, 15.5, 19.5, 10.6, 2.9, blue[0])
    draw_ellipse_fill(img, 15.5, 19.5, 9.7, 2.2, blue[3])
    # Back lip top-left highlight
    hline(img, 9, 17, 17, blue[4])
    px(img, 11, 17, blue[5])
    px(img, 12, 17, blue[5])
    # Deep interior opening of the wide oval mouth
    draw_ellipse_fill(img, 15.5, 19.6, 8.2, 1.6, navy[0])
    hline(img, 9, 22, 19, kuro[0])
    hline(img, 10, 21, 20, navy[0])
    # Inner back wall catching faint light on right side (since light comes from top-left into hollow)
    hline(img, 17, 22, 19, blue[1])
    px(img, 21, 19, blue[2])

    # 3. THREE BROAD WHITE GOOSE QUILLS fanning cleanly across the upper canvas,
    #    with their dark shafts crossing each other just above the wide oval mouth (around y=15..18)!
    # Geometry of the crossing shafts:
    # - Left-fanning quill: tip up-left at (5, 3), vane base at (11, 13), dark shaft runs down-right
    #   through the crossing zone (15, 17) into the right-center of the oval mouth at (19, 20)!
    # - Right-fanning quill: tip up-right at (27, 4), vane base at (21, 13), dark shaft runs down-left
    #   through the crossing zone (16, 17) into the left-center of the oval mouth at (12, 20)!
    # - Center-tall quill: tip high center at (16, 1), vane base at (16, 12), dark shaft runs down
    #   through the crossing hub (15..16, 16..18) into the center of the mouth at (15, 20)!

    # Draw vanes back-to-front so overlapping edges read crisply:
    # First: Right-fanning broad goose quill (leans right)
    draw_feather_vane(
        img,
        x0=20, y0=13, x1=27, y1=3,
        width_left=3.4, width_right=3.1,
        notch_ts=[("R", 0.55)],
        white_ramp=white, shaft_ramp=kuro
    )

    # Second: Left-fanning broad goose quill (leans left)
    draw_feather_vane(
        img,
        x0=11, y0=13, x1=4, y1=3,
        width_left=3.2, width_right=3.4,
        notch_ts=[("L", 0.52)],
        white_ramp=white, shaft_ramp=kuro
    )

    # Third: Tall central broad goose quill (upright / slight tilt)
    draw_feather_vane(
        img,
        x0=16, y0=12, x1=16, y1=1,
        width_left=3.5, width_right=3.3,
        notch_ts=[("R", 0.60)],
        white_ramp=white, shaft_ramp=kuro
    )

    # 4. Dark quill shafts (calamus) crossing distinctly right above the wide oval mouth (y=13..20)!
    # Clear an unobscured gap between lower feather vanes (y=13) and pot mouth (y=19..20)
    # so the dark crossing X of the three shafts reads unmistakably at 1x!

    # Shaft 1 (from Right quill base (20,13) diagonally down-left into left side of mouth (11,20))
    draw.line([(20, 13), (11, 20)], fill=kuro[0])
    draw.line([(20, 14), (12, 20)], fill=kuro[1])
    px(img, 19, 13, kuro[2])
    px(img, 18, 14, kuro[2])

    # Shaft 3 (from Center quill base (16,12) down into center-right mouth (15,20))
    draw.line([(16, 12), (15, 20)], fill=kuro[0])
    px(img, 16, 13, kuro[2])
    px(img, 16, 14, kuro[2])
    px(img, 15, 15, kuro[1])
    px(img, 15, 18, kuro[1])

    # Shaft 2 (from Left quill base (11,13) diagonally down-right OVER the others into right side of mouth (20,20))
    draw.line([(11, 13), (20, 20)], fill=kuro[0])
    draw.line([(11, 14), (19, 20)], fill=kuro[1])
    # Top-left highlight along the frontmost crossing dark shaft so the overlap is super clear
    px(img, 12, 13, kuro[3])
    px(img, 13, 14, kuro[3])
    px(img, 14, 15, kuro[3])
    px(img, 15, 16, kuro[4])  # crisp highlight right at the crossing nexus above mouth!
    px(img, 16, 17, kuro[3])
    px(img, 17, 18, kuro[2])

    # 5. Redraw the FRONT lower lip of the wide oval cobalt mouth (y=21..22) so the dark shafts
    #    visibly plunge INSIDE the pot behind the front rim!
    hline(img, 7, 24, 21, blue[4])
    hline(img, 9, 17, 21, blue[5])  # bright top-left glazed rim highlight on front lip
    hline(img, 18, 24, 21, blue[3])
    px(img, 6, 20, blue[4])
    px(img, 6, 21, blue[3])
    px(img, 25, 20, blue[2])
    px(img, 25, 21, blue[1])
    # Crisp dark cobalt shadow line directly beneath the rolled front lip
    hline(img, 7, 24, 22, blue[1])
    hline(img, 9, 16, 22, blue[2])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-tilted-dictionary", (32, 32), draw_tilted_dictionary()),
        ("fa-library-owl-bookends", (48, 32), draw_owl_bookends()),
        ("fa-library-quill-quiver", (32, 32), draw_quill_quiver()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()