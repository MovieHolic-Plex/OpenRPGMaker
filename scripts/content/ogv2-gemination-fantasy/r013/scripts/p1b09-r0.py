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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(px, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = col


def hline(px, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, x, y, col)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    px = img.load()
    opaque = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def draw_asparagus_spear(px, x0, width, y_top, y_base, lean_dir=0):
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    pink = PAL["pink"]
    ink = PAL["ink"]
    roof = PAL["rooftile"]

    tip_h = 6 if width == 6 else 5
    stalk_start = y_top + tip_h

    # Green cylindrical stalk
    for y in range(stalk_start, y_base + 1):
        shift = 0
        if lean_dir != 0 and y < stalk_start + (y_base - stalk_start) // 2:
            shift = lean_dir
        sx = x0 + shift
        upper = y < stalk_start + 5
        lower = y > y_base - 3
        if width == 5:
            cols = [
                fol[0] if lower else fol[1],
                fol[6] if upper else fol[5],
                fol[4],
                fol[2] if lower else fol[3],
                fol[0],
            ]
        else:
            cols = [
                fol[0] if lower else fol[1],
                fol[6] if upper else fol[5],
                fol[4],
                fol[3],
                fol[2],
                fol[0],
            ]
        for dx, c in enumerate(cols):
            put(px, sx + dx, y, c)

    # Pointed violet bud tip
    tx = x0 + lean_dir
    if width == 5:
        # 5-row pointed violet spearhead
        put(px, tx + 2, y_top, pink[0])
        for dx, c in enumerate([pink[0], pink[3], ink[1]]):
            put(px, tx + 1 + dx, y_top + 1, c)
        for dx, c in enumerate([pink[0], pink[4], pink[1]]):
            put(px, tx + 1 + dx, y_top + 2, c)
        for dx, c in enumerate([pink[0], pink[3], pink[2], roof[1], ink[0]]):
            put(px, tx + dx, y_top + 3, c)
        for dx, c in enumerate([fol[1], pink[2], pink[1], roof[1], fol[0]]):
            put(px, tx + dx, y_top + 4, c)
        # Transition scales into green stalk
        put(px, x0 + lean_dir + 1, stalk_start, moss[4])
        put(px, x0 + lean_dir + 2, stalk_start, pink[1])
    else:
        # 6px-wide hero spear pointed violet tip
        put(px, tx + 2, y_top, pink[0])
        for dx, c in enumerate([pink[0], pink[4], ink[1]]):
            put(px, tx + 1 + dx, y_top + 1, c)
        for dx, c in enumerate([pink[0], pink[3], pink[2], ink[1]]):
            put(px, tx + 1 + dx, y_top + 2, c)
        for dx, c in enumerate([pink[0], pink[4], pink[2], pink[1], roof[1], ink[0]]):
            put(px, tx + dx, y_top + 3, c)
        for dx, c in enumerate([pink[0], pink[2], pink[3], pink[1], roof[1], ink[0]]):
            put(px, tx + dx, y_top + 4, c)
        for dx, c in enumerate([fol[1], moss[4], pink[2], moss[2], roof[1], fol[0]]):
            put(px, tx + dx, y_top + 5, c)

    # Soil emergence collar where spear pushes through dirt
    hline(px, x0, x0 + width - 1, y_base + 1, soil[0])
    put(px, x0 - 1, y_base, soil[4])
    put(px, x0, y_base + 1, soil[1])
    put(px, x0 + width, y_base, soil[2])


def build_asparagus_crown():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    soil = PAL["soil"]
    ink = PAL["ink"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    fol = PAL["foliage"]

    # Ground contact shadow underneath soil mound
    for y in range(25, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 14.0) ** 2 + ((y - 27.2) / 3.4) ** 2
            if d <= 1.0:
                put(px, x, y, ink[0] if (y >= 29 or x >= 25) else soil[0])

    # Composite 3/4 brown soil mound mask
    in_mound = [[False] * 32 for _ in range(32)]
    blobs = [
        (15.5, 24.0, 12.8, 5.4),
        (15.5, 21.5, 10.5, 3.8),
        (7.5, 24.6, 6.2, 4.0),
        (23.5, 24.8, 6.2, 4.0),
        (15.5, 26.2, 11.2, 3.6),
    ]
    for y in range(17, 30):
        for x in range(2, 30):
            for cx, cy, rx, ry in blobs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_mound[x][y] = True
                    break

    # Fill soil mound with 3/4 top-plane & front-face shading
    for y in range(17, 30):
        for x in range(2, 30):
            if not in_mound[x][y]:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and in_mound[nx][ny]):
                    edge = True
                    break
            if edge:
                put(px, x, y, soil[1] if (y <= 20 and x <= 14) else soil[0])
            else:
                # Top plane vs front slope of mound
                if y <= 22:
                    if x + (y - 18) * 2.0 < 20:
                        put(px, x, y, soil[4])
                    elif x < 24:
                        put(px, x, y, soil[3])
                    else:
                        put(px, x, y, soil[2])
                elif y <= 25:
                    if x < 11:
                        put(px, x, y, soil[3])
                    elif x < 22:
                        put(px, x, y, soil[2])
                    else:
                        put(px, x, y, soil[1])
                else:
                    put(px, x, y, soil[2] if x < 10 else soil[1])

    # Clod highlights & texture crevices on soil mound
    for cx, cy in ((6, 22), (7, 22), (10, 20), (11, 20), (9, 24), (19, 22), (12, 26)):
        put(px, cx, cy, soil[5] if cy <= 22 else soil[4])
    for cx, cy in ((8, 25), (9, 25), (20, 25), (21, 25), (24, 26), (15, 27), (16, 27)):
        put(px, cx, cy, soil[1] if cy <= 25 else soil[0])

    # Five stout spears of all-unequal heights pushing through the mound:
    # Back-left (tallest: top=2, base=20, h=19)
    draw_asparagus_spear(px, 8, 5, 2, 20, lean_dir=0)
    # Back-right (medium-tall: top=6, base=20, h=15)
    draw_asparagus_spear(px, 19, 5, 6, 20, lean_dir=0)
    # Far-left (medium-short: top=9, base=22, h=14)
    draw_asparagus_spear(px, 3, 5, 9, 22, lean_dir=-1)
    # Far-right (shortest: top=12, base=23, h=12)
    draw_asparagus_spear(px, 24, 5, 12, 23, lean_dir=1)

    # Subtle small bract ticks on flanking spears
    put(px, 9, 12, straw[4])
    put(px, 10, 13, straw[3])
    put(px, 20, 14, straw[4])
    put(px, 21, 15, straw[2])
    put(px, 4, 17, straw[4])
    put(px, 26, 19, straw[3])

    # Nearest foreground hero stalk (stoutest 6px wide: top=4, base=25, h=22)
    draw_asparagus_spear(px, 13, 6, 4, 25, lean_dir=0)

    # Three crisp pale triangular scales on the nearest green stalk (x=13..18)
    # Upper triangular scale (y=11..13)
    put(px, 15, 11, cream[6])
    put(px, 15, 12, cream[5])
    put(px, 16, 12, cream[4])
    put(px, 14, 13, cream[5])
    put(px, 15, 13, cream[4])
    put(px, 16, 13, straw[3])
    put(px, 15, 14, fol[2])
    put(px, 16, 14, fol[2])

    # Middle triangular scale (y=15..17)
    put(px, 16, 15, cream[6])
    put(px, 15, 16, cream[5])
    put(px, 16, 16, cream[4])
    put(px, 14, 17, cream[5])
    put(px, 15, 17, cream[4])
    put(px, 16, 17, straw[4])
    put(px, 17, 17, straw[2])
    put(px, 15, 18, fol[2])
    put(px, 16, 18, fol[1])

    # Lower triangular scale (y=20..22)
    put(px, 15, 20, cream[6])
    put(px, 15, 21, cream[5])
    put(px, 16, 21, cream[4])
    put(px, 14, 22, cream[5])
    put(px, 15, 22, cream[4])
    put(px, 16, 22, straw[3])
    put(px, 17, 22, straw[2])
    put(px, 15, 23, fol[2])
    put(px, 16, 23, fol[1])

    # Foreground pushed-up soil clods framing hero stalk base
    put(px, 12, 25, soil[4])
    put(px, 13, 26, soil[3])
    put(px, 14, 26, soil[0])
    put(px, 17, 26, soil[0])
    put(px, 18, 26, soil[1])
    put(px, 19, 25, soil[2])

    return img


def build_giant_pumpkin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    soil = PAL["soil"]
    ink = PAL["ink"]
    org = PAL["orange"]
    crm = PAL["cream"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    straw = PAL["straw"]

    # Soil bed and heavy contact shadow under the giant pumpkin
    soil_blobs = [
        (15.5, 25.8, 14.5, 4.4),
        (5.5, 25.2, 4.8, 3.3),
        (25.8, 25.4, 4.8, 3.3),
        (15.5, 27.2, 12.2, 3.0),
    ]
    in_soil = [[False] * 32 for _ in range(32)]
    for y in range(21, 31):
        for x in range(1, 31):
            for cx, cy, rx, ry in soil_blobs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_soil[x][y] = True
                    break

    for y in range(21, 31):
        for x in range(1, 31):
            if not in_soil[x][y]:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and in_soil[nx][ny]):
                    edge = True
                    break
            if edge:
                put(px, x, y, ink[0] if (y >= 29 and x >= 12) else soil[0])
            else:
                if y <= 24 and x < 10:
                    put(px, x, y, soil[4])
                elif y <= 26 and x < 16:
                    put(px, x, y, soil[3])
                elif x < 23 and y <= 27:
                    put(px, x, y, soil[2])
                else:
                    put(px, x, y, soil[1])

    # Soil pebble/clod details around outer skirt
    for cx, cy, c in (
        (3, 24, soil[5]),
        (4, 25, soil[4]),
        (7, 28, soil[3]),
        (28, 25, soil[3]),
        (27, 26, soil[2]),
        (22, 28, soil[0]),
    ):
        put(px, cx, cy, c)

    # Rib groove angles converging at stem navel (15.5, 10.2)
    nav_x, nav_y = 15.5, 10.2
    grooves_deg = [-166.0, -122.0, -58.0, -14.0, 32.0, 72.0, 108.0, 148.0]

    def rib_info(x, y):
        # Tuck lower belly ribs inward so pumpkin feels heavy and rounded
        tuck = 1.0 + 0.20 * max(0.0, (y - 17.5) / 8.5) ** 2
        ux = (x - nav_x) * tuck
        uy = (y - nav_y) * 1.38
        ang = math.degrees(math.atan2(uy, ux))
        best_da = 999.0
        signed_da = 0.0
        half_sec = 22.0
        for i, g in enumerate(grooves_deg):
            da = (ang - g + 180.0) % 360.0 - 180.0
            if abs(da) < best_da:
                best_da = abs(da)
                signed_da = da
                next_g = grooves_deg[(i + 1) % len(grooves_deg)]
                prev_g = grooves_deg[(i - 1) % len(grooves_deg)]
                span = (next_g - g) % 360.0 if da >= 0 else (g - prev_g) % 360.0
                half_sec = max(14.0, span * 0.5)
        t = min(1.0, best_da / half_sec)
        r_nav = math.hypot(x - nav_x, (y - nav_y) * 1.3)
        return t, signed_da, r_nav

    # Flattened scalloped pumpkin silhouette mask (x=2..29, y=6..26)
    in_pump = [[False] * 32 for _ in range(32)]
    for y in range(6, 27):
        for x in range(2, 30):
            t, _, _ = rib_info(x, y)
            dx = (x - 15.5) / 13.6
            if y < 16.5:
                dy = (y - 16.5) / 10.3
            else:
                # Flattened heavy bottom resting on soil
                dy = (y - 16.5) / 9.9
            # Slight heavy squash widening low on the sides + scalloped lobes
            squash_d = (dx ** 2) * (1.0 - 0.10 * max(0.0, dy)) + (abs(dy) ** 2.15)
            lobe_allow = 0.90 + 0.12 * (t ** 0.7)
            # Slight back-center dip behind stem
            if y == 6 and 13 <= x <= 18:
                lobe_allow -= 0.08
            if squash_d <= lobe_allow:
                in_pump[x][y] = True

    # Contact shadow ring directly beneath overhanging pumpkin ribs
    for x in range(4, 28):
        for y in range(25, 29):
            if not in_pump[x][y] and (y - 1 >= 0 and in_pump[x][y - 1]):
                put(px, x, y, ink[0] if x >= 14 else soil[0])
                if y + 1 < 30 and in_soil[x][y + 1]:
                    put(px, x, y + 1, soil[0])

    # Render pumpkin ribs, 3/4 top basin, and broad lower-front cream patch
    for y in range(6, 27):
        for x in range(2, 30):
            if not in_pump[x][y]:
                continue
            t, signed_da, r_nav = rib_info(x, y)

            # Broad cream patch on lower front (spans across front 3 lobes)
            patch_d = ((x - 15.0) / 7.9) ** 2 + ((y - 22.9 + 0.85 * t) / 4.2) ** 2
            in_cream = y >= 17 and patch_d <= 0.84
            in_blend = y >= 17 and (0.84 < patch_d <= 1.08)

            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and in_pump[nx][ny]):
                    edge = True
                    break

            if edge:
                if in_cream and y <= 25 and x <= 18:
                    put(px, x, y, crm[0])
                elif y <= 9 and x <= 14:
                    put(px, x, y, org[1])
                else:
                    put(px, x, y, org[0])
                continue

            # 3D lighting combining oblate dome + individual rib curvature + sunken basin
            nx_d = (x - 15.5) / 13.5
            ny_d = (y - 13.8) / 12.2
            rib_tilt = -0.26 * (1.0 - t) * (1.0 if signed_da > 0 else -1.0)
            nx_s = nx_d + rib_tilt
            ny_s = ny_d
            nz_s = math.sqrt(max(0.08, 1.0 - min(0.92, nx_s * nx_s + ny_s * ny_s)))
            lit = -0.52 * nx_s - 0.60 * ny_s + 0.61 * nz_s

            # Sunken calyx basin around (15.5, 10.2)
            if r_nav < 3.6:
                lit -= (3.6 - r_nav) * 0.14

            is_groove = (t < 0.17 and r_nav >= 1.8)

            if in_cream:
                if is_groove:
                    put(px, x, y, crm[1] if (x > 16 or y >= 24) else crm[2])
                else:
                    if lit > 0.56:
                        put(px, x, y, crm[6])
                    elif lit > 0.36:
                        put(px, x, y, crm[5])
                    elif lit > 0.16:
                        put(px, x, y, crm[4])
                    elif lit > -0.04:
                        put(px, x, y, crm[3])
                    else:
                        put(px, x, y, crm[2])
            elif in_blend:
                if is_groove:
                    put(px, x, y, org[1] if x > 16 else crm[1])
                else:
                    if lit > 0.45:
                        put(px, x, y, yel[4])
                    elif lit > 0.20:
                        put(px, x, y, yel[3])
                    else:
                        put(px, x, y, crm[2] if y >= 24 else org[3])
            else:
                if is_groove:
                    put(px, x, y, org[1] if (y < 18 and x < 21) else org[0])
                else:
                    if lit > 0.72:
                        put(px, x, y, org[5])
                    elif lit > 0.48:
                        put(px, x, y, org[4])
                    elif lit > 0.20:
                        put(px, x, y, org[3])
                    elif lit > -0.06:
                        put(px, x, y, org[2])
                    else:
                        put(px, x, y, org[1])

    # Crisp hand-tuned rib convergence lines into the stem basin
    for gx, gy, c in (
        (13, 10, org[1]),
        (12, 9, org[1]),
        (14, 11, org[0]),
        (13, 12, org[1]),
        (17, 11, org[0]),
        (18, 12, org[0]),
        (18, 10, org[0]),
        (19, 9, org[1]),
        (14, 8, org[1]),
        (17, 8, org[1]),
    ):
        put(px, gx, gy, c)

    # Stem cast shadow inside sunken navel
    for sx, sy in ((17, 11), (18, 11), (18, 10), (16, 12)):
        put(px, sx, sy, org[0])

    # Crooked green stem rising from basin (14..17, 10..11) and hooking right to (21, 5)
    stem_outline = [
        (13, 10), (14, 11), (15, 11), (16, 11), (17, 11), (18, 10),
        (13, 9), (17, 9), (13, 8), (17, 8), (14, 7), (18, 7),
        (14, 6), (19, 7), (15, 5), (20, 7), (16, 4), (17, 4),
        (18, 4), (19, 4), (20, 4), (21, 5), (21, 6), (21, 7),
    ]
    for sx, sy in stem_outline:
        put(px, sx, sy, fol[0])

    stem_fill = [
        # Flared pentagonal base
        (14, 10, moss[3]), (15, 10, moss[2]), (16, 10, fol[2]), (17, 10, fol[1]),
        (14, 9, moss[4]), (15, 9, moss[3]), (16, 9, moss[1]),
        # Rising vertical neck
        (14, 8, moss[4]), (15, 8, moss[3]), (16, 8, fol[2]),
        (15, 7, moss[4]), (16, 7, moss[2]), (17, 7, fol[2]),
        # Crooked bend hooking right
        (15, 6, moss[4]), (16, 6, moss[3]), (17, 6, moss[2]), (18, 6, fol[2]), (19, 6, fol[2]),
        (16, 5, moss[4]), (17, 5, moss[4]), (18, 5, moss[3]), (19, 5, moss[2]),
        # Woody cut tip face on right end
        (20, 5, straw[4]), (20, 6, straw[2]),
    ]
    for sx, sy, col in stem_fill:
        put(px, sx, sy, col)

    return img


