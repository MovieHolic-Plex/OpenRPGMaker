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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def make_mask(w: int, h: int) -> list[list[bool]]:
    return [[False] * w for _ in range(h)]


def fill_pinholes(mask: list[list[bool]]) -> None:
    h = len(mask)
    w = len(mask[0])
    for y in range(1, h - 1):
        for x in range(1, w - 1):
            if not mask[y][x]:
                n = (
                    int(mask[y - 1][x])
                    + int(mask[y + 1][x])
                    + int(mask[y][x - 1])
                    + int(mask[y][x + 1])
                )
                if n >= 3:
                    mask[y][x] = True


def is_outline(mask: list[list[bool]], x: int, y: int) -> bool:
    h = len(mask)
    w = len(mask[0])
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_contact_shadow(img: Image.Image, cx: float, cy: float, rx: float, ry: float) -> None:
    w, h = img.size
    outer = PAL["pavement"][0]
    inner = PAL["ink"][0]
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put_px(img, x, y, inner)
            elif d <= 1.0:
                put_px(img, x, y, outer)


def stamp_grid(
    img: Image.Image,
    x0: int,
    y0: int,
    rows: list[str],
    cmap: dict[str, tuple[int, int, int, int]],
) -> None:
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in cmap:
                put_px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_pin_shaft(img: Image.Image, x0: int, y0: int, x1: int, y1: int) -> None:
    steel = PAL["steel"]
    steps = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
    pts = []
    for i in range(steps + 1):
        t = i / steps
        px = round(x0 + (x1 - x0) * t)
        py = round(y0 + (y1 - y0) * t)
        if not pts or pts[-1] != (px, py):
            pts.append((px, py))

    # Draw dark steel casing first, then gleaming core needle
    for px, py in pts:
        put_px(img, px - 1, py, steel[0])
        put_px(img, px + 1, py, steel[0])
        put_px(img, px, py + 1, steel[0])
    for idx, (px, py) in enumerate(pts):
        shade = steel[6] if idx < len(pts) // 2 else steel[5]
        put_px(img, px, py, shade)
        if x1 >= x0:
            put_px(img, px + 1, py, steel[2])
            put_px(img, px + 2, py, steel[0])
        else:
            put_px(img, px - 1, py, steel[4])
            put_px(img, px - 2, py, steel[0])


