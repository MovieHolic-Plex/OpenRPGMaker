import math
import os
from pathlib import Path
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
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.put(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.put(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=color)


def outline_mask(mask: set[tuple[int, int]], w: int, h: int) -> set[tuple[int, int]]:
    edge = set()
    for x, y in mask:
        if (
            x == 0
            or x == w - 1
            or y == 0
            or y == h - 1
            or (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            edge.add((x, y))
    return edge


def draw_desert_melon_cradle() -> Image.Image:
    """32x32: Two broad bent palmwood hoops cradling a golden ribbed melon,
    with an open carrying handle above and flattened hoop ends against the sand."""
    c = PixelCanvas(32, 32)
    cedar = PAL["cedar"]
    yel = PAL["yellow"]
    moss = PAL["moss"]
    soil = PAL["soil"]

    # 1. Soft opaque contact shadows on sand
    c.hline(3, 6, 23, soil[1])
    c.hline(25, 28, 23, soil[1])
    c.hline(11, 20, 27, soil[0])
    c.hline(10, 21, 28, soil[0])
    c.hline(12, 19, 29, soil[1])
    c.hline(3, 11, 29, soil[0])
    c.hline(4, 10, 30, soil[1])
    c.hline(20, 28, 29, soil[0])
    c.hline(21, 27, 30, soil[1])

    # 2. Back flattened hoop ends peeking behind melon (3/4 ground plane)
    # Left back hoop pad (x=2..6, y=19..22)
    c.hline(3, 6, 19, cedar[0])
    c.put(2, 20, cedar[0])
    c.hline(3, 5, 20, cedar[4])
    c.put(2, 21, cedar[0])
    c.hline(3, 5, 21, cedar[2])
    c.hline(3, 5, 22, cedar[0])

    # Right back hoop pad (x=25..29, y=19..22)
    c.hline(25, 28, 19, cedar[0])
    c.hline(26, 28, 20, cedar[3])
    c.put(29, 20, cedar[0])
    c.hline(26, 28, 21, cedar[1])
    c.put(29, 21, cedar[0])
    c.hline(26, 28, 22, cedar[0])

    # 3. Open carrying handle arch above (x=8..23, y=2..9) leaving open gap y=6..8
    # Top grip bar
    c.hline(11, 20, 2, cedar[0])
    c.hline(9, 10, 3, cedar[0])
    c.hline(11, 16, 3, cedar[6])
    c.hline(17, 20, 3, cedar[5])
    c.hline(21, 22, 3, cedar[0])

    c.put(8, 4, cedar[0])
    c.hline(9, 11, 4, cedar[5])
    c.hline(12, 17, 4, cedar[4])
    c.hline(18, 20, 4, cedar[3])
    c.hline(21, 22, 4, cedar[4])
    c.put(23, 4, cedar[0])

    c.put(8, 5, cedar[0])
    c.hline(9, 10, 5, cedar[4])
    c.put(11, 5, cedar[2])
    c.hline(12, 19, 5, cedar[0])  # Bottom outline of handle grip above open window
    c.put(20, 5, cedar[2])
    c.hline(21, 22, 5, cedar[3])
    c.put(23, 5, cedar[0])

    # Handle side uprights descending into the two hoops (y=6..9), keeping x=11..20 open!
    for y in range(6, 10):
        # Left handle leg (x=7..10)
        c.put(7, y, cedar[0])
        c.put(8, y, cedar[5] if y < 8 else cedar[4])
        c.put(9, y, cedar[3])
        c.put(10, y, cedar[0])
        # Right handle leg (x=21..24)
        c.put(21, y, cedar[0])
        c.put(22, y, cedar[3])
        c.put(23, y, cedar[2])
        c.put(24, y, cedar[0])

    # 4. Single golden ribbed melon (x=5..26, y=9..27)
    cx, cy = 15.5, 18.0
    rx, ry = 10.6, 8.9
    melon_mask: set[tuple[int, int]] = set()
    melon_angles: dict[tuple[int, int], tuple[float, float, float, float]] = {}

    # 3/4 tilted north pole (stem crown) at top-front surface (~y=13.0)
    px_axis, py_axis, pz_axis = 0.0, -0.56, 0.8285

    for y in range(9, 28):
        for x in range(4, 28):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - r2))
                # Meridional longitude around tilted stem pole for 3D curved ribs
                u_east = nx
                u_south = ny * pz_axis - nz * py_axis
                lon = math.atan2(u_east, max(1e-4, u_south) if abs(u_east) < 1e-4 and u_south >= 0 else u_south)
                rib_cos = math.cos(8.0 * lon)
                # Subtle rib lobing along silhouette edge
                lobe_limit = 0.97 + 0.03 * max(0.0, rib_cos)
                if r2 <= lobe_limit:
                    melon_mask.add((x, y))
                    melon_angles[(x, y)] = (nx, ny, nz, lon)

    # Ensure open handle window (x=11..20, y=6..8) stays completely open
    for x in range(11, 21):
        for y in range(6, 9):
            melon_mask.discard((x, y))

    melon_edge = outline_mask(melon_mask, 32, 32)

    for (x, y) in melon_mask:
        if (x, y) in melon_edge:
            c.put(x, y, yel[0])
            continue
        nx, ny, nz, lon = melon_angles[(x, y)]
        dist_pole = math.hypot(x - 15.5, (y - 12.8) * 1.15)
        rib_cos = math.cos(8.0 * lon)
        rib_sin = math.sin(8.0 * lon)

        # Perturb normal slightly across each melon segment for crisp 3D volume
        pnx = nx + 0.18 * rib_sin
        pny = ny
        pnz = nz + 0.10 * rib_cos
        plen = math.sqrt(pnx * pnx + pny * pny + pnz * pnz)
        pnx, pny, pnz = pnx / plen, pny / plen, pnz / plen

        # Top-left directional light
        light = pnx * (-0.52) + pny * (-0.58) + pnz * 0.63

        # Distinct rib crease lines radiating from stem crown down front face
        is_groove = (dist_pole > 1.7) and (rib_cos < -0.68)

        if is_groove:
            if light > 0.35:
                col = yel[2]
            else:
                col = yel[1]
        else:
            if light > 0.66:
                col = yel[5]
            elif light > 0.42:
                col = yel[4]
            elif light > 0.12:
                col = yel[3]
            elif light > -0.18:
                col = yel[2]
            else:
                col = yel[1]
        c.put(x, y, col)

    # Melon stem crown recess & curled green-olive stem on the 3/4 top plane
    c.hline(14, 17, 13, yel[1])
    c.put(14, 12, yel[2])
    c.put(17, 12, yel[1])
    c.put(15, 13, moss[0])
    c.put(16, 13, moss[0])
    c.put(15, 12, moss[3])
    c.put(16, 12, moss[2])
    c.put(15, 11, moss[4])
    c.put(16, 11, moss[0])
    c.put(14, 11, moss[0])

    # 5. Two broad bent palmwood cradle hoops wrapping over/around melon & flaring flat on sand
    # Left broad bent palmwood hoop (x=6..10, y=8..25) + contact shadow on melon (x=11)
    for y in range(8, 26):
        x_shift = -1 if 13 <= y <= 21 else 0
        x0 = 6 + x_shift
        # Hoop binding joint at y=9 where carrying handle meets top of hoop
        if y == 9:
            c.put(x0, y, cedar[0])
            c.put(x0 + 1, y, cedar[2])
            c.put(x0 + 2, y, cedar[1])
            c.put(x0 + 3, y, cedar[1])
            c.put(x0 + 4, y, cedar[0])
            continue

        c.put(x0, y, cedar[0])
        if y <= 13:
            # Upper 3/4 bent shoulder catching top-left sun
            c.put(x0 + 1, y, cedar[6] if y <= 11 else cedar[5])
            c.put(x0 + 2, y, cedar[5])
            c.put(x0 + 3, y, cedar[4])
        elif y <= 21:
            # Broad curved front palmwood strap with subtle grain streak
            c.put(x0 + 1, y, cedar[5] if y % 4 != 0 else cedar[4])
            c.put(x0 + 2, y, cedar[4] if y % 3 != 0 else cedar[3])
            c.put(x0 + 3, y, cedar[3])
        else:
            # Lower bend tucking under melon & bending into flattened sand foot
            c.put(x0 + 1, y, cedar[4])
            c.put(x0 + 2, y, cedar[3])
            c.put(x0 + 3, y, cedar[2])
        c.put(x0 + 4, y, cedar[0])

        # Soft cast shadow from left hoop onto golden melon
        if (x0 + 5, y) in melon_mask and (x0 + 5, y) not in melon_edge:
            c.put(x0 + 5, y, yel[2] if y < 18 else yel[1])

    # Right broad bent palmwood hoop (x=21..25, y=8..25)
    for y in range(8, 26):
        x_shift = 1 if 13 <= y <= 21 else 0
        x0 = 21 + x_shift
        if y == 9:
            c.put(x0, y, cedar[0])
            c.put(x0 + 1, y, cedar[1])
            c.put(x0 + 2, y, cedar[1])
            c.put(x0 + 3, y, cedar[2])
            c.put(x0 + 4, y, cedar[0])
            continue

        c.put(x0, y, cedar[0])
        if y <= 13:
            c.put(x0 + 1, y, cedar[4])
            c.put(x0 + 2, y, cedar[5] if y <= 11 else cedar[4])
            c.put(x0 + 3, y, cedar[3])
        elif y <= 21:
            c.put(x0 + 1, y, cedar[3])
            c.put(x0 + 2, y, cedar[3] if y % 3 != 0 else cedar[2])
            c.put(x0 + 3, y, cedar[2])
        else:
            c.put(x0 + 1, y, cedar[2])
            c.put(x0 + 2, y, cedar[2])
            c.put(x0 + 3, y, cedar[1])
        c.put(x0 + 4, y, cedar[0])

        if (x0 - 1, y) in melon_mask and (x0 - 1, y) not in melon_edge:
            c.put(x0 - 1, y, yel[1])

    # Inner cradle tips tucking under lower melon cheeks (x=10..12 and x=19..21 at y=25..27)
    c.hline(10, 12, 25, cedar[0])
    c.hline(19, 21, 25, cedar[0])

    # 6. Broad flattened front hoop ends resting flat against the sand
    # Left flattened hoop end (x=2..12, y=25..28): clear 3/4 top surface + front edge
    c.hline(3, 6, 25, cedar[0])
    c.put(2, 26, cedar[0])
    c.hline(3, 7, 26, cedar[6])
    c.hline(8, 11, 26, cedar[5])
    c.put(12, 26, cedar[0])

    c.put(2, 27, cedar[0])
    c.hline(3, 7, 27, cedar[4])
    c.hline(8, 11, 27, cedar[3])
    c.put(12, 27, cedar[0])
    c.hline(3, 11, 28, cedar[0])

    # Right flattened hoop end (x=19..29, y=25..28): clear 3/4 top surface + front edge
    c.hline(25, 28, 25, cedar[0])
    c.put(19, 26, cedar[0])
    c.hline(20, 24, 26, cedar[4])
    c.hline(25, 28, 26, cedar[5])
    c.put(29, 26, cedar[0])

    c.put(19, 27, cedar[0])
    c.hline(20, 24, 27, cedar[2])
    c.hline(25, 28, 27, cedar[1])
    c.put(29, 27, cedar[0])
    c.hline(20, 28, 28, cedar[0])

    return c.img


def draw_dune_ostrich_statue() -> Image.Image:
    """32x48: A sandstone ostrich statue rising from a low oval plinth, with a long
    upright neck, an egg-shaped body, and one folded wing carved in broad steps."""
    c = PixelCanvas(32, 48)
    ss = PAL["cream"]  # 7-shade warm sandstone ramp, ss[0] darkest outline
    soil = PAL["soil"]

    # 1. Ground contact shadow under plinth (opaque binary alpha)
    c.hline(4, 27, 45, soil[0])
    c.hline(7, 24, 46, soil[1])
    c.put(3, 44, soil[1])
    c.put(28, 44, soil[1])

    # 2. Low oval sandstone plinth in 3/4 top-down view (x=3..28, y=35..45)
    pcx, pcy = 15.5, 38.0
    prx, pry = 12.6, 3.2
    plinth_top: set[tuple[int, int]] = set()
    front_rim_y: dict[int, int] = {}

    for x in range(3, 29):
        for y in range(34, 43):
            dx = (x - pcx) / prx
            dy = (y - pcy) / pry
            if dx * dx + dy * dy <= 1.0:
                plinth_top.add((x, y))
                if x not in front_rim_y or y > front_rim_y[x]:
                    front_rim_y[x] = y

    plinth_all = set(plinth_top)
    for x, y_front in front_rim_y.items():
        for dy in range(1, 5):
            plinth_all.add((x, y_front + dy))

    plinth_edge = outline_mask(plinth_all, 32, 48)

    for (x, y) in plinth_all:
        if (x, y) in plinth_edge:
            c.put(x, y, ss[0])
            continue
        y_front = front_rim_y[x]
        if y < y_front:
            # 3/4 top elliptical plane of the plinth
            if x < 12:
                col = ss[5]
            elif x < 21:
                col = ss[4]
            else:
                col = ss[3]
            # Subtle inner carved plinth ring
            dx_in = (x - pcx) / 9.2
            dy_in = (y - pcy) / 2.0
            if 0.82 <= dx_in * dx_in + dy_in * dy_in <= 1.15 and y < pcy:
                col = ss[3] if x < 18 else ss[2]
            c.put(x, y, col)
        elif y == y_front:
            # Sunlit upper bevel lip of front plinth curve
            c.put(x, y, ss[6] if x < 11 else (ss[5] if x < 20 else ss[3]))
        else:
            # Curved vertical sandstone side wall of plinth
            if x < 10:
                col = ss[4] if y == y_front + 1 else ss[3]
            elif x < 19:
                col = ss[3] if y <= y_front + 2 else ss[2]
            else:
                col = ss[2] if y == y_front + 1 else ss[1]
            # Carved masonry block joints on plinth drum
            if x in (10, 20) and y > y_front:
                col = ss[1]
            elif x in (11, 21) and y == y_front + 1:
                col = ss[4] if x == 11 else ss[3]
            c.put(x, y, col)

    # Cast shadow from ostrich body/legs onto center of plinth top plane
    c.hline(10, 21, 38, ss[2])
    c.hline(11, 20, 39, ss[2])

    # 3. Carved sandstone legs rising from middle of oval plinth top (y=28..39)
    # Rear-right leg (x=16..20, y=28..38)
    for y in range(28, 37):
        c.put(16, y, ss[0])
        c.put(17, y, ss[3] if y != 32 else ss[4])
        c.put(18, y, ss[2])
        c.put(19, y, ss[1])
        c.put(20, y, ss[0])
    # Rear-right carved stone toes resting on plinth top
    c.hline(15, 19, 37, ss[3])
    c.put(14, 37, ss[0])
    c.put(20, 37, ss[0])
    c.hline(15, 19, 38, ss[0])

    # Front-left leg (x=10..14, y=29..39)
    for y in range(29, 38):
        c.put(10, y, ss[0])
        c.put(11, y, ss[5] if y != 33 else ss[6])
        c.put(12, y, ss[4])
        c.put(13, y, ss[2])
        c.put(14, y, ss[0])
    # Front-left carved two-toed ostrich foot resting inside plinth top plane
    c.put(8, 38, ss[0])
    c.hline(9, 11, 38, ss[5])
    c.hline(12, 13, 38, ss[4])
    c.put(14, 38, ss[0])
    c.hline(9, 13, 39, ss[0])

    # 4. Egg-shaped sandstone body, carved tail block, long upright neck & head
    statue_mask: set[tuple[int, int]] = set()

    # Egg-shaped body (tilted slightly in 3/4 view: fuller front-left chest, tapered hind)
    bcx, bcy = 16.2, 22.8
    for y in range(14, 31):
        for x in range(6, 28):
            dx = (x - bcx) / 9.6
            dy = (y - bcy) / 7.2
            # Egg taper toward back-right & slight 3/4 tilt
            taper = 1.0 - 0.14 * dx
            dy_adj = dy + 0.10 * dx
            if dx * dx + (dy_adj / max(0.7, taper)) ** 2 <= 1.0:
                statue_mask.add((x, y))

    # Blocky carved sandstone tail plume at back-right (x=24..28, y=15..21)
    for y in range(15, 22):
        for x in range(24, 29):
            if y == 15 and x in (24, 28):
                continue
            if y == 21 and x >= 27:
                continue
            statue_mask.add((x, y))

    # Long upright neck rising on front-left (x=7..12, y=6..21)
    for y in range(6, 21):
        x_right = 12 if y < 18 else (13 if y < 20 else 14)
        x_left = 7 if y < 19 else 6
        for x in range(x_left, x_right + 1):
            statue_mask.add((x, y))

    # Sculpted ostrich head (x=6..12, y=2..7) + flat broad stone beak (x=2..6, y=4..7)
    for x in range(7, 12):
        statue_mask.add((x, 2))
    for y in range(3, 7):
        for x in range(6, 13):
            if y == 3 and x == 12:
                continue
            statue_mask.add((x, y))
    for y in range(4, 8):
        for x in range(2, 7):
            if y == 4 and x == 2:
                continue
            if y == 7 and x == 2:
                continue
            statue_mask.add((x, y))

    statue_edge = outline_mask(statue_mask, 32, 48)

    # Base 3D sandstone shading across head, neck, egg body & tail
    for (x, y) in statue_mask:
        if (x, y) in statue_edge:
            c.put(x, y, ss[0])
            continue

        # Beak shading
        if x <= 6 and y <= 7:
            if y <= 5:
                c.put(x, y, ss[5])  # Flat top plane of stone beak
            else:
                c.put(x, y, ss[2])  # Lower beak bevel
            continue

        # Head shading (y=3..6, x=6..12)
        if y <= 6:
            if y == 3:
                c.put(x, y, ss[6] if x <= 9 else ss[5])  # 3/4 top crown of head
            elif y == 4:
                c.put(x, y, ss[5] if x <= 10 else ss[4])
            else:
                c.put(x, y, ss[4] if x <= 9 else (ss[3] if x == 10 else ss[2]))
            continue

        # Long upright neck shading (y=7..18, x=7..12)
        if y <= 18 and x <= 12:
            if x == 8:
                col = ss[6] if y <= 13 else ss[5]
            elif x == 9:
                col = ss[4]
            elif x == 10:
                col = ss[3]
            else:
                col = ss[2]
            # Subtle horizontal carved sandstone block seams on neck
            if (y == 11 and x in (9, 10)) or (y == 15 and x in (10, 11)):
                col = ss[2] if x == 9 else ss[1]
            c.put(x, y, col)
            continue

        # Carved tail block shading (x >= 25, y <= 21)
        if x >= 25 and y <= 21:
            if y <= 16:
                c.put(x, y, ss[5] if x <= 26 else ss[4])  # Top plane of tail
            elif y <= 18:
                c.put(x, y, ss[3] if x <= 26 else ss[2])
            else:
                c.put(x, y, ss[1])
            continue

        # Egg-shaped body 3D ovoid shading (visible 3/4 top dorsal plane + chest + belly)
        nx = (x - bcx) / 9.6
        ny = (y - bcy) / 7.2
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        light = nx * (-0.50) + ny * (-0.62) + nz * 0.60
        if light > 0.62:
            col = ss[6]
        elif light > 0.36:
            col = ss[5]
        elif light > 0.08:
            col = ss[4]
        elif light > -0.20:
            col = ss[3]
        elif light > -0.42:
            col = ss[2]
        else:
            col = ss[1]
        c.put(x, y, col)

    # Carved recessed eye socket & brow detail on head
    c.put(8, 5, ss[1])
    c.put(9, 5, ss[2])
    c.put(8, 4, ss[6])
    # Carved stone collar seam where upright neck meets rounded egg breast
    c.put(8, 19, ss[4])
    c.put(9, 20, ss[3])
    c.put(10, 20, ss[2])
    c.put(11, 19, ss[2])

    # 5. One folded wing carved in broad architectural steps (x=12..25, y=18..27)
    # Step 1 (Upper wing tier: x=13..21, y=18..21)
    c.hline(13, 20, 18, ss[2])  # Carved dorsal groove separating back from top wing step
    c.put(12, 19, ss[1])        # Front relief cut
    c.hline(13, 17, 19, ss[6])  # Broad sunlit top shelf of Step 1
    c.hline(18, 21, 19, ss[5])
    c.put(22, 19, ss[0])

    c.put(12, 20, ss[1])
    c.hline(13, 16, 20, ss[4])  # Vertical carved riser of Step 1
    c.put(17, 20, ss[2])        # Carved feather-block joint
    c.hline(18, 21, 20, ss[3])
    c.put(22, 20, ss[0])

    c.hline(13, 21, 21, ss[1])  # Deep undercut shadow beneath Step 1
    c.put(22, 21, ss[0])

    # Step 2 (Middle wing tier, stepping longer to x=23: x=13..23, y=22..24)
    c.put(12, 22, ss[1])
    c.hline(13, 18, 22, ss[5])  # Broad sunlit top ledge of Step 2
    c.hline(19, 23, 22, ss[4])
    c.put(24, 22, ss[0])

    c.put(12, 23, ss[1])
    c.hline(13, 15, 23, ss[4])  # Vertical carved riser of Step 2
    c.put(16, 23, ss[2])        # Carved stone block seam
    c.hline(17, 19, 23, ss[3])
    c.put(20, 23, ss[1])        # Carved stone block seam
    c.hline(21, 23, 23, ss[2])
    c.put(24, 23, ss[0])

    c.hline(13, 23, 24, ss[1])  # Deep undercut shadow beneath Step 2
    c.put(24, 24, ss[0])

    # Step 3 (Lower wing tier, stepping longest to x=24: x=14..24, y=25..27)
    c.put(13, 25, ss[1])
    c.hline(14, 18, 25, ss[5])  # Broad sunlit top ledge of Step 3
    c.hline(19, 24, 25, ss[4])
    c.put(25, 25, ss[0])

    c.put(13, 26, ss[1])
    c.hline(14, 17, 26, ss[3])  # Vertical carved riser of Step 3
    c.put(18, 26, ss[1])        # Carved stone block seam
    c.hline(19, 21, 26, ss[2])
    c.put(22, 26, ss[1])        # Carved stone block seam
    c.hline(23, 24, 26, ss[2])
    c.put(25, 26, ss[0])

    # Bold stepped relief shadow cast onto lower egg belly (y=27)
    c.hline(14, 18, 27, ss[1])
    c.hline(19, 24, 27, ss[0])

    # Subtle weathered sandstone grain speckles
    c.put(9, 24, ss[3])
    c.put(11, 26, ss[2])
    c.put(15, 16, ss[6])

    return c.img


def draw_single_pita(c: PixelCanvas, y_top: int) -> None:
    """Draws one upright round pita pocket centered at x=15.5 with its split top
    showing a crisp dark crescent pocket interior."""
    cha = PAL["cha"]
    cream = PAL["cream"]

    cx = 15.5
    cy = y_top + 6.8
    rx, ry = 9.6, 6.9

    mask: set[tuple[int, int]] = set()
    for y in range(y_top, y_top + 14):
        for x in range(6, 26):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                mask.add((x, y))

    edge = outline_mask(mask, 32, 32)

    for (x, y) in mask:
        if (x, y) in edge:
            c.put(x, y, cha[0])
            continue
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        light = nx * (-0.48) + ny * (-0.56) + nz * 0.67
        if light > 0.56:
            col = cha[7]
        elif light > 0.25:
            col = cha[6]
        elif light > -0.08:
            col = cha[5]
        else:
            col = cha[4]
        c.put(x, y, col)

    # Split top rim + unmistakable dark crescent pocket opening (y_top+1 .. y_top+4)
    # Upper back crust arch above the dark crescent
    c.hline(12, 16, y_top + 1, cream[5])
    c.hline(17, 19, y_top + 1, cha[7])
    c.hline(10, 11, y_top + 2, cream[5])
    c.hline(20, 21, y_top + 2, cha[6])

    # Dark crescent interior of split pita pocket:
    # Wide arched center tapering down into left & right crescent horns
    c.hline(12, 19, y_top + 2, cha[0])
    c.hline(10, 21, y_top + 3, cha[0])
    c.put(11, y_top + 2, cha[2])
    c.put(20, y_top + 2, cha[2])
    # Inner shadow transition along back wall of pocket
    c.hline(13, 18, y_top + 2, cha[1])
    c.hline(12, 19, y_top + 3, cha[0])
    # Downward-curving dark crescent horns framing the puffed front lip
    c.hline(10, 11, y_top + 4, cha[0])
    c.hline(20, 21, y_top + 4, cha[0])
    c.put(9, y_top + 4, cha[2])
    c.put(22, y_top + 4, cha[2])

    # Sunlit puffed front crust lip curving directly beneath the dark crescent
    c.hline(12, 16, y_top + 4, cream[5])
    c.hline(17, 19, y_top + 4, cha[7])
    c.hline(11, 15, y_top + 5, cha[7])
    c.hline(16, 20, y_top + 5, cha[6])

    # Baked pita blister spots on visible golden crust
    c.put(9, y_top + 6, cha[5])
    c.put(14, y_top + 7, cha[5])
    c.put(18, y_top + 6, cha[4])
    c.put(21, y_top + 7, cha[3])


def draw_oasis_bread_pocket_rack() -> Image.Image:
    """32x32: Three round pita pockets standing upright in a low turquoise rack,
    each split top showing a dark crescent above the scalloped front rail."""
    c = PixelCanvas(32, 32)
    teal = PAL["teal"]
    cha = PAL["cha"]
    soil = PAL["soil"]

    # 1. Ground contact shadow under low rack
    c.hline(4, 27, 29, soil[0])
    c.hline(6, 25, 30, soil[1])
    c.put(3, 28, soil[1])
    c.put(28, 28, soil[1])

    # 2. Rear corner posts of low turquoise rack (3/4 top-down depth)
    # Left back post (x=3..6, y=10..15)
    c.hline(4, 6, 10, teal[0])
    c.put(3, 11, teal[0])
    c.hline(4, 5, 11, teal[5])
    c.put(6, 11, teal[0])
    for y in range(12, 16):
        c.put(3, y, teal[0])
        c.put(4, y, teal[4])
        c.put(5, y, teal[3])

    # Right back post (x=25..28, y=10..15)
    c.hline(25, 27, 10, teal[0])
    c.put(25, 11, teal[0])
    c.hline(26, 27, 11, teal[4])
    c.put(28, 11, teal[0])
    for y in range(12, 16):
        c.put(26, y, teal[3])
        c.put(27, y, teal[2])
        c.put(28, y, teal[0])

    # 3. Three upright round pita pockets stepping front-to-back in 3/4 view,
    #    with turquoise rack divider tabs slotting cleanly between them.
    # Back round pita pocket (y_top = 2 -> dark crescent at y=4..6)
    draw_single_pita(c, 2)

    # Rear turquoise divider tabs between Pita 1 and Pita 2 (y=12..14)
    c.hline(4, 6, 12, teal[0])
    c.hline(4, 6, 13, teal[4])
    c.put(7, 13, teal[0])
    c.hline(25, 27, 12, teal[0])
    c.hline(25, 27, 13, teal[3])
    c.put(24, 13, teal[0])

    # Middle round pita pocket (y_top = 8 -> dark crescent at y=10..12)
    draw_single_pita(c, 8)

    # Middle turquoise divider tabs between Pita 2 and Pita 3 (y=16..18)
    c.hline(4, 6, 16, teal[0])
    c.hline(4, 6, 17, teal[5])
    c.put(7, 17, teal[0])
    c.hline(25, 27, 16, teal[0])
    c.hline(25, 27, 17, teal[3])
    c.put(24, 17, teal[0])

    # Front round pita pocket (y_top = 14 -> dark crescent at y=16..18, above front rail!)
    draw_single_pita(c, 14)
    # Extra toasted blister texture on front pita's exposed round face (y=19..22)
    c.put(11, 20, cha[5])
    c.put(12, 20, cha[4])
    c.put(16, 21, cha[5])
    c.put(20, 20, cha[4])

    # 4. Low turquoise rack 3/4 side walls stepping forward to front rail (y=14..21)
    for y in range(14, 21):
        # Left side wall (x=2..5)
        x_in = 5
        c.put(2, y, teal[0])
        c.put(3, y, teal[5] if y <= 17 else teal[4])  # Sloped 3/4 top edge of side rail
        c.put(4, y, teal[3])
        c.put(x_in, y, teal[0])

        # Right side wall (x=26..29)
        c.put(26, y, teal[0])
        c.put(27, y, teal[4] if y <= 17 else teal[3])  # Sloped 3/4 top edge of side rail
        c.put(28, y, teal[2])
        c.put(29, y, teal[0])

    # 5. Scalloped turquoise front rail (x=2..29, y=20..28)
    # Three distinct rounded scallops across the front rail cradling the pockets
    def rail_top_y(x: int) -> int:
        if x in (3, 4, 5, 11, 12, 19, 20, 26, 27, 28):
            return 20  # Scallop peaks & corner posts
        if x in (6, 10, 13, 18, 21, 25):
            return 21  # Scallop curved slopes
        return 22      # Three scallop valleys: x=7..9, x=14..17, x=22..24

    for x in range(2, 30):
        if x in (2, 29):
            c.vline(x, 20, 27, teal[0])
            continue

        yt = rail_top_y(x)
        # Crisp dark-teal outline along scalloped wave top
        c.put(x, yt, teal[0])
        # 3/4 sunlit top bevel following the scalloped wave
        c.put(x, yt + 1, teal[5] if x < 19 else teal[4])

        # Vertical turquoise front face below the scalloped rim
        for y in range(yt + 2, 27):
            if y == 25 and 5 <= x <= 26:
                # Subtle inset horizontal ceramic groove along lower rail
                col = teal[1]
            elif x < 11:
                col = teal[3] if y <= 24 else teal[2]
            elif x < 21:
                col = teal[3] if y <= 23 else teal[2]
            else:
                col = teal[2] if y <= 24 else teal[1]
            c.put(x, y, col)

        # Decorative glazed turquoise relief beads under the two inner scallop peaks
        if x in (11, 12) and 22 <= 23:
            c.put(x, 23, teal[4])
        if x in (19, 20):
            c.put(x, 23, teal[4])

        # Bottom outline & low corner feet (feet at x=3..7 and x=24..28)
        if 3 <= x <= 7:
            c.put(x, 27, teal[2] if x <= 5 else teal[1])
            c.put(x, 28, teal[0])
        elif 24 <= x <= 28:
            c.put(x, 27, teal[1])
            c.put(x, 28, teal[0])
        else:
            c.put(x, 27, teal[0])

    # Close inner vertical outlines of the two corner feet
    c.put(8, 28, soil[0])
    c.put(23, 28, soil[0])
    c.put(2, 28, TRANSPARENT)
    c.put(29, 28, TRANSPARENT)
    c.put(3, 27, teal[0])
    c.put(28, 27, teal[0])
    c.put(7, 27, teal[0])
    c.put(24, 27, teal[0])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-melon-cradle", (32, 32), draw_desert_melon_cradle()),
        ("fa-dune-ostrich-statue", (32, 48), draw_dune_ostrich_statue()),
        ("fa-oasis-bread-pocket-rack", (32, 32), draw_oasis_bread_pocket_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()