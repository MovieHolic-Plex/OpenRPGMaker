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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, c)


def ellipse_set(w: int, h: int, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                pts.add((x, y))
    return pts


def is_border(pt: tuple[int, int], mask: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def catmull_rom(p0: float, p1: float, p2: float, p3: float, t: float) -> float:
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def sample_spline(ctrl: list[tuple[float, float, float]], steps_per_seg: int = 40) -> list[tuple[float, float, float]]:
    pts = [ctrl[0]] + ctrl + [ctrl[-1]]
    out: list[tuple[float, float, float]] = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            sx = catmull_rom(p0[0], p1[0], p2[0], p3[0], t)
            sy = catmull_rom(p0[1], p1[1], p2[1], p3[1], t)
            sr = catmull_rom(p0[2], p1[2], p2[2], p3[2], t)
            out.append((sx, sy, sr))
    out.append(ctrl[-1])
    return out


def draw_contact_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: list[tuple[int, int, int, int]],
) -> None:
    outer = ellipse_set(img.width, img.height, cx, cy, rx, ry)
    inner = ellipse_set(img.width, img.height, cx - 0.3, cy - 0.2, rx * 0.72, ry * 0.68)
    for x, y in outer:
        put_px(img, x, y, ramp[1])
    for x, y in inner:
        put_px(img, x, y, ramp[0])


def draw_crescent_bell() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 16.0, 44.0, 11.2, 2.4, pavement)

    # 2. Black foot (3/4 top-down stepped pedestal + upper socket)
    top_plinth = ellipse_set(w, h, 15.5, 37.2, 10.5, 3.2)
    full_plinth = set(top_plinth)
    for x, y in list(top_plinth):
        for dy in range(1, 5):
            full_plinth.add((x, y + dy))

    # Carve temple bracket notch at very bottom center of foot skirt
    for nx in range(13, 19):
        full_plinth.discard((nx, 44))
        full_plinth.discard((nx, 45))

    for x, y in full_plinth:
        if is_border((x, y), full_plinth):
            put_px(img, x, y, kuro[0])
        elif (x, y) in top_plinth:
            # 3/4 top plane of black foot
            if (x, y + 1) not in top_plinth:
                # Front bevel highlight edge separating top plane from front vertical skirt
                c = kuro[5] if x <= 14 else (kuro[4] if x <= 20 else kuro[3])
            else:
                light = (15.5 - x) * 0.55 + (37.2 - y) * 0.8
                if light > 2.2:
                    c = kuro[4]
                elif light > -1.8:
                    c = kuro[3]
                else:
                    c = kuro[2]
            put_px(img, x, y, c)
        else:
            # Front vertical skirt of black foot
            if x <= 9:
                c = kuro[3]
            elif x <= 16:
                c = kuro[2]
            elif x <= 21:
                c = kuro[1]
            else:
                c = kuro[0] if x >= 25 else kuro[1]
            put_px(img, x, y, c)

    # Upper mounting block/collar back & top half on pedestal
    collar_top = ellipse_set(w, h, 15.5, 33.4, 5.2, 1.9)
    collar_full = set(collar_top)
    for x, y in list(collar_top):
        for dy in range(1, 4):
            collar_full.add((x, y + dy))
    for x, y in collar_full:
        if is_border((x, y), collar_full):
            put_px(img, x, y, kuro[0])
        elif (x, y) in collar_top:
            put_px(img, x, y, kuro[4] if x <= 15 else kuro[3])
        else:
            put_px(img, x, y, kuro[2] if x <= 15 else kuro[1])

    # Cast shadow of collar/crescent onto plinth top plane toward bottom-right
    for sx in range(19, 25):
        for sy in range(36, 39):
            if (sx, sy) in top_plinth and not is_border((sx, sy), full_plinth):
                put_px(img, sx, sy, kuro[1])

    # 3. Thick bronze crescent (tips-up, taller left overhanging tip, 3/4 top-plane extrusion)
    crescent_ctrl = [
        (13.8, 5.8, 1.05),   # Taller tip overhanging inner curve
        (7.8, 7.2, 1.65),
        (4.3, 13.8, 2.30),
        (4.3, 21.5, 2.55),
        (8.6, 28.8, 2.95),
        (15.5, 32.0, 3.10),  # Thick bottom belly seated on black foot
        (22.4, 28.8, 2.85),
        (26.8, 22.0, 2.40),
        (27.2, 15.8, 1.85),
        (25.5, 11.2, 1.05),  # Shorter right upward tip
    ]
    samples = sample_spline(crescent_ctrl, steps_per_seg=45)

    front_mask: set[tuple[int, int]] = set()
    nearest_info: dict[tuple[int, int], tuple[float, float, float, float]] = {}

    for y in range(h):
        for x in range(w):
            best_ratio = 999.0
            best_s = (0.0, 0.0, 1.0)
            for sx, sy, sr in samples:
                dist = math.hypot(x - sx, y - sy)
                ratio = dist / max(sr, 0.5)
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_s = (sx, sy, sr)
            if best_ratio <= 1.0:
                front_mask.add((x, y))
                nearest_info[(x, y)] = (best_s[0], best_s[1], best_s[2], best_ratio)

    # 3/4 top-down depth: extrude back/top plane upward by 3 pixels
    extruded_mask: set[tuple[int, int]] = set()
    for x, y in front_mask:
        for dz in range(1, 4):
            if y - dz >= 1:
                extruded_mask.add((x, y - dz))

    total_crescent = front_mask | extruded_mask
    top_plane_only = extruded_mask - front_mask

    for x, y in total_crescent:
        if is_border((x, y), total_crescent):
            put_px(img, x, y, cha[0])
        elif (x, y) in top_plane_only:
            # Upward-facing 3/4 top thickness plane of bronze crescent
            if x <= 17:
                c = cha[6] if (x + y) % 5 != 0 else cha[7]
            elif x <= 23:
                c = cha[5]
            else:
                c = cha[4]
            put_px(img, x, y, c)
        else:
            # Front vertical face of bronze crescent
            sx, sy, sr, ratio = nearest_info[(x, y)]
            nx = (x - sx) / max(sr, 0.8)
            ny = (y - sy) / max(sr, 0.8)
            # Crisp front-top bevel edge separating 3/4 top plane from front face
            if (x, y - 1) in top_plane_only:
                c = cha[7] if x <= 19 else cha[6]
            else:
                # Top-left directional lighting + metallic ridge along centerline
                dot = -0.62 * nx - 0.78 * ny
                ridge = max(0.0, 1.0 - ratio * 1.9) * 0.38
                val = dot + ridge
                if val > 0.52:
                    c = cha[6]
                elif val > 0.22:
                    c = cha[5]
                elif val > -0.08:
                    c = cha[4]
                elif val > -0.38:
                    c = cha[3]
                else:
                    c = cha[2] if x <= 21 else cha[1]
            put_px(img, x, y, c)

    # Front black retaining clamp lip of upper socket gripping base of crescent
    clamp_pts = [
        (11, 35), (12, 35), (13, 36), (14, 36), (15, 36), (16, 36), (17, 36), (18, 36), (19, 35), (20, 35),
        (11, 36), (12, 36), (13, 37), (14, 37), (15, 37), (16, 37), (17, 37), (18, 37), (19, 36), (20, 36),
    ]
    for cx, cy in clamp_pts:
        if cy == 35 or (cy == 36 and 13 <= cx <= 18):
            put_px(img, cx, cy, kuro[5] if cx <= 15 else kuro[3])
        else:
            put_px(img, cx, cy, kuro[0])
    put_px(img, 10, 35, kuro[0])
    put_px(img, 21, 35, kuro[0])

    # 4. Suspension ring & single flared brass bell inside the curve (hanging from taller tip at x=14, y=6)
    # Suspension link at y=6..8
    put_px(img, 13, 6, yellow[0])
    put_px(img, 14, 6, yellow[4])
    put_px(img, 15, 6, yellow[0])
    put_px(img, 13, 7, yellow[0])
    put_px(img, 14, 7, yellow[5])
    put_px(img, 15, 7, yellow[2])
    put_px(img, 16, 7, yellow[0])
    put_px(img, 14, 8, yellow[3])
    put_px(img, 15, 8, yellow[0])

    # Bell silhouette scanlines: crown dome (3/4 top visible) -> waist -> sharply flared mouth
    bell_rows: dict[int, tuple[int, int]] = {
        9: (13, 16),
        10: (12, 17),
        11: (11, 18),
        12: (11, 18),
        13: (11, 18),
        14: (11, 18),
        15: (11, 18),
        16: (10, 19),
        17: (10, 19),
        18: (9, 20),
        19: (9, 20),
        20: (11, 18),  # 3/4 downward-curved flared front rim
    }
    bell_mask: set[tuple[int, int]] = set()
    for by, (bx1, bx2) in bell_rows.items():
        for bx in range(bx1, bx2 + 1):
            bell_mask.add((bx, by))

    for bx, by in bell_mask:
        if is_border((bx, by), bell_mask):
            put_px(img, bx, by, yellow[0])
        else:
            bx1, bx2 = bell_rows[by]
            rel_x = (bx - bx1) / max(1.0, float(bx2 - bx1))
            if by <= 11:
                # 3/4 top-down crown dome plane
                c = yellow[5] if rel_x < 0.48 else (yellow[4] if rel_x < 0.75 else yellow[3])
            elif by == 14:
                # Decorative horizontal waist ring
                c = yellow[5] if rel_x < 0.38 else (yellow[4] if rel_x < 0.68 else yellow[2])
            elif by >= 18 and (bx, by + 1) in bell_mask and is_border((bx, by + 1), bell_mask):
                # Bright flared brass lip highlight
                c = yellow[5] if rel_x < 0.50 else (yellow[4] if rel_x < 0.78 else yellow[2])
            else:
                # Cylindrical + flared specular brass volume
                if rel_x < 0.22:
                    c = yellow[4]
                elif rel_x < 0.42:
                    c = yellow[5]
                elif rel_x < 0.64:
                    c = yellow[3]
                elif rel_x < 0.82:
                    c = yellow[2]
                else:
                    c = yellow[1]
            put_px(img, bx, by, c)

    # Brass clapper peeking below the 3/4 flared bell rim
    put_px(img, 13, 21, yellow[0])
    put_px(img, 14, 21, yellow[4])
    put_px(img, 15, 21, yellow[2])
    put_px(img, 16, 21, yellow[0])
    put_px(img, 14, 22, yellow[0])
    put_px(img, 15, 22, yellow[0])

    return img


