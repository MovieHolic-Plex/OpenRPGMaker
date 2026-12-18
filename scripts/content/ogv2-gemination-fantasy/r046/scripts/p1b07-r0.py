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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def pset(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        pset(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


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
                    f"{sprite_id}: color ({r}, {g}, {b}) at ({x}, {y}) is not in locked palette"
                )


def draw_brass_lantern_shells():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["yellow"]   # 0:darkest bronze outline .. 5:specular brass highlight
    I = PAL["cha"]      # deep warm hollow interior shadow
    S = PAL["kuro"]     # raw unfinished burner ring / solder
    SH = PAL["pavement"]

    # Soft opaque floor contact shadows
    hline(img, 2, 15, 28, SH[0])
    pset(img, 1, 28, SH[1])
    pset(img, 15, 27, SH[1])
    pset(img, 16, 27, SH[1])

    hline(img, 17, 30, 30, SH[0])
    pset(img, 16, 30, SH[1])
    pset(img, 31, 30, SH[1])
    pset(img, 30, 29, SH[0])
    pset(img, 31, 29, SH[1])
    pset(img, 30, 28, SH[1])

    # ==========================================================
    # 1. TALL UNFINISHED SQUARE BRASS LANTERN (x=1..15, y=1..27)
    # ==========================================================
    # Unfinished top vent chimney collar (3/4 view open square hole on top)
    hline(img, 6, 10, 1, B[0])
    pset(img, 6, 2, B[0])
    pset(img, 7, 2, B[5])
    pset(img, 8, 2, I[0])
    pset(img, 9, 2, I[0])
    pset(img, 10, 2, B[0])

    pset(img, 6, 3, B[0])
    pset(img, 7, 3, B[5])
    pset(img, 8, 3, B[4])
    pset(img, 9, 3, B[3])
    pset(img, 10, 3, B[0])

    # Back eave & collar neck at y=4
    hline(img, 2, 5, 4, B[0])
    pset(img, 6, 4, B[0])
    pset(img, 7, 4, B[4])
    pset(img, 8, 4, B[3])
    pset(img, 9, 4, B[1])
    pset(img, 10, 4, B[0])
    hline(img, 11, 14, 4, B[0])

    # Peaked 4-sided pyramid cap in 3/4 top-down view (y=5..11, x=1..15)
    vline(img, 1, 5, 11, B[0])
    vline(img, 15, 5, 11, B[0])

    # Row y=5 (collar base molding & upper slopes)
    pset(img, 2, 5, B[5])
    hline(img, 3, 5, 5, B[4])
    pset(img, 6, 5, B[1])
    pset(img, 7, 5, B[2])
    pset(img, 8, 5, B[2])
    pset(img, 9, 5, B[1])
    pset(img, 10, 5, B[1])
    hline(img, 11, 13, 5, B[2])
    pset(img, 14, 5, B[1])

    # Pyramid 4 slopes y=6..9
    for y in range(6, 10):
        dy = y - 5
        rx_l = 6 - dy
        rx_r = 10 + dy
        for x in range(2, 15):
            if x < rx_l:
                c = B[5] if (x == 2 and y <= 7) else B[4]
            elif x == rx_l:
                c = B[5]
            elif x < rx_r:
                if x <= 7:
                    c = B[4]
                elif x <= 10:
                    c = B[3]
                else:
                    c = B[2]
            elif x == rx_r:
                c = B[3]
            else:
                c = B[2] if y <= 7 else B[1]
            pset(img, x, y, c)

    # Front eave fascia (y=10) & eave bottom outline (y=11)
    hline(img, 2, 4, 10, B[5])
    hline(img, 5, 7, 10, B[4])
    hline(img, 8, 11, 10, B[3])
    hline(img, 12, 13, 10, B[2])
    pset(img, 14, 10, B[1])
    hline(img, 1, 15, 11, B[0])

    # Tall square body (x=2..14, y=12..24)
    vline(img, 2, 12, 24, B[0])
    vline(img, 14, 12, 24, B[0])

    # Under-eave cast shadow & upper frame rail
    hline(img, 3, 13, 12, B[1])
    hline(img, 3, 6, 13, B[4])
    hline(img, 7, 10, 13, B[3])
    hline(img, 11, 13, 13, B[2])
    pset(img, 3, 13, B[5])   # corner rivet highlight
    pset(img, 13, 13, B[1])  # shaded right rivet

    # Opening top lip (y=14)
    pset(img, 3, 14, B[4])
    hline(img, 4, 12, 14, B[0])
    pset(img, 13, 14, B[2])

    # Left & right vertical brass corner posts (y=15..23)
    for y in range(15, 24):
        pset(img, 3, y, B[5] if y <= 17 else (B[4] if y <= 21 else B[3]))
        pset(img, 13, y, B[2] if y <= 19 else B[1])

    # Broad empty glassless front opening (x=4..12, y=15..23)
    # Upper hollow cavity (y=15..19) showing inner side thickness & recessed back frame
    for y in range(15, 20):
        pset(img, 4, y, B[1])   # lit inner-left wall thickness
        hline(img, 5, 11, y, I[0])
        pset(img, 12, y, I[0])
    # Subtle rear empty frame visible inside hollow shell
    hline(img, 6, 10, 16, I[2])
    vline(img, 6, 16, 19, I[2])
    vline(img, 10, 16, 19, I[1])
    fill_rect(img, 7, 17, 9, 19, I[1])

    # Inner back floor seam (y=20)
    pset(img, 4, 20, B[2])
    hline(img, 5, 11, 20, B[0])
    pset(img, 12, 20, I[0])

    # 3/4 visible interior brass floor pan inside empty opening (y=21..23)
    hline(img, 4, 8, 21, B[2])
    hline(img, 9, 11, 21, B[1])
    pset(img, 12, 21, B[0])

    hline(img, 4, 8, 22, B[3])
    hline(img, 9, 11, 22, B[2])
    pset(img, 12, 22, B[1])

    hline(img, 4, 7, 23, B[3])
    hline(img, 8, 10, 23, B[2])
    hline(img, 11, 12, 23, B[1])

    # Raw unfinished circular candle/wick socket cup on interior floor
    pset(img, 7, 21, S[5])
    pset(img, 8, 21, I[0])
    pset(img, 9, 21, S[3])
    pset(img, 7, 22, S[3])
    pset(img, 8, 22, S[4])
    pset(img, 9, 22, S[1])

    # Empty glass-retainer tabs waiting for front glass pane
    pset(img, 4, 18, B[4])
    pset(img, 12, 18, B[2])

    # Lit front bottom window sill (y=24)
    pset(img, 3, 24, B[4])
    hline(img, 4, 8, 24, B[5])
    hline(img, 9, 12, 24, B[4])
    pset(img, 13, 24, B[2])

    # Flared base skirt & corner feet (x=1..15, y=25..27)
    pset(img, 1, 25, B[0])
    hline(img, 2, 6, 25, B[5])
    hline(img, 7, 11, 25, B[4])
    hline(img, 12, 14, 25, B[2])
    pset(img, 15, 25, B[0])

    pset(img, 1, 26, B[0])
    hline(img, 2, 5, 26, B[3])
    hline(img, 6, 10, 26, B[0])  # raised arch outline between feet
    hline(img, 11, 14, 26, B[1])
    pset(img, 15, 26, B[0])

    hline(img, 1, 5, 27, B[0])
    hline(img, 6, 10, 27, SH[0])
    hline(img, 11, 15, 27, B[0])

    # ============================================================
    # 2. SQUAT UNFINISHED SQUARE BRASS LANTERN (x=16..30, y=13..29)
    # ============================================================
    # Unfinished top vent collar (x=21..25, y=13..15)
    hline(img, 21, 25, 13, B[0])
    pset(img, 21, 14, B[0])
    pset(img, 22, 14, B[5])
    pset(img, 23, 14, I[0])
    pset(img, 24, 14, I[0])
    pset(img, 25, 14, B[0])

    hline(img, 17, 20, 15, B[0])
    pset(img, 21, 15, B[0])
    pset(img, 22, 15, B[4])
    pset(img, 23, 15, B[3])
    pset(img, 24, 15, B[1])
    pset(img, 25, 15, B[0])
    hline(img, 26, 29, 15, B[0])

    # Peaked 4-sided pyramid cap in 3/4 view (x=16..30, y=16..20)
    vline(img, 16, 16, 20, B[0])
    vline(img, 30, 16, 20, B[0])

    pset(img, 17, 16, B[5])
    hline(img, 18, 20, 16, B[4])
    pset(img, 21, 16, B[1])
    pset(img, 22, 16, B[2])
    pset(img, 23, 16, B[2])
    pset(img, 24, 16, B[1])
    pset(img, 25, 16, B[1])
    hline(img, 26, 28, 16, B[2])
    pset(img, 29, 16, B[1])

    for y in (17, 18):
        dy = y - 15
        rx_l = 21 - dy
        rx_r = 25 + dy
        for x in range(17, 30):
            if x < rx_l:
                c = B[5] if x == 17 else B[4]
            elif x == rx_l:
                c = B[5]
            elif x < rx_r:
                if x <= 22:
                    c = B[4]
                elif x <= 25:
                    c = B[3]
                else:
                    c = B[2]
            elif x == rx_r:
                c = B[3]
            else:
                c = B[1]
            pset(img, x, y, c)

    # Eave fascia (y=19) & bottom outline (y=20)
    hline(img, 17, 19, 19, B[5])
    hline(img, 20, 22, 19, B[4])
    hline(img, 23, 26, 19, B[3])
    hline(img, 27, 28, 19, B[2])
    pset(img, 29, 19, B[1])
    hline(img, 16, 30, 20, B[0])

    # Squat broad square body (x=17..29, y=21..26)
    vline(img, 17, 21, 26, B[0])
    vline(img, 29, 21, 26, B[0])

    # Top frame bar under eaves (y=21) & opening top lip (y=22)
    pset(img, 18, 21, B[4])
    hline(img, 19, 23, 21, B[3])
    hline(img, 24, 27, 21, B[2])
    pset(img, 28, 21, B[1])

    pset(img, 18, 22, B[5])
    hline(img, 19, 27, 22, B[0])
    pset(img, 28, 22, B[2])

    for y in range(23, 27):
        pset(img, 18, y, B[4] if y <= 25 else B[3])
        pset(img, 28, y, B[2] if y <= 24 else B[1])

    # Broad empty glassless opening (x=19..27, y=23..26)
    pset(img, 19, 23, B[1])
    hline(img, 20, 26, 23, I[0])
    hline(img, 21, 25, 23, I[2])
    pset(img, 27, 23, I[0])

    pset(img, 19, 24, B[2])
    hline(img, 20, 26, 24, B[0])
    pset(img, 27, 24, I[0])

    # 3/4 interior floor pan (y=25..26) + raw burner hole + glass clips
    hline(img, 19, 23, 25, B[3])
    hline(img, 24, 26, 25, B[2])
    pset(img, 27, 25, B[1])

    hline(img, 19, 23, 26, B[3])
    hline(img, 24, 26, 26, B[2])
    pset(img, 27, 26, B[1])

    # Unfinished burner socket hole in squat lantern
    pset(img, 22, 25, S[5])
    pset(img, 23, 25, I[0])
    pset(img, 24, 25, S[3])
    pset(img, 22, 26, S[3])
    pset(img, 23, 26, S[4])
    pset(img, 24, 26, S[1])

    # Empty glass clips on side pillars
    pset(img, 19, 24, B[4])
    pset(img, 27, 24, B[2])

    # Lit sill & flared base skirt (x=16..30, y=27..29)
    pset(img, 16, 27, B[0])
    hline(img, 17, 23, 27, B[5])
    hline(img, 24, 27, 27, B[4])
    hline(img, 28, 29, 27, B[2])
    pset(img, 30, 27, B[0])

    pset(img, 16, 28, B[0])
    hline(img, 17, 20, 28, B[3])
    hline(img, 21, 25, 28, B[0])
    hline(img, 26, 29, 28, B[1])
    pset(img, 30, 28, B[0])

    hline(img, 16, 20, 29, B[0])
    hline(img, 21, 25, 29, SH[0])
    hline(img, 26, 30, 29, B[0])

    return img


def draw_single_cleat(img, x0, K, W):
    # Draws a 20px-wide newly forged black iron boat cleat (x0 .. x0+19)
    # with upturned horn ends, 3/4 flat black saddle top, two flanged feet,
    # and a clear 6px open gap (dx=7..12, y=7..10) showing the board underneath.

    # Cast shadow on shipping board under arch & beside feet
    hline(img, x0 + 7, x0 + 12, 7, W[2])
    pset(img, x0 + 7, 8, W[2])
    pset(img, x0 + 7, 9, W[3])
    pset(img, x0 + 17, 10, W[2])
    pset(img, x0 + 17, 11, W[3])

    # Left flanged foot (dx=3..6, y=6..11)
    vline(img, x0 + 4, 6, 8, K[0])
    vline(img, x0 + 5, 6, 10, K[4])
    pset(img, x0 + 5, 6, K[2])
    vline(img, x0 + 6, 6, 8, K[0])
    pset(img, x0 + 3, 9, K[0])
    pset(img, x0 + 3, 10, K[0])
    pset(img, x0 + 4, 9, K[5])   # forged flange bolt highlight
    pset(img, x0 + 4, 10, K[3])
    pset(img, x0 + 6, 9, K[2])
    pset(img, x0 + 6, 10, K[1])
    pset(img, x0 + 7, 9, K[0])
    pset(img, x0 + 7, 10, K[0])
    hline(img, x0 + 3, x0 + 7, 11, K[0])
    # Re-open dx=7 at y=9..11 by keeping flange outer only (dx=3..6) so gap stays 6px wide!
    pset(img, x0 + 6, 9, K[0])
    pset(img, x0 + 6, 10, K[0])
    pset(img, x0 + 7, 9, W[3])
    pset(img, x0 + 7, 10, W[4])
    pset(img, x0 + 7, 11, W[5])

    # Right flanged foot (dx=13..16, y=6..11)
    vline(img, x0 + 13, 6, 10, K[0])
    vline(img, x0 + 14, 6, 10, K[3])
    pset(img, x0 + 14, 6, K[1])
    vline(img, x0 + 15, 6, 8, K[0])
    pset(img, x0 + 15, 9, K[4])  # forged flange bolt
    pset(img, x0 + 15, 10, K[2])
    pset(img, x0 + 16, 9, K[0])
    pset(img, x0 + 16, 10, K[0])
    hline(img, x0 + 13, x0 + 16, 11, K[0])

    # Long central black saddle top in 3/4 view (dx=4..15, y=2..6)
    hline(img, x0 + 4, x0 + 15, 2, K[0])
    # Saddle 3/4 top plane (y=3..4)
    hline(img, x0 + 4, x0 + 10, 3, K[5])
    hline(img, x0 + 11, x0 + 15, 3, K[4])
    hline(img, x0 + 4, x0 + 9, 4, K[3])
    hline(img, x0 + 10, x0 + 15, 4, K[2])
    # Saddle front face (y=5)
    hline(img, x0 + 4, x0 + 9, 5, K[2])
    hline(img, x0 + 10, x0 + 15, 5, K[1])
    # Clear underside arch outline above the gap between feet (dx=7..12, y=6)
    hline(img, x0 + 7, x0 + 12, 6, K[0])

    # Left upturned horn end (dx=0..4, sweeping up to y=0)
    pset(img, x0 + 0, 1, K[0])
    pset(img, x0 + 0, 2, K[0])

    pset(img, x0 + 1, 0, K[0])
    pset(img, x0 + 1, 1, K[6])   # crisp forged glint on upturned tip
    pset(img, x0 + 1, 2, K[3])
    pset(img, x0 + 1, 3, K[0])

    pset(img, x0 + 2, 0, K[0])
    pset(img, x0 + 2, 1, K[5])
    pset(img, x0 + 2, 2, K[4])
    pset(img, x0 + 2, 3, K[1])
    pset(img, x0 + 2, 4, K[0])

    pset(img, x0 + 3, 1, K[0])
    pset(img, x0 + 3, 2, K[5])
    pset(img, x0 + 3, 3, K[3])
    pset(img, x0 + 3, 4, K[1])
    pset(img, x0 + 3, 5, K[0])

    pset(img, x0 + 4, 2, K[0])
    pset(img, x0 + 4, 3, K[5])
    pset(img, x0 + 4, 4, K[3])
    pset(img, x0 + 4, 5, K[2])

    # Right upturned horn end (dx=15..19, sweeping up to y=0)
    pset(img, x0 + 15, 2, K[0])
    pset(img, x0 + 15, 3, K[4])
    pset(img, x0 + 15, 4, K[2])
    pset(img, x0 + 15, 5, K[1])

    pset(img, x0 + 16, 1, K[0])
    pset(img, x0 + 16, 2, K[4])
    pset(img, x0 + 16, 3, K[2])
    pset(img, x0 + 16, 4, K[1])
    pset(img, x0 + 16, 5, K[0])

    pset(img, x0 + 17, 0, K[0])
    pset(img, x0 + 17, 1, K[4])
    pset(img, x0 + 17, 2, K[3])
    pset(img, x0 + 17, 3, K[1])
    pset(img, x0 + 17, 4, K[0])

    pset(img, x0 + 18, 0, K[0])
    pset(img, x0 + 18, 1, K[5])  # newly forged metallic tip sheen
    pset(img, x0 + 18, 2, K[2])
    pset(img, x0 + 18, 3, K[0])

    pset(img, x0 + 19, 1, K[0])
    pset(img, x0 + 19, 2, K[0])


def draw_iron_boat_cleats():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    W = PAL["cedar"]     # warm shipping board wood (contrasts sharply with black iron)
    K = PAL["kuro"]      # newly forged black iron
    SH = PAL["pavement"]

    # Ground contact shadow under low shipping board
    hline(img, 3, 45, 15, SH[0])
    pset(img, 2, 15, SH[1])
    pset(img, 46, 15, SH[1])
    vline(img, 47, 9, 14, SH[1])

    # Low wooden shipping board in 3/4 top-down view (x=1..46, y=6..14)
    hline(img, 2, 45, 6, W[0])
    vline(img, 1, 7, 13, W[0])
    vline(img, 46, 7, 13, W[0])
    hline(img, 2, 45, 14, W[0])

    # Top plane of shipping board (y=7..11, 5px deep)
    hline(img, 2, 26, 7, W[6])
    hline(img, 27, 45, 7, W[5])
    for y in (8, 9, 10):
        for x in range(2, 46):
            c = W[5] if ((x + y * 3) % 11 < 5 and x < 34) else W[4]
            pset(img, x, y, c)
    # Front top chamfer catching top-left light
    hline(img, 2, 32, 11, W[6])
    hline(img, 33, 45, 11, W[5])

    # Front thickness face of low shipping board (y=12..13, 2px low profile)
    hline(img, 2, 30, 12, W[3])
    hline(img, 31, 45, 12, W[2])
    hline(img, 2, 24, 13, W[2])
    hline(img, 25, 45, 13, W[1])

    # Transverse shipping-board plank divisions & shipping nail heads
    # so the two cleats visibly sit crosswise across the deck slats
    for sx in (11, 23, 35):
        vline(img, sx, 7, 11, W[3])
        vline(img, sx + 1, 7, 11, W[6])
        pset(img, sx, 12, W[1])
        pset(img, sx, 13, W[0])
    for nx in (4, 15, 20, 27, 32, 42):
        pset(img, nx, 12, W[1])

    # Two newly forged black iron boat cleats sitting on the shipping board
    draw_single_cleat(img, 3, K, W)
    draw_single_cleat(img, 25, K, W)

    return img


def draw_bent_anvil_cart():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ST = PAL["steel"]     # broad steel anvil
    O = PAL["wood"]       # oak cart & spoked wheels
    K = PAL["kuro"]       # iron wheel tires, brackets & axle hub
    L = PAL["brick"]      # heavy oxblood leather strap
    B = PAL["yellow"]     # brass strap buckle
    SH = PAL["pavement"]
    INK = PAL["ink"]

    # ==========================================================
    # 1. OPAQUE GROUND CONTACT SHADOWS
    # ==========================================================
    # Under overhanging anvil nose / front of cart
    hline(img, 6, 11, 25, SH[1])
    hline(img, 11, 25, 29, SH[0])
    hline(img, 13, 22, 30, SH[0])
    pset(img, 12, 30, SH[1])
    pset(img, 23, 30, SH[1])
    # Under bowed mid-cart
    hline(img, 24, 33, 26, SH[1])
    # Under back handle resting on the ground (right-top handle)
    hline(img, 39, 46, 22, SH[0])
    pset(img, 38, 21, SH[1])
    pset(img, 47, 21, SH[1])
    # Under front handle resting on the ground (right-bottom handle)
    hline(img, 36, 46, 30, SH[0])
    pset(img, 35, 29, SH[1])
    pset(img, 47, 29, SH[1])

    # ==========================================================
    # 2. FAR (BACK) WHEEL PEEKING ABOVE/BEHIND OAK BED (x=12..22, y=2..9)
    # ==========================================================
    far_wheel_rows = [
        "   KKKKK   ",  # y=2
        " KK44433KK ",  # y=3
        "K43OOOOO21K",  # y=4
        "K3O5G4G3O1K",  # y=5
        "K3O4G4G2O1K",  # y=6
        "K2O44332O1K",  # y=7
    ]
    fw_map = {
        "K": K[0], "1": K[1], "2": K[2], "3": K[3], "4": K[4],
        "O": O[4], "5": O[5], "G": INK[0],
    }
    for dy, row in enumerate(far_wheel_rows):
        for dx, ch in enumerate(row):
            if ch != " ":
                c = fw_map[ch]
                if ch == "O" and dx >= 7:
                    c = O[3]
                pset(img, 12 + dx, 2 + dy, c)

    # ==========================================================
    # 3. LOW TWO-WHEEL OAK CART BED & TWIN HANDLES ON THE GROUND
    # ==========================================================
    # Back oak handle sloping down to rest on the ground (x=32..46)
    for x in range(32, 47):
        yt = 13 + ((x - 32) * 5) // 14  # 13 -> 18 (bottom 16 -> 21 on ground)
        pset(img, x, yt, O[0])
        pset(img, x, yt + 1, O[6] if x < 40 else O[5])
        pset(img, x, yt + 2, O[3] if x < 42 else O[4])
        pset(img, x, yt + 3, O[0])
    # Rounded grip end of back handle at x=46
    vline(img, 46, 18, 21, O[0])
    pset(img, 45, 19, O[5])
    pset(img, 45, 20, O[3])

    # Oak cross-brace between handles just behind anvil tail (x=36..38)
    for x in range(36, 39):
        yb = 15 + (x - 36)
        pset(img, x, yb, O[0])
        vline(img, x, yb + 1, yb + 5, O[4] if x == 37 else O[3])
        pset(img, x, yb + 6, O[0])

    # Low oak cart bed (x=9..35) with subtle downward sag/bend under the heavy anvil
    for x in range(9, 35):
        sag = 1 if 18 <= x <= 30 else (2 if 22 <= x <= 27 else 0)
        y_top = 13 + (1 if x >= 24 else 0) + (1 if x >= 31 else 0)
        y_side = 19 + sag + (1 if x >= 28 else 0)
        # Back outline & 3/4 oak deck planks
        pset(img, x, y_top, O[0])
        for y in range(y_top + 1, y_side):
            c = O[5] if ((x + y) % 5 != 0) else O[4]
            if x % 4 == 0:
                c = O[3]  # oak plank seam
            pset(img, x, y, c)
        # Bowed oak side beam (3px thick)
        pset(img, x, y_side, O[6] if x < 24 else O[5])
        pset(img, x, y_side + 1, O[3])
        pset(img, x, y_side + 2, O[2])
        pset(img, x, y_side + 3, O[0])

    # Front-left oak cart corner & iron reinforcement bracket (x=9..11, y=13..22)
    vline(img, 9, 14, 21, O[0])
    pset(img, 10, 14, O[6])
    vline(img, 10, 15, 18, O[5])
    pset(img, 10, 19, K[4])  # iron nose corner strap
    pset(img, 11, 19, K[3])
    pset(img, 10, 20, K[2])
    pset(img, 11, 20, K[1])
    pset(img, 10, 21, O[0])

    # Front oak handle sloping down to rest on the ground (x=32..46)
    for x in range(32, 47):
        yt = 21 + ((x - 32) * 5) // 14  # 21 -> 26 (bottom 24 -> 29 on ground)
        pset(img, x, yt, O[0])
        pset(img, x, yt + 1, O[6] if x < 41 else O[5])
        pset(img, x, yt + 2, O[3])
        pset(img, x, yt + 3, O[0])
    vline(img, 46, 26, 29, O[0])
    pset(img, 45, 27, O[5])
    pset(img, 45, 28, O[3])

    # ==========================================================
    # 4. BROAD STEEL ANVIL RIDING NOSE-FIRST ON THE OAK CART
    #    - Horn overhanging the axle (axle at x=17; horn juts to x=1!)
    #    - Tail extending between the resting handles (x=29..38)
    # ==========================================================
    # Cast shadow of anvil base onto oak deck
    hline(img, 15, 34, 21, O[1])
    hline(img, 29, 36, 18, O[1])

    # Spread forged anvil feet & arched base resting on oak deck (x=15..31, y=17..21)
    # Front-left foot (x=15..19)
    vline(img, 15, 18, 20, ST[0])
    hline(img, 16, 19, 18, ST[4])
    hline(img, 16, 19, 19, ST[2])
    hline(img, 15, 19, 20, ST[0])
    # Center base bridge & recessed arch (x=20..25)
    hline(img, 20, 25, 18, ST[1])
    hline(img, 20, 25, 19, ST[0])
    # Front-right foot (x=26..31, 1px lower following tilted cart)
    hline(img, 26, 30, 19, ST[3])
    hline(img, 26, 30, 20, ST[1])
    vline(img, 31, 18, 20, ST[0])
    hline(img, 26, 31, 21, ST[0])

    # Heavy concave anvil waist (x=16..31, y=14..18)
    for y in range(14, 19):
        tilt = 1 if y >= 16 else 0
        for x in range(16, 31):
            if x == 16:
                c = ST[0]
            elif x <= 18:
                c = ST[3] if y >= 16 else ST[2]
            elif x <= 24:
                c = ST[2] if y >= 16 else ST[1]
            elif x < 30:
                c = ST[1]
            else:
                c = ST[0]
            if y <= 18 or x >= 26:
                pset(img, x, y + (1 if x >= 25 and y < 18 else 0), c)

    # Broad flat top working face & tail/heel in 3/4 top-down view (x=15..38)
    for x in range(15, 39):
        # Slight rightward downward tilt matching the resting cart
        dy = 0 if x < 23 else (1 if x < 31 else 2)
        if x <= 28:
            y0, y1 = 7 + dy, 13 + dy   # 7px-deep broad 3/4 working face!
        else:
            y0, y1 = 8 + dy, 13 + dy   # broad squared tail/heel between handles!

        # Back outline
        pset(img, x, y0, ST[0])
        # Broad steel top plane
        for y in range(y0 + 1, y1):
            if y == y0 + 1 and x < 30:
                c = ST[6]  # bright top-left bevel highlight
            elif x == 15:
                c = ST[6]  # crisp step-to-face edge highlight
            elif y == y1 - 1:
                c = ST[6] if x < 26 else ST[5]  # front bevel highlight
            else:
                c = ST[5] if (x + y < 38) else ST[4]
                if (x * 3 + y * 5) % 13 == 0:
                    c = ST[6] if x < 25 else ST[3]
            pset(img, x, y, c)
        # Front overhanging face thickness of top plate / heel (2px thick)
        pset(img, x, y1, ST[3] if x < 27 else ST[2])
        pset(img, x, y1 + 1, ST[2] if x < 27 else ST[1])
        if x >= 29 or x == 15:
            pset(img, x, y1 + 2, ST[0])  # underside outline of overhanging tail heel

    # Left & right vertical outlines of working face & tail tip
    vline(img, 15, 7, 14, ST[0])
    vline(img, 16, 8, 13, ST[6])
    vline(img, 38, 10, 17, ST[0])

    # Classic blacksmith hardy hole (2x2 square) & pritchel hole (1x1) on tail top plane
    fill_rect(img, 29, 10, 30, 11, ST[0])
    pset(img, 30, 11, ST[1])
    pset(img, 31, 11, ST[6])  # hole rim glint
    pset(img, 36, 12, ST[0])  # pritchel hole near tail end

    # Cutting step / table between face and horn (x=13..14, y=8..14)
    hline(img, 13, 14, 8, ST[0])
    for y in range(9, 13):
        pset(img, 13, y, ST[5] if y <= 10 else ST[4])
        pset(img, 14, y, ST[4] if y <= 10 else ST[3])
    hline(img, 13, 14, 13, ST[2])
    hline(img, 13, 14, 14, ST[0])

    # Long conical steel horn overhanging far past the axle (x=1..12, axle is at x=17!)
    horn_spans = {
        12: (8, 15),
        11: (8, 14),
        10: (8, 14),
        9:  (8, 14),
        8:  (9, 14),
        7:  (9, 14),
        6:  (9, 13),
        5:  (9, 13),
        4:  (10, 13),
        3:  (10, 13),
        2:  (10, 12),
        1:  (11, 12),
    }
    for x, (yt, yb) in horn_spans.items():
        if x == 1:
            vline(img, x, yt, yb, ST[0])
            continue
        pset(img, x, yt, ST[0])
        pset(img, x, yb, ST[0])
        inner_h = yb - yt - 1
        for i in range(1, inner_h + 1):
            y = yt + i
            if i == 1:
                c = ST[6] if x <= 9 else ST[5]
            elif i == 2:
                c = ST[6] if x >= 6 else ST[4]
            elif i == 3:
                c = ST[4] if inner_h >= 4 else ST[2]
            elif i == 4:
                c = ST[2]
            else:
                c = ST[1]
            pset(img, x, y, c)

    # ==========================================================
    # 5. HEAVY STRAP BINDING ANVIL TAIL BETWEEN THE HANDLES (x=32..34)
    # ==========================================================
    # Anchors around back handle (y=13..14), crosses anvil tail top (y=10..15),
    # drops down front of tail with brass buckle (y=16..20), wraps front handle (y=21..24)
    pset(img, 32, 10, L[0])
    pset(img, 33, 10, L[2])
    pset(img, 34, 10, L[0])
    for y in range(11, 15):
        pset(img, 32, y, L[1])
        pset(img, 33, y, L[5] if y <= 13 else L[6])  # lit top plane of taut leather strap
        pset(img, 34, y, L[2])
        pset(img, 35, y, ST[3])  # subtle contact shadow on steel tail
    # Bend over anvil tail front edge & vertical cinch drop
    for y in range(15, 25):
        pset(img, 32, y, L[0])
        pset(img, 33, y, L[4] if y < 21 else L[5])
        pset(img, 34, y, L[1] if y != 22 else L[3])
    hline(img, 32, 34, 24, L[0])

    # Gleaming brass cinch buckle on front strap drop (y=18..19)
    pset(img, 32, 18, B[2])
    pset(img, 33, 18, B[5])
    pset(img, 34, 18, B[3])
    pset(img, 32, 19, B[1])
    pset(img, 33, 19, L[2])  # strap tongue inside buckle
    pset(img, 34, 19, B[4])

    # ==========================================================
    # 6. FOREGROUND NEAR (FRONT) SPOKED OAK WHEEL & AXLE HUB
    #    Centered at (17, 24) -> x=11..23, y=18..30
    # ==========================================================
    near_wheel = [
        "    KKKKK    ",  # y=18
        "  KK44433KK  ",  # y=19 (3/4 top iron tire tread)
        " K43UUUUU21K ",  # y=20
        " K3UUG5GDU1K ",  # y=21
        "K4U5GG5GG3D1K",  # y=22
        "K4U4534233D1K",  # y=23
        "K3U544H133D1K",  # y=24 (axle center at col 6 -> x=17!)
        "K3U4421022D1K",  # y=25
        "K2U4GG3GG2D1K",  # y=26
        " K2D4G3G2S1K ",  # y=27
        " K21DDDDSS1K ",  # y=28
        "  KK22111KK  ",  # y=29
        "    KKKKK    ",  # y=30
    ]
    nw_map = {
        "K": K[0], "0": K[0], "1": K[1], "2": K[2], "3": K[3], "4": K[4], "H": K[6],
        "U": O[5], "5": O[5], "D": O[3], "S": O[2],
        "G": INK[0],
    }
    # Map '4' inside wooden zone vs tire/hub properly:
    for dy, row in enumerate(near_wheel):
        for dx, ch in enumerate(row):
            if ch == " ":
                continue
            wx, wy = 11 + dx, 18 + dy
            if ch == "4" and 2 <= dx <= 10 and 2 <= dy <= 10 and not (5 <= dx <= 7 and 5 <= dy <= 7):
                c = O[4]
            elif ch == "3" and 2 <= dx <= 10 and 2 <= dy <= 10 and not (5 <= dx <= 7 and 5 <= dy <= 7):
                c = O[3]
            elif ch == "2" and 2 <= dx <= 10 and 2 <= dy <= 10 and not (5 <= dx <= 7 and 5 <= dy <= 7):
                c = O[2]
            else:
                c = nw_map[ch]
            pset(img, wx, wy, c)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-brass-lantern-shells", (32, 32), draw_brass_lantern_shells()),
        ("fa-iron-boat-cleats", (48, 16), draw_iron_boat_cleats()),
        ("fa-bent-anvil-cart", (48, 32), draw_bent_anvil_cart()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()