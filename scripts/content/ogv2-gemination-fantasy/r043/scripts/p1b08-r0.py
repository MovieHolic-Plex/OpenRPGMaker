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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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
VALID_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_point_to_segment(px: float, py: float, x0: float, y0: float, x1: float, y1: float) -> tuple[float, float]:
    dx = x1 - x0
    dy = y1 - y0
    len_sq = dx * dx + dy * dy
    if len_sq == 0.0:
        return math.hypot(px - x0, py - y0), 0.0
    t = ((px - x0) * dx + (py - y0) * dy) / len_sq
    t_clamped = max(0.0, min(1.0, t))
    proj_x = x0 + t_clamped * dx
    proj_y = y0 + t_clamped * dy
    return math.hypot(px - proj_x, py - proj_y), t


def is_border_4(mask: set[tuple[int, int]], x: int, y: int) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_pear(
    img: Image.Image,
    bx: float,
    by: float,
    brx: float,
    bry: float,
    nx: float,
    ny: float,
    nrx: float,
    nry: float,
    leaf_dir: int,
) -> None:
    yel = PAL["yellow"]
    wood = PAL["wood"]
    fol = PAL["foliage"]

    pear_mask: set[tuple[int, int]] = set()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            db = ((x - bx) / brx) ** 2 + ((y - by) / bry) ** 2
            dn = ((x - nx) / nrx) ** 2 + ((y - ny) / nry) ** 2
            # Smooth waist bridge between neck and belly
            mx = 0.5 * (bx + nx)
            my = 0.5 * (by + ny)
            dm = ((x - mx) / (0.82 * brx)) ** 2 + ((y - my) / (0.75 * bry)) ** 2
            if db <= 1.0 or dn <= 1.0 or dm <= 1.0:
                pear_mask.add((x, y))

    for x, y in pear_mask:
        if is_border_4(pear_mask, x, y):
            put_px(img, x, y, yel[0])
            continue
        # Normalized position for 3/4 top-left lighting
        lx = (x - bx) / brx
        ly = (y - (by - 1.2)) / (bry + 1.4)
        light = -0.58 * lx - 0.68 * ly
        if light > 0.42:
            col = yel[5]
        elif light > 0.10:
            col = yel[4]
        elif light > -0.22:
            col = yel[3]
        elif light > -0.52:
            col = yel[2]
        else:
            col = yel[1]
        put_px(img, x, y, col)

    # Crisp 2px top-left specular gleam
    sx = int(round(nx - 0.7))
    sy = int(round(ny - 0.5))
    if (sx, sy) in pear_mask and not is_border_4(pear_mask, sx, sy):
        put_px(img, sx, sy, yel[5])
    if (sx, sy + 1) in pear_mask and not is_border_4(pear_mask, sx, sy + 1):
        put_px(img, sx, sy + 1, yel[5])

    # Tiny woody stem at crown of pear
    st_x = int(round(nx))
    st_y = int(round(ny - nry))
    put_px(img, st_x, st_y, wood[1])
    put_px(img, st_x, st_y - 1, wood[4])
    put_px(img, st_x + leaf_dir, st_y - 1, fol[5])
    put_px(img, st_x + 2 * leaf_dir, st_y, fol[3])
    put_px(img, st_x + leaf_dir, st_y, fol[2])