def draw_frustum_tier(
    img: Image.Image,
    top_cy: float,
    top_rx: float,
    top_ry: float,
    bot_cy: float,
    bot_rx: float,
    bot_ry: float,
    foliage: list[tuple[int, int, int, int]],
    pointed_top: bool = False,
) -> None:
    w, h = img.width, img.height
    cx = 15.5
    tier_mask: set[tuple[int, int]] = set()

    # Build smooth frustum/cone union of interpolated horizontal 3/4 ellipses
    steps = 36
    for s in range(steps + 1):
        t = s / float(steps)
        cy = top_cy + (bot_cy - top_cy) * t
        rx = top_rx + (bot_rx - top_rx) * t
        ry = top_ry + (bot_ry - top_ry) * t
        for y in range(h):
            for x in range(w):
                dx = (x - cx) / max(rx, 0.45)
                dy = (y - cy) / max(ry, 0.45)
                if dx * dx + dy * dy <= 1.0:
                    tier_mask.add((x, y))

    top_plane = set()
    if not pointed_top:
        top_plane = ellipse_set(w, h, cx, top_cy, top_rx, top_ry)

    for x, y in tier_mask:
        if is_border((x, y), tier_mask):
            put_px(img, x, y, foliage[0])
            continue

        if not pointed_top and (x, y) in top_plane:
            # 3/4 clipped flat top plane of cedar tier
            if (x, y + 1) not in top_plane:
                # Crisp clipped front-top rim highlight
                c = foliage[6] if x <= 14 else (foliage[5] if x <= 19 else foliage[4])
            else:
                # Cast shadow behind/right of trunk emerging at center (15.5, top_cy)
                if 15 <= x <= 20 and y >= int(top_cy) - 1:
                    c = foliage[2] if x >= 17 else foliage[3]
                elif x <= 14:
                    c = foliage[5] if (x + y) % 4 != 0 else foliage[6]
                else:
                    c = foliage[4]
            put_px(img, x, y, c)
        else:
            # Sharply clipped conical side skirt with subtle cedar leaf-cluster texture
            # Compute normalized horizontal position across this scanline
            row_xs = [px for (px, py) in tier_mask if py == y]
            xmin, xmax = min(row_xs), max(row_xs)
            rel_x = (x - xmin) / max(1.0, float(xmax - xmin))
            rel_y = (y - top_cy) / max(1.0, float(bot_cy + bot_ry - top_cy))

            # Subtle organic cedar cluster wave inside the clipped silhouette
            tuft = ((x * 7 + y * 13) % 5 - 2) * 0.045
            shade_pos = rel_x * 0.80 + rel_y * 0.24 + tuft

            # Underside tuck right above bottom outline
            if (x, y + 1) in tier_mask and is_border((x, y + 1), tier_mask):
                c = foliage[2] if rel_x < 0.38 else foliage[1]
            elif pointed_top and y <= top_cy + 2.5 and rel_x < 0.55:
                c = foliage[6] if rel_x < 0.35 else foliage[5]
            elif shade_pos < 0.26:
                c = foliage[6] if (rel_y < 0.45 and (x + y) % 3 == 0) else foliage[5]
            elif shade_pos < 0.48:
                c = foliage[4]
            elif shade_pos < 0.68:
                c = foliage[3]
            elif shade_pos < 0.84:
                c = foliage[2]
            else:
                c = foliage[1]
            put_px(img, x, y, c)


