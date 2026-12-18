import math
import os
import random
import sys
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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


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
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_palm_leaf_scripture():
    """32x16 px: Ivory palm-leaf stack between dark wooden covers, top cover slid aside, thick red cord knotted through center."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    rd = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadows (opaque dark ramp shades)
    hline(img, 7, 8, 15, pav[0])
    hline(img, 9, 27, 15, ink[0])
    hline(img, 28, 29, 15, pav[0])
    put(img, 30, 14, pav[0])
    # Small shadow under left overhang of slid-aside top cover
    hline(img, 2, 5, 6, pav[0])

    # Bottom dark wooden cover (width 25: x=6..30, y=10..14)
    vline(img, 6, 11, 13, dw[0])
    vline(img, 30, 10, 13, dw[0])
    hline(img, 7, 29, 14, dw[0])
    # Top lip and front edge of bottom cover peeking beneath leaves
    hline(img, 7, 16, 12, dw[4])
    hline(img, 17, 29, 12, dw[3])
    hline(img, 7, 16, 13, dw[2])
    hline(img, 17, 29, 13, dw[1])
    put(img, 29, 11, dw[2])

    # Ivory palm-leaf stack (width 23: x=7..29, y=4..11)
    # Outlines
    vline(img, 7, 6, 11, cr[0])
    vline(img, 29, 5, 11, cr[0])
    hline(img, 26, 28, 4, cr[0])  # exposed back-right top outline

    # Palm-leaf top plane (y=5..8; x=26..28 uncovered at y=5, x=8..28 uncovered at y=6..8)
    hline(img, 26, 28, 5, cr[5])
    put(img, 27, 5, cr[3])
    put(img, 28, 5, cr[4])

    # Cast shadow from slid-aside top cover onto palm-leaf top surface at y=6
    hline(img, 8, 24, 6, cr[3])
    put(img, 25, 6, cr[4])
    hline(img, 26, 27, 6, cr[5])
    put(img, 28, 6, cr[4])

    # Lit ivory top surface with delicate horizontal palm-leaf script markings
    hline(img, 8, 16, 7, cr[6])
    hline(img, 17, 27, 7, cr[5])
    put(img, 28, 7, cr[4])
    for sx in (9, 10, 12, 13, 14, 21, 22, 24, 25, 26):
        put(img, sx, 7, cr[2])

    hline(img, 8, 16, 8, cr[6])
    hline(img, 17, 27, 8, cr[5])
    put(img, 28, 8, cr[4])
    for sx in (10, 12, 15, 22, 25, 27):
        put(img, sx, 8, cr[3])

    # Front face of palm-leaf stack (y=9..11): layered thin page striations
    hline(img, 8, 16, 9, cr[5])
    hline(img, 17, 27, 9, cr[4])
    put(img, 28, 9, cr[3])

    for x in range(8, 29):
        if x < 17:
            put(img, x, 10, cr[2] if x % 2 == 0 else cr[3])
        else:
            put(img, x, 10, cr[2] if x % 3 != 0 else cr[3])

    hline(img, 8, 16, 11, cr[4])
    hline(img, 17, 27, 11, cr[3])
    put(img, 28, 11, cr[2])

    # Slid-aside top dark wooden cover (matching width 25: x=1..25, y=0..5)
    hline(img, 2, 24, 0, dw[0])
    hline(img, 2, 24, 5, dw[0])
    vline(img, 1, 1, 4, dw[0])
    vline(img, 25, 1, 4, dw[0])

    # Top plane of dark wooden cover (y=1..3) with beveled border & woodgrain
    hline(img, 2, 17, 1, dw[5])
    hline(img, 18, 24, 1, dw[4])

    put(img, 2, 2, dw[5])
    hline(img, 3, 23, 2, dw[3])
    for wx in (5, 6, 7, 9, 10, 17, 18, 19, 21):
        put(img, wx, 2, dw[4])
    put(img, 24, 2, dw[2])

    hline(img, 2, 15, 3, dw[4])
    hline(img, 16, 23, 3, dw[3])
    put(img, 24, 3, dw[2])

    # Front thickness of slid-aside top cover (y=4)
    hline(img, 2, 13, 4, dw[2])
    hline(img, 14, 24, 4, dw[1])

    # Thick red cord tethered from top cover's center hole (13,2) to leaves' center hole (18,7)
    put(img, 12, 2, dw[0])  # punch hole shadow on top cover
    put(img, 13, 2, rd[4])
    put(img, 14, 2, rd[0])

    put(img, 13, 3, rd[0])
    put(img, 14, 3, rd[4])
    put(img, 15, 3, rd[2])
    put(img, 16, 3, rd[0])

    put(img, 14, 4, rd[0])
    put(img, 15, 4, rd[3])
    put(img, 16, 4, rd[2])
    put(img, 17, 4, rd[0])

    put(img, 15, 5, rd[0])
    put(img, 16, 5, rd[4])
    put(img, 17, 5, rd[2])
    put(img, 18, 5, rd[0])

    # Central knot over the palm-leaf punch hole (x=15..20, y=6..8)
    put(img, 16, 6, rd[0])
    put(img, 17, 6, rd[5])
    put(img, 18, 6, rd[4])
    put(img, 19, 6, rd[0])

    put(img, 15, 7, rd[0])
    put(img, 16, 7, rd[4])
    put(img, 17, 7, rd[5])
    put(img, 18, 7, rd[3])
    put(img, 19, 7, rd[4])
    put(img, 20, 7, rd[0])

    put(img, 15, 8, rd[0])
    put(img, 16, 8, rd[3])
    put(img, 17, 8, rd[4])
    put(img, 18, 8, rd[2])
    put(img, 19, 8, rd[1])
    put(img, 20, 8, rd[0])

    # Short knotted cord ears/tails & thick vertical wrap around front of stack
    put(img, 14, 9, rd[0])
    put(img, 15, 9, rd[3])
    put(img, 15, 10, rd[0])

    put(img, 20, 9, rd[2])
    put(img, 21, 9, rd[0])
    put(img, 20, 10, rd[0])

    for y in range(9, 14):
        put(img, 16, y, rd[0])
        put(img, 17, y, rd[4] if y <= 11 else rd[3])
        put(img, 18, y, rd[2] if y <= 11 else rd[1])
        put(img, 19, y, rd[0])
    hline(img, 17, 18, 14, rd[0])

    return img


def draw_saffron_loaf(img, x0, y0):
    """Draws an 8x6 round golden-saffron boule at (x0, y0)."""
    yl = PAL["yellow"]
    og = PAL["orange"]

    # Row 0: top outline
    hline(img, x0 + 2, x0 + 5, y0, yl[0])

    # Row 1: bright upper-left saffron crown
    put(img, x0 + 1, y0 + 1, yl[0])
    put(img, x0 + 2, y0 + 1, yl[5])
    put(img, x0 + 3, y0 + 1, yl[5])
    put(img, x0 + 4, y0 + 1, yl[4])
    put(img, x0 + 5, y0 + 1, yl[4])
    put(img, x0 + 6, y0 + 1, yl[0])

    # Row 2: plump golden dome + artisan score slash
    put(img, x0, y0 + 2, yl[0])
    put(img, x0 + 1, y0 + 2, yl[5])
    put(img, x0 + 2, y0 + 2, yl[5])
    put(img, x0 + 3, y0 + 2, yl[4])
    put(img, x0 + 4, y0 + 2, og[3])
    put(img, x0 + 5, y0 + 2, yl[4])
    put(img, x0 + 6, y0 + 2, yl[3])
    put(img, x0 + 7, y0 + 2, yl[0])

    # Row 3: warm saffron mid-body + score continuation
    put(img, x0, y0 + 3, yl[0])
    put(img, x0 + 1, y0 + 3, yl[4])
    put(img, x0 + 2, y0 + 3, yl[4])
    put(img, x0 + 3, y0 + 3, og[2])
    put(img, x0 + 4, y0 + 3, yl[3])
    put(img, x0 + 5, y0 + 3, yl[3])
    put(img, x0 + 6, y0 + 3, og[3])
    put(img, x0 + 7, y0 + 3, yl[0])

    # Row 4: baked lower crust
    put(img, x0, y0 + 4, yl[0])
    put(img, x0 + 1, y0 + 4, yl[3])
    put(img, x0 + 2, y0 + 4, yl[3])
    put(img, x0 + 3, y0 + 4, yl[3])
    put(img, x0 + 4, y0 + 4, og[3])
    put(img, x0 + 5, y0 + 4, og[2])
    put(img, x0 + 6, y0 + 4, og[1])
    put(img, x0 + 7, y0 + 4, yl[0])

    # Row 5: dark base crease tucked right behind trough front rim
    put(img, x0 + 1, y0 + 5, yl[0])
    hline(img, x0 + 2, x0 + 5, y0 + 5, yl[0])
    put(img, x0 + 6, y0 + 5, yl[0])


def draw_crescent_bread_trough():
    """48x16 px: Crescent-shaped cedar trough on two block feet, three round saffron loaves between tall pointed ends."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    cd = PAL["cedar"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow under the two block feet and curving trough belly
    put(img, 10, 15, pav[0])
    hline(img, 11, 16, 15, ink[0])
    hline(img, 17, 30, 15, pav[0])
    hline(img, 31, 36, 15, ink[0])
    put(img, 37, 15, pav[0])

    # Symmetric profile table for dx = 0..21 (x = 2 + dx on left, x = 45 - dx on right)
    # Columns dx=0..3 are the tall pointed cedar prows; dx=4..21 open into the hollow crescent basin.
    back_top = [1, 0, 1, 2, 2, 3, 3, 3, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 4, 5, 5, 5]
    front_rim = [2, 2, 3, 4, 5, 6, 7, 7, 8, 8, 8, 8, 8, 8, 8, 8, 8, 9, 9, 9, 9, 9]
    hull_bot = [3, 5, 7, 8, 9, 10, 10, 11, 11, 11, 11, 11, 11, 11, 11, 11, 11, 12, 12, 12, 12, 12]

    # Step 1: Draw back rim and recessed dark interior of crescent trough
    for x in range(2, 46):
        dx = x - 2 if x <= 23 else 45 - x
        is_right = x > 23
        bt = back_top[dx]
        fr = front_rim[dx]
        if dx == 0:
            vline(img, x, 1, 3, cd[0])
        elif dx <= 3:
            put(img, x, bt, cd[0])
            for y in range(bt + 1, fr):
                if y == bt + 1:
                    put(img, x, y, cd[4] if is_right else cd[5])
                else:
                    put(img, x, y, cd[3] if is_right else cd[4])
        else:
            put(img, x, bt, cd[0])
            put(img, x, bt + 1, cd[3] if not is_right else cd[2])
            for y in range(bt + 2, fr):
                put(img, x, y, cd[1] if y == bt + 2 else cd[0])

    # Step 2: Draw three round saffron loaves nestled along the crescent curve
    draw_saffron_loaf(img, 10, 2)   # left loaf (higher along curve)
    draw_saffron_loaf(img, 20, 3)   # center loaf (lowest in curve)
    draw_saffron_loaf(img, 30, 2)   # right loaf (higher along curve)

    # Step 3: Draw two sturdy 3D cedar block feet (x=11..16 and x=31..36, y=11..14)
    # Left block foot
    vline(img, 11, 11, 14, cd[0])
    vline(img, 16, 11, 14, cd[0])
    hline(img, 11, 16, 14, cd[0])
    hline(img, 12, 14, 11, cd[1])
    hline(img, 12, 14, 12, cd[4])
    hline(img, 12, 14, 13, cd[3])
    vline(img, 15, 11, 13, cd[1])

    # Right block foot
    vline(img, 31, 11, 14, cd[0])
    vline(img, 36, 11, 14, cd[0])
    hline(img, 31, 36, 14, cd[0])
    hline(img, 32, 34, 11, cd[1])
    hline(img, 32, 34, 12, cd[3])
    hline(img, 32, 34, 13, cd[2])
    vline(img, 35, 11, 13, cd[1])

    # Step 4: Draw front rim and curved front cedar hull over the base of the loaves
    for x in range(2, 46):
        dx = x - 2 if x <= 23 else 45 - x
        if dx == 0:
            continue
        is_right = x > 23
        fr = front_rim[dx]
        hb = hull_bot[dx]
        prev_hb = hull_bot[dx - 1]

        # Front upper rim highlight
        if x < 30:
            put(img, x, fr, cd[5])
        elif x < 41:
            put(img, x, fr, cd[4])
        else:
            put(img, x, fr, cd[3])

        # Front curved cedar hull shading + wood grain
        for y in range(fr + 1, hb):
            rel = y - fr
            if not is_right:
                shade = cd[4] if rel == 1 and dx < 14 else (cd[3] if rel <= 2 else cd[2])
            else:
                shade = cd[3] if rel == 1 and dx > 8 else (cd[2] if rel <= 2 else cd[1])
            put(img, x, y, shade)

        # Subtle wood grain streaks along front face
        if x in (8, 9, 10, 19, 20, 21, 22):
            put(img, x, fr + 1, cd[4])
        if x in (26, 27, 28, 36, 37):
            put(img, x, fr + 2, cd[1])

        # Bottom outline of crescent hull (sealing steep outer curve steps cleanly)
        if hb > prev_hb + 1:
            vline(img, x, prev_hb + 1, hb, cd[0])
        else:
            put(img, x, hb, cd[0])

    return img


