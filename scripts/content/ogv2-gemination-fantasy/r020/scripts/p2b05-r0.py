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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_shuffleboard():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    C = PAL["cedar"]
    DW = PAL["darkwood"]
    R = PAL["red"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    AS = PAL["asphalt"]

    # 1. Opaque soft contact shadows under both trestles
    for cx in (10, 34):
        hline(img, cx - 6, cx + 6, 29, AS[1])
        hline(img, cx - 5, cx + 5, 30, AS[1])
        hline(img, cx - 5, cx + 5, 28, AS[1])
        hline(img, cx - 4, cx + 4, 29, AS[0])
        hline(img, cx - 2, cx + 1, 27, AS[0])

    # 2. Recessed back trestle posts (3/4 depth)
    for bx in (8, 32):
        vline(img, bx, 18, 26, W[0])
        vline(img, bx + 1, 18, 25, W[2])
        vline(img, bx + 2, 18, 25, W[1])
        vline(img, bx + 3, 18, 26, W[0])
        hline(img, bx, bx + 3, 26, W[0])

    # 3. Longitudinal oak stretcher beam connecting the two trestles
    hline(img, 12, 33, 22, W[0])
    hline(img, 12, 33, 23, W[3])
    hline(img, 15, 25, 23, W[4])
    hline(img, 12, 14, 23, W[1])
    hline(img, 31, 33, 23, W[1])
    hline(img, 12, 33, 24, W[0])

    # 4. Front A-frame oak trestles
    def draw_trestle(cx, shade_shift=0):
        hi = W[max(2, 5 - shade_shift)]
        mid = W[max(1, 3 - shade_shift)]
        lo = W[max(1, 2 - shade_shift)]
        # Horizontal brace
        hline(img, cx - 4, cx + 4, 23, W[0])
        hline(img, cx - 4, cx + 4, 24, mid)
        hline(img, cx - 3, cx + 1, 24, hi)
        hline(img, cx - 4, cx + 4, 25, W[0])
        # Left splayed leg
        for y in range(18, 30):
            dx = (y - 18) // 4
            lx = cx - 4 - dx
            px(img, lx, y, W[0])
            px(img, lx + 1, y, W[1] if y < 20 else hi)
            px(img, lx + 2, y, W[1] if y < 20 else mid)
            px(img, lx + 3, y, W[0])
        hline(img, cx - 6, cx - 3, 29, W[0])
        # Right splayed leg
        for y in range(18, 30):
            dx = (y - 18) // 4
            rx = cx + 1 + dx
            px(img, rx, y, W[0])
            px(img, rx + 1, y, W[1] if y < 20 else mid)
            px(img, rx + 2, y, W[1] if y < 20 else lo)
            px(img, rx + 3, y, W[0])
        hline(img, cx + 3, cx + 6, 29, W[0])

    draw_trestle(10, shade_shift=0)
    draw_trestle(34, shade_shift=1)

    # 5. Shuffleboard cabinet top plane (y = 4..13)
    hline(img, 2, 45, 4, W[0])
    px(img, 1, 5, W[0])
    px(img, 46, 5, W[0])

    # Back oak rail top
    hline(img, 2, 24, 5, W[5])
    hline(img, 5, 16, 5, W[6])
    hline(img, 25, 45, 5, W[4])

    # Left & right outer oak end rails
    vline(img, 1, 5, 17, W[0])
    vline(img, 2, 5, 13, W[6])
    vline(img, 3, 5, 13, W[4])
    vline(img, 4, 6, 12, DW[1])  # left end gutter

    vline(img, 44, 6, 13, W[4])
    vline(img, 45, 5, 13, W[3])
    vline(img, 46, 5, 19, W[0])

    # Waxed laminated playing deck (x = 5..34, y = 6..12)
    hline(img, 5, 34, 6, DW[1])  # back gutter
    strip_shades = [C[5], C[6], C[5], C[5], C[4]]
    for idx, y in enumerate(range(7, 12)):
        hline(img, 5, 34, y, strip_shades[idx])

    # Waxed highlights & fine plank grain
    hline(img, 6, 17, 7, C[6])
    hline(img, 7, 12, 8, CR[5])
    hline(img, 18, 22, 8, CR[5])
    hline(img, 14, 19, 9, C[4])
    hline(img, 28, 32, 9, C[4])
    hline(img, 9, 15, 10, C[6])
    hline(img, 22, 26, 10, C[6])

    # Shuffleboard foul & scoring lines on the waxed top
    for sx in (20, 29, 32):
        vline(img, sx, 7, 11, C[2])
    px(img, 31, 8, C[3])
    px(img, 31, 10, C[3])

    # Right cliff edge of the waxed playing slab before dropping into trough
    vline(img, 34, 7, 10, C[6])
    px(img, 34, 11, C[4])
    hline(img, 4, 34, 12, DW[1])  # front gutter

    # Deep catching trough at the right/near scoring end (x = 35..43, y = 6..12)
    vline(img, 35, 7, 10, W[3])  # exposed vertical end thickness of playing slab
    px(img, 35, 11, W[2])
    px(img, 35, 12, DW[0])
    vline(img, 36, 7, 12, DW[0])  # drop-off cast shadow

    # Interior back oak wall of the deep trough
    hline(img, 36, 43, 6, DW[1])
    hline(img, 37, 41, 7, W[3])
    hline(img, 42, 43, 7, W[2])
    hline(img, 37, 41, 8, W[2])
    hline(img, 42, 43, 8, W[1])

    # Deep sunken trough floor
    hline(img, 37, 43, 9, DW[1])
    hline(img, 37, 43, 10, DW[2])
    hline(img, 38, 41, 10, W[1])
    hline(img, 37, 43, 11, DW[1])
    hline(img, 36, 43, 12, DW[0])

    # Front oak rail top bevel
    hline(img, 2, 23, 13, W[6])
    hline(img, 24, 35, 13, W[5])
    hline(img, 36, 45, 13, W[4])

    # 6. Front oak cabinet apron (y = 14..18) + deeper catching trough box (x = 35..46, y = 14..20)
    hline(img, 2, 34, 14, W[3])
    hline(img, 2, 34, 15, W[4])
    hline(img, 4, 15, 15, W[5])
    hline(img, 21, 28, 15, W[5])
    hline(img, 2, 34, 16, W[3])
    hline(img, 8, 17, 16, W[4])
    hline(img, 18, 21, 16, W[2])
    hline(img, 30, 33, 16, W[2])
    hline(img, 2, 34, 17, W[2])
    hline(img, 2, 34, 18, W[0])

    # Steel hardware bolts on oak apron
    px(img, 6, 15, ST[5])
    px(img, 6, 16, ST[2])
    px(img, 31, 15, ST[4])
    px(img, 31, 16, ST[1])

    # Deeper exterior trough box on right end (y = 14..20)
    vline(img, 35, 14, 18, W[1])
    px(img, 35, 19, W[0])
    hline(img, 36, 45, 14, W[2])
    hline(img, 36, 45, 15, W[3])
    hline(img, 36, 40, 15, W[4])
    hline(img, 36, 41, 16, W[3])
    hline(img, 42, 45, 16, W[2])
    hline(img, 36, 45, 17, W[2])
    hline(img, 38, 43, 17, W[1])
    hline(img, 36, 45, 18, W[2])
    hline(img, 36, 45, 19, W[1])
    hline(img, 35, 45, 20, W[0])

    # 7. Two chunky red pucks (6x5 px 3D cylinders) on the waxed top
    def draw_puck(x0, y0):
        # Cast shadow on waxed top
        px(img, x0 + 6, y0 + 2, C[2])
        px(img, x0 + 6, y0 + 3, C[1])
        for sx in range(x0 + 2, x0 + 6):
            if y0 + 5 <= 11:
                px(img, sx, y0 + 5, C[2])
        # Outline
        hline(img, x0 + 1, x0 + 4, y0, R[0])
        hline(img, x0 + 1, x0 + 4, y0 + 4, R[0])
        vline(img, x0, y0 + 1, y0 + 3, R[0])
        vline(img, x0 + 5, y0 + 1, y0 + 3, R[0])
        # Top disc face (bright red + shiny cap glint)
        px(img, x0 + 1, y0 + 1, R[5])
        px(img, x0 + 2, y0 + 1, R[5])
        px(img, x0 + 3, y0 + 1, CR[5])
        px(img, x0 + 4, y0 + 1, R[4])
        px(img, x0 + 1, y0 + 2, R[4])
        px(img, x0 + 2, y0 + 2, R[4])
        px(img, x0 + 3, y0 + 2, R[3])
        px(img, x0 + 4, y0 + 2, R[2])
        # Chunky vertical cylinder rim
        px(img, x0 + 1, y0 + 3, R[2])
        px(img, x0 + 2, y0 + 3, R[2])
        px(img, x0 + 3, y0 + 3, R[1])
        px(img, x0 + 4, y0 + 3, R[1])

    draw_puck(10, 6)
    draw_puck(22, 7)

    return img


def draw_skittle_set():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CR = PAL["cream"]
    R = PAL["red"]
    GR = PAL["green"]
    AS = PAL["asphalt"]

    # 1. Opaque soft contact shadows under triangle of skittles & bowling ball
    for scx, sy in ((8, 20), (21, 20)):
        hline(img, scx - 4, scx + 4, sy, AS[1])
        hline(img, scx - 3, scx + 3, sy + 1, AS[1])
        hline(img, scx - 3, scx + 3, sy, AS[0])

    hline(img, 8, 28, 28, AS[1])
    hline(img, 9, 27, 29, AS[1])
    hline(img, 10, 16, 30, AS[1])
    hline(img, 19, 25, 30, AS[1])
    hline(img, 9, 27, 28, AS[0])
    hline(img, 10, 26, 27, AS[0])

    # 2. Stout cream wooden skittle drawer (9px wide, curved 3/4 red neck band)
    def draw_skittle(cx, top_y, extra_belly=False):
        rows = [
            # dy=0..4: rounded knob head with bright top-left plane
            (-1, [CR[0], CR[0], CR[0]]),
            (-2, [CR[0], CR[6], CR[6], CR[5], CR[0]]),
            (-3, [CR[0], CR[6], CR[6], CR[5], CR[4], CR[3], CR[0]]),
            (-3, [CR[0], CR[5], CR[5], CR[4], CR[3], CR[2], CR[0]]),
            (-2, [CR[0], CR[4], CR[3], CR[2], CR[0]]),
            # dy=5..8: 3/4 curved red neck band (dipping 1px forward in center)
            (-2, [R[0], R[5], CR[2], R[2], R[0]]),
            (-2, [R[0], R[5], R[4], R[2], R[0]]),
            (-3, [R[0], R[5], R[4], R[3], R[2], R[1], R[0]]),
            (-3, [CR[0], CR[5], R[3], R[2], R[1], CR[3], CR[0]]),
            # dy=9..11: broad upward-facing lit shoulder of stout skittle
            (-4, [CR[0], CR[6], CR[6], CR[5], CR[5], CR[4], CR[3], CR[2], CR[0]]),
            (-4, [CR[0], CR[6], CR[6], CR[5], CR[4], CR[4], CR[3], CR[2], CR[0]]),
            (-4, [CR[0], CR[5], CR[5], CR[4], CR[4], CR[3], CR[2], CR[1], CR[0]]),
            # Belly rows
            (-4, [CR[0], CR[5], CR[4], CR[4], CR[3], CR[3], CR[2], CR[1], CR[0]]),
            (-4, [CR[0], CR[4], CR[5], CR[4], CR[3], CR[2], CR[2], CR[1], CR[0]]),
            (-4, [CR[0], CR[4], CR[4], CR[3], CR[3], CR[2], CR[1], CR[1], CR[0]]),
        ]
        if extra_belly:
            rows.append(
                (-4, [CR[0], CR[4], CR[4], CR[3], CR[3], CR[2], CR[1], CR[1], CR[0]])
            )
        rows.extend([
            (-4, [CR[0], CR[3], CR[3], CR[3], CR[2], CR[2], CR[1], CR[1], CR[0]]),
            (-3, [CR[0], CR[3], CR[2], CR[2], CR[1], CR[1], CR[0]]),
            (-2, [CR[0], CR[0], CR[0], CR[0], CR[0]]),
        ])

        for dy, (start_dx, cols) in enumerate(rows):
            y = top_y + dy
            for i, col in enumerate(cols):
                px(img, cx + start_dx + i, y, col)

    # Back pair + front pin in triangle
    draw_skittle(8, 2, extra_belly=False)
    draw_skittle(21, 2, extra_belly=False)
    draw_skittle(13, 8, extra_belly=True)

    # Contact occlusion on front pin right belly where ball nestles
    for oy in range(20, 26):
        px(img, 16, oy, CR[1])

    # 3. Dark green bowling ball (11x11 sphere) nestled against the front pin
    bcx, bcy = 22, 23
    in_ball = set()
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            if dx * dx + dy * dy <= 29:
                in_ball.add((dx, dy))

    for dx, dy in in_ball:
        is_edge = any(
            (dx + ndx, dy + ndy) not in in_ball
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            col = GR[0]
        else:
            dist = math.hypot(dx + 1.8, dy + 2.0)
            if dist < 1.1:
                col = GR[5]
            elif dist < 2.2:
                col = GR[4]
            elif dist < 3.6:
                col = GR[3]
            elif dist < 5.1:
                col = GR[2]
            else:
                col = GR[1]
        px(img, bcx + dx, bcy + dy, col)

    # Three finger holes on upper-front hemisphere of bowling ball
    px(img, 23, 20, GR[0])
    px(img, 23, 21, GR[3])
    px(img, 25, 21, GR[0])
    px(img, 25, 22, GR[2])
    px(img, 22, 22, GR[0])
    px(img, 22, 23, GR[3])

    return img


def draw_accordion():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    K = PAL["kuro"]
    R = PAL["red"]
    CR = PAL["cream"]
    ST = PAL["steel"]
    AS = PAL["asphalt"]

    # 1. Opaque contact shadows under the two grounded black end blocks
    hline(img, 2, 9, 28, AS[1])
    hline(img, 3, 8, 28, AS[0])
    hline(img, 3, 8, 29, AS[1])

    hline(img, 18, 29, 28, AS[1])
    hline(img, 19, 28, 28, AS[0])
    hline(img, 19, 28, 29, AS[1])

    # Subtle ground shadow beneath the arched half-open bellows (leaving gap at y=26..27)
    hline(img, 10, 17, 28, AS[1])

    # 2. Half-open arched red zigzag bellows across the top & middle (x = 8..19)
    pleats = [
        (8, 5),   # outer-left pleat
        (11, 4),  # arched center-left pleat (1px higher)
        (14, 4),  # arched center-right pleat (1px higher)
        (17, 5),  # outer-right pleat
    ]
    for x0, ty in pleats:
        bot_y = 24 if ty == 4 else 25
        ridge_y = ty + 7

        # Sawtooth zigzag top outline
        px(img, x0, ty + 1, R[0])
        px(img, x0 + 1, ty, R[0])
        px(img, x0 + 2, ty + 1, R[0])

        # 3D top plane facets of the red zigzag bellows
        for y in range(ty + 2, ridge_y):
            px(img, x0, y, R[5] if y < ty + 5 else R[4])
            px(img, x0 + 2, y, R[2] if y < ty + 5 else R[1])
        for y in range(ty + 1, ridge_y + 1):
            px(img, x0 + 1, y, R[5] if y < ty + 5 else R[4])

        # Zigzag front ridge with steel corner protector tabs
        px(img, x0, ridge_y, R[3])
        px(img, x0 + 1, ridge_y + 1, ST[5])
        px(img, x0 + 2, ridge_y, R[0])

        # Front vertical pleated concertina face with horizontal fold ribs
        for y in range(ridge_y + 1, bot_y):
            rib = ((y - ridge_y) % 3 == 0)
            px(img, x0, y, R[4] if rib else R[3])
            if y > ridge_y + 1:
                px(img, x0 + 1, y, ST[4] if rib else R[4])
            px(img, x0 + 2, y, R[0] if rib else R[1])

        # Zigzag bottom edge (suspended above ground level y=27)
        px(img, x0, bot_y, R[0])
        px(img, x0 + 1, bot_y, R[2])
        px(img, x0 + 1, min(25, bot_y + 1), R[0])
        px(img, x0 + 2, bot_y - 1, R[0])

    # 3. Left black end block (bass casing resting on floor at y=27, x=2..8)
    hline(img, 3, 7, 5, K[0])
    px(img, 2, 6, K[0])
    px(img, 8, 6, K[0])

    # Top plane of left black block (y = 6..12)
    rect(img, 3, 6, 7, 11, K[3])
    hline(img, 3, 5, 6, K[5])
    hline(img, 3, 6, 7, K[4])
    hline(img, 3, 5, 8, K[4])
    hline(img, 3, 5, 12, K[5])
    hline(img, 6, 7, 12, K[4])

    # Front face of left black block (y = 13..27)
    vline(img, 2, 6, 26, K[0])
    vline(img, 8, 7, 26, K[0])
    hline(img, 2, 8, 27, K[0])
    rect(img, 3, 13, 7, 19, K[2])
    rect(img, 3, 20, 7, 26, K[1])
    vline(img, 3, 13, 26, K[3])

    # Metal bellows clasps & small bass buttons
    px(img, 8, 12, ST[4])
    px(img, 8, 24, ST[3])
    for by in (15, 18, 21):
        px(img, 4, by, CR[5])
        px(img, 6, by + 1, CR[4])

    # 4. Right black end block + forward-facing wide ivory keys (x=19..29, y=5..27)
    hline(img, 20, 27, 5, K[0])
    px(img, 19, 6, K[0])
    px(img, 28, 6, K[0])
    vline(img, 29, 7, 12, K[0])
    vline(img, 19, 6, 26, K[0])
    hline(img, 19, 29, 27, K[0])

    # Glossy black top plane of right treble block (y = 6..12)
    rect(img, 20, 6, 28, 11, K[3])
    hline(img, 20, 23, 6, K[5])
    hline(img, 20, 24, 7, K[4])
    hline(img, 20, 23, 8, K[4])
    vline(img, 28, 7, 11, K[2])
    hline(img, 20, 22, 11, K[4])
    hline(img, 22, 28, 12, K[4])

    # Perforated silver/black treble grille strip (x = 20..21, y = 12..26)
    rect(img, 20, 12, 21, 26, K[1])
    for gy in (14, 15, 18, 19, 22, 23):
        px(img, 20, gy, ST[4])
        px(img, 21, gy, K[0])
    px(img, 19, 12, ST[4])
    px(img, 19, 24, ST[3])

    # Short row of 5 wide ivory keys facing forward (x = 22..29, y = 13..26)
    key_ys = [13, 16, 19, 22, 25]
    for ky in key_ys:
        # Upper lit row of wide ivory key
        px(img, 22, ky, CR[5])
        hline(img, 23, 26, ky, CR[6])
        px(img, 27, ky, CR[5])
        px(img, 28, ky, CR[4])
        px(img, 29, ky, CR[0])
        # Lower bevel row of wide ivory key
        hline(img, 22, 24, ky + 1, CR[5])
        hline(img, 25, 27, ky + 1, CR[4])
        px(img, 28, ky + 1, CR[3])
        px(img, 29, ky + 1, CR[0])

    # Key gaps & raised black sharp accidentals (authentic 2-gap-1 piano grouping)
    for sy in (15, 18, 24):
        px(img, 22, sy, K[3])
        px(img, 23, sy, K[2])
        px(img, 24, sy, K[1])
        px(img, 25, sy, K[0])
        hline(img, 26, 29, sy, CR[0])

    # Natural key separator between 3rd and 4th wide ivory key
    px(img, 22, 21, K[1])
    hline(img, 23, 29, 21, CR[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-shuffleboard", (48, 32), draw_shuffleboard()),
        ("fa-skittle-set", (32, 32), draw_skittle_set()),
        ("fa-accordion", (32, 32), draw_accordion()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()