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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect_fill(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            px(img, x, y, col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def draw_splayed_rake_heads():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    # Soft opaque contact shadow under the low oak block
    hline(img, 3, 28, 30, ink[0])
    px(img, 2, 30, ink[1])
    px(img, 29, 30, ink[1])
    hline(img, 4, 27, 31, ink[1])
    hline(img, 8, 24, 31, ink[0])
    px(img, 2, 29, ink[0])
    px(img, 29, 29, ink[0])

    # Low oak block: top plane (y=18..22) in 3/4 perspective
    hline(img, 4, 27, 18, wood[0])
    # y=19
    px(img, 3, 19, wood[0])
    hline(img, 4, 18, 19, wood[5])
    hline(img, 19, 27, 19, wood[4])
    px(img, 28, 19, wood[0])
    # y=20..21
    for y in (20, 21):
        px(img, 2, y, wood[0])
        hline(img, 3, 12, y, wood[5])
        hline(img, 13, 22, y, wood[5] if y == 20 else wood[4])
        hline(img, 23, 28, y, wood[4])
        px(img, 29, y, wood[0])
    # Oak top plane highlights & wood grain
    hline(img, 4, 10, 19, wood[6])
    hline(img, 3, 8, 20, wood[6])
    hline(img, 11, 13, 21, wood[4])
    hline(img, 19, 21, 20, wood[3])
    # Front bevel edge of top plane (y=22)
    px(img, 2, 22, wood[0])
    hline(img, 3, 17, 22, wood[6])
    hline(img, 18, 25, 22, wood[5])
    hline(img, 26, 28, 22, wood[4])
    px(img, 29, 22, wood[0])

    # Mortise slots & cast shadows on oak top plane where tangs enter
    rect_fill(img, 5, 20, 8, 21, wood[0])
    px(img, 9, 20, wood[2])
    px(img, 9, 21, wood[3])

    rect_fill(img, 14, 19, 17, 20, wood[0])
    px(img, 18, 19, wood[2])
    px(img, 18, 20, wood[3])

    rect_fill(img, 23, 20, 26, 21, wood[0])
    px(img, 27, 20, wood[2])
    px(img, 27, 21, wood[2])

    # Low oak block: front face (y=23..29)
    px(img, 2, 23, wood[0])
    hline(img, 3, 19, 23, wood[3])
    hline(img, 20, 28, 23, wood[2])
    px(img, 29, 23, wood[0])

    for y in range(24, 29):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[5])
        hline(img, 4, 15, y, wood[4])
        hline(img, 16, 24, y, wood[3])
        hline(img, 25, 28, y, wood[2])
        px(img, 29, y, wood[0])

    # Subtle oak plank grain on front face
    hline(img, 9, 13, 25, wood[3])
    hline(img, 10, 13, 27, wood[5])
    hline(img, 18, 22, 26, wood[2])
    hline(img, 4, 12, 28, wood[3])
    hline(img, 13, 28, 28, wood[2])
    hline(img, 3, 28, 29, wood[0])

    # Three dark recessed sockets on the front face
    for sx in (5, 14, 23):
        hline(img, sx, sx + 3, 24, wood[1])
        rect_fill(img, sx, 25, sx + 3, 26, wood[0])
        px(img, sx + 3, 25, wood[1])
        sill_col = wood[5] if sx < 20 else wood[4]
        hline(img, sx, sx + 3, 27, sill_col)
        px(img, sx, 27, wood[6] if sx == 5 else sill_col)

    # Helper for blunt 2px-wide tooth segments
    def draw_tooth_segment(x_left, y0, y1, is_top_cap=False, shade_bias=0):
        c_cap_l = steel[min(6, 6 + shade_bias)]
        c_cap_r = steel[max(1, 5 + shade_bias)]
        c_body_l = steel[max(1, 5 + shade_bias)]
        c_body_r = steel[max(1, 3 + shade_bias)]
        if is_top_cap:
            hline(img, x_left, x_left + 1, y0 - 1, steel[0])
        for y in range(y0, y1 + 1):
            px(img, x_left - 1, y, steel[0])
            px(img, x_left + 2, y, steel[0])
            if is_top_cap and y == y0:
                px(img, x_left, y, c_cap_l)
                px(img, x_left + 1, y, c_cap_r)
            else:
                px(img, x_left, y, c_body_l)
                px(img, x_left + 1, y, c_body_r)

    # --- LEFT SPLAYED RAKE HEAD (x=0..10) ---
    # Tang descending into left oak mortise
    for y in range(15, 21):
        px(img, 5, y, steel[0])
        px(img, 6, y, steel[4] if y < 19 else steel[3])
        px(img, 7, y, steel[2] if y < 19 else steel[1])
        px(img, 8, y, steel[0])

    # Stepped/tilted crossbar (outer left y=12..15, inner right y=11..14)
    # Left half of crossbar (x=1..5, y=12..15)
    hline(img, 1, 5, 11, steel[0])
    for x in range(2, 6):
        px(img, x, 12, steel[6] if x < 5 else steel[5])
        px(img, x, 13, steel[4])
        px(img, x, 14, steel[2])
        px(img, x, 15, steel[0])
    vline(img, 1, 12, 15, steel[0])
    # Right half of left crossbar (x=6..10, y=11..14)
    hline(img, 6, 10, 10, steel[0])
    for x in range(6, 10):
        px(img, x, 11, steel[5])
        px(img, x, 12, steel[4])
        px(img, x, 13, steel[2])
        px(img, x, 14, steel[0])
    vline(img, 10, 11, 14, steel[0])

    # Three blunt teeth splayed outward-left, stepping up toward center
    # Tooth L1 (outermost)
    draw_tooth_segment(2, 10, 11, is_top_cap=False)
    draw_tooth_segment(1, 7, 9, is_top_cap=True)
    px(img, 1, 10, steel[0])
    # Tooth L2 (middle)
    draw_tooth_segment(5, 9, 10, is_top_cap=False)
    draw_tooth_segment(4, 6, 8, is_top_cap=True)
    px(img, 4, 9, steel[0])
    # Tooth L3 (innermost)
    draw_tooth_segment(8, 8, 10, is_top_cap=False)
    draw_tooth_segment(7, 5, 7, is_top_cap=True)
    px(img, 7, 8, steel[0])

    # --- RIGHT SPLAYED RAKE HEAD (x=21..31) ---
    # Tang descending into right oak mortise
    for y in range(15, 21):
        px(img, 23, y, steel[0])
        px(img, 24, y, steel[4] if y < 19 else steel[3])
        px(img, 25, y, steel[2] if y < 19 else steel[1])
        px(img, 26, y, steel[0])

    # Stepped/tilted crossbar (inner left x=21..25 y=11..14, outer right x=26..30 y=12..15)
    hline(img, 21, 25, 10, steel[0])
    for x in range(22, 26):
        px(img, x, 11, steel[5])
        px(img, x, 12, steel[3])
        px(img, x, 13, steel[2])
        px(img, x, 14, steel[0])
    vline(img, 21, 11, 14, steel[0])

    hline(img, 26, 30, 11, steel[0])
    for x in range(26, 30):
        px(img, x, 12, steel[5] if x == 26 else steel[4])
        px(img, x, 13, steel[3])
        px(img, x, 14, steel[1])
        px(img, x, 15, steel[0])
    vline(img, 30, 12, 15, steel[0])

    # Three blunt teeth splayed outward-right, stepping down from center
    # Tooth R1 (innermost)
    draw_tooth_segment(22, 8, 10, is_top_cap=False, shade_bias=-1)
    draw_tooth_segment(23, 5, 7, is_top_cap=True, shade_bias=0)
    px(img, 24, 8, steel[0])
    # Tooth R2 (middle)
    draw_tooth_segment(25, 9, 10, is_top_cap=False, shade_bias=-1)
    draw_tooth_segment(26, 6, 8, is_top_cap=True, shade_bias=-1)
    px(img, 27, 9, steel[0])
    # Tooth R3 (outermost)
    draw_tooth_segment(28, 10, 11, is_top_cap=False, shade_bias=-1)
    draw_tooth_segment(29, 7, 9, is_top_cap=True, shade_bias=-1)
    px(img, 30, 10, steel[0])

    # --- CENTER RAKE HEAD (x=11..20, tallest peak of the stepped comb) ---
    # Tang with forged bolster collar entering center oak mortise
    for y in range(13, 20):
        px(img, 14, y, steel[0])
        px(img, 15, y, steel[5] if y == 14 else steel[4])
        px(img, 16, y, steel[3] if y == 14 else steel[2])
        px(img, 17, y, steel[0])

    # Center broad crossbar (x=11..20, y=9..12) showing clear 3/4 top face + front face
    hline(img, 11, 20, 8, steel[0])
    vline(img, 11, 9, 12, steel[0])
    vline(img, 20, 9, 12, steel[0])
    for x in range(12, 20):
        px(img, x, 9, steel[6] if x < 17 else steel[5])   # 3/4 top plane
        px(img, x, 10, steel[5] if x < 16 else steel[4])  # front upper bevel
        px(img, x, 11, steel[3] if x < 17 else steel[2])  # front lower face
        px(img, x, 12, steel[0])
    # Center rivet detail on crossbar
    px(img, 15, 10, steel[6])
    px(img, 16, 11, steel[1])

    # Three tall vertical blunt teeth forming the central stepped comb peak
    draw_tooth_segment(12, 3, 8, is_top_cap=True)
    draw_tooth_segment(15, 2, 8, is_top_cap=True)
    draw_tooth_segment(18, 3, 8, is_top_cap=True)

    # Restore clean top-edge continuity where teeth join crossbars
    for tx in (12, 13, 15, 16, 18, 19):
        px(img, tx, 8, steel[4] if tx % 3 != 1 else steel[3])
    px(img, 2, 11, steel[5])
    px(img, 3, 11, steel[4])
    px(img, 5, 11, steel[5])
    px(img, 6, 10, steel[4])
    px(img, 8, 10, steel[5])
    px(img, 9, 10, steel[3])

    px(img, 22, 10, steel[4])
    px(img, 23, 10, steel[3])
    px(img, 25, 10, steel[4])
    px(img, 26, 11, steel[3])
    px(img, 28, 11, steel[4])
    px(img, 29, 11, steel[2])

    return img


def draw_iron_waffle_seat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    steel = PAL["steel"]

    # Contact shadows under the four splayed strap feet
    # Back-left foot shadow
    hline(img, 7, 12, 26, ink[0])
    px(img, 6, 26, ink[1])
    hline(img, 8, 11, 27, ink[1])
    # Back-right foot shadow
    hline(img, 19, 24, 26, ink[0])
    px(img, 25, 26, ink[1])
    hline(img, 20, 23, 27, ink[1])
    # Front-left foot shadow
    hline(img, 1, 6, 30, ink[0])
    px(img, 7, 30, ink[1])
    hline(img, 2, 6, 31, ink[1])
    hline(img, 2, 5, 31, ink[0])
    # Front-right foot shadow
    hline(img, 25, 30, 30, ink[0])
    px(img, 24, 30, ink[1])
    hline(img, 25, 29, 31, ink[1])
    hline(img, 26, 29, 31, ink[0])

    # --- REAR SPLAYED STRAP LEGS (shaded darker for depth) ---
    # Back-left strap leg (y=20..25)
    for y, x0 in ((20, 9), (21, 9), (22, 8), (23, 8), (24, 7)):
        px(img, x0, y, steel[0])
        px(img, x0 + 1, y, steel[3])
        px(img, x0 + 2, y, steel[2])
        px(img, x0 + 3, y, steel[0])
    # Flared horizontal strap foot (y=24..25)
    px(img, 6, 24, steel[0])
    hline(img, 7, 9, 24, steel[3])
    px(img, 10, 24, steel[1])
    px(img, 11, 24, steel[0])
    hline(img, 6, 11, 25, steel[0])

    # Back-right strap leg (y=20..25)
    for y, x0 in ((20, 19), (21, 19), (22, 20), (23, 20), (24, 21)):
        px(img, x0, y, steel[0])
        px(img, x0 + 1, y, steel[2])
        px(img, x0 + 2, y, steel[1])
        px(img, x0 + 3, y, steel[0])
    px(img, 20, 24, steel[0])
    px(img, 21, 24, steel[2])
    hline(img, 22, 24, 24, steel[1])
    px(img, 25, 24, steel[0])
    hline(img, 20, 25, 25, steel[0])

    # --- FRONT SPLAYED STRAP LEGS ---
    # Front-left strap leg (splaying down-left from x=4..7 at y=20 to x=1..5 foot at y=28..29)
    fl_offsets = [
        (20, 4),
        (21, 4),
        (22, 3),
        (23, 3),
        (24, 3),
        (25, 2),
        (26, 2),
        (27, 2),
    ]
    for y, x0 in fl_offsets:
        px(img, x0, y, steel[0])
        px(img, x0 + 1, y, steel[5])
        px(img, x0 + 2, y, steel[4] if y < 25 else steel[3])
        px(img, x0 + 3, y, steel[1])
        px(img, x0 + 4, y, steel[0])
    # Bent strap foot at bottom-left (y=28..29)
    px(img, 1, 28, steel[0])
    px(img, 2, 28, steel[6])
    px(img, 3, 28, steel[5])
    px(img, 4, 28, steel[4])
    px(img, 5, 28, steel[2])
    px(img, 6, 28, steel[0])
    hline(img, 1, 6, 29, steel[0])

    # Front-right strap leg (splaying down-right from x=23..27 at y=20 to x=25..30 foot at y=28..29)
    fr_offsets = [
        (20, 23),
        (21, 23),
        (22, 24),
        (23, 24),
        (24, 24),
        (25, 25),
        (26, 25),
        (27, 25),
    ]
    for y, x0 in fr_offsets:
        px(img, x0, y, steel[0])
        px(img, x0 + 1, y, steel[4])
        px(img, x0 + 2, y, steel[3])
        px(img, x0 + 3, y, steel[2])
        px(img, x0 + 4, y, steel[0])
    # Bent strap foot at bottom-right (y=28..29)
    px(img, 25, 28, steel[0])
    px(img, 26, 28, steel[4])
    px(img, 27, 28, steel[4])
    px(img, 28, 28, steel[3])
    px(img, 29, 28, steel[2])
    px(img, 30, 28, steel[0])
    hline(img, 25, 30, 29, steel[0])

    # --- THICK SQUARE IRON WAFFLE SEAT (3/4 perspective: y=2..20) ---
    # Top plane spans y=2..16 (narrowed 1px per side at back y=2..7 for foreshortening)
    hline(img, 5, 26, 2, steel[0])
    for y in range(3, 8):
        px(img, 5, y, steel[0])
        hline(img, 6, 15, y, steel[5])
        hline(img, 16, 25, y, steel[4])
        px(img, 26, y, steel[0])

    for y in range(8, 17):
        px(img, 4, y, steel[0])
        hline(img, 5, 15, y, steel[5])
        hline(img, 16, 26, y, steel[4])
        px(img, 27, y, steel[0])

    # Top-left bright specular highlights along seat frame
    hline(img, 6, 18, 3, steel[6])
    vline(img, 6, 3, 7, steel[6])
    vline(img, 5, 8, 16, steel[6])
    hline(img, 5, 20, 16, steel[6])
    hline(img, 21, 26, 16, steel[5])
    vline(img, 26, 8, 15, steel[3])

    # Center rib top highlight
    hline(img, 6, 16, 9, steel[5])
    px(img, 15, 9, steel[6])

    # Thick front face of the iron seat (y=17..20)
    for y, sh_l, sh_m, sh_r in (
        (17, steel[4], steel[3], steel[2]),
        (18, steel[3], steel[2], steel[2]),
        (19, steel[2], steel[2], steel[1]),
    ):
        px(img, 4, y, steel[0])
        px(img, 5, y, steel[5] if y == 17 else steel[4])
        hline(img, 6, 15, y, sh_l)
        hline(img, 16, 23, y, sh_m)
        hline(img, 24, 26, y, sh_r)
        px(img, 27, y, steel[0])
    hline(img, 4, 27, 20, steel[0])

    # Forged rivets on front apron at corners and center grid rib
    for rx in (6, 15, 25):
        px(img, rx, 18, steel[5] if rx < 20 else steel[4])
        px(img, rx + (1 if rx == 15 else 0), 19, steel[1])

    # --- CARVE FOUR LARGE WAFFLE HOLES WITH INNER WALL THICKNESS ---
    def carve_waffle_hole(x0, y0, x1, y1):
        # Inner thickness walls visible from 3/4 top-left angle:
        # y0 = front-facing inner thickness wall of horizontal bar
        # x0 = right-facing inner thickness wall of vertical bar
        hline(img, x0, x1, y0, steel[2])
        px(img, x0, y0, steel[3])
        vline(img, x0, y0 + 1, y1, steel[2])

        # Dark iron outline bordering the transparent opening
        hline(img, x0 + 1, x1, y0 + 1, steel[0])
        vline(img, x0 + 1, y0 + 1, y1, steel[0])
        vline(img, x1, y0, y1, steel[0])
        hline(img, x0, x1, y1, steel[0])

        # True open see-through hole
        rect_fill(img, x0 + 2, y0 + 2, x1 - 1, y1 - 1, TRANSPARENT)

    # Back two large holes (y=4..8 -> 5x2 transparent core + 2px visible inner wall)
    carve_waffle_hole(7, 4, 14, 8)
    carve_waffle_hole(17, 4, 24, 8)

    # Front two large holes (y=10..15 -> 5x3 transparent core + 2px visible inner wall)
    carve_waffle_hole(7, 10, 14, 15)
    carve_waffle_hole(17, 10, 24, 15)

    return img


def draw_copper_bellows_nozzles():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    cop = PAL["orange"]
    leather = PAL["darkwood"]
    steel = PAL["steel"]

    # Contact shadow along base of nozzles & pinned strap tabs
    hline(img, 3, 28, 15, ink[0])
    px(img, 2, 15, ink[1])
    px(img, 29, 15, ink[1])
    px(img, 10, 15, ink[1])
    px(img, 11, 15, ink[1])
    px(img, 20, 15, ink[1])
    px(img, 21, 15, ink[1])
    hline(img, 1, 3, 9, ink[0])
    hline(img, 28, 30, 9, ink[0])
    hline(img, 10, 11, 14, ink[0])
    hline(img, 20, 21, 14, ink[0])

    # Helper to draw each tapered copper nozzle from narrow back tip (y=0) to neck (y=8)
    def draw_tapered_body(spans):
        # spans: list of (y, x0, x1)
        for idx, (y, x0, x1) in enumerate(spans):
            if idx == 0:
                hline(img, x0, x1, y, cop[0])
                continue
            px(img, x0, y, cop[0])
            px(img, x1, y, cop[0])
            inner_w = x1 - x0 - 1
            for i in range(inner_w):
                x = x0 + 1 + i
                t = i / max(1, inner_w - 1)
                if t < 0.28:
                    col = cop[4] if inner_w > 3 else cop[5]
                elif t < 0.52:
                    col = cop[5]
                elif t < 0.78:
                    col = cop[3]
                else:
                    col = cop[2] if y < 7 else cop[1]
                px(img, x, y, col)

    # Left tapered nozzle cone (tip centered at x=6..7, flaring slightly left toward front)
    draw_tapered_body([
        (0, 6, 7),
        (1, 5, 8),
        (2, 5, 8),
        (3, 4, 9),
        (4, 4, 9),
        (7, 3, 9),
        (8, 3, 9),
    ])

    # Center tapered nozzle cone (tip centered at x=15..16, widening symmetrically)
    draw_tapered_body([
        (0, 15, 16),
        (1, 14, 17),
        (2, 14, 17),
        (3, 13, 18),
        (4, 13, 18),
        (7, 12, 19),
        (8, 12, 19),
    ])

    # Right tapered nozzle cone (tip centered at x=24..25, flaring slightly right toward front)
    draw_tapered_body([
        (0, 24, 25),
        (1, 23, 26),
        (2, 23, 26),
        (3, 22, 27),
        (4, 22, 27),
        (7, 22, 28),
        (8, 22, 28),
    ])

    # Cast shadow from broad leather strap onto copper necks at y=8
    hline(img, 4, 8, 8, cop[2])
    px(img, 8, 8, cop[1])
    hline(img, 13, 18, 8, cop[2])
    px(img, 18, 8, cop[1])
    hline(img, 23, 27, 8, cop[2])
    px(img, 27, 8, cop[1])

    # --- BROAD LEATHER STRAP (x=1..30, undulating over the 3 cones) ---
    # Arched sections over the 3 cones (y=4..7)
    for x0, x1 in ((4, 9), (13, 18), (22, 27)):
        hline(img, x0, x1, 4, leather[0])
        for x in range(x0, x1 + 1):
            rel = x - x0
            top_c = leather[5] if rel in (1, 2) else (leather[4] if rel < 4 else leather[3])
            mid_c = leather[4] if rel in (1, 2) else (leather[3] if rel < 4 else leather[2])
            px(img, x, 5, top_c)
            px(img, x, 6, mid_c)
        hline(img, x0, x1, 7, leather[0])

    # Dipped valley sections between cones (x=10..12 and x=19..21, y=5..8)
    for vx0 in (10, 19):
        hline(img, vx0, vx0 + 2, 5, leather[0])
        for x in range(vx0, vx0 + 3):
            px(img, x, 6, leather[2] if x != vx0 + 2 else leather[1])
            px(img, x, 7, leather[1])
        hline(img, vx0, vx0 + 2, 8, leather[0])
        # Small iron cinch tack in each valley
        px(img, vx0 + 1, 6, steel[4])

    # Pinned outer leather strap tabs (x=1..3 and x=28..30, y=5..8)
    # Left tab
    hline(img, 1, 3, 5, leather[0])
    vline(img, 1, 5, 8, leather[0])
    px(img, 2, 6, steel[6])
    px(img, 3, 6, leather[4])
    px(img, 2, 7, steel[2])
    px(img, 3, 7, leather[3])
    hline(img, 1, 3, 8, leather[0])

    # Right tab
    hline(img, 28, 30, 5, leather[0])
    vline(img, 30, 5, 8, leather[0])
    px(img, 28, 6, leather[3])
    px(img, 29, 6, steel[5])
    px(img, 28, 7, leather[2])
    px(img, 29, 7, steel[1])
    hline(img, 28, 30, 8, leather[0])

    # --- FLARED COPPER MOUTHS IN FRONT (y=9..14) ---
    def draw_flared_mouth(x0, x1):
        # Rounded flared bell rim (width 9 or 10, height 6: y=9..14)
        # y=9: bright rolled top flare lip
        px(img, x0 + 1, 9, cop[0])
        px(img, x1 - 1, 9, cop[0])
        for x in range(x0 + 2, x1 - 1):
            t = (x - (x0 + 2)) / max(1, (x1 - 2) - (x0 + 2))
            px(img, x, 9, cop[5] if t < 0.5 else (cop[4] if t < 0.8 else cop[3]))

        # y=10..12: wide side bell rims + deep dark hollow mouth bore
        for y in (10, 11, 12):
            px(img, x0, y, cop[0])
            px(img, x1, y, cop[0])
            px(img, x0 + 1, y, cop[5] if y < 12 else cop[4])
            px(img, x1 - 1, y, cop[3] if y == 11 else cop[2])

            if y == 10:
                px(img, x0 + 2, y, cop[4])
                hline(img, x0 + 3, x1 - 3, y, cop[0])
                px(img, x1 - 2, y, cop[3])
            elif y == 11:
                px(img, x0 + 2, y, cop[1])
                hline(img, x0 + 3, x1 - 3, y, cop[0])
                px(img, x1 - 2, y, cop[2])
            else:  # y == 12
                px(img, x0 + 2, y, cop[1])
                hline(img, x0 + 3, x1 - 3, y, cop[0])
                # Warm reflected copper bounce light inside lower-right of flared bore
                px(img, x1 - 3, y, cop[2])
                px(img, x1 - 2, y, cop[3])

        # y=13: thick rolled bottom copper lip
        px(img, x0 + 1, 13, cop[0])
        px(img, x1 - 1, 13, cop[0])
        px(img, x0 + 2, 13, cop[3])
        hline(img, x0 + 3, x1 - 3, 13, cop[4])
        px(img, x1 - 3, 13, cop[3])
        px(img, x1 - 2, 13, cop[2])

        # y=14: bottom outline
        hline(img, x0 + 2, x1 - 2, 14, cop[0])

    draw_flared_mouth(2, 10)
    draw_flared_mouth(11, 20)
    draw_flared_mouth(21, 29)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-splayed-rake-heads", (32, 32), draw_splayed_rake_heads),
        ("fa-iron-waffle-seat", (32, 32), draw_iron_waffle_seat),
        ("fa-copper-bellows-nozzles", (32, 16), draw_copper_bellows_nozzles),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()