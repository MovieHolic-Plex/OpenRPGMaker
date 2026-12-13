import math
import os
import random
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for shades in C.values() for rgba in shades}


def put(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img, x0, x1, y, rgba):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, rgba)


def vline(img, x, y0, y1, rgba):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, rgba)


def rect(img, x0, y0, x1, y1, rgba):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, rgba)


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: palette violation {(r, g, b)} at ({x}, {y})")


def draw_pullout_reading_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = C["wood"]
    dw = C["darkwood"]
    grn = C["green"]
    crm = C["cream"]
    yel = C["yellow"]
    ink = C["ink"]

    # Ground contact shadows for bookcase piers and pulled-out trundle footboard
    hline(img, 4, 9, 23, ink[0])
    hline(img, 38, 44, 23, ink[0])
    put(img, 45, 22, ink[1])
    put(img, 45, 23, ink[0])
    hline(img, 9, 39, 30, ink[0])
    put(img, 8, 30, ink[1])
    put(img, 40, 28, ink[1])
    put(img, 40, 29, ink[0])
    put(img, 40, 30, ink[1])

    # --- Low Walnut Bookcase (x=3..44, y=1..22) ---
    # Top plane (y=1..5)
    hline(img, 4, 43, 1, wood[0])
    vline(img, 3, 2, 22, wood[0])
    vline(img, 44, 2, 22, dw[0])

    hline(img, 4, 28, 2, wood[4])
    hline(img, 29, 43, 2, wood[3])
    rect(img, 4, 3, 31, 4, wood[3])
    rect(img, 32, 3, 43, 4, wood[2])

    # Subtle walnut wood grain on top plane
    hline(img, 7, 15, 3, wood[4])
    hline(img, 19, 25, 4, wood[4])
    hline(img, 12, 20, 4, wood[2])
    hline(img, 27, 35, 3, wood[2])
    hline(img, 36, 41, 4, dw[4])
    put(img, 5, 2, wood[5])
    put(img, 6, 2, wood[5])

    # Front bullnose edge of bookcase top (y=5)
    hline(img, 4, 20, 5, wood[5])
    hline(img, 21, 35, 5, wood[4])
    hline(img, 36, 43, 5, wood[3])

    # Upper front molding & bookshelf cavity (y=6..12)
    hline(img, 4, 43, 6, wood[1])
    vline(img, 4, 7, 12, wood[3])
    vline(img, 5, 7, 11, wood[2])
    vline(img, 42, 7, 11, wood[1])
    vline(img, 43, 7, 12, wood[1])

    # Dark shelf recess
    rect(img, 6, 7, 41, 11, dw[0])
    hline(img, 6, 41, 7, dw[1])

    # Two vertical shelf dividers -> 3 book bays
    vline(img, 17, 7, 11, wood[3])
    vline(img, 18, 7, 11, wood[1])
    vline(img, 29, 7, 11, wood[3])
    vline(img, 30, 7, 11, wood[1])

    # Books in Bay 1 (x=6..16, y=7..11)
    # Red volume
    vline(img, 6, 8, 11, C["red"][2])
    vline(img, 7, 8, 11, C["red"][3])
    put(img, 6, 8, C["red"][4])
    put(img, 7, 9, yel[4])
    # Blue volume
    vline(img, 8, 8, 11, C["blue"][2])
    vline(img, 9, 8, 11, C["blue"][3])
    put(img, 8, 8, C["blue"][4])
    # Cream slim book
    vline(img, 10, 9, 11, crm[4])
    put(img, 10, 9, crm[5])
    # Teal book
    vline(img, 11, 8, 11, C["teal"][2])
    vline(img, 12, 8, 11, C["teal"][3])
    put(img, 11, 8, C["teal"][4])
    put(img, 12, 10, crm[4])
    # Leaning olive/moss book (x=13..15)
    put(img, 13, 8, C["moss"][4])
    put(img, 13, 9, C["moss"][3])
    put(img, 14, 9, C["moss"][3])
    put(img, 14, 10, C["moss"][2])
    put(img, 15, 10, C["moss"][3])
    put(img, 15, 11, C["moss"][2])

    # Books in Bay 2 (x=19..28, y=7..11)
    # Warm amber book
    vline(img, 19, 8, 11, C["orange"][2])
    vline(img, 20, 8, 11, C["orange"][3])
    put(img, 19, 8, C["orange"][4])
    # Tall navy tome
    vline(img, 21, 7, 11, C["navy"][2])
    vline(img, 22, 7, 11, C["navy"][3])
    put(img, 21, 7, C["navy"][4])
    put(img, 22, 9, yel[4])
    # Maple crimson spine
    vline(img, 23, 9, 11, C["maple"][3])
    put(img, 23, 9, C["maple"][4])
    # Cream parchment ledger
    vline(img, 24, 8, 11, crm[3])
    vline(img, 25, 8, 11, crm[4])
    put(img, 24, 8, crm[5])
    put(img, 25, 10, C["brick"][2])
    # Midori green book
    vline(img, 26, 8, 11, C["midori"][3])
    vline(img, 27, 8, 11, C["midori"][2])
    put(img, 26, 8, C["midori"][4])

    # Books in Bay 3 (x=31..41, y=7..11)
    # Oxblood tome
    vline(img, 31, 8, 11, C["brick"][3])
    vline(img, 32, 8, 11, C["brick"][4])
    put(img, 31, 8, C["brick"][5])
    # Deep teal book
    vline(img, 33, 9, 11, C["teal"][1])
    vline(img, 34, 9, 11, C["teal"][2])
    put(img, 33, 9, C["teal"][3])
    # Golden slim spine
    vline(img, 35, 8, 11, yel[3])
    put(img, 35, 8, yel[4])
    # Blue tome
    vline(img, 36, 8, 11, C["blue"][1])
    vline(img, 37, 8, 11, C["blue"][2])
    put(img, 36, 8, C["blue"][3])
    # Tan leather book
    vline(img, 38, 9, 11, C["cha"][3])
    vline(img, 39, 9, 11, C["cha"][4])
    put(img, 38, 9, C["cha"][5])

    # Main middle walnut shelf beam (y=12)
    hline(img, 4, 25, 12, wood[4])
    hline(img, 26, 38, 12, wood[3])
    hline(img, 39, 43, 12, wood[2])

    # Lower side piers flanking the pull-out trundle bay (y=13..22)
    # Left pier (x=3..9)
    rect(img, 4, 13, 8, 21, wood[2])
    vline(img, 4, 13, 21, wood[3])
    rect(img, 5, 15, 7, 19, wood[1])
    vline(img, 7, 16, 19, wood[2])
    hline(img, 5, 7, 19, wood[3])
    hline(img, 4, 8, 21, wood[3])
    hline(img, 3, 9, 22, dw[0])
    vline(img, 9, 13, 22, dw[0])

    # Right pier (x=38..44)
    rect(img, 39, 13, 43, 21, wood[1])
    rect(img, 40, 15, 42, 19, dw[2])
    hline(img, 40, 42, 19, wood[2])
    hline(img, 39, 43, 21, wood[2])
    hline(img, 38, 44, 22, dw[0])
    vline(img, 38, 13, 22, dw[0])

    # --- Pull-Out Green Reading Mattress (x=10..37, y=13..20) ---
    # Half-open wooden drawer side rails
    vline(img, 10, 13, 20, wood[3])
    put(img, 10, 13, dw[1])
    vline(img, 37, 13, 20, wood[1])
    put(img, 37, 13, dw[0])

    # Green mattress base & shading (x=11..36, y=13..20)
    rect(img, 11, 13, 36, 20, grn[3])
    # Overhang cast shadow directly beneath bookcase middle shelf
    hline(img, 11, 36, 13, grn[0])
    hline(img, 11, 29, 14, grn[2])
    hline(img, 30, 36, 14, grn[1])
    # Left & right bolster curves
    vline(img, 11, 14, 20, grn[2])
    vline(img, 12, 15, 19, grn[4])
    rect(img, 30, 15, 34, 19, grn[2])
    vline(img, 35, 15, 20, grn[1])
    vline(img, 36, 14, 20, grn[0])

    # Plump quilted highlights & tufted button dimples on mattress
    hline(img, 13, 16, 16, grn[4])
    hline(img, 13, 15, 17, grn[4])
    put(img, 14, 16, grn[5])
    hline(img, 18, 22, 17, grn[4])
    hline(img, 25, 28, 17, grn[4])

    # Three mattress button tufts
    for tx in (16, 23, 30):
        put(img, tx, 18, grn[1])
        put(img, tx - 1, 17, grn[4] if tx < 30 else grn[3])
        put(img, tx, 19, grn[2])

    # Crevice tuck shadow behind the raised footboard
    hline(img, 11, 28, 20, grn[1])
    hline(img, 29, 36, 20, grn[0])

    # Cream reading pillow tucked at the head of the mattress emerging from under shelf
    hline(img, 18, 29, 13, crm[1])
    put(img, 17, 14, crm[0])
    put(img, 17, 15, crm[0])
    put(img, 30, 14, crm[0])
    put(img, 30, 15, crm[0])
    hline(img, 18, 29, 16, crm[0])
    hline(img, 18, 25, 14, crm[5])
    hline(img, 26, 29, 14, crm[4])
    hline(img, 18, 24, 15, crm[4])
    hline(img, 25, 29, 15, crm[3])
    put(img, 19, 14, crm[6])
    put(img, 20, 14, crm[6])

    # --- Half-Open Drawer Front Forming a Raised Footboard (x=8..39, y=20..29) ---
    # Stepped raised footboard crest (center x=11..36 rises to y=20, side wings x=8..10 & 37..39 at y=21)
    hline(img, 11, 36, 20, wood[0])
    put(img, 10, 20, wood[0])
    put(img, 37, 20, dw[0])

    # Lit top thickness of the raised footboard
    hline(img, 8, 10, 21, wood[0])
    hline(img, 11, 26, 21, wood[5])
    hline(img, 27, 36, 21, wood[4])
    hline(img, 37, 39, 21, dw[0])

    # Side outlines & bottom outline of drawer front
    vline(img, 8, 22, 29, wood[0])
    vline(img, 39, 22, 29, dw[0])
    hline(img, 8, 39, 29, dw[0])

    # Upper stile & side stiles of walnut drawer front
    hline(img, 9, 10, 22, wood[4])
    hline(img, 11, 28, 22, wood[3])
    hline(img, 29, 36, 22, wood[2])
    hline(img, 37, 38, 22, wood[3])

    rect(img, 9, 23, 38, 28, wood[2])
    vline(img, 9, 23, 28, wood[3])
    vline(img, 10, 23, 27, wood[3])
    vline(img, 37, 23, 28, wood[1])
    vline(img, 38, 23, 28, wood[1])
    hline(img, 9, 24, 28, wood[2])
    hline(img, 25, 38, 28, wood[1])

    # Recessed drawer center panel (x=11..36, y=23..27)
    hline(img, 11, 36, 23, dw[2])
    vline(img, 11, 23, 27, dw[2])
    rect(img, 12, 24, 25, 26, wood[2])
    rect(img, 26, 24, 35, 26, wood[1])
    vline(img, 36, 24, 27, wood[3])
    hline(img, 12, 27, 27, wood[3])
    hline(img, 28, 36, 27, wood[2])

    # Two brass drawer handles on the footboard drawer front
    # Left brass pull (x=15..18, y=25..26)
    put(img, 15, 25, yel[5])
    put(img, 16, 25, yel[4])
    put(img, 17, 25, yel[3])
    put(img, 18, 25, yel[2])
    put(img, 15, 26, yel[2])
    put(img, 16, 26, dw[0])
    put(img, 17, 26, dw[0])
    put(img, 18, 26, yel[1])

    # Right brass pull (x=29..32, y=25..26)
    put(img, 29, 25, yel[4])
    put(img, 30, 25, yel[4])
    put(img, 31, 25, yel[3])
    put(img, 32, 25, yel[1])
    put(img, 29, 26, yel[1])
    put(img, 30, 26, dw[0])
    put(img, 31, 26, dw[0])
    put(img, 32, 26, yel[0])

    return img


