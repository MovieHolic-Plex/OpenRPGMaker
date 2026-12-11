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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


class PixelLayer:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[tuple[int, int, int, int] | None]] = [
            [None for _ in range(w)] for _ in range(h)
        ]

    def set(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int] | None:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return None

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, col)

    def outline_inner(self, outline_col: tuple[int, int, int, int]) -> None:
        border: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.px[y][x] is not None:
                    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                        nx, ny = x + dx, y + dy
                        if not (0 <= nx < self.w and 0 <= ny < self.h) or self.px[ny][nx] is None:
                            border.append((x, y))
                            break
        for x, y in border:
            self.px[y][x] = outline_col

    def merge_onto(self, dest: "PixelLayer") -> None:
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    dest.set(x, y, c)

    def render_image(self) -> Image.Image:
        img = Image.new("RGBA", (self.w, self.h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        for y in range(self.h):
            for x in range(self.w):
                c = self.px[y][x]
                if c is not None:
                    draw.point((x, y), fill=c)
        return img


def draw_contact_shadow(
    canvas: PixelLayer, cx: float, cy: float, rx: float, ry: float
) -> None:
    c_outer = RAMPS["pavement"][0]
    c_inner = RAMPS["asphalt"][0]
    for y in range(int(cy - ry - 2), int(cy + ry + 3)):
        for x in range(int(cx - rx - 2), int(cx + rx + 3)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.58:
                canvas.set(x, y, c_inner)
            elif d <= 1.0:
                canvas.set(x, y, c_outer)


def sample_quad_bezier(
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    steps: int = 80,
) -> list[tuple[float, float, float]]:
    pts: list[tuple[float, float, float]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y, t))
    return pts


def draw_broad_leaf(
    dest: PixelLayer,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    max_hw: float,
    ramp: list[tuple[int, int, int, int]],
    bias: float = 0.0,
) -> None:
    layer = PixelLayer(dest.w, dest.h)
    curve = sample_quad_bezier(p0, p1, p2, 90)
    for y in range(dest.h):
        for x in range(dest.w):
            best_d = 999.0
            best_t = 0.0
            best_side = 0.0
            best_idx = 0
            for idx, (cx, cy, t) in enumerate(curve):
                d = math.hypot(x - cx, y - cy)
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_idx = idx
            hw = max_hw * (math.sin(math.pi * (best_t ** 0.78)) ** 0.82)
            if best_t < 0.08:
                hw = max(hw, max_hw * 0.42)
            if best_d <= hw and hw > 0.35:
                i0 = max(0, best_idx - 1)
                i1 = min(len(curve) - 1, best_idx + 1)
                tx = curve[i1][0] - curve[i0][0]
                ty = curve[i1][1] - curve[i0][1]
                tlen = max(1e-5, math.hypot(tx, ty))
                tx /= tlen
                ty /= tlen
                vx = x - curve[best_idx][0]
                vy = y - curve[best_idx][1]
                # Normal pointing generally top-left vs bottom-right
                nx, ny = -ty, tx
                if nx * (-0.7) + ny * (-0.7) < 0:
                    nx, ny = -nx, -ny
                best_side = (vx * nx + vy * ny) / max(0.5, hw)
                light = 0.52 + 0.38 * best_side - 0.14 * best_t + bias
                if abs(best_side) < 0.18 and 0.14 < best_t < 0.86:
                    col = ramp[5] if bias >= 0 else ramp[2]
                elif light > 0.74:
                    col = ramp[6]
                elif light > 0.54:
                    col = ramp[5]
                elif light > 0.36:
                    col = ramp[4]
                elif light > 0.18:
                    col = ramp[3]
                else:
                    col = ramp[2]
                layer.set(x, y, col)
    layer.outline_inner(ramp[0])
    layer.merge_onto(dest)


def draw_furled_umbrella(
    dest: PixelLayer,
    bx: float,
    by: float,
    tx: float,
    ty: float,
    hook_dir: int,
    leaf_ramp: list[tuple[int, int, int, int]],
    wood_ramp: list[tuple[int, int, int, int]],
    wood_outline: tuple[int, int, int, int],
) -> None:
    # 1. Hooked wooden handle and shaft
    handle = PixelLayer(dest.w, dest.h)
    dx = tx - bx
    dy = ty - by
    slen = math.hypot(dx, dy)
    ux, uy = dx / slen, dy / slen

    shaft_len = 5.4
    sx_top = tx + ux * shaft_len
    sy_top = ty + uy * shaft_len
    hook_r = 2.4
    px_perp = -uy * hook_dir
    py_perp = ux * hook_dir
    hcx = sx_top + px_perp * hook_r
    hcy = sy_top + py_perp * hook_r

    pts: list[tuple[float, float]] = []
    for i in range(25):
        f = i / 24.0
        pts.append((tx + ux * shaft_len * f, ty + uy * shaft_len * f))

    start_ang = math.atan2(sy_top - hcy, sx_top - hcx)
    for i in range(36):
        f = i / 35.0
        ang = start_ang + hook_dir * (math.pi * 1.12 * f)
        pts.append((hcx + math.cos(ang) * hook_r, hcy + math.sin(ang) * hook_r))

    for y in range(dest.h):
        for x in range(dest.w):
            min_d = 999.0
            near_pt = (0.0, 0.0)
            for px, py in pts:
                d = math.hypot(x - px, y - py)
                if d < min_d:
                    min_d = d
                    near_pt = (px, py)
            if min_d <= 1.38:
                lx = x - near_pt[0]
                ly = y - near_pt[1]
                lit = -(lx * 0.7 + ly * 0.7)
                if min_d > 0.82:
                    handle.set(x, y, wood_outline)
                elif lit >= 0.05:
                    handle.set(x, y, wood_ramp[-1])
                else:
                    handle.set(x, y, wood_ramp[-3])
    handle.outline_inner(wood_outline)
    handle.merge_onto(dest)

    # 2. Furled pleated leaf canopy
    canopy = PixelLayer(dest.w, dest.h)
    straw = RAMPS["straw"]
    nx, ny = -uy, ux
    if nx > 0:
        nx, ny = -nx, -ny  # points left/top-left

    for y in range(dest.h):
        for x in range(dest.w):
            vx = x - bx
            vy = y - by
            proj = (vx * dx + vy * dy) / (slen * slen)
            if -0.02 <= proj <= 1.02:
                perp = vx * nx + vy * ny
                # Furled umbrella taper with pinched tie waist and flared leaf skirt
                waist = 1.0 - 0.22 * math.exp(-((proj - 0.52) / 0.12) ** 2)
                flare = 1.0 + 0.22 * math.exp(-((proj - 0.30) / 0.14) ** 2)
                taper = 0.55 + 0.52 * math.sin(math.pi * min(1.0, max(0.05, 1.0 - 0.55 * proj)))
                hw = 3.0 * waist * flare * taper
                # Scalloped furled leaf tips near skirt
                if 0.22 < proj < 0.35 and abs(abs(perp) - 1.2) < 0.7:
                    hw += 0.35
                if abs(perp) <= hw:
                    norm_p = perp / max(0.5, hw)  # +1 is left/top-left, -1 is right
                    if 0.47 <= proj <= 0.57:
                        # Straw tie strap
                        if norm_p > 0.25:
                            canopy.set(x, y, straw[5])
                        elif norm_p > -0.25:
                            canopy.set(x, y, straw[3])
                        else:
                            canopy.set(x, y, straw[1])
                    else:
                        # Pleated leaf folds
                        pleat = math.sin(norm_p * math.pi * 2.2)
                        shade = 0.50 + 0.36 * norm_p + 0.14 * pleat + 0.08 * proj
                        if abs(norm_p + 0.05) < 0.16:
                            col = leaf_ramp[1]  # deep furled leaf crease
                        elif shade > 0.76:
                            col = leaf_ramp[-1]
                        elif shade > 0.56:
                            col = leaf_ramp[-2]
                        elif shade > 0.36:
                            col = leaf_ramp[-3]
                        elif shade > 0.18:
                            col = leaf_ramp[2]
                        else:
                            col = leaf_ramp[1]
                        canopy.set(x, y, col)

    canopy.outline_inner(leaf_ramp[0])
    # Re-apply crisp tie strap accent inside outline
    for y in range(dest.h):
        for x in range(dest.w):
            vx, vy = x - bx, y - by
            proj = (vx * dx + vy * dy) / (slen * slen)
            perp = vx * nx + vy * ny
            if 0.49 <= proj <= 0.55 and abs(perp) <= 1.8:
                if abs(perp) >= 1.3:
                    canopy.set(x, y, straw[0])
                elif perp > 0:
                    canopy.set(x, y, straw[5])
                else:
                    canopy.set(x, y, straw[3])
    # Ferrule collar ring at top of canopy
    cx_col, cy_col = int(round(tx)), int(round(ty))
    canopy.set(cx_col, cy_col, straw[4])
    canopy.set(cx_col - 1, cy_col, straw[5])
    canopy.merge_onto(dest)


def build_tulip_umbrella_bin() -> Image.Image:
    w, h = 32, 48
    canvas = PixelLayer(w, h)
    foliage = RAMPS["foliage"]
    green = RAMPS["green"]
    pink = RAMPS["pink"]
    maple = RAMPS["maple"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    floorwood = RAMPS["floorwood"]

    # 1. Contact shadow
    draw_contact_shadow(canvas, 15.5, 43.2, 12.5, 3.0)

    # 2. Left & right broad green base leaves
    draw_broad_leaf(canvas, (13.5, 38.0), (7.0, 35.0), (2.0, 34.8), 4.7, foliage, bias=0.10)
    draw_broad_leaf(canvas, (17.5, 38.0), (24.0, 35.0), (29.0, 34.8), 4.7, foliage, bias=-0.08)

    # 3. Tulip back petals & hollow interior cup
    back_cup = PixelLayer(w, h)
    lobes = [(9.6, 19.8, 3.7, 5.2), (15.5, 19.2, 4.8, 5.4), (21.4, 19.8, 3.7, 5.2)]
    for y in range(13, 27):
        for x in range(5, 27):
            in_lobe = False
            for lcx, lcy, lrx, lry in lobes:
                if ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2 <= 1.0:
                    in_lobe = True
                    break
            in_rim = ((x - 15.5) / 9.8) ** 2 + ((y - 21.0) / 4.8) ** 2 <= 1.0
            if in_lobe or in_rim:
                # Concave hollow interior shading
                dcav = ((x - 15.5) / 7.6) ** 2 + ((y - 21.0) / 3.6) ** 2
                if dcav <= 0.52:
                    back_cup.set(x, y, maple[0])
                elif dcav <= 1.0:
                    back_cup.set(x, y, pink[0])
                elif y <= 16:
                    back_cup.set(x, y, pink[4] if x < 18 else pink[3])
                elif y <= 18:
                    back_cup.set(x, y, pink[2] if x < 19 else pink[1])
                else:
                    back_cup.set(x, y, pink[1])
    # Inner petal division seams on back petals
    for sy in range(16, 20):
        back_cup.set(12, sy, pink[1])
        back_cup.set(19, sy, pink[0])
    back_cup.outline_inner(pink[0])
    back_cup.merge_onto(canvas)

    # 4. Two furled leaf umbrellas & hooked handles projecting from hollow cup
    draw_furled_umbrella(
        canvas, 12.2, 24.0, 10.2, 10.2, hook_dir=-1,
        leaf_ramp=green, wood_ramp=cedar, wood_outline=wood[0]
    )
    draw_furled_umbrella(
        canvas, 18.2, 24.2, 20.2, 11.8, hook_dir=1,
        leaf_ramp=foliage, wood_ramp=floorwood, wood_outline=wood[0]
    )

    # 5. Front hollow tulip cup (two broad overlapping pink petals)
    def shade_tulip_front(x: int, y: int, right_petal: bool) -> tuple[int, int, int, int]:
        nx = (x - 15.5) / 10.0
        ny = (y - 27.5) / 10.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = nx * (-0.62) + ny * (-0.52) + nz * 0.58
        if right_petal:
            dot -= 0.08
        if dot > 0.72:
            return pink[5]
        if dot > 0.48:
            return pink[4]
        if dot > 0.22:
            return pink[3]
        if dot > -0.04:
            return pink[2]
        return pink[1]

    def in_cup_silhouette(x: int, y: int) -> bool:
        if y < 20 or y > 38:
            return False
        if y <= 28:
            hw = 9.7 - 0.14 * ((26 - y) ** 2) * 0.15
        else:
            t = (y - 28) / 10.0
            hw = 9.7 * math.sqrt(max(0.0, 1.0 - 0.76 * (t ** 1.75)))
        return abs(x - 15.5) <= hw

    right_petal = PixelLayer(w, h)
    for y in range(20, 39):
        for x in range(12, 26):
            if not in_cup_silhouette(x, y):
                continue
            rim_y = 20.2 + 2.4 * (((x - 21.0) / 6.5) ** 2)
            if x < 21.0:
                rim_y = 20.2 + 2.8 * (((21.0 - x) / 6.5) ** 1.4)
            if y >= rim_y:
                col = shade_tulip_front(x, y, right_petal=True)
                if y < rim_y + 1.3 and x < 23:
                    col = pink[4]
                right_petal.set(x, y, col)
    right_petal.outline_inner(pink[0])
    right_petal.merge_onto(canvas)

    left_petal = PixelLayer(w, h)
    for y in range(20, 39):
        overlap_x = 15.8 + 1.6 * math.sin(((y - 21.0) / 17.0) * math.pi)
        for x in range(5, 19):
            if x > overlap_x or not in_cup_silhouette(x, y):
                continue
            if x <= 10.0:
                rim_y = 20.0 + 1.6 * (((10.0 - x) / 4.5) ** 1.6)
            else:
                rim_y = 20.0 + 3.1 * (((x - 10.0) / 6.5) ** 1.35)
            if y >= rim_y:
                col = shade_tulip_front(x, y, right_petal=False)
                if y < rim_y + 1.3 and 7 <= x <= 14:
                    col = pink[5]
                left_petal.set(x, y, col)
    left_petal.outline_inner(pink[0])
    # Soften mid-belly petal overlap seam from harsh dark to rich mid-dark pink[1]
    for y in range(24, 36):
        overlap_x = int(round(15.8 + 1.6 * math.sin(((y - 21.0) / 17.0) * math.pi)))
        for sx in (overlap_x - 1, overlap_x):
            if left_petal.get(sx, y) == pink[0] and right_petal.get(sx + 1, y) is not None:
                left_petal.set(sx, y, pink[1])
    left_petal.merge_onto(canvas)

    # 6. Third broad green base leaf (projecting front-downward in 3/4 view)
    front_leaf = PixelLayer(w, h)
    for y in range(36, 46):
        t = (y - 36.0) / 9.2
        hw = 6.4 * (math.sin(math.pi * (min(1.0, t * 0.85 + 0.14))) ** 0.75)
        if y == 45:
            hw = 1.6
        for x in range(8, 24):
            dx = x - 15.5
            if abs(dx) <= hw:
                nx = dx / max(1.0, hw)
                if abs(dx) < 0.6 and 37 < y < 44:
                    col = foliage[5] if y < 41 else foliage[2]
                elif nx < -0.35 and y < 42:
                    col = foliage[6]
                elif nx < 0.05:
                    col = foliage[5]
                elif nx < 0.48:
                    col = foliage[4]
                else:
                    col = foliage[3] if y < 42 else foliage[2]
                front_leaf.set(x, y, col)
    front_leaf.outline_inner(foliage[0])
    front_leaf.merge_onto(canvas)

    return canvas.render_image()


def build_hazelnut_squirrel_statue() -> Image.Image:
    w, h = 32, 32
    canvas = PixelLayer(w, h)
    stone = RAMPS["stone"]
    cha = RAMPS["cha"]
    yellow = RAMPS["yellow"]
    orange = RAMPS["orange"]

    # 1. Contact shadow under square plinth
    for y in range(27, 31):
        for x in range(3, 29):
            if 4 <= x <= 27 and 28 <= y <= 30:
                canvas.set(x, y, RAMPS["asphalt"][0])
            elif (3 <= x <= 28 and 28 <= y <= 30) or (26 <= x <= 28 and y == 27):
                canvas.set(x, y, RAMPS["pavement"][0])

    # 2. Square stone plinth in strict 3/4 top-down view
    plinth = PixelLayer(w, h)
    # Top plane (y=20..24) widening 1px toward front
    for y in range(20, 25):
        x0 = 6 if y <= 21 else 5
        x1 = 25 if y <= 21 else 26
        for x in range(x0, x1 + 1):
            if y == 20 or x == x0 or x == x1:
                plinth.set(x, y, stone[0])
            elif y == 21:
                plinth.set(x, y, stone[6] if x < 16 else stone[5])
            elif y == 24:
                plinth.set(x, y, stone[6] if x < 15 else (stone[5] if x < 22 else stone[4]))
            else:
                # Top surface + cast shadow under squirrel
                if 8 <= x <= 22:
                    plinth.set(x, y, stone[2] if x > 13 else stone[3])
                else:
                    plinth.set(x, y, stone[5] if x < 16 else stone[4])

    # Front vertical face & stepped base (y=25..29)
    for y in range(25, 30):
        x0 = 5 if y <= 27 else 4
        x1 = 26 if y <= 27 else 27
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                plinth.set(x, y, stone[0])
            elif y == 25:
                plinth.set(x, y, stone[2] if x < 14 else stone[1])
            elif y in (26, 27):
                if 8 <= x <= 23:
                    if x == 8 or (y == 26 and x < 23):
                        plinth.set(x, y, stone[2])
                    else:
                        plinth.set(x, y, stone[4] if x < 16 else stone[3])
                else:
                    plinth.set(x, y, stone[4] if x < 15 else stone[2])
            elif y == 28:
                plinth.set(x, y, stone[5] if x < 14 else (stone[4] if x < 21 else stone[2]))
    plinth.merge_onto(canvas)

    # 3. Single tall curled tail (polished hazelwood, arching high over squirrel)
    tail = PixelLayer(w, h)
    tail_ctrl = [
        (16.5, 20.0, 2.8),
        (20.5, 18.5, 3.2),
        (23.2, 14.5, 3.5),
        (23.6, 9.5, 3.6),
        (21.5, 4.8, 3.4),
        (17.2, 3.0, 3.0),
        (14.0, 3.6, 2.3),
        (15.8, 6.2, 2.1),
        (18.6, 6.8, 1.9),
    ]
    dense_tail: list[tuple[float, float, float, float]] = []
    for i in range(len(tail_ctrl) - 1):
        x0, y0, r0 = tail_ctrl[i]
        x1, y1, r1 = tail_ctrl[i + 1]
        for s in range(16):
            f = s / 16.0
            dense_tail.append((
                x0 + (x1 - x0) * f,
                y0 + (y1 - y0) * f,
                r0 + (r1 - r0) * f,
                (i + f) / (len(tail_ctrl) - 1),
            ))

    for y in range(0, 24):
        for x in range(10, 29):
            best_norm = 999.0
            best_pt = (0.0, 0.0, 1.0, 0.0)
            for cx, cy, cr, ct in dense_tail:
                dn = math.hypot(x - cx, y - cy) / cr
                if dn < best_norm:
                    best_norm = dn
                    best_pt = (cx, cy, cr, ct)
            if best_norm <= 1.0:
                cx, cy, cr, ct = best_pt
                nx = (x - cx) / cr
                ny = (y - cy) / cr
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = nx * (-0.58) + ny * (-0.65) + nz * 0.49
                # Polished specular wood reflection + scroll ridge
                if dot > 0.74:
                    col = cha[7]
                elif dot > 0.52:
                    col = cha[6]
                elif dot > 0.30:
                    col = cha[5]
                elif dot > 0.08:
                    col = cha[4]
                elif dot > -0.15:
                    col = cha[3]
                else:
                    col = cha[2]
                tail.set(x, y, col)

    tail.outline_inner(cha[0])
    # Carved spiral volute groove inside upper tail curl
    for gx, gy in ((16, 5), (17, 5), (18, 5), (19, 6), (19, 7), (18, 8), (17, 8)):
        if tail.get(gx, gy) is not None and tail.get(gx, gy) != cha[0]:
            tail.set(gx, gy, cha[1])
    for gx, gy in ((22, 11), (23, 12), (23, 13), (22, 15), (21, 16)):
        if tail.get(gx, gy) is not None and tail.get(gx, gy) != cha[0]:
            tail.set(gx, gy, cha[2])
    tail.merge_onto(canvas)

    # 4. Squirrel seated body, haunches & feet (3/4 front-left view)
    body = PixelLayer(w, h)
    for y in range(11, 23):
        for x in range(7, 20):
            d_torso = ((x - 12.2) / 4.2) ** 2 + ((y - 16.2) / 5.0) ** 2
            d_haunch = ((x - 14.8) / 3.8) ** 2 + ((y - 18.4) / 3.6) ** 2
            d_foot_l = ((x - 9.0) / 1.8) ** 2 + ((y - 21.4) / 1.2) ** 2
            d_foot_r = ((x - 13.8) / 2.4) ** 2 + ((y - 21.5) / 1.3) ** 2
            if min(d_torso, d_haunch, d_foot_l, d_foot_r) <= 1.0 and y <= 22:
                if d_haunch < d_torso and x >= 12 and y >= 15:
                    nx, ny = (x - 14.8) / 3.8, (y - 18.4) / 3.6
                else:
                    nx, ny = (x - 12.0) / 4.4, (y - 16.0) / 5.0
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = nx * (-0.55) + ny * (-0.60) + nz * 0.58
                if dot > 0.72:
                    col = cha[7]
                elif dot > 0.50:
                    col = cha[6]
                elif dot > 0.26:
                    col = cha[5]
                elif dot > 0.02:
                    col = cha[4]
                else:
                    col = cha[2]
                body.set(x, y, col)
    body.outline_inner(cha[0])
    # Carved haunch crease & glossy highlight
    body.set(13, 17, cha[2])
    body.set(13, 18, cha[1])
    body.set(14, 16, cha[7])
    body.set(15, 16, cha[6])
    body.merge_onto(canvas)

    # 5. Squirrel head & both upright ears (3/4 front-left view)
    head = PixelLayer(w, h)
    # Far ear (left) and near ear (right)
    for ey in range(4, 8):
        for ex in range(6, 9):
            if abs(ex - 7.0) <= (ey - 3.2) * 0.55:
                head.set(ex, ey, cha[5])
        for ex in range(10, 13):
            if abs(ex - 11.2) <= (ey - 3.0) * 0.55:
                head.set(ex, ey, cha[6] if ex == 10 else cha[4])
    for y in range(6, 14):
        for x in range(5, 14):
            d_skull = ((x - 9.4) / 4.0) ** 2 + ((y - 9.5) / 3.4) ** 2
            d_snout = ((x - 7.2) / 2.4) ** 2 + ((y - 10.6) / 2.0) ** 2
            if min(d_skull, d_snout) <= 1.0:
                nx = (x - 9.0) / 4.2
                ny = (y - 9.4) / 3.5
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = nx * (-0.55) + ny * (-0.65) + nz * 0.52
                if dot > 0.70:
                    col = cha[7]
                elif dot > 0.46:
                    col = cha[6]
                elif dot > 0.22:
                    col = cha[5]
                elif dot > -0.05:
                    col = cha[4]
                else:
                    col = cha[3]
                head.set(x, y, col)
    head.outline_inner(cha[0])
    # Specular head polish, carved eyes & nose in 3/4 view
    head.set(8, 7, cha[7])
    head.set(9, 7, cha[7])
    head.set(11, 6, cha[2])  # inner ear hollow
    head.set(6, 9, cha[1])   # far eye
    head.set(9, 9, cha[0])   # near carved eye
    head.set(9, 10, cha[6])  # polished cheek highlight
    head.set(6, 10, cha[0])  # nose tip
    head.merge_onto(canvas)

    # 6. Far forepaw, gleaming golden hazelnut, and near forepaw clasping nut
    canvas.set(4, 15, cha[0])
    canvas.set(4, 16, cha[0])
    canvas.set(5, 15, cha[5])

    nut = PixelLayer(w, h)
    for y in range(13, 19):
        for x in range(4, 11):
            dn = ((x - 7.2) / 3.0) ** 2 + ((y - 15.6) / 2.7) ** 2
            if dn <= 1.0:
                if y <= 14:
                    # Textured hazelnut cap
                    nut.set(x, y, orange[2] if (x + y) % 2 == 0 else yellow[3])
                else:
                    nx = (x - 7.2) / 3.0
                    ny = (y - 15.6) / 2.7
                    nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                    dot = nx * (-0.6) + ny * (-0.6) + nz * 0.53
                    if dot > 0.62:
                        nut.set(x, y, yellow[5])
                    elif dot > 0.35:
                        nut.set(x, y, yellow[4])
                    elif dot > 0.08:
                        nut.set(x, y, yellow[3])
                    else:
                        nut.set(x, y, yellow[2])
    nut.outline_inner(yellow[0])
    nut.set(7, 12, yellow[0])  # tiny nut stem nub
    nut.set(6, 15, yellow[5])  # bright gold glint
    nut.set(7, 15, yellow[5])
    nut.set(6, 14, yellow[4])
    nut.set(8, 14, orange[2])
    nut.merge_onto(canvas)

    # Near hazelwood arm & paw holding right side of golden nut
    arm = PixelLayer(w, h)
    for y in range(13, 18):
        for x in range(9, 15):
            # Capsule from shoulder (13, 14) to paw (10, 16)
            t = max(0.0, min(1.0, ((x - 13.0) * (-3.2) + (y - 14.0) * 2.0) / 14.24))
            px = 13.0 - 3.2 * t
            py = 14.0 + 2.0 * t
            if math.hypot(x - px, y - py) <= 1.55:
                arm.set(x, y, cha[6] if y <= 14 else cha[5])
    arm.outline_inner(cha[0])
    arm.set(10, 15, cha[6])
    arm.set(11, 15, cha[5])
    arm.merge_onto(canvas)

    return canvas.render_image()


def draw_tube_segment(
    dest: PixelLayer,
    ctrl: list[tuple[float, float, float]],
    ramp: list[tuple[int, int, int, int]],
) -> None:
    layer = PixelLayer(dest.w, dest.h)
    dense: list[tuple[float, float, float]] = []
    for i in range(len(ctrl) - 1):
        x0, y0, r0 = ctrl[i]
        x1, y1, r1 = ctrl[i + 1]
        steps = max(12, int(math.hypot(x1 - x0, y1 - y0) * 4))
        for s in range(steps + 1):
            f = s / steps
            dense.append((x0 + (x1 - x0) * f, y0 + (y1 - y0) * f, r0 + (r1 - r0) * f))

    for y in range(dest.h):
        for x in range(dest.w):
            best_norm = 999.0
            best_pt = (0.0, 0.0, 1.0)
            for cx, cy, cr in dense:
                dn = math.hypot(x - cx, y - cy) / cr
                if dn < best_norm:
                    best_norm = dn
                    best_pt = (cx, cy, cr)
            if best_norm <= 1.0:
                cx, cy, cr = best_pt
                nx = (x - cx) / cr
                ny = (y - cy) / cr
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = nx * (-0.60) + ny * (-0.62) + nz * 0.51
                if dot > 0.72:
                    col = ramp[6]
                elif dot > 0.48:
                    col = ramp[5]
                elif dot > 0.22:
                    col = ramp[4]
                elif dot > -0.05:
                    col = ramp[3]
                else:
                    col = ramp[2]
                layer.set(x, y, col)
    layer.outline_inner(ramp[0])
    layer.merge_onto(dest)


def build_buttercup_tuba() -> Image.Image:
    w, h = 32, 48
    canvas = PixelLayer(w, h)
    foliage = RAMPS["foliage"]
    yellow = RAMPS["yellow"]
    orange = RAMPS["orange"]
    wood = RAMPS["wood"]
    cedar = RAMPS["cedar"]
    straw = RAMPS["straw"]

    # 1. Contact shadow
    draw_contact_shadow(canvas, 15.5, 44.0, 10.8, 2.5)

    # 2. Forked wooden foot (splayed wooden feet + Y-cradle back)
    foot_back = PixelLayer(w, h)
    for y in range(32, 46):
        for x in range(6, 26):
            in_left_leg = 7 <= x <= 13 and 41 <= y <= 45
            in_right_leg = 18 <= x <= 24 and 41 <= y <= 45
            in_hub = 10 <= x <= 21 and 37 <= y <= 42 and not (14 <= x <= 17 and y >= 42)
            in_left_prong = 7 <= x <= 12 and 33 <= y <= 38 and (x - 9.5) ** 2 + ((y - 35.5) / 1.5) ** 2 <= 6.5
            in_right_prong = 19 <= x <= 24 and 33 <= y <= 38 and (x - 21.5) ** 2 + ((y - 35.5) / 1.5) ** 2 <= 6.5
            if in_left_leg or in_right_leg or in_hub or in_left_prong or in_right_prong:
                # 3/4 top planes on feet (y=41..42) and fork tips (y=33..34)
                if (in_left_leg or in_right_leg) and y in (41, 42):
                    col = cedar[5] if x < 16 else wood[6]
                elif y <= 34:
                    col = cedar[5] if x < 16 else wood[5]
                elif x < 12:
                    col = wood[5] if y < 43 else wood[4]
                elif x < 18:
                    col = wood[4] if y < 41 else wood[3]
                else:
                    col = wood[3] if y < 43 else wood[2]
                foot_back.set(x, y, col)
    foot_back.outline_inner(wood[0])
    # Wood grain highlights on top planes of splayed forked feet
    for fx in range(8, 12):
        foot_back.set(fx, 42, cedar[5])
    for fx in range(19, 23):
        foot_back.set(fx, 42, wood[5])
    foot_back.merge_onto(canvas)

    # 3. Thick green stem curling into a full 3D tuba loop
    # Back/right ascending part of loop + leadpipe drawn first so main front-left bore crosses over it
    draw_tube_segment(
        canvas,
        [
            (23.5, 27.0, 1.8),
            (26.5, 25.2, 1.6),
            (28.5, 24.2, 1.5),
        ],
        foliage,
    )
    # Golden floral mouthpiece cup at tip of leadpipe
    mp = PixelLayer(w, h)
    for y in range(22, 26):
        for x in range(27, 31):
            if ((x - 28.8) / 1.6) ** 2 + ((y - 23.8) / 1.8) ** 2 <= 1.0:
                mp.set(x, y, yellow[5] if y <= 23 else yellow[3])
    mp.outline_inner(yellow[0])
    mp.set(29, 23, yellow[5])
    mp.merge_onto(canvas)

    # Right & upper-back half of stem loop
    draw_tube_segment(
        canvas,
        [
            (17.5, 36.6, 3.1),
            (22.2, 34.4, 3.0),
            (24.4, 29.5, 2.9),
            (23.8, 24.0, 2.7),
            (20.0, 20.8, 2.5),
            (14.0, 21.0, 2.4),
            (10.5, 22.8, 2.2),
        ],
        foliage,
    )

    # Three small golden bud valves along inner-right tube (preserving big open central hole x=11..19, y=24..33)
    for vy in (25, 28, 31):
        canvas.set(20, vy, straw[0])
        canvas.set(21, vy, yellow[5])
        canvas.set(21, vy + 1, yellow[3])

    # Thick main front-left bore descending from calyx into bottom loop cradle
    draw_tube_segment(
        canvas,
        [
            (13.5, 17.5, 4.2),
            (9.2, 20.8, 3.8),
            (6.8, 26.2, 3.5),
            (7.4, 31.8, 3.3),
            (11.0, 35.6, 3.2),
            (15.8, 36.8, 3.2),
            (18.5, 36.4, 3.1),
        ],
        foliage,
    )

    # Front tips of forked wooden foot cradling the lower green stem loop
    fork_front = PixelLayer(w, h)
    for fx0, fx1, hi in ((8, 11, cedar[5]), (20, 23, wood[5])):
        for y in range(35, 40):
            for x in range(fx0, fx1 + 1):
                fork_front.set(x, y, hi if y == 36 else (wood[4] if fx0 < 15 else wood[3]))
    fork_front.outline_inner(wood[0])
    fork_front.merge_onto(canvas)

    # 4. Green calyx sepals cupping underside of buttercup bell
    calyx = PixelLayer(w, h)
    for y in range(16, 21):
        for x in range(8, 21):
            if ((x - 14.2) / 5.6) ** 2 + ((y - 18.0) / 2.5) ** 2 <= 1.0:
                calyx.set(x, y, foliage[5] if x < 13 else (foliage[4] if x < 17 else foliage[2]))
    calyx.outline_inner(foliage[0])
    calyx.merge_onto(canvas)

    # 5. Broad yellow buttercup flared bell (3/4 exterior bowl + 5-petaled upturned inner bell)
    bell_under = PixelLayer(w, h)
    for y in range(11, 20):
        for x in range(3, 26):
            d_ext = ((x - 14.5) / 11.0) ** 2 + ((y - 11.4) / 7.6) ** 2
            if d_ext <= 1.0 and y >= 12:
                if x < 11:
                    col = yellow[4] if y < 16 else yellow[3]
                elif x < 18:
                    col = yellow[3] if y < 17 else yellow[2]
                else:
                    col = yellow[2] if y < 16 else yellow[1]
                bell_under.set(x, y, col)
    bell_under.outline_inner(yellow[0])
    bell_under.merge_onto(canvas)

    bell_face = PixelLayer(w, h)
    cx, cy = 14.5, 9.4
    rx, ry = 12.0, 7.6
    tx, ty = 14.5, 10.8  # flared horn throat center
    petal_angles = [-math.pi / 2 + k * (2.0 * math.pi / 5.0) for k in range(5)]
    notch_angles = [-math.pi / 2 + (k + 0.5) * (2.0 * math.pi / 5.0) for k in range(5)]

    for y in range(1, 19):
        for x in range(1, 29):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r_ell = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 5 broad rounded buttercup petals around flared rim
            min_p_diff = min(abs((ang - pa + math.pi) % (2 * math.pi) - math.pi) for pa in petal_angles)
            lobe = math.cos((min_p_diff / (math.pi / 5.0)) * (math.pi / 2.0))
            max_r = 0.82 + 0.21 * (max(0.0, lobe) ** 0.52)
            if r_ell <= max_r:
                # Radial distance from deep tuba throat
                r_throat = math.hypot((x - tx) / 10.8, (y - ty) / 6.8)
                min_n_diff = min(abs((ang - na + math.pi) % (2 * math.pi) - math.pi) for na in notch_angles)

                if r_throat < 0.16:
                    col = orange[0]
                elif r_throat < 0.30:
                    # Concave horn throat wall
                    col = orange[1] if (x < tx and y < ty) else orange[3]
                elif r_throat < 0.44:
                    col = yellow[2] if (x < tx and y < ty) else orange[4]
                else:
                    # Broad glossy upturned buttercup petals lit from top-left
                    petal_lit = -0.55 * dx - 0.62 * dy + 0.25 * (r_ell / max_r)
                    if min_n_diff < 0.08 and r_throat > 0.50:
                        col = yellow[2]  # subtle inter-petal crease
                    elif petal_lit > 0.22:
                        col = yellow[5]
                    elif petal_lit > -0.18:
                        col = yellow[4]
                    else:
                        col = yellow[3]
                bell_face.set(x, y, col)

    bell_face.outline_inner(yellow[0])
    # Soften front lip edge between upturned bell face and yellow exterior bowl into bright rim highlight
    for y in range(14, 18):
        for x in range(5, 24):
            if bell_face.get(x, y) == yellow[0] and bell_under.get(x, y + 1) is not None:
                bell_face.set(x, y, yellow[4] if x < 16 else yellow[3])
                if bell_face.get(x, y - 1) not in (None, yellow[0]):
                    bell_face.set(x, y - 1, yellow[5] if x < 15 else yellow[4])

    # Tiny bright golden buttercup stamens ringing the tuba bore throat
    for sx, sy in ((12, 10), (17, 10), (13, 8), (16, 8), (14, 13)):
        bell_face.set(sx, sy, yellow[5])

    bell_face.merge_onto(canvas)
    return canvas.render_image()


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise RuntimeError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise RuntimeError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise RuntimeError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise RuntimeError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-tulip-umbrella-bin", (32, 48), build_tulip_umbrella_bin()),
        ("fa-hazelnut-rocking-horse-statue", (32, 32), build_hazelnut_squirrel_statue()),
        ("fa-buttercup-tuba", (32, 48), build_buttercup_tuba()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()