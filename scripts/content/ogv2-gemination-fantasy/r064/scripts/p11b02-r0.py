import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def px(img, x, y, color_hex):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hline(img, x1, x2, y, color_hex):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color_hex)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_far_wheel(img, cx, cy):
    st = PALETTE["steel"]
    # Spokes first (open gaps around them)
    for dy in (-1, -2, -3):
        px(img, cx, cy + dy, st[3])
    for d in (1, 2):
        px(img, cx - d, cy - d, st[3])
        px(img, cx + d, cy - d, st[2])
    for dx in (-3, -2, -1, 1, 2, 3):
        px(img, cx + dx, cy, st[3])
    # Outer rim r=4
    for dx in (-1, 0, 1):
        px(img, cx + dx, cy - 4, st[1])
    for dx in (-3, -2):
        px(img, cx + dx, cy - 3, st[1])
    for dx in (2, 3):
        px(img, cx + dx, cy - 3, st[0])
    px(img, cx - 3, cy - 2, st[1])
    px(img, cx + 3, cy - 2, st[0])
    for dy in (-1, 0, 1):
        px(img, cx - 4, cy + dy, st[1])
        px(img, cx + 4, cy + dy, st[0])
    # Inner top highlight & hub
    px(img, cx - 1, cy - 3, st[4])
    px(img, cx, cy - 3, st[4])
    px(img, cx, cy, st[5])


def draw_near_wheel(img, cx, cy):
    st = PALETTE["steel"]
    # Spokes (5 visible spokes above snow line)
    for dy in (-1, -2, -3, -4):
        px(img, cx, cy + dy, st[4])
    for d in (1, 2, 3):
        px(img, cx - d, cy - d, st[5] if d < 3 else st[4])
        px(img, cx + d, cy - d, st[4] if d < 3 else st[3])
    for dx in (-4, -3, -2, -1):
        px(img, cx + dx, cy, st[4])
    for dx in (1, 2, 3, 4):
        px(img, cx + dx, cy, st[3])
    # Inner metallic rim sheen
    px(img, cx - 2, cy - 4, st[5])
    px(img, cx - 1, cy - 4, st[5])
    px(img, cx + 1, cy - 4, st[3])
    px(img, cx + 2, cy - 4, st[3])
    px(img, cx - 3, cy - 3, st[5])
    px(img, cx + 3, cy - 3, st[3])
    px(img, cx - 4, cy - 2, st[4])
    # Outer tire outline r=5
    for dx in (-2, -1, 0, 1, 2):
        px(img, cx + dx, cy - 5, st[0])
    px(img, cx - 3, cy - 4, st[0])
    px(img, cx + 3, cy - 4, st[0])
    px(img, cx - 4, cy - 3, st[0])
    px(img, cx + 4, cy - 3, st[0])
    for dy in (-2, -1, 0, 1):
        px(img, cx - 5, cy + dy, st[0])
        px(img, cx + 5, cy + dy, st[0])
    # Hubcap at snow level
    px(img, cx - 1, cy, st[5])
    px(img, cx, cy - 1, st[5])
    px(img, cx + 1, cy, st[1])
    px(img, cx, cy + 1, st[1])
    px(img, cx, cy, st[6])


