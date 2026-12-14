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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([min(x0, x1), min(y0, y1), max(x0, x1), max(y0, y1)], fill=color)


def draw_apple_ring(img, cx, y0):
    cream = PAL["cream"]
    straw = PAL["straw"]
    x0 = cx - 2

    # Rounded 5x5 apple ring outline using darkest shade of cream ramp
    hline(img, x0 + 1, x0 + 3, y0, cream[0])
    hline(img, x0 + 1, x0 + 3, y0 + 4, cream[0])
    vline(img, x0, y0 + 1, y0 + 3, cream[0])
    vline(img, x0 + 4, y0 + 1, y0 + 3, cream[0])

    # Top-left lit dried apple slice flesh
    px(img, x0 + 1, y0 + 1, cream[6])
    px(img, x0 + 2, y0 + 1, cream[5])
    px(img, x0 + 3, y0 + 1, cream[4])

    px(img, x0 + 1, y0 + 2, cream[5])
    px(img, x0 + 2, y0 + 2, straw[0])  # Hollow center core hole with twine shadow
    px(img, x0 + 3, y0 + 2, cream[3])

    px(img, x0 + 1, y0 + 3, cream[4])
    px(img, x0 + 2, y0 + 3, cream[3])
    px(img, x0 + 3, y0 + 3, cream[2])


