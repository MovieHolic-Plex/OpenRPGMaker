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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_image(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: size must be {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_rolled_hide_bolsters():
    """32x16: Two stuffed brown leather bolsters lying crosswise with blunt circular ends,
    broad seams, and a tied tab on each end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w = PAL["wood"]
    cha = PAL["cha"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    strw = PAL["straw"]
    asp = PAL["asphalt"]

    # Contact shadows under both bolsters and end tabs (opaque dark shades only)
    hline(img, 5, 25, 15, asp[0])
    hline(img, 3, 27, 14, asp[0])
    hline(img, 26, 29, 13, asp[1])
    hline(img, 1, 3, 12, asp[1])
    hline(img, 26, 30, 8, asp[1])
    hline(img, 25, 29, 7, asp[0])

    # --- BACK BOLSTER (crosswise cylinder at x=5..27, y=1..8, dark warm hide `wood` ramp) ---
    # Top and bottom outlines
    hline(img, 7, 25, 1, w[0])
    put(img, 6, 2, w[0])
    put(img, 26, 2, w[0])
    hline(img, 7, 25, 7, w[0])
    put(img, 26, 7, w[0])

    # Top plane (y=2..3) & front cylindrical face (y=4..6)
    for x in range(7, 24):
        put(img, x, 2, w[6] if 9 <= x <= 14 else (w[5] if x < 20 else w[4]))
        put(img, x, 3, w[5] if x < 18 else w[4])
        # Broad lengthwise hide seam at y=4
        put(img, x, 4, w[1])
        put(img, x, 5, w[4] if x < 18 else w[3])
        put(img, x, 6, w[2])

    # Lengthwise seam stitches & vertical cross-welt seam on back bolster
    for sx in (9, 12, 18, 21):
        put(img, sx, 4, ced[5])
        put(img, sx, 3, w[6])
    # Broad vertical middle seam at x=15..16
    for y in range(2, 7):
        put(img, 15, y, w[1])
        put(img, 16, y, w[5] if y <= 3 else w[4])
    put(img, 15, 3, ced[5])

    # Back bolster LEFT blunt rounded end (x=5..7, y=2..6) + tied tab (x=1..4)
    vline(img, 5, 3, 5, w[0])
    put(img, 6, 3, w[5])
    put(img, 6, 4, w[3])
    put(img, 6, 5, w[2])
    put(img, 6, 6, w[0])
    # Piped circular end seam at x=7
    put(img, 7, 2, w[5])
    put(img, 7, 3, w[2])
    put(img, 7, 4, w[1])
    put(img, 7, 5, w[2])
    # Left cord cinch & leather tab (x=1..4, y=2..5)
    put(img, 4, 2, strw[0])
    put(img, 4, 3, strw[4])
    put(img, 4, 4, strw[2])
    put(img, 4, 5, strw[0])
    hline(img, 2, 3, 2, w[0])
    put(img, 1, 3, w[0])
    put(img, 1, 4, w[0])
    put(img, 2, 3, w[5])
    put(img, 3, 3, w[4])
    put(img, 2, 4, w[3])
    put(img, 3, 4, w[2])
    hline(img, 2, 3, 5, w[0])

    # Back bolster RIGHT blunt circular end face (x=24..27, y=2..6) + tied tab (x=28..30)
    # Piped circular rim at x=24, flat-round blunt disc at x=25..26
    put(img, 24, 2, w[5])
    put(img, 24, 3, w[4])
    put(img, 24, 4, w[3])
    put(img, 24, 5, w[2])
    put(img, 24, 6, w[1])
    for y in range(2, 7):
        put(img, 25, y, w[3] if y <= 3 else w[2])
        put(img, 26, y, w[2] if y != 4 else w[1])
    put(img, 25, 4, w[1])  # radial gather toward tied center
    vline(img, 27, 2, 6, w[0])
    # Right cord cinch & leather tab (x=27..30, y=2..6)
    put(img, 27, 3, strw[0])
    put(img, 27, 4, strw[4])
    put(img, 27, 5, strw[2])
    put(img, 28, 3, strw[0])
    put(img, 28, 4, strw[3])
    put(img, 28, 5, strw[1])
    put(img, 28, 6, strw[0])
    put(img, 29, 2, w[0])
    put(img, 30, 3, w[0])
    put(img, 29, 3, w[4])
    put(img, 29, 4, w[3])
    put(img, 30, 4, w[0])
    put(img, 29, 5, w[2])
    put(img, 30, 5, w[0])
    put(img, 29, 6, w[0])

    # --- FRONT BOLSTER (crosswise cylinder at x=4..26, y=6..14, saddle leather `cha` ramp) ---
    hline(img, 6, 24, 6, cha[0])
    hline(img, 6, 24, 14, cha[0])
    put(img, 5, 7, cha[0])
    put(img, 5, 13, cha[0])
    put(img, 25, 7, cha[0])
    put(img, 25, 13, cha[0])

    # Main stuffed cylindrical body (x=7..21, y=7..13)
    for x in range(7, 22):
        # Top plane (y=7..8, ~30% of bolster height, lit from top-left)
        put(img, x, 7, cha[7] if 9 <= x <= 12 else (cha[6] if x < 17 else cha[5]))
        put(img, x, 8, cha[6] if x < 16 else cha[5])
        # Broad welted lengthwise hide seam across y=9..10
        put(img, x, 9, cha[6] if x < 15 else cha[5])
        put(img, x, 10, cha[1])
        # Front & lower rounded leather belly (y=11..13)
        put(img, x, 11, cha[4] if x < 17 else cha[3])
        put(img, x, 12, cha[3] if x < 15 else cha[2])
        put(img, x, 13, cha[2] if 9 <= x <= 14 else cha[1])

    # Heavy rawhide cross-stitches along the broad lengthwise seam
    for sx in (8, 11, 16, 19):
        put(img, sx, 9, crm[4])
        put(img, sx, 10, crm[2])

    # Broad circumferential saddle seam band at x=13..14
    for y in range(7, 14):
        put(img, 13, y, cha[6] if y <= 9 else cha[4])
        put(img, 14, y, cha[1])
    put(img, 14, 8, crm[4])
    put(img, 14, 11, crm[3])

    # Front bolster LEFT blunt circular end (x=4..6, y=8..12) + tied tab (x=0..3)
    vline(img, 4, 8, 12, cha[0])
    put(img, 5, 8, cha[5])
    put(img, 5, 9, cha[4])
    put(img, 5, 10, cha[2])
    put(img, 5, 11, cha[3])
    put(img, 5, 12, cha[1])
    # Circular end piping welt at x=6
    put(img, 6, 7, cha[5])
    put(img, 6, 8, cha[6])
    put(img, 6, 9, cha[2])
    put(img, 6, 10, cha[1])
    put(img, 6, 11, cha[2])
    put(img, 6, 12, cha[3])
    put(img, 6, 13, cha[1])
    # Left cord cinch & flared leather tab (x=0..3, y=8..12)
    put(img, 3, 8, strw[0])
    put(img, 3, 9, strw[5])
    put(img, 3, 10, strw[3])
    put(img, 3, 11, strw[2])
    put(img, 3, 12, strw[0])
    hline(img, 1, 2, 8, cha[0])
    vline(img, 0, 9, 11, cha[0])
    put(img, 1, 9, cha[6])
    put(img, 2, 9, cha[5])
    put(img, 1, 10, cha[3])
    put(img, 2, 10, cha[2])
    put(img, 1, 11, cha[4])
    put(img, 2, 11, cha[2])
    hline(img, 1, 2, 12, cha[0])

    # Front bolster RIGHT blunt circular end face (3/4 circular disc at x=22..25, y=7..13)
    # Piped circular outer seam at x=22 + recessed seam groove at x=23
    put(img, 22, 7, cha[5])
    put(img, 22, 8, cha[6])
    put(img, 22, 9, cha[5])
    put(img, 22, 10, cha[4])
    put(img, 22, 11, cha[3])
    put(img, 22, 12, cha[2])
    put(img, 22, 13, cha[1])

    put(img, 23, 7, cha[2])
    vline(img, 23, 8, 12, cha[1])
    put(img, 23, 9, crm[3])
    put(img, 23, 11, crm[2])
    put(img, 23, 13, cha[1])

    # Blunt circular flat end face interior (x=24..25, y=8..12) with gathered pleats
    put(img, 24, 7, cha[4])
    put(img, 24, 8, cha[5])
    put(img, 25, 8, cha[4])
    put(img, 24, 9, cha[3])
    put(img, 25, 9, cha[1])
    put(img, 24, 10, cha[4])
    put(img, 25, 10, cha[2])
    put(img, 24, 11, cha[2])
    put(img, 25, 11, cha[1])
    put(img, 24, 12, cha[3])
    put(img, 25, 12, cha[2])
    put(img, 24, 13, cha[1])
    vline(img, 26, 8, 12, cha[0])

    # Right tied cord wrap & split leather tab (x=26..30, y=8..12)
    put(img, 26, 9, strw[0])
    put(img, 26, 10, strw[5])
    put(img, 26, 11, strw[3])
    put(img, 27, 9, strw[0])
    put(img, 27, 10, strw[4])
    put(img, 27, 11, strw[2])
    put(img, 27, 12, strw[0])

    hline(img, 28, 29, 8, cha[0])
    put(img, 28, 9, cha[5])
    put(img, 29, 9, cha[4])
    put(img, 30, 9, cha[0])
    put(img, 28, 10, cha[3])
    put(img, 29, 10, cha[0])
    put(img, 28, 11, cha[4])
    put(img, 29, 11, cha[2])
    put(img, 30, 11, cha[0])
    hline(img, 28, 29, 12, cha[0])

    return img


def draw_nut_cracking_block():
    """32x32: A heavy oak lever projects over a low square block, with a large hazelnut
    seated in the hollow between the two blunt jaws."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = PAL["wood"]
    ced = PAL["cedar"]
    dw = PAL["darkwood"]
    fw = PAL["floorwood"]
    crm = PAL["cream"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]

    # --- 1. CONTACT SHADOW (opaque dark pixels around block base) ---
    hline(img, 7, 25, 30, asp[1])
    hline(img, 5, 27, 29, asp[0])
    hline(img, 4, 28, 28, asp[1])
    vline(img, 27, 24, 28, asp[0])
    put(img, 28, 26, asp[1])
    put(img, 28, 27, asp[1])

    # --- 2. LOW SQUARE OAK BLOCK (x=5..26, y=13..28 in strict 3/4 top-down) ---
    # Top plane: y=13..20 (8px), Front face: y=21..28 (8px) -> ~45% top plane visibility
    hline(img, 6, 25, 13, w[0])
    vline(img, 5, 14, 27, w[0])
    vline(img, 26, 14, 27, w[0])
    # Bottom outline with slight recessed arch under center (stout block corner skids)
    hline(img, 6, 10, 28, w[0])
    hline(img, 21, 25, 28, w[0])
    hline(img, 11, 20, 27, w[0])
    hline(img, 11, 20, 28, asp[0])

    # Top plane of low square oak block (x=6..25, y=14..19)
    for y in range(14, 20):
        for x in range(6, 26):
            if x + y < 27:
                col = ced[5]
            elif x < 21:
                col = ced[4]
            else:
                col = ced[3]
            put(img, x, y, col)

    # Oak wood grain streaks & cast shadow under lever on top plane
    hline(img, 7, 13, 15, ced[6])
    hline(img, 21, 24, 16, ced[2])
    hline(img, 11, 14, 18, ced[3])
    # Soft drop shadow cast by overhanging lever onto block top
    hline(img, 11, 14, 16, ced[3])
    hline(img, 21, 25, 15, ced[3])

    # Front top bevel highlight separating top plane from front face (y=20)
    for x in range(6, 26):
        put(img, x, 20, ced[6] if x < 14 else (ced[5] if x < 21 else ced[4]))

    # Front face of thick oak block (x=6..25, y=21..27)
    for y in range(21, 28):
        if y == 27:
            xs = list(range(6, 11)) + list(range(21, 26))
        else:
            xs = list(range(6, 26))
        for x in xs:
            if x < 11:
                c = w[4] if y < 26 else w[3]
            elif x < 19:
                c = w[3] if y < 26 else w[2]
            elif x < 23:
                c = w[2]
            else:
                c = w[1]
            put(img, x, y, c)

    # Oak timber end-grain checks, growth lines & iron corner strapping on front face
    vline(img, 12, 22, 25, w[1])
    vline(img, 13, 22, 24, w[5])
    vline(img, 19, 23, 26, w[1])
    hline(img, 7, 10, 24, w[5])
    hline(img, 14, 18, 25, w[2])
    # Small forged iron corner bands wrapping left & right block faces (y=22..23)
    for x in (5, 6, 7, 8):
        put(img, x, 22, stl[0] if x in (5, 8) else stl[4])
        put(img, x, 23, stl[0] if x in (5, 8) else stl[2])
    for x in (23, 24, 25, 26):
        put(img, x, 22, stl[0] if x in (23, 26) else stl[3])
        put(img, x, 23, stl[0] if x in (23, 26) else stl[1])

    # --- 3. LOWER BLUNT JAW & CARVED HOLLOW ON TOP OF BLOCK (x=13..22, y=15..19) ---
    # Raised oak anvil jaw block with sculpted central hollow
    hline(img, 14, 21, 15, ced[5])
    for x in (13, 14, 21, 22):
        put(img, x, 16, ced[6] if x < 16 else ced[4])
        put(img, x, 17, ced[4] if x < 16 else ced[3])
        put(img, x, 18, w[4] if x < 16 else w[2])
    hline(img, 14, 21, 19, w[2])
    put(img, 13, 19, w[3])
    put(img, 22, 19, w[1])

    # Deep carved wooden hollow seated between the lower blunt jaw cheeks (x=15..20, y=16..18)
    hline(img, 15, 20, 16, w[1])
    hline(img, 15, 20, 17, w[0])
    hline(img, 15, 20, 18, w[1])
    put(img, 19, 18, ced[3])  # inner rim catchlight of the hollow

    # --- 4. LARGE HAZELNUT SEATED IN THE HOLLOW (x=15..20, y=11..17) ---
    # Pointed hazelnut crown at y=11, plump rounded shell y=12..15, pale basal scar y=16
    put(img, 17, 11, fw[0])
    put(img, 18, 11, fw[0])

    put(img, 15, 12, fw[0])
    put(img, 16, 12, fw[4])
    put(img, 17, 12, fw[5])  # top-left glossy highlight
    put(img, 18, 12, fw[3])
    put(img, 19, 12, fw[2])
    put(img, 20, 12, dw[0])

    put(img, 15, 13, fw[0])
    put(img, 16, 13, fw[5])  # specular shine
    put(img, 17, 13, fw[4])
    put(img, 18, 13, fw[3])
    put(img, 19, 13, fw[2])
    put(img, 20, 13, dw[0])

    put(img, 15, 14, fw[0])
    put(img, 16, 14, fw[3])
    put(img, 17, 14, fw[4])
    put(img, 18, 14, fw[2])
    put(img, 19, 14, fw[1])
    put(img, 20, 14, dw[0])

    # Pale tan hazelnut basal scar (hilum) seated right into the dark hollow
    put(img, 15, 15, dw[0])
    put(img, 16, 15, crm[4])
    put(img, 17, 15, crm[3])
    put(img, 18, 15, crm[3])
    put(img, 19, 15, crm[2])
    put(img, 20, 15, dw[0])

    put(img, 16, 16, dw[0])
    put(img, 17, 16, crm[2])
    put(img, 18, 16, crm[1])
    put(img, 19, 16, dw[0])

    # --- 5. FULCRUM STANCHION POST & HEAVY OAK LEVER WITH UPPER BLUNT JAW ---
    # Rear mortised fulcrum cheek-post on left of block (x=6..11, y=5..18)
    hline(img, 7, 10, 5, w[0])
    vline(img, 6, 6, 17, w[0])
    vline(img, 11, 6, 17, w[0])
    hline(img, 7, 10, 18, w[1])
    # Post 3/4 top plane
    hline(img, 7, 10, 6, ced[6])
    hline(img, 7, 10, 7, ced[5])
    # Post front face below lever
    for y in range(11, 18):
        put(img, 7, y, w[5])
        put(img, 8, y, w[4])
        put(img, 9, y, w[3])
        put(img, 10, y, w[2])

    # Heavy oak lever projecting from left butt (x=3) over block & nut out to handle (x=30)
    # Left butt end behind pivot (x=3..6, y=6..10)
    hline(img, 4, 6, 6, w[0])
    vline(img, 3, 7, 9, w[0])
    hline(img, 4, 6, 7, ced[5])
    hline(img, 4, 6, 8, w[4])
    hline(img, 4, 6, 9, w[3])
    hline(img, 4, 6, 10, w[0])

    # Main heavy lever beam over the block (x=7..22, y=3..8) + projecting handle (x=23..30, y=3..7)
    hline(img, 11, 25, 3, w[0])
    hline(img, 7, 10, 4, w[0])
    hline(img, 26, 29, 3, w[0])
    put(img, 30, 4, w[0])
    put(img, 30, 5, w[0])

    # Lever 3/4 top plane (2px tall bright oak top face)
    for x in range(7, 30):
        top_y = 5 if x <= 10 else 4
        put(img, x, top_y, ced[6] if x < 22 else ced[5])
        put(img, x, top_y + 1, ced[5] if x < 20 else ced[4])

    # Lever front timber face
    for x in range(7, 23):
        fy = 7 if x <= 10 else 6
        put(img, x, fy, w[5] if x < 16 else w[4])
        put(img, x, fy + 1, w[4] if x < 16 else w[3])
        if x <= 10:
            put(img, x, 9, w[3])
            put(img, x, 10, w[0])
        elif x < 14 or x == 22:
            put(img, x, 8, w[0])

    # Projecting oak handle grip (x=23..29, y=5..7)
    for x in range(23, 30):
        put(img, x, 5, ced[4] if x < 27 else ced[3])
        put(img, x, 6, w[3] if x < 27 else w[2])
        put(img, x, 7, w[0])
    put(img, 29, 6, w[0])
    put(img, 29, 5, w[3])

    # UPPER BLUNT JAW projecting down from the heavy lever directly over the hazelnut (x=14..21, y=8..10)
    vline(img, 14, 8, 9, w[0])
    vline(img, 21, 8, 9, w[0])
    for x in range(15, 21):
        put(img, x, 8, w[4] if x < 18 else w[3])
        put(img, x, 9, w[3] if x < 18 else w[2])
    # Blunt flat jaw face poised cleanly above the hazelnut crown
    hline(img, 14, 21, 10, w[0])

    # Heavy iron fulcrum pivot bolt on the post cheek (x=8..9, y=7..8)
    put(img, 8, 7, stl[6])
    put(img, 9, 7, stl[4])
    put(img, 8, 8, stl[3])
    put(img, 9, 8, stl[0])

    return img


def draw_canoe_seat_swing():
    """32x32: A wide oval canoe seat of woven cane rests between two curved birch rockers,
    with a low green wool cushion tucked into the seat rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    w = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    stn = PAL["stone"]
    strw = PAL["straw"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    stl = PAL["steel"]
    asp = PAL["asphalt"]

    # --- 1. CONTACT SHADOWS UNDER CURVED ROCKERS & SUSPENDED SEAT ---
    hline(img, 4, 8, 30, asp[1])
    hline(img, 3, 9, 29, asp[0])
    hline(img, 2, 10, 28, asp[1])

    hline(img, 23, 27, 30, asp[1])
    hline(img, 22, 28, 29, asp[0])
    hline(img, 21, 29, 28, asp[1])

    hline(img, 10, 21, 28, asp[1])
    hline(img, 11, 20, 27, asp[0])

    # --- 2. UNDER-SEAT BIRCH STRETCHER BAR CONNECTING THE TWO ROCKERS (y=23..25) ---
    hline(img, 6, 25, 23, stn[1])
    for x in range(6, 26):
        if 11 <= x <= 20:
            c = crm[2]  # shaded beneath seat
        elif x < 11:
            c = crm[5]
        else:
            c = crm[4]
        put(img, x, 24, c)
    # Characteristic dark birch bark lenticels on cross-pole
    for lx in (8, 14, 19, 23):
        put(img, lx, 24, w[1])
    hline(img, 6, 25, 25, stn[1])

    # --- 3. UPPER REAR ARMS OF THE TWO CURVED BIRCH ROCKERS (y=5..15) ---
    # Left rear curved birch arm + scroll finial (x=2..6, y=5..15)
    hline(img, 3, 5, 5, stn[1])
    for y in range(6, 9):
        put(img, 2, y, stn[1])
        put(img, 6, y, stn[1])
    put(img, 3, 6, crm[6])
    put(img, 4, 6, crm[6])
    put(img, 5, 6, crm[5])
    put(img, 3, 7, crm[6])
    put(img, 4, 7, w[1])  # birch bark mark / scroll eye
    put(img, 5, 7, crm[4])
    put(img, 3, 8, crm[5])
    put(img, 4, 8, crm[5])
    put(img, 5, 8, crm[3])
    for y in range(9, 15):
        put(img, 2, y, stn[1])
        put(img, 3, y, crm[6])
        put(img, 4, y, crm[5] if y != 11 else w[1])
        put(img, 5, y, stn[1])

    # Right rear curved birch arm + scroll finial (x=25..29, y=5..15)
    hline(img, 26, 28, 5, stn[1])
    for y in range(6, 9):
        put(img, 25, y, stn[1])
        put(img, 29, y, stn[1])
    put(img, 26, 6, crm[5])
    put(img, 27, 6, crm[5])
    put(img, 28, 6, crm[4])
    put(img, 26, 7, crm[5])
    put(img, 27, 7, w[1])
    put(img, 28, 7, crm[3])
    put(img, 26, 8, crm[4])
    put(img, 27, 8, crm[4])
    put(img, 28, 8, crm[2])
    for y in range(9, 15):
        put(img, 26, y, stn[1])
        put(img, 27, y, crm[5] if y != 12 else w[1])
        put(img, 28, y, crm[3])
        put(img, 29, y, stn[1])

    # --- 4. WIDE OVAL CANOE SEAT (3/4 OVAL RIM, WOVEN CANE DECK, TUCKED GREEN CUSHION) ---
    cx, cy = 15.5, 13.8
    rx_out, ry_out = 11.6, 5.6
    rx_in, ry_in = 9.6, 4.1

    # 4a. Front 3/4 vertical depth of the oval wooden seat rim (extruded +2.4px downward)
    for y in range(13, 23):
        for x in range(4, 28):
            dx = (x - cx) / rx_out
            dy_front = (y - (cy + 2.3)) / ry_out
            if dx * dx + dy_front * dy_front <= 1.0:
                # Front face of ash/cedar canoe seat rim
                edge_dist = dx * dx + dy_front * dy_front
                if edge_dist >= 0.84 or y == 22:
                    col = w[0]
                elif x < 12:
                    col = w[4]
                elif x < 20:
                    col = w[3]
                else:
                    col = w[2]
                put(img, x, y, col)

    # 4b. Top plane of the wide oval wooden canoe seat rim
    top_rim_mask = set()
    inner_mask = set()
    for y in range(8, 21):
        for x in range(4, 28):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy) / ry_out
            d_o = dx_o * dx_o + dy_o * dy_o
            if d_o <= 1.0:
                dx_i = (x - cx) / rx_in
                dy_i = (y - (cy + 0.2)) / ry_in
                d_i = dx_i * dx_i + dy_i * dy_i
                if d_i <= 1.0:
                    inner_mask.add((x, y))
                else:
                    top_rim_mask.add((x, y))

    for (x, y) in top_rim_mask:
        # Check if outer perimeter of the top rim
        is_outer = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in top_rim_mask and (nx, ny) not in inner_mask:
                if ny <= y:  # top/side outline; let front blend cleanly into front depth face
                    is_outer = True
        if is_outer and y <= 15:
            put(img, x, y, ced[0])
        elif (x - 1, y) not in top_rim_mask and (x - 1, y) not in inner_mask and x <= 5:
            put(img, x, y, ced[0])
        elif (x + 1, y) not in top_rim_mask and (x + 1, y) not in inner_mask and x >= 26:
            put(img, x, y, w[0])
        else:
            if x + y < 25:
                put(img, x, y, ced[6])
            elif x < 19:
                put(img, x, y, ced[5])
            elif x < 23:
                put(img, x, y, ced[4])
            else:
                put(img, x, y, ced[3])

    # Crisp bottom outline of the front 3/4 rim face so no stray edge breaks
    for x in range(5, 27):
        for y in range(22, 14, -1):
            if img.getpixel((x, y))[3] == 255:
                put(img, x, y, w[0])
                break

    # 4c. Woven cane webbing stretched across the inner oval canoe seat
    for (x, y) in sorted(inner_mask):
        # Recessed shadow just beneath the back wooden rim
        if (x, y - 1) in top_rim_mask and y <= 11:
            put(img, x, y, strw[1])
            continue
        # Classic 2x2 woven cane lattice: dark mesh hole + golden horizontal/vertical strands
        xm = x % 2
        ym = y % 2
        if xm == 0 and ym == 0:
            col = strw[1]  # cane weave hole
        elif xm == 1 and ym == 0:
            col = strw[5] if x < 18 else strw[4]  # lit horizontal cane strand
        elif xm == 0 and ym == 1:
            col = strw[4] if x < 18 else strw[3]  # vertical cane strand
        else:
            col = strw[3] if x < 18 else strw[2]  # over-under crossing
        put(img, x, y, col)

    # Traditional ash mortise cross-strips dividing outer cane wings at x=9 and x=22?
    # Keeping pure continuous woven cane across x=6..10 & x=21..25 makes the cane weave super legible!

    # 4d. Low green wool cushion tucked snugly into the central/front-back seat rim
    # Occupies x=10..21, y=10..18, leaving wide 4px woven cane wings clearly visible on left & right,
    # while its front edge tucks directly behind the raised front oval cedar seat rim!
    c_cx, c_cy = 15.5, 14.5
    c_rx, c_ry = 5.9, 3.8
    cushion_pts = set()
    for y in range(10, 19):
        for x in range(10, 22):
            dx = (x - c_cx) / c_rx
            dy = (y - c_cy) / c_ry
            if dx * dx + dy * dy <= 1.0:
                # Clip bottom of cushion against the front wooden seat rim so it tucks INSIDE the rim!
                if (x, y) in inner_mask or y <= 13:
                    cushion_pts.add((x, y))

    for (x, y) in cushion_pts:
        # Check exposed outline vs tucked-into-rim bottom edge
        tucked_front = (x, y + 1) in top_rim_mask and y >= 15
        exposed_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if (nx, ny) not in cushion_pts:
                exposed_edge = True
        if tucked_front:
            # Deep tuck crease where wool cushion tucks down inside the front wooden seat rim
            put(img, x, y, fol[0])
        elif exposed_edge:
            put(img, x, y, fol[0] if x >= 17 or y <= 11 else fol[1])
        else:
            # Low plump wool volume with subtle tweed/wool texture from top-left light
            if x + y <= 25:
                col = mos[4] if (x + y) % 3 == 0 else fol[4]
            elif x < 17 and y < 16:
                col = fol[4] if (x * 3 + y) % 4 != 0 else mos[3]
            elif x < 19 and y < 17:
                col = fol[3]
            else:
                col = fol[2]
            put(img, x, y, col)

    # Two subtle wool tuft button dimples on the low green cushion
    put(img, 13, 14, fol[1])
    put(img, 14, 14, mos[4])
    put(img, 18, 14, fol[0])
    put(img, 18, 13, fol[4])

    # Re-brighten the front wooden seat rim top edge right in front of the tucked cushion
    # so the wooden rim unmistakably wraps in front of and holds the tucked cushion!
    for x in range(10, 22):
        for y in range(17, 20):
            if (x, y) in top_rim_mask and (x, y - 1) in cushion_pts:
                put(img, x, y, ced[5] if x < 17 else ced[4])

    # --- 5. FOREGROUND / LOWER CURVED BIRCH ROCKERS CLAMPING THE SEAT ENDS ---
    # Left curved birch rocker sweeping from seat mount (y=14) down to runner (y=28) & front horn (y=23)
    # Seat end clamp & steel bolt at x=2..5, y=14..18
    for y in range(14, 19):
        put(img, 2, y, stn[1])
        put(img, 3, y, crm[6])
        put(img, 4, y, crm[5])
        put(img, 5, y, stn[1])
    put(img, 4, 15, stl[5])
    put(img, 4, 16, stl[1])

    # Left vertical curve descending into bottom rocker runner (y=19..24)
    left_curve = [
        (19, 2, 5),
        (20, 2, 5),
        (21, 2, 5),
        (22, 2, 5),
        (23, 2, 6),
        (24, 3, 6),
    ]
    for y, x1, x2 in left_curve:
        put(img, x1, y, stn[1])
        put(img, x2, y, stn[1])
        for x in range(x1 + 1, x2):
            put(img, x, y, crm[6] if x == x1 + 1 else crm[4])
    put(img, 3, 20, w[1])  # birch bark lenticel
    put(img, 4, 23, w[1])

    # Left bottom curved rocker skid & upturned front scroll tip (y=23..29, x=3..9)
    # Front diagonal birch strut from rocker front up to seat rim underside (x=6..7, y=20..24)
    put(img, 6, 20, stn[1])
    put(img, 7, 20, crm[4])
    put(img, 8, 20, stn[1])
    put(img, 6, 21, stn[1])
    put(img, 7, 21, crm[5])
    put(img, 8, 21, stn[1])
    put(img, 6, 22, stn[1])
    put(img, 7, 22, crm[4])
    put(img, 8, 22, stn[1])

    # Upturned front birch rocker horn at x=7..9, y=23..26
    hline(img, 7, 9, 23, stn[1])
    put(img, 6, 24, stn[1])
    put(img, 7, 24, crm[6])
    put(img, 8, 24, crm[6])
    put(img, 9, 24, crm[4])
    put(img, 10, 24, stn[1])

    put(img, 3, 25, stn[1])
    put(img, 4, 25, crm[6])
    put(img, 5, 25, crm[5])
    put(img, 6, 25, crm[4])
    put(img, 7, 25, crm[5])
    put(img, 8, 25, w[1])  # birch bark mark on front horn
    put(img, 9, 25, crm[3])
    put(img, 10, 25, stn[1])

    put(img, 3, 26, stn[1])
    put(img, 4, 26, crm[5])
    put(img, 5, 26, crm[5])
    put(img, 6, 26, crm[5])
    put(img, 7, 26, crm[4])
    put(img, 8, 26, crm[3])
    put(img, 9, 26, stn[1])

    put(img, 4, 27, stn[1])
    put(img, 5, 27, crm[4])
    put(img, 6, 27, w[1])  # birch bark lenticel
    put(img, 7, 27, crm[4])
    put(img, 8, 27, crm[2])
    put(img, 9, 27, stn[1])

    put(img, 5, 28, stn[1])
    put(img, 6, 28, crm[3])
    put(img, 7, 28, crm[2])
    put(img, 8, 28, stn[1])
    hline(img, 5, 7, 29, stn[1])

    # Right curved birch rocker (x=21..29, y=14..29, shaded slightly darker on right side)
    for y in range(14, 19):
        put(img, 26, y, stn[1])
        put(img, 27, y, crm[5])
        put(img, 28, y, crm[3])
        put(img, 29, y, stn[1])
    put(img, 27, 15, stl[4])
    put(img, 27, 16, stl[0])

    right_curve = [
        (19, 26, 29),
        (20, 26, 29),
        (21, 26, 29),
        (22, 26, 29),
        (23, 25, 29),
        (24, 25, 28),
    ]
    for y, x1, x2 in right_curve:
        put(img, x1, y, stn[1])
        put(img, x2, y, stn[1])
        for x in range(x1 + 1, x2):
            put(img, x, y, crm[5] if x == x1 + 1 else crm[3])
    put(img, 28, 20, w[1])
    put(img, 27, 23, w[1])

    # Right front brace up to seat underside
    for y in (20, 21, 22):
        put(img, 23, y, stn[1])
        put(img, 24, y, crm[3])
        put(img, 25, y, stn[1])

    # Right upturned front rocker scroll horn & curved bottom blade
    hline(img, 22, 24, 23, stn[1])
    put(img, 21, 24, stn[1])
    put(img, 22, 24, crm[5])
    put(img, 23, 24, crm[4])
    put(img, 24, 24, crm[3])
    put(img, 25, 24, stn[1])

    put(img, 21, 25, stn[1])
    put(img, 22, 25, crm[4])
    put(img, 23, 25, w[1])
    put(img, 24, 25, crm[4])
    put(img, 25, 25, crm[3])
    put(img, 26, 25, crm[3])
    put(img, 27, 25, crm[2])
    put(img, 28, 25, stn[1])

    put(img, 22, 26, stn[1])
    put(img, 23, 26, crm[4])
    put(img, 24, 26, crm[4])
    put(img, 25, 26, crm[3])
    put(img, 26, 26, crm[3])
    put(img, 27, 26, crm[2])
    put(img, 28, 26, stn[1])

    put(img, 22, 27, stn[1])
    put(img, 23, 27, crm[3])
    put(img, 24, 27, crm[3])
    put(img, 25, 27, w[1])
    put(img, 26, 27, crm[2])
    put(img, 27, 27, stn[1])

    put(img, 23, 28, stn[1])
    put(img, 24, 28, crm[2])
    put(img, 25, 28, crm[2])
    put(img, 26, 28, stn[1])
    hline(img, 24, 26, 29, stn[1])

    return img


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-rolled-hide-bolsters", 32, 16, draw_rolled_hide_bolsters),
        ("fa-lodge-nut-cracking-block", 32, 32, draw_nut_cracking_block),
        ("fa-lodge-canoe-seat-swing", 32, 32, draw_canoe_seat_swing),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_image(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()