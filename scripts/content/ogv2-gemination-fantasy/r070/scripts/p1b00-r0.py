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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE_HEX.values() for c in ramp}


def put(px, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, x, y, color)


def draw_contact_shadow(px, cx: float, cy: float, rx: float, ry: float) -> None:
    for y in range(32):
        for x in range(32):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                put(px, x, y, PAL["ink"][0])
            elif d <= 1.0:
                put(px, x, y, PAL["pavement"][0])


def catmull_rom_chain(points: list[tuple[float, float]], samples_per_seg: int = 40) -> list[tuple[float, float]]:
    if len(points) < 2:
        return list(points)
    pts = [points[0]] + list(points) + [points[-1]]
    out: list[tuple[float, float]] = []
    for i in range(1, len(pts) - 2):
        p0, p1, p2, p3 = pts[i - 1], pts[i], pts[i + 1], pts[i + 2]
        for s in range(samples_per_seg):
            t = s / float(samples_per_seg)
            t2 = t * t
            t3 = t2 * t
            x = 0.5 * (
                (2.0 * p1[0])
                + (-p0[0] + p2[0]) * t
                + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
                + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
            )
            y = 0.5 * (
                (2.0 * p1[1])
                + (-p0[1] + p2[1]) * t
                + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
                + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
            )
            out.append((x, y))
    out.append(points[-1])
    return out


