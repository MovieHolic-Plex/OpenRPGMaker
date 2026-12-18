import math
import os
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def px(img, x, y, color):
    if color is None:
        return
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def put_row(img, x0, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            px(img, x0 + i, y, c)


def hline(img, x1, x2, y, color):
    if x2 < x1:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y2 < y1:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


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
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_spyglass_back_chair():
    img = Image.new("RGBA", (32, 48), CLEAR)
    Y = PAL["yellow"]
    G = PAL["glass"]
    W = PAL["wood"]
    L = PAL["green"]
    INK = PAL["ink"]
    WH = PAL["white"]

    # Soft ground contact shadows under front legs
    hline(img, 4, 8, 45, INK[0])
    hline(img, 3, 9, 46, INK[1])
    hline(img, 4, 8, 46, INK[0])

    hline(img, 23, 27, 45, INK[0])
    hline(img, 22, 28, 46, INK[1])
    hline(img, 23, 27, 46, INK[0])

    # Teak backrest cross-rails joining the two thick brass spyglasses
    # Upper teak cross-rail (y = 9..13, x = 13..18)
    hline(img, 13, 18, 9, W[0])
    put_row(img, 13, 10, [W[6], W[6], W[5], W[5], W[5], W[4]])
    put_row(img, 13, 11, [W[4], W[4], Y[4], Y[3], W[3], W[3]])
    put_row(img, 13, 12, [W[3], W[3], W[3], W[2], W[2], W[2]])
    hline(img, 13, 18, 13, W[0])

    # Lower teak cross-rail (y = 17..20, x = 12..19)
    hline(img, 12, 19, 17, W[0])
    put_row(img, 12, 18, [W[5], W[6], W[5], W[5], W[4], W[4], W[4], W[3]])
    put_row(img, 12, 19, [W[3], W[4], W[3], W[3], W[2], W[2], W[2], W[1]])
    hline(img, 12, 19, 20, W[0])

    # Rear teak seat frame bar behind spyglass bases (y = 22..23)
    hline(img, 5, 26, 22, W[0])
    hline(img, 6, 25, 23, W[4])

    def draw_thick_spyglass(x0, is_right=False):
        # 8px wide thick telescopic brass spyglass rising lens-up (x0 .. x0+7)
        # Top objective lens & 3/4 elliptical brass hood (y = 2..7)
        put_row(img, x0, 2, [None, None, Y[0], Y[0], Y[0], Y[0], None, None])
        put_row(img, x0, 3, [None, Y[0], Y[5], G[1], G[2], Y[3], Y[0], None])
        put_row(img, x0, 4, [Y[0], Y[5], G[5], WH[6], G[4], G[2], Y[2], Y[0]])
        put_row(img, x0, 5, [Y[0], Y[4], G[3], G[4], G[5], G[6], Y[1], Y[0]])
        put_row(img, x0, 6, [Y[0], Y[3], Y[5], Y[4], Y[3], Y[2], Y[1], Y[0]])
        put_row(img, x0, 7, [Y[0], Y[2], Y[3], Y[2], Y[1], Y[1], Y[0], Y[0]])

        # Upper wide brass barrel (y = 8..13, 8px wide)
        for y in range(8, 13):
            spec = Y[5] if (y <= 10 and not is_right) or y == 8 else Y[4]
            put_row(img, x0, y, [Y[0], Y[3], spec, Y[3], Y[2], Y[1], Y[2], Y[0]])
        # Upper flared brass collar ring (y = 13)
        put_row(img, x0, 13, [Y[0], Y[4], Y[5], Y[5], Y[4], Y[3], Y[2], Y[0]])

        # Middle stepped telescopic draw-tube (y = 14..18, 6px wide: x0+1..x0+6)
        put_row(img, x0, 14, [None, Y[0], Y[2], Y[2], Y[1], Y[1], Y[0], None])
        for y in range(15, 18):
            put_row(img, x0, y, [None, Y[0], Y[4], Y[5], Y[3], Y[2], Y[0], None])
        # Middle brass ferrule ring (y = 18)
        put_row(img, x0, 18, [None, Y[0], Y[5], Y[5], Y[4], Y[3], Y[0], None])

        # Lower telescopic draw-tube (y = 19..20, 4px wide: x0+2..x0+5)
        put_row(img, x0, 19, [None, None, Y[0], Y[3], Y[2], Y[0], None, None])
        put_row(img, x0, 20, [None, None, Y[0], Y[5], Y[3], Y[0], None, None])

        # Brass mounting socket anchored onto rear of seat (y = 21..23, 6px wide)
        put_row(img, x0, 21, [None, Y[0], Y[4], Y[5], Y[3], Y[2], Y[0], None])
        put_row(img, x0, 22, [None, Y[0], Y[3], Y[4], Y[2], Y[1], Y[0], None])
        put_row(img, x0, 23, [None, None, Y[0], Y[0], Y[0], Y[0], None, None])

    # Square green leather seat cushion: top plane (y = 23..32) + front face (y = 33..35)
    # Rear rows y = 23..25 (x = 5..26), widening 1px in 3/4 view to x = 4..27 for y = 26..35
    hline(img, 5, 26, 23, L[0])
    for y in range(24, 26):
        px(img, 5, y, L[0])
        hline(img, 6, 25, y, L[3])
        px(img, 6, y, L[4])
        hline(img, 23, 25, y, L[2])
        px(img, 26, y, L[0])

    for y in range(26, 33):
        px(img, 4, y, L[0])
        hline(img, 5, 26, y, L[3])
        px(img, 5, y, L[4])
        hline(img, 23, 26, y, L[2])
        px(img, 27, y, L[0])

    # Top-left soft leather sheen on seat cushion
    rect(img, 6, 25, 13, 28, L[4])
    px(img, 13, 28, L[3])
    px(img, 7, 26, L[5])
    px(img, 8, 26, L[5])

    # Ambient shadow cast forward onto leather cushion by the two spyglass bases
    hline(img, 7, 12, 24, L[1])
    hline(img, 19, 24, 24, L[1])
    hline(img, 8, 12, 25, L[2])
    hline(img, 19, 24, 25, L[2])

    # Draw the two thick brass spyglasses so their mounting collars overlap y = 22..23 cleanly
    draw_thick_spyglass(6, is_right=False)
    draw_thick_spyglass(18, is_right=True)

    # Four quilted button tufts on the square green leather top plane
    for tx, ty in [(10, 27), (21, 27), (10, 30), (21, 30)]:
        px(img, tx, ty, L[1])
        px(img, tx + 1, ty + 1, L[4] if tx < 16 else L[3])

    # Front piping ridge separating top plane from front vertical cushion face (y = 32)
    hline(img, 5, 19, 32, L[4])
    hline(img, 20, 26, 32, L[3])

    # Front vertical face of green leather seat (y = 33..35)
    for y in (33, 34):
        px(img, 4, y, L[0])
        hline(img, 5, 16, y, L[2])
        hline(img, 17, 26, y, L[1])
        px(img, 27, y, L[0])

    # Bottom leather trim with brass upholstery tacks (y = 35)
    px(img, 4, 35, L[0])
    hline(img, 5, 26, 35, L[1])
    px(img, 27, 35, L[0])
    for tx in (6, 9, 12, 15, 18, 21, 24):
        px(img, tx, 35, Y[4] if tx <= 15 else Y[3])

    # Teak wood seat apron under leather cushion (y = 36..37, x = 4..27)
    px(img, 4, 36, W[0])
    hline(img, 5, 14, 36, W[5])
    hline(img, 15, 21, 36, W[4])
    hline(img, 22, 26, 36, W[3])
    px(img, 27, 36, W[0])

    hline(img, 9, 22, 37, W[0])

    # Sturdy teak front legs: left leg (x = 4..8, y = 37..45), right leg (x = 23..27, y = 37..45)
    for y in range(37, 45):
        hi = W[6] if y < 42 else W[5]
        mid = W[5] if y < 43 else W[4]
        put_row(img, 4, y, [W[0], mid, hi, W[3], W[0]])
        put_row(img, 23, y, [W[0], W[4], mid, W[2], W[0]])
    hline(img, 4, 8, 45, W[0])
    hline(img, 23, 27, 45, W[0])

    # Low teak crossbar joining the front legs (y = 40..43, x = 8..23)
    # y = 38..39 and y = 44..45 remain open transparent gaps above and below the crossbar
    hline(img, 9, 22, 40, W[0])
    # Top plane of low teak crossbar (y = 41)
    hline(img, 8, 16, 41, W[6])
    hline(img, 17, 23, 41, W[5])
    # Front face of low teak crossbar (y = 42)
    hline(img, 8, 15, 42, W[4])
    hline(img, 16, 23, 42, W[3])
    # Mortise joint shadow accents at leg intersections
    px(img, 8, 40, W[2])
    px(img, 23, 40, W[1])
    hline(img, 9, 22, 43, W[0])

    return img


def draw_captains_sea_boot_rack():
    img = Image.new("RGBA", (32, 32), CLEAR)
    K = PAL["kuro"]
    C = PAL["cream"]
    Y = PAL["yellow"]
    DW = PAL["darkwood"]
    R = PAL["red"]
    INK = PAL["ink"]

    # Ground contact shadow under heel and heavy sideways toe
    hline(img, 4, 13, 29, INK[0])
    hline(img, 15, 29, 29, INK[0])
    hline(img, 5, 12, 30, INK[1])
    hline(img, 6, 11, 30, INK[0])
    hline(img, 16, 29, 30, INK[1])
    hline(img, 17, 28, 30, INK[0])
    px(img, 14, 29, INK[1])

    # Rear rim and dark hollow opening of the wide captain's boot cuff (drawn behind chart rolls)
    hline(img, 6, 18, 8, K[0])
    hline(img, 5, 19, 9, K[3])
    px(img, 5, 9, K[0])
    px(img, 19, 9, K[0])
    for y in range(10, 13):
        px(img, 4, y, K[0])
        hline(img, 5, 19, y, DW[0] if y == 10 else DW[1])
        px(img, 20, y, K[0])

    # Three cream chart rolls fanning out from the open cuff
    # 1) Left chart roll: top at x = 2..7, y = 3..5, tilting down-right to x = 4..9, y = 10..12
    put_row(img, 2, 3, [None, C[0], C[0], C[0], C[0], None])
    put_row(img, 2, 4, [C[0], C[6], C[1], C[0], C[5], C[0]])
    put_row(img, 2, 5, [C[0], C[6], C[5], C[5], C[4], C[0]])
    put_row(img, 2, 6, [C[0], C[6], C[5], C[4], C[3], C[0]])
    put_row(img, 3, 7, [C[0], C[6], C[5], C[4], C[2], C[0]])
    put_row(img, 3, 8, [C[0], R[4], R[3], R[2], R[1], C[0]])  # red chart cord
    put_row(img, 3, 9, [C[0], C[5], C[4], C[3], C[2], C[0]])
    put_row(img, 4, 10, [C[0], C[5], C[4], C[3], C[2], C[0]])
    put_row(img, 4, 11, [C[0], C[4], C[3], C[2], C[1], C[0]])

    # 2) Center vertical chart roll (tallest): x = 9..14, y = 1..12
    put_row(img, 9, 1, [None, C[0], C[0], C[0], C[0], None])
    put_row(img, 9, 2, [C[0], C[6], C[1], C[0], C[5], C[0]])
    put_row(img, 9, 3, [C[0], C[6], C[6], C[5], C[4], C[0]])
    for y in (4, 5, 6):
        put_row(img, 9, y, [C[0], C[6], C[5], C[2], C[3], C[0]])
    put_row(img, 9, 7, [C[0], R[4], R[3], R[3], R[2], C[0]])  # red chart cord
    for y in (8, 9, 10, 11):
        put_row(img, 9, y, [C[0], C[5], C[4], C[2], C[3], C[0]])
    put_row(img, 9, 12, [C[0], C[4], C[3], C[2], C[1], C[0]])

    # 3) Right chart roll: top at x = 16..21, y = 3..5, tilting down-left to x = 14..19, y = 10..12
    put_row(img, 16, 3, [None, C[0], C[0], C[0], C[0], None])
    put_row(img, 16, 4, [C[0], C[6], C[1], C[0], C[4], C[0]])
    put_row(img, 16, 5, [C[0], C[6], C[5], C[4], C[3], C[0]])
    put_row(img, 16, 6, [C[0], C[5], C[4], C[3], C[2], C[0]])
    put_row(img, 15, 7, [C[0], C[5], C[4], C[3], C[2], C[0]])
    put_row(img, 15, 8, [C[0], R[3], R[3], R[2], R[1], C[0]])  # red chart cord
    put_row(img, 15, 9, [C[0], C[5], C[4], C[3], C[2], C[0]])
    put_row(img, 14, 10, [C[0], C[4], C[3], C[2], C[1], C[0]])
    put_row(img, 14, 11, [C[0], C[4], C[3], C[2], C[1], C[0]])

    # Front lip and flared folded-down cavalier cuff of the black captain's boot (y = 11..16)
    # Curved 3/4 front cuff rim overlapping bottom of chart rolls
    for x in (4, 5, 6, 18, 19, 20):
        px(img, x, 11, K[0])
    hline(img, 7, 17, 12, K[0])

    # Lit leather rim of cuff mouth
    put_row(img, 4, 12, [K[0], K[5], K[6]])
    put_row(img, 18, 12, [K[4], K[3], K[0]])
    put_row(img, 4, 13, [K[0], K[4], K[5], K[6], K[6], K[5], K[5], K[4], K[4], K[4], K[3], K[3], K[2], K[2], K[2], K[1], K[0]])

    # Flared outer bucket cuff flap (y = 14..16, x = 3..21)
    put_row(img, 3, 14, [K[0], K[4], K[5], K[5], K[4], K[4], K[3], K[3], K[3], K[3], K[2], K[2], K[2], K[2], K[1], K[1], K[1], K[0]])
    put_row(img, 3, 15, [K[0], K[3], K[4], K[4], K[3], K[3], K[3], K[2], K[2], K[2], K[2], K[2], K[1], K[1], K[1], K[1], K[1], K[0]])
    hline(img, 3, 20, 16, K[0])

    # Boot ankle shaft & horizontal buckle strap (y = 17..21, x = 5..19)
    for y in range(17, 22):
        sh_l = K[3] if y > 17 else K[1]
        sh_m = K[2] if y > 17 else K[1]
        put_row(img, 5, y, [K[0], sh_l, K[4] if y in (18, 19) else sh_l, sh_m, sh_m, sh_m, sh_m, sh_m, K[1], K[1], K[1], K[1], K[1], K[0]])

    # Leather strap detailing on sides of buckle (y = 18..20)
    hline(img, 6, 8, 18, K[4])
    hline(img, 6, 8, 19, K[3])
    hline(img, 6, 8, 20, K[1])
    hline(img, 16, 17, 18, K[3])
    hline(img, 16, 17, 19, K[2])
    hline(img, 16, 17, 20, K[1])

    # Bold forward-facing brass buckle on front of ankle (x = 9..15, y = 17..21)
    put_row(img, 9, 17, [Y[0], Y[5], Y[5], Y[4], Y[4], Y[3], Y[0]])
    put_row(img, 9, 18, [Y[4], Y[5], K[1], K[2], K[1], Y[3], Y[1]])
    put_row(img, 9, 19, [Y[4], Y[5], Y[4], Y[5], K[1], Y[3], Y[1]])
    put_row(img, 9, 20, [Y[3], Y[4], K[1], K[2], K[1], Y[2], Y[1]])
    put_row(img, 9, 21, [Y[0], Y[3], Y[3], Y[2], Y[2], Y[1], Y[0]])

    # Lower boot heel counter + heavy bulbous captain's toe jutting sideways right (x = 5..29, y = 19..27)
    # Upper silhouette outline of instep & heavy sideways toe
    hline(img, 19, 20, 19, K[0])
    hline(img, 21, 27, 20, K[0])
    px(img, 28, 21, K[0])
    px(img, 29, 22, K[0])

    # 3/4 top plane of instep and bulbous toe box (y = 20..24)
    # y = 20
    put_row(img, 18, 20, [K[3], K[4], K[4]])
    # y = 21
    put_row(img, 18, 21, [K[3], K[4], K[4], K[1], K[5], K[6], K[6], K[5], K[4], K[3]])
    # y = 22
    put_row(img, 5, 22, [K[0], K[3], K[4], K[4], K[3], K[3], K[3], K[2], K[2], K[3], K[3], K[4], K[4], K[4], K[4], K[4], K[1], K[5], K[7], K[7], K[6], K[5], K[4], K[3], K[0]])
    # y = 23
    put_row(img, 5, 23, [K[0], K[3], K[4], K[4], K[3], K[3], K[2], K[2], K[2], K[2], K[3], K[3], K[4], K[4], K[3], K[3], K[1], K[5], K[6], K[6], K[5], K[4], K[3], K[2], K[0]])
    # y = 24
    put_row(img, 5, 24, [K[0], K[2], K[3], K[3], K[3], K[2], K[2], K[2], K[2], K[2], K[2], K[2], K[3], K[3], K[3], K[2], K[1], K[4], K[4], K[4], K[3], K[3], K[2], K[2], K[0]])

    # Front vertical leather wall of heel, arch, and heavy toe box (y = 25..26)
    put_row(img, 5, 25, [K[0], K[2], K[3], K[2], K[2], K[2], K[1], K[1], K[1], K[1], K[2], K[2], K[2], K[2], K[2], K[1], K[1], K[3], K[3], K[2], K[2], K[2], K[1], K[1], K[0]])
    put_row(img, 5, 26, [K[0], K[1], K[2], K[2], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[1], K[2], K[2], K[1], K[1], K[1], K[1], K[1], K[0]])

    # Thick stitched welt & chunky stacked sole/heel (y = 27..28, darkwood ramp)
    px(img, 5, 27, DW[0])
    for x in range(6, 29):
        px(img, x, 27, DW[5] if x % 2 == 0 else DW[3])
    px(img, 29, 27, DW[0])

    # y = 28: chunky heel block (x = 5..12), arch notch (x = 13..15), heavy forefoot sole (x = 16..29)
    px(img, 5, 28, DW[0])
    hline(img, 6, 11, 28, DW[3])
    px(img, 12, 28, DW[0])
    hline(img, 13, 15, 28, DW[0])
    px(img, 16, 28, DW[0])
    hline(img, 17, 24, 28, DW[3])
    hline(img, 25, 28, 28, DW[2])
    px(img, 29, 28, DW[0])

    # Bottom sole outline at y = 29 on heel and toe blocks
    hline(img, 5, 12, 29, DW[0])
    hline(img, 16, 28, 29, DW[0])

    return img


def draw_beached_anchor_kite():
    img = Image.new("RGBA", (32, 32), CLEAR)
    R = PAL["red"]
    C = PAL["cream"]
    W = PAL["wood"]
    K = PAL["kuro"]
    S = PAL["soil"]

    # Foreshortened 3/4 diamond kite lying flat on sand:
    # Center spine at cx = 11, top nose at y = 2, wide wingtips at y = 9 (x = 1..21), tail vertex at y = 18
    hw_map = {
        2: 0,
        3: 1,
        4: 3,
        5: 5,
        6: 7,
        7: 8,
        8: 9,
        9: 10,
        10: 9,
        11: 8,
        12: 7,
        13: 6,
        14: 4,
        15: 3,
        16: 2,
        17: 1,
        18: 0,
    }
    cx = 11

    def panel_is_cream(x):
        # Broad cream side panels on left wing (x <= 7) and right wing (x >= 15);
        # central crimson diamond body spans x = 8..14 (including full nose & tail)
        return x <= 7 or x >= 15

    # 1) Soft sand contact shadow under lower/right rim of kite (y + 3)
    for y in range(9, 19):
        hw = hw_map[y]
        for x in range(cx - hw, cx + hw + 1):
            px(img, x + 1, y + 3, S[1] if x < cx else S[0])
            px(img, x, y + 3, S[0])

    # 2) Front 3/4 hem & frame thickness along lower edges of the kite (y + 1 and y + 2 for y = 9..18)
    for y in range(18, 8, -1):
        hw = hw_map[y]
        x_l = cx - hw
        x_r = cx + hw
        for x in range(x_l, x_r + 1):
            is_cr = panel_is_cream(x)
            # Bottom material outline at y + 2
            px(img, x, y + 2, C[0] if is_cr else R[0])
            # Shaded front vertical hem face at y + 1
            if is_cr:
                shade = C[2] if x < cx else C[1]
            else:
                shade = R[2] if x < cx else R[1]
            px(img, x, y + 1, shade)

    # 3) Top plane of the crimson diamond kite with broad cream side panels (y = 2..18)
    for y, hw in hw_map.items():
        x_l = cx - hw
        x_r = cx + hw
        for x in range(x_l, x_r + 1):
            is_cr = panel_is_cream(x)
            is_upper_edge = (
                y == 2
                or (y <= 9 and (x == x_l or x == x_r))
                or (y <= 9 and (x < cx - hw_map.get(y - 1, -1) or x > cx + hw_map.get(y - 1, -1)))
            )
            is_lower_outer = y >= 9 and (x == x_l or x == x_r)

            if is_upper_edge or is_lower_outer:
                px(img, x, y, C[0] if is_cr else R[0])
                continue

            # Bowed cross-spar line curves slightly up in center for 3/4 camber
            spar_y = 8 if 5 <= x <= 17 else 9
            above_spar = y < spar_y

            if is_cr:
                if x <= 7:
                    # Left broad cream side panel (tilted toward top-left light)
                    col = C[6] if (above_spar and x <= 5) else (C[5] if above_spar else C[4])
                    if x == 7:
                        col = C[3]  # stitched panel seam shadow
                else:
                    # Right broad cream side panel (tilted slightly away from light)
                    col = C[4] if above_spar else C[3]
                    if x >= 18 and not above_spar:
                        col = C[2]
                    if x == 15:
                        col = C[5] if above_spar else C[4]  # lit seam bevel
                px(img, x, y, col)
            else:
                # Central crimson kite body
                if x < cx and above_spar:
                    col = R[5] if (y in (4, 5) and x in (9, 10)) else R[4]
                elif x < cx and not above_spar:
                    col = R[3]
                elif x > cx and above_spar:
                    col = R[3]
                else:
                    col = R[2] if y <= 14 else R[1]
                # Panel seam stitch accents at x = 8 and x = 14
                if x == 8 and 5 <= y <= 13:
                    col = R[1]
                elif x == 14 and 5 <= y <= 13:
                    col = R[2]
                px(img, x, y, col)

    # Bowed wooden kite frame: central spine & cambered cross-spar + spar tip caps
    for y in range(3, 18):
        px(img, cx, y, W[5] if y < 9 else (W[4] if y < 14 else W[3]))
    for x in range(2, 21):
        sy = 8 if 6 <= x <= 16 else 9
        px(img, x, sy, W[6] if x < cx else W[4])
    # Twine bridle cross-knot at spar intersection
    px(img, cx, 8, C[6])
    px(img, cx - 1, 8, C[4])
    # Wooden spar end caps at nose, wingtips, and tail
    px(img, cx, 2, W[0])
    px(img, cx, 3, W[5])
    px(img, 1, 9, W[0])
    px(img, 2, 9, W[5])
    px(img, 21, 9, W[0])
    px(img, 20, 9, W[3])
    px(img, cx, 18, W[4])
    px(img, cx, 19, W[3])
    px(img, cx, 20, W[0])

    # 4) Short curving ribbon tail from kite tail (11, 20) to anchor ring (21, 17)
    ribbon_shadow = [(11, 22), (12, 23), (13, 23), (14, 23), (15, 23), (16, 22), (17, 22), (18, 21), (19, 20), (20, 19), (21, 19)]
    for rx, ry in ribbon_shadow:
        px(img, rx, ry, S[0])

    ribbon_top = [(11, 20), (12, 21), (13, 21), (14, 21), (15, 21), (16, 20), (17, 20), (18, 19), (19, 18), (20, 17), (21, 17)]
    ribbon_bot = [(11, 21), (12, 22), (13, 22), (14, 22), (15, 22), (16, 21), (17, 21), (18, 20), (19, 19), (20, 18), (21, 18)]
    for i, (rx, ry) in enumerate(ribbon_bot):
        px(img, rx, ry, R[0] if i % 2 == 0 else R[1])
    for i, (rx, ry) in enumerate(ribbon_top):
        px(img, rx, ry, R[4] if i < 6 else R[3])
        if ry - 1 >= 16 and img.getpixel((rx, ry - 1))[3] == 0:
            px(img, rx, ry - 1, R[0])

    # Small cream ribbon bow tied partway along the short tail at (14..15, 20..22)
    px(img, 14, 20, C[0])
    px(img, 14, 21, C[6])
    px(img, 15, 21, C[4])
    px(img, 15, 22, C[5])
    px(img, 15, 23, C[0])

    # 5) Stuffed black cloth anchor at end of ribbon tail (centered at x = 24, y = 16..29)
    # Contact shadow on sand under cloth anchor
    hline(img, 19, 21, 28, S[0])
    hline(img, 27, 29, 28, S[0])
    hline(img, 20, 28, 29, S[0])
    hline(img, 21, 27, 30, S[0])
    px(img, 20, 30, S[1])
    px(img, 28, 30, S[1])

    # Top ring / eye of black cloth anchor (x = 22..26, y = 16..18), open hole at (24, 17)
    put_row(img, 22, 16, [None, K[0], K[0], K[0], None])
    put_row(img, 22, 17, [K[0], K[5], None, K[3], K[0]])
    put_row(img, 22, 18, [K[0], K[4], K[4], K[2], K[0]])
    # Crimson ribbon knot looping onto left side of anchor ring
    px(img, 21, 17, R[4])
    px(img, 22, 17, R[3])
    px(img, 21, 18, R[0])

    # Horizontal cloth crossbar / stock (x = 20..28, y = 19..21)
    put_row(img, 20, 19, [None, K[0], K[0], K[4], K[5], K[3], K[0], K[0], None])
    put_row(img, 20, 20, [K[0], K[5], K[5], K[4], K[5], K[4], K[3], K[2], K[0]])
    put_row(img, 20, 21, [K[0], K[2], K[1], K[4], K[6], K[3], K[1], K[1], K[0]])
    # Bottom outline under crossbar arms + central vertical shank (y = 22)
    put_row(img, 20, 22, [None, K[0], K[0], K[4], K[4], K[2], K[0], K[0], None])

    # Twin upward-pointed barbed flukes (x = 18..20 and x = 28..30) + central shank (x = 22..26), y = 23..25
    # Open transparent gaps at x = 21 and x = 27 make the anchor silhouette unmistakable at 1x
    put_row(img, 18, 23, [None, K[0], None, None, K[0], K[4], K[5], K[2], K[0], None, None, K[0], None])
    put_row(img, 18, 24, [K[0], K[5], K[0], None, K[0], K[4], K[6], K[2], K[0], None, K[0], K[4], K[0]])
    put_row(img, 18, 25, [K[0], K[4], K[3], K[0], K[0], K[4], K[4], K[2], K[0], K[0], K[3], K[3], K[0]])

    # Curved stuffed cloth arms & bottom crown (y = 26..29, x = 18..30)
    put_row(img, 18, 26, [K[0], K[4], K[5], K[4], K[3], K[4], K[5], K[3], K[2], K[3], K[3], K[2], K[0]])
    put_row(img, 18, 27, [None, K[0], K[3], K[4], K[6], K[4], K[4], K[3], K[6], K[2], K[1], K[0], None])
    put_row(img, 18, 28, [None, None, K[0], K[1], K[2], K[2], K[3], K[2], K[1], K[1], K[0], None, None])
    put_row(img, 18, 29, [None, None, None, K[0], K[0], K[0], K[0], K[0], K[0], K[0], None, None, None])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spyglass-back-chair", (32, 48), draw_spyglass_back_chair()),
        ("fa-captains-sea-boot-rack", (32, 32), draw_captains_sea_boot_rack()),
        ("fa-beached-anchor-kite", (32, 32), draw_beached_anchor_kite()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()