import sys
import os
import math
import random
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

PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = set()
for ramp in PAL.values():
    for r, g, b, _ in ramp:
        VALID_RGB.add((r, g, b))

def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)

def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx if rx > 0 else 0
            dy = (y - cy) / ry if ry > 0 else 0
            if dx * dx + dy * dy <= 1.0:
                img.putpixel((x, y), color)

def draw_puff_lobe(img, cx, cy, rx, ry, ramp, light_bias=(-0.35, -0.4)):
    """Draws a shaded puffy spherical lobe with outline ramp[0]."""
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    mask = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))
    n = len(ramp)
    for (x, y) in mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if is_edge:
            img.putpixel((x, y), ramp[0])
        else:
            dx = (x - cx) / rx - light_bias[0]
            dy = (y - cy) / ry - light_bias[1]
            dist = math.sqrt(dx * dx + dy * dy)
            # map dist 0..1.9 -> ramp[n-1]..ramp[1]
            t = max(0.0, min(1.0, 1.0 - dist / 1.75))
            idx = 1 + int(round(t * (n - 2)))
            idx = max(1, min(n - 1, idx))
            img.putpixel((x, y), ramp[idx])

def outline_mask(img, mask, outline_color):
    for (x, y) in mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                px(img, x, y, outline_color)
                break

def validate_sprite(img, expected_size, name):
    if img.size != expected_size:
        raise ValueError(f"{name}: size {img.size} != {expected_size}")
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode {img.mode} != RGBA")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: non-palette RGB {(r,g,b)} at ({x},{y})")


