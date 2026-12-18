#!/usr/bin/env python3
"""
1-Pass Blank-Slate Pixel-Art Generator for Japanese Rural Objects (J01: j01_inaka_farm)
Batch j01_b06 — 밭작물·과수·지지대·여름~가을 시골 작물 10종

All opaque pixels are 100% locked to harness/object-gen-v2/palettes/fable-city.json.
Binary alpha (0 or 255), zero pure black (#000000 = 0px).
Trees strictly follow mc-c-city-tree-keyaki.png multi-cluster organic canopy craft (ZERO lollipop).
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in raw.items():
        cols = []
        for hx in hexes:
            h = hx.lstrip("#")
            cols.append((int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255))
        ramps[name] = cols
    return ramps


R = load_ramps()
TRANSPARENT = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.im = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.im.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def set_if_empty(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[x, y][3] == 0:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.set(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def shadow_2step(self, cx: float, cy: float, rx: float, ry: float) -> None:
        """2-step opaque ground contact shadow (tarmac[0] core + tarmac[1]/dither rim)."""
        core = R["tarmac"][0]  # #2a2838
        rim = R["tarmac"][1]   # #3a3848
        x0 = int(math.floor(cx - rx - 2))
        x1 = int(math.ceil(cx + rx + 2))
        y0 = int(math.floor(cy - ry - 2))
        y1 = int(math.ceil(cy + ry + 2))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.001)
                ny = (y - cy) / max(ry, 0.001)
                d = nx * nx + ny * ny
                if d <= 0.72:
                    self.set_if_empty(x, y, core)
                elif d <= 1.0:
                    self.set_if_empty(x, y, rim if (x + y) % 2 == 0 else core)
                elif d <= 1.16 and (x + y) % 2 == 0:
                    self.set_if_empty(x, y, rim)

    def save(self, stem: str) -> Path:
        out = PIECES_DIR / f"{stem}.png"
        self.im.save(out)
        return out


# ---------------------------------------------------------------------------
# Organic Multi-Cluster Tree Engine (mc-c-city-tree-keyaki.png craft)
# ---------------------------------------------------------------------------
def draw_leaf_tuft(cv: Canvas, cx: int, cy: int, tone: tuple[int, int, int, int], shape: int = 0) -> None:
    """Small 2-4px serrated leaf pocket (never single-pixel noise, never smooth ball)."""
    patterns = [
        [(0, 0), (1, 0), (0, 1)],
        [(0, 0), (-1, 0), (0, -1), (1, 0)],
        [(0, 0), (1, 0), (2, 0), (1, 1)],
        [(0, 0), (0, 1), (1, 1), (-1, 0)],
        [(0, 0), (1, 0), (0, -1), (-1, 1)],
    ]
    for dx, dy in patterns[shape % len(patterns)]:
        cv.set(cx + dx, cy + dy, tone)


def paint_organic_canopy_cluster(
    cv: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    tones: list[tuple[int, int, int, int]],
    rng: random.Random,
    sun_bias: float = 0.0,
) -> None:
    """
    Paints one irregular scalloped bough cluster using directional leaf pockets
    and selective outlining:
      tones = [c_dark_out, c_crevice, c_mid_dark, c_mid, c_mid_lit, c_bright, c_spec]
    """
    c_out, c_crev, c_md, c_mid, c_ml, c_br, c_sp = tones

    puffs: list[tuple[float, float, float, float]] = [(cx, cy, rx * 0.88, ry * 0.86)]
    n_lobes = 7
    for i in range(n_lobes):
        ang = (2.0 * math.pi * i) / n_lobes + rng.uniform(-0.22, 0.22)
        dist = 0.52 + rng.uniform(-0.08, 0.12)
        px = cx + math.cos(ang) * rx * dist
        py = cy + math.sin(ang) * ry * dist
        prx = rx * rng.uniform(0.36, 0.50)
        pry = ry * rng.uniform(0.36, 0.50)
        puffs.append((px, py, prx, pry))

    mask: set[tuple[int, int]] = set()
    x0 = int(math.floor(cx - rx * 1.25))
    x1 = int(math.ceil(cx + rx * 1.25))
    y0 = int(math.floor(cy - ry * 1.25))
    y1 = int(math.ceil(cy + ry * 1.25))

    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            for px, py, prx, pry in puffs:
                nx = (x - px) / max(prx, 0.5)
                ny = (y - py) / max(pry, 0.5)
                if nx * nx + ny * ny <= 1.0:
                    mask.add((x, y))
                    break

    # Carve 1px serrated leaf notches while avoiding creating disconnected 1px islands
    carve: set[tuple[int, int]] = set()
    for (x, y) in mask:
        nbrs = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) in mask)
        if nbrs == 3 and ((x * 7 + y * 13) % 5 == 0):
            carve.add((x, y))
    mask -= carve

    # Base directional leaf-pocket shading
    for (x, y) in mask:
        nx = (x - cx) / max(rx, 1.0)
        ny = (y - cy) / max(ry, 1.0)
        lit = (-0.62 * nx - 0.78 * ny) + sun_bias
        pocket = ((x // 2) * 5 + (y // 2) * 11) % 7
        mod = (pocket - 3) * 0.085
        v = lit + mod
        if v > 0.56:
            col = c_br
        elif v > 0.24:
            col = c_ml
        elif v > -0.08:
            col = c_mid
        elif v > -0.36:
            col = c_md
        else:
            col = c_crev
        cv.set(x, y, col)

    # Interior leaf-tuft highlights on upper-left quadrant
    for _ in range(max(4, int(rx * ry * 0.17))):
        tx = int(round(cx + rng.uniform(-0.62, 0.25) * rx))
        ty = int(round(cy + rng.uniform(-0.68, 0.18) * ry))
        if (tx, ty) in mask:
            lnx = (tx - cx) / max(rx, 1.0)
            lny = (ty - cy) / max(ry, 1.0)
            if -0.6 * lnx - 0.8 * lny + sun_bias > 0.34:
                draw_leaf_tuft(cv, tx, ty, c_sp if rng.random() < 0.58 else c_br, rng.randint(0, 4))
            else:
                draw_leaf_tuft(cv, tx, ty, c_ml, rng.randint(0, 4))

    # Selective directional outline (keyaki craft: upper-left mid-tone, lower-right deep crevice/moss)
    for (x, y) in mask:
        n_up = (x, y - 1) not in mask
        n_lt = (x - 1, y) not in mask
        n_rt = (x + 1, y) not in mask
        n_dn = (x, y + 1) not in mask
        if not (n_up or n_lt or n_rt or n_dn):
            continue
        nx = (x - cx) / max(rx, 1.0)
        ny = (y - cy) / max(ry, 1.0)
        if n_dn or (n_rt and ny > -0.22):
            cv.set(x, y, c_out)
        elif n_rt or (n_dn and nx > -0.28):
            cv.set(x, y, c_crev)
        elif (n_up or n_lt) and (nx + ny < 0.15):
            cur = cv.get(x, y)
            if cur in (c_sp, c_br):
                cv.set(x, y, c_mid)
            elif cur == c_out:
                cv.set(x, y, c_md)


# ---------------------------------------------------------------------------
# 1. jp-j01-tomato-bamboo-trellis (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_tomato_bamboo_trellis() -> None:
    cv = Canvas(48, 32)

    # 2-step ground shadow along right-bottom of raised ridge
    for x in range(4, 45):
        cv.set(x, 29, R["tarmac"][0])
        if x >= 6:
            cv.set(x, 30, R["tarmac"][1] if x % 2 == 0 else R["tarmac"][0])
    cv.set(45, 28, R["tarmac"][1])
    cv.set(45, 29, R["tarmac"][0])

    # Raised dark-soil garden mulch ridge (y=22..28, x=3..44)
    for y in range(22, 29):
        inset = 2 if y in (22, 28) else (1 if y in (23, 27) else 0)
        for x in range(3 + inset, 45 - inset):
            if y == 22:
                c = R["soil"][3] if (x % 3 != 0) else R["soil"][4]
            elif y <= 24:
                c = R["soil"][3] if ((x + y) % 3 != 0) else R["soil"][4]
            elif y <= 26:
                c = R["soil"][2] if ((x + y) % 2 == 0) else R["soil"][1]
            else:
                c = R["soil"][1] if (x % 4 != 0) else R["soil"][0]
            cv.set(x, y, c)

    # Rear bamboo legs (crossing above ridge pole at y=1..2 and landing at y=23 on rear slope!)
    xs_cross = [9, 18, 28, 38]
    for xc in xs_cross:
        cv.line(xc - 2, 1, xc + 4, 23, R["straw"][1])
        cv.line(xc - 1, 1, xc + 5, 23, R["straw"][2])
        cv.set(xc + 2, 12, R["moss"][1])
        cv.set(xc + 3, 18, R["moss"][1])

    cv.hline(5, 43, 13, R["straw"][1])

    # Back-layer tomato vine foliage
    back_clusters = [(10, 14, 4, 5), (18, 13, 5, 6), (27, 13, 5, 6), (37, 14, 4, 5), (23, 18, 14, 4)]
    for cx, cy, rx, ry in back_clusters:
        for y in range(cy - ry, cy + ry + 1):
            for x in range(cx - rx, cx + rx + 1):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0 + 0.2 * math.sin(x * 1.7 + y):
                    c = R["foliage"][1] if (y > cy or (x + y) % 3 == 0) else R["foliage"][2]
                    cv.set(x, y, c)

    # Front bamboo A-frame legs (crossing at y=5, horn tips extending up-right to y=1..2, feet at y=27!)
    for xc in xs_cross:
        for step in range(27):
            t = step / 26.0
            px = int(round((xc + 2) * (1 - t) + (xc - 3) * t))
            py = int(round(1 * (1 - t) + 27 * t))
            cv.set(px, py, R["straw"][4] if step % 6 != 0 else R["moss"][2])
            cv.set(px + 1, py, R["straw"][2] if step % 6 != 0 else R["moss"][1])

    # Top horizontal bamboo ridge pole (y=5..6) & mid front brace (y=16..17)
    cv.hline(3, 44, 5, R["straw"][5])
    cv.hline(3, 44, 6, R["straw"][2])
    for x in (8, 16, 24, 32, 40):
        cv.vline(x, 5, 6, R["moss"][2])
    cv.hline(4, 43, 16, R["straw"][3])
    cv.hline(4, 43, 17, R["straw"][1])

    # Twine lashings at A-frame X-crossings
    for xc in xs_cross:
        cv.rect(xc - 1, 5, xc + 1, 6, R["straw"][4])
        cv.set(xc, 6, R["straw"][1])

    # Lush front climbing tomato vine clusters (leaving X-crossed bamboo horns at y=1..4 & feet visible!)
    vine_puffs = [
        (9, 12, 4), (9, 18, 4), (13, 15, 4),
        (18, 10, 4), (18, 16, 5), (21, 20, 4),
        (28, 11, 4), (27, 17, 5), (24, 13, 4),
        (37, 11, 4), (38, 18, 4), (33, 15, 4),
        (14, 21, 3), (32, 21, 3),
    ]
    for vx, vy, vr in vine_puffs:
        for dy in range(-vr, vr + 1):
            for dx in range(-vr, vr + 1):
                if dx * dx + dy * dy <= vr * vr + ((dx * 3 + dy * 5) % 3 - 1):
                    px, py = vx + dx, vy + dy
                    if py > 24 or py < 7:
                        continue
                    lit = -0.6 * dx - 0.7 * dy
                    if lit > 1.3:
                        c = R["foliage"][5]
                    elif lit > 0.3:
                        c = R["foliage"][4]
                    elif lit > -0.7:
                        c = R["foliage"][3]
                    elif lit > -1.6:
                        c = R["foliage"][2]
                    else:
                        c = R["foliage"][1]
                    cv.set(px, py, c)

    for lx, ly in [(6, 13), (12, 9), (16, 8), (23, 9), (30, 9), (35, 9), (41, 13), (15, 22), (26, 22), (39, 21)]:
        draw_leaf_tuft(cv, lx, ly, R["green"][3], (lx + ly) % 5)
        cv.set(lx, ly - 1, R["foliage"][5])

    def draw_tomato(tx: int, ty: int, big: bool = True, orange_unripe: bool = False) -> None:
        ramp = R["orange"] if orange_unripe else R["red"]
        if big:
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1):
                    if dx == -1 and dy == -1:
                        c = ramp[4]
                    elif dx + dy <= 0:
                        c = ramp[3]
                    elif dx == 1 and dy == 1:
                        c = ramp[1]
                    else:
                        c = ramp[2]
                    cv.set(tx + dx, ty + dy, c)
            cv.set(tx - 1, ty - 1, R["cream"][6] if not orange_unripe else R["orange"][5])
            cv.set(tx, ty - 2, R["foliage"][2])
            cv.set(tx - 1, ty - 2, R["foliage"][4])
        else:
            cv.set(tx, ty, ramp[4])
            cv.set(tx + 1, ty, ramp[3])
            cv.set(tx, ty + 1, ramp[2])
            cv.set(tx + 1, ty + 1, ramp[1])
            cv.set(tx, ty - 1, R["foliage"][3])

    draw_tomato(9, 15, big=True)
    draw_tomato(13, 19, big=True)
    draw_tomato(18, 12, big=True)
    draw_tomato(21, 18, big=False, orange_unripe=True)
    draw_tomato(25, 15, big=True)
    draw_tomato(29, 20, big=True)
    draw_tomato(33, 12, big=True)
    draw_tomato(38, 16, big=True)
    draw_tomato(35, 21, big=False, orange_unripe=True)
    draw_tomato(14, 11, big=False)

    # Tiny yellow tomato blossoms
    for bx, by in [(8, 10), (16, 15), (23, 10), (30, 10), (40, 12), (25, 21)]:
        cv.set(bx, by, R["yellow"][5])
        cv.set(bx + 1, by, R["yellow"][4])
        cv.set(bx, by + 1, R["yellow"][3])

    cv.save("jp-j01-tomato-bamboo-trellis")


# ---------------------------------------------------------------------------
# 2. jp-j01-cucumber-net-arch (3x3 = 48x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_cucumber_net_arch() -> None:
    cv = Canvas(48, 48)

    # Ground contact shadows for left & right arch planter ridges
    cv.shadow_2step(11, 41, 9, 5)
    cv.shadow_2step(38, 41, 9, 5)
    for y in range(37, 44):
        for x in range(15, 35):
            if (x + y) % 2 == 0 and ((x - 25) / 11.0) ** 2 + ((y - 40) / 4.0) ** 2 <= 1.0:
                cv.set_if_empty(x, y, R["tarmac"][1])

    # Left & right raised dark-soil planter beds running back-to-front (y=32..44)
    for side_x0, side_x1 in ((3, 15), (33, 45)):
        for y in range(32, 45):
            for x in range(side_x0, side_x1 + 1):
                if (y in (32, 44)) and (x in (side_x0, side_x1)):
                    continue
                if y <= 34:
                    c = R["soil"][3] if (x + y) % 2 == 0 else R["soil"][4]
                elif y <= 40:
                    c = R["soil"][2] if (x * 3 + y) % 3 != 0 else R["soil"][3]
                else:
                    c = R["soil"][1] if x % 2 == 0 else R["soil"][0]
                cv.set(x, y, c)

    def arch_pts(y_base: int, y_top: int, x_l: int, x_r: int) -> list[tuple[int, int]]:
        pts: list[tuple[int, int]] = []
        cx = 0.5 * (x_l + x_r)
        rx = 0.5 * (x_r - x_l)
        y_spring = y_top + int(rx * 0.85)
        for y in range(y_base, y_spring - 1, -1):
            pts.append((x_l, y))
            pts.append((x_r, y))
        ry = max(4, y_spring - y_top)
        for deg in range(0, 181, 2):
            rad = math.radians(deg)
            px = int(round(cx - math.cos(rad) * rx))
            py = int(round(y_spring - math.sin(rad) * ry))
            pts.append((px, py))
        return pts

    rear_pts = arch_pts(y_base=35, y_top=3, x_l=8, x_r=38)
    mid_pts = arch_pts(y_base=39, y_top=6, x_l=7, x_r=40)
    front_pts = arch_pts(y_base=43, y_top=10, x_l=6, x_r=42)

    for (px, py) in rear_pts:
        cv.set(px, py, R["teal"][1])
        cv.set(px + 1, py, R["teal"][2])

    # Crisp emerald diamond/grid garden netting across the 3/4 curved vault & sides
    cx_f, rx_f, ys_f, ry_f = 24.0, 18.0, 25.0, 15.0
    cx_r, rx_r, ys_r, ry_r = 23.0, 15.0, 16.0, 13.0
    # Longitudinal netting strings (rear -> front)
    for deg in range(0, 181, 15):
        rad = math.radians(deg)
        x0 = int(round(cx_r - math.cos(rad) * rx_r))
        y0 = int(round(ys_r - math.sin(rad) * ry_r))
        x1 = int(round(cx_f - math.cos(rad) * rx_f))
        y1 = int(round(ys_f - math.sin(rad) * ry_f))
        cv.line(x0, y0, x1, y1, R["teal"][4] if deg < 110 else R["teal"][3])
    # Transverse netting arches
    for k in (1, 2, 3, 4, 5):
        v = k / 6.0
        pts_net = arch_pts(
            y_base=int(round(35 * (1 - v) + 43 * v)),
            y_top=int(round(3 * (1 - v) + 10 * v)),
            x_l=int(round(8 * (1 - v) + 6 * v)),
            x_r=int(round(38 * (1 - v) + 42 * v)),
        )
        for nx_p, ny_p in pts_net:
            if (nx_p + ny_p) % 2 == 0:
                cv.set(nx_p, ny_p, R["green"][4] if v > 0.45 else R["teal"][3])
    # Side wall lower diamond mesh
    for wy in range(24, 42, 3):
        cv.line(8, wy - 4, 6, wy, R["teal"][4])
        cv.line(38, wy - 4, 42, wy, R["teal"][3])

    # Shaded interior hanging cucumbers under the arch vault
    interior_cukes = [(16, 17, 7), (21, 14, 7), (26, 15, 7), (31, 18, 6), (14, 24, 6), (34, 24, 6)]
    for kx, ky, kh in interior_cukes:
        cv.set(kx, ky - 1, R["moss"][3])
        for dy in range(kh):
            dx_curve = 1 if dy >= kh - 2 else 0
            cv.set(kx + dx_curve, ky + dy, R["green"][3] if dy < 3 else R["foliage"][3])
            cv.set(kx + dx_curve + 1, ky + dy, R["foliage"][1] if dy < kh - 1 else R["foliage"][0])

    for (px, py) in mid_pts:
        cv.set(px, py, R["teal"][3])
        cv.set(px + 1, py, R["teal"][1])

    for (px, py) in front_pts:
        cv.set(px, py, R["teal"][4] if px < 26 else R["teal"][3])
        cv.set(px + 1, py, R["teal"][1])

    # Broad cucumber & goya vine clusters (leaving intentional windows on top-center-right & lower legs so emerald netting shines through!)
    vine_clusters = [
        (7, 36, 4), (8, 29, 4), (9, 22, 5), (11, 15, 5),
        (16, 8, 5), (23, 7, 4), (32, 10, 4),
        (38, 16, 5), (40, 23, 5), (40, 31, 4), (39, 38, 4),
        (13, 6, 3), (35, 13, 4),
    ]
    for vx, vy, vr in vine_clusters:
        for dy in range(-vr, vr + 1):
            for dx in range(-vr, vr + 1):
                lobe = ((dx * 5 + dy * 7) % 4) - 1
                if dx * dx + dy * dy <= vr * vr + lobe:
                    px, py = vx + dx, vy + dy
                    if 14 <= px <= 33 and py >= 16 and ((px - 23.5) / 9.5) ** 2 + ((py - 28) / 14.0) ** 2 < 0.88:
                        continue
                    lit = -0.6 * dx - 0.75 * dy + (0.6 if vy < 16 else 0.0)
                    if lit > 2.2:
                        c = R["foliage"][6]
                    elif lit > 1.1:
                        c = R["green"][4]
                    elif lit > 0.1:
                        c = R["foliage"][4]
                    elif lit > -0.9:
                        c = R["foliage"][3]
                    elif lit > -1.9:
                        c = R["foliage"][2]
                    else:
                        c = R["foliage"][1]
                    cv.set(px, py, c)

    # Front hanging dark-emerald Japanese cucumbers (kyuri)
    front_cukes = [(10, 26, 7), (12, 19, 6), (36, 21, 7), (39, 29, 6)]
    for kx, ky, kh in front_cukes:
        cv.set(kx, ky - 1, R["straw"][3])
        for dy in range(kh):
            sh = -1 if (dy >= 4 and kx > 24) else (1 if (dy >= 4 and kx < 24) else 0)
            cv.set(kx + sh, ky + dy, R["green"][3] if dy < 4 else R["green"][2])
            cv.set(kx + sh + 1, ky + dy, R["foliage"][1])
        cv.set(kx, ky + 1, R["green"][5])

    # Bumpy bright lime-green goya (bitter melons)
    goyas = [(7, 20, 6), (25, 11, 6), (35, 15, 6), (41, 24, 6)]
    for gx, gy, gh in goyas:
        cv.set(gx, gy - 1, R["straw"][3])
        for dy in range(gh):
            w = 2 if 1 <= dy <= gh - 2 else 1
            for dx in range(w):
                bumpy = (dy + dx) % 2 == 0
                c = R["foliage"][6] if (dx == 0 and bumpy) else (R["foliage"][5] if dx == 0 else R["foliage"][3])
                cv.set(gx + dx, gy + dy, c)

    # Yellow cucumber/goya blossoms
    for bx, by in [(7, 31), (11, 13), (19, 8), (31, 9), (38, 18), (41, 33), (9, 38)]:
        cv.set(bx, by, R["yellow"][5])
        cv.set(bx + 1, by, R["yellow"][4])
        cv.set(bx, by + 1, R["yellow"][3])

    cv.save("jp-j01-cucumber-net-arch")


# ---------------------------------------------------------------------------
# 3. jp-j01-daikon-rack-dry (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_daikon_rack_dry() -> None:
    cv = Canvas(48, 32)

    # 2-step ground contact shadow beneath rack
    for x in range(5, 45):
        cv.set(x, 29, R["tarmac"][0])
        if 6 <= x <= 44:
            cv.set(x, 30, R["tarmac"][1] if x % 2 == 0 else R["tarmac"][0])
    for x in range(9, 42):
        if x % 2 == 0:
            cv.set(x, 28, R["tarmac"][1])

    # Rear support legs of left & right A-frame end-trestles (crossing at y=5, horns at y=2..4, feet at y=25!)
    for x_end in (8, 40):
        cv.line(x_end - 1, 2, x_end + 3, 25, R["wood"][2])
        cv.line(x_end, 2, x_end + 4, 25, R["wood"][1])
        cv.hline(x_end - 2, x_end + 3, 18, R["wood"][2])

    # Lower horizontal cedar drying pole (y=16..17)
    cv.hline(4, 44, 16, R["cedar"][5])
    cv.hline(4, 44, 17, R["cedar"][2])

    # Helper to draw one plump hanging ivory-white daikon radish WITH lush green leafy top!
    def draw_daikon(rx: int, ry_pole: int, length: int) -> None:
        # Plump ivory-white root tapering toward tip (with 1px warm shadow edge on right so adjacent radishes separate cleanly!)
        cv.set(rx - 1, ry_pole + 1, R["midori"][7])  # pale celadon-green daikon neck
        cv.set(rx, ry_pole + 1, R["midori"][6])
        cv.set(rx + 1, ry_pole + 1, R["midori"][4])
        for dy in range(2, length + 1):
            if dy < length - 1:
                cv.set(rx - 1, ry_pole + dy, R["white"][6])
                cv.set(rx, ry_pole + dy, R["cream"][5])
                cv.set(rx + 1, ry_pole + dy, R["cream"][2])
            elif dy == length - 1:
                cv.set(rx - 1, ry_pole + dy, R["cream"][5])
                cv.set(rx, ry_pole + dy, R["cream"][3])
            else:
                cv.set(rx - 1, ry_pole + dy, R["cream"][3])

        # Straw twine tie looped around the pole
        cv.set(rx, ry_pole, R["straw"][4])
        cv.set(rx - 1, ry_pole, R["straw"][3])

        # Lush bound green leafy daikon tops crowning ABOVE the drying pole!
        cv.set(rx - 1, ry_pole - 1, R["green"][3])
        cv.set(rx, ry_pole - 1, R["foliage"][3])
        cv.set(rx + 1, ry_pole - 1, R["foliage"][1])
        cv.set(rx - 1, ry_pole - 2, R["foliage"][5])
        cv.set(rx, ry_pole - 2, R["foliage"][4])
        cv.set(rx + 1, ry_pole - 2, R["foliage"][2])
        if rx % 2 == 0:
            cv.set(rx - 1, ry_pole - 3, R["foliage"][5])
        else:
            cv.set(rx, ry_pole - 3, R["green"][4])

    # Lower-tier neat row of 7 hanging daikon radishes (y_pole=16, tips at y=25..26)
    for idx, dx in enumerate(range(12, 37, 4)):
        draw_daikon(dx, 16, length=10 if idx % 2 == 0 else 9)

    # Upper horizontal cedar drying pole (y=5..6)
    cv.hline(3, 45, 5, R["cedar"][5])
    cv.hline(3, 45, 6, R["cedar"][2])

    # Upper-tier neat row of 7 hanging daikon radishes (y_pole=5, lush green tops at y=2..4, tips at y=14..15)
    for idx, dx in enumerate(range(12, 37, 4)):
        draw_daikon(dx, 5, length=9 if idx % 2 == 0 else 8)

    # Front support legs of left & right A-frame end-trestles (horns at y=2..4, feet at y=29!)
    for x_end in (7, 39):
        for step in range(28):
            t = step / 27.0
            px = int(round((x_end + 1) * (1 - t) + (x_end - 2) * t))
            py = int(round(2 * (1 - t) + 29 * t))
            cv.set(px, py, R["cedar"][5] if py < 12 else R["cedar"][4])
            cv.set(px + 1, py, R["cedar"][2])
            cv.set(px + 2, py, R["wood"][1])
        # Straw rope lashing knots at upper & lower crossbar joints
        cv.rect(x_end - 1, 5, x_end + 1, 6, R["straw"][4])
        cv.set(x_end + 1, 6, R["straw"][2])
        cv.rect(x_end - 2, 16, x_end, 17, R["straw"][4])
        cv.set(x_end, 17, R["straw"][2])

    cv.save("jp-j01-daikon-rack-dry")


# ---------------------------------------------------------------------------
# 4. jp-j01-persimmon-tree-aut (3x4 = 48x64, Form-Class C, urbanClass: tree-boulevard)
# ---------------------------------------------------------------------------
def gen_persimmon_tree_aut() -> None:
    cv = Canvas(48, 64)
    rng = random.Random(10604)

    # 2-step opaque ground shadow matching mc-c-city-tree-keyaki.png scale (y=52..61)
    cv.shadow_2step(25.0, 56.5, 16.5, 4.8)

    # Gnarled curving Japanese persimmon trunk & root flare (y=38..58)
    for y in range(38, 59):
        curve = math.sin((y - 38) * 0.24) * 1.3
        cx = 23.5 + curve
        half_w = 2.4
        if y < 41:
            half_w += (41 - y) * 0.9
        elif y > 52:
            half_w += (y - 52) * 0.65
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            rel = (x - x0) / max(1, x1 - x0)
            if x == x0 or x == x1:
                c = R["darkwood"][2] if x == x0 else R["darkwood"][1]
            elif rel < 0.35:
                c = R["earth"][2] if (y % 4 == 1) else R["soil"][3]
            elif rel < 0.68:
                c = R["darkwood"][5] if ((x + y) % 3 != 0) else R["darkwood"][4]
            else:
                c = R["darkwood"][2]
            cv.set(x, y, c)
    cv.set(24, 48, R["darkwood"][2])
    cv.set(20, 58, R["darkwood"][4])
    cv.set(19, 58, R["darkwood"][2])
    cv.set(28, 58, R["darkwood"][2])

    tones_back = [
        R["moss"][0],
        R["foliage"][1],
        R["moss"][1],
        R["foliage"][2],
        R["moss"][2],
        R["foliage"][3],
        R["moss"][3],
    ]
    tones_main = [
        R["moss"][0],
        R["foliage"][1],
        R["moss"][1],
        R["foliage"][3],
        R["moss"][3],
        R["foliage"][4],
        R["moss"][4],
    ]

    # 9 organic layered foliage clusters (back -> mid -> front crown, matching keyaki silhouette complexity!)
    clusters = [
        (10.0, 31.0, 7.5, 6.5, tones_back, -0.15),
        (38.0, 31.5, 7.5, 6.5, tones_back, -0.22),
        (24.0, 34.0, 7.2, 5.8, tones_back, -0.18),
        (11.5, 19.5, 8.2, 7.2, tones_main, 0.12),
        (36.0, 19.0, 8.2, 7.2, tones_main, -0.05),
        (25.5, 22.5, 8.5, 7.0, tones_back, -0.05),
        (17.5, 16.5, 7.8, 6.8, tones_main, 0.22),
        (31.0, 15.0, 7.4, 6.4, tones_main, 0.08),
        (23.5, 8.0, 7.0, 6.2, tones_main, 0.28),
    ]
    for cx, cy, rx, ry, tns, sb in clusters:
        paint_organic_canopy_cluster(cv, cx, cy, rx, ry, tns, rng, sun_bias=sb)

    # Continuous forked gnarled branches connecting up from trunk crotch into lower canopy boughs!
    cv.line(22, 39, 17, 33, R["darkwood"][4])
    cv.line(23, 39, 18, 33, R["darkwood"][2])
    cv.line(25, 39, 30, 33, R["darkwood"][4])
    cv.line(26, 39, 31, 33, R["darkwood"][2])

    # Autumn amber/russet turning leaf tufts on sunlit upper-left cluster faces
    amber_tufts = [(18, 5), (10, 14), (15, 13), (28, 11), (34, 14), (7, 26), (22, 18), (36, 25)]
    for ax, ay in amber_tufts:
        if cv.get(ax, ay)[3] > 0:
            cv.set(ax, ay, R["straw"][3])
            if cv.get(ax + 1, ay)[3] > 0:
                cv.set(ax + 1, ay, R["rooftile"][4])

    # Glowing vermilion-orange ripe persimmons (kaki) with dark green calyx & shadow cradle
    def draw_kaki(kx: int, ky: int, big: bool = True, on_ground: bool = False) -> None:
        if big:
            cv.set(kx, ky - 1, R["moss"][0])
            cv.set(kx - 1, ky - 1, R["foliage"][2])
            cv.set(kx - 1, ky, R["orange"][5])
            cv.set(kx, ky, R["orange"][4])
            cv.set(kx + 1, ky, R["orange"][3])
            cv.set(kx - 1, ky + 1, R["orange"][4])
            cv.set(kx, ky + 1, R["orange"][3])
            cv.set(kx + 1, ky + 1, R["red"][3])
            cv.set(kx, ky + 2, R["red"][2])
            if not on_ground and cv.get(kx + 1, ky + 2)[3] > 0:
                cv.set(kx + 1, ky + 2, R["foliage"][0])
        else:
            cv.set(kx, ky - 1, R["moss"][0])
            cv.set(kx, ky, R["orange"][5])
            cv.set(kx + 1, ky, R["orange"][3])
            cv.set(kx, ky + 1, R["orange"][3])
            cv.set(kx + 1, ky + 1, R["red"][3])

    kaki_spots = [
        (21, 7, False), (26, 9, True),
        (12, 16, True), (18, 14, True), (32, 13, True), (39, 17, False),
        (8, 23, True), (15, 22, False), (25, 20, True), (34, 21, True), (41, 26, True),
        (10, 32, True), (22, 30, True), (28, 27, False), (37, 32, True),
    ]
    for kx, ky, big in kaki_spots:
        draw_kaki(kx, ky, big=big)

    draw_kaki(31, 56, big=False, on_ground=True)
    cv.set(16, 56, R["rooftile"][4])
    cv.set(17, 56, R["orange"][3])

    cv.save("jp-j01-persimmon-tree-aut")


# ---------------------------------------------------------------------------
# 5. jp-j01-mikan-tree-citrus (2x3 = 32x48, Form-Class C, urbanClass: tree-sidewalk)
# ---------------------------------------------------------------------------
def gen_mikan_tree_citrus() -> None:
    cv = Canvas(32, 48)
    rng = random.Random(10605)

    # 2-step opaque ground shadow (y=39..45)
    cv.shadow_2step(16.5, 42.2, 10.5, 3.4)

    # Compact textured orchard trunk (y=28..43)
    for y in range(28, 44):
        half_w = 1.8 + (0.6 if y > 40 else (0.8 if y < 31 else 0.0))
        cx = 15.5 + (0.4 if 33 <= y <= 38 else 0.0)
        x0 = int(round(cx - half_w))
        x1 = int(round(cx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = R["darkwood"][2] if x == x0 else R["darkwood"][1]
            elif x == x0 + 1:
                c = R["soil"][3] if y % 3 != 0 else R["earth"][2]
            else:
                c = R["darkwood"][5] if y % 2 == 0 else R["darkwood"][4]
            cv.set(x, y, c)

    tones_shade = [
        R["foliage"][0],
        R["foliage"][1],
        R["green"][1],
        R["foliage"][2],
        R["green"][2],
        R["foliage"][3],
        R["green"][3],
    ]
    tones_sun = [
        R["foliage"][0],
        R["foliage"][1],
        R["green"][1],
        R["green"][2],
        R["foliage"][4],
        R["green"][3],
        R["green"][4],
    ]

    # 7 organic layered leaf clusters across 32x48 canvas (well-proportioned full crown!)
    clusters = [
        (7.5, 23.5, 6.0, 5.2, tones_shade, -0.12),
        (24.0, 23.5, 6.0, 5.2, tones_shade, -0.20),
        (16.0, 25.5, 6.0, 4.8, tones_shade, -0.15),
        (8.0, 14.0, 6.5, 5.6, tones_sun, 0.16),
        (23.0, 14.0, 6.4, 5.4, tones_sun, -0.02),
        (15.5, 17.0, 6.6, 5.5, tones_sun, 0.12),
        (15.5, 7.5, 6.4, 5.2, tones_sun, 0.28),
    ]
    for cx, cy, rx, ry, tns, sb in clusters:
        paint_organic_canopy_cluster(cv, cx, cy, rx, ry, tns, rng, sun_bias=sb)

    # Clean connected Y-forked bark crotch reaching into lower canopy
    cv.line(15, 30, 12, 27, R["darkwood"][4])
    cv.line(16, 30, 19, 27, R["darkwood"][2])

    # Bright sunny orange mikan tangerines
    def draw_mikan(mx: int, my: int, wide: bool = True) -> None:
        cv.set(mx, my - 1, R["foliage"][1])
        if wide:
            cv.set(mx - 1, my, R["yellow"][4])
            cv.set(mx, my, R["orange"][4])
            cv.set(mx + 1, my, R["orange"][3])
            cv.set(mx - 1, my + 1, R["orange"][4])
            cv.set(mx, my + 1, R["orange"][3])
            cv.set(mx + 1, my + 1, R["orange"][2])
        else:
            cv.set(mx, my, R["orange"][5])
            cv.set(mx + 1, my, R["orange"][3])
            cv.set(mx, my + 1, R["orange"][4])
            cv.set(mx + 1, my + 1, R["orange"][2])

    mikans = [
        (13, 7, False), (18, 9, True),
        (8, 13, True), (23, 13, False), (14, 15, True),
        (6, 21, False), (12, 21, True), (19, 19, True), (25, 21, True),
        (9, 25, True), (17, 24, False), (22, 25, False),
    ]
    for mx, my, wd in mikans:
        draw_mikan(mx, my, wide=wd)

    cv.save("jp-j01-mikan-tree-citrus")


# ---------------------------------------------------------------------------
# 6. jp-j01-grape-arbor-trellis (4x3 = 64x48, Form-Class C)
# ---------------------------------------------------------------------------
def gen_grape_arbor_trellis() -> None:
    cv = Canvas(64, 48)

    # 2-step dappled ground shadow connecting rear post bases (y=34) to front post bases (y=45)
    for y in range(34, 47):
        for x in range(6, 60):
            if y in (34, 46) and (x < 9 or x > 57):
                continue
            hole = ((x * 5 + y * 9) % 11 == 0) and (11 <= x <= 53) and (36 <= y <= 43)
            if hole:
                continue
            edge = (y <= 35) or (y >= 45) or (x <= 8) or (x >= 57)
            cv.set(x, y, R["tarmac"][1] if (edge and (x + y) % 2 == 0) else R["tarmac"][0])

    # Rear timber posts (landing at y=34)
    for px in (8, 31, 53):
        for y in range(4, 35):
            cv.set(px, y, R["wood"][3])
            cv.set(px + 1, y, R["wood"][2])
            cv.set(px + 2, y, R["darkwood"][1])
        cv.rect(px - 1, 33, px + 3, 34, R["stone"][2])
        cv.hline(px - 1, px + 3, 33, R["stone"][4])

    cv.hline(6, 57, 4, R["wood"][4])
    cv.hline(6, 57, 5, R["wood"][2])

    # 3/4 Overhead Pergola Roof Grid: depth rafters & galvanized trellis wires
    for wy in (7, 10, 13, 15):
        cv.hline(6, 58, wy, R["steel"][4] if wy >= 13 else R["steel"][3])
    for rx in range(7, 58, 8):
        for y in range(4, 18):
            if rx in (7, 31, 55):
                cv.set(rx, y, R["cedar"][4])
                cv.set(rx + 1, y, R["wood"][2])
            else:
                cv.set(rx, y, R["steel"][4] if y % 2 == 0 else R["steel"][3])

    def draw_kyoho_cluster(gx: int, gy: int, size: int = 2, shaded: bool = False) -> None:
        cv.set(gx, gy - 1, R["moss"][2] if not shaded else R["moss"][1])
        rows = [
            (-2, 2), (-3, 2), (-2, 1), (-2, 1), (-1, 1), (-1, 0), (0, 0)
        ] if size == 2 else [
            (-1, 1), (-2, 1), (-1, 1), (-1, 0), (0, 0)
        ]
        for r_idx, (dx0, dx1) in enumerate(rows):
            by = gy + r_idx
            for bx in range(gx + dx0, gx + dx1 + 1):
                berry_top = (r_idx % 2 == 0) and ((bx - gx) % 2 == 0)
                if shaded:
                    c = R["rooftile"][1] if berry_top else (R["pink"][0] if (bx + by) % 2 == 0 else R["ink"][0])
                else:
                    if berry_top and bx <= gx:
                        c = R["pink"][2]
                    elif bx <= gx:
                        c = R["rooftile"][1] if (bx + by) % 2 == 0 else R["navy"][2]
                    else:
                        c = R["pink"][0] if r_idx < len(rows) - 1 else R["ink"][0]
                cv.set(bx, by, c)
        if not shaded:
            cv.set(gx - 1, gy + 1, R["pink"][4])
            cv.set(gx + 1, gy + 2, R["pink"][3])
            if size == 2:
                cv.set(gx - 1, gy + 3, R["pink"][3])

    # Rear-hanging shaded purple Kyoho clusters peeking below front beam in pergola depth!
    for gx, gy in [(16, 18), (25, 19), (39, 18), (47, 19)]:
        draw_kyoho_cluster(gx, gy, size=1, shaded=True)

    # Gnarled woody main grapevine trunk climbing up
    for y in range(16, 39):
        vx = 20 + int(round(math.sin(y * 0.35) * 1.4))
        cv.set(vx, y, R["wood"][4])
        cv.set(vx + 1, y, R["wood"][2])
        cv.set(vx + 2, y, R["darkwood"][1])

    # Dappled lush green vine foliage across 3/4 pergola roof plane (y=2..18)
    roof_puffs = [
        (12, 8, 5, 3), (19, 6, 6, 3), (26, 9, 5, 3), (34, 7, 6, 3), (43, 8, 5, 3), (50, 7, 5, 3),
        (10, 13, 5, 3), (18, 14, 6, 3), (28, 13, 6, 3), (37, 14, 5, 3), (46, 13, 6, 3), (54, 13, 4, 3),
        (23, 11, 5, 3), (41, 11, 5, 3),
    ]
    for cx, cy, rx, ry in roof_puffs:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0 + 0.18 * math.sin(dx * 2 + dy * 3):
                    px, py = cx + dx, cy + dy
                    lit = -0.5 * dx - 0.8 * dy + (14 - py) * 0.12
                    if lit > 1.8:
                        c = R["foliage"][6]
                    elif lit > 0.9:
                        c = R["foliage"][5]
                    elif lit > 0.0:
                        c = R["foliage"][4]
                    elif lit > -0.9:
                        c = R["foliage"][3]
                    elif lit > -1.7:
                        c = R["foliage"][2]
                    else:
                        c = R["foliage"][1]
                    cv.set(px, py, c)

    # Front horizontal main timber fascia beam (y=16..18)
    cv.hline(4, 59, 16, R["cedar"][5])
    cv.hline(4, 59, 17, R["cedar"][3])
    cv.hline(4, 59, 18, R["wood"][1])

    # Front corner timber posts (strictly vertical! left x=5..7, right x=56..58, landing at y=45)
    for px in (5, 56):
        brace_dir = 1 if px < 32 else -1
        for b in range(1, 6):
            cv.set(px + (2 if brace_dir > 0 else 0) + brace_dir * b, 23 - b, R["cedar"][3])
            cv.set(px + (2 if brace_dir > 0 else 0) + brace_dir * b, 24 - b, R["wood"][1])
        for y in range(15, 46):
            cv.set(px, y, R["cedar"][5] if y < 28 else R["cedar"][4])
            cv.set(px + 1, y, R["cedar"][3])
            cv.set(px + 2, y, R["wood"][1])
        cv.hline(px, px + 2, 15, R["cedar"][6])
        cv.rect(px - 1, 44, px + 3, 45, R["stone"][3])
        cv.hline(px - 1, px + 3, 44, R["stone"][5])

    # Trailing vine leaves spilling over the front beam
    for lx in (11, 19, 28, 35, 42, 50):
        draw_leaf_tuft(cv, lx, 16, R["foliage"][5], lx % 5)
        draw_leaf_tuft(cv, lx + 1, 18, R["foliage"][3], (lx + 2) % 5)
        draw_leaf_tuft(cv, lx - 1, 19, R["green"][3], (lx + 1) % 5)

    # Heavy dangling front purple Kyoho grape clusters hanging below the front beam!
    front_grapes = [(12, 20, 2), (20, 20, 2), (29, 19, 2), (36, 20, 1), (43, 19, 2), (51, 20, 2)]
    for gx, gy, sz in front_grapes:
        draw_kyoho_cluster(gx, gy, size=sz, shaded=False)

    cv.save("jp-j01-grape-arbor-trellis")


# ---------------------------------------------------------------------------
# 7. jp-j01-tea-bush-rows (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_tea_bush_rows() -> None:
    cv = Canvas(48, 32)

    def draw_tea_row(y_top: int, y_shoulder: int, y_bottom: int, x0: int, x1: int, seed_off: int) -> None:
        # Furrow / ground shadow directly beneath the tea hedge
        for x in range(x0 + 1, x1 + 1):
            cv.set(x, y_bottom + 1, R["soil"][0] if x % 3 != 0 else R["tarmac"][0])
            if y_bottom + 2 < 32:
                cv.set(x, y_bottom + 2, R["tarmac"][0] if x % 2 == 0 else R["tarmac"][1])

        for y in range(y_top, y_bottom + 1):
            end_inset = 3 if y == y_top else (2 if y == y_top + 1 else (1 if y in (y_top + 2, y_bottom) else 0))
            for x in range(x0 + end_inset, x1 - end_inset + 1):
                if y == y_top and ((x + seed_off) % 6 in (0, 5)):
                    continue

                is_left_cap = (x - (x0 + end_inset)) <= 2
                is_right_cap = ((x1 - end_inset) - x) <= 2
                pocket = ((x // 2) * 7 + (y // 2) * 13 + seed_off) % 8
                # Gentle 1px scalloped shoulder wave so hedge reads as organic clipped foliage, not metal bar
                eff_shoulder = y_shoulder + (1 if ((x // 3 + seed_off) % 3 == 0) else 0)

                if y < eff_shoulder:
                    t_top = (y - y_top) / max(1.0, (eff_shoulder - 1 - y_top))
                    if is_right_cap:
                        c = R["foliage"][2] if t_top > 0.45 else R["foliage"][3]
                    elif t_top < 0.36:
                        c = R["foliage"][6] if pocket >= 6 else (R["foliage"][5] if pocket >= 2 else R["green"][3])
                    elif t_top < 0.75:
                        c = R["foliage"][5] if pocket >= 5 else (
                            R["foliage"][4] if pocket >= 2 else R["foliage"][3]
                        )
                    else:
                        c = R["foliage"][4] if pocket >= 3 else R["foliage"][3]
                    if y == y_top or (y == y_top + 1 and ((x + seed_off) % 6 in (0, 5))):
                        c = R["foliage"][4] if not is_right_cap else R["foliage"][2]
                elif y == eff_shoulder:
                    c = R["foliage"][4] if (pocket >= 4 and not is_right_cap) else R["foliage"][3]
                else:
                    t_wall = (y - (eff_shoulder + 1)) / max(1.0, (y_bottom - (eff_shoulder + 1)))
                    if y == y_bottom:
                        c = R["darkwood"][2] if (x % 4 == 1) else R["moss"][0]
                    elif t_wall < 0.45:
                        c = R["foliage"][3] if pocket >= 6 else (R["foliage"][2] if pocket >= 2 else R["foliage"][1])
                    else:
                        c = R["foliage"][1] if pocket >= 2 else R["moss"][0]

                if is_left_cap and y > y_top + 1 and y < y_bottom:
                    c = R["foliage"][4] if y <= eff_shoulder else R["foliage"][2]
                cv.set(x, y, c)

        # Crisp 2-4px young emerald shoot tufts & deep leaf-pocket crevices
        for tx in range(x0 + 4, x1 - 4, 4):
            ty = y_top + 2 + ((tx + seed_off) % 3)
            draw_leaf_tuft(cv, tx, ty, R["foliage"][6] if tx % 8 == 0 else R["green"][4], (tx + seed_off) % 5)
            cv.set(tx + 2, ty + 2, R["foliage"][3])
            cv.set(tx + 1, y_shoulder + 2, R["foliage"][1])
            cv.set(tx + 2, y_shoulder + 2, R["moss"][0])

    # Rear tea hedge row (y=2..13: 7px rounded 3/4 top y=2..8, 5px vertical front face y=9..13)
    draw_tea_row(y_top=2, y_shoulder=8, y_bottom=13, x0=3, x1=44, seed_off=1)

    # Distinct dark inter-row walking furrow trench (y=14..15)
    for x in range(3, 45):
        cv.set(x, 14, R["soil"][0] if x % 2 == 0 else R["moss"][0])
        cv.set(x, 15, R["soil"][2] if x % 3 != 0 else R["soil"][1])

    # Front tea hedge row (y=16..28: 7px rounded 3/4 top y=16..22, 6px vertical front face y=23..28)
    draw_tea_row(y_top=16, y_shoulder=22, y_bottom=28, x0=2, x1=45, seed_off=4)

    cv.save("jp-j01-tea-bush-rows")


# ---------------------------------------------------------------------------
# 8. jp-j01-watermelon-patch (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_watermelon_patch() -> None:
    cv = Canvas(48, 32)

    # 2-step ground contact shadow under garden earth mound
    cv.shadow_2step(25.0, 23.0, 20.5, 6.8)

    # Sunlit summer garden earth mound (y=6..28, x=3..44)
    for y in range(6, 29):
        for x in range(3, 45):
            nx = (x - 23.5) / 20.5
            ny = (y - 17.5) / 11.0
            wobble = 0.08 * math.sin(x * 0.6 + y * 0.9)
            d = nx * nx + ny * ny + wobble
            if d <= 1.0:
                lit = -0.45 * nx - 0.75 * ny
                clod = ((x // 2) * 5 + (y // 2) * 9) % 5
                if d > 0.86 and ny > 0.15:
                    c = R["soil"][0] if ny > 0.55 else R["soil"][1]
                elif lit + clod * 0.06 > 0.35:
                    c = R["soil"][4]
                elif lit + clod * 0.06 > -0.05:
                    c = R["soil"][3]
                elif lit > -0.42:
                    c = R["soil"][2]
                else:
                    c = R["soil"][1]
                cv.set(x, y, c)

    # Warm golden woven straw cushion pads (shikimugi) beneath each watermelon
    straw_nests = [(13.5, 21.0, 7.2, 4.0), (25.5, 13.0, 6.2, 3.5), (35.5, 21.8, 6.6, 3.8)]
    for sx, sy, srx, sry in straw_nests:
        for y in range(int(sy - sry - 1), int(sy + sry + 2)):
            for x in range(int(sx - srx - 2), int(sx + srx + 3)):
                nx = (x - sx) / srx
                ny = (y - sy) / sry
                d = nx * nx + ny * ny
                if d <= 1.06:
                    c = R["straw"][5] if ((x + y * 2) % 4 == 0) else (
                        R["yellow"][3] if ((x + y) % 3 == 0) else (R["straw"][4] if y <= sy + 1 else R["straw"][3])
                    )
                    cv.set(x, y, c)
        for wx, wy in [(-int(srx) - 1, 0), (int(srx) + 1, 0), (-int(srx), 2), (int(srx), 2), (-2, int(sry)), (2, int(sry))]:
            cv.set(int(sx) + wx, int(sy) + wy, R["straw"][5])

    # Creeping curled green watermelon vines & lobed leaves sprawling across mound
    vine_paths = [
        [(6, 14), (10, 12), (16, 11), (21, 10), (28, 17), (33, 16), (41, 14)],
        [(7, 23), (19, 24), (24, 22), (30, 24), (42, 23)],
        [(18, 15), (23, 17), (27, 20)],
    ]
    for path in vine_paths:
        for i in range(len(path) - 1):
            cv.line(path[i][0], path[i][1], path[i + 1][0], path[i + 1][1], R["foliage"][3])

    leaf_spots = [
        (7, 13), (10, 11), (17, 10), (19, 8), (33, 10), (37, 12), (41, 15),
        (6, 21), (22, 24), (25, 20), (28, 25), (42, 22), (18, 15),
    ]
    for lx, ly in leaf_spots:
        draw_leaf_tuft(cv, lx, ly, R["foliage"][4] if (lx + ly) % 2 == 0 else R["green"][3], (lx * 3 + ly) % 5)
        cv.set(lx + 1, ly + 1, R["foliage"][1])

    # Plump striped green Japanese watermelons (suika)
    def draw_watermelon(mx: float, my: float, rx: float, ry: float) -> None:
        for x in range(int(mx - rx + 1), int(mx + rx + 1)):
            cv.set(x, int(my + ry), R["straw"][1])

        x0, x1 = int(math.floor(mx - rx)), int(math.ceil(mx + rx))
        y0, y1 = int(math.floor(my - ry)), int(math.ceil(my + ry))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - mx) / rx
                ny = (y - my) / ry
                d = nx * nx + ny * ny
                if d > 0.96:
                    continue
                # Crisp vertical-meridian jagged dark watermelon stripes
                stripe_phase = (nx * 3.1 + 0.22 * ((y - int(my)) % 2)) * math.pi
                is_stripe = math.cos(stripe_phase) > 0.25
                lit = -0.58 * nx - 0.75 * ny

                if d > 0.76 and (nx + ny > 0.25):
                    c = R["foliage"][0]
                elif is_stripe:
                    c = R["foliage"][1] if lit > -0.15 else R["foliage"][0]
                else:
                    if lit > 0.50:
                        c = R["green"][4]
                    elif lit > 0.08:
                        c = R["green"][3]
                    elif lit > -0.35:
                        c = R["foliage"][4]
                    else:
                        c = R["foliage"][2]
                cv.set(x, y, c)

        hx, hy = int(round(mx - rx * 0.35)), int(round(my - ry * 0.36))
        cv.set(hx, hy, R["green"][5])
        cv.set(hx + 1, hy, R["green"][4])
        sx_stem, sy_stem = int(round(mx - rx * 0.62)), int(round(my - ry * 0.55))
        cv.set(sx_stem, sy_stem, R["straw"][4])
        cv.set(sx_stem - 1, sy_stem - 1, R["moss"][3])

    draw_watermelon(25.5, 10.2, 5.1, 4.3)
    draw_watermelon(13.5, 17.5, 5.7, 4.7)
    draw_watermelon(35.5, 18.5, 5.1, 4.4)

    for bx, by in [(8, 12), (21, 23), (39, 13)]:
        cv.set(bx, by, R["yellow"][5])
        cv.set(bx + 1, by, R["yellow"][3])

    cv.save("jp-j01-watermelon-patch")


# ---------------------------------------------------------------------------
# 9. jp-j01-sunflower-cluster (3x2 = 48x32, Form-Class C)
# ---------------------------------------------------------------------------
def gen_sunflower_cluster() -> None:
    cv = Canvas(48, 32)

    # 2-step ground contact shadow along cedar fence & sunflower cluster base
    for x in range(4, 45):
        cv.set(x, 29, R["tarmac"][0])
        if 5 <= x <= 44:
            cv.set(x, 30, R["tarmac"][1] if x % 2 == 0 else R["tarmac"][0])

    # Weathered rustic cedar farm post-and-rail fence (x=3..44, y=9..28)
    for ry in (13, 21):
        cv.hline(3, 44, ry, R["cedar"][5])
        cv.hline(3, 44, ry + 1, R["cedar"][3])
        cv.hline(3, 44, ry + 2, R["wood"][2])

    for px in (6, 23, 40):
        cv.hline(px, px + 2, 9, R["cedar"][6])
        cv.hline(px, px + 2, 10, R["cedar"][5])
        for y in range(11, 29):
            cv.set(px, y, R["cedar"][4] if y % 5 != 0 else R["cedar"][3])
            cv.set(px + 1, y, R["cedar"][2])
            cv.set(px + 2, y, R["wood"][1])

    for x in range(5, 44):
        gh = 2 + ((x * 7) % 3)
        for dy in range(gh):
            cv.set(x, 28 - dy, R["foliage"][2] if dy == 0 else R["lawn"][3])

    flowers = [
        # (cx, cy, large_bool, stalk_x_bottom)
        (13, 8, True, 12),
        (22, 6, True, 21),
        (31, 9, True, 31),
        (18, 15, False, 17),
        (37, 14, False, 37),
    ]
    for fx, fy, is_lg, bx in flowers:
        for y in range(fy + 2, 29):
            t = (y - fy) / max(1.0, 28 - fy)
            sx = int(round(fx * (1 - t) + bx * t))
            cv.set(sx, y, R["foliage"][4])
            cv.set(sx + 1, y, R["foliage"][2])
            if y in (fy + 7, fy + 12) and y < 27:
                side = -1 if (y + bx) % 2 == 0 else 1
                for lx in range(1, 5):
                    ly = y + (1 if lx >= 3 else 0)
                    cv.set(sx + side * lx, ly, R["foliage"][4] if side < 0 else R["foliage"][3])
                    cv.set(sx + side * lx, ly + 1, R["foliage"][2] if side < 0 else R["foliage"][1])
                cv.set(sx + side * 2, y - 1, R["foliage"][5] if side < 0 else R["foliage"][4])

    for gx in range(5, 43, 3):
        cv.set(gx, 28, R["foliage"][1])
        cv.set(gx, 27, R["lawn"][3])
        if gx % 2 == 0:
            cv.set(gx + 1, 26, R["foliage"][5])

    # Crisp hand-crafted pixel-art sunflower templates (zero floating corner stray pixels!)
    BIG_FLOWER = [
        "   5 5   ",
        " 5545443 ",
        " 5443343 ",
        "543ddd332",
        " 43dDd23 ",
        "543ddd232",
        " 4332232 ",
        " 3323222 ",
        "   2 2   ",
    ]
    MED_FLOWER = [
        "  5 4  ",
        " 54443 ",
        "54ddd32",
        " 4dDd2 ",
        "43ddd22",
        " 33222 ",
        "  2 2  ",
    ]

    def stamp_sunflower(cx: int, cy: int, big: bool) -> None:
        grid = BIG_FLOWER if big else MED_FLOWER
        hh = len(grid) // 2
        hw = len(grid[0]) // 2
        cv.set(cx - hw, cy, R["foliage"][3])  # green sepal peek behind petals
        for r_i, row in enumerate(grid):
            for c_i, ch in enumerate(row):
                if ch == " ":
                    continue
                px, py = cx - hw + c_i, cy - hh + r_i
                if ch == "5":
                    col = R["yellow"][5]
                elif ch == "4":
                    col = R["yellow"][4]
                elif ch == "3":
                    col = R["yellow"][3]
                elif ch == "2":
                    col = R["orange"][3]
                elif ch == "d":
                    col = R["wood"][2] if (px + py) % 2 == 0 else R["darkwood"][2]
                else:  # 'D' seed center stipple
                    col = R["orange"][1]
                cv.set(px, py, col)

    for fx, fy, is_lg, _ in [flowers[0], flowers[2], flowers[1], flowers[4], flowers[3]]:
        stamp_sunflower(fx, fy, big=is_lg)

    # Small golden sunflower bud on left
    cv.vline(8, 16, 27, R["foliage"][3])
    cv.rect(7, 14, 9, 16, R["foliage"][3])
    cv.set(8, 14, R["yellow"][4])
    cv.set(8, 13, R["yellow"][5])

    cv.save("jp-j01-sunflower-cluster")


# ---------------------------------------------------------------------------
# 10. jp-j01-pumpkin-cabbage-bed (3x2 = 48x32, Form-Class A)
# ---------------------------------------------------------------------------
def gen_pumpkin_cabbage_bed() -> None:
    cv = Canvas(48, 32)

    # 2-step ground contact shadow beneath raised vegetable bed
    for x in range(4, 46):
        cv.set(x, 29, R["tarmac"][0])
        if 5 <= x <= 45:
            cv.set(x, 30, R["tarmac"][1] if x % 2 == 0 else R["tarmac"][0])

    # Form-Class A Raised Dark-Soil Vegetable Bed (strictly vertical left/right sides x=2..45!):
    # - Broad 3/4 rectangular top cultivated soil plane: y=6..21 (16px deep!)
    # - Crisp 1px front cedar edging lip: y=22 + eave y=23
    # - Distinct 5px vertical front retaining wall: y=24..28
    for y in range(6, 22):
        for x in range(2, 46):
            if y == 6 and x in (2, 45):
                continue
            clod = ((x // 2) * 7 + y * 5) % 5
            if y in (6, 13):
                c = R["soil"][3] if clod >= 2 else R["soil"][4]
            elif y in (12, 21):
                c = R["soil"][1] if clod < 3 else R["soil"][2]
            else:
                c = R["soil"][2] if clod >= 2 else (R["soil"][3] if clod == 1 else R["soil"][1])
            if x == 2:
                c = R["soil"][3]
            elif x == 45:
                c = R["soil"][1]
            cv.set(x, y, c)

    for x in range(2, 46):
        cv.set(x, 22, R["cedar"][4] if x not in (2, 16, 31, 45) else R["cedar"][5])
        cv.set(x, 23, R["wood"][1])
        for y in range(24, 29):
            is_stake = x in (3, 16, 31, 44)
            if y == 28:
                c = R["soil"][0]
            elif is_stake:
                c = R["cedar"][3] if y < 27 else R["wood"][2]
            else:
                c = R["cedar"][2] if y in (24, 25) else (R["wood"][2] if (x + y) % 3 != 0 else R["wood"][1])
            cv.set(x, y, c)

    # --- LEFT ZONE (x=4..17): 3 Plump Layered Rosette Green Cabbages (kyabetsu) ---
    def draw_cabbage(cx: int, cy: int) -> None:
        # Spreading crinkled outer blue-green wrapper leaves (9x7 rosette)
        outer = [
            (-3, -2), (-2, -3), (2, -3), (3, -2),
            (-4, -1), (-4, 0), (-4, 1), (4, -1), (4, 0), (4, 1),
            (-3, 2), (-2, 3), (2, 3), (3, 2), (0, 3), (-1, 3), (1, 3),
        ]
        for dx, dy in outer:
            c = R["midori"][4] if (dx + dy < 0) else (R["green"][2] if dy <= 1 else R["foliage"][1])
            cv.set(cx + dx, cy + dy, c)
        # Plump round pale-emerald inner cabbage head (7x5)
        for dy in range(-2, 3):
            for dx in range(-3, 4):
                if abs(dx) == 3 and abs(dy) == 2:
                    continue
                lit = -0.6 * dx - 0.8 * dy
                vein = (dx == 0 and dy <= 0) or (dx == -1 and dy == 1) or (dx == 1 and dy == -1)
                if vein:
                    c = R["midori"][7]
                elif lit > 1.2:
                    c = R["green"][5]
                elif lit > 0.0:
                    c = R["green"][4]
                elif lit > -1.2:
                    c = R["green"][3]
                else:
                    c = R["foliage"][2]
                cv.set(cx + dx, cy + dy, c)

    draw_cabbage(8, 9)
    draw_cabbage(15, 11)
    draw_cabbage(10, 17)

    # --- CENTER ZONE (x=19..31): 2 Plump Ribbed Dark-Green Japanese Kabocha Squashes ---
    for lx, ly in [(20, 7), (30, 8), (20, 19), (30, 18), (22, 13)]:
        draw_leaf_tuft(cv, lx, ly, R["foliage"][3], (lx + ly) % 5)
        cv.set(lx + 1, ly + 1, R["foliage"][1])

    def draw_kabocha(kx: int, ky: int) -> None:
        # 9x7 squat ribbed dark-green Japanese kabocha pumpkin
        for dy in range(-3, 4):
            for dx in range(-4, 5):
                nx = dx / 4.2
                ny = dy / 3.2
                if nx * nx + ny * ny > 1.0:
                    continue
                lit = -0.5 * nx - 0.8 * ny
                is_rib = dx in (-2, 0, 2)
                if dy == 3 or dx == 4:
                    c = R["foliage"][0]
                elif is_rib and dy < 2:
                    c = R["moss"][4] if dy <= -1 else R["moss"][3]
                elif dx in (-2, -1) and dy in (0, 1):
                    c = R["orange"][3]  # signature warm orange-tan ripening kabocha patch!
                elif lit > 0.25:
                    c = R["foliage"][3] if (dx + dy) % 2 == 0 else R["teal"][2]
                elif lit > -0.25:
                    c = R["teal"][1]
                else:
                    c = R["teal"][0]
                cv.set(kx + dx, ky + dy, c)
        # Thick angled corky tan kabocha stem in top hollow
        cv.set(kx, ky - 3, R["straw"][5])
        cv.set(kx + 1, ky - 3, R["straw"][3])
        cv.set(kx, ky - 2, R["straw"][3])

    draw_kabocha(25, 9)
    draw_kabocha(25, 17)

    # --- RIGHT ZONE (x=33..44): Bushy Staked Glossy Purple Eggplants (nasu) ---
    cv.vline(35, 3, 19, R["straw"][3])
    cv.vline(41, 4, 20, R["straw"][3])

    nasu_foliage = [(35, 7, 3), (41, 8, 3), (38, 12, 4), (35, 15, 3), (42, 15, 3)]
    for fx, fy, fr in nasu_foliage:
        for dy in range(-fr, fr + 1):
            for dx in range(-fr, fr + 1):
                if dx * dx + dy * dy <= fr * fr:
                    lit = -0.6 * dx - 0.7 * dy
                    c = R["foliage"][4] if lit > 0.8 else (R["foliage"][3] if lit > -0.3 else R["foliage"][1])
                    cv.set(fx + dx, fy + dy, c)

    def draw_nasu(ex: int, ey: int) -> None:
        # Dark purple-green calyx cap
        cv.set(ex - 1, ey, R["foliage"][2])
        cv.set(ex, ey, R["ink"][1])
        cv.set(ex + 1, ey, R["foliage"][1])
        # Plump 3x5 glossy aubergine body
        for dy in range(1, 6):
            w0 = -1 if dy >= 2 else 0
            w1 = 1 if dy <= 4 else 0
            for dx in range(w0, w1 + 1):
                if dx <= 0 and dy in (2, 3, 4):
                    c = R["rooftile"][1]
                elif dx == 1 or dy == 5:
                    c = R["ink"][0]
                else:
                    c = R["pink"][0]
                cv.set(ex + dx, ey + dy, c)
        # Signature 2px glossy aubergine specular highlight streak!
        cv.set(ex - 1, ey + 2, R["pink"][4])
        cv.set(ex - 1, ey + 3, R["pink"][3])

    for ex, ey in [(34, 10), (38, 7), (42, 10), (36, 15), (41, 15)]:
        draw_nasu(ex, ey)

    cv.set(36, 6, R["pink"][4])
    cv.set(40, 7, R["pink"][3])

    cv.save("jp-j01-pumpkin-cabbage-bed")


# ---------------------------------------------------------------------------
# Labeled 4x Nearest-Neighbor QA Contact Sheet (preview_4x.png)
# ---------------------------------------------------------------------------
ITEMS = [
    ("jp-j01-tomato-bamboo-trellis", "3x2 (C) Tomato Trellis"),
    ("jp-j01-cucumber-net-arch", "3x3 (C) Cucumber Arch"),
    ("jp-j01-daikon-rack-dry", "3x2 (C) Daikon Rack"),
    ("jp-j01-persimmon-tree-aut", "3x4 (C) Persimmon Tree"),
    ("jp-j01-mikan-tree-citrus", "2x3 (C) Mikan Tree"),
    ("jp-j01-grape-arbor-trellis", "4x3 (C) Grape Arbor"),
    ("jp-j01-tea-bush-rows", "3x2 (A) Tea Bush Rows"),
    ("jp-j01-watermelon-patch", "3x2 (C) Watermelon Patch"),
    ("jp-j01-sunflower-cluster", "3x2 (C) Sunflower Fence"),
    ("jp-j01-pumpkin-cabbage-bed", "3x2 (A) Veg Furrow Bed"),
]


def build_preview_4x() -> None:
    scale = 4
    cols = 5
    cell_w = 288
    cell_h = 320
    pad = 16
    header_h = 44
    rows = math.ceil(len(ITEMS) / cols)
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad * 2 + rows * cell_h

    sheet = Image.new("RGBA", (sheet_w, sheet_h), (30, 32, 42, 255))
    dr = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    dr.text(
        (pad, 14),
        "J01 (j01_inaka_farm) / Batch j01_b06 - Rural Crops, Fruit Trees & Trellises (4x Nearest QA)",
        fill=(236, 234, 224, 255),
        font=font,
    )

    for idx, (stem, label) in enumerate(ITEMS):
        r = idx // cols
        c = idx % cols
        x0 = pad + c * cell_w
        y0 = header_h + pad + r * cell_h

        dr.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(44, 47, 60, 255), outline=(74, 78, 96, 255))

        sp = Image.open(PIECES_DIR / f"{stem}.png").convert("RGBA")
        up = sp.resize((sp.width * scale, sp.height * scale), Image.Resampling.NEAREST)

        bx = x0 + (cell_w - up.width) // 2
        by = y0 + 28 + (cell_h - 68 - up.height) // 2

        for gy in range(0, up.height, 8 * scale):
            for gx in range(0, up.width, 8 * scale):
                chk = (54, 58, 72, 255) if ((gx // (8 * scale) + gy // (8 * scale)) % 2 == 0) else (48, 51, 64, 255)
                dr.rectangle([bx + gx, by + gy, bx + min(up.width, gx + 8 * scale) - 1, by + min(up.height, gy + 8 * scale) - 1], fill=chk)
        for tx in range(0, up.width + 1, 16 * scale):
            dr.line([(bx + tx, by), (bx + tx, by + up.height)], fill=(66, 70, 88, 255))
        for ty in range(0, up.height + 1, 16 * scale):
            dr.line([(bx, by + ty), (bx + up.width, by + ty)], fill=(66, 70, 88, 255))

        sheet.alpha_composite(up, (bx, by))
        sheet.alpha_composite(sp, (x0 + cell_w - sp.width - 12, y0 + 10))

        dr.text((x0 + 10, y0 + 10), f"#{idx + 1} {label}", fill=(242, 232, 196, 255), font=font)
        dr.text((x0 + 10, y0 + cell_h - 24), f"{stem} ({sp.width}x{sp.height}px)", fill=(180, 188, 204, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    gen_tomato_bamboo_trellis()
    gen_cucumber_net_arch()
    gen_daikon_rack_dry()
    gen_persimmon_tree_aut()
    gen_mikan_tree_citrus()
    gen_grape_arbor_trellis()
    gen_tea_bush_rows()
    gen_watermelon_patch()
    gen_sunflower_cluster()
    gen_pumpkin_cabbage_bed()
    build_preview_4x()
    print(f"Generated 10 sprites in {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