def draw_jagged_silver_leaf(px, x0, y0, x1, y1, upper_lit=True):
    steel = PAL["steel"]
    cw = PAL["coolwhite"]

    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 1.0:
        return
    ux, uy = dx / length, dy / length
    nx, ny = -uy, ux

    blade_pts = {}
    steps = int(length * 4) + 1
    for i in range(steps + 1):
        s = (i / steps) * length
        t = s / length
        # Tapered profile with 3 pairs of sharp spiky artichoke leaf teeth
        base_w = 2.1 * math.sin(math.pi * (t ** 0.72))
        tooth_wave = abs(math.sin(t * math.pi * 3.2))
        half_w = base_w * (0.48 + 0.82 * (tooth_wave ** 1.6))
        if t > 0.88:
            half_w = max(0.35, (1.0 - t) * 5.0)

        cx = x0 + ux * s
        cy = y0 + uy * s
        span = int(math.ceil(half_w + 0.6))
        for k in range(-span * 2, span * 2 + 1):
            pd = k * 0.5
            if abs(pd) <= half_w:
                ix = int(round(cx + nx * pd))
                iy = int(round(cy + ny * pd))
                if 0 <= ix < 32 and 0 <= iy < 32:
                    prev = blade_pts.get((ix, iy))
                    if prev is None or abs(pd) < abs(prev[0]):
                        blade_pts[(ix, iy)] = (pd, t)

    # Dark steel[0] outline around jagged silver leaf silhouette
    for (ix, iy) in blade_pts:
        for ox, oy in ((ix - 1, iy), (ix + 1, iy), (ix, iy - 1), (ix, iy + 1)):
            if (ox, oy) not in blade_pts:
                put(px, ox, oy, steel[0])

    # Silvery blade shading with bright central vein & bright tooth tips
    for (ix, iy), (pd, t) in blade_pts.items():
        # Determine whether pixel sits on top-left lit side of midrib
        wx = nx * pd
        wy = ny * pd
        side_lit = (-0.6 * wx - 0.8 * wy) >= 0.0
        if abs(pd) <= 0.55 and t < 0.88:
            col = cw[5] if upper_lit else cw[4]
        elif t < 0.22:
            col = cw[1] if side_lit else cw[0]
        elif side_lit:
            col = cw[4] if (upper_lit or abs(pd) > 1.4) else cw[3]
        else:
            col = cw[2] if upper_lit else cw[1]
        put(px, ix, iy, col)


