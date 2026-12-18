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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(
    draw: ImageDraw.ImageDraw,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw.rectangle([x0, y0, x1, y1], fill=color)


def dist_to_segment(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> tuple[float, float]:
    dx = bx - ax
    dy = by - ay
    len_sq = dx * dx + dy * dy
    if len_sq <= 1e-9:
        return math.hypot(px - ax, py - ay), 0.0
    t = ((px - ax) * dx + (py - ay) * dy) / len_sq
    t = max(0.0, min(1.0, t))
    proj_x = ax + t * dx
    proj_y = ay + t * dy
    return math.hypot(px - proj_x, py - proj_y), t


def draw_breadfruit_leaf(
    img: Image.Image,
    midrib: tuple[float, float, float, float],
    lobes: list[tuple[float, float, float, float, float, float]],
    sinuses: list[tuple[float, float, float, float, float]],
    light_bias: float,
    gleam: bool = False,
) -> None:
    w, h = img.size
    mx0, my0, mx1, my1 = midrib
    mask: set[tuple[int, int]] = set()

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            d_mid, t_mid = dist_to_segment(px, py, mx0, my0, mx1, my1)
            web_r = 1.45 - 0.35 * t_mid
            inside = d_mid <= web_r

            min_spine = d_mid
            for lx0, ly0, lx1, ly1, r0, r1 in lobes:
                d_lobe, t_lobe = dist_to_segment(px, py, lx0, ly0, lx1, ly1)
                if d_lobe < min_spine:
                    min_spine = d_lobe
                rad = r0 + (r1 - r0) * t_lobe
                if d_lobe <= rad:
                    inside = True

            if inside and d_mid > 1.48 and min_spine > 1.12:
                for sx0, sy0, sx1, sy1, sr in sinuses:
                    d_sin, _ = dist_to_segment(px, py, sx0, sy0, sx1, sy1)
                    if d_sin <= sr:
                        inside = False
                        break

            if inside:
                mask.add((x, y))

    # Keep main 4-connected component starting from midrib midpoint
    seed = (int((mx0 + mx1) * 0.5), int((my0 + my1) * 0.5))
    if seed not in mask and mask:
        seed = min(mask, key=lambda p: (p[0] - mx0) ** 2 + (p[1] - my0) ** 2)
    connected: set[tuple[int, int]] = set()
    if seed in mask:
        stack = [seed]
        connected.add(seed)
        while stack:
            cx, cy = stack.pop()
            for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
                if (nx, ny) in mask and (nx, ny) not in connected:
                    connected.add((nx, ny))
                    stack.append((nx, ny))
    mask = connected

    if not mask:
        return

    cx_mean = sum(p[0] for p in mask) / len(mask)
    cy_mean = sum(p[1] for p in mask) / len(mask)
    fol = PAL["foliage"]
    moss = PAL["moss"]

    outline_set: set[tuple[int, int]] = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            outline_set.add((x, y))

    for x, y in mask:
        px, py = x + 0.5, y + 0.5
        if (x, y) in outline_set:
            # Top-left rim gets slightly softer dark green outline; bottom-right & sinuses get deepest
            is_top_left = ((x - 1, y) not in mask or (x, y - 1) not in mask) and (
                (x + 1, y) in mask and (x, y + 1) in mask
            )
            if is_top_left and (x - cx_mean + y - cy_mean) < -2.0:
                put_px(img, x, y, fol[1])
            else:
                put_px(img, x, y, fol[0])
            continue

        d_mid, t_mid = dist_to_segment(px, py, mx0, my0, mx1, my1)
        if d_mid <= 0.58 and t_mid < 0.90:
            put_px(img, x, y, fol[6] if light_bias >= -0.15 else fol[5])
            continue

        # Lateral lobe veins
        on_lobe_vein = False
        best_lobe_d = 99.0
        for lx0, ly0, lx1, ly1, _, _ in lobes[1:]:
            dl, tl = dist_to_segment(px, py, lx0, ly0, lx1, ly1)
            if dl < best_lobe_d:
                best_lobe_d = dl
            if dl <= 0.45 and 0.12 < tl < 0.78 and ((x + y) % 2 == 0):
                on_lobe_vein = True

        dir_term = -(x - cx_mean) * 0.085 - (y - cy_mean) * 0.115
        ridge_term = max(0.0, 0.35 - min(d_mid, best_lobe_d) * 0.14)
        val = 3.55 + dir_term + ridge_term + light_bias

        if on_lobe_vein:
            idx = 5 if val >= 3.3 else 4
            put_px(img, x, y, fol[idx])
        elif gleam and val > 4.75 and (x + y) % 3 == 0:
            put_px(img, x, y, moss[5])
        else:
            idx = int(round(val))
            idx = max(1, min(6, idx))
            put_px(img, x, y, fol[idx])


def make_breadfruit_sapling_hamper() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    steel = PAL["steel"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow under the hamper (shifted +1px right for top-left light)
    fill_rect(draw, 7, 45, 25, 45, ink[0])
    put_px(img, 6, 45, pav[0])
    put_px(img, 26, 45, pav[0])
    fill_rect(draw, 8, 46, 24, 46, pav[0])

    # 2. Backpack shoulder straps (upper back anchor tabs + arching side loops with metal buckles)
    # Upper back strap anchor tabs peeking above back wicker rim
    for sx_start, shade_hi, shade_lo in ((9, cha[5], cha[4]), (20, cha[4], cha[3])):
        fill_rect(draw, sx_start, 20, sx_start + 2, 20, cha[0])
        put_px(img, sx_start, 21, cha[0])
        put_px(img, sx_start + 1, 21, shade_hi)
        put_px(img, sx_start + 2, 21, shade_lo)
        put_px(img, sx_start + 3 if sx_start == 20 else sx_start - 1, 21, cha[0])

    # Left shoulder strap loop (x=2..6, y=24..42, daylight gap at x=6, y=30..36)
    put_px(img, 5, 24, cha[0])
    put_px(img, 6, 24, cha[0])
    put_px(img, 4, 25, cha[0])
    put_px(img, 5, 25, cha[6])
    put_px(img, 6, 25, cha[4])
    for y in range(26, 30):
        put_px(img, 3, y, cha[0])
        put_px(img, 4, y, cha[6] if y < 28 else cha[5])
        put_px(img, 5, y, cha[4])
        put_px(img, 6, y, cha[0])
    for y in range(30, 37):
        put_px(img, 2, y, cha[0])
        put_px(img, 3, y, cha[5])
        put_px(img, 4, y, cha[4])
        put_px(img, 5, y, cha[0])
    # Left strap metal buckle
    put_px(img, 3, 33, steel[5])
    put_px(img, 4, 33, steel[4])
    put_px(img, 3, 34, steel[3])
    put_px(img, 4, 34, steel[2])
    for y in range(37, 41):
        put_px(img, 3, y, cha[0])
        put_px(img, 4, y, cha[4])
        put_px(img, 5, y, cha[3])
        put_px(img, 6, y, cha[0])
    put_px(img, 4, 41, cha[0])
    put_px(img, 5, 41, cha[3])
    put_px(img, 6, 41, cha[2])
    put_px(img, 5, 42, cha[0])
    put_px(img, 6, 42, cha[0])

    # Right shoulder strap loop (x=25..29, y=24..42, shaded darker, daylight gap at x=25, y=30..36)
    put_px(img, 25, 24, cha[0])
    put_px(img, 26, 24, cha[0])
    put_px(img, 25, 25, cha[3])
    put_px(img, 26, 25, cha[4])
    put_px(img, 27, 25, cha[0])
    for y in range(26, 30):
        put_px(img, 25, y, cha[0])
        put_px(img, 26, y, cha[3])
        put_px(img, 27, y, cha[2])
        put_px(img, 28, y, cha[0])
    for y in range(30, 37):
        put_px(img, 26, y, cha[0])
        put_px(img, 27, y, cha[3])
        put_px(img, 28, y, cha[2])
        put_px(img, 29, y, cha[0])
    # Right strap metal buckle
    put_px(img, 27, 33, steel[4])
    put_px(img, 28, 33, steel[3])
    put_px(img, 27, 34, steel[2])
    put_px(img, 28, 34, steel[1])
    for y in range(37, 41):
        put_px(img, 25, y, cha[0])
        put_px(img, 26, y, cha[2])
        put_px(img, 27, y, cha[1])
        put_px(img, 28, y, cha[0])
    put_px(img, 25, 41, cha[1])
    put_px(img, 26, 41, cha[2])
    put_px(img, 27, 41, cha[0])
    put_px(img, 25, 42, cha[0])
    put_px(img, 26, 42, cha[0])

    # 3. Tall square woven backpack hamper (front face y=29..44, plain woven sides, no facial cues)
    fill_rect(draw, 7, 29, 24, 44, straw[0])

    # Bottom braided wicker foot rail (y=43)
    for x in range(8, 24):
        if x < 15:
            c = straw[3] if x % 2 == 0 else straw[2]
        else:
            c = straw[2] if x % 2 == 0 else straw[1]
        put_px(img, x, 43, c)

    # Vertical wrapped corner posts (x=8 left lit, x=23 right shaded)
    for y in range(29, 43):
        put_px(img, 8, y, straw[4] if y % 2 == 0 else straw[3])
        put_px(img, 23, y, straw[2] if y % 2 == 0 else straw[1])

    # Plain staggered horizontal basketweave panel (x=9..22, y=29..42)
    for band in range(7):
        y0 = 29 + band * 2
        shift = (band % 2) * 2
        falloff = 1 if band >= 5 else 0
        for x in range(9, 23):
            is_warp_dip = ((x - 9 + shift) % 4) == 3
            if x <= 13:
                hi, lo, dip = 5 - falloff, 3 - falloff, 2 - falloff
            elif x <= 18:
                hi, lo, dip = 4 - falloff, 2 - falloff, 1
            else:
                hi, lo, dip = 3 - falloff, 1, 0

            if is_warp_dip:
                put_px(img, x, y0, straw[max(0, dip + 1)])
                put_px(img, x, y0 + 1, straw[max(0, dip)])
            else:
                put_px(img, x, y0, straw[max(1, hi)])
                put_px(img, x, y0 + 1, straw[max(0, lo)])

    # Cast shadow directly beneath overhanging rolled top rim (y=29)
    for x in range(8, 24):
        if x <= 13:
            put_px(img, x, 29, straw[2])
        elif x <= 18:
            put_px(img, x, 29, straw[1])
        else:
            put_px(img, x, 29, straw[0])

    # 4. Top 3/4 Plane of Hamper: overhanging braided rim + dark potting soil interior (y=21..28)
    fill_rect(draw, 7, 21, 24, 21, straw[0])
    put_px(img, 6, 22, straw[0])
    put_px(img, 25, 22, straw[0])
    for x in range(7, 25):
        base_idx = 4 if x < 16 else 3
        if x % 3 == 1:
            base_idx -= 1
        put_px(img, x, 22, straw[base_idx])

    # Left & right top-plane rim walls + inner bevel (y=23..26)
    for y in range(23, 27):
        put_px(img, 6, y, straw[0])
        put_px(img, 7, y, straw[5] if y <= 24 else straw[4])
        put_px(img, 8, y, straw[2])

        put_px(img, 23, y, straw[1])
        put_px(img, 24, y, straw[3] if y <= 24 else straw[2])
        put_px(img, 25, y, straw[0])

    # Packed dark potting soil & moss tufts inside open top (x=9..22, y=23..26)
    for y in range(23, 27):
        for x in range(9, 23):
            if y == 23 or (13 <= x <= 18 and y <= 25):
                c = soil[0] if (x + y) % 3 == 0 else soil[1]
            elif x <= 13:
                c = soil[3] if (x * 3 + y) % 4 == 0 else soil[2]
            else:
                c = soil[2] if (x + y) % 3 == 0 else soil[1]
            put_px(img, x, y, c)

    # Small green moss cushions around root bed
    put_px(img, 10, 25, moss[3])
    put_px(img, 11, 25, moss[2])
    put_px(img, 11, 26, moss[1])
    put_px(img, 19, 25, moss[2])
    put_px(img, 20, 25, moss[1])

    # Front rolled wicker rim overhanging front face (y=27..28)
    put_px(img, 6, 27, straw[0])
    put_px(img, 25, 27, straw[0])
    for x in range(7, 25):
        if x <= 13:
            idx = 4 if x % 3 == 0 else 5
        elif x <= 19:
            idx = 3 if x % 3 == 0 else 4
        else:
            idx = 2 if x % 3 == 0 else 3
        put_px(img, x, 27, straw[idx])

    put_px(img, 7, 28, straw[0])
    put_px(img, 24, 28, straw[0])
    for x in range(8, 24):
        if x <= 13:
            put_px(img, x, 28, straw[3])
        elif x <= 19:
            put_px(img, x, 28, straw[2])
        else:
            put_px(img, x, 28, straw[1])

    # 5. Young Breadfruit Sapling Stem & Petioles
    # Root flare in soil
    put_px(img, 14, 25, wood[1])
    put_px(img, 15, 25, cedar[3])
    put_px(img, 16, 25, wood[3])
    put_px(img, 17, 25, wood[0])
    # Woody sapling stem transitioning to green shoot
    for y in range(15, 25):
        if y >= 18:
            put_px(img, 14, y, wood[0])
            put_px(img, 15, y, cedar[4] if y < 22 else cedar[3])
            put_px(img, 16, y, cedar[2] if y < 22 else wood[3])
            put_px(img, 17, y, wood[0])
        else:
            put_px(img, 14, y, fol[0])
            put_px(img, 15, y, moss[3])
            put_px(img, 16, y, moss[1])
            put_px(img, 17, y, fol[0])

    # 6. Three big deeply-lobed Breadfruit Leaves
    # Leaf 1: Top-Center Leaf (towering back/up, y=1..15)
    draw_breadfruit_leaf(
        img,
        midrib=(15.5, 14.5, 15.5, 2.0),
        lobes=[
            (15.5, 6.0, 15.5, 2.1, 2.05, 1.25),
            (14.8, 8.2, 9.5, 4.2, 1.85, 1.25),
            (16.2, 8.2, 21.5, 4.2, 1.85, 1.25),
            (14.8, 12.0, 8.8, 9.2, 1.85, 1.25),
            (16.2, 12.0, 22.2, 9.2, 1.85, 1.25),
        ],
        sinuses=[
            (11.5, 2.4, 13.0, 5.8, 1.05),
            (19.5, 2.4, 18.0, 5.8, 1.05),
            (8.4, 6.5, 12.6, 9.3, 1.05),
            (22.6, 6.5, 18.4, 9.3, 1.05),
        ],
        light_bias=0.15,
        gleam=True,
    )

    # Branching petioles to right and left leaves
    for px_s, py_s, c_s in ((13, 17, fol[4]), (13, 18, fol[1]), (18, 17, fol[3]), (18, 18, fol[0])):
        put_px(img, px_s, py_s, c_s)

    # Leaf 2: Right Leaf (spreading right, shaded slightly deeper on right, y=8..22)
    draw_breadfruit_leaf(
        img,
        midrib=(16.5, 17.2, 28.5, 12.5),
        lobes=[
            (25.0, 13.9, 28.6, 12.5, 1.95, 1.25),
            (22.8, 14.7, 25.8, 9.2, 1.80, 1.25),
            (19.0, 16.2, 21.2, 10.5, 1.80, 1.25),
            (23.4, 14.5, 27.4, 18.4, 1.80, 1.25),
            (19.5, 16.0, 23.0, 20.6, 1.80, 1.25),
        ],
        sinuses=[
            (28.2, 9.8, 25.2, 12.2, 1.02),
            (23.7, 9.0, 21.6, 13.4, 1.02),
            (29.2, 15.6, 25.6, 15.3, 1.02),
            (25.7, 20.3, 22.2, 17.2, 1.02),
        ],
        light_bias=-0.35,
        gleam=False,
    )

    # Leaf 3: Left Leaf (spreading left, catching top-left sun, y=7..21)
    draw_breadfruit_leaf(
        img,
        midrib=(14.5, 16.8, 2.5, 11.2),
        lobes=[
            (6.0, 12.8, 2.4, 11.2, 1.95, 1.25),
            (8.2, 13.9, 5.2, 8.3, 1.80, 1.25),
            (12.0, 15.6, 9.8, 9.8, 1.80, 1.25),
            (7.6, 13.6, 3.6, 17.5, 1.80, 1.25),
            (11.5, 15.4, 8.0, 20.0, 1.80, 1.25),
        ],
        sinuses=[
            (2.8, 8.5, 5.8, 11.2, 1.02),
            (7.3, 8.2, 9.4, 12.6, 1.02),
            (1.8, 14.5, 5.4, 14.3, 1.02),
            (5.3, 19.5, 8.8, 16.4, 1.02),
        ],
        light_bias=0.40,
        gleam=True,
    )

    # Central unfurling apical shoot bud at crown junction (x=15..16, y=14..16)
    put_px(img, 15, 14, fol[6])
    put_px(img, 16, 14, fol[4])
    put_px(img, 15, 15, fol[5])
    put_px(img, 16, 15, fol[3])
    put_px(img, 15, 16, fol[4])
    put_px(img, 16, 16, fol[2])

    return img


def make_lobster_pot_parcel_box() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    pav = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    white = PAL["white"]
    steel = PAL["steel"]
    red = PAL["red"]
    aka = PAL["aka"]

    # 1. Soft opaque contact shadow (y=28..29)
    fill_rect(draw, 2, 28, 29, 28, ink[0])
    put_px(img, 1, 28, pav[0])
    put_px(img, 30, 28, pav[0])
    fill_rect(draw, 4, 29, 29, 29, pav[0])

    # 2. Continuous flat wooden bottom skid runners (x=1..30, y=25..27)
    fill_rect(draw, 1, 25, 30, 27, wood[0])
    put_px(img, 1, 26, wood[4])
    put_px(img, 30, 26, wood[2])
    for x in range(2, 30):
        if x <= 11:
            put_px(img, x, 25, wood[4])
            put_px(img, x, 26, wood[3])
        elif x <= 20:
            put_px(img, x, 25, wood[3])
            put_px(img, x, 26, wood[2])
        else:
            put_px(img, x, 25, wood[2])
            put_px(img, x, 26, wood[1])

    # 3. Rectangular wooden slatted trap box outer frame & dark interior (x=2..29, y=5..24)
    # Top plane: y=5..14 (10px), Front face: y=15..27 (13px) -> ~43% top plane in 3/4 view
    fill_rect(draw, 2, 5, 29, 24, wood[0])
    fill_rect(draw, 3, 6, 28, 24, dwood[0])

    # Subtle muted glimpse of wrapped parcel tucked inside slatted chamber gaps
    fill_rect(draw, 6, 7, 16, 13, aka[1])
    fill_rect(draw, 7, 8, 14, 12, aka[2])
    fill_rect(draw, 6, 17, 16, 23, aka[1])
    fill_rect(draw, 7, 18, 13, 21, aka[2])

    # Structural wooden vertical/top frame posts: left (x=3), divider (x=19..20), right (x=28)
    for y in range(6, 25):
        if y < 14:
            put_px(img, 3, y, wood[5])
            put_px(img, 19, y, wood[5])
            put_px(img, 20, y, wood[3])
            put_px(img, 28, y, wood[3])
        elif y == 14:
            put_px(img, 3, y, wood[6])
            put_px(img, 19, y, wood[6])
            put_px(img, 20, y, wood[4])
            put_px(img, 28, y, wood[4])
        else:
            put_px(img, 3, y, wood[4] if y < 20 else wood[3])
            put_px(img, 19, y, wood[3] if y < 20 else wood[2])
            put_px(img, 20, y, wood[2] if y < 20 else wood[1])
            put_px(img, 28, y, wood[2] if y < 20 else wood[1])

    # Frame rails across the netted right bay (x=21..27)
    for x in range(21, 28):
        put_px(img, x, 6, wood[4] if x < 25 else wood[3])
        put_px(img, x, 14, wood[5] if x < 25 else wood[4])
        put_px(img, x, 15, wood[2] if x < 25 else wood[1])

    # 4. Horizontal wooden lath slats on Top Plane (y=6..14) and Front Face (y=15..23)
    # Top plane slats across x=4..18 (gaps at y=7, y=10, y=13)
    for x in range(4, 19):
        # Back top slat (y=6)
        put_px(img, x, 6, cedar[5] if x < 12 else cedar[4])
        # Mid-back top slat (y=8..9)
        put_px(img, x, 8, cedar[5] if x < 14 else cedar[4])
        put_px(img, x, 9, cedar[4] if x < 13 else cedar[3])
        # Mid-front top slat (y=11..12)
        put_px(img, x, 11, cedar[5] if x < 14 else cedar[4])
        put_px(img, x, 12, cedar[4] if x < 13 else cedar[3])
        # Front-top corner bevel beam (y=14..15)
        put_px(img, x, 14, cedar[6] if x < 12 else cedar[5])
        put_px(img, x, 15, cedar[1])

    # Wood grain accents on top slats
    for gx, gy, gc in ((6, 8, cedar[6]), (15, 9, cedar[2]), (7, 11, cedar[6]), (16, 12, cedar[2])):
        put_px(img, gx, gy, gc)

    # Front face slats across x=4..18 (gaps at y=18, y=21, y=24)
    for x in range(4, 19):
        # Upper front slat (y=16..17)
        put_px(img, x, 16, cedar[4] if x < 13 else cedar[3])
        put_px(img, x, 17, cedar[3] if x < 12 else cedar[2])
        # Middle front slat (y=19..20)
        put_px(img, x, 19, cedar[4] if x < 11 else cedar[3])
        put_px(img, x, 20, cedar[2] if x < 14 else cedar[1])
        # Lower front slat (y=22..23)
        put_px(img, x, 22, cedar[3] if x < 12 else cedar[2])
        put_px(img, x, 23, cedar[2] if x < 12 else cedar[1])

    # Small steel nail heads fastening slats to left & divider posts
    for ny in (8, 11):
        put_px(img, 3, ny, steel[4])
        put_px(img, 19, ny, steel[4])
    for ny in (16, 19, 22):
        put_px(img, 3, ny, steel[3])
        put_px(img, 19, ny, steel[2])

    # 5. Knotted diamond rope netting at the right end (x=21..27)
    # Top bay netting (y=7..13)
    for y in range(7, 14):
        for x in range(21, 28):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                put_px(img, x, y, straw[5])
            elif d1:
                put_px(img, x, y, straw[4])
            elif d2:
                put_px(img, x, y, straw[3])

    # Front bay netting (y=16..24)
    for y in range(16, 25):
        for x in range(21, 28):
            d1 = (x + y) % 4 == 0
            d2 = (x - y) % 4 == 0
            if d1 and d2:
                put_px(img, x, y, straw[4])
            elif d1:
                put_px(img, x, y, straw[3])
            elif d2:
                put_px(img, x, y, straw[2])

    # Rope lashings tying the net onto the adjacent wooden posts & rails
    for ly in (8, 12):
        put_px(img, 20, ly, straw[4])
        put_px(img, 28, ly, straw[3])
    for ly in (16, 20, 24):
        put_px(img, 20, ly, straw[3])
        put_px(img, 28, ly, straw[2])
    for lx in (22, 26):
        put_px(img, lx, 6, straw[4])
        put_px(img, lx, 14, straw[5])
        put_px(img, lx, 15, straw[2])
        put_px(img, lx, 25, straw[2])

    # 6. Cross-tied parcel string around the trap box
    # Lengthwise horizontal string across top plane (y=9, x=2..29)
    put_px(img, 2, 9, cream[0])
    put_px(img, 29, 9, cream[0])
    for x in range(3, 29):
        put_px(img, x, 9, cream[5] if x < 20 else cream[4])
        if x < 19:
            put_px(img, x, 10, wood[1])
    # Side wrap ticks of lengthwise string on front-left & front-right posts
    put_px(img, 2, 10, cream[2])
    put_px(img, 29, 10, cream[1])

    # Vertical girth string wrapping around box at x=7..8 (y=5..27)
    put_px(img, 7, 5, cream[0])
    put_px(img, 8, 5, cream[0])
    for y in range(6, 15):
        in_gap = y in (7, 10, 13)
        put_px(img, 7, y, cream[5] if in_gap else cream[6])
        put_px(img, 8, y, cream[2] if in_gap else cream[3])
    for y in range(15, 27):
        in_gap = y in (18, 21, 24)
        put_px(img, 7, y, cream[4] if in_gap else cream[5])
        put_px(img, 8, y, cream[1] if in_gap else cream[2])
    put_px(img, 7, 27, cream[0])
    put_px(img, 8, 27, cream[0])

    # Twine bow knot on top at intersection (7..8, 9)
    put_px(img, 5, 7, cream[5])
    put_px(img, 6, 8, cream[6])
    put_px(img, 5, 8, cream[2])
    put_px(img, 9, 7, cream[5])
    put_px(img, 9, 8, cream[6])
    put_px(img, 10, 8, cream[2])
    put_px(img, 7, 9, white[6])
    put_px(img, 8, 9, cream[6])
    put_px(img, 6, 10, cream[4])
    put_px(img, 9, 10, cream[5])
    put_px(img, 10, 9, cream[6])

    # 7. Paper parcel shipping tag on top plane (x=11..18, y=7..12, clipped left corners)
    # Subtle drop shadow of tag onto top slats
    fill_rect(draw, 12, 13, 18, 13, wood[0])
    for sy in range(8, 13):
        put_px(img, 19, sy, wood[1] if sy != 9 else cream[2])

    # Tag outline (white[1] top-left, white[0] bottom-right)
    for x in range(12, 18):
        put_px(img, x, 7, white[1])
        put_px(img, x, 12, white[0])
    put_px(img, 18, 7, white[0])
    put_px(img, 18, 12, white[0])
    for y in range(8, 12):
        put_px(img, 11, y, white[1])
        put_px(img, 18, y, white[0])

    # Paper interior (x=12..17, y=8..11)
    for y in range(8, 12):
        for x in range(12, 18):
            if y <= 9 and x <= 16:
                put_px(img, x, y, white[6])
            elif y == 11 and x >= 16:
                put_px(img, x, y, white[4])
            else:
                put_px(img, x, y, white[5])

    # Reinforced red parcel-tag eyelet + twine tie loop into knot
    put_px(img, 11, 9, cream[6])
    put_px(img, 12, 9, red[3])
    put_px(img, 12, 10, red[2])

    # Tiny handwritten ink address lines on tag
    put_px(img, 14, 9, ink[2])
    put_px(img, 15, 9, white[1])
    put_px(img, 16, 9, ink[2])
    put_px(img, 14, 10, white[2])
    put_px(img, 15, 10, white[1])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image contains no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-breadfruit-sapling-hamper", (32, 48), make_breadfruit_sapling_hamper()),
        ("fa-lobster-pot-parcel-box", (32, 32), make_lobster_pot_parcel_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()