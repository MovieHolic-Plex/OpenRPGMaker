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


PAL: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    rgb for ramp in PAL.values() for rgb in ramp
}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        ix, iy = int(x), int(y)
        if 0 <= ix < self.w and 0 <= iy < self.h:
            self.draw.point((ix, iy), fill=(rgb[0], rgb[1], rgb[2], 255))

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
        ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
        if xa <= xb and ya <= yb:
            self.draw.rectangle([xa, ya, xb, yb], fill=(rgb[0], rgb[1], rgb[2], 255))

    def paint_layer(
        self,
        interior: dict[tuple[int, int], tuple[int, int, int]],
        outline_rgb: tuple[int, int, int],
        skip_outline=None,
    ) -> None:
        outline_pts = set()
        for x, y in interior:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) not in interior and 0 <= nx < self.w and 0 <= ny < self.h:
                    if skip_outline is None or not skip_outline(nx, ny):
                        outline_pts.add((nx, ny))
        for ox, oy in outline_pts:
            self.px(ox, oy, outline_rgb)
        for (ix, iy), rgb in interior.items():
            self.px(ix, iy, rgb)


def ellipse_pts(cx: float, cy: float, rx: float, ry: float, w: int, h: int) -> set[tuple[int, int]]:
    pts = set()
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(w - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                pts.add((x, y))
    return pts


def quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 120,
) -> list[tuple[float, float, float]]:
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y, t))
    return pts


