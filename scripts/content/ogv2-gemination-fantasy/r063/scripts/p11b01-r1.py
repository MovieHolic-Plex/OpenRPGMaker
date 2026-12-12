import math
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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite is completely empty")


def draw_upside_down_helmet(img, hx, hy, variant=0):
    """
    Draws a 12x11 round iron helmet hanging upside down (hx..hx+11, hy..hy+10)
    in 3/4 top-down view: wide upturned steel brim & dark padded hollow interior
    at the top, rounded steel bowl hanging underneath.
    """
    st = RAMP["steel"]
    ch = RAMP["cha"]

    # Row 0 (back rim of upturned helmet)
    hline(img, hx + 2, hx + 9, hy + 0, st[0])
    hline(img, hx + 3, hx + 6, hy + 0, st[4])
    hline(img, hx + 7, hx + 8, hy + 0, st[3])
    pset(img, hx + 2, hy + 0, st[0])
    pset(img, hx + 9, hy + 0, st[0])

    # Row 1 (upper upturned brim + padded interior top)
    pset(img, hx + 1, hy + 1, st[0])
    pset(img, hx + 2, hy + 1, st[5])
    pset(img, hx + 3, hy + 1, ch[0])
    hline(img, hx + 4, hx + 6, hy + 1, ch[1])
    hline(img, hx + 7, hx + 8, hy + 1, ch[2])
    pset(img, hx + 9, hy + 1, st[3])
    pset(img, hx + 10, hy + 1, st[0])

    # Row 2 (widest open elliptical brim & padded interior cavity)
    pset(img, hx + 0, hy + 2, st[0])
    pset(img, hx + 1, hy + 2, st[6])
    pset(img, hx + 2, hy + 2, ch[0])
    hline(img, hx + 3, hx + 5, hy + 2, ch[1])
    hline(img, hx + 6, hx + 7, hy + 2, ch[2])
    hline(img, hx + 8, hx + 9, hy + 2, ch[3])
    pset(img, hx + 10, hy + 2, st[3])
    pset(img, hx + 11, hy + 2, st[0])

    # Row 3 (lower hollow interior + front brim curve starting)
    pset(img, hx + 0, hy + 3, st[0])
    pset(img, hx + 1, hy + 3, st[5])
    pset(img, hx + 2, hy + 3, st[6])
    hline(img, hx + 3, hx + 5, hy + 3, ch[1])
    hline(img, hx + 6, hx + 8, hy + 3, ch[2])
    pset(img, hx + 9, hy + 3, st[4])
    pset(img, hx + 10, hy + 3, st[2])
    pset(img, hx + 11, hy + 3, st[0])

    # Row 4 (front upturned iron brim wrapping across the front)
    pset(img, hx + 1, hy + 4, st[0])
    hline(img, hx + 2, hx + 4, hy + 4, st[6])
    hline(img, hx + 5, hx + 6, hy + 4, st[5])
    hline(img, hx + 7, hx + 8, hy + 4, st[4])
    pset(img, hx + 9, hy + 4, st[2])
    pset(img, hx + 10, hy + 4, st[0])

    # Row 5 (neck crease under brim + top of round upside-down dome)
    pset(img, hx + 1, hy + 5, st[0])
    pset(img, hx + 2, hy + 5, st[4])
    hline(img, hx + 3, hx + 4, hy + 5, st[5])
    hline(img, hx + 5, hx + 6, hy + 5, st[3])
    hline(img, hx + 7, hx + 8, hy + 5, st[2])
    pset(img, hx + 9, hy + 5, st[1])
    pset(img, hx + 10, hy + 5, st[0])

    # Row 6 (upper dome curve + specular sheen & rivets)
    pset(img, hx + 1, hy + 6, st[0])
    pset(img, hx + 2, hy + 6, st[5])
    hline(img, hx + 3, hx + 4, hy + 6, st[6])
    hline(img, hx + 5, hx + 6, hy + 6, st[4])
    hline(img, hx + 7, hx + 8, hy + 6, st[3])
    pset(img, hx + 9, hy + 6, st[1])
    pset(img, hx + 10, hy + 6, st[0])

    # Row 7 (mid round dome)
    pset(img, hx + 1, hy + 7, st[0])
    pset(img, hx + 2, hy + 7, st[4])
    hline(img, hx + 3, hx + 4, hy + 7, st[5])
    hline(img, hx + 5, hx + 6, hy + 7, st[4])
    pset(img, hx + 7, hy + 7, st[3])
    pset(img, hx + 8, hy + 7, st[2])
    pset(img, hx + 9, hy + 7, st[1])
    pset(img, hx + 10, hy + 7, st[0])

    # Row 8 (lower round dome tapering)
    pset(img, hx + 2, hy + 8, st[0])
    hline(img, hx + 3, hx + 4, hy + 8, st[4])
    hline(img, hx + 5, hx + 6, hy + 8, st[3])
    pset(img, hx + 7, hy + 8, st[2])
    pset(img, hx + 8, hy + 8, st[1])
    pset(img, hx + 9, hy + 8, st[0])

    # Row 9 (bottom dome curve)
    pset(img, hx + 3, hy + 9, st[0])
    pset(img, hx + 4, hy + 9, st[3])
    pset(img, hx + 5, hy + 9, st[2])
    hline(img, hx + 6, hx + 7, hy + 9, st[1])
    pset(img, hx + 8, hy + 9, st[0])

    # Row 10 (bottom outline of round iron dome)
    hline(img, hx + 4, hx + 7, hy + 10, st[0])

    # Subtle dwarven rivet / ridge details
    if variant == 0:
        pset(img, hx + 3, hy + 5, st[6])
        pset(img, hx + 7, hy + 5, st[4])
    else:
        # Center subtle iron crest rib on second helmet
        pset(img, hx + 5, hy + 5, st[5])
        pset(img, hx + 5, hy + 6, st[5])
        pset(img, hx + 5, hy + 7, st[5])
        pset(img, hx + 6, hy + 6, st[2])
        pset(img, hx + 6, hy + 7, st[2])