def draw_bud_scale(px, cx, y_top, y_bot, half_w, is_violet=False, purple_tip=False):
    fol = PAL["foliage"]
    moss = PAL["moss"]
    pink = PAL["pink"]
    roof = PAL["rooftile"]
    ink = PAL["ink"]

    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        ty = (y - y_top) / h
        # Pointed-arch artichoke bract shape
        cur_hw = half_w * (0.32 + 0.68 * (ty ** 0.55))
        x_min = int(round(cx - cur_hw))
        x_max = int(round(cx + cur_hw))
        for x in range(x_min, x_max + 1):
            # Global cylinder light across the fist-shaped bud (top-left light)
            g_nx = (x - 15.5) / 9.0
            l_nx = (x - cx) / max(1.0, cur_hw + 0.5)
            lit = -0.58 * g_nx - 0.28 * l_nx + 0.35 * (1.0 - ty)

            on_side = (x == x_min or x == x_max) and y > y_top
            on_top = (y == y_top) or (y == y_top + 1 and (x == x_min or x == x_max))

            if is_violet:
                if y == y_top and x == int(round(cx)):
                    # Crisp dark occlusion pixel directly above apex
                    put(px, x, y - 1, ink[0])
                if on_top:
                    col = pink[4] if lit > 0.25 else (pink[3] if lit > -0.15 else pink[2])
                elif on_side and x == x_max:
                    col = pink[0]
                elif on_side and x == x_min and cx < 11:
                    col = pink[0]
                else:
                    if lit > 0.38:
                        col = pink[3]
                    elif lit > 0.08:
                        col = pink[2]
                    elif lit > -0.22:
                        col = pink[1]
                    else:
                        col = roof[1]
                put(px, x, y, col)
            else:
                # 1px dark occlusion crease on the row above this overlapping scale
                if on_top and y - 1 >= 4:
                    put(px, x, y - 1, fol[0] if x >= 16 else fol[1])

                if y == y_top and purple_tip and abs(x - cx) <= 1.1:
                    col = pink[2] if lit > 0.15 else roof[1]
                elif on_top:
                    col = moss[5] if lit > 0.25 else (moss[4] if lit > -0.15 else moss[2])
                elif on_side and x == x_max:
                    col = fol[0] if cx > 19 else fol[1]
                elif on_side and x == x_min:
                    col = fol[0] if cx < 11 else fol[2]
                else:
                    if lit > 0.36:
                        col = moss[3]
                    elif lit > 0.10:
                        col = fol[4]
                    elif lit > -0.18:
                        col = fol[3]
                    else:
                        col = fol[2]
                put(px, x, y, col)