def draw_seated_ibex_statue():
    """32x32 px: Bronze ibex seated in profile on a 3/4 rectangular marble plinth, straight forelegs, massive ridged horns."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wh = PAL["white"]
    bz = PAL["floorwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow under plinth (y=30 + right edge)
    hline(img, 4, 5, 30, pav[0])
    hline(img, 6, 26, 30, ink[0])
    hline(img, 27, 28, 30, pav[0])
    put(img, 29, 29, pav[0])

    # 2. Rectangular marble plinth in strict 3/4 top-down view (y=20..29, x=3..28)
    # Top plane: y=20..24 (5px incl. cornice lip), Front face & base molding: y=25..29 (5px)
    hline(img, 4, 27, 20, wh[0])
    vline(img, 4, 20, 27, wh[0])
    vline(img, 27, 20, 27, wh[0])

    # Marble top surface (y=21..23)
    rect(img, 5, 21, 16, 23, wh[5])
    rect(img, 17, 21, 26, 23, wh[4])
    vline(img, 5, 21, 23, wh[6])
    # Subtle marble veins on top plane
    put(img, 6, 21, wh[3])
    put(img, 7, 22, wh[4])
    put(img, 22, 21, wh[3])
    put(img, 23, 22, wh[3])
    put(img, 24, 23, wh[2])
    # Cast shadow on marble top under seated bronze statue
    hline(img, 7, 13, 23, wh[2])
    rect(img, 12, 21, 15, 22, wh[2])
    rect(img, 20, 22, 24, 23, wh[2])

    # Front cornice edge (y=24) & cornice under-shadow (y=25)
    hline(img, 5, 17, 24, wh[6])
    hline(img, 18, 25, 24, wh[5])
    put(img, 26, 24, wh[4])

    hline(img, 5, 16, 25, wh[2])
    hline(img, 17, 26, 25, wh[1])

    # Marble front vertical face (y=26..27) with carved recessed panel & veining
    hline(img, 5, 9, 26, wh[4])
    hline(img, 10, 21, 26, wh[2])
    hline(img, 22, 25, 26, wh[3])
    put(img, 26, 26, wh[2])

    hline(img, 5, 9, 27, wh[3])
    put(img, 10, 27, wh[2])
    hline(img, 11, 20, 27, wh[4])
    put(img, 21, 27, wh[3])
    hline(img, 22, 24, 27, wh[2])
    hline(img, 25, 26, 27, wh[1])

    put(img, 7, 26, wh[3])
    put(img, 8, 27, wh[2])
    put(img, 23, 26, wh[2])
    put(img, 24, 27, wh[1])

    # Stepped base molding (y=28..29, x=3..28)
    put(img, 3, 28, wh[0])
    hline(img, 4, 17, 28, wh[5])
    hline(img, 18, 25, 28, wh[3])
    hline(img, 26, 27, 28, wh[2])
    put(img, 28, 28, wh[0])
    hline(img, 3, 28, 29, wh[0])

    # 3. Seated Bronze Ibex in left-facing profile (bz[0..5])
    # Massive backward-sweeping ridged horns in one high curve (y=1..12, x=8..28)
    horn_rows = {
        1: [(14, 0), (15, 0), (17, 0), (18, 0), (21, 0)],
        2: [
            (11, 0), (12, 0), (13, 0), (14, 5), (15, 5), (16, 0),
            (17, 5), (18, 5), (19, 0), (20, 0), (21, 5), (22, 0), (23, 0),
        ],
        3: [
            (10, 0), (11, 5), (12, 4), (13, 1), (14, 4), (15, 3), (16, 1),
            (17, 4), (18, 3), (19, 1), (20, 3), (21, 4), (22, 3), (23, 1), (24, 0), (25, 0),
        ],
        4: [
            (9, 0), (10, 2), (11, 4), (12, 3), (13, 2), (14, 2),
            (15, 0), (16, 0), (17, 0), (18, 0), (19, 0), (20, 0),
            (21, 2), (22, 2), (23, 3), (24, 5), (25, 3), (26, 0),
        ],
        5: [
            (8, 0), (9, 5), (10, 3), (11, 2), (12, 1), (13, 0), (14, 0),
            (21, 0), (22, 0), (23, 2), (24, 3), (25, 1), (26, 4), (27, 0),
        ],
        6: [
            (8, 0), (9, 3), (10, 4), (11, 2), (12, 0),
            (23, 0), (24, 2), (25, 3), (26, 5), (27, 3), (28, 0),
        ],
        7: [(24, 0), (25, 2), (26, 3), (27, 1), (28, 0)],
        8: [(25, 0), (26, 3), (27, 4), (28, 0)],
        9: [(25, 0), (26, 2), (27, 3), (28, 0)],
        10: [(25, 0), (26, 3), (27, 0)],
        11: [(24, 0), (25, 2), (26, 0)],
        12: [(24, 0)],
    }
    for y, spans in horn_rows.items():
        for x, idx in spans:
            put(img, x, y, bz[idx])

    # Head, muzzle, ear, goatee beard, upright neck, straight forelegs, seated haunches & tail
    body_rows = {
        7: [(7, 0), (8, 5), (9, 4), (10, 3), (11, 2), (12, 0), (13, 0)],
        8: [
            (5, 0), (6, 0), (7, 5), (8, 0), (9, 4), (10, 3),
            (11, 3), (12, 4), (13, 2), (14, 0),
        ],
        9: [
            (3, 0), (4, 5), (5, 5), (6, 4), (7, 3), (8, 3),
            (9, 3), (10, 2), (11, 2), (12, 1), (13, 0),
        ],
        10: [
            (3, 0), (4, 3), (5, 2), (6, 2), (7, 1), (8, 3),
            (9, 4), (10, 3), (11, 2), (12, 0),
        ],
        11: [
            (4, 0), (5, 2), (6, 0), (7, 0),
            (8, 0), (9, 5), (10, 4), (11, 2), (12, 0),
        ],
        12: [
            (4, 0), (5, 1), (6, 0),
            (8, 0), (9, 5), (10, 4), (11, 3), (12, 2), (13, 0),
        ],
        13: [
            (5, 0),
            (8, 0), (9, 5), (10, 4), (11, 3), (12, 4), (13, 5), (14, 0), (15, 0),
        ],
        14: [
            (7, 0), (8, 5), (9, 4), (10, 4), (11, 3), (12, 3),
            (13, 4), (14, 5), (15, 4), (16, 4), (17, 0), (18, 0),
        ],
        15: [
            (7, 0), (8, 4), (9, 4), (10, 3), (11, 3), (12, 3), (13, 3),
            (14, 3), (15, 4), (16, 5), (17, 4), (18, 4), (19, 3), (20, 0), (21, 0),
            (25, 0),
        ],
        16: [
            (7, 0), (8, 2), (9, 4), (10, 3), (11, 2), (12, 2), (13, 3),
            (14, 3), (15, 3), (16, 3), (17, 4), (18, 4), (19, 5), (20, 4), (21, 3), (22, 0),
            (24, 0), (25, 4), (26, 0),
        ],
        17: [
            (7, 0), (8, 2), (9, 4), (10, 2), (11, 0),
            (12, 0), (13, 1), (14, 2), (15, 2), (16, 3), (17, 4), (18, 5),
            (19, 4), (20, 3), (21, 3), (22, 2), (23, 0), (24, 4), (25, 2), (26, 0),
        ],
        18: [
            # Straight vertical forelegs (x=7..11) + open gap (x=12..13) + seated haunch (x=14..25)
            (7, 0), (8, 1), (9, 4), (10, 2), (11, 0),
            (14, 0), (15, 1), (16, 2), (17, 4), (18, 4), (19, 3),
            (20, 3), (21, 2), (22, 2), (23, 2), (24, 1), (25, 0),
        ],
        19: [
            (7, 0), (8, 1), (9, 4), (10, 2), (11, 0),
            (15, 0), (16, 3), (17, 4), (18, 3), (19, 3), (20, 2),
            (21, 2), (22, 1), (23, 0), (24, 0),
        ],
        20: [
            (7, 0), (8, 1), (9, 4), (10, 2), (11, 0),
            (15, 0), (16, 3), (17, 3), (18, 2), (19, 2), (20, 2),
            (21, 1), (22, 1), (23, 0),
        ],
        21: [
            (6, 0), (7, 2), (8, 1), (9, 4), (10, 2), (11, 0),
            (14, 0), (15, 3), (16, 2), (17, 1), (18, 2), (19, 2),
            (20, 1), (21, 1), (22, 1), (23, 0),
        ],
        22: [
            (6, 0), (7, 0), (8, 0), (9, 4), (10, 2), (11, 0),
            (14, 0), (15, 3), (16, 3), (17, 2), (18, 2), (19, 1),
            (20, 1), (21, 0), (22, 0),
        ],
        23: [
            (8, 0), (9, 3), (10, 1), (11, 0),
            (15, 0), (16, 0), (17, 0), (18, 0), (19, 0), (20, 0),
        ],
        24: [
            (8, 0), (9, 0), (10, 0),
        ],
    }
    for y, spans in body_rows.items():
        for x, idx in spans:
            put(img, x, y, bz[idx])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-palm-leaf-scripture", (32, 16), draw_palm_leaf_scripture()),
        ("fa-crescent-bread-trough", (48, 16), draw_crescent_bread_trough()),
        ("fa-seated-ibex-statue", (32, 32), draw_seated_ibex_statue()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()