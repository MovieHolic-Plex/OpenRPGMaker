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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.set(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.set(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            for x in range(min(x1, x2), max(x1, x2) + 1):
                self.set(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=col)

    def line(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x2 - x1)
        dy = -abs(y2 - y1)
        sx = 1 if x1 < x2 else -1
        sy = 1 if y1 < y2 else -1
        err = dx + dy
        x, y = x1, y1
        while True:
            self.set(x, y, col)
            if x == x2 and y == y2:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy


def build_bedroll_carry_wheel() -> Image.Image:
    c = Canvas(32, 32)
    cha = PAL["cha"]
    yel = PAL["yellow"]
    red = PAL["red"]
    kin = PAL["kinari"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow under shield & bedroll
    for y in range(26, 31):
        for x in range(4, 29):
            dx = (x - 16.5) / 12.0
            dy = (y - 28.2) / 2.2
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                c.set(x, y, kuro[0] if d2 < 0.58 else asph[1])

    # 2. Bronze shield 3D lower/right rim thickness (tilted 3/4 view leaning back)
    bcx, bcy, rx, ry = 15.8, 12.8, 11.4, 10.0
    back_mask: set[tuple[int, int]] = set()
    for y in range(1, 26):
        for x in range(2, 30):
            d = math.hypot((x - bcx) / rx, (y - bcy) / ry)
            if d <= 1.0:
                back_mask.add((x, y))

    for x, y in back_mask:
        is_edge = any((x + dx, y + dy) not in back_mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge:
            c.set(x, y, cha[0])
        else:
            c.set(x, y, cha[2] if x > 18 else cha[3])

    # 3. Main tilted bronze shield face & raised outer rim
    fcx, fcy = 15.0, 11.4
    face_mask: set[tuple[int, int]] = set()
    for y in range(1, 24):
        for x in range(2, 29):
            d = math.hypot((x - fcx) / rx, (y - fcy) / ry)
            if d <= 1.0:
                face_mask.add((x, y))

    for x, y in face_mask:
        nx = (x - fcx) / rx
        ny = (y - fcy) / ry
        d = math.hypot(nx, ny)
        light = -0.65 * nx - 0.76 * ny

        is_edge = any((x + dx, y + dy) not in face_mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge:
            c.set(x, y, yel[0] if light > 0.35 else cha[0])
            continue

        if d > 0.76:
            # Raised bronze rim bevel
            if light > 0.68:
                col = yel[5]
            elif light > 0.35:
                col = yel[4]
            elif light > 0.0:
                col = yel[3]
            elif light > -0.4:
                col = cha[5]
            else:
                col = yel[1]
            c.set(x, y, col)
        elif d > 0.68:
            # Recessed inner rim groove step
            if light > 0.15:
                c.set(x, y, cha[2])
            elif light > -0.25:
                c.set(x, y, yel[1])
            else:
                c.set(x, y, yel[3])
        else:
            # Hammered bronze dish with diagonal metallic sheen
            sheen = abs(nx * 0.72 - ny * 0.68)
            if sheen < 0.14 and light > -0.15:
                col = yel[4]
            elif sheen < 0.26 and light > -0.25:
                col = cha[6]
            elif light > 0.42:
                col = yel[3]
            elif light > 0.10:
                col = cha[6]
            elif light > -0.25:
                col = cha[5]
            elif light > -0.55:
                col = cha[4]
            else:
                col = cha[3]
            c.set(x, y, col)

    # Subtle battle nicks on exposed shield face
    c.set(9, 9, cha[2])
    c.set(9, 10, yel[4])
    c.set(20, 8, cha[2])
    c.set(20, 9, yel[4])

    # Rim rivets along exposed arc
    for deg in (-162, -128, -90, -52, -18, 15, 168):
        rad = math.radians(deg)
        rx_pt = int(round(fcx + math.cos(rad) * rx * 0.84))
        ry_pt = int(round(fcy + math.sin(rad) * ry * 0.84))
        c.set(rx_pt, ry_pt, yel[5])
        if (rx_pt + 1, ry_pt + 1) in face_mask:
            c.set(rx_pt + 1, ry_pt + 1, cha[2])

    # 4. Central bronze boss (fully exposed in upper-middle of tilted shield)
    boss_cx, boss_cy, brx, bry = 14.8, 10.3, 4.0, 3.5
    boss_mask: set[tuple[int, int]] = set()
    for y in range(6, 15):
        for x in range(10, 20):
            d = math.hypot((x - boss_cx) / brx, (y - boss_cy) / bry)
            if d <= 1.0:
                boss_mask.add((x, y))

    for x, y in boss_mask:
        d = math.hypot((x - boss_cx) / brx, (y - boss_cy) / bry)
        is_edge = any((x + dx, y + dy) not in boss_mask for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge:
            c.set(x, y, cha[1])
        else:
            hd = math.hypot(x - 13.5, y - 9.2)
            if hd < 1.15:
                c.set(x, y, cream[6])
            elif hd < 2.0:
                c.set(x, y, yel[5])
            elif hd < 2.9:
                c.set(x, y, yel[4])
            elif hd < 3.9:
                c.set(x, y, yel[3])
            elif x + y > 28:
                c.set(x, y, cha[5])  # subtle reflected bounce light
            else:
                c.set(x, y, yel[1])

    # Boss flange mounting studs
    for sx, sy in ((11, 10), (18, 10), (15, 7), (15, 13)):
        c.set(sx, sy, yel[4])

    # 5. Tightly rolled red blanket strapped across lower edge of shield
    roll_mask: dict[tuple[int, int], tuple[float, float]] = {}
    for x in range(4, 25):
        cy = 21.3 + (x - 6) * (1.7 / 18.0)
        ry_loc = 4.2
        if x < 6:
            # Rounded closed left end of roll
            dx_cap = (6 - x) / 2.6
            if dx_cap >= 1.0:
                continue
            ry_loc *= math.sqrt(max(0.0, 1.0 - dx_cap * dx_cap))
        # Slight cinch where leather straps tighten around the blanket
        if x in (10, 17):
            ry_loc -= 0.45
        elif x in (9, 11, 16, 18):
            ry_loc -= 0.2
        for y in range(16, 29):
            dy = y - cy
            if abs(dy) <= ry_loc:
                roll_mask[(x, y)] = (dy, max(ry_loc, 0.1))

    # Occlusion shadow cast by bedroll onto lower shield face
    for x, y in roll_mask:
        if (x, y - 1) not in roll_mask and (x, y - 1) in face_mask:
            c.set(x, y - 1, cha[0])

    for (x, y), (dy, ry_loc) in roll_mask.items():
        is_edge = any((x + dx, y + dy_n) not in roll_mask for dx, dy_n in ((1, 0), (-1, 0), (0, 1), (0, -1)))
        if is_edge and x < 23:
            c.set(x, y, red[0])
            continue
        ndy = dy / ry_loc
        # Diagonal woven wool fold texture
        fold = ((x + y) % 5 == 0) and (x not in (9, 10, 11, 16, 17, 18))
        if ndy < -0.68:
            col = red[4]
        elif ndy < -0.28:
            col = red[5] if (not fold and x in (6, 7, 8, 12, 13, 14, 15, 19, 20, 21)) else red[4]
        elif ndy < 0.25:
            col = red[2] if fold else red[3]
        elif ndy < 0.68:
            col = red[2]
        else:
            col = red[1]
        c.set(x, y, col)

    # 6. Leather straps cinching the roll and hooking onto the lower shield
    for sx in (10, 17):
        cy = 21.3 + (sx - 6) * (1.7 / 18.0)
        y_top = int(round(cy - 3.8))
        y_bot = int(round(cy + 3.8))

        # Anchor tab & bronze D-ring riveted to shield face above roll
        c.set(sx, y_top - 2, cha[0])
        c.set(sx + 1, y_top - 2, yel[4])
        c.set(sx - 1, y_top - 1, dwood[0])
        c.set(sx, y_top - 1, wood[4])
        c.set(sx + 1, y_top - 1, dwood[0])

        for y in range(y_top, y_bot + 1):
            c.set(sx - 1, y, dwood[0])
            c.set(sx + 1, y, dwood[0])
            if y == y_top:
                c.set(sx, y, wood[5])
            elif y < int(cy):
                c.set(sx, y, wood[4])
            elif y in (int(cy), int(cy) + 1):
                # Iron/steel buckle on front of strap
                c.set(sx - 1, y, steel[1])
                c.set(sx, y, steel[5] if y == int(cy) else steel[3])
                c.set(sx + 1, y, steel[0])
            elif y < y_bot:
                c.set(sx, y, wood[2])
            else:
                c.set(sx, y, dwood[0])

    # 7. Exposed spiral cloth end on right side of roll (centered at 24, 23)
    spiral_grid = [
        "..OOOOO..",
        ".OCCCCCO.",
        "OCLSSSCCO",
        "OCSCCCSCO",
        "OCSCSSSCO",
        "OCSCCCCCO",
        "OC.SSSSO.",
        ".OCCCCCO.",
        "..OOOOO..",
    ]
    scx, scy = 24, 23
    for gy, row in enumerate(spiral_grid):
        for gx, ch in enumerate(row):
            if ch == ".":
                continue
            px_x = scx + (gx - 4)
            px_y = scy + (gy - 4)
            if ch == "O":
                c.set(px_x, px_y, red[0])
            elif ch == "S":
                # Dark spiral crease between rolled blanket layers
                c.set(px_x, px_y, red[1] if (gx == 4 and gy == 4) else red[0])
            elif ch == "L":
                c.set(px_x, px_y, kin[3])
            else:
                # Top-left to bottom-right lighting across exposed cloth end
                l_val = (4 - gx) + (4 - gy)
                if l_val >= 3:
                    c.set(px_x, px_y, red[5])
                elif l_val >= 1:
                    c.set(px_x, px_y, red[4])
                elif l_val >= -1:
                    c.set(px_x, px_y, red[3])
                else:
                    c.set(px_x, px_y, red[2])

    return c.img


def build_cavern_chanterelle_stool() -> Image.Image:
    c = Canvas(32, 32)
    stone = PAL["stone"]
    conc = PAL["concrete"]
    cream = PAL["cream"]
    white = PAL["white"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    pave = PAL["pavement"]

    # 1. Ground contact shadows under the three tripod feet & stool center
    for y in range(25, 31):
        for x in range(4, 28):
            # Soft ambient shadow connecting tripod footprint
            d_amb = math.hypot((x - 15.5) / 10.5, (y - 27.2) / 2.3)
            if d_amb <= 1.0:
                c.set(x, y, pave[0])
    # Deeper core contact shadows directly under each foot
    for fx1, fx2, fy in ((4, 9, 26), (22, 27, 26), (13, 19, 29)):
        c.hline(fx1, fx2, fy, kuro[0])
        c.hline(fx1 + 1, fx2 - 1, fy + 1, kuro[0])

    # Helper to draw a squat forged-iron leg with material outline
    def draw_iron_leg(pts: list[tuple[int, int]], shade_shift: int = 0) -> None:
        leg_canvas = Canvas(32, 32)
        leg_canvas.poly(pts, steel[2])
        mask = {
            (x, y)
            for y in range(32)
            for x in range(32)
            if leg_canvas.get(x, y)[3] == 255
        }
        for y in range(32):
            row_xs = sorted(x for (x, yy) in mask if yy == y)
            if not row_xs:
                continue
            xmin, xmax = row_xs[0], row_xs[-1]
            for x in row_xs:
                is_edge = any(
                    (x + dx, y + dy) not in mask
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
                )
                if is_edge:
                    c.set(x, y, kuro[0])
                else:
                    span = max(1, xmax - xmin - 1)
                    rel = (x - (xmin + 1)) / span
                    if rel < 0.35:
                        col = steel[4 - shade_shift]
                    elif rel < 0.7:
                        col = steel[2] if shade_shift == 0 else kuro[3]
                    else:
                        col = kuro[2] if shade_shift == 0 else kuro[1]
                    c.set(x, y, col)

    # 2. Central forged-iron mounting ring under stone base
    c.rect(10, 19, 21, 21, kuro[0])
    c.rect(11, 20, 20, 20, kuro[2])
    c.set(12, 20, steel[3])

    # Left squat leg (x=4..9, y=18..26)
    draw_iron_leg([(8, 18), (11, 19), (9, 26), (4, 26), (4, 24), (6, 23)], shade_shift=0)
    c.set(7, 21, steel[5])
    c.set(5, 25, steel[5])

    # Right squat leg (x=22..27, y=18..26)
    draw_iron_leg([(20, 19), (23, 18), (25, 23), (27, 24), (27, 26), (22, 26)], shade_shift=1)
    c.set(23, 21, steel[3])
    c.set(23, 25, steel[3])

    # Front-center squat leg (x=13..19, y=20..29)
    draw_iron_leg([(14, 20), (18, 20), (19, 27), (19, 29), (13, 29), (13, 27)], shade_shift=0)
    c.set(15, 22, steel[5])
    c.set(14, 28, steel[5])

    # 3. Scalloped limestone chanterelle cap geometry
    cx, cy, rx, ry = 15.5, 8.6, 13.3, 5.6

    # Chip profile along front-left/center edge (x=8..17)
    chip_indent = {9: 1, 10: 2, 11: 2, 12: 3, 13: 2, 14: 2, 15: 2, 16: 1, 17: 1}

    top_mask: set[tuple[int, int]] = set()
    for y in range(2, 17):
        for x in range(2, 30):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            theta = math.atan2(ny, nx)
            # 7 rounded chanterelle scallops around perimeter
            scallop = 1.0 + 0.085 * math.cos(7.0 * theta - 0.35)
            if math.hypot(nx, ny) <= scallop:
                top_mask.add((x, y))

    # Carve jagged chip out of front rim of top_mask
    for x, indent in chip_indent.items():
        col_ys = sorted(y for (xx, y) in top_mask if xx == x)
        if col_ys:
            ymax = col_ys[-1]
            for cut_y in range(ymax - indent + 1, ymax + 1):
                top_mask.discard((x, cut_y))

    # Determine underside tapering trumpet silhouette below top cap
    under_mask: set[tuple[int, int]] = set()
    for x in range(3, 29):
        col_ys = [y for (xx, y) in top_mask if xx == x]
        if not col_ys:
            continue
        y_rim = max(col_ys)
        # Taper downward like a chanterelle funnel into central stem collar (x=10..21, y=19)
        dist_from_stem = abs(x - 15.5) / 13.0
        flare = int(round(5.8 * (1.0 - dist_from_stem ** 1.35)))
        # Slight scalloped underside wave + 1px chip bite on bottom lip
        y_bot = min(19, y_rim + max(2, flare))
        if x in (11, 12, 13, 14):
            y_bot = max(y_rim + 3, y_bot - 1)
        for y in range(y_rim + 1, y_bot + 1):
            under_mask.add((x, y))

    full_cap = top_mask | under_mask

    # 4. Render cap underside & chipped front edge with pale radial grooves
    groove_rays = [
        (9, 13),
        (11, 12),
        (13, 12),
        (15, 12),
        (17, 13),
    ]
    groove_pixels: set[tuple[int, int]] = set()
    temp_g = Canvas(32, 32)
    for gx_top, gy_top in groove_rays:
        temp_g.line(gx_top, gy_top, int(round(15.0 + (gx_top - 13.0) * 0.45)), 19, stone[2])
    for y in range(11, 20):
        for x in range(8, 19):
            if temp_g.get(x, y)[3] == 255:
                groove_pixels.add((x, y))

    for x, y in under_mask:
        is_outer = any(
            (x + dx, y + dy) not in full_cap
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        in_chip = 9 <= x <= 17
        if is_outer:
            # Dark limestone outline around outer silhouette; slightly crisper fracture lip on chip
            c.set(x, y, stone[1] if (in_chip and y < 18) else stone[0])
            continue

        if in_chip:
            # Exposed pale inner limestone with crisp radial gill grooves
            if (x, y) in groove_pixels:
                c.set(x, y, stone[2] if y < 17 else stone[1])
            elif (x - 1, y) in groove_pixels:
                c.set(x, y, white[6] if x < 15 else cream[6])
            else:
                c.set(x, y, cream[5] if x <= 14 else cream[4])
        else:
            # Weathered intact limestone underside with faint decurrent chanterelle ribs
            rib = ((x + (y // 2)) % 3 == 0)
            if x < 9:
                c.set(x, y, stone[2] if rib else stone[4])
            elif x < 22:
                c.set(x, y, stone[1] if rib else stone[3])
            else:
                c.set(x, y, stone[1] if rib else stone[2])

    # 5. Render broad scalloped limestone mushroom cap seat (top plane ~43% of height)
    for x, y in top_mask:
        is_outer = any(
            (x + dx, y + dy) not in full_cap
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        borders_under = (x, y + 1) in under_mask
        if is_outer:
            c.set(x, y, stone[0])
            continue

        if borders_under:
            # Sharp fractured edge above chipped zone vs rounded lit rim on intact lobes
            if 9 <= x <= 17:
                c.set(x, y, stone[2])
            elif x < 18:
                c.set(x, y, conc[6])
            else:
                c.set(x, y, stone[5])
            continue

        # Concave chanterelle funnel depression in center of limestone seat
        dnx = (x - 15.5) / 6.8
        dny = (y - 8.4) / 2.7
        d_bowl = math.hypot(dnx, dny)
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        light = -0.65 * nx - 0.75 * ny

        if d_bowl < 1.0:
            # Inverted concave bowl shading: left inner slope shaded, right inner slope lit
            bowl_l = 0.65 * dnx + 0.45 * dny
            if d_bowl < 0.38:
                col = stone[3]
            elif bowl_l < -0.2:
                col = stone[3]
            elif bowl_l < 0.25:
                col = stone[4]
            else:
                col = stone[5]
        else:
            if light > 0.38:
                col = conc[6]
            elif light > 0.05:
                col = stone[6]
            elif light > -0.35:
                col = stone[5]
            else:
                col = stone[4]
        c.set(x, y, col)

    # Subtle pitted limestone speckles on top plane
    for px_x, px_y in ((7, 6), (21, 6), (24, 9), (6, 10)):
        if (px_x, px_y) in top_mask:
            c.set(px_x, px_y, stone[3])
            if (px_x + 1, px_y) in top_mask:
                c.set(px_x + 1, px_y, conc[6])

    return c.img


def build_miners_candle_sled() -> Image.Image:
    c = Canvas(32, 16)
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    asph = PAL["asphalt"]
    yel = PAL["yellow"]
    ora = PAL["orange"]
    cream = PAL["cream"]
    dwood = PAL["darkwood"]

    # 1. Ground contact shadow under low sled runners (y=14..15)
    c.hline(2, 25, 15, asph[1])
    c.hline(3, 23, 15, kuro[0])
    c.hline(5, 24, 14, asph[0])

    # 2. Far-side iron runner (rear peek + upturned front scroll for 3/4 depth)
    c.hline(4, 7, 9, kuro[0])
    c.set(5, 8, steel[1])
    far_scroll = [
        (25, 9, steel[2]), (26, 9, kuro[0]),
        (26, 8, steel[2]), (27, 8, steel[2]), (28, 8, kuro[0]),
        (28, 7, steel[3]), (29, 7, kuro[0]),
        (29, 6, steel[3]), (30, 6, kuro[0]),
        (29, 5, steel[4]), (30, 5, kuro[0]),
        (28, 4, kuro[0]), (29, 4, kuro[0]),
        (27, 5, kuro[0]), (28, 5, steel[4]),
    ]
    for sx, sy, scol in far_scroll:
        c.set(sx, sy, scol)

    # 3. Low iron sled deck in 3/4 top-down parallelogram
    deck_pts = [(5, 7), (25, 8), (22, 11), (2, 10)]
    deck_canvas = Canvas(32, 16)
    deck_canvas.poly(deck_pts, steel[2])
    deck_mask = {
        (x, y)
        for y in range(16)
        for x in range(32)
        if deck_canvas.get(x, y)[3] == 255
    }
    for x, y in deck_mask:
        is_edge = any(
            (x + dx, y + dy) not in deck_mask
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_edge:
            c.set(x, y, kuro[0])
        else:
            c.set(x, y, steel[3] if x < 9 else steel[2])

    # Exposed rear iron details (rivets & top-left edge highlight)
    c.set(5, 8, steel[4])
    c.set(6, 8, steel[4])
    c.set(4, 9, steel[5])  # iron rivet on exposed rear deck
    # 1px near-side iron deck lip thickness
    for x in range(2, 23):
        y_lip = 11 if x < 12 else 12
        c.set(x, y_lip, kuro[0])

    # Front crossbar linking upturned runners
    c.line(25, 10, 28, 7, steel[1])

    # 4. Squat iron struts & near-side runner with upturned front curl
    for st_x in (4, 12, 20):
        c.vline(st_x, 11, 13, kuro[0])
        c.vline(st_x + 1, 11, 13, steel[2])
        c.vline(st_x + 2, 12, 13, kuro[0])

    # Flat near runner blade along bottom (y=14)
    c.set(1, 13, kuro[0])
    c.set(2, 13, steel[3])
    c.hline(2, 22, 14, steel[3])
    for rx_hl in (3, 4, 8, 9, 15, 16):
        c.set(rx_hl, 14, steel[4])

    # 5. Thick melted yellow wax engulfing deck & dripping over the front
    wax_deck_pts = [(8, 7), (25, 8), (22, 11), (7, 11), (6, 9)]
    wax_canvas = Canvas(32, 16)
    wax_canvas.poly(wax_deck_pts, yel[3])

    # Side overflow drips over near rail
    for wx, wy1, wy2 in ((11, 10, 12), (16, 10, 13), (17, 10, 12)):
        wax_canvas.vline(wx, wy1, wy2, yel[3])

    # Prominent wax drips cascading over the angled front edge of the deck
    front_drips = [
        (22, 10, 13),
        (23, 10, 14),
        (24, 9, 14),
        (25, 8, 12),
    ]
    for wx, wy1, wy2 in front_drips:
        wax_canvas.vline(wx, wy1, wy2, yel[3])

    wax_mask = {
        (x, y)
        for y in range(16)
        for x in range(32)
        if wax_canvas.get(x, y)[3] == 255
    }
    for x, y in wax_mask:
        is_edge = any(
            (x + dx, y + dy) not in wax_mask
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))
        )
        if is_edge:
            c.set(x, y, yel[0])
            continue
        # Layered molten puddles & bright drip beads
        d_candle = math.hypot((x - 13.5) / 5.5, (y - 9.0) / 1.8)
        if x >= 22 and y >= 10:
            # Front hanging drips lit from top-left
            c.set(x, y, yel[4] if x <= 23 else yel[3])
        elif d_candle < 1.15:
            c.set(x, y, yel[5] if x < 15 else yel[4])
        elif (x + y) % 3 == 0:
            c.set(x, y, yel[4])
        else:
            c.set(x, y, yel[3] if y <= 9 else yel[2])

    # Extra crisp highlights on front wax drips
    c.set(22, 12, yel[4])
    c.set(23, 11, yel[5])
    c.set(23, 12, yel[4])
    c.set(24, 11, yel[4])
    c.set(24, 13, yel[2])

    # Draw near upturned runner front scroll in foreground (x=22..28, y=7..14)
    near_scroll = [
        (22, 14, steel[3]), (23, 14, kuro[0]),
        (23, 13, steel[3]), (24, 13, steel[3]), (25, 13, kuro[0]),
        (25, 12, steel[3]), (26, 12, kuro[0]),
        (26, 11, steel[4]), (27, 11, kuro[0]),
        (26, 10, steel[4]), (27, 10, kuro[0]),
        (27, 9, steel[4]), (28, 9, kuro[0]),
        (27, 8, steel[5]), (28, 8, kuro[0]),
        (26, 7, kuro[0]), (27, 7, kuro[0]),
        (25, 8, kuro[0]), (26, 8, steel[5]), (25, 9, kuro[0]),
    ]
    for sx, sy, scol in near_scroll:
        c.set(sx, sy, scol)

    # 6. Single fat yellow candle (9px wide: x=9..17, y=3..9)
    for y in range(4, 10):
        for x in range(9, 18):
            if y == 4 and x in (9, 17):
                continue
            if x in (9, 17) and y <= 8:
                c.set(x, y, yel[0])
            elif y == 9 and x in (9, 17):
                # Smooth flared base merging into engulfed deck wax
                c.set(x, y, yel[4] if x == 9 else yel[2])
            else:
                if x == 10:
                    col = yel[4]
                elif x in (11, 12):
                    col = yel[5]
                elif x in (13, 14):
                    col = yel[4]
                elif x == 15:
                    col = yel[3]
                else:
                    col = yel[2] if y < 7 else yel[1]
                c.set(x, y, col)

    # Candle 3/4 top ellipse rim & concave melted wax basin (y=3..5)
    c.hline(11, 15, 3, yel[0])
    c.set(10, 4, yel[0])
    c.set(16, 4, yel[0])
    c.set(11, 4, yel[5])
    c.set(12, 4, ora[4])
    c.set(13, 4, ora[4])
    c.set(14, 4, yel[4])
    c.set(15, 4, yel[3])
    c.hline(11, 13, 5, yel[5])
    c.hline(14, 15, 5, yel[4])

    # Thick wax drip ridge down front of fat candle
    c.vline(12, 6, 8, yel[5])
    c.set(13, 8, yel[3])

    # Charred wick & glowing candle flame (y=0..3)
    c.set(13, 3, dwood[0])
    c.set(13, 0, ora[2])
    c.set(12, 1, ora[3])
    c.set(13, 1, yel[5])
    c.set(14, 1, ora[2])
    c.set(12, 2, ora[3])
    c.set(13, 2, cream[6])
    c.set(14, 2, ora[4])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bedroll-carry-wheel", (32, 32), build_bedroll_carry_wheel()),
        ("fa-cavern-chanterelle-stool", (32, 32), build_cavern_chanterelle_stool()),
        ("fa-miners-candle-sled", (32, 16), build_miners_candle_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()