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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def bresenham_line(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


def draw_contact_shadow_ellipse(
    img: Image.Image, cx: float, cy: float, rx: float, ry: float
) -> None:
    inner = PAL["asphalt"][0]
    outer = PAL["pavement"][0]
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.62:
                put_px(img, x, y, inner)
            elif d <= 1.0:
                put_px(img, x, y, outer)


def build_smiths_sand_barrel() -> Image.Image:
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    red = PAL["red"]
    cream = PAL["cream"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]

    # 1. Soft opaque contact shadow shifted slightly bottom-right
    draw_contact_shadow_ellipse(img, 16.2, 28.0, 11.4, 2.3)

    # Geometry curves across x = 3..28
    def y_back_rim(x: int) -> int:
        dx = max(-1.0, min(1.0, (x - 15.5) / 11.5))
        return int(round(8.6 - 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def y_scooped_front(x: int) -> int:
        dx = max(-1.0, min(1.0, (x - 15.5) / 11.5))
        scoop = 3.6 * (max(0.0, 1.0 - (dx / 0.78) ** 2) ** 1.45)
        return int(round(8.6 + 2.1 * math.sqrt(max(0.0, 1.0 - dx * dx)) + scoop))

    def y_barrel_bot(x: int) -> int:
        dx = max(-1.0, min(1.0, (x - 15.5) / 10.8))
        return int(round(24.3 + 3.7 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def barrel_half_width(y: int) -> float:
        if y <= 9:
            return 11.5
        if y <= 16:
            return 11.5 + 1.0 * ((y - 9) / 7.0)
        return 12.5 - 2.0 * min(1.0, (y - 16) / 10.0)

    # 2. Back rim shoulders and dark inner wall
    for x in range(4, 28):
        yb = y_back_rim(x)
        yf = y_scooped_front(x)
        put_px(img, x, yb, red[0])
        rim_col = red[4] if x < 13 else (red[3] if x < 20 else red[2])
        if x in (4, 27):
            rim_col = red[0]
        put_px(img, x, yb + 1, rim_col)
        for y in range(yb + 2, yf + 1):
            inner_col = wood[1] if x < 16 else wood[0]
            put_px(img, x, y, inner_col)

    # 3. Peaked mound of pale sand rising behind the scooped front rim
    for x in range(5, 27):
        dist = abs(x - 15.0)
        y_top = int(round(2.2 + 0.56 * dist + 0.014 * dist * dist))
        yb = y_back_rim(x)
        # Clamp outer left/right edges inside the barrel rim shoulders
        if x <= 6 or x >= 25:
            y_top = max(y_top, yb + 1)
        yf = y_scooped_front(x)

        for y in range(y_top, yf):
            ridge_x = 15 - (1 if y >= 9 else 0)
            if y == y_top:
                if y_top <= yb:
                    put_px(img, x, y, cream[0])
                else:
                    put_px(img, x, y, cream[1] if x > 18 else cream[2])
                continue

            if x == 5:
                col = cream[2]
            elif x == 26:
                col = cream[1]
            elif x < ridge_x:
                if y <= 6 and x >= ridge_x - 3:
                    col = cream[6]
                elif x >= 9:
                    col = cream[5]
                else:
                    col = cream[4]
            elif x == ridge_x:
                col = cream[6] if y <= 8 else cream[5]
            else:
                d_r = x - ridge_x
                if d_r <= 2:
                    col = cream[4] if y <= 9 else cream[3]
                elif d_r <= 6:
                    col = cream[3]
                elif d_r <= 9:
                    col = cream[2]
                else:
                    col = cream[1]

            # Subtle deterministic sand grain texture
            if rng.random() < 0.14 and y > y_top + 1 and y < yf - 1:
                if col == cream[5]:
                    col = cream[6]
                elif col == cream[3]:
                    col = cream[2]
            put_px(img, x, y, col)

        # Crease shadow just behind the scooped front rim
        if yf - 1 > y_top:
            put_px(img, x, yf - 1, cream[2] if x < 15 else cream[1])

    # Deliberate peak highlight & slip contour lines on sand mound
    draw.point([(14, 4), (15, 3), (13, 5), (12, 7), (14, 6)], fill=cream[6])
    draw.point([(18, 7), (19, 9), (21, 10), (16, 11)], fill=cream[2])

    # 4. Red wooden barrel body & scooped front rim
    stave_seams = {7, 11, 16, 20, 24}
    band1_top = {}
    band2_top = {}
    for x in range(2, 30):
        c1 = math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - 15.5) / 13.2) ** 2))
        c2 = math.sqrt(max(0.0, 1.0 - min(1.0, abs(x - 15.5) / 12.6) ** 2))
        band1_top[x] = int(round(13.0 + 3.0 * c1))
        band2_top[x] = int(round(19.2 + 2.8 * c2))

    for y in range(8, 29):
        hw = barrel_half_width(y)
        x_min = int(math.ceil(15.5 - hw))
        x_max = int(math.floor(15.5 + hw))
        for x in range(x_min, x_max + 1):
            xc = max(4, min(27, x))
            yf = y_scooped_front(xc)
            ybot = y_barrel_bot(xc)
            if y < yf or y > ybot:
                continue

            if x == x_min or x == x_max or y == ybot:
                put_px(img, x, y, red[0])
                continue

            if y == yf:
                if x < 14:
                    lip = red[5]
                elif x < 20:
                    lip = red[4]
                else:
                    lip = red[3]
                put_px(img, x, y, lip)
                continue

            # Stave base shading from top-left light
            if x <= 5:
                idx = 2
            elif x <= 10:
                idx = 4
                if x in (8, 9) and y < ybot - 2:
                    idx = 5
            elif x <= 15:
                idx = 3
                if x == 12:
                    idx = 4
            elif x <= 19:
                idx = 2
                if x == 17:
                    idx = 3
            elif x <= 23:
                idx = 1
                if x == 21:
                    idx = 2
            else:
                idx = 1

            # Vertical stave grooves
            if x in stave_seams:
                idx = max(0, idx - 2)

            # Drop shadow right below the scooped lip and iron hoops
            if y == yf + 1 and 8 <= x <= 23:
                idx = max(1, idx - 1)
            if y == band1_top[x] + 3 or y == band2_top[x] + 3:
                idx = max(0, idx - 1)

            put_px(img, x, y, red[idx])

    # 5. Two broad black iron bands (3px tall each, protruding 1px at sides)
    for band_map, y_limit_low, y_limit_high in (
        (band1_top, 12, 19),
        (band2_top, 18, 25),
    ):
        for x in range(2, 30):
            yb = band_map[x]
            if yb < y_limit_low or yb > y_limit_high:
                continue
            hw_mid = barrel_half_width(yb + 1) + 0.75
            x_min = int(math.ceil(15.5 - hw_mid))
            x_max = int(math.floor(15.5 + hw_mid))
            if x < x_min or x > x_max:
                continue

            for dy in range(3):
                y = yb + dy
                if y > y_barrel_bot(max(4, min(27, x))):
                    continue
                if x == x_min or x == x_max:
                    put_px(img, x, y, kuro[0])
                elif dy == 0:
                    if x < 14:
                        top_c = kuro[5]
                    elif x < 20:
                        top_c = kuro[3]
                    else:
                        top_c = kuro[0]
                    put_px(img, x, y, top_c)
                elif dy == 2:
                    put_px(img, x, y, kuro[0])
                else:
                    if x <= 10:
                        mid_c = kuro[4]
                    elif x <= 16:
                        mid_c = kuro[3]
                    elif x <= 21:
                        mid_c = kuro[2]
                    else:
                        mid_c = kuro[1]
                    # Forged rivets along hoop
                    if x in (6, 13, 20, 25):
                        mid_c = kuro[6] if x <= 13 else (kuro[4] if x == 20 else kuro[3])
                    elif x in (7, 14, 21, 26):
                        mid_c = kuro[1] if x <= 14 else kuro[0]
                    put_px(img, x, y, mid_c)

    return img


def build_copper_helmet_scuttle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    orange = PAL["orange"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]

    # 1. Soft opaque contact shadow under flared copper base
    draw_contact_shadow_ellipse(img, 16.0, 28.5, 9.8, 2.0)

    # 2. Arched copper bail handle rising over the helmet crown
    handle_core = set()
    for step in range(90):
        t = math.pi * step / 89.0
        hx = int(round(15.5 - 12.2 * math.cos(t)))
        hy = int(round(12.2 - 10.2 * math.sin(t)))
        handle_core.add((hx, hy))
        if 12 <= hx <= 19:
            handle_core.add((hx, hy))
            handle_core.add((hx, max(2, hy)))

    # Rolled top copper handle grip (x = 12..19, y = 2)
    for gx in range(12, 20):
        handle_core.add((gx, 2))

    for hx, hy in list(handle_core):
        for ox, oy in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if (ox, oy) not in handle_core and oy <= 13:
                put_px(img, ox, oy, orange[0])

    for hx, hy in handle_core:
        if 12 <= hx <= 19 and hy == 2:
            col = orange[5] if hx <= 16 else orange[4]
        elif hx < 12:
            col = orange[4] if hy < 8 else orange[3]
        else:
            col = orange[3] if hy < 7 else orange[2]
        put_px(img, hx, hy, col)

    # 3. Flared copper pedestal base (y = 25..29)
    base_spans = {
        25: (9, 22),
        26: (8, 23),
        27: (7, 24),
        28: (7, 24),
        29: (10, 21),
    }
    for y, (x0, x1) in base_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or y == 29
                or (y == 28 and (x < 10 or x > 21))
            )
            if is_edge:
                put_px(img, x, y, orange[0])
            elif y == 25:
                c = orange[2] if x < 14 else (orange[1] if x < 19 else orange[0])
                put_px(img, x, y, c)
            else:
                if x <= 10:
                    idx = 4
                elif x <= 14:
                    idx = 5 if y == 26 else 4
                elif x <= 18:
                    idx = 3
                elif x <= 21:
                    idx = 2
                else:
                    idx = 1
                # Hammered facet dimples on pedestal
                if (x + y * 2) % 5 == 0:
                    idx = min(5, idx + 1)
                elif (x + y * 2) % 5 == 2:
                    idx = max(1, idx - 1)
                put_px(img, x, y, orange[idx])

    # 4. Hammered copper helmet body & rounded top dome (y = 4..24)
    body_spans = {
        4: (12, 19),
        5: (9, 22),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (5, 26),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (5, 26),
        19: (5, 26),
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
    }

    body_set = {
        (x, y)
        for y, (x0, x1) in body_spans.items()
        for x in range(x0, x1 + 1)
    }

    for x, y in body_set:
        is_outline = any(
            (nx, ny) not in body_set
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if y == 24 and 10 <= x <= 21:
            is_outline = False

        if is_outline:
            put_px(img, x, y, orange[0])
            continue

        # Smooth 3D spherical/helmet normal lighting from top-left
        nx = (x - 15.5) / 11.5
        ny = (y - 12.5) / 10.5
        light = -0.62 * nx - 0.68 * ny + 0.35
        if light > 0.72:
            idx = 5
        elif light > 0.42:
            idx = 4
        elif light > 0.10:
            idx = 3
        elif light > -0.22:
            idx = 2
        else:
            idx = 1

        # Deliberate hand-hammered dimple pattern across copper dome & belly
        cell_x = (x + (2 if (y // 2) % 2 else 0)) % 4
        cell_y = y % 3
        if cell_x == 1 and cell_y == 1 and 1 <= idx <= 4:
            idx = max(1, idx - 1)
        elif cell_x == 2 and cell_y == 2 and 1 <= idx <= 4:
            idx = min(5, idx + 1)

        put_px(img, x, y, orange[idx])

    # Side ear rivet bosses where bail handle pivots (x=2..4 and x=27..29, y=12..14)
    for bx in range(2, 5):
        for by in range(12, 15):
            put_px(img, bx, by, orange[0])
    put_px(img, 3, 13, orange[5])
    put_px(img, 4, 13, orange[3])

    for bx in range(27, 30):
        for by in range(12, 15):
            put_px(img, bx, by, orange[0])
    put_px(img, 27, 13, orange[3])
    put_px(img, 28, 13, orange[2])

    # 5. Open helmet visor mouth, deep interior cavity & low front lip
    def y_visor(x: int) -> int:
        dx = max(-1.0, min(1.0, (x - 15.5) / 9.2))
        return int(round(12.3 - 3.3 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    def y_low_lip(x: int) -> int:
        dx = max(-1.0, min(1.0, (x - 15.5) / 9.2))
        return int(round(15.2 + 3.8 * math.sqrt(max(0.0, 1.0 - dx * dx))))

    for x in range(7, 25):
        yv = y_visor(x)
        yl = y_low_lip(x)

        # Rolled visor brow rim
        visor_hi = orange[5] if x < 15 else (orange[4] if x < 20 else orange[3])
        put_px(img, x, yv - 1, visor_hi)
        put_px(img, x, yv, orange[0])

        # Deep shaded interior of the helmet scuttle
        for y in range(yv + 1, yl):
            if x >= 20 and y >= 14:
                in_col = orange[1]
            elif x >= 16 and y >= 15:
                in_col = orange[0]
            else:
                in_col = floorwood[0]
            put_px(img, x, y, in_col)

        # Rolled copper low front lip
        lip_hi = orange[5] if x < 14 else (orange[4] if x < 19 else orange[3])
        put_px(img, x, yl, lip_hi)
        put_px(img, x, yl + 1, orange[0])

    # Cheek transitions into the open mouth at x = 6 and x = 25
    put_px(img, 6, 13, orange[4])
    put_px(img, 6, 14, orange[5])
    put_px(img, 6, 15, orange[4])
    put_px(img, 25, 13, orange[2])
    put_px(img, 25, 14, orange[3])
    put_px(img, 25, 15, orange[2])

    # 6. Three pale split logs projecting forward over the low front lip
    # Log 1 (Left split log, projecting forward-left to y=21)
    left_log_rows = {
        13: [(9, cream[0]), (10, cream[0]), (11, cream[0])],
        14: [(8, cedar[0]), (9, cream[5]), (10, cream[4]), (11, cream[0])],
        15: [(8, cedar[0]), (9, cedar[2]), (10, cream[5]), (11, cream[4]), (12, cream[0])],
        16: [(7, cedar[0]), (8, cedar[2]), (9, cream[5]), (10, cream[4]), (11, cream[0])],
        17: [(7, cedar[0]), (8, cedar[1]), (9, cream[5]), (10, cream[4]), (11, cream[0])],
        18: [(7, cedar[0]), (8, cedar[2]), (9, cream[5]), (10, cream[3]), (11, cream[0])],
        19: [(7, cedar[0]), (8, cream[4]), (9, cream[5]), (10, cream[3]), (11, cream[0])],
        20: [(7, cedar[0]), (8, cream[3]), (9, cream[4]), (10, cream[2]), (11, cedar[0])],
        21: [(8, cedar[0]), (9, cedar[0]), (10, cedar[0])],
    }
    for y, row in left_log_rows.items():
        for x, col in row:
            put_px(img, x, y, col)
    # Cast shadow from Left Log onto copper belly
    for sx in (8, 9, 10, 11):
        put_px(img, sx, 22, orange[0])

    # Log 2 (Right split log, projecting forward-right to y=21)
    right_log_rows = {
        13: [(20, cream[0]), (21, cream[0]), (22, cream[0])],
        14: [(20, cream[0]), (21, cream[4]), (22, cream[3]), (23, cedar[0])],
        15: [(19, cream[0]), (20, cream[4]), (21, cream[3]), (22, cedar[2]), (23, cedar[0])],
        16: [(20, cream[0]), (21, cream[4]), (22, cream[3]), (23, cedar[1]), (24, cedar[0])],
        17: [(20, cream[0]), (21, cream[4]), (22, cream[3]), (23, cedar[1]), (24, cedar[0])],
        18: [(20, cream[0]), (21, cream[4]), (22, cream[2]), (23, cedar[1]), (24, cedar[0])],
        19: [(20, cream[0]), (21, cream[4]), (22, cream[3]), (23, cream[2]), (24, cedar[0])],
        20: [(20, cedar[0]), (21, cream[3]), (22, cream[2]), (23, cedar[1]), (24, cedar[0])],
        21: [(21, cedar[0]), (22, cedar[0]), (23, cedar[0])],
    }
    for y, row in right_log_rows.items():
        for x, col in row:
            put_px(img, x, y, col)
    # Cast shadow from Right Log onto copper belly
    for sx in (21, 22, 23, 24):
        put_px(img, sx, 22, orange[0])

    # Log 3 (Center split log, projecting over center of low lip down to y=22)
    center_log_rows = {
        11: [(14, cream[0]), (15, cream[0]), (16, cream[0]), (17, cream[0])],
        12: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[0])],
        13: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[3]), (18, cream[0])],
        14: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[3]), (18, cream[0])],
        15: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[3]), (18, cream[0])],
        16: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[3]), (18, cream[0])],
        17: [(13, cream[0]), (14, cream[5]), (15, cream[6]), (16, cream[4]), (17, cream[2]), (18, cream[0])],
        18: [(13, cream[0]), (14, cream[4]), (15, cream[6]), (16, cream[4]), (17, cream[3]), (18, cream[0])],
        19: [(13, cream[0]), (14, cream[5]), (15, cream[5]), (16, cream[4]), (17, cream[3]), (18, cedar[0])],
        20: [(13, cedar[0]), (14, cream[4]), (15, cream[4]), (16, cream[3]), (17, cream[2]), (18, cedar[0])],
        21: [(13, cedar[0]), (14, cedar[2]), (15, cream[3]), (16, cream[2]), (17, cedar[1]), (18, cedar[0])],
        22: [(14, cedar[0]), (15, cedar[0]), (16, cedar[0]), (17, cedar[0])],
    }
    for y, row in center_log_rows.items():
        for x, col in row:
            put_px(img, x, y, col)
    # Cast shadow from Center Log onto copper belly
    for sx in (14, 15, 16, 17, 18):
        put_px(img, sx, 23, orange[0])

    return img


