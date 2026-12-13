import math
import os
import pathlib
import random
import sys
from PIL import Image

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_volute_curl(img, x_origin, y_origin, mirror=False, back=False):
    w = PAL["wood"]
    # Template in 8x11 grid (dx=0..7, dy=0..10), connecting to rocker rail at dx=5..7, dy=7..10
    if not back:
        rows = [
            ".0000...",
            "066540..",
            "0650040.",
            "0605430.",
            "050020..",
            "05430...",
            ".05440..",
            "..05440.",
            "...05430",
            "....0543",
            ".....043",
        ]
    else:
        rows = [
            ".0000...",
            "044320..",
            "0430020.",
            "0403210.",
            "030010..",
            "03220...",
            ".03220..",
            "..03220.",
            "...03210",
        ]

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch == ".":
                continue
            shade_idx = int(ch)
            if mirror and shade_idx > 0:
                # Adjust right-side curl for top-left lighting
                if dy <= 2:
                    shade_idx = max(1, shade_idx - 1)
                elif dx <= 2:
                    shade_idx = max(1, shade_idx - 2)
                elif dx >= 4:
                    shade_idx = min(5 if not back else 4, shade_idx + 1)
            tx = (x_origin - dx) if mirror else (x_origin + dx)
            ty = y_origin + dy
            px(img, tx, ty, w[shade_idx])