def build_snowbound_wicker_pram():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    st = PALETTE["steel"]
    cw = PALETTE["coolwhite"]
    wh = PALETTE["white"]
    cr = PALETTE["cream"]
    cd = PALETTE["cedar"]
    br = PALETTE["brick"]
    rt = PALETTE["rooftile"]
    pk = PALETTE["pink"]

    # 1. Rear snow horizon and contact shadow basin under pram
    hline(img, 5, 9, 24, cw[1])
    hline(img, 42, 45, 24, cw[1])
    hline(img, 4, 12, 25, cw[5])
    hline(img, 40, 45, 25, cw[4])
    for y in range(24, 28):
        hline(img, 11, 41, y, cw[2])
    # Deeper cast shadow directly beneath pram chassis
    hline(img, 14, 38, 25, cw[1])
    hline(img, 15, 39, 26, cw[1])
    hline(img, 20, 36, 27, cw[1])

    # 2. Far wheels (back-left and front-right far side in 3/4 view)
    draw_far_wheel(img, 14, 24)
    draw_far_wheel(img, 33, 24)

    # Snow lapping up to far wheel hubs (y=24..25)
    hline(img, 9, 17, 25, cw[4])
    hline(img, 11, 16, 25, cw[1])
    hline(img, 28, 36, 25, cw[2])
    hline(img, 30, 35, 25, cw[1])

    # 3. Undercarriage chassis bar & curved steel C-springs
    hline(img, 18, 35, 22, st[1])
    hline(img, 21, 32, 21, st[3])
    # Rear C-spring
    for x, y, c in [
        (16, 20, st[2]), (15, 21, st[4]), (15, 22, st[3]),
        (16, 23, st[4]), (17, 24, st[3]), (18, 25, st[2]),
        (16, 21, st[0]), (16, 22, st[0]), (17, 23, st[0]),
    ]:
        px(img, x, y, c)
    # Front C-spring
    for x, y, c in [
        (36, 20, st[2]), (37, 21, st[4]), (38, 22, st[3]),
        (37, 23, st[3]), (36, 24, st[2]), (37, 25, st[2]),
        (36, 21, st[0]), (37, 22, st[0]), (36, 23, st[0]),
    ]:
        px(img, x, y, c)

    # 4. Long push handle (dual parallel 3/4 bars + turned cream grip)
    # Far handle bar
    for i in range(8):
        hx, hy = 6 + i, 5 + i
        px(img, hx, hy, st[3])
        px(img, hx, hy + 1, st[1])
    # Near handle bar curving smoothly into rear chassis
    near_pts = [
        (3, 7), (4, 8), (5, 9), (6, 10), (7, 11), (8, 12),
        (9, 13), (10, 14), (11, 15), (12, 16), (13, 17), (14, 18), (15, 19),
    ]
    for idx, (hx, hy) in enumerate(near_pts):
        px(img, hx, hy, st[5] if idx < 7 else st[4])
        px(img, hx, hy + 1, st[0])
    px(img, 16, 19, st[3])
    px(img, 16, 20, st[0])

    # Turned cream crossbar grip connecting (6, 4) to (2, 6)
    for x, y, c in [
        (6, 3, cr[0]), (7, 4, cr[0]), (5, 3, cr[1]),
        (6, 4, cr[6]), (5, 4, cr[6]), (4, 4, cr[1]),
        (5, 5, cr[4]), (4, 5, cr[6]), (3, 5, cr[5]), (2, 5, cr[1]),
        (4, 6, cr[2]), (3, 6, cr[5]), (2, 6, cr[6]), (1, 6, cr[0]),
        (3, 7, cr[0]), (2, 7, cr[0]),
    ]:
        px(img, x, y, c)

    # 5. Far arch of folded burgundy hood behind rear basket rim
    hline(img, 15, 20, 3, br[0])
    hline(img, 14, 21, 4, pk[2])
    px(img, 14, 4, br[0])
    px(img, 21, 4, br[0])
    hline(img, 13, 22, 5, br[3])
    px(img, 13, 5, br[0])
    px(img, 22, 5, br[0])
    hline(img, 13, 22, 6, rt[2])
    px(img, 22, 6, br[0])
    hline(img, 14, 22, 7, br[1])

    # 6. Deep wicker basket & empty cream-lined interior (visible from 3/4 above)
    # Far rolled cream rim (y=7..8)
    hline(img, 20, 35, 7, cr[1])
    hline(img, 36, 40, 7, cr[0])
    hline(img, 19, 32, 8, cr[6])
    hline(img, 33, 39, 8, cr[5])
    px(img, 40, 8, cr[3])
    px(img, 41, 8, cr[0])

    # Hollow empty cream-lined interior cavity (y=9..13)
    hline(img, 19, 23, 9, cr[1])
    hline(img, 24, 39, 9, cr[2])
    px(img, 40, 9, cr[4])
    px(img, 41, 9, cr[5])
    px(img, 42, 9, cr[0])

    for y in (10, 11):
        hline(img, 19, 22, y, cr[1] if y == 10 else cr[2])
        hline(img, 23, 39, y, cr[4])
        # Quilted vertical lining pleats inside far wall
        for qx in (26, 30, 34, 38):
            px(img, qx, y, cr[2])
        px(img, 40, y, cr[3])
        px(img, 41, y, cr[5])
        px(img, 42, y, cr[0])

    # Empty bottom cream mattress pad visible inside basket
    hline(img, 20, 23, 12, cr[2])
    hline(img, 24, 38, 12, cr[3])
    px(img, 39, 12, cr[4])
    px(img, 40, 12, cr[5])
    px(img, 41, 12, cr[6])
    px(img, 42, 12, cr[0])

    hline(img, 21, 24, 13, cr[3])
    hline(img, 25, 37, 13, cr[5])
    hline(img, 38, 41, 13, cr[6])
    px(img, 42, 13, cr[4])
    px(img, 43, 13, cd[0])

    # Near rolled cream bolster & scalloped cuff (y=13..15)
    hline(img, 18, 22, 13, cr[6])
    hline(img, 18, 34, 14, cr[6])
    hline(img, 35, 41, 14, cr[5])
    px(img, 42, 14, cr[3])
    px(img, 43, 14, cd[0])

    for x in range(18, 42):
        px(img, x, 15, cr[4] if x % 2 == 0 else cr[3])
    px(img, 17, 15, cr[2])
    px(img, 42, 15, cd[3])
    px(img, 43, 15, cd[0])

    # Woven wicker side body (y=15..20) - strictly golden-brown cedar, no red decorations
    wicker_rows = {
        16: (15, 42),
        17: (15, 42),
        18: (16, 41),
        19: (17, 39),
        20: (19, 37),
    }
    for y, (x_left, x_right) in wicker_rows.items():
        if y == 20:
            hline(img, x_left, x_right, y, cd[0])
            continue
        for x in range(x_left, x_right + 1):
            if x == x_left:
                px(img, x, y, cd[1] if y < 18 else cd[0])
            elif x == x_right:
                px(img, x, y, cd[0])
            elif y == 16:
                # Braided top wicker trim directly below cream cuff
                if x < 20:
                    px(img, x, y, cr[1])
                elif x < 34:
                    px(img, x, y, cd[6] if x % 2 == 0 else cd[4])
                else:
                    px(img, x, y, cd[4] if x % 2 == 0 else cd[2])
            else:
                # Checkerboard woven wicker texture shaded from top-left to bottom-right
                even = (x + y) % 2 == 0
                if x < 26:
                    c = (cd[6] if even else cd[4]) if y == 17 else (cd[5] if even else cd[3])
                elif x <= 34:
                    c = (cd[5] if even else cd[3]) if y < 19 else (cd[4] if even else cd[2])
                else:
                    c = (cd[4] if even else cd[2]) if y < 19 else (cd[2] if even else cd[1])
                px(img, x, y, c)
    # Subtle shadow crease under cream cuff
    for x in range(20, 41, 2):
        px(img, x, 16, cr[1] if x < 34 else cd[2])

    # 7. Near side of folded burgundy hood at rear of basket (3 accordion pleats)
    # Fold 1 (top-back diagonal pleat)
    for x, y, c in [
        (12, 5, br[0]), (13, 5, pk[2]), (14, 5, pk[2]),
        (11, 6, br[0]), (12, 6, pk[2]), (13, 6, pk[2]), (14, 6, br[3]), (15, 6, br[3]), (16, 6, br[0]),
        (11, 7, br[0]), (12, 7, br[3]), (13, 7, br[3]), (14, 7, rt[2]), (15, 7, br[3]), (16, 7, br[3]), (17, 7, br[0]),
        (12, 8, br[1]), (13, 8, br[1]), (14, 8, br[1]), (15, 8, rt[2]), (16, 8, rt[2]), (17, 8, br[3]), (18, 8, br[0]),
        (15, 9, br[1]), (16, 9, br[1]), (17, 9, rt[2]), (18, 9, rt[2]), (19, 9, br[0]),
        (17, 10, br[1]), (18, 10, rt[2]), (19, 10, br[0]),
    ]:
        px(img, x, y, c)

    # Fold 2 (middle diagonal pleat)
    for x, y, c in [
        (10, 8, br[0]), (11, 8, pk[2]),
        (10, 9, br[0]), (11, 9, br[3]), (12, 9, pk[2]), (13, 9, br[3]), (14, 9, br[3]),
        (10, 10, br[0]), (11, 10, rt[2]), (12, 10, br[3]), (13, 10, rt[2]), (14, 10, rt[2]), (15, 10, br[3]), (16, 10, rt[2]),
        (11, 11, br[1]), (12, 11, br[1]), (13, 11, br[1]), (14, 11, rt[1]), (15, 11, rt[2]), (16, 11, rt[2]), (17, 11, rt[2]), (18, 11, br[1]), (19, 11, br[0]),
    ]:
        px(img, x, y, c)

    # Fold 3 (lower pleat resting on rear basket rim)
    for x, y, c in [
        (11, 12, br[0]), (12, 12, br[3]), (13, 12, rt[2]), (14, 12, rt[2]), (15, 12, rt[1]), (16, 12, rt[2]), (17, 12, rt[1]), (18, 12, rt[1]), (19, 12, br[0]),
        (12, 13, br[0]), (13, 13, br[0]), (14, 13, rt[1]), (15, 13, rt[1]), (16, 13, br[1]), (17, 13, br[0]),
        (14, 14, br[0]), (15, 14, br[0]), (16, 14, cd[2]), (17, 14, cd[4]),
        (14, 15, cd[1]), (15, 15, cd[4]), (16, 15, cd[5]),
    ]:
        px(img, x, y, c)

    # Steel hood hinge bracket at (17..19, 12..13)
    px(img, 16, 11, st[4])
    px(img, 17, 12, st[4])
    px(img, 18, 13, st[6])
    px(img, 19, 13, st[3])
    px(img, 18, 14, st[1])

    # 8. Near spoked wheels (front and back near side, hubs at y=26)
    draw_near_wheel(img, 19, 26)
    draw_near_wheel(img, 38, 26)

    # 9. Foreground snowbank burying lower halves of near wheels right up to hubs
    # Left snow mound (x=2..14)
    hline(img, 4, 9, 26, wh[6])
    hline(img, 10, 13, 26, cw[5])
    px(img, 2, 27, cw[1])
    px(img, 3, 26, cw[1])
    hline(img, 3, 13, 27, cw[5])
    hline(img, 3, 14, 28, cw[4])
    px(img, 2, 28, cw[0])
    hline(img, 4, 14, 29, cw[2])
    px(img, 3, 29, cw[0])
    hline(img, 6, 14, 30, cw[0])

    # Snow around near-rear wheel hub (x=14..24, hub at (19, 26) stays visible)
    hline(img, 14, 18, 27, cw[1])
    px(img, 19, 27, cw[2])
    hline(img, 20, 24, 27, cw[1])
    hline(img, 14, 21, 28, wh[6])
    hline(img, 22, 24, 28, cw[5])
    hline(img, 14, 24, 29, cw[4])
    hline(img, 14, 24, 30, cw[0])

    # Center snow between wheels with pram contact shadow above crest
    hline(img, 25, 32, 27, cw[2])
    hline(img, 25, 30, 28, cw[5])
    hline(img, 31, 32, 28, wh[6])
    hline(img, 25, 32, 29, cw[3])
    hline(img, 25, 32, 30, cw[0])

    # Snow around near-front wheel hub (x=33..43, hub at (38, 26) stays visible)
    hline(img, 33, 37, 27, cw[1])
    px(img, 38, 27, cw[2])
    hline(img, 39, 43, 27, cw[1])
    hline(img, 33, 39, 28, wh[6])
    hline(img, 40, 43, 28, cw[5])
    hline(img, 33, 43, 29, cw[3])
    hline(img, 33, 42, 30, cw[0])

    # Right snow mound (x=43..46)
    hline(img, 44, 45, 26, cw[5])
    px(img, 46, 26, cw[1])
    hline(img, 44, 45, 27, cw[4])
    px(img, 46, 27, cw[0])
    hline(img, 44, 45, 28, cw[3])
    px(img, 46, 28, cw[0])
    px(img, 43, 29, cw[2])
    hline(img, 44, 45, 29, cw[0])
    px(img, 43, 30, cw[0])

    return img


