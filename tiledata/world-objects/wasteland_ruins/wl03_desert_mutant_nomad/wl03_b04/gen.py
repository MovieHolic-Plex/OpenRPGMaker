#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b04.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b04
Title: 돌연변이 둥지·독성 늪지대 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
for _p in (HARNESS_ROOT / "src", HARNESS_ROOT):
    if _p.exists() and str(_p) not in sys.path:
        sys.path.insert(0, str(_p))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_glowing_moss_lobe(c: Canvas, cx: int, cy: int, seed: int = 0) -> None:
    """Stamp an irregular ragged bioluminescent hanging moss cluster (NEVER a smooth oval!)."""
    ink = R["ink"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    yel = R["yellow"]

    patterns = [
        [
            " .#..#.  ",
            "#*++*+*# ",
            ".*+*@**#.",
            " #*@.#*# ",
            "  +  .#  ",
            "  .   +  ",
        ],
        [
            "  #...#  ",
            " #++*+*#.",
            "#**+*@*# ",
            " #*@#.*#.",
            " .# +  . ",
            "  +      ",
        ],
        [
            " .#.#..  ",
            "#*++**#. ",
            " #*+*@*# ",
            " .#*@#*# ",
            "  . + #  ",
        ],
    ]
    grid = patterns[seed % 3]
    flip = (seed // 3) % 2 == 1
    gh = len(grid)
    gw = len(grid[0])
    for ry, row in enumerate(grid):
        for rx_i, ch in enumerate(row):
            if ch == " ":
                continue
            rx = (gw - 1 - rx_i) if flip else rx_i
            px_x = cx + rx - gw // 2
            px_y = cy + ry - gh // 2
            if ch == "#":
                c.px(px_x, px_y, ink[0] if ry < 3 else fol[1])
            elif ch == "@":
                c.px(px_x, px_y, fol[2])
            elif ch == "*":
                c.px(px_x, px_y, grn[3])
            elif ch == "+":
                c.px(px_x, px_y, grn[5] if ry <= 2 else lwn[5])
            elif ch == ".":
                c.px(px_x, px_y, yel[5] if ry >= 3 else grn[4])


# ---------------------------------------------------------------------------
# 1. wl-w03-mut-pod — 48x48px (3x3, Class A)
# 발광 변이 포자 낭종 — Bulbous organic spore pod pulsing with pale toxic green veins.
# ---------------------------------------------------------------------------
def make_mut_pod() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    rft = R["rooftile"]
    pnk = R["pink"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]
    yel = R["yellow"]

    # Creeping dark bio-resin root mat & slime fringe at base (y=36..45)
    for y in range(36, 45):
        for x in range(4, 44):
            dx = (x - 23.5) / 19.5
            dy = (y - 40.5) / 4.2
            wob = 0.14 * math.sin(x * 0.7 + y)
            if dx * dx + dy * dy + wob <= 1.0:
                c.px(x, y, dwd[0] if y > 42 else (fol[2] if (x + y) % 3 == 0 else rft[1]))
    # Creeping root tendrils radiating outward
    for tx0, ty0, tx1, ty1 in ((15, 40, 4, 43), (23, 41, 21, 46), (31, 40, 43, 43), (12, 37, 3, 36)):
        c.line(tx0, ty0, tx1, ty1, dwd[0])
        c.px((tx0 + tx1) // 2, (ty0 + ty1) // 2, rft[2])

    # Helper for ribbed fleshy mutant pod sac
    def draw_sac(cx_p: int, cy_p: int, rx_p: float, ry_p: float) -> None:
        for y in range(int(cy_p - ry_p - 1), int(cy_p + ry_p + 2)):
            for x in range(int(cx_p - rx_p - 1), int(cx_p + rx_p + 2)):
                nx = (x - cx_p) / rx_p
                ny = (y - cy_p) / ry_p
                rib = 0.05 * math.cos(nx * 7.0)
                d = nx * nx + ny * ny + rib
                if d <= 1.0:
                    if d > 0.84:
                        col = dwd[0]
                    elif nx + ny < -0.45:
                        col = rft[4]
                    elif nx + ny < 0.15:
                        col = rft[2]
                    elif nx + ny < 0.60:
                        col = rft[1]
                    else:
                        col = dwd[1]
                    c.px(x, y, col)

    # Left & Right smaller daughter spore cysts
    draw_sac(11, 33, 6.2, 7.5)
    draw_sac(36, 32, 6.5, 8.2)
    # Main central swollen spore pod (cx=23, cy=25, rx=11.5, ry=15.0)
    draw_sac(23, 25, 11.5, 15.0)

    # 3/4 Open puckered spore-vent sphincter stoma on top of main pod (cx=23, cy=13)
    c.ellipse(23, 13, 6.8, 3.4, dwd[0])
    c.ellipse(23, 13, 5.6, 2.5, pnk[2])
    c.ellipse(23, 13, 4.0, 1.6, grn[4])
    c.hline(21, 25, 13, grn[5])
    c.px(22, 12, yel[5])
    # Daughter pod glowing stoma tips
    c.ellipse(11, 27, 2.5, 1.4, grn[4])
    c.px(11, 27, grn[5])
    c.ellipse(36, 25, 2.8, 1.5, grn[4])
    c.px(36, 25, grn[5])

    # Branching pulsing toxic-green bioluminescent veins webbing across pods!
    veins = [
        (20, 15, 16, 23), (16, 23, 18, 32), (16, 23, 13, 28),
        (23, 16, 24, 26), (24, 26, 21, 36), (24, 26, 28, 34),
        (27, 15, 31, 24), (31, 24, 29, 33),
        (11, 28, 9, 36), (36, 27, 38, 35),
    ]
    for x0, y0, x1, y1 in veins:
        c.line(x0, y0, x1, y1, grn[4])
        c.px((x0 + x1) // 2, (y0 + y1) // 2, grn[5])
    c.px(23, 21, yel[5])
    c.px(17, 22, grn[5])
    c.px(30, 23, lwn[5])

    # Floating luminous spore particles drifting above the top vent (binary alpha!)
    for sx, sy, scol in ((21, 7, grn[5]), (25, 5, yel[5]), (18, 4, grn[4]), (28, 8, lwn[5]), (23, 2, grn[5])):
        c.px(sx, sy, scol)
        if sy in (5, 7):
            c.px(sx + 1, sy, fol[4])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-mut-gey — 48x32px (3x2, Class B)
# 산성 진흙 간헐천 분화구 — Crusted rocky vent bubbling with glowing green acid froth.
# ---------------------------------------------------------------------------
def make_mut_gey() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    soil = R["soil"]
    kur = R["kuro"]
    yel = R["yellow"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]

    # Crusted volcanic mud & sulfur skirt base (x=3..44, y=14..29)
    for y in range(11, 30):
        # Tapered conical fumarole mound widening toward bottom
        t = (y - 11) / 18.0
        rx_cone = 13.0 + t * 8.0
        for x in range(2, 46):
            nx = (x - 24.0) / rx_cone
            wob = 0.08 * math.sin(x * 0.8 + y * 0.6)
            if abs(nx) + wob <= 1.0:
                if abs(nx) + wob > 0.90 or y == 29:
                    col = ink[0]
                elif nx < -0.35:
                    col = soil[3] if (x + y) % 3 != 0 else yel[3]  # sulfur-dusted sunlit left slope
                elif nx < 0.25:
                    col = soil[2] if y % 2 == 0 else kur[2]
                else:
                    col = soil[1] if (x + y) % 2 == 0 else kur[1]
                c.px(x, y, col)

    # Jagged sulfur-encrusted 3/4 crater rim crown (cx=24, cy=13, rx=13.5, ry=5.2)
    c.ellipse(24, 13, 13.8, 5.4, ink[0])
    c.ellipse(24, 13, 12.6, 4.4, soil[3])
    c.ellipse(23.5, 12.6, 11.8, 3.8, yel[3])
    # Inner dark rocky crater wall drop-off (top edge visible in 3/4!)
    c.ellipse(24, 13.3, 10.6, 3.3, soil[0])

    # Bubbling neon-acid green crater pool (cx=24, cy=14.0, rx=9.8, ry=2.7)
    c.ellipse(24, 14.0, 9.6, 2.6, fol[3])
    c.ellipse(24, 14.0, 8.0, 2.0, grn[4])
    c.ellipse(23.5, 13.8, 5.5, 1.3, grn[5])

    # Frothing acid bubbles swelling & popping out of the vent mouth!
    bubbles = [(20, 12, 2.2), (25, 11, 2.6), (29, 13, 1.8), (17, 14, 1.5)]
    for bx, by, br in bubbles:
        c.ellipse(bx, by, br, br * 0.85, fol[2])
        c.ellipse(bx, by, br - 0.8, (br - 0.8) * 0.85, grn[5])
        c.px(int(bx - 1), int(by - 1), yel[5])

    # Airborne acid droplets & steam ticks above vent
    for dx_p, dy_p, dcol in ((22, 6, grn[5]), (26, 4, yel[5]), (19, 8, lwn[5]), (28, 7, grn[4]), (24, 2, grn[5])):
        c.px(dx_p, dy_p, dcol)

    # Glowing green acid overflow stream breaching front-center lip of crater (x=21..26, y=16..29)
    for sy in range(16, 29):
        sx = 23 + int(round(1.2 * math.sin(sy * 0.5)))
        c.hline(sx - 1, sx + 2, sy, fol[2])
        c.px(sx, sy, grn[5] if sy < 23 else grn[4])
        c.px(sx + 1, sy, lwn[4])
    c.ellipse(24, 28, 4.5, 1.5, grn[4])
    c.hline(22, 26, 28, grn[5])

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-mut-nst — 64x48px (4x3, Class A)
# 뼈와 점액 변이체 둥지 — Mound of bleached bones and dark organic resin forming a lair.
# ---------------------------------------------------------------------------
def make_mut_nst() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    dwd = R["darkwood"]
    rft = R["rooftile"]
    kur = R["kuro"]
    crm = R["cream"]
    kin = R["kinari"]
    yel = R["yellow"]
    grn = R["green"]
    fol = R["foliage"]
    lwn = R["lawn"]

    # Outer organic resin & bone mound footprint (x=4..59, y=11..45)
    for y in range(11, 45):
        for x in range(4, 60):
            nx = (x - 32.0) / 27.0
            ny = (y - 29.0) / 15.5
            wob = 0.09 * math.sin(x * 0.5 + y * 0.4) + 0.06 * math.cos(x * 0.9 - y * 0.5)
            d = nx * nx + ny * ny + wob
            if d <= 0.96:
                if d > 0.85:
                    col = dwd[0]
                elif ny < -0.25:
                    # 3/4 top resin ridge
                    col = rft[2] if (x * 3 + y) % 4 != 0 else kur[3]
                else:
                    # Woven dark resin front mound wall
                    col = rft[1] if (x + y * 2) % 3 == 0 else dwd[2]
                c.px(x, y, col)

    # Sunken 3/4 lair hollow / burrow bowl in upper-center of mound (cx=32, cy=23, rx=16, ry=7.5)
    c.ellipse(32, 23, 16.5, 7.8, dwd[0])
    c.ellipse(32, 24, 14.5, 6.2, ink[0])
    # Glowing green mucus pools & egg-sac glints deep inside lair hollow!
    c.ellipse(29, 26, 7.5, 2.8, fol[2])
    c.ellipse(29, 26, 5.0, 1.8, grn[4])
    c.hline(27, 31, 26, grn[5])
    c.ellipse(39, 25, 4.0, 1.8, fol[3])
    c.px(39, 25, lwn[5])

    # Woven sinewy dark resin strands criss-crossing the front mound wall
    resin_ribs = [
        (10, 28, 24, 41), (18, 30, 35, 43), (29, 31, 47, 42),
        (42, 29, 54, 39), (14, 38, 30, 32), (33, 41, 50, 31),
    ]
    for x0, y0, x1, y1 in resin_ribs:
        c.line(x0, y0, x1, y1, dwd[0])
        c.line(x0, y0 - 1, x1, y1 - 1, rft[3])

    # Bleached bones, rib spikes & horned beast skull embedded around the nest rim!
    # 1) Large bleached horned beast skull perched on top-left rim (x=11..22, y=7..18)
    c.ellipse(17, 13, 4.8, 3.8, ink[0])
    c.ellipse(17, 13, 3.8, 2.8, crm[5])
    c.hline(15, 19, 11, yel[5])
    # Dark eye sockets & nasal cavity
    c.rect(15, 13, 16, 14, ink[0])
    c.rect(19, 13, 20, 14, ink[0])
    c.px(17, 15, ink[0])
    # Sweeping curved horns from skull
    c.line(13, 11, 8, 7, ink[0])
    c.line(13, 12, 9, 7, yel[4])
    c.line(21, 11, 25, 6, ink[0])
    c.line(21, 12, 24, 6, crm[5])

    # 2) Jutting bleached rib-spikes & femur bones embedded around perimeter
    bones = [
        (28, 13, 31, 7), (37, 13, 41, 7), (46, 17, 53, 12),
        (13, 33, 7, 38), (24, 35, 21, 42), (38, 36, 42, 43), (48, 33, 55, 37),
    ]
    for x0, y0, x1, y1 in bones:
        c.line(x0 - 1, y0, x1 - 1, y1, ink[0])
        c.line(x0 + 1, y0, x1 + 1, y1, ink[0])
        c.line(x0, y0, x1, y1, crm[5])
        # Knobby femur joint condyles at bone ends
        c.px(x1, y1 - 1, yel[5])
        c.px(x1 + 1, y1, kin[3])

    # Dripping green bio-slime strands oozing over the front lip of the nest
    for sx, sy0, sy1 in ((22, 28, 36), (23, 29, 33), (33, 30, 39), (44, 28, 35)):
        c.vline(sx, sy0, sy1, grn[4])
        c.px(sx, sy1, grn[5])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-mut-vin — 48x32px (3x2, Class C)
# 변이 가시 덩굴 덤불 — Twisted dark thorny mutant vines with toxic green tips.
# CRITICAL: Jagged tangled thorny vine loops & multi-pronged barbs (ZERO smooth ovals!).
# ---------------------------------------------------------------------------
def make_mut_vin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    rft = R["rooftile"]
    brk = R["brick"]
    crm = R["cream"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]
    yel = R["yellow"]

    # Ground root shadows (broken irregular patches, not an oval)
    for rx in range(6, 42):
        if (rx * 5) % 3 != 0:
            c.px(rx, 28, ink[1])
            if rx % 2 == 0:
                c.px(rx, 27, dwd[0])

    # Helper to draw a writhing segmented thorny creeper curve through waypoints
    def draw_vine(pts: list[tuple[int, int]], fg: bool) -> None:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                vx = int(round(x0 + (x1 - x0) * t))
                vy = int(round(y0 + (y1 - y0) * t))
                c.rect(vx - 1, vy - 1, vx + 1, vy + 1, dwd[0])
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                vx = int(round(x0 + (x1 - x0) * t))
                vy = int(round(y0 + (y1 - y0) * t))
                c.px(vx, vy, rft[3] if fg else brk[1])
                if fg and (s % 2 == 0):
                    c.px(vx, vy - 1, rft[4])

    # Back-layer tangled dark bramble coils (leaving airy see-through gaps between arches!)
    draw_vine([(8, 27), (6, 18), (13, 10), (21, 16), (25, 26)], fg=False)
    draw_vine([(19, 27), (24, 13), (32, 8), (39, 16), (37, 27)], fg=False)

    # Foreground writhing mutant thorn creepers thrusting outward in jagged S-hooks
    draw_vine([(11, 27), (9, 21), (4, 15)], fg=True)
    draw_vine([(15, 27), (14, 18), (19, 9), (16, 4)], fg=True)
    draw_vine([(23, 27), (27, 19), (24, 12), (29, 5)], fg=True)
    draw_vine([(31, 27), (35, 19), (42, 12)], fg=True)
    draw_vine([(36, 27), (41, 23), (45, 19)], fg=True)
    # Horizontal binding creeper weaving across front base
    draw_vine([(7, 24), (18, 21), (30, 24), (40, 22)], fg=True)

    # Sharp hooked bone-colored & crimson thorns jutting off vine curves
    thorns = [
        (7, 19, -2, -1), (13, 14, -2, -2), (18, 12, 2, -1), (26, 16, -2, -1),
        (33, 11, 2, -2), (37, 18, 2, 1), (17, 20, 0, -2), (29, 23, 1, -2),
    ]
    for tx, ty, dx, dy in thorns:
        c.line(tx, ty, tx + dx, ty + dy, crm[5])
        c.px(tx, ty, brk[3])

    # Toxic glowing green multi-pronged barb buds at each writhing tendril tip!
    tip_buds = [(4, 15, -1), (16, 4, 0), (29, 5, 1), (42, 12, 1), (45, 19, 1), (13, 10, -1), (32, 8, 1)]
    for bx, by, dir_x in tip_buds:
        c.px(bx, by, fol[3])
        c.px(bx + dir_x, by - 1, grn[4])
        c.px(bx, by - 1, grn[5])
        c.px(bx - dir_x, by - 2, lwn[5])
        c.px(bx + dir_x, by - 2, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-mut-cys — 32x32px (2x2, Class C)
# 점액질 바이오 알 무더기 — Cluster of translucent greenish mutant eggs nestled in slime.
# ---------------------------------------------------------------------------
def make_mut_cys() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    yel = R["yellow"]
    pnk = R["pink"]
    wht = R["white"]

    # Sticky organic dark slime puddle mat at base (y=19..29)
    for y in range(19, 30):
        for x in range(3, 29):
            dx = (x - 16.0) / 12.8
            dy = (y - 24.5) / 5.0
            wob = 0.14 * math.sin(x * 0.9 + y * 0.7)
            if dx * dx + dy * dy + wob <= 1.0:
                c.px(x, y, fol[0] if y > 27 else (fol[2] if (x + y) % 3 != 0 else grn[3]))

    # Helper to render a glossy translucent-looking bio-egg with inner glowing embryo core
    def draw_bio_egg(cx_e: int, cy_e: int, rx_e: float, ry_e: float) -> None:
        for y in range(int(cy_e - ry_e - 1), int(cy_e + ry_e + 2)):
            for x in range(int(cx_e - rx_e - 1), int(cx_e + rx_e + 2)):
                nx = (x - cx_e) / rx_e
                ny = (y - cy_e) / ry_e
                d = nx * nx + ny * ny
                if d <= 1.0:
                    if d > 0.78:
                        col = ink[0] if ny > 0.2 else fol[1]
                    elif d < 0.24:
                        # Translucent inner embryo nucleus glow!
                        col = pnk[4] if ny > 0 else yel[5]
                    elif nx + ny < -0.35:
                        col = grn[5]
                    elif nx + ny < 0.25:
                        col = grn[4] if d < 0.55 else fol[4]
                    else:
                        col = fol[2]
                    c.px(x, y, col)
        # Crisp wet specular highlight on upper-left membrane
        c.px(int(cx_e - rx_e * 0.4), int(cy_e - ry_e * 0.45), wht[6])
        c.px(int(cx_e - rx_e * 0.4) + 1, int(cy_e - ry_e * 0.45), grn[5])

    # Back 2 eggs + Foreground 3 clustered eggs for clear 3/4 depth
    draw_bio_egg(12, 14, 4.2, 5.5)
    draw_bio_egg(20, 14, 4.4, 5.8)
    draw_bio_egg(8, 20, 4.2, 5.2)
    draw_bio_egg(23, 20, 4.2, 5.2)
    draw_bio_egg(16, 19, 5.0, 6.5)  # largest hero egg in front-center!

    # Webbed green mucus strands stretching across the lower halves of the eggs
    mucus_strands = [(5, 25, 12, 21), (12, 22, 16, 25), (17, 24, 23, 21), (24, 22, 27, 26), (13, 17, 19, 17)]
    for x0, y0, x1, y1 in mucus_strands:
        c.line(x0, y0, x1, y1, lwn[5])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-mut-tre — 48x64px (3x4, Class A)
# 독성 고사목(변이 나무) — Corrupted dead tree with jagged branches and clustered glowing moss lobes.
# CRITICAL: Jagged branches & irregular notched multi-lobed hanging glowing moss clusters (NEVER smooth lollipop ovals).
# ---------------------------------------------------------------------------
def make_mut_tre() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"]
    dwd = R["darkwood"]
    rft = R["rooftile"]
    kur = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    yel = R["yellow"]

    # Bubbling toxic slime hollow around twisted dead roots (y=54..61)
    for y in range(54, 62):
        for x in range(8, 40):
            dx = (x - 24.0) / 15.5
            dy = (y - 58.0) / 3.6
            if dx * dx + dy * dy + 0.12 * math.sin(x) <= 1.0:
                c.px(x, y, fol[1] if y > 59 else (grn[4] if (x + y) % 3 == 0 else fol[3]))
    c.hline(19, 27, 58, grn[5])

    # Helper for jagged corrupted dark wood trunk & angular splintered boughs
    def draw_corrupt_limb(pts: list[tuple[int, int, int]]) -> None:
        for i in range(len(pts) - 1):
            x0, y0, r0 = pts[i]
            x1, y1, r1 = pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for s in range(steps + 1):
                t = s / steps
                ix = int(round(x0 + (x1 - x0) * t))
                iy = int(round(y0 + (y1 - y0) * t))
                rad = max(1, int(round(r0 + (r1 - r0) * t)))
                for dx in range(-rad, rad + 1):
                    if dx == -rad or dx == rad:
                        col = ink[0]
                    elif dx < 0:
                        col = rft[3] if (ix + iy) % 3 != 0 else kur[4]
                    elif dx == 0:
                        col = dwd[2]
                    else:
                        col = dwd[1]
                    c.px(ix + dx, iy, col)

    # Claw-like roots gripping the slime pool
    c.line(20, 53, 10, 59, ink[0])
    c.line(20, 52, 11, 58, rft[2])
    c.line(27, 53, 38, 59, ink[0])
    c.line(27, 52, 37, 58, dwd[2])
    c.line(23, 55, 22, 61, dwd[1])

    # Crooked split main trunk with glowing green corruption fissure up the core!
    draw_corrupt_limb([(24, 55, 4), (26, 44, 4), (22, 33, 3), (24, 23, 3)])
    # Glowing radioactive sap fissure splitting the trunk bark
    c.line(24, 52, 25, 43, grn[5])
    c.line(25, 43, 22, 35, lwn[5])
    c.px(24, 46, yel[5])
    c.px(23, 38, grn[4])

    # Angular lightning-jagged branches & bare splintered claws (wide open sky between limbs!)
    # Left lower hooked branch
    draw_corrupt_limb([(22, 36, 2), (14, 33, 2), (7, 36, 1)])
    c.line(7, 36, 3, 33, rft[3])
    # Upper-left jagged forked limb
    draw_corrupt_limb([(22, 28, 2), (14, 21, 2), (8, 13, 1)])
    c.line(8, 13, 4, 8, ink[0])
    c.line(9, 13, 5, 8, kur[4])   # bare dead claw spire!
    c.line(13, 20, 7, 21, rft[2])
    # Top crooked lightning spire
    draw_corrupt_limb([(24, 23, 2), (21, 14, 2), (25, 6, 1)])
    c.line(25, 6, 23, 2, kur[4])
    c.line(22, 12, 17, 7, rft[3])
    # Upper-right jagged limb
    draw_corrupt_limb([(25, 25, 2), (33, 19, 2), (40, 12, 1)])
    c.line(40, 12, 44, 8, kur[4])
    c.line(35, 18, 42, 19, dwd[2])
    # Lower-right broken dead snag
    draw_corrupt_limb([(25, 39, 2), (34, 35, 1), (41, 38, 1)])
    c.line(41, 38, 44, 35, rft[2])

    # Irregular clustered glowing moss lobes draped asymmetrically on select branch joints (ZERO smooth ovals!)
    moss_nodes = [
        (10, 16, 0), (14, 22, 3),   # upper-left hanging moss cluster
        (22, 10, 1), (26, 14, 4),   # top-center moss tuft
        (36, 16, 2), (40, 20, 5),   # upper-right hanging moss cluster
        (10, 35, 4),                # lower-left moss drape
        (36, 37, 1),                # lower-right moss drape
    ]
    for mx, my, sd in moss_nodes:
        draw_glowing_moss_lobe(c, mx, my, seed=sd)

    # Extra ragged 1px hanging bioluminescent moss threads & fungal shelf warts on trunk
    for hx, hy0, hy1 in ((9, 19, 24), (37, 20, 26), (26, 17, 21), (11, 38, 42)):
        c.vline(hx, hy0, hy1, grn[4])
        c.px(hx, hy1, yel[5])
    # Glowing shelf fungus brackets protruding from right side of trunk
    c.hline(27, 30, 44, grn[5])
    c.hline(27, 29, 45, fol[3])
    c.hline(26, 29, 48, lwn[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-mut-cry — 48x48px (3x3, Class A)
# 방사능 결정체 바위 — Jagged dark rock pierced by glowing yellow-green crystal shards.
# ---------------------------------------------------------------------------
def make_mut_cry() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    kur = R["kuro"]
    asp = R["asphalt"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    yel = R["yellow"]
    wht = R["white"]

    # Ground shadow & scattered glowing crystal splinters
    c.ellipse(24, 42, 19.0, 3.5, ink[1])

    # Craggy fractured dark basalt boulder base (x=6..42, y=22..43)
    for y in range(22, 43):
        for x in range(6, 43):
            nx = (x - 24.0) / 18.0
            ny = (y - 33.5) / 10.5
            jag = 0.10 * math.sin(x * 0.9 - y * 0.6) + 0.08 * math.cos(x * 0.5 + y)
            d = nx * nx + ny * ny + jag
            if d <= 0.96:
                if d > 0.83:
                    col = ink[0]
                elif ny < -0.25:
                    col = kur[4] if nx < 0.1 else kur[3]  # 3/4 top rock shelf
                elif nx < -0.2:
                    col = asp[3]
                else:
                    col = kur[1] if (x + y) % 3 != 0 else asp[1]
                c.px(x, y, col)

    # Glowing radioactive fissures cracking the dark rock base
    c.line(15, 34, 22, 40, grn[4])
    c.line(23, 33, 31, 39, lwn[5])
    c.px(22, 36, yel[5])

    # Helper to draw an angled faceted hexagonal crystal prism shard with razor point!
    def draw_crystal_shard(bx: int, by: int, tx: int, ty: int, hw: int) -> None:
        steps = max(abs(tx - bx), abs(ty - by), 1)
        dx_perp = 1 if abs(ty - by) >= abs(tx - bx) else 0
        dy_perp = 0 if dx_perp == 1 else 1
        for s in range(steps + 1):
            t = s / steps
            cx_f = bx + (tx - bx) * t
            cy_f = by + (ty - by) * t
            # Pointed crystal tip taper over top 28% of shard
            w = hw if t < 0.72 else max(0, int(round(hw * (1.0 - t) / 0.28)))
            ix, iy = int(round(cx_f)), int(round(cy_f))
            for k in range(-w - 1, w + 2):
                px_x = ix + k * dx_perp
                px_y = iy + k * dy_perp
                if k == -w - 1 or k == w + 1:
                    col = ink[0] if t < 0.4 else fol[1]
                elif k < 0:
                    # Sunlit left crystal facet (bright yellow-green!)
                    col = yel[5] if t > 0.55 else grn[5]
                elif k == 0:
                    # Central prism ridge edge!
                    col = wht[6] if t > 0.65 else yel[5]
                else:
                    # Shaded right emerald facet
                    col = lwn[4] if k == 1 else fol[3]
                c.px(px_x, px_y, col)
        c.px(tx, ty, wht[6])

    # 5 dramatic angled crystal prisms erupting from the dark rock at varied 3/4 angles!
    draw_crystal_shard(15, 31, 7, 13, 2)    # upper-left shard
    draw_crystal_shard(32, 31, 40, 14, 2)   # upper-right shard
    draw_crystal_shard(12, 37, 4, 28, 1)    # lower-left spur
    draw_crystal_shard(35, 37, 43, 27, 1)   # lower-right spur
    draw_crystal_shard(23, 33, 22, 4, 3)    # tall central primary radioactive spire!
    draw_crystal_shard(27, 35, 29, 17, 2)   # foreground secondary shard

    # Dark rock rubble overlapping crystal bases so shards look genuinely embedded
    for rx, ry in ((14, 32), (15, 33), (22, 34), (23, 34), (24, 35), (32, 32), (33, 33)):
        c.px(rx, ry, kur[2])
        c.px(rx, ry - 1, grn[5])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-mut-hsk — 48x32px (3x2, Class C)
# 거대 갑충 탈피 껍질 — Hollow cracked chitin shell of a giant wasteland beetle.
# ---------------------------------------------------------------------------
def make_mut_hsk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    cha = R["cha"]
    rft = R["rooftile"]
    yel = R["yellow"]
    ert = R["earth"]
    mos = R["moss"]

    # Desert sand bed & shadow around half-buried beetle husk
    c.ellipse(24, 26, 20.0, 3.8, ink[1])
    c.hline(8, 40, 27, ert[3])

    # Far-side curled brittle leg husks peeking above back edge
    for lx in (14, 23, 32):
        c.line(lx, 12, lx - 2, 7, ink[0])
        c.line(lx - 2, 7, lx - 5, 9, cha[4])

    # Domed segmented chitin abdomen/elytra shell (x=15..42, y=7..25)
    for y in range(7, 26):
        for x in range(15, 43):
            nx = (x - 28.5) / 13.5
            ny = (y - 17.0) / 9.5
            if nx * nx + ny * ny <= 1.0:
                # Segmented chitin rib bands every 5px horizontally
                is_seam = (x - 16) % 5 == 0
                if nx * nx + ny * ny > 0.84:
                    col = ink[0]
                elif is_seam:
                    col = dwd[1] if ny > -0.2 else cha[6]
                elif ny < -0.35:
                    col = yel[4] if nx < 0 else cha[6]
                elif ny < 0.20:
                    col = cha[5] if nx < 0.2 else rft[3]
                else:
                    col = cha[3] if (x + y) % 3 != 0 else mos[2]
                c.px(x, y, col)

    # Split-open dorsal molting fissure along the 3/4 top back of the shell!
    # Exposes the dark hollow interior proving it is an empty shed molt husk!
    c.ellipse(28, 12, 9.5, 2.8, ink[0])
    c.ellipse(28, 12.3, 8.0, 1.8, dwd[0])
    # Jagged cracked pale chitin edges framing the split dorsal opening
    for sx in range(20, 37):
        c.px(sx, 10 + (sx % 2), yel[4])
        c.px(sx, 14 + ((sx + 1) % 2), cha[6])

    # Armored head-shield carapace, hollow black eye sockets & curved mandibles/horn on left (x=4..17, y=13..25)
    c.ellipse(12, 19, 5.2, 5.5, ink[0])
    c.ellipse(12, 19, 4.2, 4.5, cha[4])
    c.ellipse(11.5, 17.5, 3.0, 2.5, cha[6])
    # Hollow empty eye socket
    c.rect(9, 18, 11, 20, ink[0])
    # Curved rhinoceros-beetle cephalic horn jutting forward-up on left!
    c.line(8, 18, 4, 12, ink[0])
    c.line(9, 18, 5, 12, yel[4])
    c.line(8, 22, 4, 23, ink[0])
    c.line(8, 21, 5, 22, cha[5])

    # Foreground curled brittle segmented chitin legs along bottom (y=22..29)
    for lx in (15, 22, 30, 37):
        c.line(lx, 23, lx - 3, 28, ink[0])
        c.line(lx + 1, 23, lx - 2, 28, cha[5])
        c.line(lx - 3, 28, lx - 1, 29, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-mut-drm — 32x32px (2x2, Class C)
# 덩굴 감긴 독성 드럼 — Rusted hazard drum swallowed by mutant tendrils.
# ---------------------------------------------------------------------------
def make_mut_drm() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    rft = R["rooftile"]
    yel = R["yellow"]
    cha = R["cha"]
    kur = R["kuro"]
    grn = R["green"]
    lwn = R["lawn"]
    fol = R["foliage"]

    # Leaking toxic green puddle & dark root shadow around drum base (y=24..30)
    c.ellipse(16, 27, 12.5, 3.0, fol[1])
    c.ellipse(14, 27.5, 8.5, 2.0, grn[4])
    c.hline(11, 17, 28, grn[5])

    # Slightly canted 55-gallon yellow-and-rust hazard drum (x=8..24, y=6..27)
    for y in range(8, 27):
        is_rib = y in (13, 20)
        for x in range(8, 25):
            nx = (x - 16.0) / 8.0
            if x in (8, 24) or y == 26:
                col = ink[0]
            elif is_rib:
                col = yel[5] if nx < 0 else cha[3]
            elif 14 <= y <= 19:
                # Dark steel hazard band around middle
                col = kur[3] if nx < -0.2 else kur[1]
            else:
                # Corroded hazard yellow & rust steel skin
                if (x * 3 + y) % 7 == 0:
                    col = cha[3]
                elif nx < -0.35:
                    col = yel[4]
                elif nx < 0.25:
                    col = yel[3]
                else:
                    col = cha[4] if y > 20 else yel[2]
            c.px(x, y, col)

    # Yellow radiation warning symbol on dark middle band (cx=15, cy=16)
    c.px(14, 15, yel[5])
    c.px(16, 15, yel[5])
    c.px(15, 17, yel[5])
    c.px(15, 16, ink[0])

    # 3/4 Elliptical top drum lid — breached & overflowing with glowing toxic green ooze!
    c.ellipse(16, 8, 8.0, 2.8, ink[0])
    c.ellipse(16, 8, 7.0, 2.0, cha[4])
    c.ellipse(15, 8, 4.8, 1.3, grn[4])
    c.hline(13, 17, 8, grn[5])
    # Toxic green ooze dripping down front-left from breached lid & side crack!
    c.vline(12, 9, 25, grn[4])
    c.vline(13, 10, 19, grn[5])
    c.px(12, 16, yel[5])

    # Coiling dark thorny mutant tendrils constricting & swallowing the drum!
    vine_paths = [
        [(4, 27), (8, 22), (16, 19), (24, 14), (27, 9)],
        [(27, 27), (23, 22), (15, 13), (9, 10), (5, 7)],
        [(18, 27), (20, 21), (25, 20), (29, 17)],
    ]
    for pts in vine_paths:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0 + 1, x1, y1 + 1, dwd[0])
            c.line(x0, y0, x1, y1, rft[2])
        tx, ty = pts[-1]
        c.px(tx, ty, grn[5])
        c.px(tx, ty - 1, lwn[5])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-mut-slm — 48x32px (3x2, Class D, decal=True)
# 독성 점액 늪 바닥 — Flat shimmering acidic green slime puddle decal.
# ---------------------------------------------------------------------------
def make_mut_slm() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    soil = R["soil"]
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    yel = R["yellow"]
    crm = R["cream"]

    # Multi-lobed organic slime puddle field (sum of 3 offset metaball lobes — NO box frame!)
    lobes = [
        (17.0, 16.0, 12.5, 9.5),
        (30.0, 15.0, 13.0, 10.0),
        (24.0, 21.0, 11.0, 7.5),
    ]
    for y in range(2, 30):
        for x in range(2, 46):
            field = 0.0
            for lx, ly, rx, ry in lobes:
                dx = (x - lx) / rx
                dy = (y - ly) / ry
                d2 = dx * dx + dy * dy
                if d2 < 2.2:
                    field += max(0.0, 1.0 - d2) ** 2
            wob = 0.04 * math.sin(x * 0.8 + y * 0.7)
            val = field + wob
            if val >= 0.16:
                if val < 0.23:
                    # Corroded dark acid-burned mud edge
                    col = soil[0] if (x + y) % 2 == 0 else fol[0]
                elif val < 0.34:
                    col = fol[2]
                elif val < 0.56:
                    # Swirling viscous toxic green bands
                    swirl = math.sin(x * 0.45 + y * 0.55)
                    col = grn[3] if swirl < 0 else lwn[3]
                elif val < 0.80:
                    col = grn[4] if (x + y) % 4 != 0 else lwn[4]
                else:
                    col = grn[5]
                c.px(x, y, col)

    # Shimmering acidic surface sheen streaks & popping slime bubbles
    c.hline(14, 20, 13, grn[5])
    c.hline(27, 34, 12, grn[5])
    c.px(16, 13, yel[5])
    c.px(30, 12, yel[5])

    for bx, by in ((12, 18), (23, 15), (35, 17), (26, 22)):
        c.frame(bx - 1, by - 1, bx + 1, by + 1, fol[2])
        c.px(bx, by, grn[5])
        c.px(bx - 1, by - 1, yel[5])

    # Half-dissolved bleached bone/rib fragment protruding from slime on lower-left
    c.line(15, 22, 19, 20, crm[5])
    c.line(15, 23, 19, 21, fol[2])
    c.px(19, 19, yel[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-mut-pod", 3, 3, "Class A", make_mut_pod),
    ("wl-w03-mut-gey", 3, 2, "Class B", make_mut_gey),
    ("wl-w03-mut-nst", 4, 3, "Class A", make_mut_nst),
    ("wl-w03-mut-vin", 3, 2, "Class C", make_mut_vin),
    ("wl-w03-mut-cys", 2, 2, "Class C", make_mut_cys),
    ("wl-w03-mut-tre", 3, 4, "Class A", make_mut_tre),
    ("wl-w03-mut-cry", 3, 3, "Class A", make_mut_cry),
    ("wl-w03-mut-hsk", 3, 2, "Class C", make_mut_hsk),
    ("wl-w03-mut-drm", 2, 2, "Class C", make_mut_drm),
    ("wl-w03-mut-slm", 3, 2, "Class D (decal)", make_mut_slm),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b04 Mutant Nests & Toxic Swamp (4x QA + 1x | wasteland-ruins.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