def build_riverbank_willow_stool() -> Image.Image:
    """32x32: A squat silver willow forks close to the soil into five rising red shoots tipped with thick white catkins."""
    c = PixelCanvas(32, 32)
    stone = PAL["stone"]
    red = PAL["red"]
    white = PAL["white"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # 1. Opaque riverbank contact shadow and damp soil rim
    for x, y in ellipse_pts(15.5, 28.2, 9.8, 2.2, 32, 32):
        c.px(x, y, soil[0])
    for x, y in ellipse_pts(15.5, 28.3, 6.8, 1.3, 32, 32):
        c.px(x, y, ink[0])
    soil_accents = [
        (7, 28, soil[1]), (8, 28, soil[2]), (9, 29, soil[1]),
        (13, 29, soil[2]), (14, 29, soil[1]), (18, 29, soil[1]),
        (22, 28, soil[2]), (23, 28, soil[1]), (24, 28, soil[0]),
        (7, 27, moss[1]), (8, 27, moss[2]), (23, 27, moss[1]),
    ]
    for x, y, col in soil_accents:
        c.px(x, y, col)

    # 2. Squat silver willow coppice stool close to the soil (3/4 top plane + bark front)
    stool_mask = set()
    stool_mask |= ellipse_pts(15.5, 24.0, 6.4, 3.1, 32, 32)
    # Gnarled root toes flaring into soil
    root_toes = [
        (7, 26), (8, 25), (8, 26), (9, 26), (9, 27),
        (12, 27), (13, 27), (13, 28),
        (17, 27), (18, 27), (18, 28),
        (21, 26), (22, 26), (22, 27), (23, 25), (23, 26),
    ]
    stool_mask.update(root_toes)
    # Five low fork knuckles on the top plane of the stool
    knuckles = [
        (10.0, 21.3, 1.6, 1.3),
        (12.3, 19.9, 1.5, 1.3),
        (15.5, 19.7, 1.6, 1.3),
        (18.7, 19.9, 1.5, 1.3),
        (21.0, 21.3, 1.6, 1.3),
    ]
    for kx, ky, rx, ry in knuckles:
        stool_mask |= ellipse_pts(kx, ky, rx, ry, 32, 32)

    stool_interior: dict[tuple[int, int], tuple[int, int, int]] = {}
    for x, y in stool_mask:
        if y <= 21:
            # 3/4 top plane of forked willow crown
            if x <= 14:
                col = stone[5] if y <= 20 else stone[4]
            elif x <= 18:
                col = stone[4]
            else:
                col = stone[3]
        else:
            # Front bark cylinder + root flare shaded from top-left
            if x <= 11:
                col = stone[4] if y <= 24 else stone[3]
            elif x <= 16:
                col = stone[3] if y <= 24 else stone[2]
            elif x <= 19:
                col = stone[2] if y <= 25 else stone[1]
            else:
                col = stone[1]
        stool_interior[(x, y)] = col

    # Fork cleft creases on top plane & weathered silver bark furrows on front face
    stool_details = [
        # Top-left silver highlights on fork knuckles
        (9, 20, stone[6]), (11, 19, stone[6]), (12, 19, stone[5]),
        (15, 19, stone[5]), (18, 19, stone[4]), (9, 21, stone[5]),
        # Dark clefts separating the 5 low forks
        (11, 21, stone[1]), (14, 20, stone[1]), (17, 20, stone[1]), (20, 21, stone[1]),
        (14, 21, stone[2]), (17, 21, stone[2]),
        # Bark fissures and silver ridges
        (10, 23, stone[5]), (10, 24, stone[4]),
        (11, 23, stone[1]), (11, 24, stone[1]), (10, 25, stone[1]),
        (14, 22, stone[5]), (14, 23, stone[4]),
        (15, 22, stone[1]), (15, 23, stone[1]), (14, 24, stone[1]), (14, 25, stone[2]),
        (18, 23, stone[3]), (19, 22, stone[1]), (19, 23, stone[1]), (20, 24, stone[1]),
        # Damp riverbank moss touches on lower stool roots
        (8, 26, moss[3]), (9, 26, moss[2]), (13, 27, moss[2]), (18, 27, moss[1]),
    ]
    for x, y, col in stool_details:
        if (x, y) in stool_interior:
            stool_interior[(x, y)] = col

    c.paint_layer(stool_interior, stone[0])

    # 3. Five rising red shoots (back trio first, then front outer pair for 3/4 depth)
    shoots_spec = [
        # (p0, p1, p2, base_y)
        ((12.2, 19.6), (10.0, 13.0), (9.5, 6.2), 19),   # Shoot 2 (back-left)
        ((15.5, 19.4), (15.2, 12.0), (15.5, 5.8), 19),  # Shoot 3 (center)
        ((18.8, 19.6), (21.0, 13.0), (21.5, 6.2), 19),  # Shoot 4 (back-right)
        ((10.0, 21.2), (5.2, 15.8), (3.5, 9.4), 21),    # Shoot 1 (front-left)
        ((21.0, 21.2), (25.8, 16.0), (27.5, 9.6), 21),  # Shoot 5 (front-right)
    ]

    for p0, p1, p2, base_y in shoots_spec:
        shoot_interior: dict[tuple[int, int], tuple[int, int, int]] = {}
        row_xs: dict[int, list[float]] = {}
        for fx, fy, t in quad_bezier(p0, p1, p2, steps=100):
            iy = int(round(fy))
            row_xs.setdefault(iy, []).append(fx)
        for iy, xs in row_xs.items():
            mx = sum(xs) / len(xs)
            ix = int(math.floor(mx))
            # 2px core along lower/mid wand, tapering near catkin base
            progress = max(0.0, min(1.0, (base_y - iy) / 14.0))
            left_col = red[5] if (iy in (13, 16) and progress > 0.2) else (red[4] if progress > 0.25 else red[3])
            right_col = red[2] if progress > 0.3 else red[1]
            shoot_interior[(ix, iy)] = left_col
            if progress < 0.82:
                shoot_interior[(ix + 1, iy)] = right_col

        c.paint_layer(
            shoot_interior,
            red[0],
            skip_outline=lambda ox, oy, by=base_y: oy >= by,
        )

    # Re-tuck silver bark socket lips right in front of the 5 shoot bases
    socket_lips = [
        (9, 22, stone[5]), (10, 22, stone[3]),
        (12, 20, stone[4]), (15, 20, stone[4]), (18, 20, stone[3]),
        (21, 22, stone[3]), (22, 22, stone[2]),
    ]
    for x, y, col in socket_lips:
        c.px(x, y, col)

    # 4. Five thick white catkins tipping the five shoots
    catkins_spec = [
        (3.5, 7.0),   # Tip 1
        (9.5, 4.0),   # Tip 2
        (15.5, 3.8),  # Tip 3
        (21.5, 4.0),  # Tip 4
        (27.5, 7.2),  # Tip 5
    ]

    for cx, cy in catkins_spec:
        pts = ellipse_pts(cx, cy, 1.7, 2.65, 32, 32)
        ys = sorted({y for _, y in pts})
        y_top, y_bot = ys[0], ys[-1]
        catkin_interior: dict[tuple[int, int], tuple[int, int, int]] = {}
        for x, y in pts:
            dx = x - cx
            if y == y_top:
                col = white[6] if dx <= 0 else white[5]
            elif y == y_top + 1:
                if dx < -0.6:
                    col = white[6]
                elif dx <= 0.6:
                    col = white[6] if dx < 0 else white[5]
                else:
                    col = white[3]
            elif y == y_bot:
                # Clasping dark red-brown bud bract cup at base of catkin
                col = red[3] if dx <= 0 else red[1]
            elif y == y_bot - 1:
                if dx < -0.6:
                    col = white[4]
                elif dx < 0:
                    col = white[5]
                elif dx <= 0.6:
                    col = white[3]
                else:
                    col = white[1]
            else:
                # Fluffy mid-zone with soft warm pollen down texture
                if dx < -0.6:
                    col = white[5]
                elif dx < 0:
                    col = cream[5]
                elif dx <= 0.6:
                    col = white[4]
                else:
                    col = white[2]
            catkin_interior[(x, y)] = col

        c.paint_layer(
            catkin_interior,
            white[0],
            skip_outline=lambda ox, oy, yb=y_bot: oy > yb,
        )
        # Crisp red-scale cup outline at bottom join
        for x, y in pts:
            if y == y_bot:
                if (x - 1, y) not in pts:
                    c.px(x - 1, y, red[0])
                if (x + 1, y) not in pts:
                    c.px(x + 1, y, red[0])

    return c.img


def stamp_grape_cluster(
    c: PixelCanvas,
    berries: list[tuple[int, int]],
    pedicel: tuple[int, int],
) -> None:
    """Draws a plump 3/4 purple grape cluster from individual overlapping spherical berries."""
    ink = PAL["ink"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    foliage = PAL["foliage"]

    berry_offsets = [
        (0, 0), (1, 0),
        (-1, 1), (0, 1), (1, 1),
        (0, 2),
    ]

    all_pts = set()
    for bx, by in berries:
        for dx, dy in berry_offsets:
            px_x, px_y = bx + dx, by + dy
            if 0 <= px_x < c.w and 0 <= px_y < c.h:
                all_pts.add((px_x, px_y))

    # Outer silhouette outline in darkest purple ink[0]
    for x, y in all_pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in all_pts:
                c.px(nx, ny, ink[0])

    # Stamp berries back-to-front with internal violet creases and glossy top-left bloom
    total = len(berries)
    for idx, (bx, by) in enumerate(berries):
        is_top_plane = idx >= total - 3
        b_pts = {(bx + dx, by + dy) for dx, dy in berry_offsets}
        # 1px internal berry separator crease inside cluster
        for x, y in b_pts:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) in all_pts and (nx, ny) not in b_pts:
                    c.px(nx, ny, ink[1])

        c.px(bx, by, pink[4] if is_top_plane else pink[3])
        c.px(bx + 1, by, pink[2])
        c.px(bx - 1, by + 1, pink[2] if is_top_plane else pink[1])
        c.px(bx, by + 1, pink[1])
        c.px(bx + 1, by + 1, rooftile[1])
        c.px(bx, by + 2, rooftile[1])

    # Tiny green stem cap attaching cluster to vine
    c.px(pedicel[0], pedicel[1], foliage[4])
    c.px(pedicel[0] + 1, pedicel[1], foliage[2])


def build_wild_grape_sprawl() -> Image.Image:
    """32x16: A crooked ground vine curls around two plump purple grape clusters, with a broad lobed leaf turned upward at each end."""
    c = PixelCanvas(32, 16)
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow across the 32x16 base (opaque pixels only)
    for x in range(3, 9):
        c.px(x, 12, soil[0])
        if 4 <= x <= 7:
            c.px(x, 13, soil[0])
    for x in range(9, 16):
        c.px(x, 13, ink[0])
        if 10 <= x <= 14:
            c.px(x, 14, soil[0])
    for x in range(15, 19):
        c.px(x, 11, soil[0])
        c.px(x, 12, soil[0])
    for x in range(18, 25):
        c.px(x, 13, ink[0])
        if 19 <= x <= 23:
            c.px(x, 14, soil[0])
    for x in range(24, 29):
        c.px(x, 12, soil[0])
        if 25 <= x <= 28:
            c.px(x, 13, soil[0])

    # 2. Back crooked vine segment (arching over Cluster 1 + spur behind Cluster 2)
    back_vine: dict[tuple[int, int], tuple[int, int, int]] = {}
    for fx, fy, _ in quad_bezier((6.5, 7.5), (10.8, 0.8), (15.5, 6.5), steps=80):
        ix, iy = int(round(fx)), int(round(fy))
        back_vine[(ix, iy)] = wood[5] if iy <= 3 else wood[4]
        back_vine[(ix, iy + 1)] = wood[2]
    for fx, fy, _ in quad_bezier((15.5, 6.0), (18.5, 1.4), (22.0, 3.2), steps=50):
        ix, iy = int(round(fx)), int(round(fy))
        back_vine[(ix, iy)] = wood[4]
    c.paint_layer(back_vine, wood[0])

    # Small upper tendril curl on right
    c.px(23, 2, foliage[2])
    c.px(24, 2, foliage[4])
    c.px(24, 3, foliage[1])

    # 3. Broad 3-lobed grape leaf turned upward at EACH end
    # Left leaf (x=1..8, y=2..12): outer-left edge curls upward showing thickness + palmate top plane
    left_leaf_rows = {
        3: range(4, 7),    # Upper lobe peak
        4: range(3, 7),
        5: range(2, 8),    # Outer-left upturned lobe starts
        6: range(2, 8),
        7: range(2, 8),
        8: range(3, 8),    # Sinus notch at x=2
        9: range(3, 8),    # Lower lobe
        10: range(4, 7),
        11: range(5, 6),
    }
    left_leaf: dict[tuple[int, int], tuple[int, int, int]] = {}
    for y, xs in left_leaf_rows.items():
        for x in xs:
            if x == 2 and y in (6, 7):
                # Upturned outer-left front/underside thickness
                col = foliage[2]
            elif (x == 3 and y == 9) or (x == 4 and y == 10) or (x == 5 and y == 11):
                # Lower upturned rim thickness
                col = foliage[1] if y >= 10 else foliage[2]
            elif y <= 5 and x <= 5:
                col = foliage[5]
            elif x <= 5 and y <= 8:
                col = foliage[4]
            else:
                col = foliage[3]
            left_leaf[(x, y)] = col

    # Palmate veins & upturned rim catchlight on left leaf
    left_veins = [
        (2, 5, foliage[6]), (3, 4, foliage[6]), (4, 3, foliage[5]),
        (7, 7, foliage[5]), (6, 6, foliage[5]), (5, 5, foliage[6]),
        (5, 7, foliage[5]), (4, 6, foliage[6]), (3, 6, foliage[5]),
        (6, 8, foliage[4]), (5, 9, foliage[5]),
    ]
    for x, y, col in left_veins:
        if (x, y) in left_leaf:
            left_leaf[(x, y)] = col
    c.paint_layer(left_leaf, foliage[0])

    # Right leaf (x=23..30, y=2..12): outer-right edge turns upward; inner top faces top-left light
    right_leaf_rows = {
        3: range(25, 28),
        4: range(25, 29),
        5: range(24, 30),
        6: range(24, 30),
        7: range(24, 30),
        8: range(24, 29),
        9: range(24, 29),
        10: range(25, 28),
        11: range(26, 27),
    }
    right_leaf: dict[tuple[int, int], tuple[int, int, int]] = {}
    for y, xs in right_leaf_rows.items():
        for x in xs:
            if x == 29 and y in (5, 6, 7):
                # Shaded back/underside wall of upturned right end
                col = foliage[1] if y >= 6 else foliage[2]
            elif (x == 28 and y in (8, 9)) or (x == 27 and y == 10) or (x == 26 and y == 11):
                col = foliage[1] if y >= 9 else foliage[2]
            elif y <= 5 and x <= 27:
                col = foliage[5]
            elif x <= 27 and y <= 8:
                col = foliage[4]
            else:
                col = foliage[3]
            right_leaf[(x, y)] = col

    right_veins = [
        (25, 3, foliage[6]), (25, 4, foliage[6]), (24, 5, foliage[5]),
        (24, 7, foliage[5]), (25, 6, foliage[5]), (26, 5, foliage[6]),
        (26, 7, foliage[5]), (27, 6, foliage[6]), (28, 6, foliage[5]),
        (25, 8, foliage[4]), (26, 9, foliage[5]),
    ]
    for x, y, col in right_veins:
        if (x, y) in right_leaf:
            right_leaf[(x, y)] = col
    c.paint_layer(right_leaf, foliage[0])

    # 4. Two plump purple grape clusters resting in the vine crooks
    cluster_left = [
        (12, 10), (10, 9), (13, 8),
        (10, 7), (13, 6), (11, 6),
    ]
    stamp_grape_cluster(c, cluster_left, pedicel=(11, 5))

    cluster_right = [
        (19, 8), (21, 7), (19, 6),
        (22, 5), (19, 4), (21, 5),
    ]
    stamp_grape_cluster(c, cluster_right, pedicel=(20, 3))

    # 5. Front crooked vine segment curling between clusters and around Cluster 2 into right leaf
    front_vine: dict[tuple[int, int], tuple[int, int, int]] = {}
    pts_a = quad_bezier((15.0, 5.8), (16.0, 9.2), (18.0, 11.5), steps=40)
    pts_b = quad_bezier((18.0, 11.5), (22.0, 13.0), (24.5, 7.8), steps=50)
    for fx, fy, _ in pts_a + pts_b:
        ix, iy = int(round(fx)), int(round(fy))
        front_vine[(ix, iy)] = wood[5] if ix <= 17 else wood[4]
        if iy < 12:
            front_vine[(ix, iy + 1)] = wood[2]
    c.paint_layer(
        front_vine,
        wood[0],
        skip_outline=lambda ox, oy: (ox >= 24 and oy <= 8) or (ox <= 14 and oy <= 6),
    )
    # Blend petiole joins cleanly into left & right leaf hubs
    c.px(7, 7, wood[4])
    c.px(7, 8, wood[2])
    c.px(24, 7, wood[4])
    c.px(24, 8, wood[2])

    return c.img


def build_mossy_forked_sapling() -> Image.Image:
    """32x32: A young rowan splits into a wide Y, with one flat green crown on each arm and a heavy orange berry cluster below the lower crown."""
    c = PixelCanvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    orange = PAL["orange"]
    soil = PAL["soil"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under root flare
    for x, y in ellipse_pts(15.0, 28.5, 7.2, 1.9, 32, 32):
        c.px(x, y, soil[0])
    for x, y in ellipse_pts(15.0, 28.6, 4.4, 1.1, 32, 32):
        c.px(x, y, ink[0])
    c.px(9, 28, soil[1])
    c.px(20, 28, soil[1])
    c.px(16, 29, soil[2])

    # 2. Young rowan trunk splitting into a wide Y
    trunk_interior: dict[tuple[int, int], tuple[int, int, int]] = {}
    # Root flare & vertical young stem (y=19..27)
    for y in range(19, 28):
        if y <= 24:
            xs = (14, 15, 16)
        elif y == 25:
            xs = (13, 14, 15, 16, 17)
        elif y == 26:
            xs = (12, 13, 14, 15, 16, 17, 18)
        else:
            xs = (11, 12, 13, 15, 17, 18, 19)
        for idx, x in enumerate(xs):
            if idx == 0:
                col = cedar[3]
            elif idx < len(xs) - 1:
                col = wood[3]
            else:
                col = wood[2] if y <= 24 else wood[1]
            trunk_interior[(x, y)] = col

    # Left wide Y arm rising to upper crown
    for fx, fy, _ in quad_bezier((14.5, 19.5), (10.5, 15.5), (7.5, 9.5), steps=60):
        ix, iy = int(math.floor(fx)), int(round(fy))
        trunk_interior[(ix, iy)] = cedar[3]
        trunk_interior[(ix + 1, iy)] = wood[2]

    # Right wide Y arm reaching out to lower crown
    for fx, fy, _ in quad_bezier((15.5, 19.5), (19.5, 17.5), (23.0, 13.8), steps=60):
        ix, iy = int(math.floor(fx)), int(round(fy))
        trunk_interior[(ix, iy)] = cedar[3]
        trunk_interior[(ix + 1, iy)] = wood[2]
        if iy >= 17:
            trunk_interior[(ix + 1, iy + 1)] = wood[1]

    # Pale horizontal rowan bark lenticels
    for lx, ly in ((14, 21), (14, 24), (11, 15), (9, 12), (18, 17), (20, 15)):
        if (lx, ly) in trunk_interior:
            trunk_interior[(lx, ly)] = cedar[4]

    c.paint_layer(trunk_interior, wood[0])

    # 3. Plush moss cushions in the Y-fork crotch, down trunk side, and over roots
    moss_patches: dict[tuple[int, int], tuple[int, int, int]] = {
        # Y-saddle moss cushion
        (12, 17): moss[5], (13, 17): moss[4],
        (13, 18): moss[5], (14, 18): moss[4], (15, 18): moss[3], (16, 18): moss[2],
        (14, 19): moss[3], (15, 19): moss[2],
        (13, 20): moss[4], (14, 20): moss[2],
        (13, 21): moss[3], (13, 22): moss[2],
        # Upper-right branch moss tuft
        (18, 16): moss[4], (19, 16): moss[3], (19, 17): moss[2],
        # Mossy root flare
        (13, 25): moss[4], (14, 25): moss[3],
        (11, 26): moss[5], (12, 26): moss[4], (13, 26): moss[3], (14, 26): moss[2],
        (10, 27): moss[4], (11, 27): moss[3], (12, 27): moss[2], (13, 27): moss[1], (14, 27): moss[1],
    }
    # Outline moss only where it borders transparent space or ground shadow
    for (mx, my), _ in moss_patches.items():
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = mx + dx, my + dy
            if (nx, ny) not in moss_patches and (nx, ny) not in trunk_interior:
                c.px(nx, ny, moss[0])
    for (mx, my), col in moss_patches.items():
        c.px(mx, my, col)

    # 4. Heavy orange berry cluster hanging below the lower (right) crown
    c.px(22, 15, foliage[0])
    c.px(23, 16, moss[1])
    c.px(25, 15, foliage[0])
    c.px(25, 16, moss[1])

    berry_offsets = [
        (0, 0), (1, 0),
        (-1, 1), (0, 1), (1, 1),
    ]
    orange_berries = [
        (24, 21), (22, 20), (26, 20),
        (24, 19), (21, 18), (27, 18),
        (25, 17), (22, 17),
    ]
    berry_union = set()
    for bx, by in orange_berries:
        for dx, dy in berry_offsets:
            berry_union.add((bx + dx, by + dy))

    # Outer outline in darkest orange[0]
    for x, y in berry_union:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in berry_union:
                c.px(nx, ny, orange[0])

    # Individual orange berries shaded back-to-front
    for idx, (bx, by) in enumerate(orange_berries):
        b_pts = {(bx + dx, by + dy) for dx, dy in berry_offsets}
        for x, y in b_pts:
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if (nx, ny) in berry_union and (nx, ny) not in b_pts:
                    c.px(nx, ny, orange[1])
        gleam = orange[5] if idx >= 4 else orange[4]
        c.px(bx, by, gleam)
        c.px(bx + 1, by, orange[3])
        c.px(bx - 1, by + 1, orange[4] if idx >= 4 else orange[3])
        c.px(bx, by + 1, orange[3] if idx >= 3 else orange[2])
        c.px(bx + 1, by + 1, orange[2] if idx >= 5 else orange[1])

    # 5. Two flat green crowns in strict 3/4 top-down perspective (one on each Y arm)
    def paint_flat_crown(cx: float, cy: float) -> None:
        pts = set()
        pts |= ellipse_pts(cx, cy + 0.6, 5.6, 3.1, 32, 32)
        pts |= ellipse_pts(cx - 3.0, cy + 1.0, 2.7, 2.3, 32, 32)
        pts |= ellipse_pts(cx + 3.0, cy + 1.0, 2.7, 2.3, 32, 32)
        pts |= ellipse_pts(cx, cy - 1.2, 4.6, 1.8, 32, 32)

        ys = sorted({y for _, y in pts})
        y_min, y_max = ys[0], ys[-1]
        h_span = max(1, y_max - y_min + 1)
        # Top ~40% is the flat lit top plane; lower ~60% is the scalloped front face
        top_cutoff = y_min + int(round(h_span * 0.40))

        crown_interior: dict[tuple[int, int], tuple[int, int, int]] = {}
        for x, y in pts:
            dx = x - cx
            if y < top_cutoff or (y == top_cutoff and -3.5 <= dx <= 2.5):
                # Flat top plane
                if dx <= 1.5 and y <= y_min + 1:
                    col = foliage[5]
                elif dx <= 3.0:
                    col = foliage[4] if (x + y) % 3 == 0 else foliage[5]
                else:
                    col = foliage[4]
            elif y <= y_max - 2:
                # Front face volume with leaflet clusters
                if dx < -1.5:
                    col = foliage[4] if y == top_cutoff else foliage[3]
                elif dx <= 2.0:
                    col = foliage[3] if (x + y) % 2 == 0 else foliage[2]
                else:
                    col = foliage[2]
            else:
                # Deep shaded underside overhang
                if dx < -2.0 and y == y_max - 1:
                    col = foliage[2]
                else:
                    col = foliage[1]
            crown_interior[(x, y)] = col

        # Crisp top-left pinnate leaflet highlight tufts & subtle top-plane dimples
        icx, icy = int(round(cx)), int(round(cy))
        tufts = [
            (icx - 3, y_min + 1, foliage[6]),
            (icx - 2, y_min + 1, foliage[6]),
            (icx - 3, y_min + 2, foliage[6]),
            (icx, y_min, foliage[6]),
            (icx + 1, y_min, foliage[6]),
            (icx, y_min + 1, foliage[5]),
            (icx + 2, y_min + 1, foliage[5]),
            # Mid-rim scalloped leaflet tips
            (icx - 4, top_cutoff + 1, foliage[5]),
            (icx - 1, top_cutoff + 1, foliage[4]),
            (icx + 2, top_cutoff + 1, foliage[3]),
            # Subtle inner top-plane leaf clump dimples
            (icx - 1, y_min + 2, foliage[3]),
            (icx + 2, y_min + 2, foliage[3]),
        ]
        for tx, ty, col in tufts:
            if (tx, ty) in crown_interior:
                crown_interior[(tx, ty)] = col

        c.paint_layer(crown_interior, foliage[0])

    # Left (upper) flat green crown & Right (lower) flat green crown
    paint_flat_crown(7.5, 6.0)
    paint_flat_crown(23.5, 11.0)

    return c.img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x, y = idx % expected_size[0], idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely blank")


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-riverbank-willow-stool", (32, 32), build_riverbank_willow_stool()),
        ("fa-wild-grape-sprawl", (32, 16), build_wild_grape_sprawl()),
        ("fa-mossy-forked-sapling", (32, 32), build_mossy_forked_sapling()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()