def build_snowflake_waffle_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PALETTE["ink"]
    dw = PALETTE["darkwood"]
    wd = PALETTE["wood"]
    og = PALETTE["orange"]
    yl = PALETTE["yellow"]
    wh = PALETTE["white"]

    # 1. Soft opaque contact shadow under dark wooden plate/board (y=15)
    hline(img, 7, 24, 15, ink[0])
    px(img, 6, 15, dw[0])
    px(img, 25, 15, dw[0])

    # 2. Dark wooden serving plate / board in 3/4 top-down view (x=2..29, y=7..14)
    plate_spans = {
        7: (5, 26),
        8: (3, 28),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
        13: (4, 27),
        14: (6, 25),
    }
    for y, (x1, x2) in plate_spans.items():
        for x in range(x1, x2 + 1):
            if y == 14:
                px(img, x, y, dw[0])
            elif x == x1:
                px(img, x, y, dw[2] if y <= 10 else dw[0])
            elif x == x2:
                px(img, x, y, dw[0])
            elif y == 7:
                px(img, x, y, wd[4] if x < 16 else dw[2])
            elif y == 8 and (x <= 6 or x >= 25):
                px(img, x, y, wd[5] if x <= 6 else wd[2])
            elif y == 13:
                # Front bevel of wooden plate/board with wood grain highlight
                if 7 <= x <= 12:
                    px(img, x, y, wd[4])
                elif x < 18:
                    px(img, x, y, dw[3])
                else:
                    px(img, x, y, dw[2])
            else:
                # Plate interior surface + cast shadow around bottom waffle
                if 7 <= x <= 25 and y >= 10:
                    px(img, x, y, dw[1])
                elif x < 8:
                    px(img, x, y, dw[4] if (x + y) % 2 == 0 else wd[3])
                else:
                    px(img, x, y, dw[2] if x > 24 else dw[3])

    # 3. Bottom Waffle (#1, shifted +1px right: x=7..25, y=8..12)
    # Right peeking edge with waffle grid pocket
    for x, y, c in [
        (24, 8, og[1]),
        (23, 9, og[3]), (24, 9, og[1]), (25, 9, og[0]),
        (23, 10, og[3]), (24, 10, og[2]), (25, 10, og[0]),
        (25, 11, og[0]),
    ]:
        px(img, x, y, c)
    # Front golden waffle rim (y=11) with grid pocket notches
    px(img, 7, 11, og[1])
    for x in range(8, 25):
        if x in (10, 13, 16, 19, 22):
            px(img, x, 11, og[1])
        elif x < 14:
            px(img, x, 11, og[4])
        elif x < 20:
            px(img, x, 11, og[3])
        else:
            px(img, x, 11, og[2])
    # Dark toasted base seam resting on wooden plate (y=12)
    hline(img, 8, 24, 12, og[0])
    px(img, 7, 12, dw[1])

    # 4. Middle Waffle (#2, slightly askew left: x=5..23, y=5..10)
    # Left peeking corner showing golden rim, grid pocket, and sugar crumb
    for x, y, c in [
        (6, 5, og[1]), (7, 5, yl[4]),
        (5, 6, og[1]), (6, 6, wh[5]), (7, 6, yl[4]),
        (5, 7, og[1]), (6, 7, yl[4]), (7, 7, og[2]),
        (5, 8, og[1]), (6, 8, yl[4]), (7, 8, yl[4]),
    ]:
        px(img, x, y, c)
    # Thick golden front face of middle waffle (y=9) with offset waffle notches
    px(img, 6, 9, og[1])
    for x in range(7, 23):
        if x in (8, 11, 14, 17, 20):
            px(img, x, 9, og[2] if x < 15 else og[1])
        elif x < 12:
            px(img, x, 9, yl[4])
        elif x < 18:
            px(img, x, 9, og[4])
        else:
            px(img, x, 9, og[3])
    px(img, 23, 9, og[0])
    # Dark amber toasted layer seam separating Waffle #2 and Waffle #1 (y=10)
    px(img, 6, 10, og[1])
    hline(img, 7, 13, 10, og[1])
    hline(img, 14, 23, 10, og[0])

    # 5. Top Waffle (#3, centered at x=15: x=7..23, top plane y=0..6, front face y=7..8)
    # Dark amber toasted seam separating Waffle #3 and Waffle #2 (y=8)
    hline(img, 8, 13, 8, og[1])
    hline(img, 14, 22, 8, og[0])

    # Thick golden front face of top waffle (y=7) with grid notches & powdered sugar spill
    px(img, 7, 7, og[1])
    for x in range(8, 23):
        if x in (14, 15):
            px(img, x, 7, wh[5] if x == 14 else wh[4])
        elif x in (10, 13, 16, 19):
            px(img, x, 7, og[2] if x < 17 else og[1])
        elif x < 13:
            px(img, x, 7, yl[5] if x < 10 else yl[4])
        elif x < 19:
            px(img, x, 7, og[4])
        else:
            px(img, x, 7, og[3])
    px(img, 23, 7, og[0])

    # Top plane of top waffle (y=0..6): crisp waffle grid + 6-pointed snowflake + powdered sugar
    # Row y=0 (top rim outline + sugar peak)
    hline(img, 11, 14, 0, og[1])
    px(img, 15, 0, wh[4])
    hline(img, 16, 19, 0, og[0])

    # Row y=1
    row1 = {
        9: og[1], 10: og[1], 11: yl[5], 12: yl[5], 13: wh[5], 14: yl[4],
        15: wh[6], 16: yl[4], 17: wh[5], 18: og[4], 19: og[4], 20: og[0], 21: og[0],
    }
    for x, c in row1.items():
        px(img, x, 1, c)

    # Row y=2 (grid pockets + upper diagonal & vertical arms of 6-pointed snowflake)
    row2 = {
        8: og[1], 9: yl[5], 10: og[2], 11: yl[4], 12: og[2],
        13: wh[6], 14: og[2], 15: wh[6], 16: og[2], 17: wh[6],
        18: og[2], 19: og[4], 20: og[1], 21: og[3], 22: og[0],
    }
    for x, c in row2.items():
        px(img, x, 2, c)

    # Row y=3 (widest row: waffle grid + horizontal snowflake bar & bright sugar core)
    row3 = {
        7: og[1], 8: yl[5], 9: yl[4], 10: wh[5], 11: og[2],
        12: wh[6], 13: wh[5], 14: wh[6], 15: wh[6], 16: wh[6], 17: wh[4], 18: wh[6],
        19: og[1], 20: og[4], 21: og[1], 22: og[3], 23: og[0],
    }
    for x, c in row3.items():
        px(img, x, 3, c)

    # Row y=4 (grid pockets + lower diagonal & vertical arms of 6-pointed snowflake)
    row4 = {
        8: og[1], 9: yl[4], 10: og[2], 11: yl[4], 12: og[2],
        13: wh[6], 14: og[1], 15: wh[6], 16: og[1], 17: wh[5],
        18: og[1], 19: og[4], 20: og[1], 21: og[3], 22: og[0],
    }
    for x, c in row4.items():
        px(img, x, 4, c)

    # Row y=5 (grid pockets + bottom tip of snowflake)
    row5 = {
        9: og[1], 10: yl[4], 11: og[2], 12: yl[4], 13: og[2], 14: og[4],
        15: wh[6], 16: og[4], 17: og[1], 18: og[4], 19: og[1], 20: og[3], 21: og[0],
    }
    for x, c in row5.items():
        px(img, x, 5, c)

    # Row y=6 (sunlit front rim bevel of top waffle with powdered sugar dusting)
    row6 = {
        8: og[1], 9: yl[5], 10: yl[5], 11: wh[5], 12: yl[4], 13: yl[4],
        14: wh[6], 15: yl[4], 16: og[4], 17: og[4], 18: wh[4], 19: og[4],
        20: og[3], 21: og[3], 22: og[0],
    }
    for x, c in row6.items():
        px(img, x, 6, c)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    random.seed(16)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowbound-wicker-pram", (48, 32), build_snowbound_wicker_pram()),
        ("fa-snowflake-waffle-stack", (32, 16), build_snowflake_waffle_stack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()