def make_cotton_boll_armchair():
    """32x32 px: Open brown cotton boll cups a white seat between two puffy arms,
    pointed husks curling up its sides and a short forked stalk beneath."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = PAL["white"]      # 0..6: #6e6a84 .. #fcfaf4
    WD = PAL["wood"]      # 0..6: #1e1420 .. #b88c5c
    DW = PAL["darkwood"]  # 0..5
    SH = PAL["pavement"]  # contact shadow darks
    CR = PAL["cream"]     # warm inner shadow accents

    # 1. Soft opaque contact shadow on ground (3/4 footprint)
    fill_ellipse(img, 15.5, 29.2, 11.5, 2.2, SH[1])
    fill_ellipse(img, 15.5, 29.0, 9.0, 1.5, SH[0])

    # 2. Short forked woody stalk beneath boll (y=24..30)
    stalk_mask = set()
    # central stem descending from y=23..26, forking left (10..13, 27..30) and right (18..21, 27..30)
    fork_pts = [
        # center trunk
        (14, 24), (15, 24), (16, 24), (17, 24),
        (14, 25), (15, 25), (16, 25), (17, 25),
        (13, 26), (14, 26), (15, 26), (16, 26), (17, 26), (18, 26),
        # left root/fork
        (11, 27), (12, 27), (13, 27), (14, 27),
        (9, 28), (10, 28), (11, 28), (12, 28), (13, 28),
        (8, 29), (9, 29), (10, 29), (11, 29),
        (8, 30), (9, 30),
        # right root/fork
        (17, 27), (18, 27), (19, 27), (20, 27),
        (18, 28), (19, 28), (20, 28), (21, 28), (22, 28),
        (20, 29), (21, 29), (22, 29), (23, 29),
        (22, 30), (23, 30),
        # small center spur
        (15, 27), (16, 27), (15, 28)
    ]
    for x, y in fork_pts:
        stalk_mask.add((x, y))
        # shade left-top lighter, right-bottom darker
        if x < 14 and y < 29:
            px(img, x, y, WD[4])
        elif x < 16:
            px(img, x, y, WD[3])
        else:
            px(img, x, y, WD[2])
    outline_mask(img, stalk_mask, WD[0])
    # highlight on left fork ridge
    px(img, 10, 28, WD[5])
    px(img, 11, 27, WD[5])
    px(img, 14, 25, WD[4])
    px(img, 19, 28, WD[3])

    # 3. Back pointed husks (sepals/bracts behind top cotton)
    back_husk_pts = [
        # Top-left pointed husk tip
        [(5, 11), (3, 5), (9, 8)],
        # Top-center pointed husk tip
        [(12, 6), (15, 1), (19, 6)],
        # Top-right pointed husk tip
        [(22, 8), (28, 5), (26, 11)],
    ]
    for tri in back_husk_pts:
        draw.polygon(tri, fill=WD[3], outline=WD[0])
    # Add light edge on left husks, shadow on right
    px(img, 4, 6, WD[5]); px(img, 5, 7, WD[5]); px(img, 6, 8, WD[4])
    px(img, 15, 2, WD[5]); px(img, 15, 3, WD[5]); px(img, 16, 4, WD[3])
    px(img, 27, 6, WD[2]); px(img, 26, 7, WD[2])

    # 4. Puffy white cotton backrest (top 3/4 dome, y=4..16)
    draw_puff_lobe(img, 11.0, 9.5, 6.2, 5.5, W, (-0.35, -0.45))
    draw_puff_lobe(img, 20.5, 9.5, 6.2, 5.5, W, (-0.25, -0.45))
    draw_puff_lobe(img, 15.8, 8.2, 6.8, 5.6, W, (-0.3, -0.45))

    # Merge inner seam outlines between backrest puffs so it reads like unified fluffy cotton with soft creases
    for y in range(5, 15):
        for x in range(8, 24):
            c = img.getpixel((x, y))
            if c == W[0] and 6 < y < 14 and 8 < x < 23:
                # turn harsh internal outline into soft cotton crease
                px(img, x, y, W[2] if x > 15 else W[3])
    # Subtle crease dimples in backrest
    px(img, 12, 7, W[3]); px(img, 12, 8, W[2]); px(img, 13, 9, W[3])
    px(img, 19, 7, W[2]); px(img, 19, 8, W[2]); px(img, 18, 9, W[3])

    # 5. Deep white seat cushion (visible top plane y=13..20, front puff lip y=20..23)
    draw_puff_lobe(img, 15.5, 18.0, 8.5, 5.2, W, (-0.2, -0.35))
    # Flatten & shade top plane of seat slightly recessed under backrest overhang
    for y in range(13, 21):
        for x in range(9, 23):
            dx = (x - 15.5) / 7.5
            dy = (y - 16.5) / 4.2
            if dx * dx + dy * dy <= 1.0:
                if y <= 14:
                    px(img, x, y, W[2])  # shadow tucked under backrest
                elif y == 15:
                    px(img, x, y, W[3] if x < 18 else W[2])
                elif y < 19:
                    px(img, x, y, W[5] if x < 16 else W[4])
                else:
                    px(img, x, y, W[6] if x < 15 else W[5])
    # Button-like natural cotton cleft in center of seat
    px(img, 14, 17, W[3]); px(img, 15, 17, W[2]); px(img, 16, 17, W[3])
    px(img, 15, 16, W[3]); px(img, 15, 18, W[4])

    # 6. Two puffy cotton arms flanking the seat (3/4 top + front roll)
    # Left arm (brighter, top-left lit)
    draw_puff_lobe(img, 6.8, 15.0, 4.5, 4.2, W, (-0.4, -0.4))
    draw_puff_lobe(img, 7.2, 18.2, 4.3, 3.8, W, (-0.35, -0.35))
    # Soften internal join on left arm
    for x in range(4, 10):
        for y in range(14, 19):
            if img.getpixel((x, y)) == W[0] and 4 < x < 10:
                px(img, x, y, W[4] if x < 7 else W[3])
    px(img, 5, 13, W[6]); px(img, 6, 13, W[6]); px(img, 5, 14, W[6])

    # Right arm (slightly more shaded)
    draw_puff_lobe(img, 24.5, 15.0, 4.5, 4.2, W, (-0.25, -0.4))
    draw_puff_lobe(img, 24.0, 18.2, 4.3, 3.8, W, (-0.25, -0.35))
    for x in range(21, 28):
        for y in range(14, 19):
            if img.getpixel((x, y)) == W[0] and 21 < x < 27:
                px(img, x, y, W[3] if x < 24 else W[2])
    px(img, 23, 13, W[5]); px(img, 24, 13, W[5])

    # 7. Open brown cotton boll cup & pointed husks curling up sides and front base
    boll_mask = set()

    # Main woody cup base wrapping under seat and arms (y=19..26)
    for y in range(19, 27):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 20.5) / 5.5
            if 0.35 <= dx * dx + dy * dy <= 1.05 and y >= 20:
                boll_mask.add((x, y))
            # lower cup bowl
            dx2 = (x - 15.5) / 9.5
            dy2 = (y - 22.0) / 4.2
            if dx2 * dx2 + dy2 * dy2 <= 1.0 and y >= 21:
                boll_mask.add((x, y))

    # Left curling pointed husk sweeping up side of left arm (x=1..7, y=10..23)
    left_husk = [
        (1, 11),
        (1, 12), (2, 12),
        (1, 13), (2, 13), (3, 13),
        (2, 14), (3, 14), (4, 14),
        (2, 15), (3, 15), (4, 15),
        (2, 16), (3, 16), (4, 16), (5, 16),
        (2, 17), (3, 17), (4, 17), (5, 17),
        (3, 18), (4, 18), (5, 18), (6, 18),
        (3, 19), (4, 19), (5, 19), (6, 19), (7, 19),
        (4, 20), (5, 20), (6, 20), (7, 20), (8, 20),
        (5, 21), (6, 21), (7, 21), (8, 21), (9, 21),
    ]
    for pt in left_husk:
        boll_mask.add(pt)

    # Right curling pointed husk sweeping up side of right arm (x=24..30, y=10..23)
    right_husk = [
        (30, 11),
        (29, 12), (30, 12),
        (28, 13), (29, 13), (30, 13),
        (27, 14), (28, 14), (29, 14),
        (27, 15), (28, 15), (29, 15),
        (26, 16), (27, 16), (28, 16), (29, 16),
        (26, 17), (27, 17), (28, 17), (29, 17),
        (25, 18), (26, 18), (27, 18), (28, 18),
        (24, 19), (25, 19), (26, 19), (27, 19), (28, 19),
        (23, 20), (24, 20), (25, 20), (26, 20), (27, 20),
        (22, 21), (23, 21), (24, 21), (25, 21), (26, 21),
    ]
    for pt in right_husk:
        boll_mask.add(pt)

    # Two front-curling pointed husk tips cupping the front of the white seat cushion
    # Front-left husk tooth (curling up around x=9..13, y=19..24)
    for y in range(19, 25):
        half = (y - 18) // 2 + 1
        for x in range(11 - half + 1, 11 + half):
            if y >= 19:
                boll_mask.add((x, y))
    boll_mask.add((11, 18))

    # Front-right husk tooth (curling up around x=18..22, y=19..24)
    for y in range(19, 25):
        half = (y - 18) // 2 + 1
        for x in range(20 - half + 1, 20 + half):
            if y >= 19:
                boll_mask.add((x, y))
    boll_mask.add((20, 18))

    # Shade boll_mask with rich woody/cha brown ramp
    for (x, y) in boll_mask:
        # Top-left lighting + vertical curvature
        if x < 9:
            shade = WD[5] if y < 17 else (WD[4] if y < 21 else WD[3])
        elif x < 16:
            shade = WD[4] if y < 22 else (WD[3] if y < 24 else WD[2])
        elif x < 23:
            shade = WD[3] if y < 22 else (WD[2] if y < 24 else WD[1])
        else:
            shade = WD[3] if y < 16 else (WD[2] if y < 21 else WD[1])
        px(img, x, y, shade)

    outline_mask(img, boll_mask, WD[0])

    # Crisp specular highlights & husk ribs on brown boll
    for x, y in [(2, 13), (2, 14), (3, 15), (3, 16), (4, 18), (11, 19), (11, 20), (10, 21)]:
        px(img, x, y, WD[6])
    for x, y in [(20, 19), (20, 20), (28, 14), (28, 15)]:
        px(img, x, y, WD[4])
    # Dark separation groove between front husk lobes
    for y in range(22, 26):
        px(img, 15, y, WD[1])
        px(img, 16, y, WD[0])

    return img


def make_tulip_goblet_fountain():
    """32x48 px: A tall pink tulip cup tips a short stream from one notched petal
    into a lower green leaf basin, both joined to a thick rooted stem."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    PK = PAL["pink"]      # 0..5: #3c1c38 .. #f4c8cc
    RD = PAL["brick"]     # deeper warm petal interior tones
    FL = PAL["foliage"]   # 0..6: #0e2024 .. #a4d468
    GR = PAL["green"]     # 0..5
    GL = PAL["glass"]     # 0..6: water blues/cyans
    CW = PAL["coolwhite"] # water foam highlights
    WD = PAL["wood"]      # 0..6: woody root base
    YL = PAL["yellow"]    # stamen accent inside tulip
    SH = PAL["pavement"]  # ground shadow

    # 1. Contact shadow under roots and lower leaf basin (y=42..46)
    fill_ellipse(img, 16.0, 44.2, 12.5, 2.5, SH[1])
    fill_ellipse(img, 16.0, 44.0, 10.0, 1.6, SH[0])

    # 2. Thick rooted stem on left-center curving up to support tulip cup & joined to leaf basin
    # Roots splaying at bottom (y=38..46, x=4..25)
    root_mask = set()
    # Thick main stem column (x=7..13, y=18..42) curving slightly from (11,17) down to (10,41)
    for y in range(16, 43):
        cx = 10.5 + 1.8 * math.sin((y - 16) / 8.0)
        hw = 2.4 if y < 34 else 2.8 + (y - 34) * 0.25
        for x in range(int(cx - hw), int(cx + hw) + 1):
            root_mask.add((x, y))

    # Branching support stalk joining stem to lower leaf basin (x=11..19, y=33..38)
    for x in range(11, 20):
        yc = 36 - (x - 11) * 0.2
        for y in range(int(yc - 1.5), int(yc + 2.0)):
            root_mask.add((x, y))

    # Spreading gnarled roots at base (y=40..46)
    root_arms = [
        # left root
        [(8, 41), (7, 42), (5, 43), (4, 44), (3, 45)],
        # front-left root
        [(10, 42), (9, 43), (8, 44), (7, 45), (7, 46)],
        # center-front root
        [(12, 42), (13, 43), (14, 44), (14, 45), (15, 46)],
        # right root extending under basin
        [(14, 41), (16, 42), (18, 43), (21, 44), (23, 44), (24, 45)],
    ]
    for arm in root_arms:
        for (ax, ay) in arm:
            for dx in (-1, 0, 1):
                for dy in (-1, 0, 1):
                    if abs(dx) + abs(dy) <= 1 or ay < 44:
                        root_mask.add((ax + dx, ay + dy))

    # Color stem & roots: green upper stem blending into woody green-brown roots at bottom
    for (x, y) in root_mask:
        if y < 38:
            # Thick green stem
            if x <= 9:
                c = FL[5]
            elif x <= 11:
                c = FL[4]
            elif x <= 13:
                c = FL[3]
            else:
                c = FL[2]
        elif y < 41:
            # Transition zone
            c = FL[3] if x < 11 else (FL[2] if x < 14 else WD[3])
        else:
            # Woody/earthy roots
            if x < 9:
                c = WD[4]
            elif x < 15:
                c = WD[3]
            else:
                c = WD[2]
        px(img, x, y, c)
    outline_mask(img, root_mask, FL[0])
    # Re-outline lowest woody root tips with WD[0]
    for (x, y) in root_mask:
        if y >= 42 and img.getpixel((x, y)) == FL[0]:
            px(img, x, y, WD[0])
    # Stem vertical highlight
    for y in range(18, 37):
        cx = int(10.5 + 1.8 * math.sin((y - 16) / 8.0) - 1)
        px(img, cx, y, FL[6] if y < 28 else FL[5])

    # 3. Lower green leaf basin (x=10..30, y=27..42) in 3/4 top-down view!
    # Wide cupped leaf with ribbed rim, visible water pool inside (top plane y=28..36, front face y=36..42)
    basin_mask = set()
    for y in range(27, 43):
        for x in range(9, 31):
            # Leaf shape: wide oval tapering to a pointed leaf tip at right (x=30, y=34)
            dx = (x - 19.5) / 9.8
            dy = (y - 34.5) / 6.8
            # Taper right tip
            if x > 25:
                dy_scale = max(0.25, 1.0 - (x - 25) * 0.14)
                if abs(y - 34.0) <= 5.5 * dy_scale:
                    basin_mask.add((x, y))
            elif dx * dx + dy * dy <= 1.0:
                basin_mask.add((x, y))

    # Shade outer leaf basin front & rim
    for (x, y) in basin_mask:
        if y < 33:
            c = FL[5] if x < 20 else FL[4]
        elif y < 37:
            c = FL[4] if x < 18 else (FL[3] if x < 25 else FL[2])
        elif y < 40:
            c = FL[3] if x < 17 else FL[2]
        else:
            c = FL[1]
        px(img, x, y, c)
    outline_mask(img, basin_mask, FL[0])

    # Leaf veins on front face of basin
    for vx in (14, 18, 22, 26):
        px(img, vx, 37, FL[5] if vx < 20 else FL[4])
        px(img, vx, 38, FL[4] if vx < 20 else FL[3])
        px(img, vx + 1, 39, FL[2])
    # Bright top-left leaf rim highlight
    for x in range(12, 23):
        for y in range(27, 31):
            if (x, y) in basin_mask and (x, y - 1) not in basin_mask:
                px(img, x, y + 1, FL[6])

    # Water pool inside leaf basin (3/4 top plane ellipse: center (19.5, 33.2), rx=7.2, ry=3.6)
    water_pool = set()
    for y in range(29, 38):
        for x in range(12, 28):
            dx = (x - 19.5) / 7.2
            dy = (y - 33.2) / 3.5
            if dx * dx + dy * dy <= 1.0:
                water_pool.add((x, y))
    for (x, y) in water_pool:
        # Deep water at back-top under leaf shadow, brighter aqua toward front-left
        if y <= 30:
            c = GL[2]
        elif y <= 32:
            c = GL[3] if x > 20 else GL[4]
        elif y <= 34:
            c = GL[4] if x > 21 else GL[5]
        else:
            c = GL[5]
        px(img, x, y, c)
    # Dark inner leaf wall border just above water
    for (x, y) in water_pool:
        if (x, y - 1) not in water_pool:
            px(img, x, y, GL[1])

    # Concentric ripple ring in basin around splash point (20, 33)
    for angle_deg in range(0, 360, 15):
        rad = math.radians(angle_deg)
        rx_pt = int(round(20.0 + 4.2 * math.cos(rad)))
        ry_pt = int(round(33.2 + 1.8 * math.sin(rad)))
        if (rx_pt, ry_pt) in water_pool and angle_deg < 220:
            px(img, rx_pt, ry_pt, GL[6])

    # 4. Tall pink tulip goblet cup at top-left/center (x=3..22, y=2..21), tilted slightly right
    # Green calyx / receptacle cradling bottom of tulip cup (x=8..16, y=17..21)
    calyx_mask = set()
    for y in range(17, 22):
        for x in range(8, 17):
            dx = (x - 12.0) / 4.2
            dy = (y - 18.5) / 2.8
            if dx * dx + dy * dy <= 1.0:
                calyx_mask.add((x, y))
    for (x, y) in calyx_mask:
        px(img, x, y, FL[4] if x < 12 else FL[2])
    outline_mask(img, calyx_mask, FL[0])

    # Back petals & interior opening of tall tulip cup (3/4 top opening y=3..10, x=5..20)
    tulip_back = set()
    # Three back petal tips rising at y=2..9
    for y in range(2, 12):
        for x in range(4, 21):
            dx = (x - 12.5) / 7.8
            dy = (y - 7.0) / 4.2
            if dx * dx + dy * dy <= 1.0:
                tulip_back.add((x, y))
    # Pointed back petal crowns
    for tip_x in (7, 12, 17):
        for dy in range(0, 3):
            for dx in range(-1 - dy, 2 + dy):
                tulip_back.add((tip_x + dx, 2 + dy))

    for (x, y) in tulip_back:
        # Interior of tulip cup shaded darker warm rose/pink
        if y < 5:
            c = PK[4] if x < 12 else PK[3]
        else:
            c = PK[2] if x < 13 else PK[1]
        px(img, x, y, c)
    outline_mask(img, tulip_back, PK[0])

    # Water brimming inside the open 3/4 top of the tulip goblet (x=6..19, y=6..11)
    cup_water = set()
    for y in range(6, 12):
        for x in range(6, 20):
            dx = (x - 12.8) / 6.2
            dy = (y - 8.5) / 2.4
            if dx * dx + dy * dy <= 1.0:
                cup_water.add((x, y))
    for (x, y) in cup_water:
        px(img, x, y, GL[4] if y < 8 else (GL[5] if x < 15 else GL[4]))
    px(img, 9, 8, GL[6]); px(img, 10, 8, GL[6]); px(img, 11, 8, CW[5])
    # Little golden stamen peeking above water on left inside goblet
    px(img, 8, 6, YL[4]); px(img, 8, 5, YL[5])

    # Tall sculpted front & side tulip petals forming the deep goblet body (y=6..19, x=4..21)
    # With a distinct V-NOTCH on the right-front pouring petal at (18..21, 10..13)!
    goblet_front = set()
    for y in range(6, 20):
        # Goblet profile: wider mid-belly, tapering to base at (12,19), tilted slightly right
        t = (y - 6) / 13.0
        cx = 12.5 + (1.0 - t) * 0.8
        hw = 7.6 * math.sin(t * 0.75 + 0.35)
        if y >= 16:
            hw *= (1.0 - (y - 15) * 0.14)
        for x in range(int(round(cx - hw)), int(round(cx + hw)) + 1):
            # Keep top opening visible at y=6..10 in center, except side petals wrap up
            in_top_opening = (y <= 10 and 7 <= x <= 18 and ((x - 12.8) / 5.8) ** 2 + ((y - 8.2) / 2.4) ** 2 < 0.95)
            # Carve the pouring V-notch on the right petal lip around x=17..21, y=9..12
            in_pour_notch = (x >= 17 and 8 <= y <= 12 and abs(y - 10.5) <= (x - 16) * 0.75)
            if not in_top_opening and not in_pour_notch:
                goblet_front.add((x, y))

    # Add raised petal lobes on front-left (x=6..10, y=5..8) and front-center (x=11..15, y=8..10)
    for x in range(5, 10):
        goblet_front.add((x, 6))
        if 6 <= x <= 8:
            goblet_front.add((x, 5))
    for x in range(11, 16):
        goblet_front.add((x, 10))
        if 12 <= x <= 14:
            goblet_front.add((x, 9))

    # Shade tulip goblet front petals with 5 pink shades + petal overlap seams
    for (x, y) in goblet_front:
        if x < 8:
            c = PK[5] if y < 13 else PK[4]
        elif x < 12:
            c = PK[4] if y < 15 else PK[3]
        elif x < 16:
            c = PK[3] if y < 16 else PK[2]
        else:
            c = PK[2] if y < 15 else PK[1]
        px(img, x, y, c)

    outline_mask(img, goblet_front, PK[0])

    # Petal overlap contour lines & specular highlights on tulip cup
    for y in range(9, 18):
        px(img, 10, y, PK[2] if y > 13 else PK[3])  # overlapping central petal edge
        px(img, 11, y, PK[5] if y < 14 else PK[4])  # bright ridge of central petal
    for y in range(7, 14):
        px(img, 6, y, PK[5])
    # Highlight the notched pouring petal lower lip at (17..20, 12..13)
    px(img, 18, 12, PK[4]); px(img, 19, 12, PK[4])

    # 5. Short arching water stream tipping from the notched right petal (18, 10) into leaf basin (20, 33)
    stream_mask = set()
    for y in range(9, 34):
        t = (y - 9) / 24.0
        # Parabolic arc tipping right from notch x=17..19 out to x=20.5
        sx = 17.5 + 3.2 * math.sin(t * 1.35)
        hw = 1.4 if y < 14 else (1.1 if y < 27 else 1.5)
        for x in range(int(round(sx - hw)), int(round(sx + hw)) + 1):
            stream_mask.add((x, y))

    for (x, y) in stream_mask:
        # Left edge bright foam/highlight, right edge deeper glass blue
        t = (y - 9) / 24.0
        sx = 17.5 + 3.2 * math.sin(t * 1.35)
        if x < sx - 0.3:
            c = CW[5] if (y % 4 != 0) else GL[6]
        elif x <= sx + 0.5:
            c = GL[5]
        else:
            c = GL[3]
        px(img, x, y, c)

    # Crisp dark water-ramp outline ONLY on exterior air boundaries of stream (not cutting through pool)
    for (x, y) in stream_mask:
        if 11 <= y <= 31:
            if (x - 1, y) not in stream_mask and (x, y) not in goblet_front:
                px(img, x - 1, y, GL[1])
            if (x + 1, y) not in stream_mask:
                px(img, x + 1, y, GL[1])

    # Splash crown & foam droplets where stream hits water pool at (20, 32..34)
    splash_pts = [
        (18, 32, CW[5]), (19, 33, CW[5]), (20, 33, CW[5]), (21, 33, CW[5]), (22, 32, CW[5]),
        (17, 31, GL[6]), (23, 31, GL[6]), (19, 34, GL[6]), (21, 34, GL[6]),
        (16, 29, CW[4]), (24, 30, CW[4]),
    ]
    for sx, sy, sc in splash_pts:
        px(img, sx, sy, sc)

    return img