def draw_bookbinder_cover_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ash = C["cream"]
    cov_l = C["floorwood"]  # Cognac tan stiff leather cover
    cov_c = C["brick"]      # Oxblood Morocco rounded-spine cover
    cov_r = C["wood"]       # Dark walnut calfskin leather cover
    yel = C["yellow"]
    dw = C["darkwood"]
    ink = C["ink"]

    # Ground contact shadow under shallow ashwood bin
    hline(img, 4, 28, 30, ink[0])
    put(img, 3, 30, ink[1])
    put(img, 29, 28, ink[1])
    put(img, 29, 29, ink[0])
    put(img, 29, 30, ink[1])

    # --- Shallow Ashwood Bin Back & Side Open Cavity (drawn behind covers) ---
    hline(img, 5, 26, 14, ash[0])
    hline(img, 5, 26, 15, ash[3])
    rect(img, 5, 16, 26, 20, dw[0])

    # Sloping 3/4 perspective side rims of the open ashwood bin
    # Left rim (x=3..5, y=15..20)
    for y, x0 in ((15, 4), (16, 4), (17, 3), (18, 3), (19, 3), (20, 3)):
        put(img, x0, y, ash[0])
        put(img, x0 + 1, y, ash[5])
        put(img, x0 + 2, y, ash[1])

    # Right rim (x=26..28, y=15..20)
    for y, x2 in ((15, 27), (16, 27), (17, 28), (18, 28), (19, 28), (20, 28)):
        put(img, x2, y, ash[0])
        put(img, x2 - 1, y, ash[3])
        put(img, x2 - 2, y, ash[1])

    # --- Cover 1 (Left): Stiff Cognac Leather Cover Fanning Out Left (\) ---
    # Sharp 90-degree square corner breaking top-left outline at (4, 5)
    left_top_y = {
        4: 5, 5: 5, 6: 5,
        7: 6, 8: 6, 9: 6,
        10: 7, 11: 7,
    }
    for x in range(4, 12):
        ty = left_top_y[x]
        # Second splayed back board & pale pastedown peeking behind inner slope (keeps corner 4..6 crisp)
        if x >= 8:
            put(img, x, ty - 1, cov_l[0])
            put(img, x, ty, ash[5])
            board_start = ty + 1
        else:
            board_start = ty

        for y in range(board_start, 21):
            # Outer fanning left edge (\): steps from x=4 at y=5..8 to x=7 at y=17..20
            x_min = 4 + (y - 5) // 4
            if x < x_min:
                continue
            if x == x_min or y == board_start:
                put(img, x, y, cov_l[0])
            elif y == board_start + 1:
                put(img, x, y, cov_l[5])
            elif x == x_min + 1:
                put(img, x, y, cov_l[4])
            else:
                put(img, x, y, cov_l[3] if (x + y) % 7 != 0 else cov_l[4])

    # Debossed bookbinder border & gold corner tooling on left stiff cover
    put(img, 6, 7, yel[4])
    put(img, 7, 7, cov_l[2])
    put(img, 8, 8, cov_l[2])
    put(img, 9, 8, cov_l[2])
    put(img, 10, 9, cov_l[2])
    vline(img, 6, 8, 12, cov_l[2])
    vline(img, 7, 13, 17, cov_l[2])

    # --- Cover 3 (Right): Stiff Dark Walnut Leather Cover Fanning Out Right (/) ---
    # Sharp 90-degree square corner breaking top-right outline at (27, 5)
    right_top_y = {
        27: 5, 26: 5, 25: 5,
        24: 6, 23: 6, 22: 6,
        21: 7, 20: 7,
    }
    for x in range(20, 28):
        ty = right_top_y[x]
        if x <= 23:
            put(img, x, ty - 1, cov_r[0])
            put(img, x, ty, ash[4])
            board_start = ty + 1
        else:
            board_start = ty

        for y in range(board_start, 21):
            # Outer fanning right edge (/): steps from x=27 at y=5..8 to x=24 at y=17..20
            x_max = 27 - (y - 5) // 4
            if x > x_max:
                continue
            if x == x_max or y == board_start:
                put(img, x, y, cov_r[0])
            elif y == board_start + 1:
                put(img, x, y, cov_r[5] if x < x_max - 1 else cov_r[4])
            elif x == x_max - 1:
                put(img, x, y, cov_r[1])
            else:
                put(img, x, y, cov_r[2] if x >= 24 else cov_r[3])

    # Debossed border & gold corner flourish on right stiff cover
    put(img, 25, 7, yel[3])
    put(img, 24, 7, cov_r[1])
    put(img, 23, 8, cov_r[1])
    put(img, 22, 8, cov_r[1])
    put(img, 21, 9, cov_r[1])
    vline(img, 25, 8, 12, cov_r[1])
    vline(img, 24, 13, 17, cov_r[1])

    # --- Cover 2 (Center): Oxblood Leather Cover with One Rounded Spine at Top (x=12..19, y=2..20) ---
    # Smooth rounded dome breaking the top-center outline
    hline(img, 14, 17, 2, cov_c[0])
    put(img, 13, 3, cov_c[0])
    put(img, 14, 3, cov_c[5])
    put(img, 15, 3, cov_c[5])
    put(img, 16, 3, cov_c[4])
    put(img, 17, 3, cov_c[3])
    put(img, 18, 3, cov_c[0])

    put(img, 12, 4, cov_c[0])
    put(img, 13, 4, cov_c[4])
    # Subtle hollow curved leather headcap shadow at (15..16, 4)
    put(img, 14, 4, cov_c[5])
    put(img, 15, 4, cov_c[2])
    put(img, 16, 4, cov_c[1])
    put(img, 17, 4, cov_c[3])
    put(img, 18, 4, cov_c[2])
    put(img, 19, 4, cov_c[0])

    # Cylindrical vertical shading along the rounded oxblood spine (y=5..20)
    col_shades = {
        12: cov_c[0],
        13: cov_c[3],
        14: cov_c[5],
        15: cov_c[4],
        16: cov_c[3],
        17: cov_c[2],
        18: cov_c[1],
        19: cov_c[0],
    }
    for y in range(5, 21):
        for x, rgba in col_shades.items():
            put(img, x, y, rgba)

    # Raised horizontal bookbinder spine bands (hubs) with gold tooling
    for yb in (6, 11, 15, 19):
        put(img, 13, yb, cov_c[4])
        put(img, 14, yb, yel[4])
        put(img, 15, yb, cov_c[6])
        put(img, 16, yb, cov_c[4])
        put(img, 17, yb, yel[2])
        put(img, 18, yb, cov_c[2])
        if yb + 1 <= 20:
            put(img, 13, yb + 1, cov_c[2])
            put(img, 14, yb + 1, cov_c[3])
            put(img, 15, yb + 1, cov_c[2])
            put(img, 16, yb + 1, cov_c[1])
            put(img, 17, yb + 1, cov_c[1])
            put(img, 18, yb + 1, cov_c[0])

    # Dark spine title panel between upper bands (y=8..9)
    rect(img, 14, 8, 17, 9, dw[1])
    put(img, 15, 8, yel[4])
    put(img, 16, 9, yel[3])

    # --- Shallow Ashwood Bin Front Rim & Front Face (x=3..28, y=20..29) ---
    hline(img, 5, 26, 20, ash[0])
    put(img, 3, 21, ash[0])
    hline(img, 4, 10, 21, ash[6])
    hline(img, 11, 19, 21, ash[5])
    hline(img, 20, 27, 21, ash[4])
    put(img, 28, 21, ash[0])

    # Shallow front wall outlines
    vline(img, 3, 22, 29, ash[0])
    vline(img, 28, 22, 29, ash[0])
    hline(img, 3, 28, 29, ash[0])

    # Blonde ashwood front plank shading & horizontal grain
    hline(img, 4, 19, 22, ash[4])
    hline(img, 20, 27, 22, ash[3])
    rect(img, 4, 23, 19, 27, ash[3])
    rect(img, 20, 23, 27, 27, ash[2])
    hline(img, 4, 17, 28, ash[2])
    hline(img, 18, 27, 28, ash[1])

    # Wood grain highlights & darker grain streaks
    hline(img, 6, 11, 24, ash[4])
    hline(img, 7, 10, 26, ash[4])
    hline(img, 20, 25, 25, ash[1])
    hline(img, 8, 12, 27, ash[2])

    # Box-joint dovetail corners at x=4 and x=27
    for jy in (23, 25, 27):
        put(img, 4, jy, ash[1])
        put(img, 5, jy, ash[2])
        put(img, 26, jy, ash[1])
        put(img, 27, jy, ash[1])
    for jy in (24, 26):
        put(img, 4, jy, ash[4])
        put(img, 27, jy, ash[3])

    # Small brass/wood workshop label holder centered on front face (x=13..18, y=24..26)
    rect(img, 13, 24, 18, 26, ash[0])
    hline(img, 13, 18, 24, yel[2])
    hline(img, 14, 17, 25, C["white"][5])
    put(img, 15, 25, ash[1])
    put(img, 16, 25, ash[2])

    return img