def render_single_tripod_stand(
    img: Image.Image,
    verts: list[tuple[int, int]],
    legs: list[tuple[int, int, int, int, bool]],
    tier: int,
) -> None:
    """
    Renders one wrought-iron triangular pot stand onto `img`:
      - `verts`: 3 triangle vertices [(x0, y0), (x1, y1), (x2, y2)]
      - `legs`: list of (vx, vy, leg_len, hook_dir, is_back_leg)
      - `tier`: 0 (bottom), 1 (middle), 2 (top)
    """
    kuro = PAL["kuro"]
    outline = kuro[0]

    def paint_sublayer(iron_map: dict[tuple[int, int], tuple[int, int, int, int]]) -> None:
        for (px, py) in list(iron_map.keys()):
            for nx, ny in ((px - 1, py), (px + 1, py), (px, py - 1), (px, py + 1)):
                if (nx, ny) not in iron_map:
                    put_px(img, nx, ny, outline)
        for (px, py), col in iron_map.items():
            put_px(img, px, py, col)

    def add_hooked_leg(
        target: dict[tuple[int, int], tuple[int, int, int, int]],
        vx: int,
        vy: int,
        leg_len: int,
        hook_dir: int,
        bright_bonus: int,
    ) -> None:
        base_idx = min(4, 1 + tier + bright_bonus)
        y_foot = vy + leg_len
        for ly in range(vy + 1, y_foot + 1):
            sh = min(5, base_idx + (1 if ly <= vy + 3 and vx < 18 else 0))
            target[(vx, ly)] = kuro[sh]
        # Short outward-curled hooked foot
        target[(vx + hook_dir, y_foot)] = kuro[min(5, base_idx + 1)]
        target[(vx + 2 * hook_dir, y_foot)] = kuro[base_idx]
        target[(vx + 2 * hook_dir, y_foot - 1)] = kuro[min(6, base_idx + 2)]

    # 1. Back leg(s) drawn behind the triangular top ring
    back_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    for vx, vy, leg_len, hook_dir, is_back in legs:
        if is_back:
            add_hooked_leg(back_map, vx, vy, leg_len, hook_dir, bright_bonus=-1)
    if back_map:
        paint_sublayer(back_map)

    # 2. Open triangular top frame + front/side hooked legs
    front_map: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    top_face_pts: list[tuple[int, int]] = []
    for i in range(3):
        x0, y0 = verts[i]
        x1, y1 = verts[(i + 1) % 3]
        top_face_pts.extend(bresenham_line(x0, y0, x1, y1))

    top_set = set(top_face_pts)

    # Vertical 1px side thickness beneath the flat iron top bar
    for tx, ty in top_set:
        if (tx, ty + 1) not in top_set:
            side_idx = 2 if (tier == 2 and tx < 16) else 1
            front_map[(tx, ty + 1)] = kuro[side_idx]

    # Lit top flat iron bar surface
    for tx, ty in top_set:
        if tier == 0:
            idx = 3 if tx < 16 else 2
        elif tier == 1:
            idx = 4 if tx < 15 else 3
            if tx <= 7 and ty <= 14:
                idx = 5
        else:
            if tx <= 14:
                idx = 5
            elif tx <= 21:
                idx = 4
            else:
                idx = 3
            if (tx, ty) in {(6, 5), (7, 5), (8, 5), (14, 14)}:
                idx = 6
        front_map[(tx, ty)] = kuro[idx]

    # Front & side legs ending in short hooked feet
    for vx, vy, leg_len, hook_dir, is_back in legs:
        if not is_back:
            add_hooked_leg(front_map, vx, vy, leg_len, hook_dir, bright_bonus=0)

    paint_sublayer(front_map)


