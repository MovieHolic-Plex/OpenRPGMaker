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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(px, x: int, y: int, col: tuple[int, int, int, int], w: int = 32, h: int = 32) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def sample_polyline(ctrl: list[tuple[float, float, float]], steps_per_seg: int = 24) -> list[tuple[float, float, float]]:
    """Sample smooth Catmull-Rom spline through (x, y, radius) control points."""
    n = len(ctrl)
    if n < 2:
        return list(ctrl)
    pts = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(steps_per_seg):
            t = s / float(steps_per_seg)
            t2 = t * t
            t3 = t2 * t
            vals = []
            for k in range(3):
                v = 0.5 * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * t
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * t2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * t3
                )
                vals.append(v)
            out.append((vals[0], vals[1], vals[2]))
    out.append(ctrl[-1])
    return out


def render_forged_bar(
    px,
    samples: list[tuple[float, float, float]],
    ramp: list[tuple[int, int, int, int]],
    side_bias: float = 0.0,
    w: int = 32,
    h: int = 32,
) -> set[tuple[int, int]]:
    """
    Rasterize a 3/4-shaded thick forged iron bar with a 1px dark ramp[0] outline,
    a clearly lit top plane (ramp[4..6]), and a shaded vertical front thickness (ramp[1..3]).
    """
    inside = {}
    for y in range(h):
        for x in range(w):
            best_margin = -999.0
            best_info = None
            for sx, sy, sr in samples:
                dx = x - sx
                dy = y - sy
                d = math.hypot(dx, dy)
                margin = sr - d
                if margin > best_margin:
                    best_margin = margin
                    best_info = (dx, dy, sr, d)
            if best_margin >= 0.0 and best_info is not None:
                inside[(x, y)] = best_info

    mask = set(inside.keys())
    for (x, y), (dx, dy, sr, _d) in inside.items():
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_outline = True
                break
        if is_outline:
            px[x, y] = ramp[0]
        else:
            # 3/4 top-down lighting: top plane (dy < 0) lit brightly, front/bottom face darker
            ny_norm = dy / max(sr, 0.8)
            nx_norm = dx / max(sr, 0.8)
            light = -0.78 * ny_norm - 0.42 * nx_norm + side_bias
            if light > 0.48:
                col = ramp[6]
            elif light > 0.20:
                col = ramp[5]
            elif light > -0.05:
                col = ramp[4]
            elif light > -0.32:
                col = ramp[3]
            elif light > -0.58:
                col = ramp[2]
            else:
                col = ramp[1]
            px[x, y] = col
    return mask


def dist_point_to_seg(px_x: float, px_y: float, x1: float, y1: float, x2: float, y2: float) -> float:
    vx = x2 - x1
    vy = y2 - y1
    wx = px_x - x1
    wy = px_y - y1
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(wx, wy)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x1 + t * vx
    proj_y = y1 + t * vy
    return math.hypot(px_x - proj_x, px_y - proj_y)


