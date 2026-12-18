import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(draw, x0, y0, x1, y1, col):
    draw.rectangle([x0, y0, x1, y1], fill=col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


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
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_bookbinder_ribbon_waterfall():
    """32x32: Low walnut chest holding 3 upright cream books, wide red, blue & ochre bookmark tassels spilling over lowered front flap."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = RAMPS["wood"]
    dwood = RAMPS["darkwood"]
    cream = RAMPS["cream"]
    red = RAMPS["red"]
    blue = RAMPS["blue"]
    yel = RAMPS["yellow"]
    org = RAMPS["orange"]
    ink = RAMPS["ink"]

    # 1. Contact shadows under chest body and lowered front flap
    hline(img, 2, 4, 25, ink[0])
    hline(img, 27, 29, 25, ink[0])
    vline(img, 30, 21, 24, ink[0])
    hline(img, 4, 28, 30, ink[0])
    vline(img, 29, 27, 29, ink[0])

    # 2. Low walnut chest back wall, interior cavity, and side walls (x=2..29, y=6..24)
    # Back rim top plane
    hline(img, 2, 29, 6, wood[0])
    hline(img, 3, 15, 7, wood[5])
    hline(img, 16, 28, 7, wood[4])
    hline(img, 4, 27, 8, wood[1])

    # Deep walnut interior cavity
    fill_rect(draw, 5, 8, 26, 19, dwood[1])
    hline(img, 5, 26, 18, dwood[0])

    # Left walnut side wall: top plane (y=7..18) and front post face (y=19..24)
    vline(img, 2, 6, 24, wood[0])
    vline(img, 4, 8, 24, wood[0])
    vline(img, 3, 7, 12, wood[5])
    vline(img, 3, 13, 17, wood[6])
    put_px(img, 3, 18, wood[5])
    put_px(img, 3, 19, yel[4])  # small brass corner fitting
    vline(img, 3, 20, 21, wood[4])
    vline(img, 3, 22, 23, wood[3])
    put_px(img, 3, 24, wood[0])

    # Right walnut side wall: top plane (y=7..18) and front post face (y=19..24)
    vline(img, 27, 8, 24, wood[0])
    vline(img, 29, 6, 24, wood[0])
    vline(img, 28, 7, 14, wood[4])
    vline(img, 28, 15, 18, wood[5])
    put_px(img, 28, 19, yel[3])  # small brass corner fitting
    vline(img, 28, 20, 21, wood[3])
    vline(img, 28, 22, 23, wood[2])
    put_px(img, 28, 24, wood[0])

    # 3. Three upright cream books inside chest interior (x=5..26)
    def draw_cream_book(x0, x1, y_top, y_crown, y_bot):
        # 3/4 Top plane: cream binding wrapping recessed page block
        hline(img, x0 + 1, x1 - 1, y_top, cream[0])
        put_px(img, x0, y_top + 1, cream[0])
        put_px(img, x1, y_top + 1, cream[0])
        vline(img, x0, y_top + 1, y_bot, cream[0])
        vline(img, x1, y_top + 1, y_bot, cream[0])

        for y in range(y_top + 1, y_crown):
            put_px(img, x0 + 1, y, cream[5])
            put_px(img, x1 - 1, y, cream[3])
            for x in range(x0 + 2, x1 - 1):
                if y == y_top + 1:
                    put_px(img, x, y, cream[4])
                elif y == (y_top + y_crown) // 2:
                    put_px(img, x, y, cream[4])  # page striation line
                else:
                    put_px(img, x, y, cream[6])

        # Front top crown of spine/cover
        mid_x = (x0 + x1) // 2
        hline(img, x0 + 1, mid_x, y_crown, cream[6])
        hline(img, mid_x + 1, x1 - 1, y_crown, cream[5])

        # Upright front spine/face shaded left-to-right
        inner_w = x1 - x0 - 1
        for y in range(y_crown + 1, y_bot + 1):
            for idx, x in enumerate(range(x0 + 1, x1)):
                if idx == 0:
                    c = cream[6] if y < y_bot - 2 else cream[4]
                elif idx == inner_w - 1:
                    c = cream[3] if y < y_bot - 2 else cream[2]
                elif idx <= inner_w // 2:
                    c = cream[5] if y < y_bot - 2 else cream[3]
                else:
                    c = cream[4] if y < y_bot - 2 else cream[2]
                put_px(img, x, y, c)

        # Subtle raised binder ribs visible on book flanks
        for ry in (y_crown + 3, y_crown + 7):
            put_px(img, x0 + 1, ry, cream[6])
            put_px(img, x1 - 1, ry, cream[4])
            put_px(img, x0 + 1, ry + 1, cream[4])
            put_px(img, x1 - 1, ry + 1, cream[2])

    # Left book (x=5..11), Middle slightly taller book (x=12..19), Right book (x=20..26)
    draw_cream_book(5, 11, 3, 8, 18)
    draw_cream_book(12, 19, 2, 7, 18)
    draw_cream_book(20, 26, 3, 8, 18)

    # 4. Chest hinge threshold and lowered walnut front flap (x=3..28, y=19..29)
    hline(img, 5, 26, 19, dwood[0])
    hline(img, 4, 27, 20, wood[1])
    # Brass flap hinges
    put_px(img, 5, 20, yel[4])
    put_px(img, 6, 20, yel[3])
    put_px(img, 25, 20, yel[4])
    put_px(img, 26, 20, yel[3])

    # Lowered front flap 3/4 top surface (y=21..26)
    vline(img, 3, 21, 29, wood[0])
    vline(img, 28, 21, 29, wood[0])
    vline(img, 4, 21, 24, wood[5])
    vline(img, 4, 25, 26, wood[6])
    vline(img, 27, 21, 26, wood[3])
    hline(img, 5, 16, 21, wood[4])
    hline(img, 17, 26, 21, wood[3])

    # Recessed walnut inner panel on lowered flap
    hline(img, 5, 26, 22, wood[2])
    vline(img, 5, 22, 25, wood[2])
    fill_rect(draw, 6, 23, 17, 25, wood[4])
    fill_rect(draw, 18, 23, 26, 25, wood[3])
    # Wood grain accents on exposed flap areas
    put_px(img, 11, 24, wood[5])
    put_px(img, 12, 24, wood[5])
    put_px(img, 19, 23, wood[4])
    put_px(img, 26, 25, wood[4])

    # Front top bevel highlight of lowered flap (y=26)
    hline(img, 4, 14, 26, wood[6])
    hline(img, 15, 22, 26, wood[5])
    hline(img, 23, 27, 26, wood[4])

    # Front vertical edge thickness of lowered flap (y=27..29)
    hline(img, 4, 15, 27, wood[3])
    hline(img, 16, 27, 27, wood[2])
    hline(img, 4, 17, 28, wood[2])
    hline(img, 18, 27, 28, wood[1])
    hline(img, 3, 28, 29, wood[0])
    # Brass lock catches visible between ribbons on flap front edge
    put_px(img, 11, 27, yel[4])
    put_px(img, 12, 27, yel[3])
    put_px(img, 19, 27, yel[4])
    put_px(img, 20, 27, yel[2])

    # 5. Three wide bookmark ribbon waterfalls & fringed tassels

    # --- Red Ribbon (Left book -> across lowered flap -> tassel) ---
    # Emerging from top page block
    put_px(img, 7, 5, red[2])
    put_px(img, 8, 5, red[4])
    put_px(img, 9, 5, red[2])
    put_px(img, 7, 6, red[3])
    put_px(img, 8, 6, red[5])
    put_px(img, 9, 6, red[3])
    # Cresting top front edge
    for y in (7, 8):
        put_px(img, 7, y, red[5])
        put_px(img, 8, y, red[4])
        put_px(img, 9, y, red[3])
    # Vertical waterfall down book front
    for y in range(9, 19):
        put_px(img, 7, y, red[5] if y < 12 else red[4])
        put_px(img, 8, y, red[3])
        put_px(img, 9, y, red[1] if y < 17 else red[0])
        put_px(img, 10, y, cream[2])  # soft cast shadow on book
    # Hinge crease shadow
    for y in (19, 20):
        put_px(img, 7, y, red[1])
        put_px(img, 8, y, red[2])
        put_px(img, 9, y, red[0])
    # Spilling forward & widening across lowered flap
    for y in range(21, 27):
        put_px(img, 6, y, red[0])
        put_px(img, 7, y, red[5])
        put_px(img, 8, y, red[4])
        put_px(img, 9, y, red[3])
        put_px(img, 10, y, red[0])
    # Gold cinch band & splayed red tassel over front flap edge
    put_px(img, 6, 27, yel[0])
    put_px(img, 7, 27, yel[5])
    put_px(img, 8, 27, yel[4])
    put_px(img, 9, 27, yel[2])
    put_px(img, 10, 27, yel[0])

    put_px(img, 5, 28, red[0])
    put_px(img, 6, 28, red[4])
    put_px(img, 7, 28, red[5])
    put_px(img, 8, 28, red[3])
    put_px(img, 9, 28, red[2])
    put_px(img, 10, 28, red[0])

    put_px(img, 5, 29, red[0])
    put_px(img, 6, 29, red[3])
    put_px(img, 7, 29, red[0])
    put_px(img, 8, 29, red[4])
    put_px(img, 9, 29, red[1])
    put_px(img, 10, 29, red[0])

    put_px(img, 6, 30, red[0])
    put_px(img, 8, 30, red[0])
    put_px(img, 9, 30, red[0])

    # --- Blue Ribbon (Middle book -> across lowered flap -> tassel) ---
    for y in (4, 5):
        put_px(img, 14, y, blue[2])
        put_px(img, 15, y, blue[4])
        put_px(img, 16, y, blue[3])
        put_px(img, 17, y, blue[1])
    for y in (6, 7):
        put_px(img, 14, y, blue[4])
        put_px(img, 15, y, blue[5])
        put_px(img, 16, y, blue[4])
        put_px(img, 17, y, blue[2])
    for y in range(8, 19):
        put_px(img, 14, y, blue[3])
        put_px(img, 15, y, blue[5] if y < 12 else blue[4])
        put_px(img, 16, y, blue[3])
        put_px(img, 17, y, blue[1] if y < 17 else blue[0])
        put_px(img, 18, y, cream[2])
    for y in (19, 20):
        put_px(img, 14, y, blue[0])
        put_px(img, 15, y, blue[2])
        put_px(img, 16, y, blue[1])
        put_px(img, 17, y, blue[0])
    for y in range(21, 28):
        put_px(img, 13, y, blue[0])
        put_px(img, 14, y, blue[5])
        put_px(img, 15, y, blue[4])
        put_px(img, 16, y, blue[3])
        put_px(img, 17, y, blue[2])
        put_px(img, 18, y, blue[0])
    # Gold cinch collar & splayed blue tassel (1px longer center cascade)
    put_px(img, 13, 28, yel[0])
    put_px(img, 14, 28, yel[5])
    put_px(img, 15, 28, yel[4])
    put_px(img, 16, 28, yel[3])
    put_px(img, 17, 28, yel[2])
    put_px(img, 18, 28, yel[0])

    put_px(img, 13, 29, blue[0])
    put_px(img, 14, 29, blue[4])
    put_px(img, 15, 29, blue[2])
    put_px(img, 16, 29, blue[4])
    put_px(img, 17, 29, blue[2])
    put_px(img, 18, 29, blue[0])

    put_px(img, 13, 30, blue[0])
    put_px(img, 14, 30, blue[2])
    put_px(img, 15, 30, blue[0])
    put_px(img, 16, 30, blue[2])
    put_px(img, 17, 30, blue[0])
    put_px(img, 18, 30, blue[0])

    # --- Ochre Ribbon (Right book -> across lowered flap -> tassel) ---
    for y in (5, 6):
        put_px(img, 22, y, yel[2])
        put_px(img, 23, y, yel[4])
        put_px(img, 24, y, yel[2])
    for y in (7, 8):
        put_px(img, 22, y, yel[5])
        put_px(img, 23, y, yel[4])
        put_px(img, 24, y, yel[3])
    for y in range(9, 19):
        put_px(img, 22, y, yel[5] if y < 12 else yel[4])
        put_px(img, 23, y, yel[3])
        put_px(img, 24, y, yel[1] if y < 17 else yel[0])
        put_px(img, 25, y, cream[2])
    for y in (19, 20):
        put_px(img, 22, y, yel[1])
        put_px(img, 23, y, yel[2])
        put_px(img, 24, y, yel[0])
    for y in range(21, 27):
        put_px(img, 21, y, yel[0])
        put_px(img, 22, y, yel[5])
        put_px(img, 23, y, yel[4])
        put_px(img, 24, y, yel[3])
        put_px(img, 25, y, yel[0])
    # Bronze-ochre cinch band & splayed ochre tassel
    put_px(img, 21, 27, org[0])
    put_px(img, 22, 27, org[4])
    put_px(img, 23, 27, org[3])
    put_px(img, 24, 27, org[2])
    put_px(img, 25, 27, org[0])

    put_px(img, 21, 28, yel[0])
    put_px(img, 22, 28, yel[5])
    put_px(img, 23, 28, yel[4])
    put_px(img, 24, 28, yel[3])
    put_px(img, 25, 28, yel[2])
    put_px(img, 26, 28, yel[0])

    put_px(img, 21, 29, yel[0])
    put_px(img, 22, 29, yel[3])
    put_px(img, 23, 29, yel[0])
    put_px(img, 24, 29, yel[4])
    put_px(img, 25, 29, yel[1])
    put_px(img, 26, 29, yel[0])

    put_px(img, 22, 30, yel[0])
    put_px(img, 24, 30, yel[0])
    put_px(img, 25, 30, yel[0])

    return img


def draw_quarter_circle_corner_shelf():
    """32x48: Three quarter-round oak shelves widening toward the floor, red volumes following curved fronts, single green book on narrow top."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    oak = RAMPS["cedar"]
    cream = RAMPS["cream"]
    red_r = RAMPS["red"]
    maple_r = RAMPS["maple"]
    brick_full = RAMPS["brick"]
    brick_r = [brick_full[0], brick_full[1], brick_full[2], brick_full[4], brick_full[5], brick_full[6]]
    green = RAMPS["green"]
    yel = RAMPS["yellow"]
    ink = RAMPS["ink"]

    cx = 3  # 90-degree back-left corner X

    def shelf_ymax(cy, rx, ry, x):
        dx = x - cx
        if dx < 0 or dx > rx:
            return cy - 1
        rx_e = rx + 0.35
        ry_e = ry + 0.35
        val = 1.0 - (dx / rx_e) ** 2
        if val <= 0.0:
            return cy
        return cy + int(math.floor(ry_e * math.sqrt(val)))

    # 1. Backboard & sloped back-right oak frame stile connecting the 3 widening tiers
    for y in range(6, 31):
        if y <= 17:
            xr = 16 + int(round((y - 6) * 6.0 / 11.0))
        else:
            xr = 22 + int(round((y - 17) * 7.0 / 12.0))
        for x in range(cx + 1, xr - 1):
            if (x - cx) % 5 == 0:
                put_px(img, x, y, oak[1])  # vertical oak plank seam
            elif x < cx + 6:
                put_px(img, x, y, oak[3])
            else:
                put_px(img, x, y, oak[2])
        put_px(img, xr - 1, y, oak[4])  # sloped oak upright post
        put_px(img, xr, y, oak[0])

    # Left vertical corner post base spine
    vline(img, 2, 4, 45, oak[0])
    vline(img, 3, 4, 45, oak[5])
    vline(img, 4, 4, 45, oak[2])

    # Helper to draw a quarter-round oak shelf
    def draw_oak_shelf(cy, rx, ry, is_top=False, is_bottom=False):
        if is_top:
            hline(img, cx, cx + rx, cy - 1, oak[0])

        for x in range(cx, cx + rx + 1):
            ym = shelf_ymax(cy, rx, ry, x)
            t = (x - cx) / float(rx)

            # Bottom contact shadow and recessed apron/feet for bottom shelf
            if is_bottom:
                if x <= cx + 4 or (cx + 12 <= x <= cx + 15) or x >= cx + rx - 2:
                    # Sturdy oak feet
                    put_px(img, x, ym + 3, oak[2] if x < cx + 16 else oak[1])
                    put_px(img, x, ym + 4, oak[0])
                    put_px(img, x, ym + 5, ink[0])
                else:
                    # Contact shadow directly beneath curved base apron
                    put_px(img, x, ym + 3, ink[0])

            # 3/4 Top plane of quarter-circle shelf
            for y in range(cy, ym + 1):
                if x == cx + rx:
                    put_px(img, x, y, oak[0])
                elif y == cy and not is_top:
                    put_px(img, x, y, oak[1])  # shadow at backboard joint
                elif y == ym:
                    # Front curved top bevel highlight
                    if t < 0.45:
                        put_px(img, x, y, oak[6])
                    elif t < 0.8:
                        put_px(img, x, y, oak[5])
                    else:
                        put_px(img, x, y, oak[4])
                else:
                    # Interior oak top surface with cast shadow under upper tier & wood grain
                    in_inner_shadow = (not is_top) and (x - cx < rx * 0.62) and (y - cy < ry * 0.55)
                    if in_inner_shadow:
                        c = oak[2] if (y % 3 == 0) else oak[3]
                    else:
                        if t < 0.5 and (y + x) % 5 == 0:
                            c = oak[5]
                        elif t > 0.78:
                            c = oak[3]
                        else:
                            c = oak[4]
                    put_px(img, x, y, c)

            # Curved vertical front rim thickness (2px)
            if x == cx + rx:
                put_px(img, x, ym + 1, oak[0])
                put_px(img, x, ym + 2, oak[0])
            else:
                if t < 0.42:
                    rim_c = oak[4]
                elif t < 0.76:
                    rim_c = oak[3]
                else:
                    rim_c = oak[2]
                put_px(img, x, ym + 1, rim_c)
                put_px(img, x, ym + 2, oak[0])

        # Clean left post outer border
        vline(img, 2, cy, shelf_ymax(cy, rx, ry, cx) + 2, oak[0])

    # Helper to draw an upright red volume placed radially along a curved shelf front
    def draw_curved_red_book(x0, y_base, h, ramp):
        y_top_front = y_base - h + 1
        radial_shift = 1 if x0 >= 14 else 0

        # 3/4 Top plane: cream page block framed by red cover boards angling toward corner
        xs = x0 - radial_shift
        hline(img, xs, xs + 2, y_top_front - 3, ramp[0])

        put_px(img, xs, y_top_front - 2, ramp[0])
        put_px(img, xs + 1, y_top_front - 2, cream[5])
        put_px(img, xs + 2, y_top_front - 2, cream[4])
        put_px(img, xs + 3, y_top_front - 2, ramp[0])

        put_px(img, x0, y_top_front - 1, ramp[0])
        put_px(img, x0 + 1, y_top_front - 1, cream[6])
        put_px(img, x0 + 2, y_top_front - 1, cream[5])
        put_px(img, x0 + 3, y_top_front - 1, ramp[2])

        # Spine crown highlight
        put_px(img, x0, y_top_front, ramp[0])
        put_px(img, x0 + 1, y_top_front, ramp[5])
        put_px(img, x0 + 2, y_top_front, ramp[4])
        put_px(img, x0 + 3, y_top_front, ramp[0])

        # Vertical book spine
        for y in range(y_top_front + 1, y_base):
            put_px(img, x0, y, ramp[0])
            put_px(img, x0 + 1, y, ramp[4])
            put_px(img, x0 + 2, y, ramp[3])
            put_px(img, x0 + 3, y, ramp[0])

        # Gold binder bands on spine
        for by in (y_top_front + 2, y_base - 2):
            if y_top_front < by < y_base:
                put_px(img, x0 + 1, by, yel[4])
                put_px(img, x0 + 2, by, yel[2])

        # Bottom edge resting on oak shelf
        hline(img, x0, x0 + 3, y_base, ramp[0])

    # 2. Bottom Shelf (Tier 3: widest, cx=3, cy=29, rx=26, ry=12) + curved row of red books
    draw_oak_shelf(29, 26, 12, is_top=False, is_bottom=True)
    # Paint books back-to-front (rightmost/deepest around arc to front-left)
    tier3_books = [
        (24, 34, 8, red_r),
        (21, 36, 9, brick_r),
        (18, 38, 8, maple_r),
        (15, 39, 8, red_r),
        (12, 39, 7, brick_r),
        (9, 40, 8, maple_r),
        (5, 40, 8, red_r),
    ]
    for bx, by, bh, br in tier3_books:
        draw_curved_red_book(bx, by, bh, br)

    # 3. Middle Shelf (Tier 2: medium, cx=3, cy=17, rx=19, ry=9) + curved row of red books
    draw_oak_shelf(17, 19, 9, is_top=False, is_bottom=False)
    tier2_books = [
        (18, 21, 7, maple_r),
        (15, 23, 8, red_r),
        (12, 24, 7, brick_r),
        (9, 25, 8, red_r),
        (5, 25, 7, maple_r),
    ]
    for bx, by, bh, br in tier2_books:
        draw_curved_red_book(bx, by, bh, br)

    # 4. Top Shelf (Tier 1: narrowest, cx=3, cy=6, rx=13, ry=6)
    draw_oak_shelf(6, 13, 6, is_top=True, is_bottom=False)

    # Corner oak finial cap at back-left post top (x=2..5, y=3..5)
    hline(img, 2, 5, 3, oak[0])
    put_px(img, 2, 4, oak[0])
    put_px(img, 3, 4, oak[6])
    put_px(img, 4, 4, oak[5])
    put_px(img, 5, 4, oak[0])
    put_px(img, 2, 5, oak[0])
    put_px(img, 3, 5, oak[4])
    put_px(img, 4, 5, oak[3])
    put_px(img, 5, 5, oak[0])
    # Clean left post highlight segments between shelves
    vline(img, 2, 44, 45, oak[0])
    put_px(img, 2, 46, ink[0])

    # 5. Single green book resting flat in 3/4 view on the narrow top shelf (x=5..13, y=4..10)
    # Cast shadow on oak top plane
    hline(img, 7, 13, 11, oak[2])
    vline(img, 14, 7, 10, oak[2])

    # Top green hardcover plane
    hline(img, 6, 12, 4, green[0])
    vline(img, 5, 5, 10, green[0])
    fill_rect(draw, 6, 5, 12, 8, green[4])
    hline(img, 6, 10, 5, green[5])
    vline(img, 6, 5, 8, green[5])
    hline(img, 7, 12, 8, green[3])
    # Small gold cover motif
    put_px(img, 9, 6, yel[5])
    put_px(img, 10, 6, yel[4])
    put_px(img, 9, 7, yel[4])
    put_px(img, 10, 7, yel[3])

    # Rounded left green spine & front/right cream page block
    put_px(img, 6, 9, green[3])
    put_px(img, 6, 10, green[0])
    hline(img, 7, 12, 9, cream[6])
    hline(img, 7, 12, 10, green[0])  # bottom cover board rim
    put_px(img, 13, 5, green[0])
    vline(img, 13, 6, 8, cream[4])
    put_px(img, 13, 9, cream[3])
    put_px(img, 13, 10, green[0])

    return img


def draw_fox_tail_bookends():
    """32x32: Two terracotta fox statues sitting back to back on a dark footboard, thick upright tails pinning a single cream volume."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dwood = RAMPS["darkwood"]
    cream = RAMPS["cream"]
    clay = RAMPS["aka"]
    yel = RAMPS["yellow"]
    ink = RAMPS["ink"]

    # 1. Contact shadow beneath footboard
    hline(img, 3, 29, 29, ink[0])
    vline(img, 30, 25, 28, ink[0])

    # 2. Dark wooden footboard in 3/4 view (x=2..29, top plane y=20..25, front face y=26..28)
    hline(img, 3, 28, 20, dwood[0])
    vline(img, 2, 21, 28, dwood[0])
    vline(img, 29, 21, 28, dwood[0])

    fill_rect(draw, 3, 21, 16, 24, dwood[4])
    fill_rect(draw, 17, 21, 28, 24, dwood[3])
    hline(img, 3, 14, 21, dwood[5])
    # Cast shadows on footboard top surface beneath statues and book
    hline(img, 4, 27, 24, dwood[2])
    hline(img, 12, 19, 25, dwood[3])

    # Front top bevel highlight of footboard (y=25)
    hline(img, 3, 15, 25, dwood[5])
    hline(img, 16, 24, 25, dwood[4])
    hline(img, 25, 28, 25, dwood[3])

    # Front vertical edge thickness of footboard (y=26..28)
    hline(img, 3, 16, 26, dwood[3])
    hline(img, 17, 28, 26, dwood[2])
    hline(img, 3, 18, 27, dwood[2])
    hline(img, 19, 28, 27, dwood[1])
    hline(img, 2, 29, 28, dwood[0])

    # 3. Single upright cream volume pinned in the center (x=13..18, y=4..24)
    # 3/4 Top plane (y=4..8)
    hline(img, 13, 18, 4, cream[0])
    vline(img, 13, 4, 24, cream[0])
    vline(img, 18, 4, 24, cream[0])

    for y in (5, 6, 7):
        put_px(img, 14, y, cream[5])  # left cover board
        put_px(img, 17, y, cream[4])  # right cover board
        page_c = cream[4] if y == 6 else cream[6]
        put_px(img, 15, y, page_c)
        put_px(img, 16, y, page_c)

    # Front spine crown
    put_px(img, 14, 8, cream[6])
    put_px(img, 15, 8, cream[6])
    put_px(img, 16, 8, cream[5])
    put_px(img, 17, 8, cream[5])

    # Upright spine front face (y=9..23)
    for y in range(9, 24):
        put_px(img, 14, y, cream[6])
        put_px(img, 15, y, cream[5])
        put_px(img, 16, y, cream[4])
        put_px(img, 17, y, cream[3])

    # Raised bookbinder ribs & small gold title stamp
    for ry in (11, 16, 21):
        put_px(img, 14, ry, cream[6])
        put_px(img, 15, ry, cream[6])
        put_px(img, 16, ry, cream[5])
        put_px(img, 17, ry, cream[4])
        put_px(img, 14, ry + 1, cream[4])
        put_px(img, 15, ry + 1, cream[3])
        put_px(img, 16, ry + 1, cream[3])
        put_px(img, 17, ry + 1, cream[2])

    put_px(img, 15, 13, yel[5])
    put_px(img, 16, 13, yel[4])
    put_px(img, 15, 14, yel[4])
    put_px(img, 16, 14, yel[2])
    hline(img, 13, 18, 24, cream[0])

    # 4. Left Terracotta Fox Statue (facing left, sitting on footboard, upright tail at x=9..12 pinning book)
    # --- Thick upright tail (x=9..12, y=5..23) ---
    put_px(img, 10, 5, clay[0])
    put_px(img, 11, 5, clay[0])

    # Pale clay brush tip (y=6..8)
    put_px(img, 9, 6, clay[0])
    put_px(img, 10, 6, clay[7])
    put_px(img, 11, 6, clay[6])
    put_px(img, 12, 6, clay[0])

    put_px(img, 9, 7, clay[0])
    put_px(img, 10, 7, clay[7])
    put_px(img, 11, 7, clay[6])
    put_px(img, 12, 7, clay[1])

    put_px(img, 9, 8, clay[0])
    put_px(img, 10, 8, clay[7])
    put_px(img, 11, 8, clay[5])
    put_px(img, 12, 8, clay[1])

    # Sculpted plush upright tail shaft (y=9..20)
    for y in range(9, 21):
        put_px(img, 9, y, clay[0] if y < 14 else clay[2])
        put_px(img, 10, y, clay[6] if y in (9, 12, 15, 18) else clay[5])
        put_px(img, 11, y, clay[5] if y in (10, 14) else clay[4])
        put_px(img, 12, y, clay[1] if y % 3 != 0 else clay[0])

    # --- Pointed ears (y=6..8, x=4..7), leaving x=8 open so ears & tail read distinctly ---
    put_px(img, 4, 6, clay[0])
    put_px(img, 6, 6, clay[0])
    put_px(img, 7, 6, clay[0])

    put_px(img, 4, 7, clay[5])
    put_px(img, 5, 7, clay[0])
    put_px(img, 6, 7, clay[6])
    put_px(img, 7, 7, clay[3])  # inner ear hollow

    # --- 3/4 Fox head & pointed snout facing left (y=8..12, x=2..7) ---
    put_px(img, 4, 8, clay[0])
    put_px(img, 5, 8, clay[7])
    put_px(img, 6, 8, clay[6])
    put_px(img, 7, 8, clay[0])

    put_px(img, 3, 9, clay[0])
    put_px(img, 4, 9, clay[6])
    put_px(img, 5, 9, clay[6])
    put_px(img, 6, 9, clay[5])
    put_px(img, 7, 9, clay[0])

    put_px(img, 2, 10, clay[0])  # nose tip
    put_px(img, 3, 10, clay[6])  # lit snout bridge
    put_px(img, 4, 10, clay[5])
    put_px(img, 5, 10, clay[1])  # sculpted closed eye
    put_px(img, 6, 10, clay[5])
    put_px(img, 7, 10, clay[0])

    put_px(img, 2, 11, clay[0])
    put_px(img, 3, 11, clay[7])  # pale clay cheek marking
    put_px(img, 4, 11, clay[7])
    put_px(img, 5, 11, clay[6])
    put_px(img, 6, 11, clay[4])
    put_px(img, 7, 11, clay[0])

    put_px(img, 3, 12, clay[0])
    put_px(img, 4, 12, clay[3])
    put_px(img, 5, 12, clay[6])
    put_px(img, 6, 12, clay[5])
    put_px(img, 7, 12, clay[0])

    # --- Chest ruff, seated torso, hind haunch, and paws (y=13..24) ---
    put_px(img, 3, 13, clay[0])
    put_px(img, 4, 13, clay[7])
    put_px(img, 5, 13, clay[6])
    put_px(img, 6, 13, clay[5])
    put_px(img, 7, 13, clay[4])
    put_px(img, 8, 13, clay[0])

    for y in (14, 15, 16):
        put_px(img, 3, y, clay[0])
        put_px(img, 4, y, clay[7] if y < 16 else clay[6])
        put_px(img, 5, y, clay[6])
        put_px(img, 6, y, clay[5])
        put_px(img, 7, y, clay[4])
        put_px(img, 8, y, clay[2])  # sculpted groove between back and upright tail

    for y in range(17, 21):
        put_px(img, 3, y, clay[0])
        put_px(img, 4, y, clay[6])  # front leg
        put_px(img, 5, y, clay[3])  # leg/haunch crease
        put_px(img, 6, y, clay[5])  # seated hind haunch
        put_px(img, 7, y, clay[4])
        put_px(img, 8, y, clay[3])

    for y in (21, 22):
        put_px(img, 3, y, clay[0])
        put_px(img, 4, y, clay[5])
        put_px(img, 5, y, clay[2])
        put_px(img, 6, y, clay[4])
        put_px(img, 7, y, clay[4])
        put_px(img, 8, y, clay[3])
        put_px(img, 9, y, clay[4])
        put_px(img, 10, y, clay[4])
        put_px(img, 11, y, clay[3])
        put_px(img, 12, y, clay[1])

    # Paws & tail base resting on footboard (y=23..24)
    put_px(img, 2, 23, clay[0])
    put_px(img, 3, 23, clay[6])
    put_px(img, 4, 23, clay[5])
    put_px(img, 5, 23, clay[1])
    put_px(img, 6, 23, clay[5])
    put_px(img, 7, 23, clay[4])
    put_px(img, 8, 23, clay[3])
    put_px(img, 9, 23, clay[3])
    put_px(img, 10, 23, clay[3])
    put_px(img, 11, 23, clay[2])
    put_px(img, 12, 23, clay[0])
    hline(img, 2, 12, 24, clay[0])

    # 5. Right Terracotta Fox Statue (facing right, back-to-back, shaded from top-left!)
    # --- Thick upright tail (x=19..22, y=5..23) pinning right side of book ---
    put_px(img, 20, 5, clay[0])
    put_px(img, 21, 5, clay[0])

    put_px(img, 19, 6, clay[0])
    put_px(img, 20, 6, clay[7])  # top-left lit brush tip
    put_px(img, 21, 6, clay[6])
    put_px(img, 22, 6, clay[0])

    put_px(img, 19, 7, clay[1])
    put_px(img, 20, 7, clay[7])
    put_px(img, 21, 7, clay[5])
    put_px(img, 22, 7, clay[0])

    put_px(img, 19, 8, clay[1])
    put_px(img, 20, 8, clay[6])
    put_px(img, 21, 8, clay[5])
    put_px(img, 22, 8, clay[0])

    for y in range(9, 21):
        put_px(img, 19, y, clay[1] if y % 3 != 0 else clay[0])
        put_px(img, 20, y, clay[6] if y in (9, 13, 17) else clay[5])  # left side catches light
        put_px(img, 21, y, clay[4] if y < 16 else clay[3])  # right side shaded
        put_px(img, 22, y, clay[0] if y < 14 else clay[2])

    # --- Pointed ears (y=6..8, x=24..27), leaving x=23 open gap ---
    put_px(img, 24, 6, clay[0])
    put_px(img, 25, 6, clay[0])
    put_px(img, 27, 6, clay[0])

    put_px(img, 24, 7, clay[5])
    put_px(img, 25, 7, clay[3])
    put_px(img, 26, 7, clay[0])
    put_px(img, 27, 7, clay[4])

    # --- 3/4 Fox head & pointed snout facing right (y=8..12, x=24..29) ---
    put_px(img, 24, 8, clay[0])
    put_px(img, 25, 8, clay[6])
    put_px(img, 26, 8, clay[5])
    put_px(img, 27, 8, clay[0])

    put_px(img, 24, 9, clay[0])
    put_px(img, 25, 9, clay[6])
    put_px(img, 26, 9, clay[5])
    put_px(img, 27, 9, clay[4])
    put_px(img, 28, 9, clay[0])

    put_px(img, 24, 10, clay[0])
    put_px(img, 25, 10, clay[5])
    put_px(img, 26, 10, clay[1])  # sculpted closed eye
    put_px(img, 27, 10, clay[5])
    put_px(img, 28, 10, clay[5])  # snout bridge
    put_px(img, 29, 10, clay[0])  # nose tip

    put_px(img, 24, 11, clay[0])
    put_px(img, 25, 11, clay[5])
    put_px(img, 26, 11, clay[5])
    put_px(img, 27, 11, clay[6])  # pale clay cheek marking
    put_px(img, 28, 11, clay[6])
    put_px(img, 29, 11, clay[0])

    put_px(img, 24, 12, clay[0])
    put_px(img, 25, 12, clay[5])
    put_px(img, 26, 12, clay[4])
    put_px(img, 27, 12, clay[2])
    put_px(img, 28, 12, clay[0])

    # --- Seated torso, chest ruff, hind haunch, and paws (y=13..24) ---
    put_px(img, 23, 13, clay[0])
    put_px(img, 24, 13, clay[5])  # top-left lit shoulder
    put_px(img, 25, 13, clay[5])
    put_px(img, 26, 13, clay[5])
    put_px(img, 27, 13, clay[6])  # pale chest ruff
    put_px(img, 28, 13, clay[0])

    for y in (14, 15, 16):
        put_px(img, 23, y, clay[2])  # groove against upright tail
        put_px(img, 24, y, clay[5])
        put_px(img, 25, y, clay[4])
        put_px(img, 26, y, clay[4])
        put_px(img, 27, y, clay[6] if y < 16 else clay[5])
        put_px(img, 28, y, clay[0])

    for y in range(17, 21):
        put_px(img, 23, y, clay[3])
        put_px(img, 24, y, clay[5])  # top-left lit hind haunch
        put_px(img, 25, y, clay[4])
        put_px(img, 26, y, clay[2])  # haunch/leg crease
        put_px(img, 27, y, clay[4])  # front leg
        put_px(img, 28, y, clay[0])

    for y in (21, 22):
        put_px(img, 19, y, clay[1])
        put_px(img, 20, y, clay[4])
        put_px(img, 21, y, clay[3])
        put_px(img, 22, y, clay[2])
        put_px(img, 23, y, clay[3])
        put_px(img, 24, y, clay[4])
        put_px(img, 25, y, clay[3])
        put_px(img, 26, y, clay[2])
        put_px(img, 27, y, clay[4])
        put_px(img, 28, y, clay[0])

    put_px(img, 19, 23, clay[0])
    put_px(img, 20, 23, clay[3])
    put_px(img, 21, 23, clay[2])
    put_px(img, 22, 23, clay[2])
    put_px(img, 23, 23, clay[2])
    put_px(img, 24, 23, clay[4])
    put_px(img, 25, 23, clay[3])
    put_px(img, 26, 23, clay[1])
    put_px(img, 27, 23, clay[4])
    put_px(img, 28, 23, clay[5])
    put_px(img, 29, 23, clay[0])
    hline(img, 19, 29, 24, clay[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bookbinder-ribbon-waterfall", (32, 32), draw_bookbinder_ribbon_waterfall()),
        ("fa-quarter-circle-corner-shelf", (32, 48), draw_quarter_circle_corner_shelf()),
        ("fa-fox-tail-bookends", (32, 32), draw_fox_tail_bookends()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()