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


def hex_to_rgba(hex_str: str) -> tuple:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put_px(img: Image.Image, x: int, y: int, rgba: tuple) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hspan(img: Image.Image, y: int, x0: int, x1: int, rgba: tuple) -> None:
    if 0 <= y < img.height:
        lo = max(0, x0)
        hi = min(img.width - 1, x1)
        for x in range(lo, hi + 1):
            img.putpixel((x, y), rgba)


def validate_sprite(img: Image.Image, expected_size: tuple) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_acorn_pouffe() -> Image.Image:
    """32x16: Shallow dark acorn cup flat on floor with domed moss-green cushion above scalloped rim."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    moss = RAMPS["moss"]
    dw = RAMPS["darkwood"]
    sh = RAMPS["asphalt"]

    # Soft opaque ground contact shadow (shifted slightly down-right for top-left light)
    hspan(img, 14, 5, 27, sh[1])
    hspan(img, 14, 7, 25, sh[0])
    hspan(img, 15, 6, 26, sh[1])
    hspan(img, 15, 8, 24, sh[0])

    # Domed moss-green cushion (top plane y=1..6 clearly visible, front belly tucking to y=9)
    cushion_rows = {
        1: (11, 20),
        2: (8, 23),
        3: (6, 25),
        4: (5, 26),
        5: (4, 27),
        6: (4, 27),
        7: (4, 27),
        8: (5, 26),
        9: (6, 25),
    }
    for y, (x0, x1) in cushion_rows.items():
        for x in range(x0, x1 + 1):
            is_border = (y == 1) or (x == x0) or (x == x1)
            if y == 2 and (x <= 10 or x >= 21):
                is_border = True
            if y == 3 and (x <= 7 or x >= 24):
                is_border = True
            if is_border:
                put_px(img, x, y, moss[0])
            else:
                # Radial 3/4 dome lighting from top-left (focus ~ 12.0, 3.6)
                dx = (x - 12.0) / 9.5
                dy = (y - 3.6) / 4.2
                d = math.hypot(dx, dy)
                if d < 0.36 and y <= 4:
                    col = moss[5]
                elif d < 0.72 and y <= 6:
                    col = moss[4]
                elif d < 1.08 and x <= 22:
                    col = moss[3]
                elif d < 1.38 and x <= 24 and y <= 7:
                    col = moss[2]
                else:
                    col = moss[1]
                put_px(img, x, y, col)

    # Organic moss tuft texture & plush center dimple on top plane
    put_px(img, 14, 4, moss[5])
    put_px(img, 15, 4, moss[2])
    put_px(img, 16, 4, moss[3])
    put_px(img, 10, 5, moss[4])
    put_px(img, 9, 6, moss[3])
    put_px(img, 18, 3, moss[4])
    put_px(img, 20, 5, moss[2])
    put_px(img, 22, 6, moss[1])
    put_px(img, 13, 6, moss[3])

    # Back-side ears of the acorn cup cradling left & right edges of the cushion in 3/4 perspective
    for x, y, c in [
        (3, 6, dw[0]), (4, 6, dw[0]),
        (2, 7, dw[0]), (3, 7, dw[5]), (4, 7, dw[3]),
        (27, 6, dw[0]), (28, 6, dw[0]),
        (27, 7, dw[1]), (28, 7, dw[3]), (29, 7, dw[0]),
    ]:
        put_px(img, x, y, c)

    # Scalloped front rim y_top per column x=2..29 (6 distinct rounded scallops curving in 3/4 arc)
    # Peaks rise upward, valleys dip 1px lower; sweeping lower in center (y=8..9) and higher at sides (y=6..7)
    rim_top = {
        2: 7, 3: 6, 4: 6, 5: 7,
        6: 8, 7: 7, 8: 7, 9: 7, 10: 8,
        11: 9, 12: 8, 13: 8, 14: 8, 15: 9,
        16: 9, 17: 8, 18: 8, 19: 8, 20: 9,
        21: 8, 22: 7, 23: 7, 24: 7, 25: 8,
        26: 7, 27: 6, 28: 6, 29: 7,
    }
    cup_bounds = {
        8: (2, 29),
        9: (2, 29),
        10: (3, 28),
        11: (4, 27),
        12: (5, 26),
        13: (7, 24),
        14: (9, 22),
    }

    # Fill shallow acorn cup body below scalloped rim down to flat base at y=14
    for x in range(2, 30):
        yt = rim_top[x]
        # Find lowest row for this column x
        yb = yt
        for row_y in range(8, 15):
            lo, hi = cup_bounds[row_y]
            if lo <= x <= hi:
                yb = max(yb, row_y)

        for y in range(yt, yb + 1):
            # Outer silhouette and upper scallop outline use darkwood[0]
            on_top_rim = (y == yt)
            on_bottom = (y == 14) or (y in cup_bounds and (x == cup_bounds[y][0] or x == cup_bounds[y][1]))
            if y < 8 and (x == 2 or x == 29):
                on_bottom = True

            if on_top_rim or on_bottom:
                put_px(img, x, y, dw[0])
            else:
                # Shade shallow cup with top-left light + diamond acorn-scale texture
                if y == yt + 1:
                    # Bright scalloped rim lip
                    if x < 12:
                        col = dw[5]
                    elif x < 19:
                        col = dw[4]
                    elif x < 25:
                        col = dw[3]
                    else:
                        col = dw[2]
                    # Subtle valley separation ticks between scallops
                    if x in (6, 11, 16, 21, 25):
                        col = dw[2] if x < 18 else dw[1]
                else:
                    # Cross-hatched woody acorn cup scales
                    checker = ((x + (y % 2) * 2) % 4)
                    if y >= 13:
                        col = dw[2] if (x < 15 and checker in (1, 2)) else dw[1]
                    elif x < 11:
                        col = dw[4] if checker in (0, 1) else dw[3]
                        if checker == 3:
                            col = dw[2]
                    elif x < 20:
                        col = dw[3] if checker in (0, 1) else dw[2]
                        if checker == 3:
                            col = dw[1]
                    else:
                        col = dw[2] if checker == 0 else dw[1]
                put_px(img, x, y, col)

    # Extra crisp cushion contact tuck right above rim valleys
    for vx in (6, 10, 11, 15, 16, 20, 21, 25):
        vy = rim_top[vx] - 1
        if vy >= 5:
            put_px(img, vx, vy, moss[1])

    return img


def draw_birch_dressing_screen() -> Image.Image:
    """48x32: Three white birchbark panels spread from a low wooden hinge like a half-open fan, middle rising to leaf point."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wh = RAMPS["white"]
    wd = RAMPS["wood"]
    yl = RAMPS["yellow"]
    sh = RAMPS["asphalt"]

    # Ground contact shadow following 3/4 curved fan footprint
    hspan(img, 27, 7, 15, sh[1])
    hspan(img, 27, 33, 41, sh[1])
    hspan(img, 28, 9, 39, sh[1])
    hspan(img, 28, 14, 34, sh[0])
    hspan(img, 29, 13, 35, sh[1])
    hspan(img, 29, 15, 33, sh[0])
    hspan(img, 30, 14, 34, sh[0])
    hspan(img, 31, 17, 32, sh[1])

    # Left & Right angled fan panels (y_top .. y_bot per column)
    # Left panel x=2..19; Right panel symmetric at 47 - x (x=28..45)
    wing_cols = {
        2: (10, 12),
        3: (8, 14),
        4: (7, 16),
        5: (6, 17),
        6: (6, 18),
        7: (5, 19),
        8: (5, 20),
        9: (5, 21),
        10: (5, 22),
        11: (5, 22),
        12: (6, 23),
        13: (6, 24),
        14: (7, 24),
        15: (7, 25),
        16: (8, 25),
        17: (8, 25),
        18: (9, 25),
        19: (9, 25),
    }

    # Draw Left Birchbark Fan Panel
    for x, (yt, yb) in wing_cols.items():
        for y in range(yt, yb + 1):
            if x == 2 or y == yt:
                put_px(img, x, y, wh[0])
            elif y >= yb - 1:
                # Wooden lower fan-stave rib radiating from hinge along bottom edge
                if y == yb:
                    put_px(img, x, y, wd[0])
                else:
                    put_px(img, x, y, wd[5] if x < 12 else wd[4])
            elif y <= yt + 3:
                # 3/4 top-down upper thickness & overarching leaf canopy plane (top ~30% of panel)
                if y == yt + 1:
                    put_px(img, x, y, wh[6])
                elif y == yt + 2:
                    put_px(img, x, y, wh[6] if x < 13 else wh[5])
                else:
                    # Subtle bevel ridge separating top plane from front face
                    put_px(img, x, y, wh[3] if (x + y) % 3 == 0 else wh[5])
            else:
                # Vertical birchbark front face (lit from top-left)
                put_px(img, x, y, wh[5] if (x + y < 27) else wh[4])

    # Draw Right Birchbark Fan Panel (shaded slightly darker due to top-left light)
    for lx, (yt, yb) in wing_cols.items():
        x = 47 - lx
        for y in range(yt, yb + 1):
            if lx == 2 or y == yt:
                put_px(img, x, y, wh[0])
            elif y >= yb - 1:
                # Wooden lower fan-stave rib radiating from hinge
                if y == yb:
                    put_px(img, x, y, wd[0])
                else:
                    put_px(img, x, y, wd[3] if lx > 10 else wd[2])
            elif y <= yt + 3:
                # 3/4 top-down upper thickness & overarching leaf canopy plane
                if y == yt + 1:
                    put_px(img, x, y, wh[5])
                elif y == yt + 2:
                    put_px(img, x, y, wh[4])
                else:
                    put_px(img, x, y, wh[2] if (x + y) % 3 == 0 else wh[4])
            else:
                # Shaded right panel front face
                put_px(img, x, y, wh[3] if lx > 8 else wh[2])

    # Angled central leaf-vein / wooden radial spline on left & right fan panels
    for step in range(1, 10):
        lx = 18 - step
        ly = 23 - int(step * 0.95)
        put_px(img, lx, ly, wd[4] if step < 5 else wh[3])
        rx = 29 + step
        ry = 23 - int(step * 0.95)
        put_px(img, rx, ry, wd[3] if step < 5 else wh[2])

    # Taller Middle Birchbark Panel rising to a crisp leaf point at y=1
    mid_bounds = {
        1: (23, 24),
        2: (22, 25),
        3: (21, 26),
        4: (20, 27),
        5: (19, 28),
        6: (18, 29),
        7: (17, 30),
        8: (16, 31),
        9: (16, 31),
        10: (15, 32),
        11: (15, 32),
        12: (15, 32),
        13: (15, 32),
        14: (16, 31),
        15: (16, 31),
        16: (17, 30),
        17: (17, 30),
        18: (18, 29),
        19: (18, 29),
        20: (19, 28),
        21: (19, 28),
        22: (20, 27),
        23: (20, 27),
    }

    # Cast 1-2px overlap drop-shadow from taller middle panel onto side fan wings
    for y in range(8, 23):
        x0, x1 = mid_bounds[y]
        if y >= 9:
            put_px(img, x0 - 1, y, wh[2])
        put_px(img, x1 + 1, y, wh[1])
        if y >= 11:
            put_px(img, x1 + 2, y, wh[2])

    for y, (x0, x1) in mid_bounds.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x == x0 or x == x1:
                put_px(img, x, y, wh[0])
            else:
                # Distance from upper leaf edge for 3/4 top bevel & forward-arching upper canopy (y=2..9)
                edge_dist = min(x - x0, x1 - x)
                if y <= 8 or (y <= 10 and edge_dist <= 2):
                    # Upper 3/4 overarching leaf plane (~33% of panel height)
                    if x <= 23:
                        col = wh[6]
                    elif x <= 26:
                        col = wh[5]
                    else:
                        col = wh[4]
                    if y in (8, 9) and edge_dist > 2:
                        col = wh[5] if x <= 24 else wh[4]
                else:
                    # Front birchbark face below canopy curve
                    if x <= 21:
                        col = wh[5]
                    elif x <= 26:
                        col = wh[4]
                    else:
                        col = wh[3]
                put_px(img, x, y, col)

    # Central embossed leaf midrib & wooden spline rising into middle panel
    for y in range(4, 16):
        put_px(img, 23, y, wh[6])
        put_px(img, 24, y, wh[3] if y > 8 else wh[4])
    for y in range(16, 23):
        put_px(img, 23, y, wd[5])
        put_px(img, 24, y, wd[3])

    # Crisp horizontal birchbark lenticel markings across all three panels
    # Left panel lenticels
    for x, y, col in [
        (6, 10, wh[1]), (7, 10, wd[1]), (8, 10, wh[0]),
        (10, 12, wh[0]), (11, 12, wd[1]), (12, 12, wd[1]), (13, 12, wh[1]),
        (5, 13, wh[1]), (6, 13, wh[0]),
        (9, 15, wh[1]), (10, 15, wd[1]), (11, 15, wh[0]),
        (11, 18, wh[1]), (12, 18, wh[0]), (13, 18, wh[1]),
        (14, 20, wh[0]),
    ]:
        put_px(img, x, y, col)

    # Middle panel lenticels
    for x, y, col in [
        (21, 6, wh[2]), (22, 6, wh[1]),
        (25, 8, wh[1]), (26, 8, wd[1]), (27, 8, wh[0]),
        (17, 10, wh[0]), (18, 10, wd[1]), (19, 10, wd[1]), (20, 10, wh[1]),
        (26, 12, wh[1]), (27, 12, wh[0]), (28, 12, wd[1]), (29, 12, wh[0]),
        (18, 14, wh[1]), (19, 14, wh[0]), (20, 14, wh[2]),
        (25, 15, wh[0]), (26, 15, wd[1]), (27, 15, wh[0]), (28, 15, wh[1]),
        (19, 18, wh[0]), (20, 18, wd[1]), (21, 18, wh[1]),
        (25, 19, wh[1]), (26, 19, wh[0]),
    ]:
        put_px(img, x, y, col)

    # Right panel lenticels
    for x, y, col in [
        (35, 10, wh[0]), (36, 10, wd[1]), (37, 10, wd[1]), (38, 10, wh[1]),
        (40, 12, wh[1]), (41, 12, wh[0]), (42, 12, wh[1]),
        (34, 14, wh[1]), (35, 14, wh[0]), (36, 14, wh[1]),
        (36, 16, wh[0]), (37, 16, wd[1]), (38, 16, wd[1]), (39, 16, wh[0]),
        (34, 19, wh[0]), (35, 19, wd[1]),
    ]:
        put_px(img, x, y, col)

    # Low Wooden Hinge pedestal at bottom center (y=21..29, x=14..33)
    # 3 radial wooden hinge clasps gripping the bases of the 3 panels + clear 3/4 top hub plane + front apron & feet
    hinge_rows = {
        21: (21, 26),
        22: (17, 30),
        23: (15, 32),
        24: (15, 32),
        25: (14, 33),
        26: (14, 33),
        27: (13, 34),
        28: (13, 34),
        29: (13, 34),
    }
    for y, (x0, x1) in hinge_rows.items():
        for x in range(x0, x1 + 1):
            # Arch cutout under the center of the low hinge apron at y=29 (creating two sturdy stabilizer feet)
            if y == 29 and 19 <= x <= 28:
                continue
            if y == 28 and 21 <= x <= 26:
                put_px(img, x, y, wd[0])
                continue

            is_outline = (
                x == x0
                or x == x1
                or y == 21
                or (y == 22 and (x <= 20 or x >= 27))
                or (y == 23 and (x <= 16 or x >= 31))
                or (y == 29)
                or (y == 28 and (x == 20 or x == 27))
            )
            if is_outline:
                put_px(img, x, y, wd[0])
            elif y <= 24:
                # 3/4 Top plane of the low wooden hinge hub
                if x <= 21:
                    col = wd[6] if y <= 23 else wd[5]
                elif x <= 26:
                    col = wd[5]
                else:
                    col = wd[4]
                put_px(img, x, y, col)
            elif y == 25:
                # Front upper bevel ridge of wooden hinge block
                put_px(img, x, y, wd[5] if x <= 23 else wd[4])
            else:
                # Front sculpted wooden face & splayed stabilizer feet (y=26..28)
                if x <= 18:
                    col = wd[4] if y == 26 else wd[3]
                elif x <= 26:
                    col = wd[3] if y == 26 else wd[2]
                else:
                    col = wd[2] if y == 26 else wd[1]
                put_px(img, x, y, col)

    # Radial wooden hinge knuckle grooves & brass pivot pins on the low wooden hinge
    for px, py, pc in [
        # Center vertical knuckle strap & gold pivot pin
        (22, 22, wd[2]), (25, 22, wd[2]),
        (22, 23, wd[2]), (25, 23, wd[2]),
        (23, 23, yl[4]), (24, 23, yl[2]),
        (23, 26, yl[3]), (24, 26, yl[1]),
        # Left radial hinge slot & brass pin
        (18, 23, yl[4]), (19, 24, wd[2]), (20, 25, wd[1]),
        # Right radial hinge slot & brass pin
        (29, 23, yl[3]), (28, 24, wd[2]), (27, 25, wd[1]),
    ]:
        put_px(img, px, py, pc)

    return img