def build_pincushion() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.0, 11.8, 2.3)

    # 2. Plump plum floor pincushion divided into 4 deep velvet lobes (NW, NE, SW, SE)
    pink = PAL["pink"]
    plum_deep = PAL["rooftile"][1]  # #562945
    ink = PAL["ink"]

    lobes = [
        # (cx, cy, rx, ry, bias)
        (11.0, 17.5, 7.1, 4.4, 0.12),   # NW back-left lobe
        (20.0, 17.5, 7.1, 4.4, -0.04),  # NE back-right lobe
        (10.6, 22.8, 7.7, 5.7, 0.08),   # SW front-left lobe
        (20.4, 22.8, 7.7, 5.7, -0.10),  # SE front-right lobe
    ]

    mask = make_mask(w, h)
    lobe_owner = [[-1] * w for _ in range(h)]
    lobe_dist = [[99.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            # Front lobes sit in front of back lobes in 3/4 perspective
            best_idx = -1
            best_d = 99.0
            for idx, (cx, cy, rx, ry, _) in enumerate(lobes):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0:
                    # Front lobes (idx 2, 3) win overlap in lower front plane
                    eff_d = d - (0.18 if idx >= 2 and y >= 19 else 0.0)
                    if eff_d < best_d:
                        best_d = eff_d
                        best_idx = idx
            if best_idx != -1:
                mask[y][x] = True
                lobe_owner[y][x] = best_idx
                cx, cy, rx, ry, _ = lobes[best_idx]
                lobe_dist[y][x] = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2

    # Carve subtle pinched silhouette notches so the 4 lobes bulge distinctly
    mask[13][15] = False
    mask[13][16] = False
    mask[28][15] = False
    mask[28][16] = False
    mask[19][3] = False
    mask[19][28] = False

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if is_outline(mask, x, y):
                put_px(img, x, y, pink[0])
                continue

            idx = lobe_owner[y][x]
            cx, cy, rx, ry, bias = lobes[idx]
            nx = (x - cx) / rx
            ny = (y - cy) / ry

            # Top-left directional velvet lighting + plush lobe rim bounce
            light = (-0.55 * nx - 0.72 * ny) + 0.35 * (1.0 - min(1.0, nx * nx + ny * ny)) + bias

            # Global underside darkening for grounded 3/4 form
            if y >= 26:
                light -= 0.32
            elif y >= 24:
                light -= 0.14
            if x >= 24:
                light -= 0.14

            if light > 0.66:
                col = pink[4]
            elif light > 0.45:
                col = pink[3]
            elif light > 0.18:
                col = pink[2]
            elif light > -0.10:
                col = pink[1]
            elif light > -0.32:
                col = plum_deep
            else:
                col = ink[1]
            put_px(img, x, y, col)

    # Deep velvet seams dividing the 4 lobes around the central tuft (15..16, 18..19)
    # Vertical back & front seams
    for y in range(14, 28):
        if mask[y][15] and not is_outline(mask, 15, y):
            put_px(img, 15, y, pink[0] if y < 25 else ink[0])
        if mask[y][16] and not is_outline(mask, 16, y):
            put_px(img, 16, y, plum_deep if y < 23 else pink[0])
        # Soft velvet shadow & highlight flanking front seam
        if 19 <= y <= 26:
            put_px(img, 14, y, plum_deep)
            if y <= 23:
                put_px(img, 17, y, pink[2])

    # Left & right curved horizontal lobe creases (separating back lobes from front lobes)
    left_seam = [(4, 19), (5, 19), (6, 20), (7, 20), (8, 20), (9, 20), (10, 19), (11, 19), (12, 19), (13, 19), (14, 19)]
    for sx, sy in left_seam:
        put_px(img, sx, sy, pink[0])
        if mask[sy - 1][sx] and not is_outline(mask, sx, sy - 1):
            put_px(img, sx, sy - 1, plum_deep)
        if mask[sy + 1][sx] and not is_outline(mask, sx, sy + 1) and sx >= 6:
            put_px(img, sx, sy + 1, pink[3] if sx <= 10 else pink[2])

    right_seam = [(31 - sx, sy) for sx, sy in left_seam]
    for sx, sy in right_seam:
        put_px(img, sx, sy, pink[0])
        if mask[sy - 1][sx] and not is_outline(mask, sx, sy - 1):
            put_px(img, sx, sy - 1, ink[1])
        if mask[sy + 1][sx] and not is_outline(mask, sx, sy + 1) and sx <= 25:
            put_px(img, sx, sy + 1, pink[2] if sx <= 21 else pink[1])

    # Deep central tufted pit
    for tx in (14, 15, 16, 17):
        for ty in (18, 19):
            put_px(img, tx, ty, pink[0])
    put_px(img, 15, 18, ink[0])
    put_px(img, 16, 18, ink[0])
    put_px(img, 15, 19, ink[0])
    put_px(img, 16, 19, pink[0])

    # Entry dimples for the 3 pins
    for dx, dy in ((11, 17), (15, 16), (20, 18)):
        put_px(img, dx, dy, ink[0])
        put_px(img, dx + 1, dy, pink[0])
        put_px(img, dx, dy + 1, pink[0])

    # 3. Steel pin shafts leaning at three different angles
    draw_pin_shaft(img, 7, 12, 11, 17)   # Left pin leaning ~30 deg left
    draw_pin_shaft(img, 15, 9, 15, 16)   # Center-back pin slight tilt
    draw_pin_shaft(img, 24, 13, 20, 18)  # Right pin leaning ~38 deg right

    # Restore front velvet overlap pixel right below each pin puncture
    put_px(img, 11, 18, pink[0])
    put_px(img, 12, 18, plum_deep)
    put_px(img, 15, 17, pink[0])
    put_px(img, 16, 17, plum_deep)
    put_px(img, 19, 19, pink[0])
    put_px(img, 20, 19, pink[0])

    # 4. Three oversized gold star-headed pins
    yel = PAL["yellow"]
    star_cmap = {
        "0": yel[0],
        "1": yel[1],
        "2": yel[2],
        "3": yel[3],
        "4": yel[4],
        "5": yel[5],
    }

    left_star = [
        "..00......",
        "..050...00",
        "..0440.040",
        "0004540430",
        "054454330.",
        ".02443320.",
        "..04333220",
        "..04320210",
        "..0310.000",
        "..000.....",
    ]

    center_star = [
        "....0....",
        "...050...",
        "..04530..",
        "000453000",
        "054443320",
        ".0243320.",
        "..04320..",
        ".0430220.",
        "0420.0210",
        "000...000",
    ]

    right_star = [
        "......00..",
        "00...050..",
        "050.0430..",
        "0440443000",
        ".045443320",
        ".04433210.",
        "05443320..",
        "04303210..",
        "000.0210..",
        ".....000..",
    ]

    stamp_grid(img, 1, 5, left_star, star_cmap)
    stamp_grid(img, 11, 1, center_star, star_cmap)
    stamp_grid(img, 21, 6, right_star, star_cmap)

    return img


def bezier4(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    p4: tuple[float, float],
    t: float,
) -> tuple[float, float]:
    u = 1.0 - t
    b0 = u ** 4
    b1 = 4 * (u ** 3) * t
    b2 = 6 * (u ** 2) * (t ** 2)
    b3 = 4 * u * (t ** 3)
    b4 = t ** 4
    return (
        b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0] + b4 * p4[0],
        b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1] + b4 * p4[1],
    )