def draw_tricorn_potion_pot() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    _ = draw
    px = img.load()

    # 1. Soft opaque contact shadow under pot and feet
    draw_contact_shadow(px, 15.5, 28.6, 10.2, 1.9)

    # 2. Stubby forged iron feet (left and right)
    for fy in range(25, 29):
        for fx in range(6, 10):
            if fy == 28 and fx in (6, 9):
                continue
            is_edge = fx in (6, 9) or fy == 28 or (fy == 27 and fx in (6, 9))
            put(px, fx, fy, PAL["steel"][0] if is_edge else (PAL["steel"][3] if fx == 7 else PAL["steel"][2]))
        for fx in range(22, 26):
            if fy == 28 and fx in (22, 25):
                continue
            is_edge = fx in (22, 25) or fy == 28 or (fy == 27 and fx in (22, 25))
            put(px, fx, fy, PAL["steel"][0] if is_edge else (PAL["steel"][2] if fx == 23 else PAL["steel"][1]))

    # 3. Side iron lug handles
    for hy in range(14, 19):
        for hx in range(2, 5):
            if hy in (14, 18) and hx == 2:
                continue
            edge = hx == 2 or hy in (14, 18)
            shade = PAL["steel"][4] if hy == 15 else PAL["steel"][3]
            put(px, hx, hy, PAL["steel"][0] if edge else shade)
        for hx in range(27, 30):
            if hy in (14, 18) and hx == 29:
                continue
            edge = hx == 29 or hy in (14, 18)
            shade = PAL["steel"][2] if hy == 15 else PAL["steel"][1]
            put(px, hx, hy, PAL["steel"][0] if edge else shade)

    # 4. Round cauldron outer iron body
    body_spans = {
        11: (6, 25),
        12: (5, 26),
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (8, 23),
        27: (11, 20),
    }
    body_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        is_outline = any((x + dx, y + dy) not in body_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if y + dy >= 11)
        if is_outline:
            put(px, x, y, PAL["steel"][0])
        else:
            if x <= 7:
                put(px, x, y, PAL["steel"][4] if y <= 18 else PAL["steel"][3])
            elif x <= 12:
                put(px, x, y, PAL["steel"][3] if y <= 21 else PAL["steel"][2])
            elif x <= 21:
                put(px, x, y, PAL["steel"][2])
            else:
                put(px, x, y, PAL["steel"][1])

    # 5. Prominent round copper front belly
    copper_mask: set[tuple[int, int]] = set()
    cx_c, cy_c, rx_c, ry_c = 15.5, 20.1, 8.8, 6.2
    for y in range(13, 27):
        for x in range(6, 26):
            if (x, y) in body_mask:
                if ((x - cx_c) / rx_c) ** 2 + ((y - cy_c) / ry_c) ** 2 <= 1.0:
                    copper_mask.add((x, y))

    for (x, y) in copper_mask:
        is_seam = any((x + dx, y + dy) not in copper_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_seam:
            put(px, x, y, PAL["orange"][0])
        else:
            dist = math.hypot((x - 11.5) * 0.9, (y - 17.8) * 1.15)
            if dist < 2.1:
                col = PAL["orange"][5]
            elif dist < 4.4:
                col = PAL["orange"][4]
            elif dist < 7.3:
                col = PAL["orange"][3]
            elif dist < 10.2:
                col = PAL["orange"][2]
            else:
                col = PAL["orange"][1]
            # Subtle warm copper bounce highlight near lower-left curve
            if 10 <= x <= 14 and y == 24:
                col = PAL["orange"][3]
            put(px, x, y, col)

    # Small copper rivets around the copper front panel
    for rx_p, ry_p in ((9, 17), (9, 22), (22, 17), (22, 22), (12, 24), (19, 24)):
        if (rx_p, ry_p) in copper_mask:
            put(px, rx_p, ry_p, PAL["orange"][4] if rx_p < 16 else PAL["orange"][2])
            if (rx_p, ry_p + 1) in copper_mask:
                put(px, rx_p, ry_p + 1, PAL["orange"][1])

    # 6. Tricorn triangular iron rim with three pinched pouring lips (top-left, top-right, and front-center)
    rim_spans = {
        3: (8, 23),
        4: (2, 29),
        5: (2, 29),
        6: (3, 28),
        7: (5, 26),
        8: (6, 25),
        9: (6, 25),
        10: (7, 24),
        11: (9, 22),
        12: (11, 20),
        13: (12, 19),
        14: (13, 18),
        15: (14, 17),
    }

    liq_spans = {
        6: (6, 25),
        7: (8, 23),
        8: (9, 22),
        9: (9, 22),
        10: (10, 21),
        11: (12, 19),
        12: (14, 17),
        13: (15, 16),
        14: (15, 16),
        15: (15, 16),
    }

    # Cast shadow from overhanging tricorn rim and front pouring lip onto copper front
    for y, (x0, x1) in rim_spans.items():
        if y >= 8:
            for sy in (y + 2, y + 3):
                for sx in range(x0, x1 + 1):
                    if (sx, sy) in copper_mask:
                        put(px, sx, sy, PAL["orange"][0] if sy == y + 2 else PAL["orange"][1])
    for sx in range(13, 19):
        if (sx, 18) in copper_mask:
            put(px, sx, 18, PAL["orange"][1])

    # Front-facing 3D thickness skirt of the triangular iron rim + projecting front lip
    for y in range(5, 16):
        x0, x1 = rim_spans[y]
        for x in range(x0, x1 + 1):
            put(px, x, y + 2, PAL["steel"][0])
    for y in range(5, 16):
        x0, x1 = rim_spans[y]
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                put(px, x, y + 1, PAL["steel"][0])
            elif x < 15:
                put(px, x, y + 1, PAL["steel"][3] if x >= 13 else PAL["steel"][2])
            else:
                put(px, x, y + 1, PAL["steel"][1])
    # Extra pointed tip of front projecting lip overhanging the copper belly
    hline(px, 15, 16, 17, PAL["steel"][0])

    # Top plane of the tricorn iron rim
    rim_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in rim_spans.items():
        for x in range(x0, x1 + 1):
            rim_mask.add((x, y))

    for (x, y) in rim_mask:
        is_outer = any((x + dx, y + dy) not in rim_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer and not (y == 15 and x in (15, 16)):
            put(px, x, y, PAL["steel"][0])
        else:
            if x + y <= 17:
                put(px, x, y, PAL["steel"][5])
            elif x <= 14 and y <= 12:
                put(px, x, y, PAL["steel"][4])
            elif x <= 21:
                put(px, x, y, PAL["steel"][3])
            else:
                put(px, x, y, PAL["steel"][2])

    # Inner dark iron wall along back edge (y=5) and pinched top-left/top-right lip channels
    hline(px, 6, 25, 5, PAL["steel"][1])
    hline(px, 4, 5, 5, PAL["foliage"][3])
    hline(px, 26, 27, 5, PAL["foliage"][2])
    put(px, 5, 6, PAL["foliage"][4])
    put(px, 26, 6, PAL["foliage"][3])

    # 7. Bubbling lime-green potion inside the tricorn rim
    for y, (lx0, lx1) in liq_spans.items():
        for x in range(lx0, lx1 + 1):
            if y == 6 or x == lx0:
                col = PAL["foliage"][3] if y == 6 and x < 16 else PAL["foliage"][4]
            elif x == lx1 and y < 13:
                col = PAL["foliage"][4]
            else:
                col = PAL["foliage"][5]
            # Bright lime swirl toward center and into the projecting front pouring lip
            if (11 <= x <= 19 and 8 <= y <= 11) or (15 <= x <= 16 and 12 <= y <= 15):
                col = PAL["foliage"][6]
            put(px, x, y, col)

    # Inner bevel shading along the iron rim surrounding the potion
    for y, (lx0, lx1) in liq_spans.items():
        if y < 14:
            put(px, lx0 - 1, y, PAL["steel"][2])
            put(px, lx1 + 1, y, PAL["steel"][1])

    # Crisp potion bubbles and swirl highlights
    put(px, 12, 8, PAL["foliage"][6])
    put(px, 13, 8, PAL["yellow"][5])
    put(px, 14, 8, PAL["foliage"][6])
    put(px, 12, 9, PAL["foliage"][6])
    put(px, 13, 9, PAL["foliage"][4])
    put(px, 14, 9, PAL["foliage"][6])

    put(px, 19, 8, PAL["yellow"][5])
    put(px, 20, 8, PAL["foliage"][6])
    put(px, 16, 11, PAL["yellow"][5])
    put(px, 9, 7, PAL["foliage"][5])

    return img


def draw_sage_leaf(
    px,
    x0: float,
    y0: float,
    x1: float,
    y1: float,
    half_w: float,
    bright_bias: int = 0,
) -> None:
    dx = x1 - x0
    dy = y1 - y0
    length = math.hypot(dx, dy)
    if length < 0.1:
        return
    ux, uy = dx / length, dy / length
    vx, vy = -uy, ux

    leaf_mask: dict[tuple[int, int], tuple[float, float, float]] = {}
    for y in range(0, 16):
        for x in range(4, 28):
            rx = x - x0
            ry = y - y0
            u = rx * ux + ry * uy
            v = rx * vx + ry * vy
            t = u / length
            if -0.05 <= t <= 1.05:
                tc = min(1.0, max(0.0, t))
                profile = half_w * (math.sin(math.pi * tc) ** 0.72)
                if abs(v) <= profile:
                    leaf_mask[(x, y)] = (tc, v, profile)

    for (x, y), (tc, v, profile) in leaf_mask.items():
        is_border = any(
            (x + ndx, y + ndy) not in leaf_mask for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            # Darkest midori outline on outer silhouette, slightly softer at tucked stem base
            put(px, x, y, PAL["midori"][1] if tc < 0.18 else PAL["midori"][0])
        else:
            # Central sage midrib vein
            if abs(v) <= 0.52 and 0.18 <= tc <= 0.85:
                idx = min(7, 6 + bright_bias)
                put(px, x, y, PAL["midori"][idx])
            else:
                # Top-left directional lighting across the broad leaf blade
                light_dot = (x - 14.0) * (-0.06) + (y - 6.0) * (-0.12) + (-v * 0.18 if vy > 0 else v * 0.18)
                base_idx = 5 + bright_bias
                if tc < 0.25:
                    base_idx -= 2
                if light_dot > 0.22:
                    idx = base_idx + 1
                elif light_dot < -0.18:
                    idx = base_idx - 1
                else:
                    idx = base_idx
                idx = max(2, min(7, idx))
                put(px, x, y, PAL["midori"][idx])


def draw_pocketed_herb_hamper() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Opaque contact shadow beneath hamper and side pockets
    draw_contact_shadow(px, 15.5, 28.8, 10.6, 1.8)

    # 2. Deep honey-brown wicker hamper body
    hamper_spans = {
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (8, 23),
        21: (8, 23),
        22: (8, 23),
        23: (8, 23),
        24: (8, 23),
        25: (8, 23),
        26: (9, 22),
        27: (10, 21),
        28: (12, 19),
    }
    hamper_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in hamper_spans.items():
        for x in range(x0, x1 + 1):
            hamper_mask.add((x, y))

    for (x, y) in hamper_mask:
        is_outline = any(
            (x + dx, y + dy) not in hamper_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            if y + dy >= 11
        )
        if is_outline:
            put(px, x, y, PAL["floorwood"][0])
        else:
            # Cylindrical top-left lighting across woven wicker reeds
            if x <= 11:
                hi, lo = PAL["floorwood"][5], PAL["floorwood"][4]
                rib = PAL["floorwood"][3]
            elif x <= 15:
                hi, lo = PAL["floorwood"][4], PAL["floorwood"][3]
                rib = PAL["floorwood"][2]
            elif x <= 19:
                hi, lo = PAL["floorwood"][3], PAL["floorwood"][2]
                rib = PAL["floorwood"][1]
            else:
                hi, lo = PAL["floorwood"][2], PAL["floorwood"][1]
                rib = PAL["floorwood"][0]

            # Braided horizontal bands at waist (y=15) and lower rim (y=26)
            if y in (15, 26):
                put(px, x, y, hi if (x % 2 == 0) else rib)
            else:
                # Alternating woven wicker brick pattern
                phase = (x + (y % 2) * 2) % 4
                if phase == 0:
                    col = rib
                elif phase in (1, 2):
                    col = hi if (y % 2 == 0) else lo
                else:
                    col = lo
                if y == 13:
                    # Cast shadow directly under the braided upper rim
                    col = PAL["floorwood"][1] if x >= 15 else PAL["floorwood"][2]
                put(px, x, y, col)

    # Extra sunlit honey-gold glints on upper-left wicker weaves
    for wy in (14, 16, 18, 20):
        put(px, 10, wy, PAL["cedar"][6])

    # 3. Two bulging green canvas pockets jutting from the lower sides
    pocket_rows = {
        16: (5, 8),
        17: (3, 8),
        18: (3, 8),
        19: (2, 8),
        20: (2, 8),
        21: (2, 8),
        22: (2, 8),
        23: (2, 8),
        24: (2, 8),
        25: (3, 8),
        26: (4, 8),
        27: (5, 8),
    }

    # Left bulging pocket (x = 2..8)
    left_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in pocket_rows.items():
        for x in range(x0, x1 + 1):
            left_mask.add((x, y))

    for (x, y) in left_mask:
        is_edge = any((x + dx, y + dy) not in left_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, x, y, PAL["green"][0])
        else:
            if y == 17:
                # 3/4 top surface of folded canvas pocket flap
                put(px, x, y, PAL["green"][4] if x <= 5 else PAL["green"][3])
            elif y == 18:
                # Flap bottom lip
                put(px, x, y, PAL["green"][3] if x <= 5 else PAL["green"][2])
            elif y == 19:
                # Crease shadow underneath pocket flap
                put(px, x, y, PAL["green"][1])
            else:
                # Plump bulging canvas pouch lit from top-left
                d = math.hypot(x - 4.0, y - 21.2)
                if d < 1.8:
                    put(px, x, y, PAL["green"][4])
                elif d < 3.4:
                    put(px, x, y, PAL["green"][3])
                elif x >= 7 or y >= 25:
                    put(px, x, y, PAL["green"][1])
                else:
                    put(px, x, y, PAL["green"][2])
    # Brass button clasp on left pocket flap
    put(px, 5, 18, PAL["yellow"][4])

    # Right bulging pocket (x = 23..29)
    right_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in pocket_rows.items():
        rx0, rx1 = 31 - x1, 31 - x0
        for x in range(rx0, rx1 + 1):
            right_mask.add((x, y))

    for (x, y) in right_mask:
        is_edge = any((x + dx, y + dy) not in right_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(px, x, y, PAL["green"][0])
        else:
            if y == 17:
                put(px, x, y, PAL["green"][4] if x <= 25 else PAL["green"][3])
            elif y == 18:
                put(px, x, y, PAL["green"][2])
            elif y == 19:
                put(px, x, y, PAL["green"][1])
            else:
                d = math.hypot(x - 25.0, y - 21.0)
                if d < 1.5:
                    put(px, x, y, PAL["green"][4])
                elif d < 3.0 and x <= 26:
                    put(px, x, y, PAL["green"][3])
                elif x >= 27 or y >= 24:
                    put(px, x, y, PAL["green"][1])
                else:
                    put(px, x, y, PAL["green"][2])
    # Brass button clasp on right pocket flap
    put(px, 26, 18, PAL["yellow"][3])

    # Subtle shadow cast by right pocket and hamper seam
    for sy in range(18, 26):
        put(px, 22, sy, PAL["floorwood"][1])

    # 4. Open honey-brown wicker rim at top (3/4 oval) - back half & cavity first
    rim_outer: set[tuple[int, int]] = set()
    rim_cavity: set[tuple[int, int]] = set()
    for y in range(6, 14):
        for x in range(6, 26):
            if ((x - 15.5) / 8.8) ** 2 + ((y - 9.6) / 3.4) ** 2 <= 1.0:
                rim_outer.add((x, y))
            if ((x - 15.5) / 6.7) ** 2 + ((y - 9.3) / 2.0) ** 2 <= 1.0:
                rim_cavity.add((x, y))

    for (x, y) in rim_outer:
        is_border = any((x + dx, y + dy) not in rim_outer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if (x, y) in rim_cavity:
            put(px, x, y, PAL["floorwood"][0] if y <= 8 else PAL["midori"][0])
        elif is_border:
            put(px, x, y, PAL["floorwood"][0])
        else:
            twist = (x + y) % 3
            if x <= 14:
                put(px, x, y, PAL["cedar"][6] if twist == 0 else PAL["floorwood"][5])
            elif x <= 19:
                put(px, x, y, PAL["floorwood"][4] if twist == 0 else PAL["floorwood"][3])
            else:
                put(px, x, y, PAL["floorwood"][2] if twist == 0 else PAL["floorwood"][1])

    # 5. Broad sage leaves clustered inside the open top
    # Back tier of broad leaves fanning upward
    draw_sage_leaf(px, 12.0, 8.8, 7.2, 3.0, 2.7, bright_bias=0)
    draw_sage_leaf(px, 19.0, 8.8, 23.8, 3.2, 2.7, bright_bias=-1)
    draw_sage_leaf(px, 15.5, 8.6, 15.5, 1.8, 3.1, bright_bias=1)

    # Middle tier of broad overlapping sage leaves
    draw_sage_leaf(px, 13.5, 9.5, 7.2, 6.8, 2.6, bright_bias=1)
    draw_sage_leaf(px, 17.8, 9.5, 24.0, 6.8, 2.6, bright_bias=0)

    # Re-assert front braided wicker rim lip (y >= 11) so leaves sit INSIDE the open hamper
    for (x, y) in rim_outer:
        if y >= 11 and (x, y) not in rim_cavity:
            is_border = any((x + dx, y + dy) not in rim_outer for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if is_border:
                put(px, x, y, PAL["floorwood"][0])
            else:
                twist = (x + y) % 3
                if x <= 13:
                    put(px, x, y, PAL["cedar"][6] if twist == 0 else PAL["floorwood"][5])
                elif x <= 18:
                    put(px, x, y, PAL["floorwood"][5] if twist == 0 else PAL["floorwood"][4])
                else:
                    put(px, x, y, PAL["floorwood"][3] if twist == 0 else PAL["floorwood"][2])

    # Front plump broad sage leaf resting slightly over the inner-front rim edge
    draw_sage_leaf(px, 16.5, 8.6, 11.2, 11.2, 2.6, bright_bias=1)
    draw_sage_leaf(px, 15.5, 8.4, 20.2, 10.6, 2.4, bright_bias=0)

    return img


def draw_bent_neck_elixir_flask() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Opaque contact shadow beneath the flat-bottomed flask
    draw_contact_shadow(px, 14.0, 29.3, 9.2, 1.6)

    # 2. Flat-bottomed green glass flask body (centered at x=14)
    flask_spans = {
        15: (11, 17),
        16: (10, 18),
        17: (8, 20),
        18: (6, 22),
        19: (5, 23),
        20: (4, 24),
        21: (4, 24),
        22: (4, 24),
        23: (4, 24),
        24: (4, 24),
        25: (4, 24),
        26: (4, 24),
        27: (5, 23),
        28: (6, 22),
        29: (8, 20),
    }
    flask_mask: set[tuple[int, int]] = set()
    for y, (x0, x1) in flask_spans.items():
        for x in range(x0, x1 + 1):
            flask_mask.add((x, y))

    for (x, y) in flask_mask:
        is_outline = any((x + dx, y + dy) not in flask_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outline:
            put(px, x, y, PAL["green"][0])
        else:
            # 3/4 top-facing glass shoulder dome & thick outer green glass walls
            if y <= 16:
                # Neck-to-shoulder glass collar ring
                put(px, x, y, PAL["green"][4] if x <= 13 else (PAL["green"][3] if x <= 15 else PAL["green"][2]))
            elif y >= 27:
                # Thick flat green glass base plate
                if x <= 11:
                    put(px, x, y, PAL["green"][4])
                elif x <= 17:
                    put(px, x, y, PAL["green"][3])
                else:
                    put(px, x, y, PAL["green"][1])
            else:
                if x <= 8:
                    put(px, x, y, PAL["green"][4])
                elif x <= 14:
                    put(px, x, y, PAL["green"][3])
                elif x <= 19:
                    put(px, x, y, PAL["green"][2])
                else:
                    put(px, x, y, PAL["green"][1])

    # 3. Glowing amber liquid across the belly with a 3/4 top elliptical meniscus
    for y in range(19, 27):
        x0, x1 = flask_spans[y]
        lx0, lx1 = x0 + 2, x1 - 2
        if y == 19:
            lx0, lx1 = 8, 20
        for x in range(lx0, lx1 + 1):
            # 3/4 top elliptical surface plane (meniscus) at y = 19..21
            in_meniscus = ((x - 14.0) / 7.6) ** 2 + ((y - 20.4) / 1.55) ** 2 <= 1.0
            if in_meniscus:
                if y == 21 and 8 <= x <= 17:
                    col = PAL["yellow"][5] if x <= 12 else PAL["orange"][5]
                elif x <= 14:
                    col = PAL["yellow"][4]
                else:
                    col = PAL["orange"][4]
            else:
                # Deep amber volume shaded top-left to bottom-right
                if x <= 9 and y <= 24:
                    col = PAL["orange"][4]
                elif x <= 14 and y <= 25:
                    col = PAL["orange"][3]
                elif x <= 18 and y <= 25:
                    col = PAL["orange"][2]
                else:
                    col = PAL["orange"][1]
                # Warm internal amber caustic glow near bottom-left
                if 9 <= x <= 13 and y == 26:
                    col = PAL["orange"][3]
            put(px, x, y, col)

    # Crisp glass dome specular highlights & foreground glass streak over the amber belly
    put(px, 8, 18, PAL["coolwhite"][5])
    put(px, 9, 18, PAL["green"][5])
    put(px, 7, 19, PAL["coolwhite"][5])
    put(px, 8, 19, PAL["green"][5])
    for gy in range(21, 26):
        put(px, 6, gy, PAL["yellow"][5] if gy <= 23 else PAL["orange"][5])
    for gy in range(20, 26):
        put(px, 22, gy, PAL["green"][3] if gy <= 23 else PAL["green"][2])

    # Collar rim accent where neck meets flask shoulder
    hline(px, 11, 17, 16, PAL["green"][1])
    hline(px, 12, 14, 16, PAL["green"][4])

    # 4. Thick green glass neck looping into a single open knot
    # Pass 1: Rising back stem from flask center -> arches over top to upper-left
    pts_back = [
        (14.0, 15.5),
        (16.8, 13.5),
        (18.3, 10.0),
        (17.8, 6.2),
        (14.5, 3.6),
        (10.2, 4.1),
    ]
    # Pass 2: Continues from top arch -> loops down-left -> sweeps IN FRONT across rising stem to right mouth
    pts_front = [
        (13.5, 3.6),
        (9.3, 4.3),
        (6.8, 7.2),
        (7.4, 10.3),
        (11.0, 11.8),
        (15.5, 11.6),
        (19.5, 10.5),
        (22.5, 9.6),
    ]

    curve_back = catmull_rom_chain(pts_back, 45)
    curve_front = catmull_rom_chain(pts_front, 45)
    tube_r = 2.02

    def build_tube_info(curve: list[tuple[float, float]]) -> dict[tuple[int, int], tuple[float, float, float]]:
        info: dict[tuple[int, int], tuple[float, float, float]] = {}
        for y in range(1, 18):
            for x in range(2, 27):
                best_d = 999.0
                best_dx, best_dy = 0.0, 0.0
                for cx_p, cy_p in curve:
                    d = math.hypot(x - cx_p, y - cy_p)
                    if d < best_d:
                        best_d = d
                        best_dx = x - cx_p
                        best_dy = y - cy_p
                if best_d <= tube_r:
                    info[(x, y)] = (best_d, best_dx, best_dy)
        return info

    back_info = build_tube_info(curve_back)
    front_info = build_tube_info(curve_front)
    union_mask = set(back_info.keys()) | set(front_info.keys())

    def shade_glass_tube(dx_n: float, dy_n: float, x: int, y: int, shadowed: bool = False) -> tuple[int, int, int, int]:
        if shadowed:
            return PAL["green"][1] if (dx_n + dy_n) >= -0.3 else PAL["green"][2]
        light_val = -(dx_n * 0.65 + dy_n * 0.85)
        if light_val > 0.72:
            if y <= 4 and 10 <= x <= 15:
                return PAL["coolwhite"][5]
            return PAL["green"][5]
        if light_val > 0.18:
            return PAL["green"][4]
        if light_val > -0.45:
            return PAL["green"][3]
        if light_val > -1.05:
            return PAL["green"][2]
        return PAL["green"][1]

    # Render Pass 1 (back rising stem and top-right arch)
    for (x, y), (_, dx_n, dy_n) in back_info.items():
        if x <= 14 and y <= 7:
            ref_mask = union_mask
        else:
            ref_mask = set(back_info.keys())
        is_edge = any(
            (x + ndx, y + ndy) not in ref_mask
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        # Smooth junction into flask collar at y=15..16
        if y >= 15 and 12 <= x <= 16 and not (x in (11, 17)):
            is_edge = x <= 12 or x >= 16
        if is_edge:
            put(px, x, y, PAL["green"][0])
        else:
            # Cast shadow on back stem near the over-crossing front tube
            near_front = any(
                math.hypot(x - fx, y - fy) <= 1.6 for (fx, fy) in front_info if fx >= 15 and fy >= 8
            )
            put(px, x, y, shade_glass_tube(dx_n, dy_n, x, y, shadowed=near_front))

    # Render Pass 2 (left loop bend + front crossing tube exiting right)
    front_mask = set(front_info.keys())
    for (x, y), (_, dx_n, dy_n) in front_info.items():
        # Seamless union at the top-left arch, distinct crossing outline everywhere else
        ref_mask = union_mask if (x <= 14 and y <= 7) else front_mask
        is_edge = any(
            (x + ndx, y + ndy) not in ref_mask
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(px, x, y, PAL["green"][0])
        else:
            put(px, x, y, shade_glass_tube(dx_n, dy_n, x, y, shadowed=False))

    # Extra specular glass sheen along the front-sweeping tube
    for gx, gy in ((6, 7), (6, 8), (10, 11), (11, 11), (15, 11), (19, 10)):
        if (gx, gy) in front_mask and px[gx, gy] != PAL["green"][0]:
            put(px, gx, gy, PAL["green"][5])

    # 5. Flared green glass mouth (x=22..24, y=6..13) & blunt cork on the right (x=24..29, y=7..12)
    # Flared glass rim lip
    put(px, 22, 6, PAL["green"][0])
    put(px, 23, 6, PAL["green"][0])
    put(px, 22, 7, PAL["green"][4])
    put(px, 23, 7, PAL["green"][5])
    put(px, 24, 7, PAL["green"][0])
    # Cork base visible inside translucent green glass mouth
    for cy in range(8, 12):
        put(px, 22, cy, PAL["moss"][4] if cy <= 9 else PAL["moss"][3])
        put(px, 23, cy, PAL["moss"][4] if cy == 9 else (PAL["green"][5] if cy == 8 else PAL["moss"][2]))
    put(px, 22, 12, PAL["green"][2])
    put(px, 23, 12, PAL["green"][1])
    put(px, 24, 12, PAL["green"][0])
    put(px, 22, 13, PAL["green"][0])
    put(px, 23, 13, PAL["green"][0])

    # Blunt cork stopper protruding on the right (x=24..29, y=7..12)
    hline(px, 25, 28, 7, PAL["cedar"][0])
    hline(px, 25, 28, 12, PAL["cedar"][0])
    for cy in range(8, 12):
        put(px, 29, cy, PAL["cedar"][0])

    # Cork 3/4 top surface, porous texture, and blunt right end face
    cork_pixels = {
        (24, 8): PAL["cedar"][2],
        (25, 8): PAL["cedar"][6],
        (26, 8): PAL["cedar"][5],
        (27, 8): PAL["cedar"][6],
        (28, 8): PAL["cedar"][4],
        (24, 9): PAL["cedar"][1],
        (25, 9): PAL["cedar"][5],
        (26, 9): PAL["cedar"][4],
        (27, 9): PAL["cedar"][3],
        (28, 9): PAL["cedar"][4],
        (24, 10): PAL["cedar"][1],
        (25, 10): PAL["cedar"][3],
        (26, 10): PAL["cedar"][4],
        (27, 10): PAL["cedar"][3],
        (28, 10): PAL["cedar"][3],
        (24, 11): PAL["cedar"][0],
        (25, 11): PAL["cedar"][2],
        (26, 11): PAL["cedar"][1],
        (27, 11): PAL["cedar"][2],
        (28, 11): PAL["cedar"][1],
    }
    for (cx_k, cy_k), col in cork_pixels.items():
        put(px, cx_k, cy_k, col)

    return img


def validate_sprite(img: Image.Image, sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: image size must be (32, 32), got {img.size}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tricorn-potion-pot": draw_tricorn_potion_pot(),
        "fa-pocketed-herb-hamper": draw_pocketed_herb_hamper(),
        "fa-bent-neck-elixir-flask": draw_bent_neck_elixir_flask(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()