import math
import os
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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: invalid palette RGB {(r, g, b)} at ({x},{y})")


def build_swivel_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    brass = PAL["yellow"]
    blue = PAL["blue"]
    steel = PAL["steel"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the square oak base
    hline(img, 8, 25, 30, shadow[0])
    px(img, 7, 30, shadow[1])
    px(img, 26, 30, shadow[1])
    vline(img, 25, 24, 29, shadow[0])
    vline(img, 26, 25, 29, shadow[1])

    # 2. Square oak base (3/4 top-down top plane y=22..26, front face y=27..29)
    # Outline
    hline(img, 8, 23, 22, wood[0])
    vline(img, 7, 23, 28, wood[0])
    vline(img, 24, 23, 28, wood[0])
    hline(img, 8, 23, 29, wood[0])

    # Top plane of oak base (x=8..23, y=23..26)
    rect(img, 8, 23, 23, 25, wood[4])
    rect(img, 8, 23, 14, 24, wood[5])
    hline(img, 9, 12, 23, wood[6])
    # Subtle wood grain streaks & cast shadow from brass pedestal
    hline(img, 10, 14, 25, wood[3])
    hline(img, 18, 22, 23, wood[3])
    rect(img, 16, 24, 21, 25, wood[2])
    px(img, 22, 25, wood[3])
    # Front bevel lip of oak base at y=26
    hline(img, 8, 13, 26, wood[5])
    hline(img, 14, 19, 26, wood[4])
    hline(img, 20, 23, 26, wood[3])

    # Front vertical face of oak base (y=27..28)
    rect(img, 8, 27, 12, 28, wood[3])
    rect(img, 13, 27, 18, 28, wood[2])
    rect(img, 19, 27, 23, 28, wood[1])
    px(img, 9, 27, wood[4])
    px(img, 10, 28, wood[2])
    px(img, 16, 27, wood[3])

    # Four corner deck bolts on oak base
    px(img, 9, 23, steel[5])
    px(img, 10, 23, wood[3])
    px(img, 22, 23, steel[4])
    px(img, 21, 23, wood[3])
    px(img, 9, 25, steel[4])
    px(img, 10, 25, wood[2])
    px(img, 22, 25, steel[3])
    px(img, 23, 25, wood[2])

    # 3. Single flared brass foot bolted to center of oak base (x=11..20, y=17..25)
    # Flared circular bottom flange (y=22..25)
    hline(img, 13, 18, 25, brass[0])

    px(img, 11, 24, brass[0])
    px(img, 12, 24, brass[0])
    px(img, 13, 24, brass[3])
    px(img, 14, 24, brass[4])
    px(img, 15, 24, brass[0])  # front flange bolt
    px(img, 16, 24, brass[2])
    px(img, 17, 24, brass[1])
    px(img, 18, 24, brass[0])  # right flange bolt
    px(img, 19, 24, brass[0])
    px(img, 20, 24, brass[0])

    px(img, 11, 23, brass[0])
    px(img, 12, 23, brass[1])  # left flange bolt
    px(img, 13, 23, brass[5])
    px(img, 14, 23, brass[5])
    px(img, 15, 23, brass[4])
    px(img, 16, 23, brass[3])
    px(img, 17, 23, brass[2])
    px(img, 18, 23, brass[1])
    px(img, 19, 23, brass[1])
    px(img, 20, 23, brass[0])

    # Tapered neck of flare (y=22)
    px(img, 12, 22, brass[0])
    px(img, 13, 22, brass[3])
    px(img, 14, 22, brass[5])
    px(img, 15, 22, brass[4])
    px(img, 16, 22, brass[3])
    px(img, 17, 22, brass[2])
    px(img, 18, 22, brass[1])
    px(img, 19, 22, brass[0])

    # Pedestal shaft (y=18..21, x=13..18)
    for y in range(18, 22):
        px(img, 13, y, brass[0])
        px(img, 14, y, brass[3])
        px(img, 15, y, brass[5] if y >= 19 else brass[3])
        px(img, 16, y, brass[3] if y >= 19 else brass[2])
        px(img, 17, y, brass[1])
        px(img, 18, y, brass[0])

    # Brass swivel collar ring at y=19
    px(img, 12, 19, brass[0])
    px(img, 13, 19, brass[4])
    px(img, 14, 19, brass[5])
    px(img, 17, 19, brass[2])
    px(img, 18, 19, brass[1])
    px(img, 19, 19, brass[0])

    # Under-seat mounting shadow at y=18
    hline(img, 14, 17, 18, brass[1])
    px(img, 14, 18, brass[2])

    # 4. Blue leather helm chair: low horseshoe back & thick seat cushion
    # Back horseshoe outer curve & top rim (y=2..6)
    hline(img, 9, 22, 2, blue[0])
    hline(img, 7, 8, 3, blue[0])
    hline(img, 9, 15, 3, blue[5])
    hline(img, 16, 22, 3, blue[4])
    hline(img, 23, 24, 3, blue[0])

    px(img, 6, 4, blue[0])
    hline(img, 7, 14, 4, blue[5])
    hline(img, 15, 21, 4, blue[4])
    hline(img, 22, 24, 4, blue[3])
    px(img, 25, 4, blue[0])

    px(img, 5, 5, blue[0])
    hline(img, 6, 9, 5, blue[4])
    px(img, 7, 5, blue[5])
    # Inner front edge of top horseshoe roll
    hline(img, 10, 21, 5, blue[2])
    hline(img, 11, 16, 5, blue[3])
    hline(img, 22, 25, 5, blue[3])
    px(img, 26, 5, blue[0])

    # Inner concave padded wall of low horseshoe backrest (y=6..9, x=9..22)
    for y in range(6, 10):
        for x in range(9, 23):
            # Concave interior catches top-left light on the right-side inner curve
            if x <= 11:
                c = blue[1]
            elif x <= 14:
                c = blue[2]
            elif x <= 19:
                c = blue[3] if y < 9 else blue[2]
            else:
                c = blue[4] if y < 8 else blue[3]
            px(img, x, y, c)
        # Vertical stitched leather pleats inside backrest
        px(img, 12, y, blue[1])
        px(img, 16, y, blue[1] if y >= 8 else blue[2])
        px(img, 19, y, blue[2])

    # Deep crease where backrest meets seat cushion (y=9)
    hline(img, 9, 22, 9, blue[1])
    hline(img, 9, 13, 9, blue[0])

    # Thick seat cushion (top plane y=10..13, thick front bolster face y=14..17)
    for y in range(10, 14):
        for x in range(8, 24):
            if x <= 15 and y <= 12:
                c = blue[4]
            elif x <= 18:
                c = blue[3]
            else:
                c = blue[3] if y <= 11 else blue[2]
            px(img, x, y, c)

    # Top-left plush leather sheen & button tufts on seat cushion
    hline(img, 9, 14, 10, blue[4])
    hline(img, 9, 13, 12, blue[5])
    # Tuft buttons
    px(img, 12, 11, blue[1])
    px(img, 13, 11, blue[5])
    px(img, 19, 11, blue[1])
    px(img, 20, 11, blue[4])

    # Front stitched piping seam of seat cushion (y=13)
    hline(img, 8, 14, 13, blue[5])
    hline(img, 15, 20, 13, blue[4])
    hline(img, 21, 23, 13, blue[3])

    # Thick front vertical face of cushion (y=14..16, bottom outline y=17)
    for x in range(8, 24):
        if x <= 12:
            c_top, c_mid, c_bot = blue[3], blue[3], blue[2]
        elif x <= 18:
            c_top, c_mid, c_bot = blue[3], blue[2], blue[1]
        else:
            c_top, c_mid, c_bot = blue[2], blue[1], blue[1]
        px(img, x, 14, c_top)
        px(img, x, 15, c_mid)
        px(img, x, 16, c_bot)

    # Cushion side & bottom outlines
    vline(img, 7, 15, 16, blue[0])
    vline(img, 24, 15, 16, blue[0])
    hline(img, 8, 23, 17, blue[0])

    # Left horseshoe arm curving forward (x=4..8, y=6..15)
    vline(img, 4, 6, 14, blue[0])
    for y in range(6, 12):
        px(img, 5, y, blue[5])
        px(img, 6, y, blue[5] if y <= 10 else blue[4])
        px(img, 7, y, blue[4])
        px(img, 8, y, blue[1] if y >= 8 else blue[2])
    # Rounded front end-cap of left horseshoe arm (y=12..15)
    px(img, 5, 12, blue[4])
    px(img, 6, 12, blue[5])
    px(img, 7, 12, blue[4])
    px(img, 8, 12, blue[0])

    px(img, 5, 13, blue[3])
    px(img, 6, 13, blue[3])
    px(img, 7, 13, blue[2])
    px(img, 8, 13, blue[0])

    px(img, 5, 14, blue[2])
    px(img, 6, 14, blue[2])
    px(img, 7, 14, blue[1])
    px(img, 8, 14, blue[0])

    hline(img, 5, 7, 15, blue[0])

    # Right horseshoe arm curving forward (x=23..27, y=6..15)
    vline(img, 27, 6, 14, blue[0])
    for y in range(6, 12):
        px(img, 23, y, blue[0] if y >= 8 else blue[1])
        px(img, 24, y, blue[4])
        px(img, 25, y, blue[3])
        px(img, 26, y, blue[2])
    # Rounded front end-cap of right horseshoe arm (y=12..15)
    px(img, 23, 12, blue[0])
    px(img, 24, 12, blue[3])
    px(img, 25, 12, blue[4])
    px(img, 26, 12, blue[2])

    px(img, 23, 13, blue[0])
    px(img, 24, 13, blue[2])
    px(img, 25, 13, blue[2])
    px(img, 26, 13, blue[1])

    px(img, 23, 14, blue[0])
    px(img, 24, 14, blue[1])
    px(img, 25, 14, blue[1])
    px(img, 26, 14, blue[1])

    hline(img, 24, 26, 15, blue[0])

    return img


def draw_iron_can(img, cx, x0, x1, top_cy, bot_cy, ry, paint_ramp):
    steel = PAL["steel"]
    rx = (x1 - x0) / 2.0

    def in_oval(x, y, cy, rad_x, rad_y):
        dx = (x - cx) / (rad_x + 0.35)
        dy = (y - cy) / (rad_y + 0.35)
        return (dx * dx + dy * dy) <= 1.0

    # 1. Cylinder body + bottom oval
    y_min = int(math.floor(top_cy))
    y_max = int(math.ceil(bot_cy + ry + 1))
    body_mask = set()
    for y in range(y_min, y_max + 1):
        for x in range(x0, x1 + 1):
            if y <= bot_cy and x0 <= x <= x1:
                if y >= top_cy or in_oval(x, y, top_cy, rx, ry):
                    body_mask.add((x, y))
            elif y > bot_cy and in_oval(x, y, bot_cy, rx, ry):
                body_mask.add((x, y))

    for (x, y) in body_mask:
        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge:
            px(img, x, y, steel[0])
        else:
            rel = (x - x0) / float(x1 - x0)
            if rel < 0.14:
                c = steel[2]
            elif rel < 0.26:
                c = steel[4]
            elif rel < 0.42:
                c = steel[5]
            elif rel < 0.58:
                c = steel[4]
            elif rel < 0.72:
                c = steel[3]
            elif rel < 0.86:
                c = steel[2]
            else:
                c = steel[1]
            # Bottom rolled chime highlight
            if (x, y + 2) not in body_mask and (x, y + 1) in body_mask:
                c = steel[3] if rel < 0.5 else steel[1]
            px(img, x, y, c)

    # Mid-body stamped reinforcing rib
    mid_cy = int((top_cy + bot_cy) * 0.54)
    for x in range(x0 + 1, x1):
        dx = (x - cx) / (rx + 0.35)
        curve_y = int(round(mid_cy + math.sqrt(max(0.0, 1.0 - dx * dx)) * (ry * 0.65)))
        rel = (x - x0) / float(x1 - x0)
        px(img, x, curve_y, steel[5] if rel < 0.55 else steel[2])
        px(img, x, curve_y + 1, steel[2] if rel < 0.55 else steel[1])

    # 2. Top open oval rim & colorful oval paint surface
    top_mask = set()
    for y in range(int(top_cy - ry - 2), int(top_cy + ry + 3)):
        for x in range(x0, x1 + 1):
            if in_oval(x, y, top_cy, rx, ry):
                top_mask.add((x, y))

    for (x, y) in top_mask:
        is_rim_outline = (
            (x - 1, y) not in top_mask
            or (x + 1, y) not in top_mask
            or (x, y - 1) not in top_mask
            or (x, y + 1) not in top_mask
        )
        if is_rim_outline:
            px(img, x, y, steel[0])
        else:
            # Rolled iron top lip
            is_lip = not in_oval(x, y, top_cy, rx - 1.35, ry - 0.95)
            if is_lip:
                if (x - cx) + (y - top_cy) * 1.5 < 0:
                    px(img, x, y, steel[6] if x < cx else steel[5])
                else:
                    px(img, x, y, steel[4] if x < cx else steel[3])
            else:
                # Inside open can: visible upper back wall vs liquid paint oval
                if not in_oval(x, y, top_cy + 0.85, rx - 1.45, ry - 1.15):
                    px(img, x, y, steel[1] if x < cx else steel[2])
                else:
                    # Glossy paint oval surface
                    rel_x = (x - cx) / max(1.0, rx - 1.5)
                    rel_y = (y - (top_cy + 0.85)) / max(1.0, ry - 1.15)
                    if rel_y < -0.35 or rel_x < -0.65:
                        c = paint_ramp[2]
                    elif rel_x < 0.15 and rel_y < 0.35:
                        c = paint_ramp[4]
                    elif rel_x < 0.45:
                        c = paint_ramp[3]
                    else:
                        c = paint_ramp[2]
                    px(img, x, y, c)

    # Crisp glossy liquid highlight streak on paint surface
    hx = int(round(cx - 2))
    hy = int(round(top_cy + 0.8))
    px(img, hx, hy, paint_ramp[5])
    px(img, hx + 1, hy, paint_ramp[5])
    px(img, hx - 1, hy + 1, paint_ramp[4])


def build_boat_paint_cans():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    steel = PAL["steel"]
    red = PAL["red"]
    blue = PAL["blue"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque contact shadows under cans and leaning lid
    for y in range(24, 31):
        for x in range(3, 31):
            d1 = ((x - 10.0) / 7.5) ** 2 + ((y - 25.0) / 3.2) ** 2
            d2 = ((x - 23.0) / 7.5) ** 2 + ((y - 27.0) / 3.2) ** 2
            d3 = ((x - 14.5) / 6.0) ** 2 + ((y - 28.5) / 2.2) ** 2
            m = min(d1, d2, d3)
            if m <= 0.82:
                px(img, x, y, shadow[0])
            elif m <= 1.05:
                px(img, x, y, shadow[1])

    # 2. Taller back-left open iron can (Red paint, x=2..16, top_cy=5, bot_cy=23)
    draw_iron_can(img, cx=9.0, x0=2, x1=16, top_cy=5.0, bot_cy=23.0, ry=3.0, paint_ramp=red)

    # Left handle ear lug on tall can
    px(img, 1, 7, steel[0])
    px(img, 1, 8, steel[3])
    px(img, 1, 9, steel[0])

    # Thick red paint drips running down the side of Can 1
    # Rim spill lip (x=5..10, y=7..8)
    hline(img, 5, 9, 8, red[3])
    px(img, 5, 8, red[4])
    px(img, 6, 8, red[5])
    px(img, 11, 8, red[3])

    # Long thick red drip (x=5..6, y=9..19)
    for y in range(9, 18):
        px(img, 5, y, red[4] if y < 15 else red[3])
        px(img, 6, y, red[2])
        px(img, 7, y, red[0])  # cast drip shadow on iron
    # Bulbous droplet head at bottom of drip (y=17..19)
    px(img, 5, 17, red[5])
    px(img, 6, 17, red[3])
    px(img, 5, 18, red[4])
    px(img, 6, 18, red[2])
    px(img, 7, 18, red[0])
    px(img, 5, 19, red[0])
    px(img, 6, 19, red[3])
    px(img, 7, 19, red[0])
    px(img, 6, 20, red[0])

    # Medium red drip (x=8..9, y=9..14)
    for y in range(9, 14):
        px(img, 8, y, red[4] if y < 12 else red[3])
        px(img, 9, y, red[2])
    px(img, 8, 13, red[5])
    px(img, 8, 14, red[2])
    px(img, 9, 14, red[0])
    px(img, 8, 15, red[0])

    # Short bead drip on right (x=11, y=9..11)
    px(img, 11, 9, red[3])
    px(img, 11, 10, red[4])
    px(img, 11, 11, red[2])
    px(img, 11, 12, red[0])

    # 3. Shorter front-right open iron can (Blue paint, x=15..29, top_cy=12, bot_cy=25)
    draw_iron_can(img, cx=22.0, x0=15, x1=29, top_cy=12.0, bot_cy=25.0, ry=3.0, paint_ramp=blue)

    # Right handle ear lug on shorter can
    px(img, 30, 14, steel[0])
    px(img, 30, 15, steel[2])
    px(img, 30, 16, steel[0])

    # Thick blue paint drips running down the side of Can 2
    hline(img, 19, 25, 15, blue[3])
    px(img, 20, 15, blue[5])
    px(img, 21, 15, blue[4])
    px(img, 24, 15, blue[4])

    # Heavy thick blue drip (x=20..21, y=16..24)
    for y in range(16, 23):
        px(img, 20, y, blue[4] if y < 21 else blue[3])
        px(img, 21, y, blue[2])
        px(img, 22, y, blue[0])
    px(img, 20, 22, blue[5])
    px(img, 21, 22, blue[3])
    px(img, 20, 23, blue[4])
    px(img, 21, 23, blue[2])
    px(img, 22, 23, blue[0])
    px(img, 20, 24, blue[0])
    px(img, 21, 24, blue[0])

    # Second blue drip on right (x=24..25, y=15..20)
    for y in range(15, 20):
        px(img, 24, y, blue[3])
        px(img, 25, y, blue[2])
        px(img, 26, y, blue[0])
    px(img, 24, 19, blue[4])
    px(img, 24, 20, blue[2])
    px(img, 25, 20, blue[0])
    px(img, 24, 21, blue[0])

    # 4. Round iron lid leaning against the front junction (cx=13.5, cy=24.0, x=8..19, y=19..29)
    # Cast lean-shadow onto cans behind top-right of lid
    for y in range(19, 26):
        for x in range(13, 21):
            d_sh = ((x - 14.5) / 5.5) ** 2 + ((y - 23.8) / 5.1) ** 2
            if d_sh <= 1.0:
                cur = img.getpixel((x, y))
                if cur[3] == 255:
                    px(img, x, y, steel[0])

    lid_cx, lid_cy = 13.5, 24.0
    lid_rx, lid_ry = 5.5, 5.0
    lid_mask = set()
    for y in range(18, 31):
        for x in range(7, 21):
            dx = (x - lid_cx) / (lid_rx + 0.35)
            dy = (y - lid_cy) / (lid_ry + 0.35)
            if dx * dx + dy * dy <= 1.0:
                lid_mask.add((x, y))

    for (x, y) in lid_mask:
        is_outline = (
            (x - 1, y) not in lid_mask
            or (x + 1, y) not in lid_mask
            or (x, y - 1) not in lid_mask
            or (x, y + 1) not in lid_mask
        )
        if is_outline:
            px(img, x, y, steel[0])
        else:
            r_norm = math.sqrt(((x - lid_cx) / lid_rx) ** 2 + ((y - lid_cy) / lid_ry) ** 2)
            diag = (x - lid_cx) + (y - lid_cy)
            if r_norm > 0.72:
                # Outer rolled flange of lid
                px(img, x, y, steel[6] if diag < -1.5 else (steel[4] if diag < 2.0 else steel[2]))
            elif r_norm > 0.50:
                # Concentric friction-fit recessed lid channel
                px(img, x, y, steel[1] if diag < 0.5 else steel[3])
            else:
                # Inner flat center disc
                px(img, x, y, steel[5] if diag < -0.5 else (steel[4] if diag < 2.0 else steel[3]))

    # Small smear of red paint on the leaning lid rim
    px(img, 10, 21, red[4])
    px(img, 11, 20, red[3])
    px(img, 10, 22, red[3])
    px(img, 9, 22, red[2])

    return img


def build_tea_brick_cargo():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    straw = PAL["straw"]
    tea = PAL["foliage"]
    shadow = PAL["ink"]
    cord = PAL["wood"]

    random.seed(42)

    # 1. Define opened straw wrapper silhouette with 4 stiff splayed triangular corners
    wrapper_spans_by_y = {
        1: [(1, 5), (26, 30)],
        2: [(1, 9), (22, 30)],
        3: [(2, 29)],
        4: [(3, 28)],
        5: [(4, 27)],
        6: [(4, 27)],
        7: [(4, 27)],
        8: [(3, 28)],
        9: [(2, 29)],
        10: [(1, 30)],
        11: [(1, 30)],
        12: [(0, 31)],
        13: [(0, 12), (13, 18), (19, 31)],
        14: [(1, 9), (22, 30)],
    }

    wrapper_mask = set()
    for y, spans in wrapper_spans_by_y.items():
        for (x0, x1) in spans:
            for x in range(x0, x1 + 1):
                wrapper_mask.add((x, y))

    # Opaque contact shadow on the quay directly under splayed corners and wrapper edges
    for (x, y) in wrapper_mask:
        if (x, y + 1) not in wrapper_mask and y + 1 < 16:
            px(img, x, y + 1, shadow[0])
        if (x + 1, y + 1) not in wrapper_mask and x + 1 < 32 and y + 1 < 16 and y >= 10:
            px(img, x + 1, y + 1, shadow[0])

    # Render straw wrapper with outline, woven straw texture, fold creases & interior AO
    for (x, y) in sorted(wrapper_mask):
        is_outline = (
            (x - 1, y) not in wrapper_mask
            or (x + 1, y) not in wrapper_mask
            or (x, y - 1) not in wrapper_mask
            or (x, y + 1) not in wrapper_mask
        )
        if is_outline:
            # Keep continuous interior bed at y=13 without cutting internal seams
            if y == 13 and 1 <= x <= 30 and (x, 12) in wrapper_mask:
                if (x, 14) not in wrapper_mask:
                    px(img, x, y, straw[0])
                    continue
            else:
                px(img, x, y, straw[0])
                continue

        # Interior straw weave shading: top-left corners brighter, right corners warm, center bed shaded
        weave = (x + y) % 2
        if 5 <= x <= 25 and 3 <= y <= 12:
            # Recessed bed around heavy tea bricks
            c = straw[2] if weave == 0 else straw[1]
        elif x < 12 and y < 7:
            # Top-left splayed corner
            c = straw[5] if weave == 0 else straw[4]
        elif x < 12 and y >= 7:
            # Bottom-left splayed corner
            c = straw[5] if (weave == 0 and x < 8) else (straw[4] if weave == 0 else straw[3])
        elif x >= 20 and y < 7:
            # Top-right splayed corner
            c = straw[4] if weave == 0 else straw[3]
        else:
            # Bottom-right splayed corner
            c = straw[4] if (weave == 0 and y < 12) else (straw[3] if weave == 0 else straw[2])

        # Stiff diagonal fold creases radiating into the 4 splayed corners
        if (x == y + 2 and x < 7) or (x + y == 15 and x < 7 and y > 8):
            c = straw[2]
        elif (31 - x == y + 2 and x > 24) or ((31 - x) + y == 15 and x > 24 and y > 8):
            c = straw[2]

        px(img, x, y, c)

    # Loose untied binding twine tail across bottom-right splayed flap
    px(img, 25, 11, cord[3])
    px(img, 26, 12, cord[4])
    px(img, 27, 12, cord[3])
    px(img, 28, 13, cord[2])

    # 2. Three dark green bricks of pressed tea (foliage[0..4])
    # --- Brick 1: Back-left, lengthwise (x=6..16, y=1..6) ---
    hline(img, 7, 15, 1, tea[0])
    vline(img, 6, 2, 5, tea[0])
    vline(img, 16, 2, 6, tea[0])

    # Top pressed plane (y=2..4)
    hline(img, 7, 14, 2, tea[4])
    px(img, 15, 2, tea[3])

    px(img, 7, 3, tea[4])
    hline(img, 8, 15, 3, tea[3])
    # Indented tablet division marks
    px(img, 10, 3, tea[2])
    px(img, 13, 3, tea[2])

    hline(img, 7, 15, 4, tea[3])
    px(img, 10, 4, tea[2])
    px(img, 13, 4, tea[2])
    px(img, 15, 4, tea[2])

    # Visible upper front face & right offset corner of Brick 1 (y=5..6)
    hline(img, 7, 11, 5, tea[2])
    hline(img, 12, 15, 5, tea[1])
    px(img, 15, 6, tea[1])
    px(img, 15, 7, tea[0])

    # --- Brick 2: Front-left, lengthwise (x=5..15, y=6..13) ---
    hline(img, 6, 14, 6, tea[0])
    vline(img, 5, 7, 12, tea[0])
    vline(img, 15, 7, 12, tea[0])
    hline(img, 6, 14, 13, tea[0])

    # Top pressed plane (y=7..10)
    hline(img, 6, 13, 7, tea[4])
    px(img, 14, 7, tea[3])

    px(img, 6, 8, tea[4])
    hline(img, 7, 14, 8, tea[3])
    px(img, 9, 8, tea[2])
    px(img, 12, 8, tea[2])

    px(img, 6, 9, tea[4])
    hline(img, 7, 14, 9, tea[3])
    px(img, 9, 9, tea[1])
    px(img, 12, 9, tea[1])

    hline(img, 6, 11, 10, tea[3])
    hline(img, 12, 14, 10, tea[2])

    # Thick vertical front face of Brick 2 (y=11..12)
    hline(img, 6, 10, 11, tea[2])
    hline(img, 11, 14, 11, tea[1])
    px(img, 9, 11, tea[1])

    hline(img, 6, 8, 12, tea[2])
    hline(img, 9, 14, 12, tea[1])

    # --- Brick 3: Right side, turned crosswise / front-to-back (x=17..24, y=2..12) ---
    hline(img, 18, 23, 2, tea[0])
    vline(img, 17, 3, 11, tea[0])
    vline(img, 24, 3, 11, tea[0])
    hline(img, 18, 23, 12, tea[0])

    # Crosswise top pressed plane (y=3..9, x=18..23)
    hline(img, 18, 22, 3, tea[4])
    px(img, 23, 3, tea[3])

    for y in range(4, 10):
        px(img, 18, y, tea[4] if y <= 7 else tea[3])
        for x in range(19, 23):
            px(img, x, y, tea[3])
        px(img, 23, y, tea[2])

    # Crosswise horizontal tablet grooves & stamped center mark
    hline(img, 19, 22, 5, tea[2])
    px(img, 20, 7, tea[1])
    px(img, 21, 7, tea[2])
    hline(img, 19, 22, 8, tea[2])
    hline(img, 20, 23, 9, tea[2])

    # Thick vertical front face of crosswise Brick 3 (y=10..11)
    hline(img, 18, 20, 10, tea[2])
    hline(img, 21, 23, 10, tea[1])
    hline(img, 18, 19, 11, tea[2])
    hline(img, 20, 23, 11, tea[1])

    # Ambient contact shadow on straw wrapper right in front of Brick 3
    hline(img, 18, 23, 13, straw[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-swivel-seat", (32, 32), build_swivel_seat()),
        ("fa-harbor-boat-paint-cans", (32, 32), build_boat_paint_cans()),
        ("fa-harbor-tea-brick-cargo", (32, 16), build_tea_brick_cargo()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()