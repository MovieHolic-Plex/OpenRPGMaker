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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, col)


def line(img, x0, y0, x1, y1, col):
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


def draw_arched_pack_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    _draw = ImageDraw.Draw(img)

    pine = PAL["cedar"]
    leath = PAL["wood"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    sh_soft = PAL["pavement"][0]
    sh_deep = PAL["ink"][0]

    # 1. Contact shadow under wide-braced legs & mud-floor skids
    hline(img, 3, 9, 26, sh_soft)
    hline(img, 22, 28, 26, sh_soft)
    hline(img, 2, 29, 27, sh_soft)
    hline(img, 4, 8, 27, sh_deep)
    hline(img, 23, 27, 27, sh_deep)
    hline(img, 2, 29, 28, sh_soft)
    hline(img, 6, 25, 28, sh_deep)
    hline(img, 1, 8, 29, sh_soft)
    hline(img, 23, 30, 29, sh_soft)
    hline(img, 2, 7, 29, sh_deep)
    hline(img, 24, 29, 29, sh_deep)
    hline(img, 2, 7, 30, sh_soft)
    hline(img, 24, 29, 30, sh_soft)

    # 2. Back wide-splayed pine legs & side mud-floor stretcher rails
    # Back-left leg & mud shoe
    for dy, x0 in enumerate([6, 5, 5, 4]):
        y = 21 + dy
        put(img, x0, y, pine[0])
        put(img, x0 + 1, y, pine[3])
        put(img, x0 + 2, y, pine[2])
        put(img, x0 + 3, y, pine[0])
    rect(img, 3, 24, 7, 26, pine[0])
    hline(img, 4, 6, 25, pine[3])

    # Back-right leg & mud shoe
    for dy, x0 in enumerate([22, 23, 23, 24]):
        y = 21 + dy
        put(img, x0, y, pine[0])
        put(img, x0 + 1, y, pine[2])
        put(img, x0 + 2, y, pine[1])
        put(img, x0 + 3, y, pine[0])
    rect(img, 24, 24, 28, 26, pine[0])
    hline(img, 25, 27, 25, pine[2])

    # Side diagonal braces connecting back mud-feet to front mud-feet
    line(img, 4, 25, 3, 27, pine[0])
    line(img, 5, 25, 4, 27, pine[3])
    line(img, 6, 25, 5, 27, pine[0])

    line(img, 25, 25, 26, 27, pine[0])
    line(img, 26, 25, 27, 27, pine[2])
    line(img, 27, 25, 28, 27, pine[0])

    # 3. Back pine uprights & low plank back
    # Vertical back posts
    for px0, lit, mid in [(7, pine[5], pine[3]), (22, pine[4], pine[2])]:
        rect(img, px0, 2, px0 + 2, 11, pine[0])
        put(img, px0 + 1, 2, lit)
        vline(img, px0 + 1, 3, 10, mid)

    # Low horizontal pine plank back (x: 5..26, y: 3..9)
    hline(img, 6, 25, 3, pine[0])
    put(img, 5, 4, pine[0])
    hline(img, 6, 17, 4, pine[6])
    hline(img, 18, 25, 4, pine[5])
    put(img, 26, 4, pine[0])

    for y in range(5, 9):
        put(img, 5, y, pine[0])
        hline(img, 6, 19, y, pine[4])
        hline(img, 20, 25, y, pine[3])
        put(img, 26, y, pine[0])

    # Wood grain details on low plank back
    hline(img, 7, 15, 5, pine[5])
    hline(img, 11, 22, 7, pine[2])
    hline(img, 8, 13, 8, pine[3])
    hline(img, 6, 25, 9, pine[0])

    # 4. Square pine seat (strict 3/4 top-down top plane y: 11..18 + front apron y: 19..22)
    seat_spans = {
        11: (7, 24),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
    }
    hline(img, 7, 24, 11, pine[0])
    for y in range(12, 19):
        x1, x2 = seat_spans[y]
        put(img, x1, y, pine[0])
        put(img, x2, y, pine[0])
        for x in range(x1 + 1, x2):
            if y in (14, 17):
                # Plank seam grooves across square pine seat
                col = pine[3] if x < 18 else pine[2]
            else:
                if x < 11:
                    col = pine[5]
                elif x < 20:
                    col = pine[4] if y < 18 else pine[5]
                else:
                    col = pine[3]
            put(img, x, y, col)

    # Top-left highlight & subtle wood grain / knot on pine seat top
    hline(img, 8, 16, 12, pine[5])
    hline(img, 7, 17, 18, pine[6])
    put(img, 14, 15, pine[3])
    put(img, 15, 15, pine[5])
    put(img, 19, 13, pine[3])

    # Cast shadow under the two arched leather straps onto the seat edges
    for y in range(12, 18):
        put(img, 8, y, pine[2])
        put(img, 9, y, pine[3])
        put(img, 22, y, pine[2])
        put(img, 23, y, pine[1])

    # Front thickness apron of square pine seat (y: 19..22)
    put(img, 5, 19, pine[0])
    hline(img, 6, 17, 19, pine[5])
    hline(img, 18, 25, 19, pine[4])
    put(img, 26, 19, pine[0])

    for y in (20, 21):
        put(img, 5, y, pine[0])
        hline(img, 6, 16, y, pine[3])
        hline(img, 17, 25, y, pine[2])
        put(img, 26, y, pine[0])
    # Plank end-grain ticks on front apron
    put(img, 12, 20, pine[2])
    put(img, 19, 20, pine[1])
    hline(img, 5, 26, 22, pine[0])

    # 5. Front wide-braced legs & muddy-floor crossbar stretcher
    # Wide front mud-brace stretcher (y: 25..27, x: 5..26) + diagonal knee gussets
    hline(img, 6, 25, 25, pine[0])
    hline(img, 6, 16, 26, pine[4])
    hline(img, 17, 25, 26, pine[3])
    hline(img, 6, 25, 27, pine[0])

    # Diagonal knee braces under seat corners
    put(img, 8, 23, pine[3])
    put(img, 9, 23, pine[0])
    put(img, 9, 24, pine[3])
    put(img, 10, 24, pine[0])

    put(img, 22, 23, pine[0])
    put(img, 23, 23, pine[2])
    put(img, 21, 24, pine[0])
    put(img, 22, 24, pine[2])

    # Front-left wide-splayed leg + broad flat mud pad
    fl_rows = [
        (22, 5, 8),
        (23, 4, 7),
        (24, 4, 7),
        (25, 3, 6),
        (26, 3, 6),
    ]
    for y, x1, x2 in fl_rows:
        put(img, x1, y, pine[0])
        put(img, x1 + 1, y, pine[5])
        put(img, x1 + 2, y, pine[4])
        put(img, x2, y, pine[0])
    rect(img, 2, 27, 7, 29, pine[0])
    hline(img, 3, 5, 28, pine[5])
    put(img, 6, 28, pine[4])

    # Front-right wide-splayed leg + broad flat mud pad
    fr_rows = [
        (22, 23, 26),
        (23, 24, 27),
        (24, 24, 27),
        (25, 25, 28),
        (26, 25, 28),
    ]
    for y, x1, x2 in fr_rows:
        put(img, x1, y, pine[0])
        put(img, x1 + 1, y, pine[3])
        put(img, x1 + 2, y, pine[2])
        put(img, x2, y, pine[0])
    rect(img, 24, 27, 29, 29, pine[0])
    hline(img, 25, 27, 28, pine[3])
    put(img, 28, 28, pine[2])

    # 6. Two broad leather shoulder straps curving into arms
    # Left broad shoulder-strap arm
    left_strap = {
        4: [leath[0], leath[5], leath[5], leath[0]],
        5: [leath[0], leath[6], steel[5], leath[4], leath[0]],
        6: [leath[0], leath[6], leath[5], leath[5], leath[3], leath[0]],
        7: [leath[0], leath[6], leath[5], leath[5], leath[2], leath[0]],
        8: [leath[0], leath[6], cream[4], leath[5], leath[4], leath[1], leath[0]],
        9: [leath[0], leath[6], leath[5], leath[5], leath[4], leath[1], leath[0]],
        10: [leath[0], leath[5], cream[4], leath[5], leath[3], leath[1], leath[0]],
        11: [leath[0], leath[5], leath[4], leath[4], leath[2], leath[0]],
        12: [leath[0], leath[5], cream[4], leath[4], leath[2], leath[0]],
        13: [leath[0], leath[4], leath[4], leath[3], leath[0]],
        14: [brass[0], brass[5], brass[5], brass[3], brass[0]],
        15: [brass[0], brass[4], brass[5], leath[2], brass[0]],
        16: [brass[0], brass[4], brass[3], brass[2], brass[0]],
        17: [leath[0], leath[4], leath[4], leath[3], leath[0]],
        18: [leath[0], leath[4], cream[3], leath[2], leath[0]],
        19: [leath[0], leath[3], steel[5], leath[2], leath[0]],
        20: [leath[0], leath[0], leath[0]],
    }
    left_x0 = {
        4: 6, 5: 5, 6: 4, 7: 3, 8: 2, 9: 2, 10: 2,
        11: 2, 12: 2, 13: 3, 14: 3, 15: 3, 16: 3,
        17: 4, 18: 4, 19: 4, 20: 5,
    }
    for y, pixels in left_strap.items():
        x0 = left_x0[y]
        for i, col in enumerate(pixels):
            put(img, x0 + i, y, col)

    # Right broad shoulder-strap arm (mirrored geometry, shaded for top-left light)
    right_strap = {
        4: [leath[0], leath[5], leath[4], leath[0]],
        5: [leath[0], leath[5], steel[4], leath[3], leath[0]],
        6: [leath[0], leath[2], leath[5], leath[4], leath[3], leath[0]],
        7: [leath[0], leath[1], leath[5], leath[4], leath[3], leath[0]],
        8: [leath[0], leath[1], leath[5], leath[4], cream[3], leath[3], leath[0]],
        9: [leath[0], leath[1], leath[5], leath[4], leath[4], leath[2], leath[0]],
        10: [leath[0], leath[1], leath[4], leath[4], cream[3], leath[2], leath[0]],
        11: [leath[0], leath[2], leath[4], leath[3], leath[2], leath[0]],
        12: [leath[0], leath[2], leath[4], cream[3], leath[2], leath[0]],
        13: [leath[0], leath[4], leath[3], leath[2], leath[0]],
        14: [brass[0], brass[4], brass[4], brass[2], brass[0]],
        15: [brass[0], leath[2], brass[4], brass[2], brass[0]],
        16: [brass[0], brass[3], brass[2], brass[1], brass[0]],
        17: [leath[0], leath[3], leath[3], leath[2], leath[0]],
        18: [leath[0], leath[3], cream[2], leath[1], leath[0]],
        19: [leath[0], leath[2], steel[4], leath[1], leath[0]],
        20: [leath[0], leath[0], leath[0]],
    }
    for y, pixels in right_strap.items():
        w_row = len(pixels)
        x0 = 32 - left_x0[y] - w_row
        for i, col in enumerate(pixels):
            put(img, x0 + i, y, col)

    return img


def draw_saddlebag_boot_bin():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _draw = ImageDraw.Draw(img)

    pine = PAL["cedar"]
    tan = PAL["cha"]
    boot = PAL["darkwood"]
    brass = PAL["yellow"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    sh_soft = PAL["pavement"][0]
    sh_deep = PAL["ink"][0]

    # 1. Contact shadow beneath low pine foot & straddling bags
    hline(img, 5, 42, 27, sh_soft)
    hline(img, 4, 43, 28, sh_soft)
    hline(img, 7, 40, 28, sh_deep)
    hline(img, 4, 42, 29, sh_soft)
    hline(img, 5, 26, 29, sh_deep)
    hline(img, 5, 25, 30, sh_soft)

    # 2. Low pine trestle foot (back saddle-rail tip + wide low pine base + center post)
    # Back tip of pine saddle-bar peeking out behind leather yoke
    hline(img, 22, 26, 2, pine[0])
    for y in (3, 4):
        put(img, 22, y, pine[0])
        put(img, 23, y, pine[5])
        put(img, 24, y, pine[4])
        put(img, 25, y, pine[3])
        put(img, 26, y, pine[0])

    # Right pine foot rail & flared end foot (x: 26..43, y: 23..28)
    rect(img, 26, 24, 38, 27, pine[0])
    hline(img, 27, 37, 25, pine[4])
    hline(img, 27, 37, 26, pine[2])
    rect(img, 38, 23, 43, 28, pine[0])
    hline(img, 39, 42, 24, pine[5])
    hline(img, 39, 42, 25, pine[3])
    hline(img, 39, 42, 26, pine[2])
    hline(img, 39, 42, 27, pine[1])

    # Left pine foot rail & flared end foot (x: 4..21, y: 24..29)
    rect(img, 9, 25, 21, 28, pine[0])
    hline(img, 10, 20, 26, pine[4])
    hline(img, 10, 20, 27, pine[3])
    rect(img, 4, 24, 9, 29, pine[0])
    hline(img, 5, 8, 25, pine[6])
    hline(img, 5, 8, 26, pine[4])
    hline(img, 5, 8, 27, pine[3])
    hline(img, 5, 8, 28, pine[2])

    # Center pine saddle-beam protruding at front between the straddling saddlebags
    rect(img, 21, 18, 26, 28, pine[0])
    for y in range(19, 23):
        put(img, 22, y, pine[6] if y == 19 else pine[5])
        put(img, 23, y, pine[5])
        put(img, 24, y, pine[5] if y < 21 else pine[4])
        put(img, 25, y, pine[4])
    hline(img, 22, 25, 23, pine[6])
    for y in range(24, 28):
        hline(img, 22, 25, y, pine[3])
    put(img, 22, 24, pine[4])
    put(img, 23, 25, pine[2])
    put(img, 24, 26, pine[2])

    # 3. Center deep-tan leather yoke straddling the pine saddle-beam (x: 20..27, y: 5..18)
    hline(img, 21, 26, 5, tan[0])
    for y in range(6, 13):
        put(img, 20, y, tan[0])
        put(img, 21, y, tan[6])
        hline(img, 22, 25, y, tan[5])
        put(img, 26, y, tan[4])
        put(img, 27, y, tan[0])
        if y in (7, 9, 11):
            put(img, 22, y, tan[2])
            put(img, 23, y, tan[7])
            put(img, 24, y, tan[7])
            put(img, 25, y, tan[2])
    for y, shade in [(13, tan[4]), (14, tan[4]), (15, tan[3]), (16, tan[3]), (17, tan[2])]:
        put(img, 21, y, tan[0])
        hline(img, 22, 25, y, shade)
        put(img, 26, y, tan[0])
    hline(img, 21, 26, 18, tan[0])

    # 4. Right deep-tan saddlebag (x: 26..40, y: 5..24) + outward-folded right flap
    # Open top mouth of right bag (3/4 view)
    hline(img, 28, 38, 5, tan[0])
    put(img, 27, 6, tan[0])
    hline(img, 28, 38, 6, tan[5])
    put(img, 39, 6, tan[0])
    for y in range(7, 12):
        put(img, 26, y, tan[0])
        put(img, 27, y, tan[5])
        for x in range(28, 39):
            if y == 7 or x == 28:
                put(img, x, y, tan[0])
            elif y < 10:
                put(img, x, y, tan[1])
            else:
                put(img, x, y, tan[2])
        put(img, 39, y, tan[4])
        put(img, 40, y, tan[0])

    # Front rolled leather rim of right bag opening
    put(img, 26, 12, tan[0])
    hline(img, 27, 34, 12, tan[6])
    hline(img, 35, 39, 12, tan[5])
    put(img, 40, 12, tan[0])

    # Plump front pouch wall of right saddlebag (y: 13..24)
    for y in range(13, 24):
        x1 = 27 if y == 23 else 26
        x2 = 39 if y == 23 else 40
        put(img, x1, y, tan[0])
        put(img, x2, y, tan[0])
        for x in range(x1 + 1, x2):
            if y == 22 or x >= x2 - 2:
                col = tan[2]
            elif y >= 20 or x >= 36:
                col = tan[3]
            elif y <= 15 and x <= 34:
                col = tan[5]
            else:
                col = tan[4]
            put(img, x, y, col)
    hline(img, 28, 38, 24, tan[0])

    # Right bag perimeter stitching & vertical buckle strap
    for sx, sy in [(28, 15), (28, 18), (28, 21), (30, 22), (36, 22), (38, 19), (38, 15)]:
        put(img, sx, sy, tan[7])
    for y in range(13, 23):
        put(img, 32, y, tan[3])
        put(img, 33, y, tan[5])
        put(img, 34, y, tan[2])
    # Brass buckle on right bag
    rect(img, 32, 17, 34, 19, brass[0])
    put(img, 32, 17, brass[4])
    put(img, 33, 17, brass[5])
    put(img, 33, 18, brass[4])
    put(img, 32, 19, brass[3])
    put(img, 33, 19, brass[3])

    # Right flap folded outward (x: 39..46, y: 6..19)
    r_flap = [
        (6, 39, 42),
        (7, 39, 44),
        (8, 40, 45),
        (9, 40, 46),
        (10, 40, 46),
        (11, 40, 46),
        (12, 40, 46),
        (13, 40, 46),
        (14, 40, 46),
        (15, 40, 45),
        (16, 40, 45),
        (17, 41, 44),
        (18, 41, 43),
    ]
    for y, x1, x2 in r_flap:
        for x in range(x1, x2 + 1):
            if y == 6 or y == 18 or x == x2 or (y >= 13 and x == x1):
                put(img, x, y, tan[0])
            elif y <= 10:
                put(img, x, y, tan[6] if x < x2 - 1 else tan[5])
            elif y <= 14:
                put(img, x, y, tan[5] if x < x2 - 1 else tan[4])
            else:
                put(img, x, y, tan[4] if x < x2 - 1 else tan[3])
    for sx, sy in [(42, 8), (44, 10), (44, 13), (43, 16)]:
        put(img, sx, sy, tan[7])
    # Brass latch loop at tip of right outward-folded flap
    put(img, 42, 18, brass[4])
    put(img, 43, 18, brass[2])
    put(img, 42, 19, brass[5])
    put(img, 43, 19, brass[0])

    # 5. Left (near) deep-tan saddlebag (x: 7..21, y: 7..26) + outward-folded flap + broad boot toe
    # Open near mouth
    hline(img, 9, 19, 7, tan[0])
    put(img, 8, 8, tan[0])
    hline(img, 9, 19, 8, tan[6])
    put(img, 20, 8, tan[0])
    for y in range(9, 14):
        put(img, 7, y, tan[0])
        put(img, 8, y, tan[6])
        for x in range(9, 20):
            put(img, x, y, tan[0] if y <= 10 else tan[1])
        put(img, 20, y, tan[5])
        put(img, 21, y, tan[0])

    # Broad dark-leather boot toe visible inside the near opening (x: 10..19, y: 6..13)
    # Boot ankle/vamp rising slightly on right side of opening
    hline(img, 16, 18, 6, boot[0])
    put(img, 15, 7, boot[0])
    put(img, 16, 7, boot[3])
    put(img, 17, 7, brass[4])  # top lace eyelet
    put(img, 18, 7, boot[2])
    put(img, 19, 7, boot[0])

    # Broad rounded bulbous toe box pointing forward/up-left
    hline(img, 11, 14, 8, boot[0])
    put(img, 15, 8, boot[4])
    put(img, 16, 8, brass[4])  # second lace eyelet
    put(img, 17, 8, boot[3])
    put(img, 18, 8, boot[2])
    put(img, 19, 8, boot[0])

    boot_rows = {
        9: [boot[0], boot[4], soil[4], boot[5], boot[4], boot[4], boot[3], boot[2], boot[1], boot[0]],
        10: [boot[0], boot[4], boot[5], boot[4], boot[2], boot[2], boot[2], boot[3], boot[1], boot[0]],
        11: [boot[0], boot[4], boot[4], boot[4], boot[3], boot[3], boot[2], boot[2], boot[1], boot[0]],
        12: [boot[0], straw[4], cream[3], cream[3], straw[4], straw[3], boot[2], boot[1], boot[0]],
        13: [boot[0], boot[1], boot[1], boot[1], boot[1], boot[1], boot[0], boot[0]],
    }
    for y, cols in boot_rows.items():
        for i, col in enumerate(cols):
            put(img, 10 + i, y, col)

    # Front rolled leather rim of near saddlebag overlapping bottom of boot
    put(img, 7, 14, tan[0])
    hline(img, 8, 16, 14, tan[7])
    hline(img, 17, 20, 14, tan[6])
    put(img, 21, 14, tan[0])

    # Plump front pouch wall of near saddlebag (y: 15..26)
    for y in range(15, 26):
        x1 = 8 if y == 25 else 7
        x2 = 20 if y == 25 else 21
        put(img, x1, y, tan[0])
        put(img, x2, y, tan[0])
        for x in range(x1 + 1, x2):
            if y == 24 or x >= x2 - 2:
                col = tan[2]
            elif y >= 22 or x >= 18:
                col = tan[3]
            elif y <= 17 and x <= 15:
                col = tan[6] if (y == 15 and x <= 12) else tan[5]
            else:
                col = tan[4]
            put(img, x, y, col)
    hline(img, 9, 19, 26, tan[0])

    # Near bag perimeter stitching & vertical buckle strap
    for sx, sy in [(9, 17), (9, 20), (9, 23), (11, 24), (17, 24), (19, 21), (19, 17)]:
        put(img, sx, sy, tan[7])
    for y in range(15, 25):
        put(img, 13, y, tan[3])
        put(img, 14, y, tan[6] if y < 19 else tan[5])
        put(img, 15, y, tan[2])
    rect(img, 13, 19, 15, 21, brass[0])
    put(img, 13, 19, brass[5])
    put(img, 14, 19, brass[5])
    put(img, 14, 20, brass[4])
    put(img, 13, 21, brass[3])
    put(img, 14, 21, brass[4])

    # Left flap folded outward (x: 1..8, y: 8..21)
    l_flap = [
        (8, 5, 8),
        (9, 3, 8),
        (10, 2, 7),
        (11, 1, 7),
        (12, 1, 7),
        (13, 1, 7),
        (14, 1, 7),
        (15, 1, 7),
        (16, 1, 7),
        (17, 2, 7),
        (18, 2, 7),
        (19, 3, 6),
        (20, 4, 6),
    ]
    for y, x1, x2 in l_flap:
        for x in range(x1, x2 + 1):
            if y == 8 or y == 20 or x == x1 or (y >= 15 and x == x2):
                put(img, x, y, tan[0])
            elif y <= 12:
                put(img, x, y, tan[7] if x <= x1 + 2 else tan[6])
            elif y <= 16:
                put(img, x, y, tan[6] if x <= x1 + 2 else tan[5])
            else:
                put(img, x, y, tan[5] if x <= x1 + 1 else tan[4])
    for sx, sy in [(4, 10), (3, 12), (3, 15), (4, 18)]:
        put(img, sx, sy, tan[7])
    # Brass latch loop at tip of left outward-folded flap
    put(img, 4, 20, brass[5])
    put(img, 5, 20, brass[3])
    put(img, 4, 21, brass[4])
    put(img, 5, 21, brass[0])

    return img


def runner_curve_y(x):
    # Smooth symmetric curved runner profile across x in 2..45
    d = min(abs(x - 23), abs(x - 24))
    if d <= 5:
        return 26
    if d <= 10:
        return 25
    if d <= 14:
        return 24
    if d <= 17:
        return 23
    if d <= 19:
        return 22
    return 21


def draw_canoe_paddle_cradle():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    _draw = ImageDraw.Draw(img)

    pine = PAL["cedar"]
    pad = PAL["floorwood"]
    red = PAL["maple"]
    cream = PAL["cream"]
    sh_soft = PAL["pavement"][0]
    sh_deep = PAL["ink"][0]

    # 1. Contact shadow under curved rocker runners
    hline(img, 6, 41, 28, sh_soft)
    hline(img, 5, 42, 29, sh_soft)
    hline(img, 12, 35, 29, sh_deep)
    hline(img, 9, 38, 30, sh_soft)
    hline(img, 16, 31, 30, sh_deep)

    # 2. Back curved pine runner (shifted 3px higher, shaded darker for 3/4 depth)
    for x in range(4, 44):
        ty = runner_curve_y(x) - 3
        put(img, x, ty, pine[0])
        put(img, x, ty + 1, pine[3] if x < 26 else pine[2])
        put(img, x, ty + 2, pine[1])
        put(img, x, ty + 3, pine[0])
    vline(img, 4, 18, 21, pine[0])
    vline(img, 43, 18, 21, pine[0])

    # Back rocker struts under cradle corners
    rect(img, 14, 21, 16, 23, pine[0])
    put(img, 15, 22, pine[2])
    rect(img, 31, 21, 33, 23, pine[0])
    put(img, 32, 22, pine[1])

    # 3. Back pine cradle rail (x: 11..36, y: 7..10)
    hline(img, 11, 36, 7, pine[0])
    hline(img, 11, 24, 8, pine[6])
    hline(img, 25, 36, 8, pine[5])
    hline(img, 11, 25, 9, pine[4])
    hline(img, 26, 36, 9, pine[3])
    hline(img, 11, 36, 10, pine[2])

    # 4. Cream mattress & head pillow visible between the paddle blades (x: 11..36, y: 9..17)
    hline(img, 11, 36, 9, cream[1])
    for y in range(10, 18):
        for x in range(11, 37):
            if x <= 18 and y <= 15:
                # Plump cream head pillow on the left end
                if x == 18 or y == 15:
                    col = cream[3]
                elif x <= 15 and y <= 12:
                    col = cream[6]
                else:
                    col = cream[5]
            else:
                # Main quilted cream mattress top plane
                if y == 10:
                    col = cream[5] if x < 30 else cream[4]
                elif y <= 13:
                    col = cream[6] if (19 <= x <= 28 and y <= 12) else cream[5]
                elif y <= 15:
                    col = cream[4] if x < 31 else cream[3]
                else:
                    col = cream[3] if x < 30 else cream[2]
            put(img, x, y, col)

    # Quilted tuft dimples on the cream mattress
    for tx, ty in [(22, 12), (28, 12), (33, 12), (25, 14), (31, 14)]:
        put(img, tx, ty, cream[2])
        put(img, tx + 1, ty, cream[6])

    # 5. Scooped front pine cradle box with slatted panel (x: 11..36, y: 14..23)
    for x in range(11, 37):
        top_y = 14 if (x <= 14 or x >= 33) else (15 if (x <= 16 or x >= 31) else 16)
        put(img, x, top_y, pine[0])
        put(img, x, top_y + 1, pine[6] if x < 26 else pine[5])
        for y in range(top_y + 2, 23):
            if y == 22:
                col = pine[3] if x < 25 else pine[2]
            elif (x - 12) % 4 == 3 and 15 <= x <= 33:
                # Recessed vertical pine slat grooves
                col = pine[2] if x < 26 else pine[1]
            else:
                col = pine[4] if x < 25 else pine[3]
            put(img, x, y, col)
        put(img, x, 23, pine[0])

    # Front pine cradle mounting blocks connecting box to curved front runner
    for bx, shade in [(15, pine[4]), (30, pine[3])]:
        rect(img, bx, 23, bx + 2, 25, pine[0])
        put(img, bx + 1, 24, shade)

    # 6. Two broad canoe paddle blades forming head (left) and foot (right)
    # Left broad paddle blade (flared slightly left so broad face + spine + stripe + throat read at 1x)
    left_paddle = {
        2: (5, [pad[0], pad[0], pad[0], pad[0], pad[0]]),
        3: (4, [pad[0], pad[5], pad[5], pad[5], pad[4], pad[4], pad[0]]),
        4: (3, [pad[0], pad[5], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[0]]),
        5: (2, [pad[0], pad[5], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[0]]),
        6: (2, [pad[0], pad[5], cream[6], cream[6], cream[6], cream[6], cream[4], cream[5], cream[5], cream[4], pad[0]]),
        7: (2, [red[0], red[4], red[4], red[4], red[4], red[5], red[2], red[3], red[3], red[2], red[0]]),
        8: (2, [pad[0], pad[5], cream[5], cream[5], cream[5], cream[6], cream[3], cream[4], cream[4], cream[3], pad[0]]),
        9: (2, [pad[0], pad[5], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[3], pad[0]]),
        10: (2, [pad[0], pad[5], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[3], pad[0]]),
        11: (3, [pad[0], pad[5], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[0]]),
        12: (3, [pad[0], pad[5], pad[4], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[0]]),
        13: (3, [pad[0], pad[4], pad[4], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[2], pad[0]]),
        14: (4, [pad[0], pad[4], pad[3], pad[3], pad[3], pad[5], pad[2], pad[3], pad[2], pad[0]]),
        15: (4, [pad[0], pad[4], pad[3], pad[3], pad[3], pad[4], pad[2], pad[2], pad[2], pad[0]]),
        16: (5, [pad[0], pad[4], pad[3], pad[3], pad[4], pad[2], pad[2], pad[2], pad[0]]),
        17: (6, [pad[0], pad[4], pad[3], pad[3], pad[4], pad[2], pad[2], pad[0]]),
        18: (7, [pad[0], pad[4], pad[3], pad[4], pad[2], pad[2], pad[0]]),
        19: (8, [pad[0], pad[4], pad[4], pad[3], pad[2], pad[0]]),
        20: (9, [pad[0], pad[4], pad[2], pad[0]]),
        21: (9, [pad[0], pad[4], pad[2], pad[0]]),
        22: (9, [pad[0], pad[4], pad[2], pad[0]]),
        23: (9, [pad[0], pad[4], pad[2], pad[0]]),
        24: (9, [pad[0], pad[3], pad[2], pad[0]]),
    }
    for y, (x0, cols) in left_paddle.items():
        for i, col in enumerate(cols):
            put(img, x0 + i, y, col)

    # Right broad paddle blade (flared slightly right, shaded with top-left light)
    right_paddle = {
        2: (38, [pad[0], pad[0], pad[0], pad[0], pad[0]]),
        3: (37, [pad[0], pad[5], pad[5], pad[4], pad[4], pad[3], pad[0]]),
        4: (36, [pad[0], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[2], pad[0]]),
        5: (36, [pad[0], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[3], pad[1], pad[0]]),
        6: (35, [pad[0], cream[5], cream[5], cream[5], cream[6], cream[3], cream[4], cream[4], cream[4], cream[2], pad[0]]),
        7: (35, [red[0], red[4], red[4], red[4], red[5], red[2], red[3], red[3], red[3], red[1], red[0]]),
        8: (35, [pad[0], cream[5], cream[5], cream[4], cream[5], cream[3], cream[4], cream[3], cream[3], cream[2], pad[0]]),
        9: (35, [pad[0], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[2], pad[1], pad[0]]),
        10: (35, [pad[0], pad[4], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[2], pad[1], pad[0]]),
        11: (35, [pad[0], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[2], pad[1], pad[0]]),
        12: (34, [pad[0], pad[4], pad[4], pad[5], pad[2], pad[3], pad[3], pad[3], pad[2], pad[1], pad[0]]),
        13: (34, [pad[0], pad[4], pad[3], pad[5], pad[2], pad[3], pad[3], pad[2], pad[2], pad[1], pad[0]]),
        14: (34, [pad[0], pad[4], pad[3], pad[4], pad[2], pad[3], pad[2], pad[2], pad[1], pad[0]]),
        15: (34, [pad[0], pad[3], pad[3], pad[4], pad[2], pad[2], pad[2], pad[2], pad[1], pad[0]]),
        16: (34, [pad[0], pad[3], pad[3], pad[4], pad[2], pad[2], pad[2], pad[1], pad[0]]),
        17: (34, [pad[0], pad[3], pad[4], pad[2], pad[2], pad[2], pad[1], pad[0]]),
        18: (34, [pad[0], pad[3], pad[4], pad[2], pad[2], pad[1], pad[0]]),
        19: (34, [pad[0], pad[3], pad[3], pad[2], pad[1], pad[0]]),
        20: (35, [pad[0], pad[3], pad[1], pad[0]]),
        21: (35, [pad[0], pad[3], pad[1], pad[0]]),
        22: (35, [pad[0], pad[3], pad[1], pad[0]]),
        23: (35, [pad[0], pad[3], pad[1], pad[0]]),
        24: (35, [pad[0], pad[2], pad[1], pad[0]]),
    }
    for y, (x0, cols) in right_paddle.items():
        for i, col in enumerate(cols):
            put(img, x0 + i, y, col)

    # 7. Front curved pine runner below (x: 2..45, sweeping arc y: 21..29)
    for x in range(3, 45):
        ty = runner_curve_y(x)
        put(img, x, ty, pine[0])
        if x < 16:
            top_c, mid_c = pine[6], pine[4]
        elif x < 33:
            top_c, mid_c = pine[5], pine[3]
        else:
            top_c, mid_c = pine[4], pine[2]
        put(img, x, ty + 1, top_c)
        put(img, x, ty + 2, mid_c)
        put(img, x, ty + 3, pine[0])

    # Cap upturned runner scroll ends cleanly
    vline(img, 2, 21, 23, pine[0])
    put(img, 3, 21, pine[0])
    put(img, 3, 22, pine[6])
    vline(img, 45, 21, 23, pine[0])
    put(img, 44, 21, pine[0])
    put(img, 44, 22, pine[4])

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
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch math so all allowed imports are cleanly utilized if needed
    _grid_unit = int(math.sqrt(256))

    sprites = [
        ("fa-lodge-arched-pack-chair", (32, 32), draw_arched_pack_chair()),
        ("fa-lodge-saddlebag-boot-bin", (48, 32), draw_saddlebag_boot_bin()),
        ("fa-lodge-canoe-paddle-cradle", (48, 32), draw_canoe_paddle_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()