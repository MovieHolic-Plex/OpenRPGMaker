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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(px, w: int, h: int, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def hline(px, w: int, h: int, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(px, w, h, x, y, col)


def vline(px, w: int, h: int, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(px, w, h, x, y, col)


def bresenham(x0: int, y0: int, x1: int, y1: int) -> list[tuple[int, int]]:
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


def validate_sprite(img: Image.Image, expected_w: int, expected_h: int) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_birch_collar_mantle_box() -> Image.Image:
    """
    fa-elf-birch-collar-mantle-box (32x32):
    Strict 3/4 top-down rectangular white birchbark box with staggered dark bark lenticels,
    hinged open lid showing golden inner bark, folded moss-green cloak lying inside,
    and an asymmetric plush cream fur collar resting on the cloak and draping one pointed
    lapel over the left-front rim.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    wh = PAL["white"]
    co = PAL["concrete"]
    pv = PAL["pavement"]
    ap = PAL["asphalt"]
    ku = PAL["kuro"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    mo = PAL["moss"]
    fo = PAL["foliage"]
    mi = PAL["midori"]
    cr = PAL["cream"]

    # 1. Ground contact shadow under rectangular 3/4 chest base
    hline(px, w, h, 4, 24, 29, ap[0])
    put(px, w, h, 3, 29, pv[0])
    put(px, w, h, 25, 29, pv[0])
    hline(px, w, h, 6, 22, 30, pv[0])
    put(px, w, h, 2, 28, pv[0])
    for sx, sy in [
        (24, 28), (25, 28), (26, 27), (27, 26), (28, 25),
        (26, 28), (27, 27), (28, 26), (29, 25),
    ]:
        put(px, w, h, sx, sy, ap[0] if sx <= 26 and sy <= 28 else pv[0])

    # 2. Open rectangular lid at the back (y=2..10, x=6..28), hinged at y=10
    draw.rectangle([7, 2, 27, 9], fill=cd[4])
    hline(px, w, h, 7, 27, 2, wh[0])
    vline(px, w, h, 6, 3, 10, wh[0])
    vline(px, w, h, 28, 3, 9, co[0])

    # Birchbark outer top & side rims of the open lid
    hline(px, w, h, 7, 18, 3, wh[6])
    hline(px, w, h, 19, 24, 3, wh[5])
    hline(px, w, h, 25, 27, 3, wh[3])
    # Single off-center dark birch mark on top lid edge
    put(px, w, h, 20, 3, ku[1])
    put(px, w, h, 21, 3, ku[2])

    vline(px, w, h, 7, 4, 6, wh[5])
    vline(px, w, h, 7, 7, 9, wh[4])
    vline(px, w, h, 27, 4, 6, wh[2])
    vline(px, w, h, 27, 7, 9, wh[1])

    # Inner golden birchbark lining of open lid (x=8..26, y=4..8)
    hline(px, w, h, 8, 26, 4, cd[2])
    vline(px, w, h, 8, 4, 8, cd[2])
    for ly in range(5, 9):
        for lx in range(9, 27):
            if lx <= 15 and ly <= 6:
                c = cd[5]
            elif lx <= 21 and ly <= 7:
                c = cd[4]
            else:
                c = cd[3]
            put(px, w, h, lx, ly, c)
    # Subtle natural horizontal inner-bark grain streaks
    hline(px, w, h, 10, 13, 5, cd[6])
    hline(px, w, h, 17, 22, 6, cd[3])
    hline(px, w, h, 12, 17, 7, cd[3])
    # Hinge crease at y=9
    hline(px, w, h, 8, 26, 9, wd[1])

    # 3. 3/4 Top plane of lower rectangular box (y=10..17)
    # Left & right rims recede cleanly from front (3..23, 17) to back (7..27, 10)
    left_x_for_y = {10: 7, 11: 6, 12: 5, 13: 5, 14: 4, 15: 4, 16: 3, 17: 3}
    right_x_for_y = {10: 27, 11: 26, 12: 25, 13: 25, 14: 24, 15: 24, 16: 23, 17: 23}

    hline(px, w, h, 7, 26, 10, wh[4])
    put(px, w, h, 6, 10, wh[0])
    put(px, w, h, 27, 10, wh[2])
    put(px, w, h, 28, 10, co[0])

    for ty in range(11, 17):
        lx = left_x_for_y[ty]
        rx = right_x_for_y[ty]
        put(px, w, h, lx, ty, wh[0])
        put(px, w, h, lx + 1, ty, wh[6] if ty <= 15 else wh[5])
        put(px, w, h, rx, ty, wh[3] if ty <= 14 else wh[4])

        # Folded moss-green cloak filling interior (lx+2 .. rx-1)
        ix1, ix2 = lx + 2, rx - 1
        for ix in range(ix1, ix2 + 1):
            if ty == 11:
                col = fo[1] if (ix == ix1 or ix == ix2) else (mo[3] if ix < 19 else mo[2])
            elif ty == 12:
                if ix <= 15:
                    col = mo[5]
                elif ix <= 21:
                    col = mo[4]
                else:
                    col = mo[3]
            elif ty == 13:
                # Fold valley between upper and lower folded cloth layers
                col = mo[1] if ix < 16 else (fo[2] if ix < 22 else mo[0])
            elif ty == 14:
                if 16 <= ix <= 20:
                    col = mo[5]
                elif ix <= 21:
                    col = mo[4]
                else:
                    col = mo[3]
            elif ty == 15:
                col = mo[3] if ix <= 19 else mo[2]
            else:
                col = mo[0] if ix >= 19 else fo[1]
            put(px, w, h, ix, ty, col)

    # Woven leaf-green trim details on right side of folded cloak
    for tx in (18, 20, 22):
        put(px, w, h, tx, 15, mi[6])
    put(px, w, h, 19, 12, mo[5])

    # Front top birch rim at y=17
    put(px, w, h, 3, 17, wh[0])
    hline(px, w, h, 4, 15, 17, wh[6])
    hline(px, w, h, 16, 20, 17, wh[5])
    hline(px, w, h, 21, 23, 17, wh[4])

    # 4. Receding right side wall of rectangular box (x=24..28)
    side_spans = {
        24: (16, 27),
        25: (14, 26),
        26: (12, 25),
        27: (11, 24),
    }
    for sx, (sy1, sy2) in side_spans.items():
        for sy in range(sy1, sy2):
            if sy <= sy1 + 3:
                sc = wh[3] if sx == 24 else wh[2]
            elif sy <= sy2 - 3:
                sc = wh[2] if sx <= 25 else wh[1]
            else:
                sc = wh[1] if sx == 24 else wh[0]
            put(px, w, h, sx, sy, sc)
        put(px, w, h, sx, sy2, co[0])
    vline(px, w, h, 28, 10, 24, co[0])
    # Dark birch mark on right side wall
    put(px, w, h, 25, 18, ku[0])
    put(px, w, h, 26, 17, ku[1])

    # 5. Front rectangular white birchbark face (x=3..23, y=18..28)
    vline(px, w, h, 3, 18, 27, wh[0])
    hline(px, w, h, 3, 23, 28, co[0])

    for fy in range(18, 28):
        for fx in range(4, 24):
            if fx == 23:
                # Corner edge between lit front face and shaded right wall
                c = wh[3] if fy < 24 else wh[2]
            elif fy == 18:
                # Subtle rim overhang crease
                c = wh[3] if fx < 16 else wh[2]
            elif fx <= 13 and fy <= 23:
                c = wh[6]
            elif fx <= 19 and fy <= 25:
                c = wh[5]
            elif fy == 27 or fx >= 21:
                c = wh[3]
            else:
                c = wh[4]
            put(px, w, h, fx, fy, c)

    # Subtle birch bark horizontal paper grain & stitched bark corners
    hline(px, w, h, 5, 9, 22, wh[4])
    hline(px, w, h, 14, 18, 23, wh[4])
    hline(px, w, h, 19, 22, 26, wh[2])
    for sy in (20, 23, 26):
        put(px, w, h, 4, sy, cd[2])
        put(px, w, h, 5, sy, cd[4])
        put(px, w, h, 22, sy, cd[1])
        put(px, w, h, 21, sy, cd[3])

    # Asymmetric black birchbark lenticel marks on front face (avoiding any eye/mouth layout)
    # Mark A: lower-left horizontal lenticel
    put(px, w, h, 6, 25, ku[2])
    put(px, w, h, 7, 25, ku[0])
    put(px, w, h, 8, 25, ku[0])
    put(px, w, h, 9, 25, ku[2])
    put(px, w, h, 7, 26, wh[2])

    # Mark B: upper-right horizontal birch streak
    put(px, w, h, 17, 20, ku[2])
    put(px, w, h, 18, 20, ku[0])
    put(px, w, h, 19, 20, ku[0])
    put(px, w, h, 20, 20, ku[1])
    put(px, w, h, 19, 21, wh[3])

    # Mark C: lower-mid-right short bark dash
    put(px, w, h, 15, 26, co[1])
    put(px, w, h, 16, 26, ku[0])
    put(px, w, h, 17, 26, ku[2])

    # 6. Plush fur collar resting on folded green cloak & draping one pointed tip over front-left rim
    # Asymmetric placement (x=7..16, y=12..21) leaves broad folded green cloak exposed on right (x=17..24)
    collar_rows = {
        12: (9, 15),
        13: (8, 16),
        14: (7, 16),
        15: (7, 16),
        16: (7, 15),
        17: (8, 14),
        18: (8, 14),
        19: (8, 13),
        20: (9, 12),
        21: (10, 11),
    }
    for cy, (cx1, cx2) in collar_rows.items():
        for cx in range(cx1, cx2 + 1):
            is_border = (
                cx == cx1
                or cx == cx2
                or cy == 12
                or cy == 21
                or (cy == 13 and cx == 8)
                or (cy == 16 and cx in (7, 15))
                or (cy == 19 and cx == 13)
                or (cy == 20 and cx in (9, 12))
            )
            if is_border:
                put(px, w, h, cx, cy, cr[0])
            else:
                if cy in (13, 14, 17) and cx <= 12:
                    fc = cr[6] if (cx + cy) % 2 == 0 else cr[5]
                elif (cx + cy * 2) % 4 == 0:
                    fc = cr[3]
                elif cx >= 13 or cy >= 19:
                    fc = cr[4] if cx <= 11 else cr[3]
                else:
                    fc = cr[5]
                put(px, w, h, cx, cy, fc)

    # Extra fluffy fur tuft accents
    put(px, w, h, 10, 13, cr[6])
    put(px, w, h, 12, 13, cr[5])
    put(px, w, h, 14, 13, cr[4])
    put(px, w, h, 10, 15, cr[2])
    put(px, w, h, 13, 15, cr[3])
    put(px, w, h, 9, 17, cr[6])
    put(px, w, h, 11, 18, cr[3])
    put(px, w, h, 10, 20, cr[4])
    put(px, w, h, 11, 20, cr[3])

    # Soft cast shadow of draped fur tip onto white birch front face
    hline(px, w, h, 9, 12, 22, wh[2])
    put(px, w, h, 13, 21, wh[2])
    put(px, w, h, 14, 20, wh[3])

    return img


def draw_willow_moon_guitar() -> Image.Image:
    """
    fa-elf-willow-moon-guitar (32x48):
    Strict 3/4 top-down woven willow cradle stand supporting a long-necked lute
    with a round pale wooden body turned at a 3/4 side angle (showing foreshortened
    oval soundboard + thick curved brown 3D wooden bowl/rib), angled straight bridge,
    strings, and a single small dark sound hole.
    """
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ap = PAL["asphalt"]
    pv = PAL["pavement"]
    st = PAL["straw"]
    ea = PAL["earth"]
    cd = PAL["cedar"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    ki = PAL["kinari"]
    mo = PAL["moss"]

    # 1. Ground contact shadow under woven willow stand (y=41..46, x=3..27)
    for sy in range(41, 47):
        for sx in range(3, 28):
            nx = (sx - 15.0) / 12.0
            ny = (sy - 43.8) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 0.62:
                put(px, w, h, sx, sy, ap[0])
            elif d2 <= 1.0:
                put(px, w, h, sx, sy, pv[0])

    # 2. Back half & 3/4 top interior hollow of woven willow stand (drawn behind lute)
    # Elliptical 3/4 top plane centered at (15.0, 31.5), rx=11.0, ry=4.8
    for sy in range(26, 37):
        for sx in range(4, 27):
            nx = (sx - 15.0) / 11.0
            ny = (sy - 31.5) / 4.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.74 and sy <= 32:
                    if d2 >= 0.89:
                        put(px, w, h, sx, sy, st[0] if sx < 18 else wd[0])
                    else:
                        braid = st[4] if (sx + sy) % 2 == 0 else st[3]
                        if sx >= 19:
                            braid = st[2] if (sx + sy) % 2 == 0 else st[1]
                        put(px, w, h, sx, sy, braid)
                else:
                    weave = st[1] if (sx + sy * 2) % 3 == 0 else (ea[0] if (sx + sy) % 2 == 0 else st[0])
                    put(px, w, h, sx, sy, weave)

    # Woven willow backrest fork rising behind the neck-body joint (x=15..24, y=15..27)
    for fy in range(15, 28):
        if 15 <= fy <= 26:
            lx = 16 if fy < 20 else 15
            put(px, w, h, lx - 1, fy, st[0])
            put(px, w, h, lx, fy, st[4] if fy % 2 == 0 else st[3])
            put(px, w, h, lx + 1, fy, st[2])
            if fy == 15:
                put(px, w, h, lx, 14, st[0])
        if 17 <= fy <= 27:
            rx = 23 if fy < 22 else 24
            put(px, w, h, rx - 1, fy, st[2] if fy % 2 == 0 else ea[1])
            put(px, w, h, rx, fy, st[1])
            put(px, w, h, rx + 1, fy, wd[0])
            if fy == 17:
                put(px, w, h, rx, 16, wd[0])
        if 20 <= fy <= 26:
            for wx in range(17, 23):
                c = st[2] if (wx + fy) % 2 == 0 else ea[0]
                if fy == 20:
                    c = st[0]
                put(px, w, h, wx, fy, c)

    # Small willow leaf sprouting from upper-right backrest post
    put(px, w, h, 24, 18, mo[0])
    put(px, w, h, 25, 18, mo[4])
    put(px, w, h, 26, 18, mo[0])
    put(px, w, h, 25, 19, mo[3])
    put(px, w, h, 26, 19, mo[2])
    put(px, w, h, 27, 19, mo[0])
    put(px, w, h, 25, 20, mo[0])

    # 3. Round-bodied lute seen from the side at a 3/4 angle
    ux, uy = 0.4166, -0.9091
    vx, vy = 0.9091, 0.4166

    # 3a. Curved 3D wooden bowl / side rib behind & down-right of soundboard
    bcx, bcy = 15.0, 30.8
    bra, brb = 7.7, 5.7
    for by in range(21, 40):
        for bx in range(7, 23):
            dx = bx - bcx
            dy = by - bcy
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy
            d2 = (u / bra) ** 2 + (v / brb) ** 2
            if d2 <= 1.0:
                if d2 >= 0.80:
                    put(px, w, h, bx, by, wd[0])
                else:
                    rib_stripe = int(round(u * 0.9)) % 3 == 0
                    if u > 2.0:
                        col = cd[4] if rib_stripe else cd[3]
                    elif u > -2.5:
                        col = cd[3] if rib_stripe else wd[4]
                    else:
                        col = wd[3] if rib_stripe else wd[2]
                    if v > 3.2:
                        col = wd[1]
                    put(px, w, h, bx, by, col)

    # 3b. Long darkwood neck & bent-back 3/4 pegbox
    for ny in range(6, 24):
        xc = 23.0 - (ny - 6.5) * (7.0 / 16.0)
        x_lo = int(round(xc - 2.5))
        x_fb1 = x_lo + 1
        x_fb2 = int(round(xc + 1.2))
        x_side = x_fb2 + 1
        x_ro = x_side + 1

        put(px, w, h, x_lo, ny, dw[0])
        is_fret = ny in (9, 12, 15, 18, 21)
        for fx in range(x_fb1, x_fb2 + 1):
            if is_fret:
                put(px, w, h, fx, ny, cd[3] if fx > x_fb1 else cd[4])
            else:
                put(px, w, h, fx, ny, dw[4] if fx == x_fb1 else dw[3])
        put(px, w, h, x_side, ny, dw[1] if ny % 2 == 0 else dw[2])
        put(px, w, h, x_ro, ny, dw[0])

    # Bent-back 3/4 pegbox (y=2..6, x=21..28)
    hline(px, w, h, 24, 27, 2, dw[0])
    put(px, w, h, 23, 3, dw[0])
    hline(px, w, h, 24, 27, 3, dw[5])
    put(px, w, h, 28, 3, dw[0])

    put(px, w, h, 22, 4, dw[0])
    hline(px, w, h, 23, 26, 4, dw[4])
    put(px, w, h, 27, 4, dw[2])
    put(px, w, h, 28, 4, dw[0])

    put(px, w, h, 21, 5, dw[0])
    hline(px, w, h, 22, 25, 5, dw[4])
    put(px, w, h, 26, 5, dw[1])
    put(px, w, h, 27, 5, dw[0])

    # Ivory nut at y=6..7
    put(px, w, h, 22, 6, cr[4])
    put(px, w, h, 23, 6, cr[5])
    put(px, w, h, 24, 7, cr[3])

    # Two broad tuning pegs on upper-left side and two on lower-right side of pegbox
    put(px, w, h, 22, 2, cd[3])
    put(px, w, h, 21, 2, cr[5])
    put(px, w, h, 21, 3, cr[4])
    put(px, w, h, 20, 2, cr[0])

    put(px, w, h, 21, 4, cd[3])
    put(px, w, h, 20, 4, cr[5])
    put(px, w, h, 20, 5, cr[4])
    put(px, w, h, 19, 4, cr[0])

    put(px, w, h, 28, 5, cd[3])
    put(px, w, h, 29, 5, cr[4])
    put(px, w, h, 29, 6, cd[4])
    put(px, w, h, 30, 5, cd[0])

    put(px, w, h, 27, 7, cd[2])
    put(px, w, h, 28, 7, cr[4])
    put(px, w, h, 28, 8, cd[4])
    put(px, w, h, 29, 7, cd[0])

    # 3c. Foreshortened pale wooden soundboard (angled 3/4 oval centered at (12.0, 29.5))
    scx, scy = 12.0, 29.5
    sra, srb = 8.2, 5.8
    soundboard_pts = set()
    for sy in range(21, 39):
        for sx in range(5, 20):
            dx = sx - scx
            dy = sy - scy
            u = dx * ux + dy * uy
            v = dx * vx + dy * vy
            d2 = (u / sra) ** 2 + (v / srb) ** 2
            if d2 <= 1.0:
                if d2 >= 0.80:
                    if v <= 1.2:
                        put(px, w, h, sx, sy, cr[0] if u < 3.0 else dw[0])
                    else:
                        put(px, w, h, sx, sy, cd[4])
                else:
                    soundboard_pts.add((sx, sy))
                    if u > 1.8 and v < 0.8:
                        col = cr[6]
                    elif u > -2.0 and v < 1.8:
                        col = cr[5]
                    elif v < 3.0 and u > -5.0:
                        col = cr[4]
                    else:
                        col = cr[3]
                    if int(round(v * 1.5)) == 1 and int(round(u)) in (-3, -2, 2, 3):
                        col = cr[4] if col == cr[5] else cr[3]
                    put(px, w, h, sx, sy, col)

    # 3d. Single small dark sound hole on upper-middle soundboard
    soundhole_dark = {(13, 27), (14, 27), (12, 28), (13, 28), (14, 28), (13, 29)}
    for hx, hy in soundhole_dark:
        put(px, w, h, hx, hy, dw[0])
    put(px, w, h, 15, 28, cd[2])
    put(px, w, h, 14, 29, cd[2])

    # 3e. Straight angled darkwood bridge near lower-left of soundboard
    bridge_pts = [(8, 32), (9, 33), (10, 33), (11, 34), (12, 34)]
    for bx, by in bridge_pts:
        put(px, w, h, bx, by, dw[2])
        put(px, w, h, bx, by + 1, dw[0] if bx in (9, 11) else cd[2])
    put(px, w, h, 9, 32, dw[4])
    put(px, w, h, 11, 33, dw[3])

    # 3f. Crisp parallel strings from bridge across single sound hole up to nut
    str1 = bresenham(10, 33, 22, 6)
    str2 = bresenham(12, 34, 24, 7)
    for idx, spts in enumerate((str1, str2)):
        for sx, sy in spts[1:-1]:
            if (sx, sy) in soundhole_dark:
                put(px, w, h, sx, sy, cr[5] if idx == 0 else cr[4])
            elif (sx, sy) in soundboard_pts:
                put(px, w, h, sx, sy, cd[3] if idx == 0 else cr[2])
            else:
                put(px, w, h, sx, sy, cr[5] if idx == 0 else ki[3])

    # 4. Front braided rim & woven wicker apron of willow stand (cradling bottom of lute)
    for sx in range(4, 27):
        nx = (sx - 15.0) / 11.0
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(31.5 + 4.5 * arc))
        y_bot = y_top + 7
        if sx in (4, 26):
            y_top = 31
            y_bot = 39
        elif sx in (5, 25):
            y_top = 33
            y_bot = 41

        for sy in range(y_top, y_bot + 1):
            dy = sy - y_top
            is_side_outline = sx == 4 or sx == 26
            if is_side_outline or sy == y_bot:
                put(px, w, h, sx, sy, st[0] if sx < 17 else wd[0])
            elif dy == 0:
                c = st[5] if (sx < 14 and sx % 2 == 0) else (st[4] if sx < 19 else st[2])
                put(px, w, h, sx, sy, c)
            elif dy == 1:
                c = st[3] if (sx + 1) % 2 == 0 and sx < 18 else (st[2] if sx < 21 else st[1])
                put(px, w, h, sx, sy, c)
            elif sy == y_bot - 1:
                c = st[2] if sx < 17 else st[1]
                put(px, w, h, sx, sy, c)
            else:
                row_idx = dy - 2
                phase = (sx + (2 if row_idx % 2 == 1 else 0)) % 4
                if phase == 0:
                    c = st[1] if sx < 17 else ea[0]
                elif row_idx % 2 == 0:
                    if sx < 12:
                        c = st[4] if phase == 2 else st[3]
                    elif sx < 20:
                        c = st[3] if phase == 2 else st[2]
                    else:
                        c = st[2] if phase == 2 else st[1]
                else:
                    if sx < 12:
                        c = cd[5] if phase == 2 else ea[3]
                    elif sx < 20:
                        c = cd[4] if phase == 2 else ea[2]
                    else:
                        c = ea[1] if phase == 2 else ea[0]
                put(px, w, h, sx, sy, c)

    # Small drooping green willow leaf sprig on left side of woven stand
    leaf_pixels = [
        (3, 30, mo[0]), (4, 30, mo[5]),
        (2, 31, mo[0]), (3, 31, mo[4]), (4, 31, mo[0]),
        (2, 32, mo[0]), (3, 32, mo[3]), (4, 32, mo[0]),
        (3, 33, mo[0]),
    ]
    for lx, ly, lcol in leaf_pixels:
        put(px, w, h, lx, ly, lcol)

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elf-birch-collar-mantle-box", 32, 32, draw_birch_collar_mantle_box()),
        ("fa-elf-willow-moon-guitar", 32, 48, draw_willow_moon_guitar()),
    ]

    for sprite_id, exp_w, exp_h, img in sprites:
        validate_sprite(img, exp_w, exp_h)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()