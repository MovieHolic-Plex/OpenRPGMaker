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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def plot_points(img, coords, col):
    for x, y in coords:
        px(img, x, y, col)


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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def draw_fairy_radish_lantern():
    """32x32: A golden turnip glows through three broad vertical slits,
    with dark leaves above and a curled white root resting along the soil."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    soil = PAL["soil"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    fol = PAL["foliage"]
    wht = PAL["white"]
    crm = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soil bed + soft opaque contact shadow at bottom (y=23..30)
    soil_spans = {
        23: (9, 22),
        24: (6, 25),
        25: (4, 27),
        26: (3, 29),
        27: (3, 29),
        28: (4, 28),
        29: (6, 26),
        30: (10, 22),
    }
    for y, (x1, x2) in soil_spans.items():
        hline(img, x1, x2, y, soil[0])
        if y in (24, 25, 26, 27, 28, 29) and x2 - x1 >= 4:
            for x in range(x1 + 1, x2):
                # Top-left lit earth grading to shaded right/bottom soil
                if y <= 26 and x < 13:
                    col = soil[3]
                elif y <= 27 and x < 18:
                    col = soil[2]
                else:
                    col = soil[1]
                px(img, x, y, col)

    # Soil clod highlights (top-left) and contact shadow beneath turnip
    plot_points(img, [(6, 25), (7, 25), (5, 26), (8, 24), (9, 24), (10, 27)], soil[4])
    plot_points(img, [(7, 27), (11, 28), (14, 28), (22, 25)], soil[2])
    plot_points(img, [(18, 29), (20, 29), (24, 28), (26, 27)], soil[0])
    # Contact shadow under turnip base + warm lantern spill onto soil
    hline(img, 9, 21, 25, soil[0])
    hline(img, 10, 19, 26, ink[0])
    plot_points(img, [(9, 25), (10, 25), (21, 25)], org[1])
    plot_points(img, [(14, 25), (15, 25), (16, 25), (17, 25)], org[2])

    # 2. Back dark leaves fanning out behind the turnip crown (y=1..10)
    # Back-left leaf
    draw.polygon([(14, 9), (11, 8), (8, 4), (9, 2), (12, 3), (15, 7)], fill=fol[2], outline=fol[0])
    plot_points(img, [(9, 3), (10, 3), (10, 4), (11, 5)], fol[3])
    px(img, 10, 3, fol[4])
    # Back-right tall leaf
    draw.polygon([(16, 9), (15, 5), (17, 1), (19, 1), (20, 4), (19, 8)], fill=fol[1], outline=fol[0])
    plot_points(img, [(17, 2), (17, 3), (16, 4), (16, 5), (17, 5)], fol[2])
    plot_points(img, [(17, 2), (16, 4)], fol[3])
    # Left spreading leaf
    draw.polygon([(13, 9), (8, 9), (5, 8), (5, 6), (8, 5), (12, 7)], fill=fol[2], outline=fol[0])
    plot_points(img, [(6, 6), (7, 6), (8, 6), (9, 7), (10, 7)], fol[3])
    plot_points(img, [(7, 6), (8, 6)], fol[4])
    plot_points(img, [(7, 8), (8, 8), (9, 8)], fol[1])
    # Right spreading leaf
    draw.polygon([(18, 9), (23, 9), (26, 8), (26, 6), (23, 5), (19, 7)], fill=fol[1], outline=fol[0])
    plot_points(img, [(22, 6), (23, 6), (24, 6), (21, 7)], fol[2])
    px(img, 23, 6, fol[3])

    # 3. Plump golden turnip body in 3/4 top-down perspective (y=9..24)
    turnip_spans = {
        9: (10, 21),
        10: (8, 23),
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (5, 26),
        15: (5, 26),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (8, 23),
        23: (10, 21),
        24: (13, 18),
    }
    for y, (x1, x2) in turnip_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x1
                or x == x2
                or y == 9
                or (y == 24 and 13 <= x <= 18)
                or (y - 1 in turnip_spans and (x < turnip_spans[y - 1][0] or x > turnip_spans[y - 1][1]))
                or (y + 1 in turnip_spans and (x < turnip_spans[y + 1][0] or x > turnip_spans[y + 1][1]))
            )
            if is_border:
                px(img, x, y, org[0] if (x > 18 and y > 19) else yel[0])
            else:
                # 3/4 top dome plane (y=10..13) + rounded front volume (y=14..23)
                dx = (x - 13.0) / 10.0
                dy = (y - 12.0) / 10.0
                dist = math.hypot(dx, dy)
                if y <= 13:
                    # Clearly lit top plane of turnip shoulder
                    if x <= 13:
                        col = yel[4]
                    elif x <= 19:
                        col = yel[3]
                    else:
                        col = yel[2]
                else:
                    if dist < 0.45:
                        col = yel[4]
                    elif x <= 18 and y <= 20:
                        col = yel[3]
                    elif x <= 21 and y <= 21:
                        col = yel[2]
                    else:
                        col = yel[1]
                px(img, x, y, col)

    # Top-left specular highlight on 3/4 upper shoulder + concentric turnip crown ridges
    plot_points(img, [(8, 11), (9, 11), (10, 11), (7, 12), (8, 12), (9, 12), (10, 12), (8, 13)], yel[5])
    hline(img, 11, 18, 12, yel[4])
    hline(img, 12, 17, 13, yel[4])
    # Subtle horizontal root-skin striations on outer cheeks
    plot_points(img, [(6, 15), (7, 15), (6, 18), (7, 18)], yel[3])
    plot_points(img, [(23, 15), (24, 15), (23, 18), (24, 18), (22, 20)], yel[1])

    # Warm subsurface orange-gold glow in the ribs surrounding the three slits
    for y in range(14, 22):
        for x in (11, 12, 13, 18, 19, 20):
            if img.getpixel((x, y))[:3] != yel[0][:3]:
                px(img, x, y, org[4] if (y <= 18 and x in (11, 13, 18)) else org[3])
    plot_points(img, [(7, 15), (7, 16), (7, 17), (7, 18), (7, 19)], org[4])
    plot_points(img, [(24, 15), (24, 16), (24, 17), (24, 18)], org[2])

    # 4. Three broad vertical glowing slits on the front face
    # Left slit: x=8..10, y=14..20
    hline(img, 9, 10, 14, org[1])  # upper inner rind thickness
    for y in range(15, 20):
        px(img, 8, y, yel[5])
        px(img, 9, y, wht[6] if 16 <= y <= 18 else crm[6])
        px(img, 10, y, yel[5])
    hline(img, 9, 10, 20, org[5])  # lit lower inner sill
    px(img, 8, 14, org[2])
    px(img, 8, 20, org[3])

    # Center slit (widest, front-most): x=14..17, y=14..22
    hline(img, 15, 16, 14, org[1])  # upper inner rind thickness
    px(img, 14, 14, org[2])
    px(img, 17, 14, org[2])
    for y in range(15, 22):
        px(img, 14, y, yel[5])
        px(img, 15, y, wht[6] if y <= 20 else crm[6])
        px(img, 16, y, wht[6] if 16 <= y <= 19 else crm[6])
        px(img, 17, y, yel[5] if y <= 20 else org[5])
    hline(img, 15, 16, 22, org[5])  # lit lower inner sill
    px(img, 14, 22, org[3])
    px(img, 17, 22, org[3])

    # Right slit: x=21..23, y=14..20
    hline(img, 21, 22, 14, org[1])
    px(img, 23, 14, org[0])
    for y in range(15, 20):
        px(img, 21, y, yel[5])
        px(img, 22, y, wht[6] if 16 <= y <= 18 else crm[6])
        px(img, 23, y, org[5])
    hline(img, 21, 22, 20, org[5])
    px(img, 23, 20, org[2])

    # 5. Sunken crown stem collar & overlapping front dark leaves (3/4 rosette)
    hline(img, 12, 19, 9, fol[0])
    hline(img, 13, 18, 10, fol[1])
    # Front-left rosette leaf
    draw.polygon([(14, 9), (10, 11), (9, 10), (11, 8), (14, 8)], fill=fol[2], outline=fol[0])
    plot_points(img, [(11, 9), (12, 9), (13, 9)], fol[3])
    px(img, 11, 9, fol[4])
    # Front-right rosette leaf
    draw.polygon([(17, 9), (21, 11), (22, 10), (20, 8), (17, 8)], fill=fol[1], outline=fol[0])
    plot_points(img, [(18, 9), (19, 9), (20, 9)], fol[2])
    # Center stem hub
    plot_points(img, [(15, 8), (16, 8), (15, 9), (16, 9)], fol[2])
    px(img, 15, 8, fol[3])
    px(img, 16, 10, fol[0])

    # 6. Curled white root emerging from bottom of turnip and resting along the soil
    root_core = {
        (15, 24): crm[5], (16, 24): crm[4],
        (15, 25): wht[6], (16, 25): wht[5], (17, 25): wht[3],
        (16, 26): wht[6], (17, 26): wht[6], (18, 26): wht[5], (19, 26): wht[4],
        (18, 27): wht[4], (19, 27): wht[6], (20, 27): wht[6], (21, 27): wht[5],
        (22, 27): wht[5], (23, 27): wht[4], (24, 27): wht[4],
        (20, 28): wht[3], (21, 28): wht[3], (22, 28): wht[3], (23, 28): wht[2], (24, 28): wht[2],
        (25, 27): wht[4],
        (26, 26): wht[5], (26, 25): wht[5],
        (25, 24): wht[6], (24, 24): wht[6],
        (23, 25): wht[5],
    }
    # Outline root cleanly in white[0] where it meets soil, preserving open curl center
    for rx, ry in root_core:
        for nx, ny in ((rx - 1, ry), (rx + 1, ry), (rx, ry - 1), (rx, ry + 1)):
            if (nx, ny) not in root_core:
                if ny <= 24 and 13 <= nx <= 18:
                    continue
                px(img, nx, ny, wht[0])
    for (rx, ry), col in root_core.items():
        px(img, rx, ry, col)

    return img


def draw_bluebell_sugar_bowl():
    """32x16: An upturned bluebell forms a deep scalloped bowl in a nest
    of green leaves, with two large white sugar cubes protruding above the rim."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    blu = PAL["blue"]
    nav = PAL["navy"]
    wht = PAL["white"]
    cwh = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the leaf nest (y=13..15)
    hline(img, 5, 26, 14, fol[0])
    hline(img, 8, 23, 15, ink[0])
    plot_points(img, [(6, 15), (7, 15), (24, 15), (25, 15)], fol[0])

    # 2. Back & side green leaves forming a wide cradling nest (y=5..13, x=1..30)
    # Upper-left nest leaf
    draw.polygon([(10, 9), (6, 8), (3, 6), (4, 5), (8, 6), (11, 8)], fill=fol[3], outline=fol[0])
    plot_points(img, [(4, 6), (5, 6), (6, 7), (7, 7)], fol[5])
    # Upper-right nest leaf
    draw.polygon([(21, 9), (25, 8), (28, 6), (27, 5), (23, 6), (20, 8)], fill=fol[2], outline=fol[0])
    plot_points(img, [(24, 6), (25, 6), (26, 6)], fol[4])
    # Broad left horizontal leaf blade
    draw.polygon([(10, 12), (4, 12), (1, 10), (2, 9), (6, 8), (10, 9)], fill=fol[3], outline=fol[0])
    plot_points(img, [(3, 9), (4, 9), (5, 9), (6, 9), (7, 9)], fol[5])
    plot_points(img, [(4, 10), (5, 10), (6, 10)], fol[6])
    plot_points(img, [(4, 11), (5, 11), (6, 11), (7, 11)], fol[2])
    # Broad right horizontal leaf blade
    draw.polygon([(21, 12), (27, 12), (30, 10), (29, 9), (25, 8), (21, 9)], fill=fol[2], outline=fol[0])
    plot_points(img, [(24, 9), (25, 9), (26, 9), (27, 9), (28, 9)], fol[4])
    plot_points(img, [(23, 10), (24, 10), (25, 10), (26, 10)], fol[3])
    plot_points(img, [(24, 11), (25, 11), (26, 11), (27, 11)], fol[1])

    # 3. Upturned bluebell back scalloped rim & deep bowl interior (3/4 top-down)
    # Back rim scallops (y=3..6, x=7..24)
    hline(img, 11, 20, 3, blu[0])
    hline(img, 8, 23, 4, blu[0])
    plot_points(img, [(8, 5), (9, 4), (12, 4), (13, 4)], blu[4])
    plot_points(img, [(18, 4), (19, 4), (21, 4), (22, 5)], blu[3])
    # Deep interior cavity (left inner shadow, right inner catchlight)
    for y in range(5, 9):
        for x in range(8, 24):
            if x == 8 or x == 23:
                px(img, x, y, blu[0])
            elif x <= 14:
                px(img, x, y, nav[0] if x <= 11 else nav[1])
            else:
                px(img, x, y, blu[1] if x <= 19 else blu[2])

    # 4. Two large white sugar cubes in 3/4 view protruding above the rim (y=0..8)
    # Left Sugar Cube (x=9..15, y=0..8)
    hline(img, 11, 13, 0, wht[0])
    px(img, 10, 1, wht[0])
    px(img, 14, 1, wht[0])
    vline(img, 9, 2, 7, wht[0])
    vline(img, 15, 2, 7, cwh[0])  # distinct vertical shadow crease separating the 2 cubes
    # Top diamond plane
    hline(img, 11, 13, 1, wht[6])
    hline(img, 10, 14, 2, wht[6])
    px(img, 13, 2, wht[5])
    hline(img, 11, 13, 3, wht[6])
    # Front-left lit face
    for y in range(3, 8):
        px(img, 10, y, wht[4] if y >= 6 else wht[5])
    for y in range(4, 8):
        px(img, 11, y, wht[5])
        px(img, 12, y, wht[6] if y <= 6 else wht[5])
    # Front-right shaded face
    for y in range(3, 8):
        px(img, 14, y, cwh[2] if y >= 5 else wht[3])
    for y in range(4, 8):
        px(img, 13, y, wht[3])

    # Right Sugar Cube (x=15..22, y=1..8)
    hline(img, 17, 20, 1, wht[0])
    px(img, 16, 2, wht[0])
    px(img, 21, 2, wht[0])
    vline(img, 22, 3, 7, wht[0])
    # Top diamond plane
    hline(img, 17, 20, 2, wht[6])
    hline(img, 16, 21, 3, wht[6])
    px(img, 18, 3, wht[5])
    hline(img, 17, 20, 4, wht[6])
    # Front-left face
    for y in range(4, 8):
        px(img, 16, y, wht[4])
    for y in range(5, 8):
        px(img, 17, y, wht[5])
        px(img, 18, y, wht[5] if y <= 6 else wht[4])
    # Front-right face
    for y in range(4, 8):
        px(img, 21, y, cwh[1] if y >= 6 else wht[2])
    for y in range(5, 8):
        px(img, 19, y, wht[3])
        px(img, 20, y, wht[2])

    # 5. Upturned bluebell deep bowl body & front scalloped recurved rim (y=6..13)
    bowl_spans = {
        8: (7, 24),
        9: (8, 23),
        10: (8, 23),
        11: (9, 22),
        12: (11, 20),
        13: (13, 18),
    }
    for y, (x1, x2) in bowl_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 13:
                px(img, x, y, blu[0])
            else:
                # Vertical fluted bell shading (top-left light)
                if x <= 11:
                    col = blu[4] if y <= 10 else blu[3]
                elif x <= 14:
                    col = blu[3]
                elif x == 15:
                    col = blu[1]  # central petal flute seam
                elif x <= 18:
                    col = blu[2]
                elif x <= 20:
                    col = blu[1]
                else:
                    col = nav[1]
                px(img, x, y, col)

    # Crisp scalloped front rim overlapping the lower sugar cubes
    # Far-left flared scallop lobe (x=7..9)
    plot_points(img, [(7, 6), (7, 7), (7, 8)], blu[0])
    plot_points(img, [(8, 6), (9, 6)], blu[5])
    plot_points(img, [(8, 7), (9, 7)], blu[4])
    # Front-left scalloped petal lobe (x=10..14)
    hline(img, 10, 14, 7, blu[1])  # crisp upper edge contrasting white sugar
    hline(img, 10, 14, 8, blu[5])  # bright upturned scalloped lip
    plot_points(img, [(11, 9), (12, 9), (13, 9)], blu[4])
    # Center scallop dip/notch (x=15..16)
    hline(img, 15, 16, 8, blu[1])
    hline(img, 15, 16, 9, blu[4])
    # Front-right scalloped petal lobe (x=17..21)
    hline(img, 17, 21, 7, blu[1])
    hline(img, 17, 20, 8, blu[4])
    px(img, 18, 8, blu[5])
    px(img, 21, 8, blu[3])
    plot_points(img, [(18, 9), (19, 9), (20, 9)], blu[3])
    # Far-right flared scallop lobe (x=22..24)
    plot_points(img, [(24, 6), (24, 7), (24, 8)], blu[0])
    plot_points(img, [(22, 6), (23, 6)], blu[3])
    plot_points(img, [(22, 7), (23, 7)], blu[2])

    # 6. Front woven nest leaves cradling the bottom of the bluebell bowl (y=11..14)
    # Front-left wrapping leaf
    draw.polygon([(4, 12), (8, 11), (13, 13), (14, 14), (8, 14)], fill=fol[3], outline=fol[0])
    plot_points(img, [(6, 12), (7, 12), (8, 12), (9, 12), (10, 13)], fol[4])
    px(img, 7, 12, fol[5])
    # Front-right wrapping leaf
    draw.polygon([(27, 12), (23, 11), (18, 13), (17, 14), (23, 14)], fill=fol[2], outline=fol[0])
    plot_points(img, [(21, 12), (22, 12), (23, 12), (20, 13)], fol[3])
    # Small green calyx & tucked front leaf tip at bottom center
    hline(img, 14, 17, 13, fol[2])
    plot_points(img, [(15, 12), (16, 12)], fol[3])
    hline(img, 13, 18, 14, fol[1])
    plot_points(img, [(14, 14), (15, 14)], fol[3])

    return img