def make_moss_swiss_roll_bed():
    """48x32 px: A thick sheet of green moss unrolls across a low bark bed,
    leaving a large spiral bolster at the head and a scalloped edge over the front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(42)

    MS = PAL["moss"]      # 0..5: #232a1c .. #bcc884
    FL = PAL["foliage"]   # 0..6: rich deep/bright greens for moss contrast
    WD = PAL["wood"]      # 0..6: #1e1420 .. #b88c5c (bark bed frame)
    DW = PAL["darkwood"]  # 0..5: deep bark crevices
    CR = PAL["cream"]     # 0..6: inner spiral underside / lichen-cream swiss-roll swirl layer
    SH = PAL["pavement"]  # contact shadow

    # 1. Ground contact shadow under low bark bed (x=2..46, y=26..30)
    for y in range(25, 31):
        for x in range(2, 46):
            if 26 <= y <= 29 and 3 <= x <= 44:
                px(img, x, y, SH[1])
            if 27 <= y <= 28 and 5 <= x <= 42:
                px(img, x, y, SH[0])
    # Rounded corners of shadow
    px(img, 3, 26, (0, 0, 0, 0)); px(img, 44, 26, (0, 0, 0, 0))
    px(img, 3, 29, (0, 0, 0, 0)); px(img, 44, 29, (0, 0, 0, 0))

    # 2. Low bark bed frame & sturdy stubby log feet (3/4 top-down rectangular slab)
    # Bed extends x=3..45:
    # - Top back edge visible around y=10..11
    # - Footboard right end visible at x=40..45, y=10..25
    # - Front bark rail visible below scalloped moss at x=4..44, y=20..26
    # - Stumpy bark feet at front-left (x=5..10, y=25..29), front-right (x=38..43, y=25..29), back-right (x=42..45, y=21..25)
    bark_mask = set()

    # Main 3/4 bed box (top plane y=10..19, front face y=19..26)
    for y in range(10, 26):
        for x in range(3, 45):
            # Slight perspective taper at back-top corners
            if y == 10 and (x < 5 or x > 42):
                continue
            if y == 11 and (x < 4 or x > 43):
                continue
            bark_mask.add((x, y))

    # Raised rustic bark footboard lip on right end (x=41..45, y=9..25)
    for y in range(9, 25):
        for x in range(41, 46):
            if y == 9 and (x == 41 or x == 45):
                continue
            bark_mask.add((x, y))

    # Low log feet
    # Front-left foot
    for y in range(25, 29):
        for x in range(5, 11):
            if y == 28 and (x == 5 or x == 10):
                continue
            bark_mask.add((x, y))
    # Center-front brace/knot
    for y in range(25, 28):
        for x in range(22, 27):
            if y == 27 and (x == 22 or x == 26):
                continue
            bark_mask.add((x, y))
    # Front-right foot
    for y in range(25, 29):
        for x in range(37, 43):
            if y == 28 and (x == 37 or x == 42):
                continue
            bark_mask.add((x, y))

    # Shade bark bed with rough horizontal/vertical bark ridges
    for (x, y) in bark_mask:
        if y < 18:
            # Exposed top plane of bark deck at right footboard
            base = WD[5] if x < 43 else WD[4]
            if (x + y) % 4 == 0:
                base = WD[3]
        elif y < 21:
            # Upper rim of front bark rail
            base = WD[4] if x < 38 else WD[3]
        elif y < 25:
            # Front vertical bark face with rough striations
            ridge = ((x * 3 + y) % 5)
            if x > 40:
                base = WD[2] if ridge < 3 else WD[1]
            elif ridge == 0:
                base = DW[2]
            elif ridge == 1:
                base = WD[4]
            else:
                base = WD[3]
        else:
            # Log feet shaded cylindrical
            if (6 <= x <= 8) or (38 <= x <= 39) or (x == 23):
                base = WD[3]
            else:
                base = WD[2] if y < 28 else WD[1]
        px(img, x, y, base)

    outline_mask(img, bark_mask, WD[0])

    # Bark grain cracks & highlights on exposed footboard (x=41..44) and front rail (y=22..25)
    for gx in range(7, 40, 6):
        px(img, gx, 23, DW[1])
        px(img, gx + 1, 23, DW[2])
        px(img, gx, 22, WD[5])
    # Footboard top highlight & wood grain
    for y in range(10, 19):
        px(img, 42, y, WD[5] if y % 3 != 0 else WD[3])
        px(img, 43, y, WD[4] if y % 3 != 1 else WD[2])
        px(img, 44, y, WD[2])
    px(img, 42, 10, WD[6]); px(img, 43, 10, WD[5])

    # 3. Thick sheet of green moss unrolling across the bark bed (x=13..41, top plane y=9..18, scalloped front overhang y=18..23)
    moss_sheet = set()

    # Top plane of moss mattress (clearly ~40% of bed height: y=9..18)
    for y in range(9, 19):
        for x in range(12, 42):
            # Rounded right end of unrolled moss sheet resting on bark deck
            if x >= 39:
                dy = (y - 13.5) / 4.8
                dx = (x - 38.5) / 3.0
                if dx * dx + dy * dy <= 1.0:
                    moss_sheet.add((x, y))
            else:
                moss_sheet.add((x, y))

    # Scalloped front edge draping over the front bark rail (5 distinct lush scallops across x=14..40)
    scallop_centers = [17.0, 22.5, 28.0, 33.5, 38.5]
    for y in range(18, 24):
        for x in range(14, 42):
            for scx in scallop_centers:
                rx = 3.1 if scx < 38 else 2.6
                dx = (x - scx) / rx
                dy = (y - 18.5) / 4.2
                if dx * dx + dy * dy <= 1.0:
                    moss_sheet.add((x, y))
                    break

    # Cast dark bark contact shadow directly underneath each moss scallop onto the bark rail!
    for (x, y) in moss_sheet:
        if y >= 20 and (x, y + 1) not in moss_sheet and (x, y + 1) in bark_mask:
            px(img, x, y + 1, DW[1])
            if (x, y + 2) in bark_mask and y + 2 < 25:
                px(img, x, y + 2, WD[1])

    # Shade the moss sheet: bright velvety top plane, rich deeper green front scalloped overhang, pale underside rim
    for (x, y) in moss_sheet:
        if y <= 10:
            # Back edge of moss top
            c = MS[4]
        elif y <= 16:
            # Lush top plane of moss mattress with organic tuft texture
            n = rng.randint(0, 6)
            if x < 18:
                # Subtle cast shadow right next to tall spiral bolster
                c = MS[3] if x < 16 else MS[4]
            elif n == 0:
                c = MS[5]
            elif n <= 2:
                c = FL[5]
            else:
                c = MS[4]
        elif y <= 18:
            # Rounded top-front roll transition (catch-light ridge!)
            c = MS[5] if (x % 3 != 0) else MS[4]
        elif y <= 21:
            # Vertical thickness of thick moss sheet scallops
            c = MS[3] if (x + y) % 3 != 0 else FL[3]
        else:
            # Lower shaded curve of scallops
            c = MS[2]
        px(img, x, y, c)

    outline_mask(img, moss_sheet, MS[0])

    # Subtle cream/tan fibrous moss-mat underside line peeking at scalloped lower lip & right cut edge
    for scx in scallop_centers:
        ix = int(round(scx))
        for dx in (-1, 0, 1):
            for y in range(20, 23):
                if (ix + dx, y) in moss_sheet and (ix + dx, y + 1) in moss_sheet and (ix + dx, y + 2) not in moss_sheet:
                    px(img, ix + dx, y, CR[3] if dx <= 0 else CR[2])

    # Right unrolled cut-end thickness showing moss top over fibrous cream/earth substrate
    for y in range(12, 18):
        if (40, y) in moss_sheet:
            px(img, 40, y, CR[3] if y < 16 else CR[2])
        if (39, y) in moss_sheet and y >= 15:
            px(img, 39, y, MS[3])

    # 4. Large Swiss-Roll Spiral Bolster at the head (left side: x=2..18, y=3..22)
    # Drawn in 3/4 view:
    # - Cylindrical green moss top/back roll barrel spanning back-left (x=2..14, y=3..16) -> front-left spiral face (center ~(11, 13.5), rx=6.2, ry=7.2)
    bolster_mask = set()

    # Back-left end of cylinder (x=2..12, y=3..16) shifted up-left (-3, -3) from front spiral face
    for y in range(2, 22):
        for x in range(2, 19):
            # Swept cylinder between back center (8.0, 9.5) and front face center (11.5, 13.2)
            for s in range(0, 11):
                t = s / 10.0
                cx = 8.0 + t * 3.5
                cy = 9.5 + t * 3.7
                rx = 5.4 + t * 0.6
                ry = 6.4 + t * 0.6
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    bolster_mask.add((x, y))
                    break

    # Shade cylindrical exterior of moss bolster (top-left lit)
    for (x, y) in bolster_mask:
        # Normal estimate along cylinder top-to-bottom
        rel_y = (y - 10.5)
        if rel_y < -4:
            c = MS[5]
        elif rel_y < -1:
            c = MS[4] if (x + y) % 3 != 0 else MS[5]
        elif rel_y < 3:
            c = MS[3] if (x + y) % 4 != 0 else FL[4]
        elif rel_y < 6:
            c = MS[2]
        else:
            c = MS[1]
        px(img, x, y, c)

    outline_mask(img, bolster_mask, MS[0])

    # Front-facing circular/oval cross-section of the Swiss-Roll Bolster showing the large SPIRAL!
    # Center (11.8, 13.4), rx=5.5, ry=6.5
    face_cx, face_cy = 11.8, 13.4
    face_rx, face_ry = 5.5, 6.5
    spiral_face = set()
    for y in range(6, 21):
        for x in range(6, 19):
            dx = (x - face_cx) / face_rx
            dy = (y - face_cy) / face_ry
            if dx * dx + dy * dy <= 1.0:
                spiral_face.add((x, y))

    # Render crisp Archimedes spiral on the bolster's front end face:
    # Thick lush green moss layer + pale cream/peaty underside swirl + dark wood-moss crease!
    for (x, y) in spiral_face:
        dx = (x - face_cx) / face_rx
        dy = (y - face_cy) / face_ry
        r = math.sqrt(dx * dx + dy * dy)  # 0..1
        theta = math.atan2(dy, dx)        # -pi..pi

        if r > 0.86:
            # Outer green moss rind of bolster face
            px(img, x, y, MS[4] if dy < 0 else MS[2])
        else:
            # Spiral phase: 1.85 full turns from center out to bottom-right where it unrolls into the sheet!
            # Adjust angle so outer tail exits smoothly at bottom-right (theta ~ +0.8 rad) into the mattress sheet
            turns = 1.75
            phase = (r * turns - (theta / (2.0 * math.pi))) % 1.0
            if r < 0.16:
                # Tight dark center core of roll
                px(img, x, y, DW[2])
            elif phase < 0.22:
                # Dark spiral seam / bark-peat shadow line
                px(img, x, y, MS[0] if dy > 0 else DW[3])
            elif phase < 0.52:
                # Cream / warm fibrous moss underside layer (classic Swiss-roll contrast!)
                px(img, x, y, CR[5] if (dx + dy) < 0 else CR[3])
            else:
                # Thick plush green moss layer inside the roll
                px(img, x, y, MS[4] if (dx + dy) < 0 else MS[3])

    # Reinforce unmistakable clean pixel-art spiral curve pixels by hand-tuning key swirl points around (12, 13)
    # Outer rim of front face separation from cylinder barrel
    for (x, y) in spiral_face:
        dx = (x - face_cx) / face_rx
        dy = (y - face_cy) / face_ry
        r = math.sqrt(dx * dx + dy * dy)
        if 0.84 <= r <= 1.0:
            if dx < -0.2 and dy < 0.2:
                px(img, x, y, MS[5])  # top-left rim highlight of spiral face
            elif r > 0.92:
                px(img, x, y, MS[0])

    # Continuity bridge: connect bottom of spiral bolster seamlessly into the unrolling moss sheet (x=12..17, y=17..20)
    for x in range(13, 18):
        px(img, x, 17, MS[4])
        px(img, x, 18, MS[5] if x > 14 else MS[4])
        px(img, x, 19, MS[3])
    # Cast shadow from bolster onto moss sheet at seam (x=16..18, y=10..16)
    for y in range(10, 17):
        if (17, y) in moss_sheet and (17, y) not in bolster_mask:
            px(img, 17, y, MS[2] if y > 12 else MS[3])
        if (18, y) in moss_sheet and (18, y) not in bolster_mask:
            px(img, 18, y, MS[3])

    # Extra velvety moss tuft highlights on bolster crown & mattress top-left
    tufts = [
        (6, 5, MS[5]), (7, 4, MS[5]), (8, 5, MS[5]), (5, 6, MS[5]), (9, 6, MS[5]),
        (21, 11, MS[5]), (22, 11, MS[5]), (27, 13, MS[5]), (33, 12, MS[5]), (35, 15, MS[5]),
        (24, 15, FL[5]), (30, 11, FL[5]), (36, 12, FL[5]),
    ]
    for tx, ty, tc in tufts:
        px(img, tx, ty, tc)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cotton-boll-armchair", (32, 32), make_cotton_boll_armchair()),
        ("fa-tulip-goblet-fountain", (32, 48), make_tulip_goblet_fountain()),
        ("fa-moss-swiss-roll-bed", (48, 32), make_moss_swiss_roll_bed()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()