def make_ribbon_pear_topiary() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    brick = PAL["brick"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    fol = PAL["foliage"]

    # 1. Soft opaque contact shadow at base (y=44..46)
    for y in range(43, 48):
        for x in range(5, 27):
            d = ((x - 15.5) / 8.8) ** 2 + ((y - 45.2) / 1.9) ** 2
            if d <= 0.52:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[2])

    # 2. Compact 3/4 terracotta nursery pot (y=36..45)
    pot_body: set[tuple[int, int]] = set()
    for y in range(39, 46):
        t = (y - 39) / 6.0
        half_w = 7.4 - 1.7 * t
        if y == 45:
            half_w = 4.6
        for x in range(w):
            if abs(x - 15.5) <= half_w:
                pot_body.add((x, y))

    for x, y in pot_body:
        if is_border_4(pot_body, x, y) and y >= 40:
            put_px(img, x, y, brick[0])
        else:
            nx_norm = (x - 15.5) / 7.5
            if y == 40:
                col = brick[1] if nx_norm > 0.2 else brick[2]
            elif nx_norm < -0.45:
                col = brick[5]
            elif nx_norm < -0.05:
                col = brick[4]
            elif nx_norm < 0.35:
                col = brick[3]
            elif nx_norm < 0.68:
                col = brick[2]
            else:
                col = brick[1]
            put_px(img, x, y, col)

    # Pot rim collar & 3/4 elliptical soil top plane (y=36..40)
    rim_mask: set[tuple[int, int]] = set()
    soil_mask: set[tuple[int, int]] = set()
    for y in range(35, 42):
        for x in range(6, 26):
            dr = ((x - 15.5) / 7.9) ** 2 + ((y - 38.2) / 2.2) ** 2
            ds = ((x - 15.5) / 6.0) ** 2 + ((y - 38.1) / 1.4) ** 2
            if dr <= 1.0:
                rim_mask.add((x, y))
            if ds <= 1.0:
                soil_mask.add((x, y))

    for x, y in rim_mask:
        if is_border_4(rim_mask, x, y):
            put_px(img, x, y, brick[0])
        else:
            nx_norm = (x - 15.5) / 7.9
            ny_norm = (y - 38.2) / 2.2
            if nx_norm + ny_norm < -0.35:
                put_px(img, x, y, brick[6])
            elif nx_norm < 0.15:
                put_px(img, x, y, brick[5])
            elif nx_norm < 0.55:
                put_px(img, x, y, brick[4])
            else:
                put_px(img, x, y, brick[2])

    for x, y in soil_mask:
        if y <= 37:
            put_px(img, x, y, soil[0])
        elif (x + y) % 3 == 0 and x < 16:
            put_px(img, x, y, soil[3])
        elif x < 17:
            put_px(img, x, y, soil[2])
        else:
            put_px(img, x, y, soil[1])

    # 3. Young pear tree trunk curving around a single open oval (y=14..38)
    trunk_mask: set[tuple[int, int]] = set()
    for y in range(14, 39):
        for x in range(4, 28):
            d_out = ((x - 15.5) / 9.8) ** 2 + ((y - 24.8) / 10.6) ** 2
            d_in = ((x - 15.5) / 6.1) ** 2 + ((y - 24.3) / 7.0) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                trunk_mask.add((x, y))
            # Base stem rooted into soil
            if 34 <= y <= 38 and abs(x - 15.5) <= (2.3 if y <= 36 else 1.8):
                trunk_mask.add((x, y))

    for x, y in trunk_mask:
        # Keep bottom rooted smoothly into soil without harsh horizontal cutoff
        is_edge = False
        for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_p, ny_p) not in trunk_mask:
                if y == 38 and ny_p == 39:
                    continue
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, wood[0])
            continue

        # 3/4 cylindrical bark lighting + ribbon twist grain
        # Determine local cross-section bias
        ang = math.atan2(y - 24.8, x - 15.5)
        twist = ((x + y) % 4 == 0)
        if y >= 31 and 10 <= x <= 21:
            # Lower curve: top edge faces upward in 3/4 view
            if y <= 32:
                col = cedar[5] if x < 16 else wood[5]
            elif y == 33:
                col = wood[4] if x < 18 else wood[3]
            else:
                col = wood[2]
        elif x < 15.5:
            # Left arc of the oval
            if x <= 7:
                col = wood[6] if not twist else cedar[4]
            elif x == 8:
                col = wood[4]
            else:
                col = wood[3] if y > 22 else wood[2]
        else:
            # Right arc of the oval
            if x <= 23 and y < 27:
                col = wood[5] if not twist else wood[4]
            elif x <= 23:
                col = wood[4]
            elif x == 24:
                col = wood[3]
            else:
                col = wood[2]
        if ang > 0.8 and y > 35:
            col = wood[3] if x <= 15 else wood[2]
        put_px(img, x, y, col)

    # Small golden straw nursery tie where the ribbon stem splits at base of oval (y=35..36)
    for x in range(13, 19):
        put_px(img, x, 35, straw[0] if x in (13, 18) else (straw[5] if x == 15 else straw[4]))
        put_px(img, x, 36, straw[0] if x in (13, 18) else (straw[3] if x <= 15 else straw[2]))

    # Two tiny outer sprout leaves on side arcs (do not touch open oval)
    for lx, ly, d in ((5, 23, -1), (26, 24, 1)):
        put_px(img, lx, ly, fol[0])
        put_px(img, lx + d, ly, fol[0])
        put_px(img, lx, ly - 1, fol[5] if d < 0 else fol[4])
        put_px(img, lx + d, ly - 1, fol[3])

    # 4. Lush green leaf crown at the top (y=1..16, x=3..28)
    puffs = [
        (15.5, 7.2, 7.6, 5.8),
        (10.0, 7.6, 5.2, 4.8),
        (21.0, 8.0, 5.2, 4.8),
        (8.2, 11.4, 4.4, 3.8),
        (13.0, 12.4, 4.8, 3.7),
        (18.2, 12.4, 4.8, 3.7),
        (23.0, 11.5, 4.4, 3.8),
    ]
    crown_mask: set[tuple[int, int]] = set()
    for y in range(1, 18):
        for x in range(2, 30):
            for cx, cy, rx, ry in puffs:
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    crown_mask.add((x, y))
                    break

    # Sub-clump centers for crisp pixel-art foliage volume
    clumps = [
        (10.5, 5.0, 3.8),
        (15.5, 4.2, 4.2),
        (20.5, 5.8, 3.8),
        (8.0, 9.8, 3.6),
        (13.2, 9.2, 4.0),
        (18.5, 9.6, 4.0),
        (23.0, 10.2, 3.5),
        (10.5, 13.0, 3.5),
        (15.8, 13.2, 3.8),
        (20.8, 13.0, 3.5),
    ]

    for x, y in crown_mask:
        if is_border_4(crown_mask, x, y):
            put_px(img, x, y, fol[0])
            continue

        # Global 3/4 dome illumination (top plane y=2..9 lit, front skirt y=10..16 shaded)
        gx = (x - 15.5) / 11.5
        gy = (y - 8.5) / 7.5
        g_light = -0.45 * gx - 0.78 * gy

        # Nearest leaf clump local bump
        best_d = 999.0
        best_cl = (15.5, 8.0, 4.0)
        for cl in clumps:
            d = math.hypot(x - cl[0], y - cl[1]) / cl[2]
            if d < best_d:
                best_d = d
                best_cl = cl
        lx = (x - best_cl[0]) / best_cl[2]
        ly = (y - best_cl[1]) / best_cl[2]
        l_light = -0.40 * lx - 0.55 * ly

        # Crevice shadow under upper clumps
        score = 0.68 * g_light + 0.42 * l_light
        if best_d > 0.88 and ly > 0.25:
            score -= 0.28

        if score > 0.48:
            col = fol[6]
        elif score > 0.18:
            col = fol[5]
        elif score > -0.10:
            col = fol[4]
        elif score > -0.36:
            col = fol[3]
        elif score > -0.60:
            col = fol[2]
        else:
            col = fol[1]
        put_px(img, x, y, col)

    # 5. Cast subtle contact shadow on lower branch curve under the two pears
    for sx in (10, 11, 12, 13, 18, 19, 20, 21):
        if (sx, 34) in trunk_mask:
            put_px(img, sx, 34, wood[1])

    # 6. Two large yellow pears resting against the lower curve (leaving y=17..25 oval wide open)
    draw_pear(img, bx=11.4, by=31.2, brx=3.3, bry=2.8, nx=11.6, ny=28.0, nrx=2.1, nry=2.0, leaf_dir=-1)
    draw_pear(img, bx=19.4, by=31.4, brx=3.3, bry=2.8, nx=19.1, ny=28.2, nrx=2.1, nry=2.0, leaf_dir=1)

    return img