def draw_fairy_seed_packet_armchair():
    """32x32: An open ochre seed packet forms a high-backed chair, with its
    triangular flap upright and its folded sides cupping a plum-colored cushion."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = PAL["yellow"]
    org = PAL["orange"]
    crm = PAL["cream"]
    fol = PAL["foliage"]
    pnk = PAL["pink"]
    rtf = PAL["rooftile"]
    ink = PAL["ink"]
    soil = PAL["soil"]

    # 1. Ground contact shadow (y=28..30)
    hline(img, 5, 26, 29, ink[0])
    hline(img, 7, 24, 30, ink[0])
    plot_points(img, [(5, 28), (26, 28), (6, 30), (25, 30)], ink[1])

    # 2. Upright triangular envelope flap at the top of the open seed packet (y=1..8)
    flap_spans = {
        1: (15, 16),
        2: (13, 18),
        3: (12, 19),
        4: (11, 20),
        5: (9, 22),
        6: (8, 23),
        7: (7, 24),
        8: (7, 24),
    }
    for y, (x1, x2) in flap_spans.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                y == 1
                or x == x1
                or x == x2
                or (y - 1 in flap_spans and (x < flap_spans[y - 1][0] or x > flap_spans[y - 1][1]))
            )
            if is_edge and y < 8:
                px(img, x, y, yel[0])
            elif y == 8:
                # Horizontal paper fold crease where upright flap meets packet backrest
                px(img, x, y, yel[0] if (x == x1 or x == x2) else yel[1])
            else:
                # Gummed border band along diagonal flap edges + top-left lit ochre paper
                if x <= x1 + 1:
                    col = yel[5]
                elif x >= x2 - 1:
                    col = org[3]
                elif x <= 14:
                    col = yel[4]
                elif x <= 18:
                    col = yel[3]
                else:
                    col = yel[2]
                px(img, x, y, col)

    # 3. High backrest of the ochre seed packet (y=9..17, x=7..24)
    for y in range(9, 18):
        px(img, 7, y, yel[0])
        px(img, 24, y, yel[0])
        for x in range(8, 24):
            if y == 9:
                col = yel[4] if x <= 16 else yel[3]
            elif x in (8, 9) and y >= 11:
                col = yel[1]  # inner left pocket corner shadow
            elif x in (22, 23) and y >= 11:
                col = org[1]  # inner right pocket corner shadow
            elif x <= 15:
                col = yel[4] if y <= 12 else yel[3]
            elif x <= 19:
                col = yel[3]
            else:
                col = yel[2]
            px(img, x, y, col)

    # Miniature botanical seed-packet label printed on upper backrest (x=11..20, y=10..14)
    draw.rectangle([11, 10, 20, 14], fill=crm[5], outline=crm[2])
    hline(img, 12, 19, 14, crm[3])
    # Tiny seedling sprout motif on label
    px(img, 15, 13, soil[2])
    px(img, 16, 13, fol[2])
    plot_points(img, [(14, 12), (15, 12)], fol[4])
    plot_points(img, [(16, 11), (17, 12)], fol[3])

    # 4. Lower seed-packet front apron & crimped paper bottom seal (y=24..28, x=6..25)
    for y in range(24, 29):
        x1, x2 = (6, 25) if y >= 26 else (7, 24)
        px(img, x1, y, yel[0])
        px(img, x2, y, yel[0])
        for x in range(x1 + 1, x2):
            if y == 28:
                px(img, x, y, yel[0])
            elif y == 27:
                # Classic crimped paper seed-packet bottom seal ridges
                if x % 2 == 0:
                    px(img, x, y, yel[3] if x <= 15 else yel[2])
                else:
                    px(img, x, y, yel[1])
            elif y == 26:
                px(img, x, y, yel[3] if x <= 14 else (yel[2] if x <= 19 else yel[1]))
            else:
                px(img, x, y, yel[1])

    # 5. Folded ochre sides forming winged armrests (3/4 top planes + gusseted fronts)
    # Left folded paper side (x=4..9, y=10..27)
    left_wing = {
        10: (6, 8),
        11: (6, 9),
        12: (5, 9),
        13: (5, 9),
        14: (4, 9),
        15: (4, 9),
        16: (4, 9),
        17: (4, 9),
        18: (4, 9),
        19: (4, 9),
        20: (4, 9),
        21: (4, 9),
        22: (4, 9),
        23: (4, 9),
        24: (5, 9),
        25: (5, 9),
        26: (5, 8),
        27: (6, 8),
    }
    for y, (x1, x2) in left_wing.items():
        for x in range(x1, x2 + 1):
            if x == x1 or (y == 10 and x <= 7) or y == 27:
                px(img, x, y, yel[0])
            elif x == x2 and y <= 18:
                px(img, x, y, yel[1])  # inner pocket fold edge
            elif y <= 19:
                # Clearly visible 3/4 top rolled paper plane of left armrest
                col = yel[5] if x <= x1 + 2 else yel[4]
                px(img, x, y, col)
            else:
                # Front/outer folded gusset face
                col = yel[3] if x <= 6 else org[4]
                px(img, x, y, col)
    # Left armrest forward bend highlight & diagonal gusset crease
    hline(img, 5, 8, 19, yel[5])
    plot_points(img, [(5, 21), (6, 22), (7, 23), (8, 24)], yel[1])
    plot_points(img, [(5, 20), (6, 21), (7, 22), (8, 23)], yel[4])

    # Right folded paper side (x=22..27, y=10..27)
    right_wing = {y: (31 - x2, 31 - x1) for y, (x1, x2) in left_wing.items()}
    for y, (x1, x2) in right_wing.items():
        for x in range(x1, x2 + 1):
            if x == x2 or (y == 10 and x >= 24) or y == 27:
                px(img, x, y, yel[0])
            elif x == x1 and y <= 18:
                px(img, x, y, yel[0])  # inner pocket edge
            elif y <= 19:
                # Clearly visible 3/4 top rolled paper plane of right armrest
                col = yel[4] if x <= x1 + 1 else (yel[3] if x <= x2 - 2 else yel[2])
                px(img, x, y, col)
            else:
                # Shaded right front/outer paper gusset face
                col = org[2] if x <= 24 else yel[1]
                px(img, x, y, col)
    hline(img, 23, 26, 19, yel[3])
    plot_points(img, [(26, 21), (25, 22), (24, 23), (23, 24)], yel[1])
    plot_points(img, [(26, 20), (25, 21), (24, 22), (23, 23)], yel[3])

    # 6. Plump plum-colored cushion cupped inside the folded sides (x=9..22, y=15..25)
    cushion_spans = {
        15: (10, 21),
        16: (9, 22),
        17: (9, 22),
        18: (9, 22),
        19: (9, 22),
        20: (9, 22),
        21: (9, 22),
        22: (9, 22),
        23: (9, 22),
        24: (10, 21),
        25: (11, 20),
    }
    for y, (x1, x2) in cushion_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (15, 25)
                or x == x1
                or x == x2
                or (y == 24 and x in (10, 21))
            )
            if is_border:
                px(img, x, y, rtf[0] if (y >= 23 or x >= 20) else pnk[0])
            elif y <= 20:
                # Broad 3/4 top seating plane of the plum cushion
                if x <= 15 and y <= 19:
                    col = pnk[3]
                elif x <= 19 and y <= 19:
                    col = pnk[2]
                else:
                    col = pnk[1]
                px(img, x, y, col)
            else:
                # Plump rounded front bolster face of the cushion
                if y == 21:
                    col = pnk[3] if x <= 14 else (pnk[2] if x <= 19 else pnk[1])
                elif y == 22:
                    col = pnk[2] if x <= 14 else pnk[1]
                elif y == 23:
                    col = pnk[1] if x <= 13 else rtf[1]
                else:
                    col = rtf[1]
                px(img, x, y, col)

    # Plush velvet highlights + central button tuft dimple on the cushion's top plane
    plot_points(img, [(11, 16), (12, 16), (13, 16), (11, 17), (12, 17), (17, 16), (18, 16)], pnk[4])
    plot_points(img, [(11, 20), (12, 20), (13, 20)], pnk[4])
    px(img, 15, 18, rtf[0])
    px(img, 16, 18, rtf[1])
    plot_points(img, [(14, 17), (17, 17), (14, 19), (17, 19)], pnk[1])
    plot_points(img, [(15, 19), (16, 19)], pnk[3])

    # 7. Overlapping paper folds cupping the left & right edges of the plum cushion
    # Left cupping paper curl (x=8..10, y=19..24)
    for y in range(19, 25):
        px(img, 8, y, yel[4] if y <= 21 else yel[3])
        px(img, 9, y, yel[3] if y <= 22 else org[3])
        px(img, 10, y, yel[0])
    px(img, 9, 19, yel[5])
    px(img, 9, 25, yel[0])

    # Right cupping paper curl (x=21..23, y=19..24)
    for y in range(19, 25):
        px(img, 23, y, yel[2] if y <= 21 else org[2])
        px(img, 22, y, org[2] if y <= 22 else yel[1])
        px(img, 21, y, yel[0])
    px(img, 22, 19, yel[3])
    px(img, 22, 25, yel[0])

    # Folded-down ochre front pocket lip cradling under the cushion bolster (y=25..26)
    hline(img, 10, 15, 25, yel[4])
    hline(img, 16, 21, 25, yel[3])
    hline(img, 9, 22, 26, org[3])
    hline(img, 10, 15, 26, yel[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-radish-lantern", (32, 32), draw_fairy_radish_lantern),
        ("fa-bluebell-sugar-bowl", (32, 16), draw_bluebell_sugar_bowl),
        ("fa-fairy-seed-packet-armchair", (32, 32), draw_fairy_seed_packet_armchair),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()