def draw_ink_drop_pouffe():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    nav = C["navy"]
    crm = C["cream"]
    ink = C["ink"]

    # Ground contact shadow beneath rounded pouffe base
    hline(img, 8, 24, 29, ink[0])
    put(img, 7, 29, ink[1])
    put(img, 25, 29, ink[1])
    hline(img, 9, 10, 28, ink[0])
    hline(img, 21, 23, 28, ink[0])
    put(img, 24, 28, ink[1])

    # Exact row-by-row [x_left, x_right] silhouette:
    # Wide plump rounded seat base narrowing smoothly into a right-bent point at the back
    spans = {
        2: (22, 23),
        3: (18, 22),
        4: (15, 21),
        5: (13, 20),
        6: (11, 19),
        7: (10, 19),
        8: (9, 19),
        9: (8, 20),
        10: (7, 21),
        11: (6, 23),
        12: (5, 25),
        13: (4, 26),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (6, 25),
        27: (8, 23),
        28: (11, 20),
    }

    inside = set()
    for y, (x0, x1) in spans.items():
        for x in range(x0, x1 + 1):
            inside.add((x, y))

    # Broad 3px cream seam centerline following the rounded 3/4 front of the seat
    seam_mid = {}
    for x in range(3, 29):
        t = (x - 15.5) / 13.2
        val = max(0.0, 1.0 - t * t)
        seam_mid[x] = int(round(16.6 + 5.4 * math.sqrt(val)))

    for (x, y) in sorted(inside, key=lambda p: (p[1], p[0])):
        is_edge = any(
            (x + dx, y + dy) not in inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        ym = seam_mid.get(x, 99)
        in_seam = (ym - 1 <= y <= ym + 1) and (y >= 16)

        if in_seam:
            if is_edge:
                put(img, x, y, crm[0])
            elif y == ym - 1:
                # Upper lit piping edge of broad cream seam with fine stitch rhythm
                if x <= 13:
                    put(img, x, y, crm[6] if x % 3 != 0 else crm[5])
                elif x <= 20:
                    put(img, x, y, crm[5] if x % 3 != 0 else crm[4])
                else:
                    put(img, x, y, crm[3] if x % 3 != 0 else crm[2])
            elif y == ym:
                # Broad middle body of cream seam
                if x <= 13:
                    put(img, x, y, crm[5])
                elif x <= 21:
                    put(img, x, y, crm[4])
                else:
                    put(img, x, y, crm[3])
            else:
                # Lower shaded welt of broad cream seam
                if x <= 13:
                    put(img, x, y, crm[3])
                elif x <= 20:
                    put(img, x, y, crm[2])
                else:
                    put(img, x, y, crm[1])
            continue

        # Indigo fabric outline
        if is_edge:
            put(img, x, y, nav[0])
            continue

        # Lower front belly beneath the broad cream seam
        if y > ym + 1:
            if y == ym + 2:
                put(img, x, y, nav[1] if x < 23 else nav[0])
            elif y >= 27 or x >= 21:
                put(img, x, y, nav[1])
            elif 8 <= x <= 14 and y <= 25:
                put(img, x, y, nav[3] if (9 <= x <= 12 and y == 24) else nav[2])
            else:
                put(img, x, y, nav[2] if x <= 18 else nav[1])
            continue

        # Upper plump seat plane & narrowing bent tail at back
        x0, x1 = spans[y]
        rel_x = (x - x0) / max(1.0, float(x1 - x0))

        if y <= 10:
            # Conical/teardrop shading along narrowing bent tail
            if rel_x <= 0.32:
                put(img, x, y, nav[5] if (4 <= y <= 8 and x == x0 + 1) else nav[4])
            elif rel_x <= 0.65:
                put(img, x, y, nav[3])
            elif rel_x <= 0.85:
                put(img, x, y, nav[2])
            else:
                put(img, x, y, nav[1])
        else:
            # Broad 3/4 seat cushion top plane
            dist_hi = math.hypot((x - 9.5) / 1.2, (y - 14.5) / 1.0)
            if dist_hi <= 2.4:
                put(img, x, y, nav[5])
            elif dist_hi <= 5.2 and x <= 16:
                put(img, x, y, nav[4])
            elif x >= 25 or (x >= 23 and y >= 15):
                put(img, x, y, nav[1])
            elif x >= 21:
                put(img, x, y, nav[2])
            elif y == ym - 2 and x >= 19:
                put(img, x, y, nav[2])
            else:
                put(img, x, y, nav[3])

    # Soft cushioned seat dimple & seam gather creases on top plane
    hline(img, 14, 17, 15, nav[2])
    hline(img, 15, 18, 16, nav[2])
    put(img, 13, 14, nav[2])
    hline(img, 15, 17, 17, nav[4])

    # Subtle radial upholstery pleats meeting the broad cream seam
    put(img, 9, 19, nav[2])
    put(img, 15, 20, nav[2])
    put(img, 20, 19, nav[1])

    # Crisp highlight along the bent back point ridge
    put(img, 19, 3, nav[4])
    put(img, 20, 3, nav[3])
    put(img, 21, 3, nav[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-pullout-reading-bed", (48, 32), draw_pullout_reading_bed()),
        ("fa-library-bookbinder-cover-bin", (32, 32), draw_bookbinder_cover_bin()),
        ("fa-library-ink-drop-pouffe", (32, 32), draw_ink_drop_pouffe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()