def make_burlap_rootball() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    yel = PAL["yellow"]
    straw = PAL["straw"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # 1. Ground contact shadow (y=28..30)
    for y in range(27, 31):
        for x in range(4, 25):
            d = ((x - 13.8) / 8.8) ** 2 + ((y - 29.0) / 1.7) ** 2
            if d <= 0.55:
                put_px(img, x, y, asphalt[0])
            elif d <= 1.0:
                put_px(img, x, y, asphalt[2])

    # 2. Round ochre burlap root ball (x=4..23, y=13..29)
    ball_cx, ball_cy = 13.5, 22.2
    ball_rx, ball_ry = 9.3, 7.0
    burlap_mask: set[tuple[int, int]] = set()
    for y in range(13, 30):
        for x in range(3, 25):
            db = ((x - ball_cx) / ball_rx) ** 2 + ((y - ball_cy) / ball_ry) ** 2
            # Gathered burlap neck pleats/collar at y=13..16
            dn = ((x - 13.5) / 5.6) ** 2 + ((y - 15.2) / 2.3) ** 2
            ear1 = ((x - 9.5) / 1.8) ** 2 + ((y - 14.3) / 1.5) ** 2
            ear2 = ((x - 17.5) / 1.8) ** 2 + ((y - 14.5) / 1.5) ** 2
            if db <= 1.0 or dn <= 1.0 or ear1 <= 1.0 or ear2 <= 1.0:
                burlap_mask.add((x, y))

    for x, y in burlap_mask:
        if is_border_4(burlap_mask, x, y):
            put_px(img, x, y, yel[0])
            continue

        # 3/4 sphere lighting (top plane y=15..20 clearly lit, bottom/right shaded)
        nx_n = (x - ball_cx) / ball_rx
        ny_n = (y - (ball_cy - 1.5)) / (ball_ry + 1.5)
        light = -0.52 * nx_n - 0.72 * ny_n
        weave = ((x * 3 + y * 5) % 7 == 0) or ((x + y) % 4 == 0 and light > -0.25)

        if y <= 15:
            # Pleated burlap collar folds
            if x in (10, 13, 16):
                col = yel[1]
            elif x < 14:
                col = straw[4] if (x + y) % 2 == 0 else yel[4]
            else:
                col = yel[3]
        elif light > 0.36:
            col = straw[5] if ((x + y) % 5 == 0) else (straw[4] if weave else yel[4])
        elif light > 0.06:
            col = straw[3] if weave else yel[3]
        elif light > -0.26:
            col = straw[2] if weave else yel[2]
        else:
            col = yel[1]
        put_px(img, x, y, col)

    # Dark 3/4 soil pocket inside gathered burlap neck around sapling base
    for y in range(14, 17):
        for x in range(10, 17):
            ds = ((x - 13.3) / 3.0) ** 2 + ((y - 15.1) / 1.1) ** 2
            if ds <= 1.0:
                put_px(img, x, y, soil[2] if (x <= 12 and y == 15) else (soil[0] if y == 14 else soil[1]))

    # 3. Crossed brown bindings on the front + neck cinch cord
    # Neck cinch cord curving in 3/4 ellipse across front (y=16..17)
    for x in range(8, 20):
        cy_neck = 16 if x in (8, 9, 18, 19) else 17
        if (x, cy_neck) in burlap_mask:
            put_px(img, x, cy_neck - 1, wood[4] if x < 14 else wood[3])
            put_px(img, x, cy_neck, wood[1] if x > 14 else wood[2])
            if (x, cy_neck + 1) in burlap_mask and not is_border_4(burlap_mask, x, cy_neck + 1):
                put_px(img, x, cy_neck + 1, yel[1])

    # Crossed X brown bindings curved across the front face of the root ball
    rope_pixels: dict[tuple[int, int], int] = {}
    for y in range(18, 29):
        for x in range(5, 23):
            if (x, y) not in burlap_mask:
                continue
            # Slight downward bow for 3D spherical wrap
            bow = 0.7 * (1.0 - ((x - 13.5) / 7.5) ** 2)
            y_adj = y - bow
            d1, _ = dist_point_to_segment(x, y_adj, 6.8, 18.8, 20.2, 26.8)
            d2, _ = dist_point_to_segment(x, y_adj, 20.2, 18.8, 6.8, 26.8)
            d_min = min(d1, d2)
            if d_min <= 0.92:
                # 1 = upper/lit edge of cord, 2 = lower/shaded edge of cord
                d_up = min(
                    dist_point_to_segment(x, y_adj + 0.45, 6.8, 18.8, 20.2, 26.8)[0],
                    dist_point_to_segment(x, y_adj + 0.45, 20.2, 18.8, 6.8, 26.8)[0],
                )
                rope_pixels[(x, y)] = 1 if d_up < d_min else 2

    # Burlap pinch indentation 1px below crossed cords
    for (rx, ry) in rope_pixels:
        if (rx, ry + 1) in burlap_mask and (rx, ry + 1) not in rope_pixels:
            if not is_border_4(burlap_mask, rx, ry + 1):
                put_px(img, rx, ry + 1, yel[1] if rx < 15 else yel[0])

    for (rx, ry), strand in rope_pixels.items():
        if is_border_4(burlap_mask, rx, ry):
            put_px(img, rx, ry, wood[0])
        elif abs(rx - 13.5) <= 1.2 and abs(ry - 23.2) <= 1.2:
            # Central X crossing knot highlight
            put_px(img, rx, ry, wood[5] if (rx + ry) % 2 == 0 else wood[3])
        elif strand == 1:
            put_px(img, rx, ry, wood[4] if rx < 16 else wood[3])
        else:
            put_px(img, rx, ry, wood[2] if rx < 14 else wood[1])

    # 4. Forked bare sapling leaning right from root ball, with two blunt pruned tips above
    # Trunk: (13.2, 15.3) -> fork at (16.8, 9.0)
    # Fork A (upper branch): (16.6, 9.0) -> (14.5, 2.2)
    # Fork B (right-leaning branch): (17.0, 9.2) -> (26.2, 5.2)
    sapling_mask: set[tuple[int, int]] = set()
    branch_id: dict[tuple[int, int], int] = {}

    segs = [
        (0, 13.2, 15.4, 16.8, 9.0, 1.95, 1.65),
        (1, 16.6, 9.0, 14.5, 2.2, 1.55, 1.45),
        (2, 17.0, 9.2, 26.2, 5.2, 1.55, 1.45),
    ]

    for y in range(1, 17):
        for x in range(9, 30):
            for sid, x0, y0, x1, y1, r0, r1 in segs:
                d, t = dist_point_to_segment(x, y, x0, y0, x1, y1)
                # Blunt flat pruning cut at t <= 1.0 (do not extend round cap past t > 1.0)
                if sid in (1, 2) and t > 1.02:
                    continue
                if sid == 0 and y > 15 and abs(x - 13.2) > 2.0:
                    continue
                t_c = max(0.0, min(1.0, t))
                rad = r0 * (1.0 - t_c) + r1 * t_c
                if d <= rad:
                    sapling_mask.add((x, y))
                    branch_id[(x, y)] = sid
                    break

    for x, y in sapling_mask:
        is_edge = False
        for nx_p, ny_p in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_p, ny_p) not in sapling_mask:
                if y >= 15 and ny_p >= 15:
                    continue
                is_edge = True
                break
        if is_edge:
            put_px(img, x, y, wood[0])
            continue

        sid = branch_id[(x, y)]
        if sid == 0:
            _, x0, y0, x1, y1, _, _ = segs[0]
        elif sid == 1:
            _, x0, y0, x1, y1, _, _ = segs[1]
        else:
            _, x0, y0, x1, y1, _, _ = segs[2]

        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln
        # Normal pointing toward top-left light
        n1x, n1y = -uy, ux
        n2x, n2y = uy, -ux
        if (n1x * -0.6 + n1y * -0.8) >= (n2x * -0.6 + n2y * -0.8):
            nx_v, ny_v = n1x, n1y
        else:
            nx_v, ny_v = n2x, n2y

        _, t = dist_point_to_segment(x, y, x0, y0, x1, y1)
        t_c = max(0.0, min(1.0, t))
        cx_s = x0 + t_c * dx
        cy_s = y0 + t_c * dy
        off = (x - cx_s) * nx_v + (y - cy_s) * ny_v

        if off > 0.35:
            col = cedar[4] if (x + y) % 3 == 0 else wood[5]
        elif off > -0.25:
            col = wood[4]
        else:
            col = wood[2]
        put_px(img, x, y, col)

    # Small dormant node bump on main leaning stem
    put_px(img, 13, 12, wood[0])
    put_px(img, 14, 12, wood[5])

    # Crisp 3/4 oval blunt pruned tips (pale cut heartwood ringed by dark bark)
    # Tip 1: upper fork end centered around (14, 2)
    for bx, by, bcol in (
        (13, 1, wood[0]), (14, 1, wood[0]), (15, 1, wood[0]),
        (12, 2, wood[0]), (16, 2, wood[0]),
        (13, 3, wood[1]), (14, 3, wood[2]), (15, 3, wood[1]),
    ):
        put_px(img, bx, by, bcol)
    put_px(img, 13, 2, cedar[6])
    put_px(img, 14, 2, cream[5])
    put_px(img, 15, 2, cream[4])

    # Tip 2: right-leaning fork end centered around (26, 5)
    for bx, by, bcol in (
        (25, 3, wood[0]), (26, 3, wood[0]),
        (25, 4, wood[1]), (27, 4, wood[0]),
        (25, 5, wood[2]), (28, 5, wood[0]),
        (25, 6, wood[1]), (27, 6, wood[0]),
        (26, 7, wood[0]),
    ):
        put_px(img, bx, by, bcol)
    put_px(img, 26, 4, cream[5])
    put_px(img, 26, 5, cream[4])
    put_px(img, 27, 5, cedar[6])
    put_px(img, 26, 6, cedar[5])

    return img