def build_iron_tripod_stack() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadows under the tripod feet & nested frame
    draw_contact_shadow_ellipse(img, 5.5, 27.2, 3.2, 1.3)
    draw_contact_shadow_ellipse(img, 25.0, 26.2, 4.6, 1.6)
    draw_contact_shadow_ellipse(img, 15.2, 26.6, 3.6, 1.2)
    draw_contact_shadow_ellipse(img, 13.5, 18.0, 2.5, 1.1)

    # 2. Bottom iron pot stand (tier 0)
    verts_0 = [(6, 20), (26, 18), (14, 10)]
    legs_0 = [
        (14, 10, 7, -1, True),   # back leg visible through open center
        (6, 20, 6, -1, False),   # front-left hooked foot -> x=4, y=26
        (26, 18, 7, +1, False),  # front-right hooked foot -> x=28, y=25
    ]
    render_single_tripod_stand(img, verts_0, legs_0, tier=0)

    # 3. Middle iron pot stand (tier 1, offset & rotated ~30 deg)
    verts_1 = [(4, 13), (22, 17), (20, 6)]
    legs_1 = [
        (20, 6, 7, +1, True),    # back-right leg inside open window
        (4, 13, 7, -1, False),   # left hooked foot -> x=2, y=20
        (22, 17, 7, +1, False),  # front-right hooked foot -> x=24, y=24
    ]
    render_single_tripod_stand(img, verts_1, legs_1, tier=1)

    # 4. Top iron pot stand (tier 2, offset & rotated so center hooked foot shows in front)
    verts_2 = [(6, 5), (26, 6), (14, 14)]
    legs_2 = [
        (6, 5, 6, -1, True),     # upper-left hooked leg -> x=4, y=11
        (26, 6, 7, +1, False),   # upper-right hooked foot -> x=28, y=13
        (14, 14, 7, +1, False),  # front-center hooked foot -> x=16, y=21
    ]
    render_single_tripod_stand(img, verts_2, legs_2, tier=2)

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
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
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-smiths-sand-barrel", (32, 32), build_smiths_sand_barrel()),
        ("fa-copper-helmet-scuttle", (32, 32), build_copper_helmet_scuttle()),
        ("fa-iron-tripod-stack", (32, 32), build_iron_tripod_stack()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()