def draw_trunk_segment(
    img: Image.Image,
    x1: int,
    x2: int,
    y_top: int,
    y_bot: int,
    cedar: list[tuple[int, int, int, int]],
) -> None:
    for y in range(y_top, y_bot + 1):
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                c = cedar[0]
            elif y <= y_top + 1:
                # Cast shadow directly under the foliage tier above
                c = cedar[1] if x < (x1 + x2) / 2.0 else cedar[0]
            else:
                rel = (x - x1) / float(x2 - x1)
                if rel < 0.38:
                    c = cedar[4] if (y % 3 != 0) else cedar[3]
                elif rel < 0.62:
                    c = cedar[3]
                else:
                    c = cedar[1] if y % 2 == 0 else cedar[2]
            put_px(img, x, y, c)
    # Rounded root/insertion shadow at bottom of visible trunk segment on top plane below
    for x in range(x1 + 1, x2):
        put_px(img, x, y_bot + 1, cedar[0] if x >= (x1 + x2) // 2 else cedar[1])


def draw_spiral_cone_tree() -> Image.Image:
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    white = PAL["white"]
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    foliage = PAL["foliage"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 16.0, 44.6, 10.0, 2.0, pavement)

    # 2. Squat white planter (3/4 top-down wide elliptical rim + soil + squat tapered body)
    pot_body: set[tuple[int, int]] = set()
    steps = 20
    for s in range(steps + 1):
        t = s / float(steps)
        cy = 37.0 + (42.4 - 37.0) * t
        rx = 10.4 + (9.2 - 10.4) * t
        ry = 2.6 + (2.3 - 2.6) * t
        pot_body |= ellipse_set(w, h, 15.5, cy, rx, ry)

    rim_top = ellipse_set(w, h, 15.5, 36.0, 11.5, 3.1)
    rim_lip = ellipse_set(w, h, 15.5, 37.0, 11.5, 3.1)
    rim_full = rim_top | rim_lip
    full_pot = pot_body | rim_full

    for x, y in full_pot:
        if is_border((x, y), full_pot):
            put_px(img, x, y, white[0])
        elif (x, y) in rim_top:
            # 3/4 flat top rim plane of squat white planter
            if (x, y + 1) not in rim_top:
                c = white[6] if x <= 16 else (white[5] if x <= 22 else white[3])
            else:
                c = white[6] if x <= 13 else (white[5] if x <= 20 else white[4])
            put_px(img, x, y, c)
        elif (x, y) in rim_lip:
            # Thick front lip of rim
            c = white[5] if x <= 12 else (white[4] if x <= 18 else (white[3] if x <= 23 else white[2]))
            put_px(img, x, y, c)
        else:
            # Squat front body below rim overhang
            if (x, y - 1) in rim_full:
                # Overhang shadow tuck under rim
                c = white[2] if x <= 17 else white[1]
            elif (x, y + 1) in full_pot and is_border((x, y + 1), full_pot):
                # Stepped foot ring highlight/shade
                c = white[4] if x <= 14 else (white[3] if x <= 20 else white[1])
            else:
                if x <= 8:
                    c = white[5]
                elif x <= 11:
                    c = white[6]
                elif x <= 16:
                    c = white[5]
                elif x <= 20:
                    c = white[3]
                elif x <= 23:
                    c = white[2]
                else:
                    c = white[1]
            put_px(img, x, y, c)

    # Dark soil visible inside 3/4 planter opening
    soil_mask = ellipse_set(w, h, 15.5, 36.1, 8.6, 1.9)
    for x, y in soil_mask:
        if is_border((x, y), soil_mask):
            put_px(img, x, y, soil[0] if y <= 36 else white[2])
        else:
            if x >= 16:
                c = soil[0] if (x + y) % 2 == 0 else soil[1]
            elif (x + y) % 3 == 0:
                c = soil[3]
            else:
                c = soil[2] if x <= 13 else soil[1]
            put_px(img, x, y, c)

    # 3. Base bare trunk rising from soil into bottom green tier
    draw_trunk_segment(img, 13, 18, 30, 35, cedar)

    # 4. Bottom sharply clipped cedar tier (Tier 1: y=22..31, width 26)
    draw_frustum_tier(
        img,
        top_cy=24.0,
        top_rx=7.5,
        top_ry=1.8,
        bot_cy=28.7,
        bot_rx=12.5,
        bot_ry=2.3,
        foliage=foliage,
        pointed_top=False,
    )

    # 5. Bare trunk band #1 clearly visible between bottom and middle green tiers (y=19..24)
    draw_trunk_segment(img, 13, 17, 19, 23, cedar)

    # 6. Middle sharply clipped cedar tier (Tier 2: y=11..19, width 20)
    draw_frustum_tier(
        img,
        top_cy=12.8,
        top_rx=5.5,
        top_ry=1.5,
        bot_cy=17.1,
        bot_rx=9.5,
        bot_ry=2.0,
        foliage=foliage,
        pointed_top=False,
    )

    # 7. Bare trunk band #2 clearly visible between middle and top green tiers (y=8..13)
    draw_trunk_segment(img, 14, 17, 8, 12, cedar)

    # 8. Top sharply clipped pointed cone cedar tier (Tier 3: y=1..8, width 14)
    draw_frustum_tier(
        img,
        top_cy=1.4,
        top_rx=0.7,
        top_ry=0.6,
        bot_cy=6.6,
        bot_rx=6.5,
        bot_ry=1.7,
        foliage=foliage,
        pointed_top=True,
    )

    return img


def draw_ladle_pitcher() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    blue = PAL["blue"]
    white = PAL["white"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow
    draw_contact_shadow(img, 16.8, 28.8, 7.6, 1.8, pavement)

    # 2. High white loop handle on right (arching high above rim to y=1, looping out to x=30)
    handle_ctrl = [
        (20.5, 6.8, 1.35),
        (22.0, 3.1, 1.45),
        (25.0, 2.1, 1.45),
        (28.0, 4.0, 1.45),
        (28.8, 8.0, 1.45),
        (28.0, 12.2, 1.45),
        (25.6, 15.4, 1.40),
        (22.8, 16.8, 1.35),
    ]
    h_samples = sample_spline(handle_ctrl, steps_per_seg=35)
    handle_mask: set[tuple[int, int]] = set()
    for y in range(h):
        for x in range(w):
            for sx, sy, sr in h_samples:
                if math.hypot(x - sx, y - sy) <= sr:
                    handle_mask.add((x, y))
                    break

    for x, y in handle_mask:
        if is_border((x, y), handle_mask):
            put_px(img, x, y, white[0])
        else:
            if y <= 4:
                # 3/4 top-facing arch plane of high white loop handle
                c = white[6] if x <= 26 else white[5]
            elif y <= 10:
                c = white[5] if (x - 1, y) in handle_mask and not is_border((x - 1, y), handle_mask) else white[4]
            elif y <= 14:
                c = white[3]
            else:
                c = white[2]
            put_px(img, x, y, c)

    # 3. Floor-standing blue ewer body + band of cream glaze around bulbous foot
    body_rows: dict[int, tuple[int, int]] = {
        9: (12, 21),
        10: (12, 21),
        11: (12, 21),
        12: (11, 22),
        13: (10, 23),
        14: (9, 24),
        15: (8, 25),
        16: (8, 25),
        17: (8, 25),
        18: (8, 25),
        19: (8, 25),
        20: (8, 25),
        21: (8, 25),
        22: (8, 25),
        23: (9, 24),
        24: (9, 24),
        25: (10, 23),
        26: (11, 22),
        27: (11, 22),
        28: (12, 21),
        29: (14, 19),
    }

    mouth_outer = ellipse_set(w, h, 16.5, 7.5, 5.6, 2.6)
    mouth_inner = ellipse_set(w, h, 16.5, 7.4, 3.8, 1.4)

    # Long upturned pouring lip extending left from mouth/neck (x=1..12, upturned to y=3)
    # (y_top_back_rim, y_bot_underside) for each x from 1 to 12
    spout_cols: dict[int, tuple[int, int]] = {
        1: (3, 5),
        2: (3, 7),
        3: (3, 8),
        4: (4, 9),
        5: (4, 9),
        6: (5, 10),
        7: (5, 10),
        8: (6, 11),
        9: (6, 11),
        10: (6, 11),
        11: (6, 11),
        12: (6, 11),
    }
    spout_mask: set[tuple[int, int]] = set()
    for sx, (sy1, sy2) in spout_cols.items():
        for sy in range(sy1, sy2 + 1):
            spout_mask.add((sx, sy))

    body_mask: set[tuple[int, int]] = set(mouth_outer) | set(spout_mask)
    for by, (bx1, bx2) in body_rows.items():
        for bx in range(bx1, bx2 + 1):
            body_mask.add((bx, by))

    # Helper to check if (x, y) lies inside the 3/4 curved band of cream glaze around the bulbous foot
    def in_cream_band(px: int, py: int) -> bool:
        norm = max(0.0, 1.0 - ((px - 16.5) / 9.2) ** 2)
        dy = round(2.0 * math.sqrt(norm))
        return (20 + dy) <= py <= (24 + dy)

    # Draw main blue ewer + cream glaze band
    for x, y in body_mask:
        cream_here = in_cream_band(x, y) and y >= 20
        border = is_border((x, y), body_mask)

        if cream_here:
            if border:
                put_px(img, x, y, cream[0])
            else:
                bx1, bx2 = body_rows.get(y, (8, 25))
                rel_x = (x - bx1) / max(1.0, float(bx2 - bx1))
                # Top/bottom glaze seam subtle shading
                is_seam = not in_cream_band(x, y - 1)
                if rel_x < 0.16:
                    c = cream[3] if is_seam else cream[4]
                elif rel_x < 0.36:
                    c = cream[5] if is_seam else cream[6]
                elif rel_x < 0.56:
                    c = cream[4] if is_seam else cream[5]
                elif rel_x < 0.74:
                    c = cream[3]
                elif rel_x < 0.88:
                    c = cream[2]
                else:
                    c = cream[1]
                put_px(img, x, y, c)
            continue

        if border:
            put_px(img, x, y, blue[0])
            continue

        # 3/4 Mouth interior & open upturned spout channel
        if (x, y) in mouth_inner:
            # Hollow dark interior (lit slightly on far right inner wall)
            c = blue[0] if x <= 16 else (blue[1] if x <= 18 else blue[2])
            put_px(img, x, y, c)
            continue

        if (x, y) in spout_mask and x <= 12:
            sy1, sy2 = spout_cols[x]
            if y == sy1 + 1 and x >= 2:
                # Open dark pouring trough visible from 3/4 top-down connecting to mouth interior
                c = blue[0] if x <= 8 else blue[1]
            elif y == sy1 + 2 and (y < sy2):
                # Bright front-top lip edge of upturned pouring trough
                c = blue[5] if x <= 8 else blue[4]
            elif y == sy2 - 1:
                # Curved lower underside of upturned pouring lip
                c = blue[2] if x <= 6 else blue[1]
            else:
                c = blue[4] if x <= 7 else blue[3]
            put_px(img, x, y, c)
            continue

        if (x, y) in mouth_outer:
            # 3/4 top rim plane of ewer mouth
            c = blue[5] if (x <= 16 and y >= 7) else (blue[4] if x <= 19 else blue[3])
            put_px(img, x, y, c)
            continue

        # Neck, 3/4 upward-facing bulbous shoulder dome, and grounded blue foot ring
        bx1, bx2 = body_rows.get(y, (8, 25))
        rel_x = (x - bx1) / max(1.0, float(bx2 - bx1))

        if y <= 12:
            # Waisted collar neck under overhanging mouth rim
            if rel_x < 0.28:
                c = blue[3]
            elif rel_x < 0.55:
                c = blue[4] if y == 12 else blue[3]
            elif rel_x < 0.80:
                c = blue[2]
            else:
                c = blue[1]
        elif y >= 25:
            # Grounded blue ceramic foot ring below cream glaze band
            if rel_x < 0.25:
                c = blue[3]
            elif rel_x < 0.52:
                c = blue[4] if y <= 27 else blue[3]
            elif rel_x < 0.78:
                c = blue[2]
            else:
                c = blue[1]
        else:
            # Broad 3/4 top-lit bulbous shoulder & upper belly (spherical lighting from top-left)
            dist_hi = math.hypot((x - 12.6) / 3.4, (y - 15.6) / 2.6)
            if dist_hi <= 1.0:
                c = blue[5]
            elif dist_hi <= 2.05 and y <= 19:
                c = blue[4]
            elif rel_x < 0.58 and y <= 18:
                c = blue[3]
            elif rel_x < 0.76:
                c = blue[2]
            else:
                c = blue[1]
        put_px(img, x, y, c)

    # Connect continuous open trough seam at x=12..13, y=7 between mouth interior and upturned spout
    put_px(img, 12, 7, blue[0])
    put_px(img, 13, 7, blue[0])
    put_px(img, 12, 8, blue[5])

    # Crisp handle attachment overlaps on upper rim (x=21..22, y=6..7) and right shoulder (x=23..24, y=16..17)
    put_px(img, 21, 5, white[0])
    put_px(img, 21, 6, white[5])
    put_px(img, 22, 6, white[5])
    put_px(img, 21, 7, white[0])

    put_px(img, 23, 15, white[0])
    put_px(img, 23, 16, white[3])
    put_px(img, 24, 16, white[3])
    put_px(img, 23, 17, white[0])
    put_px(img, 24, 17, white[0])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, _ = expected_size
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({idx % w}, {idx // w})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({idx % w}, {idx // w})")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-crescent-bell", (32, 48), draw_crescent_bell()),
        ("fa-temple-spiral-cone-tree", (32, 48), draw_spiral_cone_tree()),
        ("fa-temple-ladle-pitcher", (32, 32), draw_ladle_pitcher()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()