def make_purple_carrot_fan() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    fol = PAL["foliage"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pink = PAL["pink"]
    rooftile = PAL["rooftile"]

    # 1. Gathered green carrot tops at back/top (y=0..5, x=9..21)
    fronds = [
        (15.0, 4.5, 10.0, 1.2, 1.35),
        (15.0, 4.5, 12.6, 0.5, 1.45),
        (15.0, 4.5, 15.0, 0.4, 1.55),
        (15.0, 4.5, 17.4, 0.5, 1.45),
        (15.0, 4.5, 20.0, 1.2, 1.35),
    ]
    greens_mask: set[tuple[int, int]] = set()
    for y in range(0, 6):
        for x in range(8, 23):
            for x0, y0, x1, y1, rad in fronds:
                d, _ = dist_point_to_segment(x, y, x0, y0, x1, y1)
                if d <= rad:
                    greens_mask.add((x, y))
                    break

    # Feathery cutouts along top edge so carrot foliage looks airy
    for cut in ((11, 0), (14, 0), (16, 0), (19, 0)):
        greens_mask.discard(cut)

    for x, y in greens_mask:
        if is_border_4(greens_mask, x, y):
            put_px(img, x, y, fol[0])
        else:
            if y <= 1 and x <= 16:
                col = fol[6] if (x + y) % 2 == 0 else fol[5]
            elif y <= 2 and x <= 18:
                col = fol[5] if x % 2 == 1 else fol[4]
            elif x <= 15:
                col = fol[4] if x % 2 == 0 else fol[3]
            else:
                col = fol[3] if y <= 2 else fol[2]
            put_px(img, x, y, col)

    # 2. Precompute the 5 fanned thick purple carrots (tips spread toward viewer)
    # Ordered back-to-front: outer pair (#1, #5), mid pair (#2, #4), center (#3)
    carrots = [
        # (x0, y0, x1, y1, r0, r1, tip_px)
        (11.4, 6.0, 1.3, 10.6, 2.35, 0.45, (1, 11)),
        (18.6, 6.0, 28.7, 10.6, 2.35, 0.45, (29, 11)),
        (13.1, 6.3, 6.3, 13.7, 2.40, 0.45, (6, 14)),
        (16.9, 6.3, 23.7, 13.7, 2.40, 0.45, (24, 14)),
        (15.0, 6.4, 15.0, 13.8, 2.45, 0.45, (15, 14)),
    ]

    carrot_masks: list[set[tuple[int, int]]] = []
    all_carrot_px: set[tuple[int, int]] = set()
    for x0, y0, x1, y1, r0, r1, tip_px in carrots:
        cmask: set[tuple[int, int]] = set()
        for y in range(5, 15):
            for x in range(1, 31):
                d, t = dist_point_to_segment(x, y, x0, y0, x1, y1)
                if t < -0.15 or t > 1.04:
                    continue
                t_c = max(0.0, min(1.0, t))
                # Slightly fuller upper body before tapering cleanly to pointed tip
                rad = r0 * ((1.0 - t_c) ** 0.85) + r1 * (t_c ** 0.85)
                if d <= rad:
                    cmask.add((x, y))
        cmask.add(tip_px)
        carrot_masks.append(cmask)
        all_carrot_px |= cmask

    # 3. Opaque contact shadow directly under the carrot fan (y+1, clamped <= 15)
    for cx, cy in all_carrot_px:
        sy = cy + 1
        if sy < h and (cx, sy) not in all_carrot_px:
            put_px(img, cx, sy, asphalt[1])
            if cx + 1 < w and (cx + 1, sy) not in all_carrot_px and img.getpixel((cx + 1, sy))[3] == 0:
                put_px(img, cx + 1, sy, asphalt[2])

    # 4. Draw each purple carrot with 3/4 dorsal top plane lighting & transverse root creases
    # Ramp: ink[0] (#1a1226) outline, ink[1] (#2b203f) / rooftile[1] (#562945) underside shadow,
    # pink[1] (#6a3050) rich purple body, pink[2] (#984c6a) lit top plane, pink[3] (#c47088) ridge ticks
    for idx, (x0, y0, x1, y1, r0, r1, tip_px) in enumerate(carrots):
        cmask = carrot_masks[idx]
        dx, dy = x1 - x0, y1 - y0
        ln = math.hypot(dx, dy)
        ux, uy = dx / ln, dy / ln

        # Choose dorsal normal facing 3/4 top-left-upward (-0.35, -0.94)
        n1x, n1y = -uy, ux
        n2x, n2y = uy, -ux
        if (n1x * -0.35 + n1y * -0.94) >= (n2x * -0.35 + n2y * -0.94):
            nx_v, ny_v = n1x, n1y
        else:
            nx_v, ny_v = n2x, n2y

        for x, y in cmask:
            if (x, y) == tip_px:
                put_px(img, x, y, pink[0])
                continue
            if is_border_4(cmask, x, y):
                # Lit dorsal outline slightly warmer dark plum, underside deep eggplant
                _, t_b = dist_point_to_segment(x, y, x0, y0, x1, y1)
                t_bc = max(0.0, min(1.0, t_b))
                cx_s = x0 + t_bc * dx
                cy_s = y0 + t_bc * dy
                off_b = (x - cx_s) * nx_v + (y - cy_s) * ny_v
                put_px(img, x, y, pink[0] if off_b > 0.4 else ink[0])
                continue

            _, t = dist_point_to_segment(x, y, x0, y0, x1, y1)
            t_c = max(0.0, min(1.0, t))
            cx_s = x0 + t_c * dx
            cy_s = y0 + t_c * dy
            rad = max(0.8, r0 * ((1.0 - t_c) ** 0.85) + r1 * (t_c ** 0.85))
            off = ((x - cx_s) * nx_v + (y - cy_s) * ny_v) / rad

            # Characteristic carrot transverse root-crease highlight ticks
            ring_tick = int(round(t_c * 7.0)) in (2, 4)

            if off > 0.22:
                col = pink[3] if ring_tick else pink[2]
            elif off > -0.18:
                col = pink[2] if (ring_tick and t_c < 0.55) else pink[1]
            elif off > -0.52:
                col = rooftile[1]
            else:
                col = ink[1]
            put_px(img, x, y, col)

        # Tiny green stem stub linking each carrot shoulder up toward the tie
        sx = int(round(x0))
        put_px(img, sx, 5, fol[3] if sx <= 15 else fol[2])

    # 5. One golden straw tie gathering all green tops together (y=4..5, x=10..20)
    # Dark straw border edges for crisp readability
    for tx in range(12, 19):
        put_px(img, tx, 3, fol[1] if tx in (12, 18) else straw[0])
    for tx in range(12, 19):
        if tx in (12, 18):
            put_px(img, tx, 4, straw[0])
            put_px(img, tx, 5, straw[0])
        elif tx == 15:
            # Central knot
            put_px(img, tx, 4, straw[5])
            put_px(img, tx, 5, straw[3])
        elif tx < 15:
            put_px(img, tx, 4, straw[4])
            put_px(img, tx, 5, straw[2])
        else:
            put_px(img, tx, 4, straw[3])
            put_px(img, tx, 5, straw[1])

    # Small loose straw tie tails sticking out left & right
    put_px(img, 11, 4, straw[4])
    put_px(img, 10, 4, straw[0])
    put_px(img, 19, 5, straw[3])
    put_px(img, 20, 5, straw[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ribbon-pear-topiary", (32, 48), make_ribbon_pear_topiary()),
        ("fa-burlap-rootball", (32, 32), make_burlap_rootball()),
        ("fa-purple-carrot-fan", (32, 16), make_purple_carrot_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()