def build_wardrobe() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    pink = PAL["pink"]
    plum_deep = PAL["rooftile"][1]  # #562945
    ink = PAL["ink"]
    wood = PAL["wood"]
    yel = PAL["yellow"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 14.5, 45.2, 11.2, 2.0)

    # 2. Wooden base moulding & block feet (x=4..24, y=42..45)
    for x in range(4, 25):
        put_px(img, x, 42, wood[0] if x in (4, 24) else (wood[5] if x < 14 else wood[3]))
        put_px(img, x, 43, wood[0] if x in (4, 24) else (wood[4] if x < 14 else wood[2]))
        put_px(img, x, 44, wood[0])
    # Left & right feet
    for fx0, fx1, shade in ((5, 8, wood[4]), (20, 23, wood[2])):
        for x in range(fx0, fx1 + 1):
            put_px(img, x, 44, wood[0] if x in (fx0, fx1) else shade)
            put_px(img, x, 45, wood[0])

    # 3. Narrow plum cabinet body & two straight brass-handled doors (x=5..23, y=23..41)
    for y in range(23, 42):
        for x in range(5, 24):
            if x in (5, 23):
                put_px(img, x, y, pink[0])
            elif y == 23:
                put_px(img, x, y, ink[0])
            elif y == 24:
                put_px(img, x, y, pink[0] if x > 14 else plum_deep)
            elif x == 6:
                put_px(img, x, y, pink[2] if y < 34 else pink[1])
            elif x == 22:
                put_px(img, x, y, plum_deep if y < 35 else ink[1])
            elif x == 14:
                # Straight center vertical seam between the two doors
                put_px(img, x, y, ink[0] if y < 30 else pink[0])
            elif y == 41:
                put_px(img, x, y, plum_deep)
            else:
                # Two straight doors: Left door x=7..13, Right door x=15..21
                if x < 14:
                    # Left door frame & recessed panel
                    if x == 7 or y == 25:
                        col = pink[3] if (x == 7 and y < 31) else pink[2]
                    elif x == 13 or y == 40:
                        col = pink[1]
                    elif x == 8 or y == 26:
                        col = plum_deep  # top-left panel inset shadow
                    elif x == 12 or y == 39:
                        col = pink[2]    # bottom-right panel inset bevel
                    else:
                        col = pink[1] if y < 34 else plum_deep
                else:
                    # Right door frame & recessed panel (slightly darker on right side)
                    if x == 15 or y == 25:
                        col = pink[2] if y < 30 else pink[1]
                    elif x == 21 or y == 40:
                        col = plum_deep
                    elif x == 16 or y == 26:
                        col = pink[0]    # top-left panel inset shadow
                    elif x == 20 or y == 39:
                        col = pink[1]    # bottom-right panel inset bevel
                    else:
                        col = plum_deep if y < 35 else ink[1]
                put_px(img, x, y, col)

    # Straight brass door handles flanking center seam (x=12..13 and x=15..16, y=32..35)
    # Left brass handle
    put_px(img, 12, 31, yel[0])
    put_px(img, 12, 32, yel[5])
    put_px(img, 12, 33, yel[4])
    put_px(img, 12, 34, yel[3])
    put_px(img, 12, 35, yel[0])
    put_px(img, 13, 32, yel[1])
    put_px(img, 13, 33, yel[0])
    put_px(img, 13, 34, yel[1])
    # Right brass handle
    put_px(img, 16, 31, yel[0])
    put_px(img, 16, 32, yel[4])
    put_px(img, 16, 33, yel[3])
    put_px(img, 16, 34, yel[2])
    put_px(img, 16, 35, yel[0])
    put_px(img, 15, 32, yel[1])
    put_px(img, 15, 33, yel[0])
    put_px(img, 15, 34, yel[1])

    # 4. Broad projecting wooden brim in 3/4 view (visible top plane + 2px front lip)
    brim_mask = make_mask(w, h)
    top_plane = make_mask(w, h)
    for y in range(14, 26):
        for x in range(1, 28):
            dt = ((x - 14.0) / 13.0) ** 2 + ((y - 18.8) / 3.8) ** 2
            db = ((x - 14.0) / 13.0) ** 2 + ((y - 20.5) / 3.9) ** 2
            if dt <= 1.0:
                brim_mask[y][x] = True
                top_plane[y][x] = True
            elif db <= 1.0 and y >= 19:
                brim_mask[y][x] = True

    fill_pinholes(brim_mask)

    for y in range(14, 26):
        for x in range(1, 28):
            if not brim_mask[y][x]:
                continue
            if is_outline(brim_mask, x, y):
                put_px(img, x, y, wood[0])
                continue

            if top_plane[y][x]:
                # Visible 3/4 top surface of the broad wooden brim with wood plank grain
                if x < 9:
                    col = wood[6] if (y % 2 == 0 and y <= 19) else wood[5]
                elif x < 16:
                    col = wood[5] if (x + y) % 3 != 0 else wood[4]
                elif x < 22:
                    col = wood[4] if y <= 19 else wood[3]
                else:
                    # Cast shadow area under the drooping wizard-hat tip
                    col = wood[2] if 17 <= y <= 20 else wood[3]
                # Crisp front highlight bevel separating top plane from front lip
                if y + 1 < h and not top_plane[y + 1][x] and brim_mask[y + 1][x]:
                    col = wood[6] if x < 12 else (wood[5] if x < 19 else wood[3])
            else:
                # Thick front rim of the wooden brim
                if x < 10:
                    col = wood[4]
                elif x < 18:
                    col = wood[3]
                else:
                    col = wood[1]
            put_px(img, x, y, col)

    # 5. Narrow plum upper wardrobe bending sideways into a floppy wizard-hat tip
    p0 = (14.0, 18.6)
    p1 = (10.2, 9.5)
    p2 = (16.5, 0.2)
    p3 = (26.2, 3.2)
    p4 = (29.5, 13.5)

    hat_mask = make_mask(w, h)
    hat_t = [[0.0] * w for _ in range(h)]
    hat_nx = [[0.0] * w for _ in range(h)]
    hat_ny = [[0.0] * w for _ in range(h)]

    samples = []
    num_s = 120
    for i in range(num_s + 1):
        t = i / num_s
        cx, cy = bezier4(p0, p1, p2, p3, p4, t)
        rx = 7.3 * ((1.0 - t) ** 1.12) + 0.75
        ry = (2.3 * ((1.0 - t) ** 1.35) + 0.75) if t < 0.35 else (4.2 * ((1.0 - t) ** 1.05) + 0.75)
        samples.append((t, cx, cy, rx, ry))

    for y in range(0, 22):
        for x in range(0, w):
            best_d = 99.0
            best_s = None
            for t, cx, cy, rx, ry in samples:
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.0 and d < best_d:
                    best_d = d
                    best_s = (t, (x - cx) / rx, (y - cy) / ry)
            if best_s is not None:
                hat_mask[y][x] = True
                hat_t[y][x], hat_nx[y][x], hat_ny[y][x] = best_s

    # Ensure crisp pointed drooping tip at (29..30, 13..14)
    hat_mask[13][29] = True
    hat_mask[14][29] = True
    hat_mask[14][30] = True
    fill_pinholes(hat_mask)

    for y in range(0, 22):
        for x in range(0, w):
            if not hat_mask[y][x]:
                continue
            if is_outline(hat_mask, x, y):
                put_px(img, x, y, pink[0])
                continue

            t = hat_t[y][x]
            nx = hat_nx[y][x]
            ny = hat_ny[y][x]

            # Top-left illumination across the bending cone
            light = -0.62 * nx - 0.55 * ny + (0.15 if y <= 6 else 0.0)
            # Inner concave underside of the rightward bend falls into shadow
            if t > 0.38 and ny > 0.05:
                light -= 0.38
            if x >= 18 and y >= 10 and t < 0.45:
                light -= 0.25

            if light > 0.56:
                col = pink[4]
            elif light > 0.32:
                col = pink[3]
            elif light > 0.04:
                col = pink[2]
            elif light > -0.24:
                col = pink[1]
            elif light > -0.48:
                col = plum_deep
            else:
                col = ink[1]
            put_px(img, x, y, col)

    # Slouch folds / creases on the bending plum cone for unmistakable floppy texture
    crease_1 = [(8, 15), (9, 15), (10, 16), (11, 16), (12, 16), (13, 15), (14, 15)]
    crease_2 = [(9, 10), (10, 10), (11, 11), (12, 11), (13, 10), (14, 10), (15, 9)]
    crease_3 = [(18, 6), (19, 6), (20, 5), (21, 5)]
    for crease in (crease_1, crease_2, crease_3):
        for cx_p, cy_p in crease:
            if hat_mask[cy_p][cx_p] and not is_outline(hat_mask, cx_p, cy_p):
                put_px(img, cx_p, cy_p, plum_deep if cx_p < 13 else pink[0])
            if cy_p - 1 >= 0 and hat_mask[cy_p - 1][cx_p] and not is_outline(hat_mask, cx_p, cy_p - 1):
                put_px(img, cx_p, cy_p - 1, pink[3] if cx_p < 13 else pink[2])

    return img