def build_artichoke():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    ink = PAL["ink"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    pink = PAL["pink"]
    roof = PAL["rooftile"]

    # Ground contact shadow & soil glimpses beneath rosette
    for y in range(23, 31):
        for x in range(3, 29):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 26.8) / 3.6) ** 2
            if d <= 1.0:
                if y >= 28 or x >= 22:
                    put(px, x, y, ink[0])
                elif d > 0.72:
                    put(px, x, y, soil[0])
                else:
                    put(px, x, y, soil[1])

    # Back & lateral jagged silver leaves of the rosette
    back_leaves = [
        (12, 17, 2, 13, True),
        (19, 17, 29, 13, False),
        (11, 19, 1, 19, True),
        (20, 19, 30, 19, False),
        (11, 21, 2, 25, True),
        (20, 21, 29, 25, False),
    ]
    for x0, y0, x1, y1, lit_flag in back_leaves:
        draw_jagged_silver_leaf(px, x0, y0, x1, y1, upper_lit=lit_flag)

    # Foreground jagged silver leaves radiating below the bud base (y >= 22)
    front_leaves = [
        (13, 22, 5, 29, True),
        (18, 22, 26, 29, False),
        (14, 22, 11, 30, True),
        (17, 22, 20, 30, False),
    ]
    for x0, y0, x1, y1, lit_flag in front_leaves:
        draw_jagged_silver_leaf(px, x0, y0, x1, y1, upper_lit=lit_flag)

    # Fist-shaped bud core silhouette (x=7..24, y=2..22)
    in_bud = [[False] * 32 for _ in range(32)]
    for y in range(2, 23):
        if y <= 11:
            # Rounded fist top crown
            ty = (11.5 - y) / 9.5
            hw = 8.4 * math.sqrt(max(0.0, 1.0 - 0.78 * (ty ** 2.1)))
        else:
            # Swollen middle tapering slightly into rosette base
            ty = (y - 11.5) / 11.0
            hw = 8.6 * (1.0 - 0.28 * (ty ** 1.8))
        x_lo = int(round(15.5 - hw))
        x_hi = int(round(15.5 + hw))
        for x in range(x_lo, x_hi + 1):
            in_bud[x][y] = True

    # Base under-fill of bud (violet top half, green lower half)
    for y in range(2, 23):
        for x in range(6, 26):
            if not in_bud[x][y]:
                continue
            if y <= 11:
                put(px, x, y, pink[2] if x < 15 else (pink[1] if x < 19 else roof[1]))
            else:
                put(px, x, y, fol[4] if x < 15 else (fol[3] if x < 19 else fol[2]))

    # 3/4 Top Plane of the Violet Fist Bud (y=2..8): concentric tightly closed violet whorl
    hline(px, 12, 19, 2, pink[0])
    for dx, c in enumerate([pink[0], pink[3], pink[4], pink[3], pink[2], pink[1], roof[1], pink[0]]):
        put(px, 12 + dx, 3, c)
    for dx, c in enumerate([pink[0], pink[4], pink[2], pink[0], ink[0], pink[2], pink[1], roof[1], ink[0]]):
        put(px, 11 + dx, 4, c)
    # Spiral inner crown apex at y=5..6 showing top plane clearly
    for dx, c in enumerate([pink[3], pink[1], pink[4], pink[3], ink[0], pink[0], pink[2], roof[1], pink[1]]):
        put(px, 11 + dx, 5, c)
    for dx, c in enumerate([pink[2], pink[4], pink[3], pink[2], pink[3], pink[1], roof[1], pink[1]]):
        put(px, 12 + dx, 6, c)

    # Upper-front violet bud bract tiers (y=6..12) rising above green rows
    for cx, hw in ((10.5, 2.0), (14.0, 2.3), (17.5, 2.3), (20.8, 2.0)):
        draw_bud_scale(px, cx, 6, 10, hw, is_violet=True)
    for cx, hw in ((9.5, 2.0), (12.5, 2.3), (15.8, 2.4), (19.0, 2.3), (21.8, 2.0)):
        draw_bud_scale(px, cx, 8, 12, hw, is_violet=True)

    # THREE BROAD ROWS OF OVERLAPPING GREEN SCALES FACING FORWARD:
    # Row 3 (Upper green scale row, y=10..15)
    for cx, y0, hw in ((8.8, 11, 1.9), (22.2, 11, 1.9), (12.8, 10, 2.8), (18.2, 10, 2.8)):
        draw_bud_scale(px, cx, y0, 15, hw, is_violet=False, purple_tip=True)

    # Row 2 (Middle broad green scale row, y=14..19, staggered)
    for cx, y0, hw in ((8.2, 15, 1.7), (22.8, 15, 1.7), (11.2, 14, 2.7), (19.8, 14, 2.7), (15.5, 14, 3.1)):
        draw_bud_scale(px, cx, y0, 19, hw, is_violet=False, purple_tip=False)

    # Row 1 (Lower broad green scale row, y=18..22, cupping the base)
    for cx, y0, hw in ((9.5, 18, 2.2), (21.5, 18, 2.2), (13.4, 18, 2.8), (17.6, 18, 2.8)):
        draw_bud_scale(px, cx, y0, 22, hw, is_violet=False, purple_tip=False)

    # Enforce crisp material-matched outer outline on the fist-shaped bud
    for y in range(2, 23):
        for x in range(6, 26):
            if not in_bud[x][y]:
                continue
            edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and in_bud[nx][ny]):
                    edge = True
                    break
            if edge:
                if y <= 10:
                    put(px, x, y, pink[0] if x < 20 else ink[0])
                else:
                    put(px, x, y, fol[1] if (x <= 9 and y <= 16) else fol[0])

    # Extra crisp base collar shading where lower scale row meets silver rosette
    hline(px, 11, 20, 22, fol[0])
    put(px, 12, 21, fol[2])
    put(px, 19, 21, fol[1])
    put(px, 13, 19, moss[4])
    put(px, 15, 15, moss[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-garden-asparagus-crown": build_asparagus_crown(),
        "fa-garden-giant-pumpkin": build_giant_pumpkin(),
        "fa-garden-artichoke": build_artichoke(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()