def draw_iron_lifting_tongs() -> Image.Image:
    """
    fa-iron-lifting-tongs (32x32):
    Big pair of black iron scissor lifting tongs hanging open from a broad top oval ring,
    two long curved arms crossing at a central steel rivet and ending in inward-hooked jaws,
    with 3/4 top-down bar thickness (visible top planes + front faces) and floor contact shadow.
    """
    rng = random.Random(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the floor beneath the hanging tongs
    for y in range(28, 31):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.2
            ny = (y - 29.2) / 1.45
            d = nx * nx + ny * ny
            if d <= 1.0:
                px[x, y] = asphalt[1]
    for x in range(8, 13):
        put_px(px, x, 29, asphalt[0])
    for x in range(19, 24):
        put_px(px, x, 29, asphalt[0])

    # 2. Upper pull-links connecting the hoist ring clevis to the two upper scissor eyes
    left_link = sample_polyline([(14.3, 7.6, 1.38), (11.2, 9.0, 1.38), (8.2, 10.3, 1.45)], 16)
    right_link = sample_polyline([(16.7, 7.6, 1.38), (19.8, 9.0, 1.38), (22.8, 10.3, 1.45)], 16)
    render_forged_bar(px, right_link, kuro, side_bias=-0.08)
    render_forged_bar(px, left_link, kuro, side_bias=0.05)

    # 3. Scissor Arm A (rear arm at pivot: upper-right eye -> pivot -> wide left bow -> left hooked jaw)
    arm_a_ctrl = [
        (22.8, 10.3, 1.58),
        (19.2, 12.4, 1.62),
        (15.5, 14.5, 1.75),
        (10.2, 17.2, 1.88),
        (5.8, 19.8, 1.98),
        (4.7, 22.6, 2.00),
        (6.2, 25.4, 1.98),
        (9.0, 26.6, 1.88),
        (11.3, 25.5, 1.48),
        (12.5, 24.2, 0.95),
    ]
    render_forged_bar(px, sample_polyline(arm_a_ctrl, 24), kuro, side_bias=-0.04)

    # 4. Scissor Arm B (front arm at pivot: upper-left eye -> pivot -> wide right bow -> right hooked jaw)
    arm_b_ctrl = [
        (8.2, 10.3, 1.58),
        (11.8, 12.4, 1.62),
        (15.5, 14.5, 1.78),
        (20.8, 17.2, 1.88),
        (25.2, 19.8, 1.98),
        (26.3, 22.6, 2.00),
        (24.8, 25.4, 1.98),
        (22.0, 26.6, 1.88),
        (19.7, 25.5, 1.48),
        (18.5, 24.2, 0.95),
    ]
    render_forged_bar(px, sample_polyline(arm_b_ctrl, 24), kuro, side_bias=0.04)

    # 5. Forged circular lap-joint boss & gleaming central steel pivot rivet at X-crossing
    boss_mask = set()
    for y in range(11, 19):
        for x in range(12, 20):
            d = math.hypot(x - 15.5, y - 14.5)
            if d <= 2.95:
                boss_mask.add((x, y))
    for x, y in boss_mask:
        is_edge = any((nx, ny) not in boss_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            px[x, y] = kuro[0]
        else:
            dy = y - 14.5
            dx = x - 15.5
            if dy < -0.5 and dx < 0.5:
                px[x, y] = kuro[5]
            elif dy < 0.3:
                px[x, y] = kuro[4]
            else:
                px[x, y] = kuro[2]

    # 12-pixel round central steel rivet head
    rivet_pixels = {
        (15, 13): steel[5], (16, 13): steel[4],
        (14, 14): steel[5], (15, 14): steel[6], (16, 14): steel[4], (17, 14): steel[2],
        (14, 15): steel[4], (15, 15): steel[4], (16, 15): steel[3], (17, 15): steel[1],
        (15, 16): steel[2], (16, 16): steel[1],
    }
    for (rx, ry), col in rivet_pixels.items():
        put_px(px, rx, ry, col)

    # Small steel hinge pins at the two upper pull-link eyes
    for hx, hy, hi_c in ((8, 10, steel[6]), (22, 10, steel[5])):
        put_px(px, hx, hy, hi_c)
        put_px(px, hx + 1, hy, steel[4])
        put_px(px, hx, hy + 1, steel[3])
        put_px(px, hx + 1, hy + 1, steel[1])

    # Crisp hardened steel biting highlights on the inward-pointing hooked jaw claw tips
    put_px(px, 12, 24, steel[5])
    put_px(px, 11, 24, steel[4])
    put_px(px, 12, 25, kuro[2])
    put_px(px, 13, 24, kuro[0])

    put_px(px, 19, 24, steel[5])
    put_px(px, 20, 24, steel[3])
    put_px(px, 19, 25, kuro[2])
    put_px(px, 18, 24, kuro[0])

    # Reinforce 3/4 top-plane shelf highlights along the inner-upper curve of both lower hooked jaws
    for x, y, c in (
        (8, 25, kuro[5]), (9, 25, kuro[5]), (10, 25, kuro[4]),
        (21, 25, kuro[4]), (22, 25, kuro[5]), (23, 25, kuro[4]),
    ):
        put_px(px, x, y, c)

    # 6. Broad forged oval lifting ring at the top (y=1..7, x=10..21) with 3/4 top plane & open center
    ring_mask = set()
    for y in range(1, 8):
        for x in range(10, 22):
            nx_out = (x - 15.5) / 5.7
            ny_out = (y - 4.15) / 3.25
            d_out = nx_out * nx_out + ny_out * ny_out

            nx_in = (x - 15.5) / 2.85
            ny_in = (y - 4.5) / 1.12
            d_in = nx_in * nx_in + ny_in * ny_in

            if d_out <= 1.0 and d_in >= 1.0:
                ring_mask.add((x, y))

    for x, y in ring_mask:
        is_edge = any((nx, ny) not in ring_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            # Keep the inner bottom shelf (y=6, x=13..18) lit as an upward-facing 3/4 top plane
            if y == 6 and 13 <= x <= 18 and (x, y - 1) not in ring_mask:
                px[x, y] = kuro[5] if x <= 15 else kuro[4]
            else:
                px[x, y] = kuro[0]
        else:
            if y == 2:
                if x <= 14:
                    px[x, y] = kuro[6]
                elif x <= 17:
                    px[x, y] = kuro[5]
                else:
                    px[x, y] = kuro[4]
            elif y == 3:
                px[x, y] = kuro[5] if x <= 12 else (kuro[3] if x >= 19 else kuro[2])
            elif y in (4, 5):
                px[x, y] = kuro[5] if x <= 12 else kuro[3]
            else:
                px[x, y] = kuro[3] if x <= 15 else kuro[2]

    # Forged vertical shackle collar clasping the bottom center of the oval hoist ring
    draw.rectangle([13, 6, 18, 8], fill=kuro[0])
    for ry in (6, 7):
        put_px(px, 14, ry, kuro[5])
        put_px(px, 15, ry, kuro[4])
        put_px(px, 16, ry, kuro[3])
        put_px(px, 17, ry, kuro[1])
    put_px(px, 15, 7, steel[5])
    put_px(px, 16, 7, steel[3])

    # Subtle deterministic forged hammer-scale texture glints on top-left curves
    glints = [(6, 19), (5, 20), (10, 12), (20, 16)]
    for gx, gy in glints:
        if rng.random() < 0.9 and px[gx, gy] in (kuro[4], kuro[5]):
            px[gx, gy] = kuro[6]

    return img


def draw_iron_spoked_stove() -> Image.Image:
    """
    fa-iron-spoked-stove (32x32):
    Round black cast-iron stove on three short legs in 3/4 top-down view:
    - Spacious flat round top plate cast like a 6-spoked wheel (rim, central hub, 6 radial spokes)
    - Cylindrical black iron body with one small hinged firebox door, plain cross-grate & orange embers
    - Vertical round black iron stovepipe rising at the back
    - Three distinct short cast-iron legs planted on a soft opaque floor contact shadow
    """
    rng = random.Random(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    kuro = PAL["kuro"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    cha = PAL["cha"]

    # 1. Opaque ground contact shadow ellipse beneath the three-legged stove
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.4
            ny = (y - 28.5) / 2.2
            d = nx * nx + ny * ny
            if d <= 0.62:
                px[x, y] = asphalt[0]
            elif d <= 1.0:
                px[x, y] = asphalt[1]

    # 2. Left and right short cast-iron stove legs (3/4 tripod side-front positions)
    left_leg = {
        (5, 24), (6, 24), (7, 24), (8, 24),
        (5, 25), (6, 25), (7, 25), (8, 25),
        (4, 26), (5, 26), (6, 26), (7, 26),
        (4, 27), (5, 27), (6, 27), (7, 27),
        (4, 28), (5, 28), (6, 28), (7, 28),
    }
    for x, y in left_leg:
        if y == 28 or x == 4 or (x == 5 and y <= 25) or x == 8 or (x == 7 and y >= 26):
            px[x, y] = kuro[0]
        elif x == 5:
            px[x, y] = kuro[5]
        else:
            px[x, y] = kuro[4] if y == 27 else kuro[3]

    right_leg = {(31 - x, y) for (x, y) in left_leg}
    for x, y in right_leg:
        if y == 28 or x == 27 or (x == 26 and y <= 25) or x == 23 or (x == 24 and y >= 26):
            px[x, y] = kuro[0]
        elif x == 25:
            px[x, y] = kuro[3]
        else:
            px[x, y] = kuro[1]

    # 3. Round cylindrical black iron stove body (x=4..27, curving down to y=26)
    drum_mask = set()
    y_bot_map = {}
    for x in range(4, 28):
        nx = (x - 15.5) / 11.8
        rad = math.sqrt(max(0.0, 1.0 - nx * nx))
        yb = int(round(23.2 + 3.0 * rad))
        y_bot_map[x] = yb
        for y in range(11, yb + 1):
            drum_mask.add((x, y))

    for x, y in drum_mask:
        yb = y_bot_map[x]
        if x in (4, 27) or y == yb:
            px[x, y] = kuro[0]
        elif y == yb - 1:
            # Protruding molded cast-iron bottom base ring
            if x <= 7:
                px[x, y] = kuro[3]
            elif x <= 12:
                px[x, y] = kuro[5]
            elif x <= 16:
                px[x, y] = kuro[4]
            elif x <= 20:
                px[x, y] = kuro[3]
            elif x <= 23:
                px[x, y] = kuro[2]
            else:
                px[x, y] = kuro[1]
        elif y == yb - 2:
            # Subtle recess groove above base molding
            px[x, y] = kuro[2] if 7 <= x <= 13 else kuro[1]
        else:
            # Cylindrical top-left lit black cast-iron shading
            if x == 5:
                col = kuro[2]
            elif x in (6, 7):
                col = kuro[4]
            elif x in (8, 9):
                col = kuro[5] if (x + y + rng.randint(0, 1)) % 3 != 0 else kuro[4]
            elif x in (10, 11):
                col = kuro[4]
            elif 12 <= x <= 16:
                col = kuro[3]
            elif 17 <= x <= 21:
                col = kuro[2]
            else:
                col = kuro[1]
            px[x, y] = col

    # 4. Front-center short cast-iron leg (x=14..17, y=25..30)
    for y in range(25, 31):
        for x in range(14, 18):
            if y == 30 or (x in (14, 17) and y >= 26):
                px[x, y] = kuro[0]
            elif y == 25:
                px[x, y] = kuro[5] if x == 15 else (kuro[4] if x == 14 else (kuro[3] if x == 16 else kuro[1]))
            elif y == 29:
                px[x, y] = kuro[5] if x == 15 else kuro[3]
            else:
                px[x, y] = kuro[4] if x == 15 else kuro[2]

    # 5. Small hinged cast-iron firebox door with plain grate & glowing orange embers
    # Door recess outline & frame (x=11..20, y=18..23)
    for x in range(11, 21):
        put_px(px, x, 18, kuro[4] if x <= 15 else (kuro[3] if x <= 19 else kuro[1]))
        # Warm ember bounce-light along the center of the bottom iron door sill
        if 13 <= x <= 18:
            put_px(px, x, 23, cha[2] if x in (13, 18) else cha[3])
        else:
            put_px(px, x, 23, kuro[3] if x < 13 else kuro[2])
    for y in range(18, 24):
        put_px(px, 11, y, kuro[4] if y <= 21 else kuro[3])
        put_px(px, 20, y, kuro[1])

    # Small left door hinges & right turn-latch handle
    put_px(px, 10, 19, kuro[5])
    put_px(px, 10, 22, kuro[5])
    put_px(px, 21, 20, steel[5])
    put_px(px, 21, 21, kuro[0])

    # Glowing orange/yellow ember bed behind a plain cross-grate (x=12..19, y=19..22)
    ember_grid = [
        [red[2], orange[2], kuro[0], orange[3], orange[2], kuro[0], orange[2], red[2]],
        [orange[0], cha[1], kuro[0], cha[1], orange[0], kuro[0], cha[1], orange[0]],
        [orange[3], orange[4], kuro[0], orange[4], orange[4], kuro[0], orange[4], orange[3]],
        [orange[4], orange[5], kuro[0], yellow[4], orange[5], kuro[0], orange[5], orange[3]],
    ]
    for dy, row in enumerate(ember_grid):
        for dx, col in enumerate(row):
            put_px(px, 12 + dx, 19 + dy, col)

    # 6. Overhanging flat top plate cast like a spoked wheel (cx=15.5, cy=11.4, rx=12.5, ry=4.2)
    cx, cy = 15.5, 11.4
    rx, ry = 12.5, 4.2

    # Cast shadow on upper stove cylinder right beneath the overhanging wheel rim
    for x in range(5, 27):
        for y in range(11, 19):
            if (x, y) in drum_mask:
                nx = (x - cx) / rx
                ny = (y - (cy + 2.0)) / ry
                if nx * nx + ny * ny <= 1.0:
                    px[x, y] = kuro[0] if y >= 16 else kuro[1]

    # Front vertical thickness lip of the cast-iron wheel plate (cy + 1.0)
    lip_mask = set()
    top_mask = set()
    for y in range(6, 19):
        for x in range(2, 30):
            nx = (x - cx) / rx
            ny_top = (y - cy) / ry
            ny_lip = (y - (cy + 1.0)) / ry
            if nx * nx + ny_top * ny_top <= 1.0:
                top_mask.add((x, y))
            elif nx * nx + ny_lip * ny_lip <= 1.0:
                lip_mask.add((x, y))

    plate_union = top_mask | lip_mask

    for x, y in lip_mask:
        if x <= 4 or x >= 27:
            px[x, y] = kuro[0]
        elif x <= 11:
            px[x, y] = kuro[3]
        elif x <= 19:
            px[x, y] = kuro[2]
        else:
            px[x, y] = kuro[1]

    # 6 radial spokes at 0, 60, 120, 180, 240, 300 degrees across the flat wheel plane
    spoke_angles = [math.radians(a) for a in (0, 60, 120, 180, 240, 300)]
    spoke_ends = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in spoke_angles]

    for x, y in top_mask:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        r_norm = math.hypot(nx, ny)

        is_outer_edge = any(
            (qx, qy) not in plate_union for qx, qy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outer_edge:
            px[x, y] = kuro[0]
            continue

        on_rim = r_norm >= 0.70
        on_hub = r_norm <= 0.27
        min_spoke_d = min(dist_point_to_seg(x, y, cx, cy, ex, ey) for ex, ey in spoke_ends)
        on_spoke = min_spoke_d <= 0.92

        if on_rim or on_hub or on_spoke:
            light = -0.60 * nx - 0.75 * ny
            if on_rim and 5 <= x <= 10 and y <= 10:
                col = kuro[6]
            elif on_hub and x in (14, 15) and y == 11:
                col = kuro[6]
            elif light > 0.28:
                col = kuro[5]
            elif light > -0.18:
                col = kuro[4]
            elif (x, y + 1) in lip_mask and x <= 18:
                # Front bevel catch-light along the wheel rim edge
                col = kuro[5] if x <= 12 else kuro[4]
            else:
                col = kuro[3]
            px[x, y] = col
        else:
            # Recessed dark cast-iron wheel cutouts between the 6 raised spokes
            # 1px inner shadow cast by top/left raised rim & spokes, dark iron web floor on bottom-right
            up_raised = (x, y - 1) in top_mask and px[x, y - 1] not in (kuro[0], kuro[1])
            left_raised = (x - 1, y) in top_mask and px[x - 1, y] not in (kuro[0], kuro[1])
            px[x, y] = kuro[0] if (up_raised or left_raised) else kuro[1]

    # Ensure central wheel hub cap has a crisp cast pin & rim
    put_px(px, 15, 11, kuro[6])
    put_px(px, 16, 11, kuro[5])
    put_px(px, 15, 12, kuro[4])
    put_px(px, 16, 12, kuro[4])

    # 7. Round black iron stovepipe rising at the back of the stove (x=13..18, y=1..8)
    # Flared base flue collar seated on the back rim (y=7..8)
    for x in range(12, 20):
        if x in (12, 19):
            put_px(px, x, 7, kuro[0])
        elif x in (13, 14):
            put_px(px, x, 7, kuro[5])
        elif x in (15, 16):
            put_px(px, x, 7, kuro[4])
        else:
            put_px(px, x, 7, kuro[2])
    put_px(px, 13, 8, kuro[0])
    put_px(px, 14, 8, kuro[4])
    put_px(px, 15, 8, kuro[3])
    put_px(px, 16, 8, kuro[2])
    put_px(px, 17, 8, kuro[1])
    put_px(px, 18, 8, kuro[0])

    # Vertical stovepipe cylinder shaft (y=3..6, x=13..18)
    for y in range(3, 7):
        put_px(px, 13, y, kuro[0])
        if y == 5:
            # Pipe crimp seam band
            put_px(px, 14, y, kuro[6])
            put_px(px, 15, y, kuro[5])
            put_px(px, 16, y, kuro[4])
            put_px(px, 17, y, kuro[2])
        else:
            put_px(px, 14, y, kuro[5])
            put_px(px, 15, y, kuro[4])
            put_px(px, 16, y, kuro[3])
            put_px(px, 17, y, kuro[1])
        put_px(px, 18, y, kuro[0])

    # 3/4 elliptical open stovepipe mouth at top (y=1..3)
    for x in range(14, 18):
        put_px(px, x, 1, kuro[0])
    put_px(px, 13, 2, kuro[0])
    put_px(px, 14, 2, kuro[4])
    put_px(px, 15, 2, kuro[0])
    put_px(px, 16, 2, kuro[0])
    put_px(px, 17, 2, kuro[2])
    put_px(px, 18, 2, kuro[0])

    put_px(px, 14, 3, kuro[5])
    put_px(px, 15, 3, kuro[6])
    put_px(px, 16, 3, kuro[4])
    put_px(px, 17, 3, kuro[2])

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-iron-lifting-tongs": (draw_iron_lifting_tongs(), (32, 32)),
        "fa-iron-spoked-stove": (draw_iron_spoked_stove(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()