def rasterize_sym_polygon(mask: list[list[bool]], poly: list[tuple[int, int]], w: int, h: int) -> None:
    tmp = Image.new("L", (w, h), 0)
    draw = ImageDraw.Draw(tmp)
    draw.polygon(poly, fill=255)
    mirrored = [(w - 1 - px, py) for px, py in poly]
    draw.polygon(mirrored, fill=255)
    for y in range(h):
        for x in range(w):
            if tmp.getpixel((x, y)) > 0:
                mask[y][x] = True


def build_music_stand() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yel = PAL["yellow"]
    wood = PAL["wood"]
    navy = PAL["navy"]
    cream = PAL["cream"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.0, 8.8, 2.0)

    # 2. Five chunky golden rays crowning the semicircular music rest
    # Rays are rendered individually so each ray has its own crisp bronze outline & bevels
    ray_polys = [
        # Ray 1 (Lower-left) & Ray 5 (Lower-right via symmetry)
        ([(6, 16), (1, 12), (1, 10), (7, 11), (8, 15)], False),
        # Ray 2 (Upper-left) & Ray 4 (Upper-right via symmetry)
        ([(8, 12), (4, 5), (4, 3), (6, 3), (11, 9)], False),
        # Ray 3 (Center-top)
        ([(13, 8), (13, 4), (15, 1), (16, 1), (18, 4), (18, 8)], True),
    ]

    all_ray_masks = []
    for poly, is_center in ray_polys:
        if is_center:
            m = make_mask(w, h)
            tmp = Image.new("L", (w, h), 0)
            ImageDraw.Draw(tmp).polygon(poly, fill=255)
            for y in range(h):
                for x in range(w):
                    if tmp.getpixel((x, y)) > 0:
                        m[y][x] = True
            all_ray_masks.append(m)
        else:
            m_left = make_mask(w, h)
            tmp_l = Image.new("L", (w, h), 0)
            ImageDraw.Draw(tmp_l).polygon(poly, fill=255)
            m_right = make_mask(w, h)
            tmp_r = Image.new("L", (w, h), 0)
            ImageDraw.Draw(tmp_r).polygon([(w - 1 - px, py) for px, py in poly], fill=255)
            for y in range(h):
                for x in range(w):
                    if tmp_l.getpixel((x, y)) > 0:
                        m_left[y][x] = True
                    if tmp_r.getpixel((x, y)) > 0:
                        m_right[y][x] = True
            all_ray_masks.append(m_left)
            all_ray_masks.append(m_right)

    for rmask in all_ray_masks:
        fill_pinholes(rmask)
        # Compute centroid of this ray for faceted top-left shading
        pts = [(x, y) for y in range(h) for x in range(w) if rmask[y][x]]
        cx = sum(p[0] for p in pts) / len(pts)
        cy = sum(p[1] for p in pts) / len(pts)
        for x, y in pts:
            if is_outline(rmask, x, y):
                put_px(img, x, y, yel[0])
                continue
            # 1px lower-right 3D bevel inside outline
            if (y + 1 < h and is_outline(rmask, x, y + 1)) and x >= cx:
                col = yel[1]
            else:
                score = -(x - cx) * 0.25 - (y - cy) * 0.35 + (0.25 if cx < 16 else -0.05)
                if score > 0.55:
                    col = yel[5]
                elif score > 0.15:
                    col = yel[4]
                elif score > -0.25:
                    col = yel[3]
                else:
                    col = yel[2]
            put_px(img, x, y, col)

    # 3. Single flared wooden foot & short pedestal column (y=20..29)
    foot_mask = make_mask(w, h)
    # Central column (x=14..17, y=20..24)
    for y in range(20, 25):
        for x in range(14, 18):
            foot_mask[y][x] = True
    # Flared trumpet/bell foot in 3/4 view (x=8..23, y=24..29)
    flare_widths = {24: 3.2, 25: 5.5, 26: 7.3, 27: 7.8, 28: 7.3, 29: 5.5}
    for y, hw in flare_widths.items():
        for x in range(w):
            if abs(x - 15.5) <= hw:
                foot_mask[y][x] = True

    for y in range(20, 30):
        for x in range(w):
            if not foot_mask[y][x]:
                continue
            if is_outline(foot_mask, x, y):
                put_px(img, x, y, wood[0])
                continue
            if y <= 23:
                # Turned column shading
                col = wood[5] if x == 15 else wood[3]
            elif y == 28:
                # Shaded front vertical rim of flared foot
                col = wood[3] if x < 14 else (wood[2] if x < 18 else wood[1])
            else:
                # 3/4 top-facing flared dome catching top-left light
                dx = (x - 15.5) / 7.5
                dy = (y - 25.5) / 3.0
                light = -0.65 * dx - 0.45 * dy
                if light > 0.38:
                    col = wood[6]
                elif light > 0.10:
                    col = wood[5]
                elif light > -0.20:
                    col = wood[4]
                else:
                    col = wood[2]
            put_px(img, x, y, col)

    # Golden brass collar ring at waist of stem (y=23)
    put_px(img, 14, 23, yel[0])
    put_px(img, 15, 23, yel[4])
    put_px(img, 16, 23, yel[2])
    put_px(img, 17, 23, yel[0])

    # 4. Semicircular music rest (x=5..26, y=7..18) + projecting 3/4 shelf lip (x=4..27, y=18..20)
    rest_mask = make_mask(w, h)
    for y in range(7, 19):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.6) ** 2 + ((y - 17.5) / 10.6) ** 2
            if d <= 1.0:
                rest_mask[y][x] = True

    for y in range(7, 19):
        for x in range(5, 27):
            if not rest_mask[y][x]:
                continue
            if is_outline(rest_mask, x, y):
                put_px(img, x, y, wood[0])
                continue
            # Warm carved wooden semicircular backing with bevel highlight along upper-left arc
            dx = (x - 15.5) / 10.5
            dy = (y - 13.0) / 6.0
            if is_outline(rest_mask, x - 1, y) or is_outline(rest_mask, x, y - 1):
                col = wood[6] if x < 16 else wood[4]
            else:
                light = -0.5 * dx - 0.4 * dy
                col = wood[5] if light > 0.25 else (wood[4] if light > -0.15 else wood[3])
            put_px(img, x, y, col)

    # Projecting front shelf lip holding the score (x=4..27, y=18..20)
    for x in range(4, 28):
        if x in (4, 27):
            put_px(img, x, 18, wood[0])
            put_px(img, x, 19, wood[0])
        else:
            # Top plane of shelf lip
            put_px(img, x, 18, wood[6] if x < 13 else (wood[5] if x < 20 else wood[4]))
            # Shaded front face of shelf lip
            put_px(img, x, 19, wood[4] if x < 13 else (wood[3] if x < 20 else wood[2]))
            # Bottom outline
            put_px(img, x, 20, wood[0])

    # 5. Open indigo score showing two blank cream pages (x=7..24, y=9..17)
    # Slight upward arch on left & right pages dipping at center spine (x=15..16)
    for x in range(7, 25):
        arch = -1 if (10 <= x <= 13 or 18 <= x <= 21) else 0
        top_y = 10 + arch
        bot_y = 17

        for y in range(top_y, bot_y + 1):
            # Outer indigo cover & outline
            if y == top_y or x in (7, 24):
                if y == top_y and x in (7, 24):
                    put_px(img, x, y, navy[0])
                elif x == 7:
                    put_px(img, x, y, navy[0])
                elif x == 24:
                    put_px(img, x, y, navy[0])
                else:
                    put_px(img, x, y, navy[0])
            elif x == 8:
                # Lit left indigo cover rim
                put_px(img, x, y, navy[4] if y < 15 else navy[3])
            elif x == 23:
                # Shaded right indigo cover rim
                put_px(img, x, y, navy[2] if y < 15 else navy[1])
            elif y == bot_y:
                # Bottom edge of open book resting on ledge: indigo cover corners + page block thickness
                if x in (15, 16):
                    put_px(img, x, y, navy[1])
                else:
                    put_px(img, x, y, cream[2] if x > 16 else cream[3])
            elif x in (15, 16):
                # Center gutter / spine between the two blank cream pages
                if y == top_y + 1:
                    put_px(img, x, y, navy[2])
                else:
                    put_px(img, x, y, cream[2] if x == 15 else cream[3])
            else:
                # Two blank cream pages (left: x=9..14, right: x=17..22)
                if x < 15:
                    if x in (10, 11, 12) and y <= 14:
                        col = cream[6]
                    elif x == 14:
                        col = cream[4]
                    else:
                        col = cream[5]
                else:
                    if x in (18, 19) and y <= 14:
                        col = cream[5]
                    elif x == 22 or y == 16:
                        col = cream[3]
                    else:
                        col = cream[4]
                put_px(img, x, y, col)

    # Indigo spine notch shadow on top of shelf lip
    put_px(img, 15, 18, wood[2])
    put_px(img, 16, 18, wood[2])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at pixel index {idx}"
            )


def main() -> None:
    random.seed(1634)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wishing-well-pincushion", (32, 32), build_pincushion()),
        ("fa-wizard-slouch-wardrobe", (32, 48), build_wardrobe()),
        ("fa-sunburst-music-stand", (32, 32), build_music_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()