def draw_pear_linen_press() -> Image.Image:
    """32x48: Pear-shaped goldenwood linen cabinet narrowing to short stem at top, cream towels stacked in wide open belly."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    gw = RAMPS["yellow"]   # Goldenwood ramp (#4a3020 .. #f8eca0)
    wd = RAMPS["wood"]     # Woody pear stem & deep interior recess
    cr = RAMPS["cream"]    # Stacked cream towels (#5e4f5c .. #faf3dc)
    sh = RAMPS["asphalt"]  # Ground contact shadow

    # Opaque ground contact shadow (y=44..47)
    hspan(img, 44, 5, 27, sh[1])
    hspan(img, 45, 4, 28, sh[1])
    hspan(img, 45, 6, 26, sh[0])
    hspan(img, 46, 5, 27, sh[0])
    hspan(img, 47, 8, 25, sh[1])

    # Plump pear-shaped goldenwood body profile (half-widths hw -> x from 16-hw to 15+hw)
    pear_hw = {
        4: 3,    # Back rim of 3/4 top dome behind stem
        5: 5,
        6: 6,    # Stem rooted in center of top dome here (y=6..7)
        7: 6,
        8: 7,
        9: 7,
        10: 7,   # Narrow upper pear neck
        11: 8,
        12: 8,
        13: 9,
        14: 9,
        15: 10,  # Graceful pear waist flaring out
        16: 11,
        17: 11,
        18: 12,
        19: 12,
        20: 13,
        21: 13,
        22: 14,  # Wide plump pear belly (x=2..29, width 28)
        23: 14,
        24: 14,
        25: 14,
        26: 14,
        27: 14,
        28: 14,
        29: 14,
        30: 14,
        31: 14,
        32: 14,
        33: 14,
        34: 13,
        35: 13,
        36: 12,
        37: 12,
        38: 11,
        39: 10,
        40: 9,
        41: 7,   # Rounded pear bottom curve
        42: 5,
    }

    # Draw goldenwood bracket feet cradling the rounded pear bottom (y=41..44)
    for side in (-1, 1):
        for dy, (inner_off, outer_off) in enumerate([(4, 9), (5, 10), (5, 10), (6, 9)]):
            y = 41 + dy
            if side == -1:
                x0, x1 = 16 - outer_off, 16 - inner_off
            else:
                x0, x1 = 15 + inner_off, 15 + outer_off
            for x in range(x0, x1 + 1):
                if dy == 3 or x == x0 or x == x1:
                    put_px(img, x, y, gw[0])
                else:
                    if side == -1:
                        put_px(img, x, y, gw[3] if dy < 2 else gw[2])
                    else:
                        put_px(img, x, y, gw[2] if dy < 2 else gw[1])

    # Draw goldenwood pear cabinet body with 3/4 top dome lighting (y=4..42)
    for y, hw in pear_hw.items():
        x0 = 16 - hw
        x1 = 15 + hw
        prev_hw = pear_hw.get(y - 1, 0)
        next_hw = pear_hw.get(y + 1, 0)
        for x in range(x0, x1 + 1):
            # Continuous outer outline in goldenwood[0]
            dist_center_l = 16 - x
            dist_center_r = x - 15
            on_top_edge = (y == 4) or (dist_center_l > prev_hw) or (dist_center_r > prev_hw)
            on_bot_edge = (y == 42) or (dist_center_l > next_hw) or (dist_center_r > next_hw)
            if x == x0 or x == x1 or on_top_edge or on_bot_edge:
                put_px(img, x, y, gw[0])
                continue

            # 3/4 Top-down dome & neck plane (y=5..16, ~30% of cabinet height)
            # Elliptical crown molding seam curving down across front (y=13 at sides -> y=16 at center)
            seam_y = 13 + int(3.0 * max(0.0, 1.0 - ((x - 15.5) / 8.5) ** 2))

            if y < seam_y:
                # Overhead-lit 3/4 pear top dome
                dx = (x - 12.0) / 7.0
                dy = (y - 9.5) / 5.0
                d = math.hypot(dx, dy)
                if d < 0.35:
                    col = gw[5]
                elif d < 0.85:
                    col = gw[4]
                elif d < 1.35:
                    col = gw[3]
                else:
                    col = gw[2]
            elif y == seam_y:
                # 3/4 latitude crown seam groove
                col = gw[1] if x > 18 else gw[2]
            elif y == seam_y + 1:
                # Highlight lip directly under crown seam
                col = gw[4] if x < 18 else gw[3]
            else:
                # Lower pear belly walls & rounded base apron (top-left light -> right/bottom dark)
                nx = (x - 15.5) / max(1.0, float(hw))
                if y >= 40:
                    col = gw[2] if nx < -0.1 else gw[1]
                elif nx < -0.55:
                    col = gw[4] if y < 32 else gw[3]
                elif nx < 0.15:
                    col = gw[3] if y < 36 else gw[2]
                elif nx < 0.62:
                    col = gw[2]
                else:
                    col = gw[1]
            put_px(img, x, y, col)

    # Stem dimple on the 3/4 top dome around (15..16, 6..8) + short curved woody stem (y=1..7)
    for dx, dy, dc in [
        (13, 6, gw[2]), (18, 6, gw[1]),
        (12, 7, gw[2]), (13, 7, gw[1]), (18, 7, gw[1]), (19, 7, gw[2]),
        (13, 8, gw[4]), (14, 8, gw[5]), (15, 8, gw[4]), (16, 8, gw[3]), (17, 8, gw[2]),
    ]:
        put_px(img, dx, dy, dc)

    stem_pixels = [
        # Rounded top cut oval of short stem at y=1..2
        (17, 1, wd[0]), (18, 1, wd[0]),
        (16, 2, wd[0]), (17, 2, wd[6]), (18, 2, wd[5]), (19, 2, wd[0]),
        # Curved stem shaft narrowing into top dome center at y=3..7
        (15, 3, wd[0]), (16, 3, wd[5]), (17, 3, wd[3]), (18, 3, wd[1]), (19, 3, wd[0]),
        (15, 4, wd[0]), (16, 4, wd[4]), (17, 4, wd[2]), (18, 4, wd[0]),
        (14, 5, wd[0]), (15, 5, wd[4]), (16, 5, wd[3]), (17, 5, wd[1]), (18, 5, wd[0]),
        (14, 6, wd[0]), (15, 6, wd[3]), (16, 6, wd[2]), (17, 6, wd[0]),
        (15, 7, wd[0]), (16, 7, wd[0]),
    ]
    for sx, sy, sc in stem_pixels:
        put_px(img, sx, sy, sc)

    # Subtle vertical goldenwood grain & carved elven belly flourish on outer walls
    for gy in range(21, 36):
        if gy % 3 != 0:
            put_px(img, 3, gy, gw[4])
            put_px(img, 4, gy, gw[3])
            put_px(img, 27, gy, gw[2])
            put_px(img, 28, gy, gw[1])
    # Carved elven leaf-arch keystone accent on lower front apron (y=39..41)
    put_px(img, 14, 40, gw[4])
    put_px(img, 15, 40, gw[4])
    put_px(img, 16, 40, gw[3])
    put_px(img, 17, 40, gw[2])

    # Wide open belly alcove cutout (y=18..38) following the plump pear contour
    alcove_hw = {
        18: 5,   # x=11..20
        19: 7,   # x=9..22
        20: 8,   # x=8..23
        21: 9,   # x=7..24
        22: 9,   # x=7..24
        23: 10,  # x=6..25 (20px wide open belly)
        24: 10,
        25: 10,
        26: 10,
        27: 10,
        28: 10,
        29: 10,
        30: 10,
        31: 10,
        32: 10,
        33: 10,
        34: 10,
        35: 10,
        36: 9,   # x=7..24
        37: 9,   # x=7..24 (3/4 bottom inner shelf plane)
        38: 8,   # x=8..23 (front sill lip)
    }

    for y, ahw in alcove_hw.items():
        ax0 = 16 - ahw
        ax1 = 15 + ahw
        prev_ahw = alcove_hw.get(y - 1, 0)
        next_ahw = alcove_hw.get(y + 1, 0)
        for x in range(ax0, ax1 + 1):
            dl = 16 - x
            dr = x - 15
            is_rim = (
                x == ax0
                or x == ax1
                or (y == 18)
                or (y == 38)
                or (dl > prev_ahw)
                or (dr > prev_ahw)
                or (dl > next_ahw)
                or (dr > next_ahw)
            )
            if is_rim:
                put_px(img, x, y, gw[0])
            elif y == 37:
                # 3/4 horizontal inner wooden bottom shelf plane
                put_px(img, x, y, gw[3] if x < 18 else gw[2])
            elif x <= ax0 + 2 and y >= 21:
                # Visible 3/4 left inner wall thickness inside cabinet opening
                put_px(img, x, y, gw[2] if x == ax0 + 1 else gw[1])
            else:
                # Deep shaded cabinet interior cavity behind towels
                if y <= 20:
                    put_px(img, x, y, wd[0])
                elif x < 14:
                    put_px(img, x, y, wd[1])
                else:
                    put_px(img, x, y, wd[2] if y > 24 else wd[1])

    # Stacked Cream Towels inside the wide open belly (y=21..36, x=7..24)
    # 3 plush folded towels stacked neatly, with clear 3/4 top surface on top towel (y=21..24)

    # --- Top Towel (x=9..22 at back y=21..22 widening to x=8..23 at front y=23..27) ---
    hspan(img, 21, 10, 21, cr[0])
    # y=22: back of 3/4 top surface
    put_px(img, 9, 22, cr[0])
    hspan(img, 22, 10, 17, cr[5])
    hspan(img, 22, 18, 21, cr[4])
    put_px(img, 22, 22, cr[0])
    # y=23: middle of 3/4 top surface
    put_px(img, 8, 23, cr[0])
    hspan(img, 23, 9, 18, cr[6])
    hspan(img, 23, 19, 22, cr[5])
    put_px(img, 23, 23, cr[0])
    # y=24: front bright ridge of 3/4 top surface
    put_px(img, 8, 24, cr[0])
    hspan(img, 24, 9, 19, cr[6])
    hspan(img, 24, 20, 22, cr[5])
    put_px(img, 23, 24, cr[0])
    # y=25: upper roll of top folded towel
    put_px(img, 8, 25, cr[0])
    hspan(img, 25, 9, 18, cr[5])
    hspan(img, 25, 19, 22, cr[4])
    put_px(img, 23, 25, cr[0])
    # y=26: U-fold loop on left (x=9..10) + horizontal inner cloth seam (x=11..21)
    put_px(img, 8, 26, cr[0])
    put_px(img, 9, 26, cr[5])
    put_px(img, 10, 26, cr[4])
    hspan(img, 26, 11, 18, cr[2])
    hspan(img, 26, 19, 21, cr[1])
    put_px(img, 22, 26, cr[3])
    put_px(img, 23, 26, cr[0])
    # y=27: lower roll of top towel
    put_px(img, 8, 27, cr[0])
    hspan(img, 27, 9, 17, cr[4])
    hspan(img, 27, 18, 22, cr[3])
    put_px(img, 23, 27, cr[0])

    # --- Middle Towel (x=7..24, y=28..31 — 1px wider plush stack) ---
    # y=28: separation crease + 1px lit stepped shoulder
    put_px(img, 7, 28, cr[0])
    put_px(img, 8, 28, cr[6])
    hspan(img, 28, 9, 19, cr[1])
    hspan(img, 28, 20, 22, cr[0])
    put_px(img, 23, 28, cr[3])
    put_px(img, 24, 28, cr[0])
    # y=29: plump upper roll of middle towel
    put_px(img, 7, 29, cr[0])
    hspan(img, 29, 8, 13, cr[6])
    hspan(img, 29, 14, 19, cr[5])
    hspan(img, 29, 20, 23, cr[4])
    put_px(img, 24, 29, cr[0])
    # y=30: alternating U-fold loop on right (x=21..23) + horizontal inner seam (x=9..20)
    put_px(img, 7, 30, cr[0])
    put_px(img, 8, 30, cr[4])
    hspan(img, 30, 9, 15, cr[2])
    hspan(img, 30, 16, 20, cr[1])
    put_px(img, 21, 30, cr[3])
    put_px(img, 22, 30, cr[4])
    put_px(img, 23, 30, cr[3])
    put_px(img, 24, 30, cr[0])
    # y=31: lower roll of middle towel
    put_px(img, 7, 31, cr[0])
    hspan(img, 31, 8, 17, cr[4])
    hspan(img, 31, 18, 23, cr[3])
    put_px(img, 24, 31, cr[0])

    # --- Bottom Towel (x=7..24, y=32..36) ---
    # y=32: deep stack separation shadow
    put_px(img, 7, 32, cr[0])
    hspan(img, 32, 8, 17, cr[1])
    hspan(img, 32, 18, 23, cr[0])
    put_px(img, 24, 32, cr[0])
    # y=33: plump upper roll of bottom towel
    put_px(img, 7, 33, cr[0])
    hspan(img, 33, 8, 18, cr[5])
    hspan(img, 33, 19, 23, cr[4])
    put_px(img, 24, 33, cr[0])
    # y=34: U-fold loop on left (x=8..10) + horizontal inner seam (x=11..22)
    put_px(img, 7, 34, cr[0])
    put_px(img, 8, 34, cr[5])
    put_px(img, 9, 34, cr[4])
    put_px(img, 10, 34, cr[3])
    hspan(img, 34, 11, 17, cr[2])
    hspan(img, 34, 18, 22, cr[1])
    put_px(img, 23, 34, cr[3])
    put_px(img, 24, 34, cr[0])
    # y=35: lower roll of bottom towel
    put_px(img, 7, 35, cr[0])
    hspan(img, 35, 8, 16, cr[4])
    hspan(img, 35, 17, 23, cr[3])
    put_px(img, 24, 35, cr[0])
    # y=36: snug bottom outline resting on the goldenwood shelf plane (y=37)
    hspan(img, 36, 8, 23, cr[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-acorn-pouffe", (32, 16), draw_acorn_pouffe()),
        ("fa-elven-birch-dressing-screen", (48, 32), draw_birch_dressing_screen()),
        ("fa-elven-pear-linen-press", (32, 48), draw_pear_linen_press()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()