def draw_dwarf_kettle_helmet_rack():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wd = RAMP["wood"]
    dw = RAMP["darkwood"]
    cd = RAMP["cedar"]
    st = RAMP["steel"]
    ch = RAMP["cha"]
    og = RAMP["orange"]
    asp = RAMP["asphalt"]

    # 1. Soft opaque contact shadow under the wooden stand base
    hline(img, 2, 29, 46, dw[0])
    hline(img, 1, 8, 45, dw[0])
    hline(img, 23, 30, 45, dw[0])
    hline(img, 9, 22, 45, asp[0])

    # 2. Top plane of wooden wall-style stand (y=2..8, 3/4 top-down shelf/cap)
    hline(img, 4, 27, 2, wd[0])
    for y, (lx, rx) in enumerate([(3, 28), (3, 28), (2, 29), (2, 29), (2, 29)], start=3):
        pset(img, lx, y, wd[0])
        pset(img, rx, y, wd[0])
        for x in range(lx + 1, rx):
            if y == 3:
                col = wd[6] if x < 22 else wd[5]
            elif y == 5:
                col = wd[2]  # horizontal plank seam on top surface
            elif x < 12:
                col = wd[5]
            elif x < 23:
                col = wd[4]
            else:
                col = wd[3]
            pset(img, x, y, col)
        pset(img, lx + 1, y, wd[6] if y < 6 else wd[5])

    # Front lip of top beam (y=8..9)
    pset(img, 2, 8, wd[0])
    hline(img, 3, 15, 8, wd[5])
    hline(img, 16, 24, 8, wd[4])
    hline(img, 25, 28, 8, wd[3])
    pset(img, 29, 8, wd[0])

    pset(img, 2, 9, wd[0])
    hline(img, 3, 18, 9, wd[2])
    hline(img, 19, 28, 9, wd[1])
    pset(img, 29, 9, wd[0])

    # Dwarven iron corner brackets on top beam
    fill_rect(img, 2, 7, 4, 9, st[0])
    pset(img, 3, 7, st[5])
    pset(img, 3, 8, st[4])
    fill_rect(img, 27, 7, 29, 9, st[0])
    pset(img, 28, 7, st[3])
    pset(img, 28, 8, st[2])

    # 3. Side posts & vertical-planked dark wood backboard (y=10..39)
    for y in range(10, 40):
        # Left post (x=2..4)
        pset(img, 2, y, wd[0])
        pset(img, 3, y, wd[4])
        pset(img, 4, y, wd[2])
        # Right post (x=27..29)
        pset(img, 27, y, wd[3])
        pset(img, 28, y, wd[2])
        pset(img, 29, y, wd[0])
        # Recessed backboard planks (x=5..26)
        for x in range(5, 27):
            if y == 10:
                c = dw[1]
            elif x in (10, 16, 21):
                c = dw[1]  # vertical plank grooves
            elif x < 16 and y < 28:
                c = dw[3]
            else:
                c = dw[2]
            pset(img, x, y, c)

    # 4. Bottom wooden base platform / floor feet in 3/4 view (y=39..45)
    # Top plane of bottom base ledge (y=39..42)
    hline(img, 2, 29, 39, wd[2])
    for y in range(40, 43):
        pset(img, 1, y, wd[0])
        pset(img, 30, y, wd[0])
        for x in range(2, 30):
            if y == 40:
                c = wd[5] if x < 16 else wd[4]
            elif x < 11:
                c = wd[4]
            elif x < 22:
                c = wd[2] if y == 42 else wd[3]  # shadow under kettle
            else:
                c = wd[3]
            pset(img, x, y, c)

    # Front face of base & sturdy left/right block feet (y=43..45)
    pset(img, 1, 43, wd[0])
    hline(img, 2, 14, 43, wd[3])
    hline(img, 15, 29, 43, wd[2])
    pset(img, 30, 43, wd[0])

    # Left foot (x=1..8, y=44..45), arch gap (x=9..22), right foot (x=23..30, y=44..45)
    pset(img, 1, 44, wd[0])
    hline(img, 2, 7, 44, wd[1])
    pset(img, 8, 44, wd[0])
    hline(img, 9, 22, 44, wd[0])
    pset(img, 23, 44, wd[0])
    hline(img, 24, 29, 44, wd[1])
    pset(img, 30, 44, wd[0])

    hline(img, 2, 7, 45, wd[0])
    hline(img, 24, 29, 45, wd[0])

    # 5. Upper horizontal peg rail (y=11..13) + Peg 1 (left) & Peg 2 (right)
    hline(img, 5, 26, 11, wd[4])
    hline(img, 5, 26, 12, wd[3])
    hline(img, 5, 26, 13, dw[1])

    for px in (8, 22):
        # Hanging strap loop wrapping over peg
        hline(img, px, px + 1, 10, ch[4])
        pset(img, px - 1, 11, ch[4])
        pset(img, px - 1, 12, ch[3])
        pset(img, px + 2, 11, ch[2])
        pset(img, px + 2, 12, ch[1])
        # Protruding wooden peg knob (3/4 top-left lit)
        pset(img, px, 11, cd[6])
        pset(img, px + 1, 11, cd[4])
        pset(img, px, 12, cd[4])
        pset(img, px + 1, 12, wd[2])

    # Cast shadows of upper helmets on backboard
    hline(img, 6, 14, 24, dw[0])
    hline(img, 20, 26, 24, dw[0])

    # Draw the two upside-down round iron helmets hanging from Peg 1 & Peg 2
    draw_upside_down_helmet(img, 3, 13, variant=0)
    draw_upside_down_helmet(img, 17, 13, variant=1)

    # 6. Lower horizontal peg rail (y=26..28) + Peg 3 (center)
    hline(img, 5, 26, 26, wd[4])
    hline(img, 5, 26, 27, wd[3])
    hline(img, 5, 26, 28, dw[1])

    # Third wooden peg protruding at center (x=15..16, y=26..27)
    pset(img, 15, 26, cd[6])
    pset(img, 16, 26, cd[4])
    pset(img, 15, 27, cd[4])
    pset(img, 16, 27, wd[2])
    hline(img, 15, 16, 28, wd[0])

    # 7. Copper kettle hanging on the third peg
    # Arched iron bail handle hooked over Peg 3 (y=25..31, x=11..20)
    hline(img, 14, 17, 25, st[5])
    pset(img, 17, 25, st[4])
    pset(img, 13, 26, st[5])
    pset(img, 18, 26, st[3])
    pset(img, 12, 27, st[4])
    pset(img, 12, 28, st[4])
    pset(img, 19, 27, st[3])
    pset(img, 19, 28, st[2])
    pset(img, 11, 29, st[3])
    pset(img, 11, 30, st[2])
    pset(img, 20, 29, st[2])
    pset(img, 20, 30, st[1])

    # Cast shadow behind/under copper kettle on backboard & base
    hline(img, 12, 21, 41, wd[1])
    hline(img, 13, 20, 42, wd[1])

    # Copper kettle body (x=9..22, y=30..41)
    # Row 30: top back outline & central lid knob top
    hline(img, 12, 19, 30, og[0])
    pset(img, 15, 30, og[5])
    pset(img, 16, 30, og[4])

    # Row 31: upper 3/4 shoulder plane + lid knob base
    pset(img, 10, 31, og[0])
    pset(img, 11, 31, og[4])
    pset(img, 12, 31, og[4])
    pset(img, 13, 31, og[1])  # lid seam
    pset(img, 14, 31, og[4])
    pset(img, 15, 31, og[3])  # knob base
    pset(img, 16, 31, og[1])  # knob shadow
    pset(img, 17, 31, og[3])
    pset(img, 18, 31, og[1])  # lid seam
    pset(img, 19, 31, og[3])
    pset(img, 20, 31, og[2])
    pset(img, 21, 31, og[0])

    # Row 32: 3/4 top lid & shoulder ellipse
    pset(img, 10, 32, og[0])
    pset(img, 11, 32, og[5])
    pset(img, 12, 32, og[1])
    hline(img, 13, 15, 32, og[4])
    hline(img, 16, 18, 32, og[3])
    pset(img, 19, 32, og[1])
    pset(img, 20, 32, og[2])
    pset(img, 21, 32, og[0])

    # Row 33: front seam of sunken lid + bright copper top shoulder
    pset(img, 9, 33, og[0])
    pset(img, 10, 33, og[4])
    pset(img, 11, 33, og[5])
    pset(img, 12, 33, og[4])
    hline(img, 13, 18, 33, og[1])  # front lid seam ellipse
    pset(img, 19, 33, og[3])
    pset(img, 20, 33, og[2])
    pset(img, 21, 33, og[1])
    pset(img, 22, 33, og[0])

    # Row 34: front rim of kettle top plane transitioning to belly
    pset(img, 9, 34, og[0])
    pset(img, 10, 34, og[4])
    hline(img, 11, 14, 34, og[5])
    hline(img, 15, 17, 34, og[4])
    hline(img, 18, 19, 34, og[3])
    pset(img, 20, 34, og[2])
    pset(img, 21, 34, og[1])
    pset(img, 22, 34, og[0])

    # Rows 35..38: plump copper belly
    belly_rows = [
        (35, [og[0], og[3], og[5], og[5], og[4], og[4], og[3], og[3], og[3], og[2], og[2], og[1], og[1], og[0]]),
        (36, [og[0], og[3], og[4], og[5], og[4], og[4], og[3], og[3], og[2], og[2], og[2], og[1], og[1], og[0]]),
        (37, [og[0], og[2], og[4], og[4], og[4], og[3], og[3], og[3], og[2], og[2], og[1], og[1], og[1], og[0]]),
        (38, [og[0], og[2], og[3], og[4], og[3], og[3], og[3], og[2], og[2], og[2], og[1], og[1], og[1], og[0]]),
    ]
    for ry, cols in belly_rows:
        for dx, c in enumerate(cols):
            pset(img, 9 + dx, ry, c)

    # Row 39: lower belly rounding in
    pset(img, 10, 39, og[0])
    pset(img, 11, 39, og[2])
    hline(img, 12, 14, 39, og[3])
    hline(img, 15, 17, 39, og[2])
    hline(img, 18, 20, 39, og[1])
    pset(img, 21, 39, og[0])

    # Row 40: bottom curve
    pset(img, 11, 40, og[0])
    hline(img, 12, 14, 40, og[2])
    hline(img, 15, 19, 40, og[1])
    pset(img, 20, 40, og[0])

    # Row 41: bottom copper outline
    hline(img, 12, 19, 41, og[0])

    # Curved gooseneck copper spout on right side (x=21..26, y=31..37)
    # Outline first
    pset(img, 24, 31, og[0])
    pset(img, 26, 31, og[0])
    pset(img, 23, 32, og[0])
    pset(img, 26, 32, og[0])
    pset(img, 23, 33, og[0])
    pset(img, 26, 33, og[0])
    pset(img, 22, 34, og[0])
    pset(img, 25, 34, og[0])
    pset(img, 25, 35, og[0])
    pset(img, 24, 36, og[0])
    hline(img, 22, 23, 37, og[0])
    # Spout copper fill & dark opening
    pset(img, 25, 31, og[0])  # spout opening
    pset(img, 24, 32, og[5])
    pset(img, 25, 32, og[3])
    pset(img, 24, 33, og[4])
    pset(img, 25, 33, og[2])
    pset(img, 23, 34, og[4])
    pset(img, 24, 34, og[2])
    pset(img, 22, 35, og[3])
    pset(img, 23, 35, og[4])
    pset(img, 24, 35, og[1])
    pset(img, 22, 36, og[2])
    pset(img, 23, 36, og[1])

    return img