def make_rolled_map_rocker():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    w = PAL["wood"]
    c = PAL["cream"]
    y_pal = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]
    moss = PAL["moss"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    teal = PAL["teal"]
    red = PAL["red"]

    # 1. Soft opaque contact shadow under the curved rocker belly
    hline(img, 12, 35, 29, pav[0])
    hline(img, 16, 31, 29, ink[0])
    hline(img, 14, 33, 30, pav[0])
    hline(img, 18, 29, 30, ink[0])

    # 2. Back rocker runner & rising curled tips (offset higher in 3/4 view)
    for x in range(8, 40):
        dist = abs(x - 23.5)
        lift = int(round((dist / 16.5) ** 2 * 5.0))
        yt = 20 - lift
        px(img, x, yt, w[0])
        px(img, x, yt + 1, w[4] if x < 28 else w[3])
        px(img, x, yt + 2, w[2] if x < 28 else w[1])
        px(img, x, yt + 3, w[0])

    draw_volute_curl(img, 2, 7, mirror=False, back=True)
    draw_volute_curl(img, 45, 7, mirror=True, back=True)

    # Cross-stretchers joining back rocker to front rocker at left and right ends
    for sx1, sx2 in ((6, 9), (38, 41)):
        hline(img, sx1, sx2, 15, w[0])
        hline(img, sx1, sx2, 16, w[5] if sx1 < 20 else w[4])
        hline(img, sx1, sx2, 17, w[3] if sx1 < 20 else w[2])
        hline(img, sx1, sx2, 18, w[0])

    # 3. Back oak cradle rail behind map & rollers
    hline(img, 10, 37, 3, w[0])
    hline(img, 10, 37, 4, w[5])
    hline(img, 26, 37, 4, w[4])
    hline(img, 10, 37, 5, w[3])
    px(img, 9, 4, w[0])
    px(img, 38, 4, w[0])

    # 4. Cradle front apron, dark recessed interior, and carved balusters
    rect(img, 11, 17, 36, 24, w[1])
    hline(img, 12, 35, 22, w[2])  # hint of inner cradle bed

    # Four vertical carved oak slats
    for bx in (15, 20, 26, 31):
        vline(img, bx - 1, 20, 24, w[0])
        vline(img, bx, 20, 24, w[5] if bx < 28 else w[4])
        vline(img, bx + 1, 20, 24, w[3] if bx < 28 else w[2])
        vline(img, bx + 2, 20, 24, w[0])

    # Horizontal carved beam under stretched map
    hline(img, 11, 36, 17, w[1])
    hline(img, 11, 36, 18, w[5])
    hline(img, 26, 36, 18, w[4])
    hline(img, 11, 36, 19, w[3])
    hline(img, 26, 36, 19, w[2])
    hline(img, 11, 36, 20, w[0])

    # Front left and right oak roller-mount posts
    for px1, is_right in ((9, False), (35, True)):
        rect(img, px1, 17, px1 + 3, 23, w[0])
        vline(img, px1 + 1, 18, 22, w[5] if not is_right else w[4])
        vline(img, px1 + 2, 18, 22, w[3] if not is_right else w[2])

    # 5. Broad stretched parchment map (top viewing plane y=5..16, x=13..34)
    hline(img, 14, 33, 5, c[0])
    hline(img, 14, 33, 16, c[0])
    for my in range(6, 16):
        for mx in range(14, 34):
            val = mx + my
            if val < 27:
                col = c[6]
            elif val < 36:
                col = c[5]
            else:
                col = c[4]
            if mx in (14, 33) or my == 15:
                col = c[3]
            px(img, mx, my, col)

    # Cartography details on stretched map (x=15..32, y=7..14)
    # Western landmass
    west_land = [
        (16, 7), (17, 7), (18, 7),
        (16, 8), (17, 8), (18, 8), (19, 8), (20, 8),
        (16, 9), (17, 9), (18, 9), (19, 9), (20, 9), (21, 9),
        (17, 10), (18, 10), (19, 10), (20, 10),
        (18, 11), (19, 11),
    ]
    for lx, ly in west_land:
        px(img, lx, ly, moss[4] if (lx + ly) % 2 == 0 else straw[4])
    for cx_pt, cy_pt in ((21, 10), (20, 11), (19, 12), (18, 12)):
        px(img, cx_pt, cy_pt, c[2])  # shaded coastline
    px(img, 18, 8, soil[3])
    px(img, 19, 9, soil[3])

    # Winding sea channel & subtle rhumb route
    for wx, wy in ((22, 7), (22, 8), (23, 9), (23, 10), (22, 11), (22, 12), (23, 13)):
        px(img, wx, wy, teal[4])

    # Eastern landmass
    east_land = [
        (26, 8), (27, 8), (28, 8), (29, 8),
        (25, 9), (26, 9), (27, 9), (28, 9), (29, 9), (30, 9),
        (25, 10), (26, 10), (27, 10), (28, 10), (29, 10), (30, 10), (31, 10),
        (26, 11), (27, 11), (28, 11), (29, 11), (30, 11),
        (27, 12), (28, 12), (29, 12),
    ]
    for lx, ly in east_land:
        px(img, lx, ly, straw[4] if lx < 28 else moss[3])
    for cx_pt, cy_pt in ((26, 12), (27, 13), (28, 13), (29, 13), (30, 12), (31, 11)):
        px(img, cx_pt, cy_pt, c[2])

    # Route dots, crimson destination mark, and gold compass star
    for rx, ry in ((20, 10), (22, 10), (24, 10), (26, 10)):
        px(img, rx, ry, c[1])
    px(img, 28, 10, red[2])
    px(img, 29, 10, red[3])
    px(img, 16, 13, y_pal[3])
    px(img, 17, 13, y_pal[4])
    px(img, 16, 14, y_pal[2])

    # 6. Two thick rollers (left x=8..13, right x=34..39, y=2..19)
    for rx, is_right in ((8, False), (34, True)):
        # Rear brass axle finial
        px(img, rx + 2, 2, y_pal[0])
        px(img, rx + 3, 2, y_pal[0])
        px(img, rx + 1, 3, y_pal[0])
        px(img, rx + 2, 3, y_pal[4])
        px(img, rx + 3, 3, y_pal[2])
        px(img, rx + 4, 3, y_pal[0])

        # Back oak roller flange
        hline(img, rx + 1, rx + 4, 4, w[0])
        px(img, rx, 5, w[0])
        px(img, rx + 1, 5, w[6] if not is_right else w[5])
        px(img, rx + 2, 5, w[5])
        px(img, rx + 3, 5, w[4])
        px(img, rx + 4, 5, w[3] if not is_right else w[2])
        px(img, rx + 5, 5, w[0])

        # Thick rolled-parchment barrel top plane (y=6..13)
        if not is_right:
            barrel_shades = [c[0], c[5], c[6], c[5], c[4], c[1]]
        else:
            barrel_shades = [c[1], c[5], c[6], c[4], c[3], c[0]]

        for ry in range(6, 14):
            for dx in range(6):
                col = barrel_shades[dx]
                if ry == 10 and dx in (2, 3):
                    col = c[4]  # subtle parchment sheet seam on roll
                px(img, rx + dx, ry, col)

        # Circular front end of the thick roller (y=13..19, 6x7 rounded end face)
        hline(img, rx + 1, rx + 4, 13, c[0])
        hline(img, rx + 1, rx + 4, 19, w[0])
        for ry in range(14, 19):
            px(img, rx, ry, c[0])
            px(img, rx + 5, ry, c[0] if ry < 17 else w[0])

        # Outer rolled parchment spiral ring on front end
        px(img, rx + 1, 14, c[6])
        px(img, rx + 2, 14, c[6])
        px(img, rx + 3, 14, c[5])
        px(img, rx + 4, 14, c[4])
        px(img, rx + 1, 15, c[5])
        px(img, rx + 4, 15, c[3])
        px(img, rx + 1, 16, c[5])
        px(img, rx + 4, 16, c[2])
        px(img, rx + 1, 17, c[4])
        px(img, rx + 4, 17, c[1])
        px(img, rx + 1, 18, c[3])
        px(img, rx + 2, 18, c[2])
        px(img, rx + 3, 18, c[2])
        px(img, rx + 4, 18, c[1])

        # Inner oak core & gleaming brass spindle pin
        px(img, rx + 2, 15, w[4])
        px(img, rx + 3, 15, w[3])
        px(img, rx + 2, 16, y_pal[5])
        px(img, rx + 3, 16, y_pal[3])
        px(img, rx + 2, 17, y_pal[2])
        px(img, rx + 3, 17, w[1])

    # 7. Foreground curved oak rocking runner & rising curled tips
    for x in range(6, 42):
        dist = abs(x - 23.5)
        lift = int(round((dist / 17.5) ** 2 * 6.0))
        yt = 24 - lift
        px(img, x, yt, w[0])
        px(img, x, yt + 1, w[6] if x < 24 else w[5])
        px(img, x, yt + 2, w[4] if x < 28 else w[3])
        px(img, x, yt + 3, w[3] if x < 22 else w[2])
        px(img, x, yt + 4, w[0])

    draw_volute_curl(img, 1, 11, mirror=False, back=False)
    draw_volute_curl(img, 46, 11, mirror=True, back=False)

    return img


def make_flip_leaf_almanac():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    c = PAL["cream"]
    y_pal = PAL["yellow"]
    org = PAL["orange"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the wide triangular base
    hline(img, 3, 28, 29, pav[0])
    hline(img, 5, 26, 29, ink[0])
    hline(img, 6, 25, 30, pav[0])
    hline(img, 10, 21, 30, ink[0])

    # 2. Red triangular base (flaring from narrow top ridge x=7..24 down to wide base x=2..29)
    hline(img, 8, 23, 4, red[0])
    for y in range(5, 29):
        t = (y - 5) / 23.0
        flare = int(round(t * 5.0))
        xl = 7 - flare
        xr = 24 + flare

        if y == 28:
            hline(img, xl, xr, y, red[0])
            continue

        px(img, xl, y, red[0])
        px(img, xr, y, red[0])

        for x in range(xl + 1, xr):
            if y <= 7:
                # Visible flat/sloped top ridge plane of the red stand
                col = red[5] if x < 17 else red[4]
                if y == 7:
                    col = red[3]
            elif y >= 25:
                # Exposed lower red triangular wedge base below the calendar stack
                if y == 25:
                    col = red[1] if 7 <= x <= 25 else (red[4] if x < 7 else red[2])
                elif y == 26:
                    if x < 13:
                        col = red[4]
                    elif x < 23:
                        col = red[3]
                    else:
                        col = red[2]
                else:  # y == 27 bottom bevel
                    col = red[2] if x < 20 else red[1]
            else:
                # Flared left and right triangular wings flanking the leaf stack
                if x == xl + 1:
                    col = red[5] if y < 18 else red[4]
                elif x < 7:
                    col = red[4] if x < 6 else red[1]
                elif x == 25:
                    col = red[1]  # cast shadow beside thick stack
                elif x == xr - 1:
                    col = red[1]
                else:
                    col = red[2]
            px(img, x, y, col)

    # Subtle triangular pediment highlight accent on lower red base corners
    px(img, 4, 26, red[5])
    px(img, 5, 26, red[5])

    # 3. Thick stack of cream calendar leaves (x=7..24, y=7..24)
    hline(img, 7, 24, 7, c[0])
    hline(img, 7, 24, 24, c[0])
    vline(img, 7, 7, 24, c[0])
    vline(img, 24, 7, 24, c[0])

    # Top plane of the thick leaf stack (y=8..10)
    for y in range(8, 11):
        for x in range(8, 24):
            if y < 10:
                col = c[6] if x < 18 else c[5]
            else:
                col = c[6] if x < 15 else c[5]
            px(img, x, y, col)

    # Front calendar leaf face (x=8..22, y=10..19)
    for y in range(10, 20):
        for x in range(8, 23):
            val = x + y
            if val < 22:
                col = c[6]
            elif val < 33:
                col = c[5]
            else:
                col = c[4]
            px(img, x, y, col)

    # Right stepped thickness of the leaf stack (x=23, y=9..23)
    for y in range(9, 24):
        px(img, 23, y, c[4] if y % 2 == 1 else c[2])

    # Thick stepped bottom edge of the cream leaf stack (y=20..23, x=8..23)
    for x in range(8, 23):
        px(img, x, 20, c[3] if x < 18 else c[2])
    for x in range(8, 24):
        px(img, x, 21, c[6] if x < 17 else c[5])
        px(img, x, 22, c[2] if x < 17 else c[1])
        px(img, x, 23, c[5] if x < 17 else c[4])

    # 4. Single gold sun disk centered on the front leaf (center at x=15, y=14)
    # 5x5 round embossed gold disk (3-5-5-5-3) + subtle 1px solar ray pips
    disk_rows = {
        12: [(14, y_pal[3]), (15, y_pal[4]), (16, y_pal[2])],
        13: [(13, y_pal[3]), (14, y_pal[5]), (15, y_pal[4]), (16, y_pal[3]), (17, y_pal[1])],
        14: [(13, y_pal[4]), (14, y_pal[4]), (15, org[4]), (16, y_pal[3]), (17, y_pal[1])],
        15: [(13, y_pal[3]), (14, y_pal[3]), (15, y_pal[3]), (16, y_pal[2]), (17, y_pal[0])],
        16: [(14, y_pal[1]), (15, y_pal[2]), (16, y_pal[0])],
    }
    for dy, pts in disk_rows.items():
        for dx, col in pts:
            px(img, dx, dy, col)

    # Delicate 1px golden solar corona ticks around the sun disk
    ray_pips = [
        (15, 11, y_pal[2]),
        (15, 17, y_pal[1]),
        (12, 14, y_pal[2]),
        (18, 14, y_pal[1]),
        (12, 12, y_pal[3]),
        (18, 12, y_pal[2]),
        (12, 16, y_pal[2]),
        (18, 16, y_pal[1]),
    ]
    for rx, ry, col in ray_pips:
        px(img, rx, ry, col)

    # 5. Two chunky brass rings arching over the top ridge (left x=9..13, right x=18..22)
    ring_template = [
        ".000.",
        "05540",
        "05430",
        "04020",
        "04010",
        "0420.",
        "0320.",
        "0210.",
        ".00..",
    ]
    for rx in (9, 18):
        for dy, row in enumerate(ring_template):
            for dx, ch in enumerate(row):
                if ch == ".":
                    continue
                px(img, rx + dx, 1 + dy, y_pal[int(ch)])
        # Dark grommet punch shadow around ring entry hole on top leaf
        px(img, rx + 3, 8, c[0])

    return img


def make_scroll_bundle_footstool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    c = PAL["cream"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under the three rounded scroll bases
    hline(img, 5, 26, 29, ink[0])
    px(img, 4, 29, pav[0])
    px(img, 27, 29, pav[0])
    hline(img, 8, 23, 30, pav[0])
    hline(img, 11, 20, 30, ink[0])

    # 2. Squat bundle of three upright pale parchment cylinders (y=12..29)
    # Cylinders bulge out above (y=14..17) and below (y=23..26) the tight waist (y=18..22)
    for y in range(12, 30):
        is_bulge = y in (15, 16, 24, 25, 26)
        is_semi_bulge = y in (14, 17, 23)

        if is_bulge:
            xl, xr = 4, 27
        elif is_semi_bulge:
            xl, xr = 5, 26
        else:
            xl, xr = 5, 26

        # Vertical factor for bulge lighting and pinch shadows
        if y in (12, 13):
            v_bias = -2  # cushion overhang cast shadow
        elif y in (15, 16, 24, 25):
            v_bias = 1   # plump bright cylinder bulge
        elif y in (17, 18, 22, 23):
            v_bias = -1  # pinched shadow next to tight belt
        elif y >= 27:
            v_bias = -1  # lower rounded base
        else:
            v_bias = 0

        # Left cylinder (xl .. 11), bottom at y=28
        if y <= 28:
            if y == 28:
                hline(img, 6, 10, 28, c[0])
            else:
                l_start = 6 if y == 27 else xl
                px(img, l_start, y, c[0])
                for x in range(l_start + 1, 11):
                    if x <= l_start + 2:
                        base = 5
                    elif x <= 8:
                        base = 5
                    elif x == 9:
                        base = 4
                    else:
                        base = 2
                    shade = max(1, min(6, base + v_bias))
                    if x == 8 and 23 <= y <= 26:
                        shade = 3  # subtle vertical scroll paper-edge seam
                    px(img, x, y, c[shade])

        # Right cylinder (20 .. xr), bottom at y=28 (shaded darker on right)
        if y <= 28:
            if y == 28:
                hline(img, 21, 25, 28, c[0])
            else:
                r_end = 25 if y == 27 else xr
                px(img, r_end, y, c[0])
                for x in range(21, r_end):
                    if x <= 22:
                        base = 4
                    elif x == 23:
                        base = 3
                    else:
                        base = 2
                    shade = max(1, min(5, base + v_bias))
                    if x == 24 and 14 <= y <= 17:
                        shade = 2  # rolled paper seam
                    px(img, x, y, c[shade])

        # Center-front cylinder (11 .. 20), projecting 1px lower to y=29
        if y == 29:
            hline(img, 13, 18, 29, c[0])
        elif y == 28:
            px(img, 11, 28, c[0])
            px(img, 12, 28, c[0])
            for x in range(13, 19):
                px(img, x, 28, c[3] if x < 16 else c[2])
            px(img, 19, 28, c[0])
            px(img, 20, 28, c[0])
        else:
            px(img, 11, y, c[0])
            px(img, 20, y, c[0])
            for x in range(12, 20):
                if x == 12:
                    base = 4
                elif x in (13, 14, 15):
                    base = 5
                elif x in (16, 17):
                    base = 4
                elif x == 18:
                    base = 3
                else:
                    base = 2
                shade = max(1, min(6, base + v_bias))
                if x == 17 and y not in (12, 13):
                    shade = max(1, shade - 1)  # outer scroll sheet flap line
                px(img, x, y, c[shade])

    # 3. Broad dark belt cinching tightly around the waist (4px tall, curving down 1px in center)
    for x in range(5, 27):
        by = 19 if 12 <= x <= 19 else 18
        px(img, x, by, dw[0])
        px(img, x, by + 3, dw[0])

        if x in (5, 26):
            px(img, x, by + 1, dw[0])
            px(img, x, by + 2, dw[0])
            continue

        # Crease indentation where belt cinches between the 3 cylinders
        if x in (11, 20):
            px(img, x, by + 1, dw[1])
            px(img, x, by + 2, dw[0])
            px(img, x, by + 4 if x in (11, 20) else by + 3, dw[0])
            continue

        # Leather belt volume shading (top-left lit)
        if x < 11:
            top_c = dw[5] if x in (7, 8) else dw[4]
            bot_c = dw[3] if x < 9 else dw[2]
        elif x <= 19:
            top_c = dw[5] if x in (13, 14, 15) else dw[4]
            bot_c = dw[3] if x < 16 else dw[2]
        else:
            top_c = dw[3] if x < 24 else dw[2]
            bot_c = dw[2] if x < 23 else dw[1]

        px(img, x, by + 1, top_c)
        px(img, x, by + 2, bot_c)

    # Clean 1px step transitions on belt curve at x=11 and x=20
    px(img, 11, 22, dw[0])
    px(img, 20, 22, dw[0])

    # Dark leather keeper loop / cinch strap detail on the broad belt (x=17..18)
    vline(img, 16, 19, 22, dw[0])
    px(img, 17, 19, dw[0])
    px(img, 17, 20, dw[5])
    px(img, 17, 21, dw[3])
    px(img, 17, 22, dw[0])
    vline(img, 18, 19, 22, dw[1])

    # 4. Plump red leather cushion capping the bundle (y=2..13, x=3..28)
    cushion_bounds = {
        2: (9, 22),
        3: (6, 25),
        4: (4, 27),
        5: (3, 28),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (6, 25),
        13: (11, 20),
    }

    for y, (xl, xr) in cushion_bounds.items():
        if y == 2:
            hline(img, xl, xr, y, red[0])
            continue

        px(img, xl, y, red[0])
        px(img, xr, y, red[0])

        for x in range(xl + 1, xr):
            # Bottom outline check
            next_bounds = cushion_bounds.get(y + 1)
            if next_bounds is None or x < next_bounds[0] or x > next_bounds[1]:
                px(img, x, y, red[0])
                continue
            # Top outline check for shoulder pixels
            prev_bounds = cushion_bounds.get(y - 1)
            if prev_bounds is not None and (x < prev_bounds[0] or x > prev_bounds[1]):
                px(img, x, y, red[0])
                continue

            # Top plane of red leather cushion (y=3..9) vs overhanging front bolster (y=10..12)
            seam_y = 10 if 10 <= x <= 21 else 9
            if y < seam_y:
                dist_tl = (x - 9) ** 2 + ((y - 4) * 2.2) ** 2
                if dist_tl < 24:
                    col = red[5]
                elif dist_tl < 95:
                    col = red[4]
                elif x < 23:
                    col = red[3]
                else:
                    col = red[2]
            elif y == seam_y:
                # Stitched leather piping welt between top plane and front bolster
                if x < 15:
                    col = red[5] if x % 2 == 0 else red[4]
                elif x < 23:
                    col = red[4] if x % 2 == 0 else red[3]
                else:
                    col = red[2]
            else:
                # Rounded front cushion bolster overhanging the scrolls
                if x < 10:
                    col = red[3]
                elif x < 20:
                    col = red[2] if y < 12 else red[1]
                else:
                    col = red[1]
            px(img, x, y, col)

    # Two tailored leather button-tuft dimples on the top plane of the cushion
    for tx in (10, 20):
        px(img, tx, 6, red[1])
        px(img, tx + 1, 6, red[2])
        px(img, tx - 1, 5, red[2])
        px(img, tx, 7, red[5] if tx == 10 else red[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-rolled-map-rocker", (48, 32), make_rolled_map_rocker()),
        ("fa-library-flip-leaf-almanac", (32, 32), make_flip_leaf_almanac()),
        ("fa-library-scroll-bundle-footstool", (32, 32), make_scroll_bundle_footstool()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()