def make_apple_drying_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under stand feet and hanging strings
    hline(img, 1, 5, 30, pave[0])
    hline(img, 2, 4, 30, ink[0])
    px(img, 5, 29, pave[0])

    hline(img, 24, 28, 30, pave[0])
    hline(img, 25, 27, 30, ink[0])
    px(img, 28, 29, pave[0])

    for cx in (8, 14, 20):
        hline(img, cx - 1, cx + 1, 29, pave[0])
        px(img, cx, 29, ink[0])

    # 2. Wooden stand cradle crossbar (y=12..15)
    hline(img, 5, 7, 12, wood[0])
    hline(img, 21, 23, 12, wood[0])
    hline(img, 4, 24, 13, wood[5])  # 3/4 top surface of crossbar
    hline(img, 4, 14, 14, wood[4])
    hline(img, 15, 24, 14, wood[3])
    hline(img, 9, 19, 14, wood[2])  # Cast shadow under barrel belly
    hline(img, 4, 24, 15, wood[0])

    # Left stand upright & 3/4 trestle foot (x=1..4, y=5..29)
    hline(img, 2, 4, 5, wood[0])
    px(img, 2, 6, wood[0])
    px(img, 3, 6, wood[6])
    px(img, 4, 6, wood[5])
    px(img, 2, 7, wood[0])
    px(img, 3, 7, wood[5])
    px(img, 4, 7, wood[0])

    vline(img, 2, 8, 25, wood[0])
    vline(img, 3, 8, 25, wood[4])
    px(img, 3, 13, wood[3])
    px(img, 3, 20, wood[3])
    vline(img, 4, 8, 25, wood[0])
    px(img, 4, 13, wood[5])
    px(img, 4, 14, wood[3])

    hline(img, 1, 4, 25, wood[0])
    px(img, 3, 25, wood[4])
    px(img, 1, 26, wood[0])
    px(img, 2, 26, wood[6])
    px(img, 3, 26, wood[5])
    px(img, 4, 26, wood[0])
    px(img, 1, 27, wood[0])
    px(img, 2, 27, wood[5])
    px(img, 3, 27, wood[4])
    px(img, 4, 27, wood[0])
    px(img, 1, 28, wood[0])
    px(img, 2, 28, wood[3])
    px(img, 3, 28, wood[2])
    px(img, 4, 28, wood[0])
    hline(img, 1, 4, 29, wood[0])

    # Right stand upright & 3/4 trestle foot (x=24..27, y=5..29)
    hline(img, 24, 26, 5, wood[0])
    px(img, 24, 6, wood[0])
    px(img, 25, 6, wood[5])
    px(img, 26, 6, wood[0])
    px(img, 24, 7, wood[0])
    px(img, 25, 7, wood[4])
    px(img, 26, 7, wood[0])

    vline(img, 24, 8, 25, wood[0])
    px(img, 24, 13, wood[4])
    px(img, 24, 14, wood[2])
    vline(img, 25, 8, 25, wood[3])
    px(img, 25, 12, wood[2])
    px(img, 25, 19, wood[2])
    vline(img, 26, 8, 25, wood[0])

    hline(img, 24, 27, 25, wood[0])
    px(img, 25, 25, wood[3])
    px(img, 24, 26, wood[0])
    px(img, 25, 26, wood[4])
    px(img, 26, 26, wood[5])
    px(img, 27, 26, wood[0])
    px(img, 24, 27, wood[0])
    px(img, 25, 27, wood[3])
    px(img, 26, 27, wood[4])
    px(img, 27, 27, wood[0])
    px(img, 24, 28, wood[0])
    px(img, 25, 28, wood[2])
    px(img, 26, 28, wood[1])
    px(img, 27, 28, wood[0])
    hline(img, 24, 27, 29, wood[0])

    # 3. Solid closed wooden drum barrel lying on its side (x=5..23, y=1..13)
    # Outer cedar[0] barrel outline
    hline(img, 8, 20, 1, cedar[0])
    hline(img, 6, 7, 2, cedar[0])
    hline(img, 21, 22, 2, cedar[0])
    vline(img, 5, 3, 11, cedar[0])
    vline(img, 23, 3, 11, cedar[0])
    hline(img, 6, 7, 12, cedar[0])
    hline(img, 21, 22, 12, cedar[0])
    hline(img, 8, 20, 13, cedar[0])

    # Closed left wooden barrel head (recessed 3/4 end cap, no open hole)
    vline(img, 6, 3, 6, cedar[3])
    vline(img, 6, 7, 11, cedar[2])
    vline(img, 22, 3, 6, cedar[3])
    vline(img, 22, 7, 11, cedar[1])

    # Solid closed horizontal staves: top plane (y=2..6) and front face (y=7..12)
    hline(img, 8, 15, 2, cedar[6])
    hline(img, 16, 20, 2, cedar[5])

    hline(img, 7, 14, 3, cedar[6])
    hline(img, 15, 21, 3, cedar[5])

    hline(img, 7, 15, 4, cedar[4])  # Top stave seam
    hline(img, 16, 21, 4, cedar[3])

    hline(img, 7, 16, 5, cedar[5])
    hline(img, 17, 21, 5, cedar[4])

    hline(img, 7, 12, 6, cedar[5])
    hline(img, 13, 21, 6, cedar[4])

    hline(img, 7, 15, 7, cedar[3])  # Middle stave seam
    hline(img, 16, 21, 7, cedar[2])

    hline(img, 7, 13, 8, cedar[4])
    hline(img, 14, 21, 8, cedar[3])

    hline(img, 7, 16, 9, cedar[3])
    hline(img, 17, 21, 9, cedar[2])

    hline(img, 7, 14, 10, cedar[2])  # Lower stave seam
    hline(img, 15, 21, 10, cedar[1])

    hline(img, 7, 15, 11, cedar[2])
    hline(img, 16, 21, 11, cedar[1])

    hline(img, 8, 20, 12, cedar[1])

    # Curved vertical steel barrel hoops (x=8..10 and x=18..20)
    for hx in (9, 19):
        px(img, hx, 1, steel[0])
        px(img, hx + 1, 1, steel[0])
        px(img, hx, 2, steel[5])
        px(img, hx + 1, 2, steel[3])

        for y, s_main, s_edge in (
            (3, steel[5], steel[2]),
            (4, steel[6], steel[3]),
            (5, steel[5], steel[2]),
            (6, steel[4], steel[1]),
            (7, steel[4], steel[2]),
            (8, steel[3], steel[1]),
            (9, steel[4], steel[1]),
            (10, steel[2], steel[1]),
            (11, steel[2], steel[0]),
        ):
            px(img, hx - 1, y, s_main)
            px(img, hx, y, s_edge)

        px(img, hx - 1, 6, steel[6])  # Upper rivet
        px(img, hx - 1, 9, steel[5])  # Lower rivet

        px(img, hx, 12, steel[1])
        px(img, hx + 1, 12, steel[0])
        px(img, hx, 13, steel[0])
        px(img, hx + 1, 13, steel[0])

    # Small closed steel hatch clasp on center staves
    rect(img, 13, 6, 15, 8, steel[1])
    px(img, 13, 6, steel[5])
    px(img, 14, 6, steel[5])
    px(img, 14, 7, steel[6])
    px(img, 13, 7, steel[3])

    # 4. Steel axle & hand crank on right
    # Left axle bearing
    px(img, 3, 7, steel[5])
    px(img, 4, 7, steel[4])
    px(img, 5, 7, steel[3])
    px(img, 3, 8, steel[2])
    px(img, 4, 8, steel[1])
    px(img, 5, 8, steel[0])

    # Right axle & vertical crank arm
    px(img, 24, 7, steel[4])
    px(img, 25, 7, steel[5])
    px(img, 24, 8, steel[1])
    px(img, 25, 8, steel[2])

    px(img, 27, 6, steel[0])
    px(img, 26, 7, steel[4])
    px(img, 27, 7, steel[5])
    px(img, 28, 7, steel[0])
    px(img, 26, 8, steel[2])
    px(img, 27, 8, steel[3])
    px(img, 28, 8, steel[0])

    for y in (9, 10):
        px(img, 26, y, steel[0])
        px(img, 27, y, steel[4])
        px(img, 28, y, steel[0])

    px(img, 26, 11, steel[0])
    px(img, 27, 11, steel[3])
    hline(img, 28, 30, 11, wood[0])

    px(img, 26, 12, steel[0])
    px(img, 27, 12, steel[3])
    px(img, 28, 12, wood[6])
    px(img, 29, 12, wood[5])
    px(img, 30, 12, wood[0])

    px(img, 26, 13, steel[0])
    px(img, 27, 13, steel[2])
    px(img, 28, 13, wood[3])
    px(img, 29, 13, wood[2])
    px(img, 30, 13, wood[0])

    px(img, 27, 14, steel[0])
    hline(img, 28, 29, 14, wood[0])

    # 5. Three strings of apple ring slices hanging in a row below the stand
    for cx in (8, 14, 20):
        # Twine tie on crossbar and vertical twine segments
        px(img, cx, 15, straw[2])
        px(img, cx + 1, 15, straw[0])
        px(img, cx, 16, straw[3])
        px(img, cx + 1, 16, straw[0])

        draw_apple_ring(img, cx, 17)

        px(img, cx, 22, straw[3])
        px(img, cx + 1, 22, straw[0])

        draw_apple_ring(img, cx, 23)

    return img


