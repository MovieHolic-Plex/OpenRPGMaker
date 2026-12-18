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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError(f"Pixel ({x}, {y}) out of bounds for {w}x{h}")
    img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_satchel_desk():
    """32x32 open leather satchel writing desk on four oak legs with one hanging side buckle strap."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ltr = RAMPS["floorwood"]  # 0..5 warm cognac saddle leather
    oak = RAMPS["wood"]       # 0..6 sturdy oak legs and frame
    gld = RAMPS["yellow"]     # 0..5 brass/gold hardware
    crm = RAMPS["cream"]      # 0..6 parchment writing sheet
    wht = RAMPS["white"]      # 0..6 feather quill
    gls = RAMPS["glass"]      # 0..6 inkwell
    shd = RAMPS["ink"]        # 0..2 contact shadow

    # 1. Soft opaque contact shadows under the four legs and desk footprint
    hline(img, 8, 12, 27, shd[1])
    hline(img, 9, 11, 27, shd[0])
    hline(img, 18, 22, 27, shd[1])
    hline(img, 19, 21, 27, shd[0])

    hline(img, 3, 27, 29, shd[1])
    hline(img, 5, 25, 29, shd[0])
    hline(img, 5, 25, 30, shd[1])
    hline(img, 8, 22, 30, shd[0])

    # 2. Four oak legs + side stretchers + support apron
    # Back-left oak leg (x=9..11, y=22..26)
    for y in range(22, 27):
        put(img, 9, y, oak[0])
        put(img, 10, y, oak[2] if y == 22 else oak[3])
        put(img, 11, y, oak[0])
    hline(img, 9, 11, 26, oak[0])

    # Back-right oak leg (x=19..21, y=22..26)
    for y in range(22, 27):
        put(img, 19, y, oak[0])
        put(img, 20, y, oak[1] if y == 22 else oak[2])
        put(img, 21, y, oak[0])
    hline(img, 19, 21, 26, oak[0])

    # Side oak stretchers connecting front and back legs in 3/4 depth
    hline(img, 7, 9, 24, oak[4])
    hline(img, 7, 9, 25, oak[0])
    hline(img, 21, 23, 24, oak[2])
    hline(img, 21, 23, 25, oak[0])

    # Oak under-desk apron rail (x=4..26, y=21..22)
    hline(img, 4, 26, 21, oak[0])
    hline(img, 4, 26, 22, oak[0])
    hline(img, 8, 14, 22, oak[4])
    hline(img, 15, 19, 22, oak[3])
    hline(img, 20, 22, 22, oak[2])
    hline(img, 8, 22, 23, oak[0])

    # Front-left oak leg (x=4..7, y=21..29)
    for y in range(21, 30):
        put(img, 4, y, oak[0])
        put(img, 5, y, oak[5] if y < 27 else oak[4])
        put(img, 6, y, oak[3] if y < 27 else oak[2])
        put(img, 7, y, oak[0])
    put(img, 5, 21, oak[3])
    put(img, 6, 21, oak[2])
    hline(img, 5, 6, 27, oak[5])  # turned ankle ring highlight
    hline(img, 4, 7, 29, oak[0])

    # Front-right oak leg (x=23..26, y=21..29)
    for y in range(21, 30):
        put(img, 23, y, oak[0])
        put(img, 24, y, oak[4] if y < 27 else oak[3])
        put(img, 25, y, oak[2] if y < 27 else oak[1])
        put(img, 26, y, oak[0])
    put(img, 24, 21, oak[2])
    put(img, 25, 21, oak[1])
    hline(img, 24, 25, 27, oak[3])
    hline(img, 23, 26, 29, oak[0])

    # 3. Satchel leather carry handle at back spine (x=12..18, y=1..3)
    hline(img, 13, 17, 1, ltr[0])
    put(img, 12, 2, ltr[0])
    put(img, 13, 2, ltr[5])
    put(img, 14, 2, ltr[4])
    put(img, 15, 2, ltr[4])
    put(img, 16, 2, ltr[3])
    put(img, 17, 2, ltr[2])
    put(img, 18, 2, ltr[0])
    put(img, 12, 3, gld[3])
    put(img, 18, 3, gld[2])

    # 4. Satchel bag front body (y=15..20, x=3..26) - clean paneled leather pouch, NO front buckles
    for y in range(15, 20):
        put(img, 3, y, ltr[0])
        put(img, 26, y, ltr[0])
    hline(img, 4, 25, 20, ltr[0])

    # Left gusset pocket roll (x=4..5), front main panel (x=7..22), right gusset (x=24..25)
    for y in range(15, 20):
        # Left puffed side gusset
        put(img, 4, y, ltr[3] if y > 15 else ltr[2])
        put(img, 5, y, ltr[4] if 16 <= y <= 18 else ltr[2])
        # Left vertical seam
        put(img, 6, y, ltr[1] if y < 19 else ltr[0])
        # Broad front leather pouch shaded top-left to bottom-right
        for x in range(7, 23):
            if y == 15:
                col = ltr[1]  # cast shadow directly beneath overhanging writing flap
            elif y == 16:
                col = ltr[4] if x < 13 else (ltr[3] if x < 20 else ltr[2])
            elif y in (17, 18):
                col = ltr[3] if x < 16 else ltr[2]
            else:
                col = ltr[2] if x < 14 else ltr[1]
            put(img, x, y, col)
        # Right vertical seam & shaded right gusset
        put(img, 23, y, ltr[0])
        put(img, 24, y, ltr[2] if y in (16, 17) else ltr[1])
        put(img, 25, y, ltr[1])

    # Subtle single horizontal leather welt seam across lower pouch
    for x in range(8, 22, 2):
        put(img, x, 18, ltr[2] if x < 16 else ltr[1])

    # 5. Open satchel flap lifted flat as the broad top writing surface (y=3..14, x=2..27)
    hline(img, 4, 25, 3, ltr[0])
    put(img, 3, 4, ltr[0])
    hline(img, 4, 17, 4, ltr[5])
    hline(img, 18, 25, 4, ltr[4])
    put(img, 26, 4, ltr[0])

    for y in range(5, 13):
        put(img, 2, y, ltr[0])
        put(img, 27, y, ltr[0])
        for x in range(3, 27):
            if x == 3:
                col = ltr[5] if y < 10 else ltr[4]
            elif x == 26:
                col = ltr[2]
            elif x + y < 22:
                col = ltr[4]
            elif x + y < 32:
                col = ltr[3]
            else:
                col = ltr[2]
            put(img, x, y, col)

    # Rolled satchel spine fold crease near back of writing surface (y=5)
    hline(img, 5, 24, 5, ltr[2])

    # Saddle-stitching dashes around perimeter of the leather flap desktop
    for x in range(6, 24, 3):
        put(img, x, 4, ltr[5] if x < 18 else ltr[4])
        put(img, x, 12, ltr[5] if x < 16 else ltr[4])
    for y in range(6, 12, 2):
        put(img, 4, y, ltr[5])
        put(img, 25, y, ltr[4])

    # Front thickness bevel and underside lip of the leather writing surface (y=13..14)
    put(img, 3, 13, ltr[0])
    hline(img, 4, 15, 13, ltr[5])
    hline(img, 16, 23, 13, ltr[4])
    hline(img, 24, 25, 13, ltr[3])
    put(img, 26, 13, ltr[0])

    hline(img, 3, 26, 14, ltr[0])
    hline(img, 5, 18, 14, ltr[1])

    # 6. Writing desk accessories on top plane: parchment page & inkwell with feather quill
    # Parchment sheet (x=6..15, y=6..11)
    fill_rect(img, 6, 6, 15, 11, crm[5])
    hline(img, 6, 14, 6, crm[6])
    vline(img, 6, 6, 10, crm[6])
    hline(img, 6, 15, 11, crm[2])
    vline(img, 15, 7, 11, crm[2])
    # Tiny handwritten script lines on parchment
    hline(img, 8, 13, 7, crm[1])
    hline(img, 8, 12, 9, crm[1])
    hline(img, 8, 11, 10, crm[2])

    # Small glass/brass inkpot & angled white quill on right side of desk (x=19..23, y=5..9)
    put(img, 19, 8, gls[0])
    put(img, 20, 8, gld[3])
    put(img, 19, 9, gls[2])
    put(img, 20, 9, gls[0])
    put(img, 20, 7, wht[2])
    put(img, 21, 6, wht[5])
    put(img, 22, 6, wht[6])
    put(img, 22, 5, wht[6])
    put(img, 23, 5, wht[4])

    # 7. Single buckle strap hanging down at the right side (x=26..30, y=11..23)
    # Upper leather strap emerging from right edge of lifted flap
    for y in range(11, 15):
        put(img, 27, y, ltr[0])
        put(img, 28, y, ltr[4] if y < 13 else ltr[3])
        put(img, 29, y, ltr[0])

    # Single gold buckle on the right side (x=26..30, y=15..18)
    hline(img, 27, 29, 15, gld[0])
    put(img, 26, 16, gld[0])
    put(img, 27, 16, gld[5])
    put(img, 28, 16, ltr[1])  # dark strap passing inside buckle frame
    put(img, 29, 16, gld[3])
    put(img, 30, 16, gld[0])

    put(img, 26, 17, gld[0])
    put(img, 27, 17, gld[4])
    put(img, 28, 17, gld[5])  # gold buckle crossbar & prong
    put(img, 29, 17, gld[3])
    put(img, 30, 17, gld[0])

    put(img, 27, 18, gld[0])
    put(img, 28, 18, gld[2])
    put(img, 29, 18, gld[0])

    # Dangling punched leather strap tail below buckle (y=19..23)
    for y in range(19, 23):
        put(img, 27, y, ltr[0])
        put(img, 28, y, ltr[3] if y < 21 else ltr[2])
        put(img, 29, y, ltr[0])
    put(img, 28, 20, ltr[0])  # strap buckle hole
    put(img, 28, 23, ltr[0])  # tapered strap tip

    return img


def draw_hinged_atlas():
    """32x16 large open star atlas book in 3/4 view with dark blue leather cover, cream page blocks, brass spine hinge, star map dots/lines, and gold crescent."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    nvy = RAMPS["navy"]    # 0..5 dark blue leather cover
    blu = RAMPS["blue"]    # 0..5 indigo/blue star-chart lines & stars
    crm = RAMPS["cream"]   # 0..6 open pages & stacked page blocks
    gld = RAMPS["yellow"]  # 0..5 brass spine hinge & gold crescent/stars
    shd = RAMPS["ink"]     # 0..2 contact shadow

    # 1. Soft opaque contact shadow along floor beneath the open tome
    put(img, 1, 14, shd[1])
    put(img, 30, 14, shd[1])
    hline(img, 2, 29, 15, shd[1])
    hline(img, 5, 26, 15, shd[0])

    # 2. Top dark-blue leather cover outline & short brass spine hinge top (y=0..1)
    hline(img, 4, 14, 0, nvy[0])
    hline(img, 15, 16, 0, gld[0])
    hline(img, 17, 27, 0, nvy[0])

    put(img, 3, 1, nvy[0])
    put(img, 4, 1, nvy[4])
    hline(img, 5, 13, 1, crm[6])   # curved top edge of left page
    put(img, 14, 1, crm[4])
    put(img, 15, 1, gld[4])        # upper brass hinge clasp
    put(img, 16, 1, gld[2])
    put(img, 17, 1, crm[3])
    hline(img, 18, 26, 1, crm[5])  # curved top edge of right page
    put(img, 27, 1, nvy[3])
    put(img, 28, 1, nvy[0])

    # 3. Open pages top surface + perspective dark-blue leather cover wings (y=2..7)
    for y in range(2, 8):
        if y <= 3:
            put(img, 2, y, nvy[0])
            put(img, 3, y, nvy[4])
            put(img, 4, y, crm[3])  # fanned left page-block side step
            put(img, 27, y, crm[2])
            put(img, 28, y, nvy[2])
            put(img, 29, y, nvy[0])
        else:
            put(img, 1, y, nvy[0])
            put(img, 2, y, nvy[4] if y < 6 else nvy[3])
            put(img, 3, y, nvy[3] if y < 6 else crm[3])
            put(img, 4, y, crm[4] if y < 6 else crm[5])
            put(img, 27, y, crm[3] if y < 6 else crm[4])
            put(img, 28, y, nvy[2] if y < 6 else crm[2])
            put(img, 29, y, nvy[1])
            put(img, 30, y, nvy[0])

        # Left page cream parchment surface (x=5..14)
        for x in range(5, 15):
            if x == 14:
                col = crm[3]  # subtle shading curving into center spine
            elif x < 9 and y < 5:
                col = crm[6]
            else:
                col = crm[5]
            put(img, x, y, col)

        # Center spine gutter crease (x=15..16)
        put(img, 15, y, crm[2] if y < 6 else crm[1])
        put(img, 16, y, crm[1] if y < 6 else crm[2])

        # Right page cream parchment surface (x=17..26)
        for x in range(17, 27):
            if x == 17:
                col = crm[3]
            elif x < 23 and y < 5:
                col = crm[5]
            else:
                col = crm[4]
            put(img, x, y, col)

    # Top spine brass hinge pin detail
    put(img, 15, 2, gld[3])
    put(img, 16, 2, gld[1])

    # Subtle antique celestial chart ring/border marks on the parchment pages
    for x in (7, 11):
        put(img, x, 7, crm[3])
    for x in (19, 23):
        put(img, x, 7, crm[3])

    # 4. Star map: gold crescent + constellation lines & star dots across both pages
    # Single gold crescent moon on upper-left of left page
    put(img, 6, 2, gld[4])
    put(img, 5, 3, gld[5])
    put(img, 5, 4, gld[4])
    put(img, 6, 5, gld[3])

    # Left page constellation lines (blue[4] / blue[3])
    put(img, 10, 3, blu[4])
    put(img, 11, 2, blu[4])
    put(img, 12, 3, blu[3])
    put(img, 13, 4, blu[4])
    put(img, 9, 4, blu[4])
    put(img, 10, 5, blu[3])
    put(img, 11, 6, blu[4])
    put(img, 12, 5, blu[4])

    # Left page star dots
    put(img, 9, 3, blu[1])
    put(img, 12, 2, gld[3])
    put(img, 13, 5, blu[1])
    put(img, 10, 6, blu[1])
    put(img, 8, 6, blu[3])

    # Right page constellation lines
    put(img, 19, 3, blu[4])
    put(img, 20, 2, blu[4])
    put(img, 21, 3, blu[3])
    put(img, 23, 4, blu[4])
    put(img, 24, 3, blu[4])
    put(img, 23, 5, blu[3])
    put(img, 23, 6, blu[4])
    put(img, 22, 6, blu[4])
    put(img, 21, 6, blu[3])
    put(img, 21, 5, blu[4])

    # Right page star dots
    put(img, 18, 3, blu[1])
    put(img, 21, 2, blu[1])
    put(img, 22, 4, gld[3])
    put(img, 25, 3, blu[1])
    put(img, 24, 6, blu[1])
    put(img, 20, 6, gld[3])
    put(img, 18, 5, blu[3])
    put(img, 25, 5, blu[3])

    # 5. Front 3/4 face: thick stacked cream page blocks + short brass hinge + dark blue leather cover
    # Row y=8: bright front edge of top open pages with gull-wing dip at spine
    put(img, 1, 8, nvy[0])
    put(img, 2, 8, nvy[3])
    hline(img, 3, 13, 8, crm[6])
    put(img, 14, 8, crm[4])
    put(img, 15, 8, crm[1])
    put(img, 16, 8, crm[1])
    put(img, 17, 8, crm[3])
    hline(img, 18, 28, 8, crm[5])
    put(img, 29, 8, nvy[1])
    put(img, 30, 8, nvy[0])

    # Rows y=9..11: multi-layered cream page block striations showing folio thickness
    for y, (l_a, l_b, r_a, r_b) in enumerate(
        [
            (crm[3], crm[2], crm[2], crm[1]),
            (crm[5], crm[4], crm[4], crm[3]),
            (crm[3], crm[2], crm[2], crm[1]),
        ],
        start=9,
    ):
        put(img, 1, y, nvy[0])
        put(img, 2, y, nvy[3] if y == 9 else nvy[2])
        for x in range(3, 15):
            put(img, x, y, l_b if (x == 14 or (x + y) % 4 == 0) else l_a)
        put(img, 15, y, crm[0])
        put(img, 16, y, crm[0])
        for x in range(17, 29):
            put(img, x, y, r_b if (x == 17 or (x + y) % 4 == 0) else r_a)
        put(img, 29, y, nvy[1])
        put(img, 30, y, nvy[0])

    # Brass hinge clasp starting at lower spine notch (y=11)
    put(img, 15, 11, gld[4])
    put(img, 16, 11, gld[2])

    # Row y=12: bottom shadow crease of page blocks resting on dark blue leather boards + brass hinge
    put(img, 1, 12, nvy[0])
    put(img, 2, 12, nvy[3])
    hline(img, 3, 12, 12, crm[1])
    put(img, 13, 12, crm[0])
    put(img, 14, 12, gld[0])
    put(img, 15, 12, gld[5])
    put(img, 16, 12, gld[3])
    put(img, 17, 12, gld[0])
    put(img, 18, 12, crm[0])
    hline(img, 19, 28, 12, crm[0])
    put(img, 29, 12, nvy[1])
    put(img, 30, 12, nvy[0])

    # Row y=13: thick dark blue leather cover front edge + short brass center hinge
    put(img, 1, 13, nvy[0])
    hline(img, 2, 9, 13, nvy[3])
    hline(img, 10, 13, 13, nvy[2])
    put(img, 14, 13, gld[0])
    put(img, 15, 13, gld[3])
    put(img, 16, 13, gld[2])
    put(img, 17, 13, gld[0])
    hline(img, 18, 24, 13, nvy[2])
    hline(img, 25, 29, 13, nvy[1])
    put(img, 30, 13, nvy[0])

    # Row y=14: dark outline of navy leather cover and brass hinge
    hline(img, 2, 13, 14, nvy[0])
    hline(img, 14, 17, 14, gld[0])
    hline(img, 18, 29, 14, nvy[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-satchel-desk", (32, 32), draw_satchel_desk()),
        ("fa-library-hinged-atlas", (32, 16), draw_hinged_atlas()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()