def sample_polyline(ctrl, step=0.15):
    pts = []
    arc = 0.0
    for i in range(len(ctrl) - 1):
        x0, y0 = ctrl[i]
        x1, y1 = ctrl[i + 1]
        seg_len = math.hypot(x1 - x0, y1 - y0)
        n = max(1, int(math.ceil(seg_len / step)))
        for k in range(n):
            t = k / n
            px = x0 + (x1 - x0) * t
            py = y0 + (y1 - y0) * t
            pts.append((px, py, arc + seg_len * t))
        arc += seg_len
    pts.append((ctrl[-1][0], ctrl[-1][1], arc))
    return pts


def draw_iron_sausage_stuffer():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = RAMP["wood"]
    dw = RAMP["darkwood"]
    cd = RAMP["cedar"]
    fw = RAMP["floorwood"]
    ku = RAMP["kuro"]
    st = RAMP["steel"]
    mp = RAMP["maple"]
    ak = RAMP["aka"]
    cr = RAMP["cream"]

    # 1. Soft opaque contact shadow under the wooden board (y=28..30, x=3..45)
    hline(img, 4, 44, 29, wd[0])
    hline(img, 5, 43, 30, dw[0])
    vline(img, 44, 14, 28, wd[0])
    vline(img, 45, 15, 27, dw[0])

    # 2. Wooden butcher board in 3/4 top-down view (x=2..43, y=11..28)
    hline(img, 5, 41, 11, cd[0])
    for y in range(12, 26):
        lx = 4 if y == 12 else 3
        rx = 42 if y == 12 else 43
        pset(img, lx, y, cd[0])
        pset(img, rx, y, cd[0])
        for x in range(lx + 1, rx):
            if y == 12:
                c = cd[6] if x < 20 else cd[5]
            elif y == 25:
                c = cd[5] if x < 24 else cd[4]
            elif y in (16, 21):
                c = cd[2] if (x + y) % 7 != 0 else cd[3]  # plank grain lines
            elif x + y < 34:
                c = cd[5] if (x * 3 + y) % 13 == 0 else cd[4]
            else:
                c = cd[4] if (x + y * 2) % 9 == 0 else cd[3]
            pset(img, x, y, c)
        pset(img, lx + 1, y, cd[5])

    # Front thickness of wooden board (y=26..28)
    for y in (26, 27):
        pset(img, 3, y, wd[0])
        pset(img, 43, y, wd[0])
        for x in range(4, 43):
            if x in (15, 29):
                c = wd[2]
            elif y == 26:
                c = cd[2] if x < 25 else cd[1]
            else:
                c = cd[1] if x < 22 else wd[2]
            pset(img, x, y, c)
    hline(img, 4, 42, 28, wd[0])

    # Cast shadow on board to bottom-right of upright stuffer
    for y in range(20, 26):
        for x in range(18, 25):
            dx = (x - 15.5) / 8.5
            dy = (y - 22.5) / 3.2
            if dx * dx + dy * dy <= 1.0:
                pset(img, x, y, cd[1] if y < 25 else cd[2])

    # 3. Coil of sausage on right side of wooden board (x=24..42, y=13..24)
    # Smooth spiral control polyline from inner center tip out to the bottom spout
    coil_ctrl = [
        (36.0, 18.5),
        (33.0, 18.6),
        (29.4, 18.4),
        (27.8, 17.8),
        (27.4, 16.9),
        (28.2, 15.7),
        (30.6, 14.9),
        (34.5, 14.8),
        (37.8, 15.3),
        (39.7, 16.5),
        (40.4, 18.2),
        (39.9, 20.1),
        (38.1, 21.7),
        (35.0, 22.2),
        (30.5, 22.2),
        (27.2, 21.7),
        (24.4, 21.1),
    ]
    pts = sample_polyline(coil_ctrl, step=0.12)

    # First pass: cast shadow of sausage coil onto the wooden board top plane
    for py in range(14, 26):
        for px in range(24, 43):
            min_d = 99.0
            for sx, sy, _ in pts:
                d = math.hypot(px - (sx + 1.1), py - (sy + 1.2))
                if d < min_d:
                    min_d = d
            if min_d <= 2.15 and 12 <= py <= 25 and 4 <= px <= 42:
                pset(img, px, py, wd[2] if min_d < 1.3 else cd[1])

    # Second pass: render 3D shaded sausage coil with crisp 1px dark crease separation
    for py in range(12, 26):
        for px in range(24, 43):
            best_d = 99.0
            best_pt = None
            for sx, sy, s_arc in pts:
                d = math.hypot(px - sx, py - sy)
                if d < best_d:
                    best_d = d
                    best_pt = (sx, sy, s_arc)

            if best_d <= 2.22:
                sx, sy, s_arc = best_pt
                # Check distance to any separate loop of the spiral
                second_turn_d = 99.0
                for ox, oy, o_arc in pts:
                    if abs(o_arc - s_arc) > 7.5:
                        od = math.hypot(px - ox, py - oy)
                        if od < second_turn_d:
                            second_turn_d = od

                if best_d > 1.42 or (second_turn_d < 2.18 and best_d > 1.18):
                    pset(img, px, py, mp[0])
                else:
                    dx = px - sx
                    dy = py - sy
                    lit = -(0.40 * dx + 0.92 * dy)
                    # Add subtle plump link pinch marks along arc length
                    if int(round(s_arc)) in (9, 19, 30) and abs(s_arc - round(s_arc)) < 0.35:
                        lit -= 0.38
                    if lit > 0.68:
                        col = ak[6]
                    elif lit > 0.22:
                        col = mp[5]
                    elif lit > -0.22:
                        col = mp[4]
                    elif lit > -0.68:
                        col = mp[3]
                    elif lit > -1.05:
                        col = mp[2]
                    else:
                        col = mp[1]
                    pset(img, px, py, col)

    # Specular glossy casing glints on top-left crests of the sausage coil
    for gx, gy in [(31, 14), (35, 14), (29, 18), (33, 18), (29, 21), (34, 21), (39, 16)]:
        pset(img, gx, gy, ak[7])

    # Tied butcher-twine knot at the inner center tip of the coil (x=37, y=18..19)
    pset(img, 37, 18, cr[5])
    pset(img, 37, 19, cr[3])
    pset(img, 38, 18, mp[0])
    pset(img, 38, 19, mp[0])

    # 4. Upright iron sausage stuffer mounted on left side of board (x=6..21, y=1..25)
    # Elliptical cast-iron mounting base flange on board (x=6..21, y=20..25)
    for py in range(20, 26):
        for px in range(6, 22):
            nx = (px - 13.5) / 7.8
            ny = (py - 22.7) / 2.6
            r = math.hypot(nx, ny)
            if r <= 1.0:
                if r > 0.80:
                    pset(img, px, py, ku[0])
                elif px < 11:
                    pset(img, px, py, ku[5] if py < 23 else ku[4])
                elif px < 16:
                    pset(img, px, py, ku[3])
                else:
                    pset(img, px, py, ku[2])
    # Steel mounting bolts on base flange
    pset(img, 7, 23, st[6])
    pset(img, 20, 23, st[4])

    # Upright cast-iron cylinder barrel (x=8..19, y=10..24)
    barrel_shades = [
        ku[0],  # x=8 outline
        ku[3],  # x=9 reflected left rim
        ku[5],  # x=10 lit left
        ku[6],  # x=11 specular band
        ku[6],  # x=12 specular band
        ku[5],  # x=13 upper-mid
        ku[4],  # x=14 mid
        ku[3],  # x=15 mid-dark
        ku[2],  # x=16 shadow
        ku[2],  # x=17 deep shadow
        ku[1],  # x=18 core shadow
        ku[0],  # x=19 outline
    ]
    for py in range(10, 24):
        for dx, col in enumerate(barrel_shades):
            px = 8 + dx
            if py == 23 and dx in (0, 11):
                continue
            if py == 23 and dx in (1, 10):
                pset(img, px, py, ku[0])
            else:
                # Extra top highlight near upper collar
                if dx == 3 and 12 <= py <= 15:
                    pset(img, px, py, ku[7])
                else:
                    pset(img, px, py, col)
    # Curved 3/4 bottom seam of cylinder barrel at y=24
    hline(img, 10, 17, 24, ku[0])
    hline(img, 11, 13, 23, ku[4])
    hline(img, 14, 16, 23, ku[2])

    # Mid reinforcing iron band around upright cylinder (y=16..17, x=7..20)
    pset(img, 7, 16, ku[0])
    pset(img, 7, 17, ku[0])
    pset(img, 20, 16, ku[0])
    pset(img, 20, 17, ku[0])
    for dx, idx in enumerate([4, 6, 7, 7, 6, 5, 4, 3, 3, 2], start=1):
        pset(img, 7 + dx, 16, ku[idx])
        pset(img, 7 + dx, 17, ku[max(1, idx - 2)])
    pset(img, 18, 16, ku[2])
    pset(img, 19, 16, ku[1])
    pset(img, 18, 17, ku[1])
    pset(img, 19, 17, ku[1])

    # 3/4 Top-down elliptical cylinder mouth & collar (x=7..20, y=6..12)
    for py in range(6, 13):
        for px in range(7, 21):
            nx = (px - 13.5) / 6.8
            ny = (py - 9.0) / 3.2
            r = math.hypot(nx, ny)
            if r <= 1.0:
                if r > 0.78:
                    pset(img, px, py, ku[0])
                elif r > 0.56:
                    # Bright metallic top rim ellipse
                    if px + py < 22:
                        pset(img, px, py, ku[7] if px < 13 else ku[6])
                    else:
                        pset(img, px, py, ku[5] if px < 15 else ku[3])
                else:
                    # Recessed inner cylinder cavity & plunger press plate
                    if px < 12 and py < 10:
                        pset(img, px, py, ku[1])  # inner left shadow wall
                    elif py == 10:
                        pset(img, px, py, ku[4])  # plunger plate top
                    else:
                        pset(img, px, py, ku[2])

    # Cast-iron cross-yoke bridge spanning top mouth (x=8..19, y=8..9)
    hline(img, 8, 19, 8, ku[5])
    pset(img, 10, 8, ku[6])
    pset(img, 11, 8, ku[6])
    hline(img, 8, 19, 9, ku[2])
    # Central threaded boss collar at (x=12..15, y=7..9)
    fill_rect(img, 12, 7, 15, 9, ku[0])
    pset(img, 13, 7, ku[6])
    pset(img, 14, 7, ku[4])
    pset(img, 13, 8, ku[5])
    pset(img, 14, 8, ku[3])

    # 5. Short tapered steel spout at bottom-right of cylinder (x=19..24, y=19..23)
    # Mounting ring at cylinder wall (x=19, y=19..23)
    pset(img, 19, 19, st[0])
    pset(img, 19, 20, st[5])
    pset(img, 19, 21, st[4])
    pset(img, 19, 22, st[2])
    pset(img, 19, 23, st[0])
    # Short spout nozzle tube (x=20..24, y=19..23)
    hline(img, 20, 23, 19, st[0])
    hline(img, 20, 22, 20, st[6])
    hline(img, 23, 24, 20, st[5])
    hline(img, 20, 23, 21, st[4])
    pset(img, 24, 21, st[3])
    hline(img, 20, 23, 22, st[2])
    pset(img, 24, 22, st[1])
    hline(img, 20, 23, 23, st[0])

    # 6. Vertical threaded screw shaft & crank handle on top (y=1..7, x=12..25)
    # Vertical steel screw shaft rising out of top center (x=12..15, y=4..7)
    for py in range(4, 8):
        pset(img, 12, py, st[0])
        pset(img, 13, py, st[6] if py % 2 == 0 else st[4])
        pset(img, 14, py, st[3] if py % 2 == 0 else st[2])
        pset(img, 15, py, st[0])

    # Horizontal steel crank arm sweeping right across top (x=12..23, y=2..5)
    hline(img, 13, 21, 2, st[0])
    pset(img, 12, 3, st[0])
    hline(img, 13, 18, 3, st[6])
    hline(img, 19, 22, 3, st[5])
    pset(img, 12, 4, st[0])
    hline(img, 13, 17, 4, st[4])
    hline(img, 18, 22, 4, st[3])
    hline(img, 16, 22, 5, st[0])

    # Upright turned wooden handle grip knob at end of crank arm (x=22..25, y=1..5)
    hline(img, 23, 24, 1, fw[0])
    pset(img, 22, 2, fw[0])
    pset(img, 23, 2, fw[5])  # 3/4 lit top plane of wooden grip
    pset(img, 24, 2, fw[4])
    pset(img, 25, 2, fw[0])

    pset(img, 22, 3, fw[0])
    pset(img, 23, 3, fw[4])
    pset(img, 24, 3, fw[3])
    pset(img, 25, 3, fw[0])

    pset(img, 22, 4, fw[0])
    pset(img, 23, 4, fw[3])
    pset(img, 24, 4, fw[2])
    pset(img, 25, 4, fw[0])

    hline(img, 22, 24, 5, fw[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-kettle-helmet-rack", (32, 48), draw_dwarf_kettle_helmet_rack()),
        ("fa-iron-sausage-stuffer", (48, 32), draw_iron_sausage_stuffer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()