def make_hunters_glove_cubby():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    fwood = PAL["floorwood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the rectangular box
    hline(img, 3, 29, 29, ink[0])
    px(img, 2, 29, pave[0])
    px(img, 30, 29, pave[0])
    px(img, 30, 28, ink[0])
    px(img, 30, 27, pave[0])

    # 2. Simple square-cornered wooden box outer shell (x=2..29, y=3..28)
    rect(img, 2, 3, 29, 28, cedar[0])

    # 3/4 Top plane (y=4..11, ~35% of box height)
    rect(img, 3, 4, 28, 6, cedar[5])
    hline(img, 3, 17, 4, cedar[6])
    hline(img, 3, 10, 5, cedar[6])
    hline(img, 23, 28, 5, cedar[4])
    hline(img, 21, 28, 6, cedar[4])
    hline(img, 11, 14, 5, cedar[4])  # Subtle plank wood grain
    hline(img, 18, 21, 4, cedar[4])

    # Plank seam across top plane
    hline(img, 3, 20, 7, cedar[3])
    hline(img, 21, 28, 7, cedar[2])

    # Front top plank (y=8..10) + front top rim bevel highlight (y=11)
    rect(img, 3, 8, 28, 10, cedar[5])
    hline(img, 3, 15, 8, cedar[6])
    hline(img, 20, 28, 9, cedar[4])
    hline(img, 18, 28, 10, cedar[4])
    hline(img, 8, 12, 9, cedar[4])  # Wood grain

    # Carpenter box corner joinery dowels on top
    for dx, dy in ((4, 5), (27, 5), (4, 10), (27, 10)):
        px(img, dx, dy, cedar[2])

    hline(img, 3, 21, 11, cedar[6])
    hline(img, 22, 28, 11, cedar[5])

    # Front face frame: top board (y=12..13), walls, center divider, bottom board (y=26..28)
    hline(img, 3, 18, 12, cedar[4])
    hline(img, 19, 28, 12, cedar[3])

    # Left wall (x=2..4)
    vline(img, 3, 13, 22, cedar[4])
    vline(img, 3, 23, 27, cedar[3])
    px(img, 4, 12, cedar[4])
    px(img, 4, 27, cedar[3])
    px(img, 3, 14, cedar[2])
    px(img, 3, 26, cedar[2])

    # Center divider between the two cubbies (x=14..17)
    vline(img, 15, 13, 26, cedar[4])
    vline(img, 16, 13, 26, cedar[3])
    vline(img, 16, 21, 26, cedar[2])

    # Right wall (x=27..29)
    vline(img, 28, 13, 20, cedar[3])
    vline(img, 28, 21, 27, cedar[2])
    px(img, 27, 12, cedar[3])
    px(img, 27, 27, cedar[2])
    px(img, 28, 14, cedar[1])
    px(img, 28, 26, cedar[1])

    # Bottom board (y=26..27 above y=28 cedar[0] outline)
    hline(img, 5, 13, 26, cedar[5])  # Left cubby front shelf lip highlight
    hline(img, 18, 26, 26, cedar[4])  # Right cubby front shelf lip highlight
    px(img, 4, 26, cedar[4])
    px(img, 14, 26, cedar[4])
    px(img, 17, 26, cedar[3])
    px(img, 27, 26, cedar[3])

    hline(img, 3, 17, 27, cedar[3])
    hline(img, 18, 28, 27, cedar[2])

    # 3. Two open rectangular cubby interiors side by side (x=5..13 and x=18..26, y=14..25)
    for x0 in (5, 18):
        x1 = x0 + 8
        # Deep shadowed recessed back wall (y=14..19)
        rect(img, x0, 14, x1, 15, dwood[0])
        rect(img, x0, 16, x1, 17, dwood[1])
        vline(img, x0, 16, 17, dwood[0])
        hline(img, x0, x1, 18, dwood[2])
        hline(img, x0, x0 + 1, 18, dwood[1])
        hline(img, x0, x1, 19, dwood[1])

        # Flat interior cubby floor plane (y=20..25)
        rect(img, x0, 20, x1, 21, cedar[1])
        vline(img, x0, 20, 21, dwood[2])
        rect(img, x0, 22, x1, 23, cedar[2])
        vline(img, x0, 22, 24, cedar[1])
        hline(img, x0, x0 + 2, 24, cedar[2])
        hline(img, x0 + 3, x1, 24, cedar[3])
        hline(img, x0, x0 + 1, 25, cedar[2])
        hline(img, x0 + 2, x1, 25, cedar[3])

    # 4. Folded brown leather gloves lying flat on the floor inside each cubby
    # Left cubby folded leather glove (x=6..12, y=19..24)
    left_glove = [
        (7, 19, 0), (8, 19, 0), (9, 19, 0), (10, 19, 0),
        (6, 20, 0), (7, 20, 5), (8, 20, 4), (9, 20, 4), (10, 20, 3), (11, 20, 0),
        (6, 21, 0), (7, 21, 4), (8, 21, 3), (9, 21, 4), (10, 21, 3), (11, 21, 3), (12, 21, 0),
        (6, 22, 0), (7, 22, 1), (8, 22, 1), (9, 22, 4), (10, 22, 3), (11, 22, 1), (12, 22, 0),
        (7, 23, 0), (8, 23, 2), (9, 23, 2), (10, 23, 1), (11, 23, 2), (12, 23, 0),
        (8, 24, 0), (9, 24, 0), (10, 24, 0), (11, 24, 0),
    ]
    for gx, gy, shade in left_glove:
        px(img, gx, gy, fwood[shade])

    # Right cubby folded leather glove (x=19..25, y=19..24)
    right_glove = [
        (21, 19, 0), (22, 19, 0), (23, 19, 0), (24, 19, 0),
        (20, 20, 0), (21, 20, 5), (22, 20, 4), (23, 20, 4), (24, 20, 3), (25, 20, 0),
        (19, 21, 0), (20, 21, 5), (21, 21, 3), (22, 21, 4), (23, 21, 4), (24, 21, 3), (25, 21, 0),
        (19, 22, 0), (20, 22, 1), (21, 22, 2), (22, 22, 1), (23, 22, 4), (24, 22, 2), (25, 22, 0),
        (20, 23, 0), (21, 23, 2), (22, 23, 2), (23, 23, 2), (24, 23, 1), (25, 23, 0),
        (21, 24, 0), (22, 24, 0), (23, 24, 0), (24, 24, 0),
    ]
    for gx, gy, shade in right_glove:
        px(img, gx, gy, fwood[shade])

    return img


def verify_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-apple-drying-drum": make_apple_drying_drum(),
        "fa-hunters-glove-cubby": make_hunters_glove_cubby(),
    }

    for sprite_id, img in sprites.items():
        verify_sprite(img, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()