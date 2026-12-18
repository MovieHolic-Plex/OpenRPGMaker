import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in P.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def frect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


# ---------------------------------------------------------------------------
# Sprite 1: fa-dwarven-iron-waffle-stack (32x16)
# Three thick octagonal slate trays slightly askew, clipped corners,
# shallow upper hollows with waffle pockets, broad near-edge handgrip notches.
# ---------------------------------------------------------------------------
def draw_slate_tray(img, x0, y0, w, ramp, notch_x0, notch_w, lower_notch=False, bright_top=False):
    x1 = x0 + w - 1
    nx0 = notch_x0
    nx1 = notch_x0 + notch_w - 1

    # dy = 0: clipped top outline
    hline(img, x0 + 3, x1 - 3, y0, ramp[0])

    # dy = 1: angled top corners + lit back rim bevel
    px(img, x0 + 1, y0 + 1, ramp[0])
    px(img, x0 + 2, y0 + 1, ramp[0])
    px(img, x1 - 2, y0 + 1, ramp[0])
    px(img, x1 - 1, y0 + 1, ramp[0])
    hline(img, x0 + 3, x0 + 12, y0 + 1, ramp[6] if bright_top else ramp[5])
    hline(img, x0 + 13, x1 - 3, y0 + 1, ramp[5] if bright_top else ramp[4])
    if bright_top:
        hline(img, x0 + 4, x0 + 9, y0 + 1, ramp[7])

    # dy = 2: upper row of shallow upper hollow (waffle grid pockets)
    px(img, x0, y0 + 2, ramp[0])
    px(img, x0 + 1, y0 + 2, ramp[6] if bright_top else ramp[5])
    px(img, x0 + 2, y0 + 2, ramp[5] if bright_top else ramp[4])
    for hx in range(x0 + 3, x1 - 3):
        rel = hx - (x0 + 3)
        if rel == 0:
            px(img, hx, y0 + 2, ramp[1])
        elif rel % 3 == 2:
            px(img, hx, y0 + 2, ramp[3])
        else:
            px(img, hx, y0 + 2, ramp[1])
    px(img, x1 - 3, y0 + 2, ramp[4])
    px(img, x1 - 2, y0 + 2, ramp[4])
    px(img, x1 - 1, y0 + 2, ramp[3])
    px(img, x1, y0 + 2, ramp[0])

    # dy = 3: lower row of shallow upper hollow (lit waffle ribs & basin floor)
    px(img, x0, y0 + 3, ramp[0])
    px(img, x0 + 1, y0 + 3, ramp[5])
    px(img, x0 + 2, y0 + 3, ramp[4])
    for hx in range(x0 + 3, x1 - 3):
        rel = hx - (x0 + 3)
        if rel == 0:
            px(img, hx, y0 + 3, ramp[1])
        elif rel % 3 == 2:
            px(img, hx, y0 + 3, ramp[5] if bright_top else ramp[4])
        else:
            px(img, hx, y0 + 3, ramp[2] if (rel // 3) % 2 == 0 else ramp[3])
    px(img, x1 - 3, y0 + 3, ramp[5])
    px(img, x1 - 2, y0 + 3, ramp[4])
    px(img, x1 - 1, y0 + 3, ramp[3])
    px(img, x1, y0 + 3, ramp[0])

    # dy = 4: near horizontal top rim + side corners
    px(img, x0, y0 + 4, ramp[0])
    px(img, x0 + 1, y0 + 4, ramp[4])
    px(img, x0 + 2, y0 + 4, ramp[5])
    hline(img, x0 + 3, x0 + 11, y0 + 4, ramp[6] if bright_top else ramp[5])
    hline(img, x0 + 12, x1 - 3, y0 + 4, ramp[5] if bright_top else ramp[4])
    px(img, x1 - 2, y0 + 4, ramp[3])
    px(img, x1 - 1, y0 + 4, ramp[2])
    px(img, x1, y0 + 4, ramp[0])

    # dy = 5: front bevel & vertical corner facets
    px(img, x0, y0 + 5, ramp[0])
    px(img, x0 + 1, y0 + 5, ramp[3])
    px(img, x0 + 2, y0 + 5, ramp[4])
    hline(img, x0 + 3, x0 + 12, y0 + 5, ramp[4])
    hline(img, x0 + 13, x1 - 3, y0 + 5, ramp[3])
    px(img, x1 - 2, y0 + 5, ramp[2])
    px(img, x1 - 1, y0 + 5, ramp[1])
    px(img, x1, y0 + 5, ramp[0])

    # dy = 6: mid front thickness + lower clipped corners step 1
    px(img, x0 + 1, y0 + 6, ramp[0])
    px(img, x0 + 2, y0 + 6, ramp[3])
    hline(img, x0 + 3, x0 + 11, y0 + 6, ramp[3])
    hline(img, x0 + 12, x1 - 3, y0 + 6, ramp[2])
    px(img, x1 - 2, y0 + 6, ramp[1])
    px(img, x1 - 1, y0 + 6, ramp[0])

    # dy = 7: lower front thickness + lower clipped corners step 2
    px(img, x0 + 2, y0 + 7, ramp[0])
    hline(img, x0 + 3, x0 + 10, y0 + 7, ramp[2])
    hline(img, x0 + 11, x1 - 3, y0 + 7, ramp[1])
    px(img, x1 - 2, y0 + 7, ramp[0])

    # dy = 8: bottom outline
    hline(img, x0 + 3, x1 - 3, y0 + 8, ramp[0])

    # Broad handgrip notch carved into near edge
    if not lower_notch:
        px(img, nx0, y0 + 4, ramp[2])
        hline(img, nx0 + 1, nx1 - 1, y0 + 4, ramp[1])
        px(img, nx1, y0 + 4, ramp[5])

        px(img, nx0, y0 + 5, ramp[1])
        hline(img, nx0 + 1, nx1 - 1, y0 + 5, ramp[1])
        px(img, nx1, y0 + 5, ramp[4])

        px(img, nx0, y0 + 6, ramp[2])
        hline(img, nx0 + 1, nx1 - 1, y0 + 6, ramp[5])
        px(img, nx1, y0 + 6, ramp[3])
    else:
        hline(img, nx0 + 1, nx1 - 1, y0 + 5, ramp[1])

        px(img, nx0, y0 + 6, ramp[1])
        hline(img, nx0 + 1, nx1 - 1, y0 + 6, ramp[0])
        px(img, nx1, y0 + 6, ramp[4])

        px(img, nx0, y0 + 7, ramp[1])
        hline(img, nx0 + 1, nx1 - 1, y0 + 7, ramp[4])
        px(img, nx1, y0 + 7, ramp[2])


def build_waffle_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kaw = P["kawara"]
    ibu = P["ibushi"]
    ink = P["ink"]
    pav = P["pavement"]

    # Ground contact shadow
    hline(img, 7, 28, 15, ink[0])
    px(img, 5, 14, pav[0])
    px(img, 6, 14, ink[0])
    px(img, 6, 15, pav[0])
    px(img, 29, 15, pav[0])
    px(img, 30, 14, pav[0])
    px(img, 29, 14, ink[0])

    # Bottom tray (shifted right)
    draw_slate_tray(img, 6, 6, 24, kaw, notch_x0=15, notch_w=7, lower_notch=True, bright_top=False)

    # Occlusion shadow cast by middle tray onto bottom tray
    hline(img, 9, 14, 12, kaw[1])
    hline(img, 22, 24, 12, kaw[1])
    vline(img, 25, 8, 11, kaw[1])
    px(img, 26, 9, kaw[2])

    # Middle tray (askew to the left, weathered neutral slate)
    draw_slate_tray(img, 1, 3, 24, ibu, notch_x0=8, notch_w=7, lower_notch=True, bright_top=False)

    # Occlusion shadow cast by top tray onto middle tray
    hline(img, 4, 7, 9, ibu[1])
    hline(img, 15, 21, 9, ibu[1])
    vline(img, 3, 5, 7, ibu[1])

    # Top tray (askew right-of-center, full shallow waffle hollow visible)
    draw_slate_tray(img, 4, 0, 24, kaw, notch_x0=12, notch_w=7, lower_notch=False, bright_top=True)

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-dwarven-counterweight-clock (32x32)
# Anvil-shaped iron clock resting on a square oak foot, bright brass dial set
# into its broad side, blunt horn extending left, small hanging counterweight.
# ---------------------------------------------------------------------------
def build_counterweight_clock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = P["steel"]
    wd = P["wood"]
    yl = P["yellow"]
    cr = P["cream"]
    ink = P["ink"]
    pav = P["pavement"]

    # 1. Soft opaque ground contact shadow under oak foot
    hline(img, 8, 27, 30, ink[0])
    px(img, 7, 30, pav[0])
    px(img, 28, 30, pav[0])
    px(img, 6, 29, pav[0])
    px(img, 28, 29, ink[0])
    px(img, 29, 29, pav[0])
    px(img, 29, 28, pav[0])

    # 2. Square oak foot in 3/4 top-down perspective (centered at x=17)
    # Top plane of oak block (y=20..24)
    hline(img, 9, 25, 20, wd[0])
    px(img, 8, 21, wd[0])
    hline(img, 9, 16, 21, wd[5])
    hline(img, 17, 25, 21, wd[3])
    px(img, 26, 21, wd[0])

    px(img, 8, 22, wd[0])
    hline(img, 9, 15, 22, wd[5])
    hline(img, 16, 25, 22, wd[2])
    px(img, 26, 22, wd[0])

    px(img, 7, 23, wd[0])
    hline(img, 8, 12, 23, wd[5])
    hline(img, 13, 24, 23, wd[2])
    hline(img, 25, 26, 23, wd[3])
    px(img, 27, 23, wd[0])

    # Bright front top bevel of square oak foot (y=24)
    px(img, 7, 24, wd[0])
    hline(img, 8, 14, 24, wd[6])
    hline(img, 15, 21, 24, wd[5])
    hline(img, 22, 26, 24, wd[4])
    px(img, 27, 24, wd[0])

    # Front vertical oak face (y=25..29)
    for y in range(25, 29):
        px(img, 7, y, wd[0])
        px(img, 27, y, wd[0])

    hline(img, 8, 14, 25, wd[5])
    hline(img, 15, 21, 25, wd[4])
    hline(img, 22, 26, 25, wd[3])

    hline(img, 8, 15, 26, wd[4])
    hline(img, 16, 22, 26, wd[3])
    hline(img, 23, 26, 26, wd[2])
    # Woodgrain detail
    hline(img, 11, 13, 26, wd[3])
    hline(img, 19, 21, 26, wd[2])

    hline(img, 8, 14, 27, wd[4])
    hline(img, 15, 21, 27, wd[3])
    hline(img, 22, 26, 27, wd[2])
    hline(img, 9, 11, 27, wd[5])
    hline(img, 16, 18, 27, wd[2])

    hline(img, 8, 16, 28, wd[2])
    hline(img, 17, 26, 28, wd[1])

    hline(img, 7, 27, 29, wd[0])

    # Small iron corner studs on oak foot
    px(img, 9, 25, st[4])
    px(img, 9, 26, st[1])
    px(img, 25, 25, st[3])
    px(img, 25, 26, st[0])

    # 3. Splayed forged-iron anvil base resting on oak top plane (y=20..23)
    # Center bridge cutout at y=23 shows dark shadow on oak top
    hline(img, 15, 19, 23, wd[1])
    hline(img, 10, 14, 23, st[0])
    hline(img, 20, 24, 23, st[0])
    hline(img, 15, 19, 22, st[0])

    px(img, 9, 22, st[0])
    hline(img, 10, 12, 22, st[4])
    hline(img, 13, 14, 22, st[3])
    hline(img, 20, 22, 22, st[2])
    hline(img, 23, 24, 22, st[1])
    px(img, 25, 22, st[0])

    px(img, 9, 21, st[0])
    hline(img, 10, 13, 21, st[5])
    hline(img, 14, 19, 21, st[3])
    hline(img, 20, 24, 21, st[2])
    px(img, 25, 21, st[0])

    px(img, 10, 20, st[0])
    hline(img, 11, 14, 20, st[4])
    hline(img, 15, 20, 20, st[3])
    hline(img, 21, 23, 20, st[2])
    px(img, 24, 20, st[0])

    # 4. Broad iron anvil body (x=10..24, y=9..19) + right heel overhang (x=24..29, y=4..11)
    for y in range(9, 20):
        px(img, 10, y, st[0])
        hline(img, 11, 14, y, st[4] if y < 14 else st[3])
        hline(img, 15, 20, y, st[3] if y < 15 else st[2])
        hline(img, 21, 23, y, st[2] if y < 13 else st[1])
        px(img, 24, y, st[0])

    # Right anvil heel overhang (y=9..11, x=24..29)
    for y in range(9, 11):
        hline(img, 24, 26, y, st[2])
        hline(img, 27, 28, y, st[1])
        px(img, 29, y, st[0])
    hline(img, 25, 28, 11, st[0])

    # Small hanging counterweight suspended under the right anvil heel
    px(img, 27, 12, st[0])
    px(img, 27, 13, st[3])
    hline(img, 26, 28, 14, yl[0])
    px(img, 27, 14, yl[4])
    for y in range(15, 19):
        px(img, 26, y, st[4] if y < 17 else st[3])
        px(img, 27, y, st[2])
        px(img, 28, y, st[0])
    hline(img, 26, 28, 19, st[0])

    # 5. Anvil 3/4 flat top working face (y=3..8, x=10..29)
    hline(img, 11, 28, 3, st[0])
    px(img, 10, 4, st[0])
    hline(img, 11, 19, 4, st[6])
    hline(img, 20, 28, 4, st[5])
    px(img, 29, 4, st[0])

    for y in range(5, 8):
        px(img, 10, y, st[5])
        hline(img, 11, 18, y, st[5])
        hline(img, 19, 28, y, st[4])
        px(img, 29, y, st[0])
    # Top-left specular gleam on flat table
    hline(img, 12, 16, 5, st[6])
    # Square blacksmith hardy hole on right top heel
    frect(img, 25, 5, 26, 6, st[0])
    px(img, 26, 6, st[1])
    px(img, 27, 6, st[5])
    px(img, 26, 7, st[5])

    # Crisp front top bevel of anvil table (y=8)
    hline(img, 10, 20, 8, st[6])
    hline(img, 21, 28, 8, st[5])
    px(img, 29, 8, st[0])
    # Slight shadow directly under top table overhang (y=9)
    hline(img, 11, 23, 9, st[2])

    # 6. Blunt horn extending to the left (x=2..10, y=4..14)
    # Horn top plane (lit from top-left)
    hline(img, 8, 9, 4, st[0])
    hline(img, 5, 7, 5, st[0])
    hline(img, 3, 4, 5, st[0])

    hline(img, 8, 10, 5, st[6])
    hline(img, 5, 7, 6, st[6])
    hline(img, 8, 10, 6, st[5])
    hline(img, 3, 4, 6, st[5])

    hline(img, 3, 6, 7, st[5])
    hline(img, 7, 10, 7, st[4])

    # Horn front ridge bevel (y=8)
    hline(img, 3, 7, 8, st[5])
    hline(img, 8, 10, 8, st[6])

    # Blunt left nose at x=2
    vline(img, 2, 6, 9, st[0])
    px(img, 3, 9, st[3])
    px(img, 3, 10, st[0])

    # Curved shaded lower front underside of blunt horn
    px(img, 4, 9, st[3])
    px(img, 4, 10, st[0])

    px(img, 5, 9, st[3])
    px(img, 5, 10, st[1])
    px(img, 5, 11, st[0])

    px(img, 6, 9, st[3])
    px(img, 6, 10, st[2])
    px(img, 6, 11, st[0])

    px(img, 7, 9, st[4])
    px(img, 7, 10, st[2])
    px(img, 7, 11, st[1])
    px(img, 7, 12, st[0])

    px(img, 8, 9, st[4])
    px(img, 8, 10, st[3])
    px(img, 8, 11, st[2])
    px(img, 8, 12, st[0])

    px(img, 9, 9, st[4])
    px(img, 9, 10, st[3])
    px(img, 9, 11, st[2])
    px(img, 9, 12, st[1])
    px(img, 9, 13, st[0])
    px(img, 10, 14, st[0])

    # 7. Bright brass dial set into the broad side (11x11 centered at cx=17, cy=14)
    cx, cy = 17, 14
    r11 = {5: 2, 4: 3, 3: 4, 2: 5, 1: 5, 0: 5, -1: 5, -2: 5, -3: 4, -4: 3, -5: 2}
    r9 = {4: 2, 3: 3, 2: 4, 1: 4, 0: 4, -1: 4, -2: 4, -3: 3, -4: 2}
    r7 = {3: 1, 2: 2, 1: 3, 0: 3, -1: 3, -2: 2, -3: 1}

    # Outer dark brass outline
    for dy, hw in r11.items():
        hline(img, cx - hw, cx + hw, cy + dy, yl[0])

    # Raised gleaming brass bezel
    for dy, hw in r9.items():
        for dx in range(-hw, hw + 1):
            if dx + dy <= -2:
                c = yl[5]
            elif dx + dy <= 1:
                c = yl[3]
            else:
                c = yl[2]
            px(img, cx + dx, cy + dy, c)

    # Inner bright brass clock face
    for dy, hw in r7.items():
        for dx in range(-hw, hw + 1):
            if dx + dy <= -2:
                c = yl[3]  # subtle top-left inner bezel inset shadow
            elif dx + dy >= 2:
                c = yl[5]
            else:
                c = yl[4]
            px(img, cx + dx, cy + dy, c)
    px(img, cx + 1, cy + 1, cr[5])

    # Crisp dark clock hands (pointing to ~12:15)
    vline(img, cx, cy - 2, cy, yl[0])
    hline(img, cx, cx + 2, cy, yl[0])
    px(img, cx - 2, cy, yl[2])
    px(img, cx, cy + 2, yl[2])

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-dwarven-copper-kettle-cart (48x32)
# Belly-shaped copper tea kettle on a low two-wheel trolley, thick loop handle
# above its lid, short upturned spout poised over the front wheel.
# ---------------------------------------------------------------------------
def draw_wheel_34(img, cx, cy):
    st = P["steel"]
    wd = P["wood"]
    yl = P["yellow"]

    # 9x9 wheel profile with 1px 3/4 left tire tread depth
    rows = {-4: 2, -3: 3, -2: 4, -1: 4, 0: 4, 1: 4, 2: 4, 3: 3, 4: 2}
    inner = {-2: 1, -1: 2, 0: 2, 1: 2, 2: 1}

    # 3/4 left tire thickness
    for dy, hw in rows.items():
        px(img, cx - hw - 1, cy + dy, st[0])
        hline(img, cx - hw, cx + hw, cy + dy, st[0])

    # Lit iron tire rim
    rim_rows = {-3: 2, -2: 3, -1: 3, 0: 3, 1: 3, 2: 3, 3: 2}
    for dy, hw in rim_rows.items():
        px(img, cx - hw - 1, cy + dy, st[4] if dy <= 0 else st[3])
        for dx in range(-hw, hw + 1):
            c = st[5] if (dx + dy <= -2) else (st[3] if (dx + dy <= 1) else st[2])
            px(img, cx + dx, cy + dy, c)

    # Sunken wooden hub & cross spokes
    for dy, hw in inner.items():
        for dx in range(-hw, hw + 1):
            if dx == 0 or dy == 0:
                c = wd[4] if (dx + dy <= 0) else wd[3]
            else:
                c = wd[1]
            px(img, cx + dx, cy + dy, c)

    # Protruding brass axle cap
    px(img, cx, cy, yl[5])
    px(img, cx + 1, cy, yl[2])


def build_copper_kettle_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cu = P["orange"]
    st = P["steel"]
    wd = P["wood"]
    yl = P["yellow"]
    ink = P["ink"]
    asp = P["asphalt"]

    # 1. Ground contact shadows (leaving low air clearance under center chassis)
    hline(img, 10, 19, 30, ink[0])
    px(img, 9, 30, asp[0])
    px(img, 20, 30, asp[0])
    hline(img, 11, 18, 29, asp[0])

    hline(img, 33, 41, 30, ink[0])
    px(img, 32, 30, asp[0])
    px(img, 42, 30, asp[0])
    hline(img, 34, 40, 29, asp[0])

    # Subtle disconnected drop shadow beneath kettle belly
    hline(img, 22, 29, 30, asp[0])

    # 2. Low trolley 3/4 top deck (x=8..43, y=18..23)
    hline(img, 10, 41, 18, wd[0])
    px(img, 9, 19, wd[0])
    hline(img, 10, 16, 19, wd[5])
    hline(img, 17, 35, 19, wd[2])
    hline(img, 36, 41, 19, wd[4])
    px(img, 42, 19, wd[0])

    for y in range(20, 23):
        px(img, 8, y, wd[0])
        hline(img, 9, 15, y, wd[5] if y == 20 else wd[4])
        hline(img, 16, 36, y, wd[1])  # shadow around kettle base
        hline(img, 37, 42, y, wd[4] if y == 20 else wd[3])
        px(img, 43, y, wd[0])

    # Iron corner bindings on trolley deck
    frect(img, 8, 20, 10, 22, st[0])
    px(img, 9, 20, st[4])
    px(img, 9, 21, st[3])
    frect(img, 41, 20, 43, 22, st[0])
    px(img, 42, 20, st[3])
    px(img, 42, 21, st[2])

    # 3. 3/4 Rear push-bar handle on left end of trolley (x=3..10, y=10..22)
    # Far angled iron strut: (10, 18) -> (6, 11)
    far_pts = [(10, 18), (9, 17), (9, 16), (8, 15), (8, 14), (7, 13), (7, 12), (6, 11)]
    for x, y in far_pts:
        px(img, x, y, st[3])
        px(img, x - 1, y, st[0])
        px(img, x + 1, y, st[0])

    # Near angled iron strut: (8, 22) -> (3, 14)
    near_pts = [(8, 21), (7, 20), (7, 19), (6, 18), (5, 17), (5, 16), (4, 15), (3, 14)]
    for x, y in near_pts:
        px(img, x, y, st[5])
        px(img, x - 1, y, st[0])
        px(img, x + 1, y, st[1])

    # 3/4 wooden push-handle grip bar connecting (6, 11) to (3, 14)
    grip_pts = [(6, 11), (5, 12), (4, 13), (3, 14)]
    for gx, gy in grip_pts:
        px(img, gx, gy - 1, wd[0])
        px(img, gx - 1, gy, wd[0])
        px(img, gx, gy, wd[6])
        px(img, gx + 1, gy, wd[4])
        px(img, gx + 1, gy + 1, wd[0])
    px(img, 2, 14, wd[0])
    px(img, 3, 15, wd[0])

    # 4. Belly-shaped copper tea kettle (centered at cx=25, y=8..22)
    belly_spans = {
        8: (17, 33),
        9: (16, 34),
        10: (15, 35),
        11: (14, 36),
        12: (13, 37),
        13: (12, 38),
        14: (12, 38),
        15: (11, 39),
        16: (11, 39),
        17: (11, 39),
        18: (12, 38),
        19: (13, 37),
        20: (14, 36),
        21: (16, 34),
        22: (18, 32),
    }

    for y, (xl, xr) in belly_spans.items():
        px(img, xl, y, cu[0])
        px(img, xr, y, cu[0])
        span = xr - xl - 1
        for x in range(xl + 1, xr):
            # Normalized horizontal & vertical coordinates for spherical 3/4 shading
            nx = (x - 25.0) / 13.5
            ny = (y - 14.5) / 8.0
            # Light from top-left (-0.55, -0.55)
            d = math.hypot(nx + 0.48, ny + 0.42)
            if d < 0.36:
                c = cu[5]
            elif d < 0.72:
                c = cu[4]
            elif d < 1.12:
                c = cu[3]
            elif d < 1.48:
                c = cu[2]
            else:
                c = cu[1]
            # Subtle warm bounce rim-light on far-right edge of polished copper
            if x == xr - 1 and 13 <= y <= 18:
                c = cu[2]
            px(img, x, y, c)

    # Curved 3/4 horizontal riveted copper waist seam across the belly
    for x in range(12, 39):
        curve_y = 16 + int(round(1.6 * (1.0 - ((x - 25.0) / 13.5) ** 2)))
        px(img, x, curve_y, cu[1] if x > 26 else cu[2])
        if (x - 13) % 4 == 0 and 13 <= x <= 37:
            px(img, x, curve_y - 1, cu[5] if x < 26 else cu[4])

    # 5. 3/4 Top rim collar & inset circular copper lid (ellipse cx=25, cy=9, x=17..33, y=6..12)
    collar_rows = {
        6: (21, 29),
        7: (19, 31),
        8: (17, 33),
        9: (17, 33),
        10: (18, 32),
        11: (19, 31),
        12: (21, 29),
    }
    for y, (xl, xr) in collar_rows.items():
        if y == 6:
            hline(img, xl, xr, y, cu[0])
        elif y == 12:
            hline(img, xl, 25, y, cu[2])
            hline(img, 26, xr, y, cu[1])
        else:
            px(img, xl, y, cu[0])
            px(img, xr, y, cu[0])
            for x in range(xl + 1, xr):
                c = cu[5] if (x <= 24 and y == 11) else (cu[4] if x <= 26 else cu[3])
                px(img, x, y, c)

    # Inset domed copper lid inside collar seam (x=19..31, y=7..10)
    lid_rows = {7: (21, 29), 8: (19, 31), 9: (19, 31), 10: (20, 30)}
    for y, (xl, xr) in lid_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 7 or y == 10:
                px(img, x, y, cu[1] if x > 22 else cu[0])
            else:
                px(img, x, y, cu[5] if x <= 23 else (cu[4] if x <= 27 else cu[3]))

    # Chunky round lid finial knob at center (25, 7..8)
    hline(img, 24, 26, 6, cu[0])
    px(img, 23, 7, cu[0])
    px(img, 24, 7, cu[5])
    px(img, 25, 7, cu[4])
    px(img, 26, 7, cu[2])
    px(img, 27, 7, cu[0])
    hline(img, 24, 26, 8, cu[1])

    # 6. Short upturned copper spout poised over the front wheel (x=37..44, y=10..18)
    # Riveted copper mounting flange on right belly
    vline(img, 36, 15, 18, cu[1])
    px(img, 36, 14, cu[4])
    px(img, 36, 17, cu[4])

    # Upturned spout neck sweeping right and sharply up
    hline(img, 37, 41, 18, cu[0])

    hline(img, 37, 39, 17, cu[3])
    hline(img, 40, 41, 17, cu[2])
    px(img, 42, 17, cu[0])

    hline(img, 37, 39, 16, cu[4])
    hline(img, 40, 41, 16, cu[3])
    px(img, 42, 16, cu[1])
    px(img, 43, 16, cu[0])

    px(img, 38, 15, cu[0])
    hline(img, 39, 40, 15, cu[4])
    px(img, 41, 15, cu[3])
    px(img, 42, 15, cu[2])
    px(img, 43, 15, cu[0])

    px(img, 39, 14, cu[0])
    px(img, 40, 14, cu[5])
    px(img, 41, 14, cu[4])
    px(img, 42, 14, cu[2])
    px(img, 43, 14, cu[1])
    px(img, 44, 14, cu[0])

    px(img, 40, 13, cu[0])
    px(img, 41, 13, cu[5])
    px(img, 42, 13, cu[3])
    px(img, 43, 13, cu[2])
    px(img, 44, 13, cu[0])

    # 3/4 oval upturned spout mouth at top (y=10..12, x=40..44)
    px(img, 40, 12, cu[0])
    px(img, 41, 12, cu[5])
    hline(img, 42, 43, 12, cu[4])
    px(img, 44, 12, cu[0])

    px(img, 40, 11, cu[0])
    px(img, 41, 11, cu[4])
    px(img, 42, 11, cu[0])  # dark spout hole
    px(img, 43, 11, cu[3])
    px(img, 44, 11, cu[0])

    hline(img, 41, 43, 10, cu[0])

    # 7. Thick forged-iron loop handle arching high above the lid (y=1..10, x=15..35)
    # Mounting ears riveted to kettle shoulders
    frect(img, 15, 8, 17, 10, st[0])
    px(img, 16, 9, yl[4])
    frect(img, 33, 8, 35, 10, st[0])
    px(img, 34, 9, yl[3])

    # Top horizontal arch (y=1..3, leaving y=4..5 open window above lid knob at y=6)
    hline(img, 19, 31, 1, st[0])
    hline(img, 18, 25, 2, st[6])
    hline(img, 26, 32, 2, st[4])
    px(img, 17, 2, st[0])
    px(img, 33, 2, st[0])

    hline(img, 18, 24, 3, st[4])
    hline(img, 25, 32, 3, st[2])
    hline(img, 20, 30, 4, st[0])  # inner bottom edge of top loop arch

    # Left handle arch leg (x=15..19, y=3..8)
    px(img, 16, 3, st[0])
    px(img, 17, 3, st[5])
    px(img, 19, 4, st[0])

    px(img, 15, 4, st[0])
    px(img, 16, 4, st[5])
    px(img, 17, 4, st[4])
    px(img, 18, 4, st[0])

    for y in range(5, 8):
        px(img, 15, y, st[0])
        px(img, 16, y, st[5] if y < 7 else st[4])
        px(img, 17, y, st[3])
        px(img, 18, y, st[0])

    # Right handle arch leg (x=31..35, y=3..8)
    px(img, 34, 3, st[0])
    px(img, 33, 3, st[3])
    px(img, 31, 4, st[0])

    px(img, 32, 4, st[0])
    px(img, 33, 4, st[3])
    px(img, 34, 4, st[2])
    px(img, 35, 4, st[0])

    for y in range(5, 8):
        px(img, 32, y, st[0])
        px(img, 33, y, st[3])
        px(img, 34, y, st[1])
        px(img, 35, y, st[0])

    # 8. Front retaining cradle & low trolley chassis rail (y=22..25, x=8..43)
    # Iron retaining ring hugging bottom of copper belly
    hline(img, 17, 33, 22, st[0])
    hline(img, 18, 25, 22, st[4])
    hline(img, 26, 32, 22, st[2])

    # Lit oak front edge of trolley platform (y=23)
    px(img, 8, 23, wd[0])
    hline(img, 9, 24, 23, wd[5])
    hline(img, 25, 42, 23, wd[3])
    px(img, 43, 23, wd[0])

    # Low forged-iron side beam with rivets (y=24..25)
    px(img, 8, 24, st[0])
    hline(img, 9, 25, 24, st[3])
    hline(img, 26, 42, 24, st[2])
    px(img, 43, 24, st[0])
    for rx in (11, 21, 29, 40):
        px(img, rx, 24, st[5])

    hline(img, 9, 42, 25, st[0])

    # 9. Two low sturdy wheels (rear wheel at cx=15, front wheel under spout at cx=37)
    draw_wheel_34(img, 15, 26)
    draw_wheel_34(img, 37, 26)

    # Iron axle fork straps dropping from trolley beam to wheel hubs
    vline(img, 15, 23, 25, st[2])
    px(img, 14, 24, st[0])
    px(img, 16, 24, st[0])

    vline(img, 37, 23, 25, st[2])
    px(img, 36, 24, st[0])
    px(img, 38, 24, st[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-iron-waffle-stack", (32, 16), build_waffle_stack()),
        ("fa-dwarven-counterweight-clock", (32, 32), build_counterweight_clock()),
        ("fa-dwarven-copper-kettle-cart", (48, 32), build_copper_kettle_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()